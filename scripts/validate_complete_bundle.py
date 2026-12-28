#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_complete_bundle.py - 校验 ARCHQ 完整发布 bundle。

用法：
  python scripts/validate_complete_bundle.py
  python scripts/validate_complete_bundle.py --bundle dist/ARCHQ-2027.1.1-bundle --zip dist/ARCHQ-2027.1.1-complete.zip --smoke

校验：
  1. 必需文件/目录齐全（CI、培训 Workshop 4、contributor CI、工具 wheel）；
  2. manifest bundle 元数据；
  3. SHA256SUMS.txt 完整覆盖且一致；
  4. zip 内容与 bundle 一致、sha256 sidecar 一致；
  5. --smoke：解压 zip、临时 venv 安装 wheel、运行 pass/fail CI 示例。
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import venv
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")

REQUIRED_FILES = [
    "RELEASE_MANIFEST.json",
    "SHA256SUMS.txt",
    "standards/RELEASE_MANIFEST.json",
    "capabilities/04-培训包/README.md",
    "capabilities/04-培训包/workshop-04-CI门禁与流水线.md",
    "ci/README.md",
    "ci/config/archquality.example.yml",
    "ci/templates/github-actions.yml",
    "ci/templates/gitlab-ci.yml",
    "ci/templates/generic-shell.md",
    "ci/examples/ci-demo/README.md",
    "ci/examples/ci-demo/archquality.pass.yml",
    "ci/examples/ci-demo/archquality.fail.yml",
    "ci/examples/ci-demo/src/main.cpp",
    "ci/examples/ci-demo/src/main.py",
    "contributor/ci/README.md",
    "contributor/ci/aggregate_runtime_checks.py",
]

META_MODEL_FILES = [
    "standards/meta-model/标准体系元模型v1.0草案.md",
    "standards/meta-model/标准体系元模型使用场景.md",
    "standards/meta-model/meta_model_registry.json",
    "standards/meta-model/standard_meta_model.schema.json",
]

MANUAL_FILES = [
    "capabilities/08-用户手册/架构智能体用户手册/README.md",
    "capabilities/08-用户手册/架构智能体用户手册/07-Web操作面板（arch-quality-ui）.md",
    "capabilities/08-用户手册/架构智能体用户手册/assets/ui-home.png",
    "capabilities/08-用户手册/架构智能体用户手册/appendices/D-已知限制与KNOWN_HOLES.md",
]

GATES = [
    "ci_gate_anti_corruption.bat",
    "ci_gate_docs.bat",
    "ci_gate_fossil.bat",
    "ci_gate_geometry_consistency.bat",
    "ci_gate_hpc.bat",
    "ci_gate_roadmap.bat",
    "ci_gate_solver_physics.bat",
    "ci_gate_standard.bat",
]


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_sums(path):
    out = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line:
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2:
                raise ValueError("SHA256SUMS 行格式错误: " + line)
            out[parts[1].replace("\\", "/")] = parts[0]
    return out


def _bundle_files(bundle):
    files = set()
    for dp, _, fs in os.walk(bundle):
        for fn in fs:
            rel = os.path.relpath(os.path.join(dp, fn), bundle).replace(os.sep, "/")
            files.add(rel)
    return files


def _find_zip_manifest(bundle_root):
    for dp, _, fs in os.walk(bundle_root):
        if "RELEASE_MANIFEST.json" in fs:
            return dp
    return None


