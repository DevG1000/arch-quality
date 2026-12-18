#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_package.py - 构建主包 + OpenCode 安装包，并可做端到端冒烟。

用法:
    python -m pip install .[package]
    python scripts/build_package.py --smoke
    python scripts/build_package.py --smoke --skip-opencode

--smoke 会:
1. 安装主 wheel 到临时 venv；
2. 校验 arch-quality / arch-quality-plugin --help 与关键模块；
3. 在临时样例项目上真实运行综合报告（md/json/sarif）；
4. 生成临时插件，运行 arch-quality-plugin 并校验 plugin-report.json；
5. 如存在 packages/arch-quality-opencode，构建并在同 venv 安装 -> install/status/doctor/uninstall 冒烟。
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile
import venv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPENCODE_DIR = os.path.join(ROOT, "packages", "arch-quality-opencode")


def _run(cmd, cwd=None, capture=False):
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        cmd, cwd=cwd, env=env, check=True,
        capture_output=capture, text=True, encoding="utf-8", errors="replace",
    )


def _venv_exe(bindir, name):
    cand = os.path.join(bindir, name + (".exe" if os.name == "nt" else ""))
    return cand if os.path.exists(cand) else os.path.join(bindir, name)


def _build(path, out_dir):
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    _run([sys.executable, "-m", "build", path, "--outdir", out_dir], cwd=ROOT)
    wheels = sorted(glob.glob(os.path.join(out_dir, "*.whl")))
    sdists = sorted(glob.glob(os.path.join(out_dir, "*.tar.gz")))
    return wheels, sdists


