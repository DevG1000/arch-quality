#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_complete_bundle.py - 可重复构建 ARCHQ 完整发布 bundle。

前置：
  1. python scripts/build_standard_release.py  -> dist/<release>/
  2. python scripts/build_package.py --out dist  (或提供已有当前版本 wheel/sdist)

用法：
  python scripts/build_complete_bundle.py
  python scripts/build_complete_bundle.py --release ARCHQ-2027.1.1
  python scripts/build_complete_bundle.py --skip-validation-outputs --no-zip

产物：
  dist/<release>-bundle/
  dist/<release>-complete.zip
  dist/<release>-complete.zip.sha256
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")
DEFAULT_OUT_ROOT = os.path.join(ROOT, "dist")

GOVERNANCE_FILES = [
    ("LICENSE", "LICENSE"),
    ("README.md", "README.md"),
    ("CODE_OF_CONDUCT.md", "CODE_OF_CONDUCT.md"),
    ("CONTRIBUTING.md", "CONTRIBUTING.md"),
    ("GOVERNANCE.md", "GOVERNANCE.md"),
    ("docs/zh/计划/H4到H5移交清单.md", "H4到H5移交清单.md"),
]

VALIDATION_PLAN_SOURCES = [
    "H4-WP5威胁效度报告.md",
    "H4-WP5最终假阳性研究报告-v2.json",
    "H4-WP5最终假阳性研究报告-v2.md",
    "H4-WP5评分一致性报告.md",
    "H4-WP5评分一致性明细.json",
    "H4-WP6季度评审记录-2026Q4.md",
    "H4-WP6采用度看板.json",
    "H4-WP6采用度看板.md",
    "H4-WP6外部三方评审签署表.md",
    "H4-WP6采用度调查表.md",
    "H4-WP6正式关闭检查清单.md",
    "H4closeout报告.md",
    "H4发布归档记录.md",
]

CONTRIBUTOR_CI_FILES = [
    "ci_gate_anti_corruption.bat",
    "ci_gate_docs.bat",
    "ci_gate_fossil.bat",
    "ci_gate_geometry_consistency.bat",
    "ci_gate_hpc.bat",
    "ci_gate_roadmap.bat",
    "ci_gate_solver_physics.bat",
    "ci_gate_standard.bat",
]
CONTRIBUTOR_CI_AUX = "aggregate_runtime_checks.py"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _project_version():
    text = open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8-sig").read()
    m = re.search(r'(?ms)^\[project\].*?^version\s*=\s*"([^"]+)"', text)
    if not m:
        raise RuntimeError("无法从 pyproject.toml 读取 [project].version")
    return m.group(1)


def _copy_file(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.isfile(src):
        raise RuntimeError("缺少必需文件: " + os.path.relpath(src, ROOT))
    shutil.copy2(src, dst)


def _copy_tree(src, dst):
    if not os.path.isdir(src):
        raise RuntimeError("缺少目录: " + os.path.relpath(src, ROOT))
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "*.egg-info", ".pytest_cache",
                                    "reports", "reports-*", ".opencode", ".archquality-cache")
    shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)


def _run_validation_output(rel_out, cmd, validation_dir):
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    r = subprocess.run(
        cmd, cwd=ROOT, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    out = (r.stdout or "")
    if r.stderr:
        out += ("\n[stderr]\n" + r.stderr)
    path = os.path.join(validation_dir, rel_out)
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    if r.returncode != 0:
        raise RuntimeError("validation command failed (%s): %s" % (rel_out, " ".join(cmd)))


def _sha256sums(bundle_dir):
    rows = []
    for dp, _, fs in os.walk(bundle_dir):
        for fn in fs:
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, bundle_dir).replace(os.sep, "/")
            if rel == "SHA256SUMS.txt":
                continue
            rows.append((rel, _sha256(full)))
    rows.sort(key=lambda x: x[0])
    return "".join("%s  %s\n" % (h, rel) for rel, h in rows)


