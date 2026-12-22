#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_warning_analysis.py — H4 WP-5.2 交叉验证 WARNING 分析。

读取 9 引擎 LOOCV JSON，输出：
- docs/zh/计划/H4-WP5交叉验证WARNING分析.json
- docs/zh/计划/H4-WP5交叉验证WARNING分析.md

不修改分数；只分析离群折、判定口径差异、原因/行动项。
"""
import argparse
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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

# 判定口径说明（来自脚本实现）
CRITERIA = {
    "standard": ">=7/9 in-range",
    "multilang": ">=7/9 in-range",
    "geometry_consistency": ">=7/9 in-range",
    "anti_corruption": ">=7/9 in-range",
    "hpc": ">=7/9 in-range (threshold=7)",
    "template": "ratio >= 0.75 (12 folds -> >=9)",
    "fossil": "ratio >= 0.75 (9 applicable -> >=7)",
    "numerical": "strict legacy: all folds in-range only（8/9 -> WARNING）",
    "solver_physics": "strict legacy: all folds in-range only（7/9 -> WARNING）",
}

ENGINE_LABEL = {
    "numerical": "数值精度",
    "solver_physics": "求解器物理场",
    "standard": "标准架构",
    "multilang": "多语言混合依赖",
    "geometry_consistency": "几何一致性",
    "anti_corruption": "外部内核防腐",
    "hpc": "并行异构计算",
    "template": "模板元编程",
    "fossil": "化石代码",
}


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _fold_info(engine, fold):
    """统一不同 CV 脚本的 fold 字段。"""
    name = fold.get("fold") or fold.get("id") or "?"
    test = fold.get("test_overall", fold.get("overall"))
    in_range = bool(fold.get("in_range", False))
    tm = fold.get("train_metrics") or {}
    lo = fold.get("train_min", tm.get("min"))
    hi = fold.get("train_max", tm.get("max"))
    mean = fold.get("train_mean", tm.get("mean"))
    # 工具文件的 outlier_distance 实际是训练均值距离（如 FEniCSx 47.23）
    tool_dist = fold.get("outlier_distance")
    dist_to_range = None
    if isinstance(test, (int, float)) and isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
        if test < lo:
            dist_to_range = round(lo - test, 2)
        elif test > hi:
            dist_to_range = round(test - hi, 2)
        else:
            dist_to_range = 0.0
    return {
        "fold": name,
        "test_overall": test,
        "train_min": lo,
        "train_max": hi,
        "train_mean": mean,
        "in_range": in_range,
        "distance_to_range": dist_to_range,
        "tool_outlier_distance": tool_dist,
        "unexpected_rules": fold.get("unexpected_nvr") or fold.get("unexpected_mpr") or [],
        "test_rules": fold.get("test_nvr_rules") or fold.get("test_mpr_rules") or [],
        "test_dimensions": fold.get("test_dimensions") or {},
        "train_dimension_means": fold.get("train_dimension_means") or {},
    }


def collect(root=ROOT):
    engines = []
    warnings = []
    for engine, rel in CV_FILES.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            engines.append({"engine": engine, "status": "missing", "file": rel})
            warnings.append(f"{engine}: missing")
            continue
        d = _load(path)
        summary = d.get("summary") or {}
        result = d.get("result") or {}
        raw_folds = d.get("folds") or result.get("folds") or []
        folds = [_fold_info(engine, f) for f in raw_folds]
        if summary:
            n = summary.get("total_folds")
            passed = summary.get("in_range_count")
            rate = summary.get("generalization_rate")
            verdict = summary.get("generalization_verdict")
        elif result:
            n = result.get("n")
            passed = result.get("passed")
            rate = result.get("rate")
            verdict = "PASS" if result.get("ok") else "FAIL"
        else:
            n = passed = rate = verdict = None
        outliers = [f for f in folds if not f["in_range"]]
        item = {
            "engine": engine,
            "label": ENGINE_LABEL.get(engine, engine),
            "status": "present",
            "file": rel,
            "folds": n,
            "passed": passed,
            "rate": rate,
            "verdict": verdict,
            "criterion": CRITERIA.get(engine, ""),
            "method": d.get("method") or "LOOCV",
            "outliers": outliers,
        }
        engines.append(item)
        if verdict and verdict != "PASS":
            warnings.append(f"{engine}: {verdict} ({rate})")
    return {
        "generated": datetime.date.today().isoformat(),
        "engines": engines,
        "warnings": warnings,
        "notes": [
            "outlier_distance（工具字段）对 numerical/solver 实际是训练均值距离，不是到训练区间的距离；本报告另给 distance_to_range。",
            "numerical/solver 使用 legacy 严格口径（仅 9/9 才 PASS）；其余多数引擎使用 >=7/9 或比例 >=0.75 口径。",
            "不修改引擎分数/阈值；仅分析与登记动作。",
        ],
    }


def render_md(data):
    lines = [
        "# H4 WP-5.2 交叉验证 WARNING 分析",
        "",
        f"> 生成日期：{data['generated']}",
        "> 脚本：`scripts/wp5_warning_analysis.py`",
        "> 范围：9 引擎 LOOCV，不修改分数",
        "",
        "## 1. 总览",
        "",
        "| 引擎 | 折数 | 范围内 | 比率 | 判定 | 判定口径 |",
        "|------|-----:|------:|------|------|----------|",
    ]
    for e in data["engines"]:
        if e.get("status") == "missing":
            lines.append(f"| {e['engine']} | - | - | - | MISSING | - |")
        else:
            lines.append(
                f"| {e['label']} (`{e['engine']}`) | {e['folds']} | {e['passed']} "
                f"| {e['rate']} | {e['verdict']} | {e['criterion']} |"
            )
    lines += ["", "## 2. 离群折叠明细", ""]
    any_out = False
    for e in data["engines"]:
        if e.get("status") == "missing" or not e.get("outliers"):
            continue
        any_out = True
        lines += [f"### {e['label']} (`{e['engine']}`)", ""]
        lines += [
            "| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |",
            "|----------|------------:|----------|--------:|----------:|------------:|----------|------------|",
        ]
        for f in e["outliers"]:
            lo = f.get("train_min"); hi = f.get("train_max"); mean = f.get("train_mean")
            fmt = lambda v: f"{v:.2f}" if isinstance(v, (int, float)) else "-"
            lines.append(
                f"| {f['fold']} | {fmt(f.get('test_overall'))} | {fmt(lo)} ~ {fmt(hi)} "
                f"| {fmt(mean)} | {fmt(f.get('distance_to_range'))} | {fmt(f.get('tool_outlier_distance'))} "
                f"| {', '.join(f.get('test_rules') or []) or '-'} "
                f"| {', '.join(f.get('unexpected_rules') or []) or '-'} |"
            )
        for f in e["outliers"]:
            dims = f.get("test_dimensions") or {}
            if dims:
                lines.append("")
                lines.append(f"- **{f['fold']} 维度明细**：" + "；".join(
                    f"{k}={v}" for k, v in dims.items()))
        lines.append("")
    if not any_out:
        lines.append("无离群折叠。")
    lines += ["", "## 3. 结论与行动", ""]
    lines.extend([
        "1. **numerical 8/9（WARNING）**：",
        "   - 唯一离群为 `FEniCSx`（46.33），训练范围 91.0~96.0；",
        "   - 低分来自 `mms_verification=0`、`error_estimation=30`、`numerical_debt=33.33` 与 NVR-001/003/005/007/008/012；",
        "   - 判定为低端真实离群/需复核样本（非必然工具错误）；",
        "   - 口径差异：numerical 脚本 legacy 要求 9/9，8/9 即 WARNING；其他引擎普遍 >=7/9。",
        "2. **solver_physics 7/9（WARNING）**：",
        "   - 两个离群：`sp_moose`（70.5，高于训练 max 69.25，仅 1.25）与 `sp_openfoam`（41.0，低于训练 min 50.75）；",
        "   - `sp_openfoam` 5 条 MPR（MPR-001/003/008/009/012），低分维度为 extension_support=20；",
        "   - `sp_moose` 仅 MPR-012，extension_support=100，属于高端边界样本；",
        "   - 同样存在 legacy 9/9 严格口径 vs 其他 >=7/9 口径不一致。",
        "3. **建议动作（不改分数）**：",
        "   - 将 numerical/solver 的 PASS 口径在文档/脚本中统一为 `>=7/9`（或明确保留 9/9 并标注 legacy），避免同一 7/9 在不同引擎 PASS/WARNING 不一致；",
        "   - 保留 FEniCSx/sp_openfoam 作为低端样本；后续 WP-5.1/5.3 复核其真实低分原因，不因 CV 范围调整分数；",
        "   - 对 `sp_moose` 1.25 分的高端越界，登记为边界样本，不据此改阈值；",
        "   - 修正 numerical `cross_validation_numerical.json` 中 `method` 仍写 `5-fold` 的过期元数据（实际 9 折）；",
        "   - 若需更稳健的泛化判定，增加低端样本/补充样本（5.1），或并列报告 `[min,max]` 与均值±标准差区间。",
    ])
    lines += ["", "## 4. 口径一致性说明", ""]
    lines.append("| 引擎 | 当前口径 | 同 8/9 或 7/9 时的判定 |")
    lines.append("|------|----------|------------------------|")
    lines.append("| standard/multilang/geometry/anti/hpc | ≥7/9 PASS | 7/9 PASS |")
    lines.append("| template/fossil | ratio ≥0.75 PASS | 7/9、10/12 PASS |")
    lines.append("| numerical/solver_physics | 仅全部 in-range PASS（legacy） | 8/9、7/9 WARNING |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="WP-5.2 CV warning analysis")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "zh", "计划"))
    args = ap.parse_args(argv)
    data = collect()
    os.makedirs(args.out_dir, exist_ok=True)
    jp = os.path.join(args.out_dir, "H4-WP5交叉验证WARNING分析.json")
    mp = os.path.join(args.out_dir, "H4-WP5交叉验证WARNING分析.md")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(render_md(data))
    print("analysis:", jp)
    print("report:  ", mp)
    print("warnings:", len(data["warnings"]))
    for w in data["warnings"]:
        print(" -", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