def _write_sample_project(base):
    os.makedirs(os.path.join(base, "src"), exist_ok=True)
    with open(os.path.join(base, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Smoke sample\n")
    with open(os.path.join(base, "src", "main.py"), "w", encoding="utf-8") as f:
        f.write("def add(a, b):\n    return a + b\n")
    with open(os.path.join(base, "src", "main.cpp"), "w", encoding="utf-8") as f:
        f.write("#include <vector>\n"
                "template<typename T> T add(T a, T b) { return a + b; }\n"
                "int use() { std::vector<int> v; return add(1, 2); }\n")


def _smoke_main(wheel, work):
    bindir = os.path.join(work, "Scripts" if os.name == "nt" else "bin")
    py = _venv_exe(bindir, "python")
    pip = _venv_exe(bindir, "pip")
    aq = _venv_exe(bindir, "arch-quality")
    plugin_cli = _venv_exe(bindir, "arch-quality-plugin")

    _run([pip, "install", wheel], cwd=work)

    out = _run([aq, "--help"], cwd=work, capture=True).stdout or ""
    if "--sarif" not in out:
        raise RuntimeError("arch-quality --help 未包含 --sarif")
    out = _run([plugin_cli, "--help"], cwd=work, capture=True).stdout or ""
    if "--plugin-dir" not in out:
        raise RuntimeError("arch-quality-plugin --help 未包含 --plugin-dir")
    _run([py, "-m", "arch_quality.plugin_sdk", "--help"], cwd=work)

    check_code = (
        "import arch_quality, glob, importlib, os, sys; "
        "base=os.path.dirname(arch_quality.__file__); "
        "skills=sorted(glob.glob(os.path.join(base,'skills','*.md'))); "
        "mods=('arch_quality.plugin_sdk','arch_quality.engine_cli','arch_quality.incremental','arch_quality.arch_metrics_hpc'); "
        "[importlib.import_module(m) for m in mods]; "
        "print('skills ok:', len(skills)); "
        "sys.exit(0 if len(skills) >= 9 and os.path.exists(os.path.join(base,'skills','arch-quality.md')) else 1)"
    )
    _run([py, "-c", check_code], cwd=work)

    sample = os.path.join(work, "sample")
    _write_sample_project(sample)
    _run([aq, sample, "--md", "--json", "--sarif", "--report-mode", "local"], cwd=work)
    names = set()
    for dp, _, fs in os.walk(sample):
        names.update(fs)
    for expected in ("comprehensive-report.md", "comprehensive-report.json",
                     "comprehensive-report.sarif"):
        if expected not in names:
            raise RuntimeError(f"综合冒烟缺少报告: {expected}")

    plugin_dir = os.path.join(work, "plugins")
    os.makedirs(plugin_dir, exist_ok=True)
    plugin_code = (
        "from arch_quality.plugin_sdk import Plugin, DimensionSpec, RuleSpec, Finding\n"
        "def detect(ctx):\n"
        "    return []\n"
        "class SmokePlugin(Plugin):\n"
        "    id = 'smoke-demo'\n"
        "    name = 'Smoke Demo'\n"
        "    version = '1.0.0'\n"
        "    def dimensions(self):\n"
        "        return [DimensionSpec(id='smoke.dim', name='Smoke', weight=1.0,\n"
        "            rules=[RuleSpec(id='SMOKE-001', name='Smoke', weight=10, detector=detect)])]\n"
        "PLUGIN = SmokePlugin()\n"
    )
    with open(os.path.join(plugin_dir, "smoke_plugin.py"), "w", encoding="utf-8") as f:
        f.write(plugin_code)
    _run([plugin_cli, "--plugin-dir", plugin_dir, sample, "--json"], cwd=work)
    plugin_report = None
    for dp, _, fs in os.walk(sample):
        if "plugin-report.json" in fs:
            plugin_report = os.path.join(dp, "plugin-report.json")
            break
    if not plugin_report:
        raise RuntimeError("插件冒烟未生成 plugin-report.json")
    with open(plugin_report, encoding="utf-8-sig") as f:
        data = json.load(f)
    if data.get("plugins", [{}])[0].get("id") != "smoke-demo" or not data.get("is_plugin"):
        raise RuntimeError("插件冒烟结果字段不正确")
    print("main wheel smoke ok: cli + reports + plugin SDK")


def _smoke_opencode(opencode_wheel, work):
    bindir = os.path.join(work, "Scripts" if os.name == "nt" else "bin")
    pip = _venv_exe(bindir, "pip")
    cli = _venv_exe(bindir, "arch-quality-opencode")
    _run([pip, "install", "--no-deps", opencode_wheel], cwd=work)
    _run([cli, "--help"], cwd=work)
    dest = os.path.join(work, ".opencode-smoke")
    _run([cli, "install", "--scope", "project", "--dest", dest, "--with-plugin"], cwd=work)
    for rel in ("agents/architecture-quality.md", "skills/standard-quality/SKILL.md",
                "plugins/arch-quality-assert.js"):
        if not os.path.exists(os.path.join(dest, *rel.split("/"))):
            raise RuntimeError(f"OpenCode 安装冒烟缺少: {rel}")
    _run([cli, "status", "--scope", "project", "--dest", dest], cwd=work)
    _run([cli, "doctor", "--scope", "project", "--dest", dest], cwd=work)
    _run([cli, "uninstall", "--scope", "project", "--dest", dest], cwd=work)
    if os.path.exists(os.path.join(dest, "agents", "architecture-quality.md")):
        raise RuntimeError("OpenCode uninstall 未清理 agent")
    print("opencode package smoke ok: install/status/doctor/uninstall")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build arch-quality wheel/sdist and smoke")
    ap.add_argument("--out", default="dist", help="主包输出目录（默认 dist）")
    ap.add_argument("--smoke", action="store_true",
                    help="构建后在临时 venv 安装并做 CLI/报告/插件/OpenCode 冒烟")
    ap.add_argument("--skip-opencode", action="store_true",
                    help="跳过 packages/arch-quality-opencode 的构建与冒烟")
    args = ap.parse_args(argv)

    main_out = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    try:
        wheels, sdists = _build(ROOT, main_out)
    except subprocess.CalledProcessError:
        print("构建失败：请先 pip install build（或 pip install .[package]）", file=sys.stderr)
        return 1

    print("wheel:", [os.path.basename(w) for w in wheels])
    print("sdist:", [os.path.basename(s) for s in sdists])
    if not wheels:
        print("未生成 wheel", file=sys.stderr)
        return 1

    opencode_wheels = []
    have_opencode = not args.skip_opencode and os.path.isfile(os.path.join(OPENCODE_DIR, "pyproject.toml"))
    if have_opencode:
        try:
            opencode_wheels, _ = _build(OPENCODE_DIR, os.path.join(main_out, "opencode"))
        except subprocess.CalledProcessError:
            print("OpenCode 包构建失败", file=sys.stderr)
            return 1
        print("opencode wheel:", [os.path.basename(w) for w in opencode_wheels])

    if args.smoke:
        with tempfile.TemporaryDirectory(prefix="archq-build-smoke-") as work:
            venv.EnvBuilder(with_pip=True).create(work)
            _smoke_main(wheels[-1], work)
            if opencode_wheels:
                _smoke_opencode(opencode_wheels[-1], work)
    return 0


if __name__ == "__main__":
    sys.exit(main())
