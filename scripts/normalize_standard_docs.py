#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""normalize_standard_docs.py - 为标准发布四件套注入轻量 front-matter。

用法：
    python scripts/normalize_standard_docs.py --check   # 报告缺失
    python scripts/normalize_standard_docs.py --apply   # 写入

对尚未含 front-matter 的文档在文首注入 YAML 块，不重写正文；保留编码/BOM。
"""
import argparse
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")


def _read(path):
    raw = open(path, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    text = io.open(path, encoding="utf-8-sig", newline="").read()
    return text, bom


def _write(path, text, bom):
    enc = "utf-8-sig" if bom else "utf-8"
    with io.open(path, "w", encoding=enc, newline="") as f:
        f.write(text)


def _has_front_matter(text):
    return text.lstrip("\ufeff").lstrip().startswith("---")


def _block(pkg_name, kind, item, dims, release):
    reg = "meta_model_registry.json#" + ",".join(dims)
    ver = item.get("version") or "unversioned"
    return (
        "---\n"
        f"dimension: {pkg_name}\n"
        f"doc_type: {kind}\n"
        f"version: \"{ver}\"\n"
        f"release: {release}\n"
        f"registry: {reg}\n"
        "---\n\n"
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description="Inject front-matter into standard docs")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--include-skills", action="store_true")
    args = ap.parse_args(argv)
    if not (args.check or args.apply):
        args.check = True

    with open(args.manifest, encoding="utf-8-sig") as f:
        manifest = json.load(f)
    release = manifest.get("release", "ARCHQ-draft")
    missing = []
    for name, pkg in manifest.get("packages", {}).items():
        dims = pkg.get("dims", [])
        kinds = ("guide", "design", "cases")
        if args.include_skills:
            kinds = kinds + ("skill",)
        for kind in kinds:
            item = pkg.get(kind) or {}
            rel = item.get("path")
            if not rel:
                continue
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                continue
            text, bom = _read(path)
            if _has_front_matter(text):
                continue
            missing.append(f"{name}.{kind}: {rel}")
            if args.apply:
                _write(path, _block(name, kind, item, dims, release) + text, bom)
    if missing:
        print(f"front-matter missing: {len(missing)}")
        for m in missing[:50]:
            print("  -", m)
        return 1 if args.check else 0
    print("front-matter: all present")
    return 0


if __name__ == "__main__":
    sys.exit(main())