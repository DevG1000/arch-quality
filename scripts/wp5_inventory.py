#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_inventory.py — H4 WP-5 语料与验证覆盖盘点。

读取：
- docs/zh/标准发布/reference_dataset.json
- docs/zh/标准发布/RELEASE_MANIFEST.json
- 各引擎 cross-validation JSON
- docs/zh/计划/WP7语料清单.json
- docs/zh/计划/WP5假阳性基线.json

输出：
- docs/zh/计划/H4-WP5语料覆盖盘点.json
- docs/zh/计划/H4-WP5语料覆盖盘点.md
"""
import argparse
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "docs", "zh", "标准发布", "reference_dataset.json")
MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")
WP7 = os.path.join(ROOT, "docs", "zh", "计划", "WP7语料清单.json")
FP_BASE = os.path.join(ROOT, "docs", "zh", "计划", "WP5假阳性基线.json")

CV_FILES = {
    "standard": "docs/zh/cross_validation_standard.json",
    "multilang": "docs/zh/cross_validation_multilang.json",
    "numerical": "docs/zh/cross_validation_numerical.json",
    "solver_physics": "docs/zh/求解器和物理场模块化架构模式识别评估/cross_validation_solver_physics.json",
    "geometry_consistency": "docs/zh/几何内核与科学数据结构一致性评估/cross_validation_geometry_consistency.json",
    "anti_corruption": "docs/zh/外部科学内核与几何内核的封装与防腐层评估/cross_validation_anti_corruption.json",
    "hpc": "docs/zh/并行异构计算架构评估/hpc_cross_validation.json",
    "template": "docs/zh/模板元编程与编译时依赖膨胀评估/template_cross_validation.json",
    "fossil": "docs/zh/化石代码与技术债评估/fossil_cross_validation.json",
}


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def collect(root=ROOT):
    ref = _load(os.path.join(root, "docs", "zh", "标准发布", "reference_dataset.json"))
    target = ref.get("target_per_dimension", 9)
    packages = {}
    gaps = []
    for pkg, info in (ref.get("packages") or {}).items():
        samples = info.get("samples") or []
        missing = []
        for s in samples:
            snap = s.get("snapshot")
            if snap and not os.path.exists(os.path.join(root, snap)):
                missing.append(snap)
        count = info.get("count", len(samples))
        packages[pkg] = {
            "count": count,
            "target": info.get("target", target),
            "samples": len(samples),
            "missing_snapshots": missing,
        }
        if count < target:
            gaps.append(f"reference:{pkg} count={count} < target={target}")
        if missing:
            gaps.append(f"reference:{pkg} missing snapshots={len(missing)}")

    cv = {}
    warnings = []
    for engine, rel in CV_FILES.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            cv[engine] = {"status": "missing", "file": rel}
            gaps.append(f"cross_validation:{engine} missing ({rel})")
            continue
        d = _load(path)
        summary = d.get("summary") or {}
        result = d.get("result") or {}
        if summary:
            cv[engine] = {
                "status": "present",
                "file": rel,
                "folds": summary.get("total_folds"),
                "passed": summary.get("in_range_count"),
                "rate": summary.get("generalization_rate"),
                "verdict": summary.get("generalization_verdict"),
            }
        elif result:
            cv[engine] = {
                "status": "present",
                "file": rel,
                "folds": result.get("n"),
                "passed": result.get("passed"),
                "rate": result.get("rate"),
                "verdict": "PASS" if result.get("ok") else "FAIL",
            }
        else:
            cv[engine] = {"status": "present", "file": rel, "summary": "unknown"}
        if cv[engine].get("verdict") and cv[engine].get("verdict") != "PASS":
            warnings.append(
                f"cross_validation:{engine} verdict={cv[engine]['verdict']} ({cv[engine].get('rate')})"
            )

    wp7 = _load(os.path.join(root, "docs", "zh", "计划", "WP7语料清单.json")) if os.path.exists(os.path.join(root, "docs", "zh", "计划", "WP7语料清单.json")) else {}
    wp7_pkgs = {}
    for k, v in wp7.items():
        if isinstance(v, dict) and "samples" in v:
            wp7_pkgs[k] = len(v.get("samples") or [])

    fp = {"present": os.path.exists(os.path.join(root, "docs", "zh", "计划", "WP5假阳性基线.json"))}
    if fp["present"]:
        d = _load(os.path.join(root, "docs", "zh", "计划", "WP5假阳性基线.json"))
        fp["keys"] = list(d.keys())

    return {
        "generated": datetime.date.today().isoformat(),
        "reference_dataset": {"target": target, "packages": packages},
        "cross_validation": cv,
        "wp7_corpus": {"packages": wp7_pkgs, "note": wp7.get("note", "")},
        "fp_baseline": fp,
        "gaps": gaps,
        "warnings": warnings,
    }


def render_md(data):
    lines = [
        "# H4 WP-5 语料与验证覆盖盘点",
        "",
        f"> 生成日期：{data['generated']}",
        "> 脚本：`scripts/wp5_inventory.py`",
        "",
        "## 1. 参考数据集覆盖",
        "",
        f"目标：每包 ≥ {data['reference_dataset']['target']} 样本。",
        "",
        "| 引擎包 | 样本数 | 目标 | 快照缺失 |",
        "|--------|-----:|-----:|---------:|",
    ]
    for pkg, info in sorted(data["reference_dataset"]["packages"].items()):
        lines.append(f"| {pkg} | {info['count']} | {info['target']} | {len(info['missing_snapshots'])} |")

    lines += [
        "",
        "## 2. 交叉验证状态",
        "",
        "| 引擎 | 状态 | 折数 | 范围内 | 比率 | 判定 |",
        "|------|------|-----:|------:|------|------|",
    ]
    for engine, info in data["cross_validation"].items():
        if info.get("status") == "missing":
            lines.append(f"| {engine} | missing | - | - | - | - |")
        else:
            lines.append(
                f"| {engine} | {info.get('status')} | {info.get('folds', '-')} "
                f"| {info.get('passed', '-')} | {info.get('rate', '-')} | {info.get('verdict', '-')} |"
            )

    lines += [
        "",
        "## 3. WP-7 语料清单",
        "",
    ]
    if data["wp7_corpus"]["packages"]:
        lines += ["| 引擎 | 样本数 |", "|------|-----:|"]
        for k, v in data["wp7_corpus"]["packages"].items():
            lines.append(f"| {k} | {v} |")
    else:
        lines.append("未找到 / 无样本。")

    lines += [
        "",
        "## 4. 假阳性基线",
        "",
        f"- H2 `WP5假阳性基线.json` 存在：{data['fp_baseline']['present']}",
    ]
    if data["fp_baseline"].get("keys"):
        lines.append(f"- 键：{', '.join(str(k) for k in data['fp_baseline']['keys'])}")
    lines.append("- H4 WP-5 需重新执行 BRL-CAD + FreeCAD 人工抽检（见 `H4-WP5假阳性研究方案.md`）。")

    lines += ["", "## 5. 缺口", ""]
    if data["gaps"]:
        for g in data["gaps"]:
            lines.append(f"- {g}")
    else:
        lines.append("无。")
    lines += ["", "## 6. 警告 / 待校准", ""]
    if data.get("warnings"):
        for w in data["warnings"]:
            lines.append(f"- {w}")
    else:
        lines.append("无。")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="H4 WP-5 corpus/validation inventory")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "zh", "计划"))
    args = ap.parse_args(argv)
    data = collect()
    os.makedirs(args.out_dir, exist_ok=True)
    jp = os.path.join(args.out_dir, "H4-WP5语料覆盖盘点.json")
    mp = os.path.join(args.out_dir, "H4-WP5语料覆盖盘点.md")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(render_md(data))
    print(f"inventory: {jp}")
    print(f"report:    {mp}")
    print(f"gaps: {len(data['gaps'])}, warnings: {len(data.get('warnings', []))}")
    for g in data["gaps"]:
        print(" - gap:", g)
    for w in data.get("warnings", []):
        print(" - warn:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
