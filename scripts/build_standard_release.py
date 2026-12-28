#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_standard_release.py - 生成 ARCHQ 标准发布包（副本 + sha256）。

用法：
    python scripts/build_standard_release.py [--manifest PATH] [--out DIR]

读取 RELEASE_MANIFEST.json，把 9 引擎包四件套与发布文档复制到 dist/<release>/，
计算 sha256 并写入生成的 RELEASE_MANIFEST.json 与 BUILD_INFO.json。
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build ARCHQ standard release package")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    with open(args.manifest, encoding="utf-8-sig") as f:
        manifest = json.load(f)
    release = manifest.get("release", "ARCHQ-draft")
    out = args.out or os.path.join(ROOT, "dist", release)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)

    copied, missing = [], []
    for name, pkg in manifest.get("packages", {}).items():
        for kind in ("guide", "design", "cases", "skill"):
            item = pkg.get(kind) or {}
            rel = item.get("path")
            if not rel:
                continue
            src = os.path.join(ROOT, rel)
            if not os.path.exists(src):
                missing.append(f"{name}.{kind}: {rel}")
                continue
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            item["sha256"] = _sha256(dst)
            copied.append(rel)

    for key, rel in (manifest.get("documents") or {}).items():
        if not rel:
            continue
        src = os.path.join(ROOT, rel)
        if os.path.exists(src):
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(rel)

    # meta model component: copy draft/usage/registry/schema into meta-model/
    meta = manifest.get("meta_model") or {}
    meta_files = meta.get("files") or {}
    if meta_files:
        meta_sha = meta.setdefault("sha256", {})
        meta_std = meta.setdefault("standard_paths", {})
        for key, rel in meta_files.items():
            src = os.path.join(ROOT, rel)
            if not os.path.exists(src):
                missing.append(f"meta_model.{key}: {rel}")
                continue
            dst_rel = os.path.join("meta-model", os.path.basename(rel)).replace(os.sep, "/")
            dst = os.path.join(out, dst_rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            meta_sha[key] = _sha256(dst)
            meta_std[key] = dst_rel
            copied.append(dst_rel)

    with open(os.path.join(out, "RELEASE_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    info = {
        "release": release,
        "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "files": len(copied),
        "missing": missing,
    }
    with open(os.path.join(out, "BUILD_INFO.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"built {out}: {len(copied)} files")
    if missing:
        print("missing:")
        for m in missing:
            print("  -", m)
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())