def _run(cmd, cwd, env=None):
    e = dict(os.environ)
    e["PYTHONIOENCODING"] = "utf-8"
    e["PYTHONUTF8"] = "1"
    if env:
        e.update(env)
    return subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _smoke(zip_path, release, errors):
    work = tempfile.mkdtemp(prefix="archq-bundle-smoke-")
    try:
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(work)
        bundle = _find_zip_manifest(work)
        if not bundle:
            errors.append("smoke: zip 解压后找不到 bundle root")
            return
        wheel = os.path.join(bundle, "tool", "arch_quality-1.0.0-py3-none-any.whl")
        if not os.path.isfile(wheel):
            wheels = sorted(glob.glob(os.path.join(bundle, "tool", "arch_quality-*.whl")))
            wheel = wheels[-1] if wheels else None
        if not wheel:
            errors.append("smoke: bundle 内找不到 arch_quality wheel")
            return
        vdir = os.path.join(work, "venv")
        venv.EnvBuilder(with_pip=True, system_site_packages=True).create(vdir)
        bindir = os.path.join(vdir, "Scripts" if os.name == "nt" else "bin")
        pip = os.path.join(bindir, "pip.exe" if os.name == "nt" else "pip")
        exe = os.path.join(bindir, "arch-quality.exe" if os.name == "nt" else "arch-quality")
        r = _run([pip, "install", "--no-deps", wheel], cwd=bundle)
        if r.returncode != 0:
            errors.append("smoke: 安装 wheel 失败: " + (r.stderr or r.stdout)[-400:])
            return
        demo = "ci/examples/ci-demo"
        pass_args = [exe, demo, "--config", demo + "/archquality.pass.yml",
                     "--json", "--md", "--sarif", "--report-mode", "local",
                     "--output-dir", "reports-pass"]
        r = _run(pass_args, cwd=bundle)
        if r.returncode != 0:
            errors.append("smoke: pass 配置退出码应为 0，实际 %s: %s" % (r.returncode, (r.stderr or r.stdout)[-400:]))
        for fn in ("comprehensive-report.md", "comprehensive-report.json", "comprehensive-report.sarif"):
            p = os.path.join(bundle, demo, "reports-pass", fn)
            if not os.path.isfile(p):
                errors.append("smoke: pass 报告缺失: " + fn)
        fail_args = [exe, demo, "--config", demo + "/archquality.fail.yml",
                     "--json", "--md", "--sarif", "--report-mode", "local",
                     "--output-dir", "reports-fail"]
        r = _run(fail_args, cwd=bundle)
        if r.returncode == 0:
            errors.append("smoke: fail 配置应返回非零退出码，实际 0")
        p = os.path.join(bundle, demo, "reports-fail", "comprehensive-report.json")
        if not os.path.isfile(p):
            errors.append("smoke: fail 配置未生成 JSON 报告")
        else:
            try:
                data = _load(p)
                if not data.get("findings"):
                    errors.append("smoke: fail 报告 findings 为空")
            except Exception as e:
                errors.append("smoke: fail JSON 无法解析: %s" % e)
        print("smoke: pass/fail CI demo checked in clean extraction")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def validate(bundle=None, zip_path=None, skip_zip=False, smoke=False):
    errors = []
    warnings = []
    if bundle is None:
        manifest = _load(DEFAULT_MANIFEST)
        release = manifest.get("release")
        bundle = os.path.join(ROOT, "dist", release + "-bundle")
    bundle = os.path.abspath(bundle)
    if not os.path.isdir(bundle):
        print("ERROR: bundle 不存在: " + bundle)
        return 1
    mpath = os.path.join(bundle, "RELEASE_MANIFEST.json")
    if not os.path.isfile(mpath):
        print("ERROR: bundle 缺少 RELEASE_MANIFEST.json")
        return 1
    m = _load(mpath)
    release = m.get("release") or ""

    for rel in REQUIRED_FILES:
        if not os.path.isfile(os.path.join(bundle, rel)):
            errors.append("缺少必需文件: " + rel)
    for name in GATES:
        rel = "contributor/ci/" + name
        if not os.path.isfile(os.path.join(bundle, rel)):
            errors.append("缺少维护者 CI 参考文件: " + rel)
    for pattern in ("tool/arch_quality-*.whl", "tool/arch_quality-*.tar.gz",
                    "tool/arch_quality_opencode-*.whl"):
        if not glob.glob(os.path.join(bundle, pattern)):
            errors.append("缺少工具产物: " + pattern)
    notes = os.path.join(bundle, "RELEASE_NOTES-%s.md" % release)
    if not os.path.isfile(notes):
        errors.append("缺少根发布说明: " + os.path.basename(notes))

    # manifest bundle metadata
    b = m.get("bundle") or {}
    if b.get("format") != "complete-bundle":
        errors.append("manifest.bundle.format 不是 complete-bundle")
    comp = b.get("components") or {}
    if not (comp.get("ci") or {}).get("path"):
        errors.append("manifest.bundle.components.ci 缺失")
    if not (comp.get("contributor_ci") or {}).get("path"):
        errors.append("manifest.bundle.components.contributor_ci 缺失")
    if b.get("training_version") != "1.1":
        warnings.append("training_version=%r（预期 1.1）" % b.get("training_version"))
    if "workshop-04-CI门禁与流水线" not in str(comp.get("ci", {}).get("training_workshop", "")):
        errors.append("manifest 未登记 Workshop 4 CI 培训")
    meta_meta = m.get("meta_model") or comp.get("meta_model")
    if meta_meta:
        for rel in META_MODEL_FILES:
            if not os.path.isfile(os.path.join(bundle, rel)):
                errors.append("缺少元模型文件: " + rel)
    else:
        warnings.append("bundle 未登记 meta_model（ARCHQ-2027.1.1 及更早 bundle 可忽略；新 bundle 应包含）")

    manual_meta = comp.get("user_manual")
    if manual_meta:
        for rel in MANUAL_FILES:
            if not os.path.isfile(os.path.join(bundle, rel)):
                errors.append("缺少用户手册文件: " + rel)
        entry = manual_meta.get("entry")
        if entry and not os.path.isfile(os.path.join(bundle, entry)):
            errors.append("manifest user_manual.entry 不存在: " + entry)
    else:
        warnings.append("bundle 未登记 user_manual（ARCHQ-2027.1.1 及更早 bundle 可忽略；新 bundle 应包含）")

    # SHA256SUMS completeness
    sums = {}
    sp = os.path.join(bundle, "SHA256SUMS.txt")
    if os.path.isfile(sp):
        try:
            sums = _read_sums(sp)
        except Exception as e:
            errors.append("SHA256SUMS 解析失败: %s" % e)
        actual = _bundle_files(bundle)
        actual.discard("SHA256SUMS.txt")
        for rel, h in sums.items():
            full = os.path.join(bundle, rel)
            if not os.path.isfile(full):
                errors.append("SHA256SUMS 指向缺失文件: " + rel)
                continue
            real = _sha256(full)
            if real != h:
                errors.append("SHA256 不一致: " + rel)
        for rel in sorted(actual - set(sums)):
            errors.append("文件未登记 SHA256SUMS: " + rel)
    else:
        errors.append("缺少 SHA256SUMS.txt")

    # zip
    if zip_path is None:
        zip_path = os.path.join(ROOT, "dist", release + "-complete.zip")
    if not skip_zip:
        if not os.path.isfile(zip_path):
            errors.append("缺少完整发布 zip: " + zip_path)
        else:
            zhash = _sha256(zip_path)
            sidecar = zip_path + ".sha256"
            if not os.path.isfile(sidecar):
                errors.append("缺少 zip sha256 sidecar: " + os.path.basename(sidecar))
            else:
                side = open(sidecar, encoding="utf-8-sig").read().strip().split()
                if not side or side[0] != zhash:
                    errors.append("zip sha256 sidecar 不一致")
            try:
                with zipfile.ZipFile(zip_path) as zf:
                    names = set(zf.namelist())
                prefix = os.path.basename(bundle) + "/"
                expected = {prefix + rel for rel in _bundle_files(bundle)}
                if names != expected:
                    missing = sorted(expected - names)
                    extra = sorted(names - expected)
                    if missing:
                        errors.append("zip 缺少条目: %s" % missing[:5])
                    if extra:
                        errors.append("zip 存在额外条目: %s" % extra[:5])
            except Exception as e:
                errors.append("zip 校验失败: %s" % e)
            if smoke:
                _smoke(zip_path, release, errors)

    for w in warnings:
        print("WARN " + w)
    for e in errors:
        print("ERROR " + e)
    status = "PASS" if not errors else "FAIL"
    print("complete-bundle: %s (errors=%d, warnings=%d, release=%s, bundle=%s)" % (
        status, len(errors), len(warnings), release, bundle))
    return 0 if not errors else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate ARCHQ complete bundle")
    ap.add_argument("--bundle", default=None)
    ap.add_argument("--zip", dest="zip_path", default=None)
    ap.add_argument("--skip-zip", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args(argv)
    return validate(bundle=args.bundle, zip_path=args.zip_path,
                    skip_zip=args.skip_zip, smoke=args.smoke)


if __name__ == "__main__":
    sys.exit(main())
