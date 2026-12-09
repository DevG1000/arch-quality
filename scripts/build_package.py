#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_package.py - 构建 wheel/sdist，并可安装冒烟。

用法:
    python -m pip install .[package]
    python scripts/build_package.py --smoke
"""
import argparse
import glob
import os
import subprocess
import sys
import tempfile
import venv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build arch-quality wheel/sdist")
    ap.add_argument("--out", default="dist", help="输出目录")
    ap.add_argument("--smoke", action="store_true", help="构建后在临时 venv 安装并 --help")
    args = ap.parse_args(argv)

    try:
        subprocess.run([sys.executable, "-m", "build", "--outdir", args.out],
                       cwd=ROOT, check=True)
    except subprocess.CalledProcessError:
        print("构建失败：请先 pip install build（或 pip install .[package]）", file=sys.stderr)
        return 1

    wheels = sorted(glob.glob(os.path.join(ROOT, args.out, "*.whl")))
    sdists = sorted(glob.glob(os.path.join(ROOT, args.out, "*.tar.gz")))
    print("wheel:", [os.path.basename(w) for w in wheels])
    print("sdist:", [os.path.basename(s) for s in sdists])
    if not wheels:
        print("未生成 wheel", file=sys.stderr)
        return 1

    if args.smoke:
        with tempfile.TemporaryDirectory() as d:
            venv.EnvBuilder(with_pip=True).create(d)
            bindir = os.path.join(d, "Scripts" if os.name == "nt" else "bin")
            pip = os.path.join(bindir, "pip")
            exe = os.path.join(bindir, "arch-quality")
            subprocess.run([pip, "install", wheels[-1]], check=True)
            subprocess.run([exe, "--help"], check=True)
            code = ("import arch_quality, os, sys; p=os.path.join(os.path.dirname(arch_quality.__file__),"
                    "'skills','arch-quality.md'); print('skills ok:', os.path.exists(p)); "
                    "sys.exit(0 if os.path.exists(p) else 1)")
            subprocess.run([os.path.join(bindir, "python"), "-c", code], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