def _write_zip(bundle_dir, zip_path):
    bundle_name = os.path.basename(os.path.normpath(bundle_dir))
    entries = []
    for dp, _, fs in os.walk(bundle_dir):
        for fn in fs:
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, bundle_dir).replace(os.sep, "/")
            entries.append((rel, full))
    entries.sort(key=lambda x: x[0])
    os.makedirs(os.path.dirname(os.path.abspath(zip_path)), exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, full in entries:
            arcname = bundle_name + "/" + rel
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            with open(full, "rb") as f:
                zf.writestr(info, f.read())
    return _sha256(zip_path)


def build(release=None, manifest_path=DEFAULT_MANIFEST, standard_dir=None,
          tool_dir=None, out=None, zip_path=None, no_zip=False,
          skip_validation_outputs=False):
    manifest = _load_json(manifest_path)
    release = release or manifest.get("release")
    if not release:
        raise RuntimeError("manifest 缺少 release")
    if standard_dir is None:
        standard_dir = os.path.join(DEFAULT_OUT_ROOT, release)
    if tool_dir is None:
        tool_dir = DEFAULT_OUT_ROOT
    if out is None:
        out = os.path.join(DEFAULT_OUT_ROOT, release + "-bundle")
    if zip_path is None:
        zip_path = os.path.join(DEFAULT_OUT_ROOT, release + "-complete.zip")
    standard_dir = os.path.abspath(standard_dir)
    out = os.path.abspath(out)
    if not os.path.isfile(os.path.join(standard_dir, "RELEASE_MANIFEST.json")):
        raise RuntimeError("标准发布包不存在或不完整: " + standard_dir + "（先运行 build_standard_release.py）")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)

    # 1) standards
    _copy_tree(standard_dir, os.path.join(out, "standards"))

    # 2) capabilities (training + skills + prompts + community)
    _copy_tree(os.path.join(ROOT, "docs", "zh", "能力输出"), os.path.join(out, "capabilities"))
    # 2b) user manual (agent + arch-quality-ui)
    _copy_tree(os.path.join(ROOT, "docs", "zh", "用户手册"),
               os.path.join(out, "capabilities", "08-用户手册"))

    # 3) tool artifacts (current project version)
    version = _project_version()
    tool_out = os.path.join(out, "tool")
    os.makedirs(tool_out, exist_ok=True)
    main_wheel = os.path.join(tool_dir, "arch_quality-%s-py3-none-any.whl" % version)
    main_sdist = os.path.join(tool_dir, "arch_quality-%s.tar.gz" % version)
    opencode_wheel = os.path.join(tool_dir, "opencode", "arch_quality_opencode-%s-py3-none-any.whl" % version)
    _copy_file(main_wheel, os.path.join(tool_out, os.path.basename(main_wheel)))
    _copy_file(main_sdist, os.path.join(tool_out, os.path.basename(main_sdist)))
    _copy_file(opencode_wheel, os.path.join(tool_out, os.path.basename(opencode_wheel)))

    # 4) governance
    gov_out = os.path.join(out, "governance")
    for rel, name in GOVERNANCE_FILES:
        _copy_file(os.path.join(ROOT, rel), os.path.join(gov_out, name))

    # 5) validation evidence (docs + reproducible outputs)
    validation_dir = os.path.join(out, "validation")
    os.makedirs(validation_dir, exist_ok=True)
    plan_dir = os.path.join(ROOT, "docs", "zh", "计划")
    for name in VALIDATION_PLAN_SOURCES:
        _copy_file(os.path.join(plan_dir, name), os.path.join(validation_dir, name))
    root_notes_rel = "docs/zh/标准发布/RELEASE_NOTES-%s.md" % release
    _copy_file(os.path.join(ROOT, root_notes_rel), os.path.join(out, "RELEASE_NOTES-%s.md" % release))
    _copy_file(os.path.join(ROOT, root_notes_rel), os.path.join(validation_dir, "RELEASE_NOTES-%s.md" % release))
    if not skip_validation_outputs:
        _run_validation_output("rule_coverage_check.txt",
                               [sys.executable, "scripts/gen_rule_coverage_matrix.py", "--check"], validation_dir)
        _run_validation_output("validate_reference_cases.txt",
                               [sys.executable, "scripts/validate_reference_cases.py"], validation_dir)
        _run_validation_output("validate_standard_release.txt",
                               [sys.executable, "scripts/validate_standard_release.py", "--strict"], validation_dir)

    # 6) adopter-facing CI assets
    _copy_tree(os.path.join(ROOT, "ci"), os.path.join(out, "ci"))

    # 7) maintainer CI reference (source repo scripts)
    contrib_ci = os.path.join(out, "contributor", "ci")
    os.makedirs(contrib_ci, exist_ok=True)
    _copy_file(os.path.join(ROOT, "contributor", "ci", "README.md"), os.path.join(contrib_ci, "README.md"))
    scripts_dir = os.path.join(ROOT, "scripts")
    for name in CONTRIBUTOR_CI_FILES:
        _copy_file(os.path.join(scripts_dir, name), os.path.join(contrib_ci, name))
    _copy_file(os.path.join(scripts_dir, CONTRIBUTOR_CI_AUX), os.path.join(contrib_ci, CONTRIBUTOR_CI_AUX))

    # 8) root manifest with bundle metadata
    root_manifest = dict(manifest)
    training_readme = os.path.join(ROOT, "docs", "zh", "能力输出", "04-培训包", "README.md")
    training_version = "1.1"
    if os.path.isfile(training_readme):
        t = open(training_readme, encoding="utf-8-sig").read()
        m = re.search(r"\*\*版本\*\*：([0-9.]+)", t)
        if m:
            training_version = m.group(1)
    root_manifest["bundle"] = {
        "format": "complete-bundle",
        "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "supersedes": manifest.get("previous_release"),
        "training_version": training_version,
        "components": {
            "standards": "standards/",
            "tool": "tool/",
            "capabilities": "capabilities/",
            "validation": "validation/",
            "governance": "governance/",
            "ci": {
                "path": "ci/",
                "templates": ["github-actions.yml", "gitlab-ci.yml"],
                "training_workshop": "capabilities/04-培训包/workshop-04-CI门禁与流水线.md",
            },
            "contributor_ci": {
                "path": "contributor/ci/",
                "runnable_from_bundle": False,
                "gates": CONTRIBUTOR_CI_FILES,
            },
            "user_manual": {
                "path": "capabilities/08-用户手册/",
                "entry": "capabilities/08-用户手册/架构智能体用户手册/README.md",
                "version": "1.0",
            },
            "meta_model": {
                "path": "standards/meta-model/",
                "files": list((manifest.get("meta_model") or {}).get("files", {}).values()),
                "version": (manifest.get("meta_model") or {}).get("version"),
            },
        },
    }
    _write_json(os.path.join(out, "RELEASE_MANIFEST.json"), root_manifest)
    _write_json(os.path.join(out, "standards", "RELEASE_MANIFEST.json"),
                _load_json(os.path.join(standard_dir, "RELEASE_MANIFEST.json")))

    # 9) checksums then zip
    sums = _sha256sums(out)
    write_text = os.path.join(out, "SHA256SUMS.txt")
    with open(write_text, "w", encoding="utf-8") as f:
        f.write(sums)
    zip_hash = None
    if not no_zip:
        zip_hash = _write_zip(out, zip_path)
        with open(zip_path + ".sha256", "w", encoding="utf-8") as f:
            f.write("%s  %s\n" % (zip_hash, os.path.basename(zip_path)))

    file_count = sum(len(fs) for _, _, fs in os.walk(out))
    print("bundle: %s (%d files)" % (out, file_count))
    if not no_zip:
        print("zip: %s" % zip_path)
        print("zip_sha256: %s" % zip_hash)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build ARCHQ complete release bundle")
    ap.add_argument("--release", default=None)
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--standard-dir", default=None)
    ap.add_argument("--tool-dir", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--zip", dest="zip_path", default=None)
    ap.add_argument("--no-zip", action="store_true")
    ap.add_argument("--skip-validation-outputs", action="store_true")
    args = ap.parse_args(argv)
    try:
        return build(
            release=args.release, manifest_path=args.manifest,
            standard_dir=args.standard_dir, tool_dir=args.tool_dir,
            out=args.out, zip_path=args.zip_path, no_zip=args.no_zip,
            skip_validation_outputs=args.skip_validation_outputs,
        )
    except Exception as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
