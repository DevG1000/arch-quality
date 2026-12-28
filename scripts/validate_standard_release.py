#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_standard_release.py - 校验 ARCHQ 标准发布包清单。

用法：
    python scripts/validate_standard_release.py [--manifest PATH] [--registry PATH] [--strict]

校验：
  1. 9 引擎包齐全，维度并集与 registry 一致；
  2. guide/cases/skill 路径存在；
  3. design 存在，或 status=embedded-in-guide / to-be-added（默认 WARNING，--strict 为 ERROR）；
  4. 版本字段存在（缺失 WARNING）；
  5. 如提供 sha256，则校验文件一致；
  6. 文档索引中已登记的文件存在（缺失默认 WARNING，--strict 为 ERROR）。

退出码：存在 ERROR -> 1，否则 0。
"""
import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")
DEFAULT_REGISTRY = os.path.join(ROOT, "meta_model_registry.json")

ALLOWED_DESIGN_STATUS = {"embedded-in-guide", "to-be-added"}


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate ARCHQ standard release manifest")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--registry", default=DEFAULT_REGISTRY)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)

    errors, warnings = [], []
    if not os.path.exists(args.manifest):
        print(f"ERROR manifest missing: {args.manifest}")
        return 1
    manifest = _load(args.manifest)
    registry = _load(args.registry) if os.path.exists(args.registry) else {}

    # registry dims
    reg_dims = {d.get("id") for d in registry.get("dimensions", []) if isinstance(d, dict)}
    reg_rules = len(registry.get("rules", []) or [])
    reg_engines = len(registry.get("engines", {}) or {})

    counts = manifest.get("counts", {})
    if counts.get("dimensions") != len(reg_dims):
        errors.append(f"counts.dimensions={counts.get('dimensions')} != registry {len(reg_dims)}")
    if counts.get("rules") != reg_rules:
        errors.append(f"counts.rules={counts.get('rules')} != registry {reg_rules}")
    if counts.get("engines") != reg_engines:
        warnings.append(f"counts.engines={counts.get('engines')} != registry {reg_engines}")

    packages = manifest.get("packages", {})
    if len(packages) != 9:
        errors.append(f"packages={len(packages)} != 9")

    union = set()
    for name, pkg in packages.items():
        dims = set(pkg.get("dims", []))
        union |= dims
        for d in dims:
            if reg_dims and d not in reg_dims:
                errors.append(f"{name}: dim {d} not in registry")

        for kind in ("guide", "cases", "skill"):
            item = pkg.get(kind) or {}
            rel = item.get("path")
            if not rel:
                errors.append(f"{name}.{kind}: missing path")
                continue
            full = os.path.join(ROOT, rel)
            if not os.path.exists(full):
                errors.append(f"{name}.{kind}: file not found: {rel}")
            if not item.get("version"):
                warnings.append(f"{name}.{kind}: missing version")
            if item.get("sha256"):
                actual = _sha256(full) if os.path.exists(full) else None
                if actual != item["sha256"]:
                    errors.append(f"{name}.{kind}: sha256 mismatch")

        design = pkg.get("design") or {}
        dpath = design.get("path")
        if dpath:
            if not os.path.exists(os.path.join(ROOT, dpath)):
                errors.append(f"{name}.design: file not found: {dpath}")
            if not design.get("version"):
                warnings.append(f"{name}.design: missing version")
        else:
            status = design.get("status")
            if status in ALLOWED_DESIGN_STATUS:
                msg = f"{name}.design: {status}"
                (errors if args.strict else warnings).append(msg)
            else:
                errors.append(f"{name}.design: missing path and invalid status={status!r}")

    if reg_dims and union != reg_dims:
        errors.append(f"package dims != registry dims; missing={sorted(reg_dims - union)} extra={sorted(union - reg_dims)}")

    for key, rel in (manifest.get("documents") or {}).items():
        if rel and not os.path.exists(os.path.join(ROOT, rel)):
            msg = f"documents.{key}: not found: {rel}"
            (errors if args.strict else warnings).append(msg)

    # meta model component (if declared)
    meta = manifest.get("meta_model") or {}
    meta_files = meta.get("files") or {}
    if meta_files:
        for key, rel in meta_files.items():
            if not rel or not os.path.exists(os.path.join(ROOT, rel)):
                errors.append(f"meta_model.{key}: file not found: {rel}")

    # glossary coverage (W1.2)
    glossary_rel = (manifest.get("documents") or {}).get("glossary")
    if glossary_rel and os.path.exists(os.path.join(ROOT, glossary_rel)):
        with open(os.path.join(ROOT, glossary_rel), encoding="utf-8-sig") as f:
            gtext = f.read()
        prefixes = sorted({r["id"].split("-")[0] for r in (registry.get("rules") or [])
                           if isinstance(r, dict) and r.get("id")})
        miss_p = [p for p in prefixes if p not in gtext]
        miss_d = []
        for d in (registry.get("dimensions") or []):
            if not isinstance(d, dict):
                continue
            name, did = d.get("name"), d.get("id")
            if (not name or name not in gtext) and (not did or did not in gtext):
                miss_d.append(did or name)
        if miss_p:
            (errors if args.strict else warnings).append(f"glossary missing rule prefixes: {miss_p}")
        if miss_d:
            (errors if args.strict else warnings).append(f"glossary missing dimensions: {miss_d}")

    # ISO/CK/SQALE mapping coverage (W1.4)
    map_rel = (manifest.get("documents") or {}).get("iso_mapping")
    if map_rel and os.path.exists(os.path.join(ROOT, map_rel)):
        with open(os.path.join(ROOT, map_rel), encoding="utf-8-sig") as f:
            mtext = f.read()
        miss_m = []
        for d in (registry.get("dimensions") or []):
            if not isinstance(d, dict):
                continue
            name, did = d.get("name"), d.get("id")
            if (not name or name not in mtext) and (not did or did not in mtext):
                miss_m.append(did or name)
        if miss_m:
            (errors if args.strict else warnings).append(f"iso_mapping missing dimensions: {miss_m}")

    # standards reference coverage (W1.4)
    sr_rel = (manifest.get("documents") or {}).get("standards_reference")
    if sr_rel and os.path.exists(os.path.join(ROOT, sr_rel)):
        with open(os.path.join(ROOT, sr_rel), encoding="utf-8-sig") as f:
            stext = f.read()
        families = ["ISO/IEC 25010", "ASME V&V", "ISO 10303", "IEC 62443",
                    "MISRA", "42010", "ISO/IEC 5055", "GB/T 25000", "GJB 5000"]
        miss_f = [x for x in families if x not in stext]
        if miss_f:
            (errors if args.strict else warnings).append(
                f"standards_reference missing families: {miss_f}")

    # reference dataset (W1.3)
    ds_rel = (manifest.get("documents") or {}).get(
        "reference_dataset_json", "docs/zh/标准发布/reference_dataset.json")
    ds_path = os.path.join(ROOT, ds_rel)
    if not os.path.exists(ds_path):
        (errors if args.strict else warnings).append(f"reference dataset missing: {ds_rel}")
    else:
        ds = _load(ds_path)
        dpkgs = ds.get("packages", {})
        if set(dpkgs) != set(packages):
            warnings.append(
                f"reference_dataset packages mismatch: {sorted(set(dpkgs) ^ set(packages))}")
        for dname, dpkg in dpkgs.items():
            samples = dpkg.get("samples", [])
            target = dpkg.get("target", ds.get("target_per_dimension", 9))
            if len(samples) < target:
                msg = f"reference_dataset {dname}: {len(samples)}/{target} samples"
                (errors if args.strict else warnings).append(msg)
            for s in samples:
                sid = s.get("id", "?")
                snap = s.get("snapshot")
                if not snap or not os.path.exists(os.path.join(ROOT, snap)):
                    errors.append(f"reference_dataset {sid}: snapshot missing")
                exp = s.get("expected") or {}
                if exp.get("overall") is None and not any(
                        v is False for k, v in exp.items() if k.startswith("is_")):
                    warnings.append(f"reference_dataset {sid}: expected.overall missing")
                if s.get("kind") == "real":
                    for fld in ("repo", "ref", "checksum"):
                        if not s.get(fld):
                            warnings.append(f"reference_dataset {sid}: missing {fld}")

    for w in warnings:
        print(f"WARN {w}")
    for e in errors:
        print(f"ERROR {e}")
    status = "PASS" if not errors else "FAIL"
    print(f"standard-release: {status} (errors={len(errors)}, warnings={len(warnings)}, packages={len(packages)})")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())