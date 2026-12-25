#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_consistency.py — H4 WP-5.4 评分–人工一致性抽样与统计。

用法：
  python scripts/wp5_consistency.py --build-sample
      从固定回归快照构建 12 维 × 每维 3 个项目的抽样框（低/中/高覆盖）
  python scripts/wp5_consistency.py --input docs/zh/计划/H4-WP5评分一致性抽样.json
      读取人工评分并输出评分一致性报告/明细（未评分时输出 PENDING）

指标：Spearman ρ、Kendall τ-b、ICC(2,1)（工具与人工两列）、±10 分一致率、MAE。
"""
import argparse
import datetime
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN_DIR = ROOT / "docs" / "zh" / "计划"
SNAP_DIR = ROOT / "tests" / "regression" / "snapshots"
NUM_DIR = SNAP_DIR / "numerical_baselines"
REGISTRY = ROOT / "src" / "arch_quality" / "meta_model_registry.json"

SAMPLE_JSON = PLAN_DIR / "H4-WP5评分一致性抽样.json"
SAMPLE_MD = PLAN_DIR / "H4-WP5评分一致性抽样.md"
DETAIL_JSON = PLAN_DIR / "H4-WP5评分一致性明细.json"
REPORT_MD = PLAN_DIR / "H4-WP5评分一致性报告.md"

SPEARMAN_MIN = 0.70
WITHIN10_MIN = 0.80
TARGET_PER_DIMENSION = 5
SAMPLE_SEED = 20261223

STANDARD_LABELS = {
    "standard_brl_cad": "BRL-CAD",
    "standard_elmerfem": "ElmerFEM",
    "standard_freecad_cam": "FreeCAD-CAM",
    "standard_kratos": "Kratos",
    "standard_mfem": "MFEM",
    "standard_openfoam_apps": "OpenFOAM-apps",
    "standard_precice": "preCICE",
    "standard_su2": "SU2",
}
STANDARD_DIM_MAP = {
    "structural": "dim.structural",
    "design": "dim.design",
    "documentation": "dim.documentation",
    "evolution": "dim.evolution",
}
# (engine, dim_id, snapshot directory/prefix, overall key or file list)
ENHANCEMENT_SPECS = [
    ("multilang", "dim.multilang", SNAP_DIR, [
        "openfoam_v2512", "brl_cad", "freecad_cam", "freecad_fem", "elmerfem",
        "kratos", "mfem", "su2", "precice",
    ], "multilang_overall"),
    ("template", "dim.template", SNAP_DIR, [
        "tpl_abseil", "tpl_boost_gil", "tpl_boost_mpl", "tpl_brl_cad",
        "tpl_dealii", "tpl_eigen", "tpl_elmerfem", "tpl_folly", "tpl_freecad",
        "tpl_hana", "tpl_openfoam_v2512", "tpl_range_v3",
    ], "template_overall"),
    ("numerical", "dim.numerical", NUM_DIR, [
        "Code_Aster", "ElmerFEM", "FEniCSx", "FreeFEM", "Kratos",
        "MFEM", "MOOSE", "SU2", "deal.II",
    ], "overall"),
    ("solver_physics", "dim.solver_physics", SNAP_DIR, [
        "sp_dealii", "sp_elmerfem", "sp_freefem", "sp_kratos", "sp_mfem",
        "sp_moose", "sp_openfoam", "sp_precice", "sp_su2",
    ], "overall"),
    ("geometry_consistency", "dim.geometry_consistency", SNAP_DIR, [
        "gcs_code_aster", "gcs_elmerfem", "gcs_freecad", "gcs_gmsh",
        "gcs_kratos", "gcs_mfem", "gcs_occt", "gcs_salome_geom",
    ], "overall"),
    ("anti_corruption", "dim.anti_corruption", SNAP_DIR, [
        "acl_elmerfem", "acl_freecad", "acl_gmsh", "acl_kicad",
        "acl_occt", "acl_salome_geom",
    ], "overall"),
    ("hpc", "dim.hpc", SNAP_DIR / "hpc_cv", [
        "hpc_cv_healthy_dealii", "hpc_cv_healthy_good_project",
        "hpc_cv_healthy_mfem", "hpc_cv_healthy_openfoam",
        "hpc_cv_healthy_su2", "hpc_cv_unhealthy_bad_project",
        "hpc_cv_unhealthy_load", "hpc_cv_unhealthy_halo",
        "hpc_cv_unhealthy_nested",
    ], "overall"),
    ("fossil", "dim.fossil", SNAP_DIR, [
        "fossil_brl_cad", "fossil_code_aster", "fossil_openfoam",
        "fossil_clone_fossil", "fossil_debt_fossil",
        "fossil_dead_branch_fossil", "fossil_legacy_c_kr_fossil",
        "fossil_legacy_cpp_fossil", "fossil_legacy_fortran_fossil",
    ], "overall"),
]


def _load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _registry_dims():
    reg = _load_json(REGISTRY)
    return {d["id"]: d for d in reg.get("dimensions", [])}


def _project_label(engine, stem, data):
    if engine == "standard":
        return STANDARD_LABELS.get(stem, stem)
    if engine == "template":
        return data.get("project") or stem.removeprefix("tpl_")
    if engine == "numerical":
        return data.get("project") or stem
    if engine == "solver_physics":
        return data.get("project") or stem.removeprefix("sp_")
    if engine == "geometry_consistency":
        return data.get("project") or stem.removeprefix("gcs_").replace("_", "-")
    if engine == "anti_corruption":
        return data.get("project") or stem.removeprefix("acl_").replace("_", "-")
    if engine == "hpc":
        m = {
            "hpc_cv_healthy_dealii": "deal.II",
            "hpc_cv_healthy_good_project": "good_project-synth",
            "hpc_cv_healthy_mfem": "mfem",
            "hpc_cv_healthy_openfoam": "openfoam_v2512",
            "hpc_cv_healthy_su2": "su2",
            "hpc_cv_unhealthy_bad_project": "bad_project-synth",
            "hpc_cv_unhealthy_load": "bad_load-synth",
            "hpc_cv_unhealthy_halo": "bad_halo-synth",
            "hpc_cv_unhealthy_nested": "bad_nested-synth",
        }
        return m.get(stem, data.get("project") or stem.removeprefix("hpc_cv_"))
    if engine == "fossil":
        return data.get("project") or stem.removeprefix("fossil_").replace("_", "-")
    return data.get("project") or stem


def _collect_records():
    """返回 {dim_id: [record...]}，record 含 tool_score/project/snapshot。"""
    records = {}
    # standard：四个顶层维度，排除自我评估项目 arch-quality
    for p in sorted(SNAP_DIR.glob("standard_*.json")):
        if p.stem == "standard_arch_quality":
            continue
        data = _load_json(p)
        dims = data.get("dimensions") or {}
        for key, dim_id in STANDARD_DIM_MAP.items():
            score = dims.get(key)
            if isinstance(score, (int, float)):
                records.setdefault(dim_id, []).append({
                    "engine": "standard",
                    "project": _project_label("standard", p.stem, data),
                    "snapshot": p.stem,
                    "tool_score": round(float(score), 2),
                    "root_path": data.get("root_path", ""),
                    "kind": "real",
                })
    # 增强引擎：每引擎一个顶层维度 = overall
    for engine, dim_id, base_dir, stems, key in ENHANCEMENT_SPECS:
        for stem in stems:
            p = base_dir / (stem + ".json")
            if not p.exists():
                continue
            data = _load_json(p)
            score = data.get(key)
            if not isinstance(score, (int, float)):
                continue
            kind = "synthetic" if ("-synth" in _project_label(engine, stem, data)
                                   or "fossil_" in stem and any(
                                       x in stem for x in (
                                           "clone_fossil", "debt_fossil", "dead_branch_fossil",
                                           "legacy_c_kr_fossil", "legacy_cpp_fossil",
                                           "legacy_fortran_fossil"))) else "real"
            records.setdefault(dim_id, []).append({
                "engine": engine,
                "project": _project_label(engine, stem, data),
                "snapshot": stem,
                "tool_score": round(float(score), 2),
                "root_path": data.get("root_path", ""),
                "kind": kind,
            })
    return records


def _select_for_dimension(records, old_samples, target, rng):
    """选取 >=target 个项目：保留已人工确认样本，覆盖 low/high，填充随机非端点。"""
    by_project = {}
    for r in records:
        by_project.setdefault(r["project"], r)
    ordered = sorted(by_project.values(), key=lambda x: (x["tool_score"], x["project"]))
    selected = {}
    # 1) 保留该维度已人工确认的旧样本（避免扩大样本时丢失已确认评分）
    for old in old_samples:
        if old.get("human_score") is None and not old.get("human_confirmed"):
            continue
        p = old.get("project")
        if p in by_project:
            selected[p] = by_project[p]
    # 2) 覆盖 low / high 端
    for r in (ordered[0], ordered[-1]):
        if len(selected) < target:
            selected.setdefault(r["project"], r)
    # 3) 从剩余非端点随机补足（固定 seed）
    remaining = [r for r in ordered if r["project"] not in selected]
    rng.shuffle(remaining)
    for r in remaining:
        if len(selected) >= target:
            break
        selected[r["project"]] = r
    sel = sorted(selected.values(), key=lambda x: (x["tool_score"], x["project"]))
    out = []
    for j, r in enumerate(sel):
        if j == 0:
            role = "low"
        elif j == len(sel) - 1:
            role = "high"
        elif j == len(sel) // 2:
            role = "median"
        elif j == 1:
            role = "random_1"
        else:
            role = f"random_{j - 1}"
        out.append((role, r))
    return out


def build_sample_frame(existing=None, target_per_dimension=TARGET_PER_DIMENSION,
                       seed=SAMPLE_SEED):
    dim_registry = _registry_dims()
    records = _collect_records()
    old_samples = (existing or {}).get("samples") or []
    samples = []
    shortfalls = {}
    for dim_index, (dim_id, dim_info) in enumerate(dim_registry.items()):
        recs = records.get(dim_id, [])
        if not recs:
            raise ValueError(f"缺少维度快照记录: {dim_id}")
        rng = random.Random(seed + dim_index * 1009)
        dim_old = [x for x in old_samples if x.get("dimension_id") == dim_id]
        picked = _select_for_dimension(recs, dim_old, target_per_dimension, rng)
        if len(picked) < target_per_dimension:
            shortfalls[dim_id] = len(picked)
        for role, rec in picked:
            rid = rec["engine"]
            sample_id = f"{dim_id}/{rid}/{rec['project']}"
            old = next((x for x in dim_old if x.get("project") == rec["project"]), None)
            item = {
                "sample_id": sample_id,
                "dimension_id": dim_id,
                "dimension_name": dim_info.get("name", dim_id),
                "engine": rid,
                "project": rec["project"],
                "kind": rec.get("kind", "real"),
                "snapshot": rec["snapshot"],
                "root_path": rec["root_path"],
                "tool_score": rec["tool_score"],
                "selection": role,
                "human_score": None,
                "reviewer": "",
                "review_notes": "",
                "adjudicated": False,
            }
            if old:
                for k in ("human_score", "reviewer", "review_notes", "review_source",
                          "adjudicated", "human_confirmed", "confirmed_by", "confirmed_at",
                          "ai_suggested_score"):
                    if k in old:
                        item[k] = old[k]
            samples.append(item)
    scored = sum(1 for x in samples if x.get("human_score") is not None)
    reviewers = sorted({x.get("reviewer") for x in samples if x.get("reviewer")})
    if scored == 0:
        status = "pending_human_scoring"
    elif scored == len(samples):
        status = "human_scored"
    else:
        status = "partially_scored_pending_new_samples"
    return {
        "generated": datetime.date.today().isoformat(),
        "status": status,
        "study": "H4 WP-5.4 评分–人工一致性",
        "sampling": {
            "dimensions": len(dim_registry),
            "target_per_dimension": target_per_dimension,
            "actual_samples": len(samples),
            "seed": seed,
            "method": ("每维保留已确认样本并覆盖 low/high 端，"
                       "再从非端点项目随机补足到目标样本数"),
            "score_scale": "0-100",
            "shortfalls": shortfalls,
        },
        "thresholds": {
            "spearman_min": SPEARMAN_MIN,
            "within10_min": WITHIN10_MIN,
        },
        "reviewers": reviewers,
        "human_confirmation_note": (
            f"已保留 {scored} 条既有已确认 human_score；新增 {len(samples)-scored} 条待人工评分。"
            if 0 < scored < len(samples) else
            (existing or {}).get("human_confirmation_note", "")
        ),
        "samples": samples,
    }

def _average_ranks(values):
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def _pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sx = sum((x - mx) ** 2 for x in xs)
    sy = sum((y - my) ** 2 for y in ys)
    if sx <= 0 or sy <= 0:
        return None
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return cov / math.sqrt(sx * sy)


def spearman(xs, ys):
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    return _pearson(_average_ranks(xs), _average_ranks(ys))


def kendall_tau_b(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    conc = disc = tie_x = tie_y = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = xs[i] - xs[j]
            dy = ys[i] - ys[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tie_x += 1
            elif dy == 0:
                tie_y += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    n0 = n * (n - 1) / 2.0
    den = math.sqrt((n0 - tie_x) * (n0 - tie_y))
    if den <= 0:
        return None
    return (conc - disc) / den


def icc_2_1(tool_scores, human_scores):
    """ICC(2,1)，两列（工具、人工）绝对一致性；样本数 <2 返回 None。"""
    n = len(tool_scores)
    if n < 2:
        return None
    k = 2
    rows = [[float(a), float(b)] for a, b in zip(tool_scores, human_scores)]
    grand = sum(x for row in rows for x in row) / (n * k)
    row_means = [sum(row) / k for row in rows]
    col_means = [sum(row[j] for row in rows) / n for j in range(k)]
    ssr = k * sum((rm - grand) ** 2 for rm in row_means)
    ssc = n * sum((cm - grand) ** 2 for cm in col_means)
    sse = sum((rows[i][j] - row_means[i] - col_means[j] + grand) ** 2
              for i in range(n) for j in range(k))
    dfr, dfc, dfe = n - 1, k - 1, (n - 1) * (k - 1)
    if dfr <= 0 or dfc <= 0 or dfe <= 0:
        return None
    msr, msc, mse = ssr / dfr, ssc / dfc, sse / dfe
    den = msr + (k - 1) * mse + k * (msc - mse) / n
    if abs(den) < 1e-12:
        return None
    return (msr - mse) / den


def _human_score(sample):
    v = sample.get("human_score")
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def evaluate(data):
    samples = data.get("samples") or []
    by_dim = {}
    for s in samples:
        by_dim.setdefault(s.get("dimension_id"), []).append(s)
    detail_samples = []
    dim_results = []
    scored_total = 0
    reviewers = set()
    for dim_id in sorted(by_dim):
        rows = by_dim[dim_id]
        pairs = []
        for s in rows:
            hs = _human_score(s)
            hs_valid = hs is not None
            if hs_valid:
                scored_total += 1
                if s.get("reviewer"):
                    reviewers.add(s["reviewer"])
            diff = round(hs - float(s["tool_score"]), 2) if hs_valid else None
            rec = dict(s)
            rec["diff"] = diff
            rec["within10"] = (abs(diff) <= 10.0) if diff is not None else None
            detail_samples.append(rec)
            if hs_valid:
                pairs.append((float(s["tool_score"]), hs))
        xs = [a for a, _ in pairs]
        ys = [b for _, b in pairs]
        n = len(pairs)
        rho = spearman(xs, ys)
        tau = kendall_tau_b(xs, ys)
        icc = icc_2_1(xs, ys)
        within = (sum(1 for a, b in pairs if abs(a - b) <= 10.0) / n) if n else None
        mae = (sum(abs(a - b) for a, b in pairs) / n) if n else None
        if n == 0:
            status = "PENDING"
        elif n < 3 or n < len(rows):
            status = "INCOMPLETE"
        elif (rho is not None and rho >= SPEARMAN_MIN and
              within is not None and within >= WITHIN10_MIN):
            status = "PASS"
        else:
            status = "WARN"
        dim_results.append({
            "dimension_id": dim_id,
            "dimension_name": rows[0].get("dimension_name"),
            "engine": rows[0].get("engine"),
            "n": n, "n_expected": len(rows),
            "spearman_rho": None if rho is None else round(rho, 4),
            "kendall_tau_b": None if tau is None else round(tau, 4),
            "icc_2_1": None if icc is None else round(icc, 4),
            "within10_rate": None if within is None else round(within, 4),
            "mae": None if mae is None else round(mae, 2),
            "status": status,
        })
    total = len(samples)
    if scored_total == 0:
        overall = "PENDING"
    elif scored_total < total:
        overall = "INCOMPLETE"
    elif any(d["status"] != "PASS" for d in dim_results):
        overall = "WARN"
    else:
        overall = "PASS"
    low = [d for d in dim_results if d["status"] in ("WARN", "INCOMPLETE")]
    result = {
        "generated": datetime.date.today().isoformat(),
        "status": overall,
        "study": data.get("study", "H4 WP-5.4 评分–人工一致性"),
        "annotation_status": data.get("status"),
        "human_confirmation_note": data.get("human_confirmation_note", ""),
        "reviewers": sorted(reviewers),
        "thresholds": data.get("thresholds", {}),
        "counts": {
            "total_samples": total,
            "scored_samples": scored_total,
            "pending_samples": total - scored_total,
            "dimensions": len(dim_results),
            "dimensions_pass": sum(1 for d in dim_results if d["status"] == "PASS"),
            "dimensions_warn": sum(1 for d in dim_results if d["status"] == "WARN"),
            "dimensions_pending": sum(1 for d in dim_results if d["status"] == "PENDING"),
            "dimensions_incomplete": sum(1 for d in dim_results if d["status"] == "INCOMPLETE"),
        },
        "dimensions": dim_results,
        "low_consistency_dimensions": low,
        "samples": detail_samples,
    }
    return result


def render_sample_md(data):
    lines = [
        "# H4 WP-5.4 评分一致性抽样框",
        "",
        f"> 生成日期：{data['generated']}",
        f"> 状态：{data['status']}",
        f"> 抽样：{data['sampling']['dimensions']} 维 × 目标 {data['sampling'].get('target_per_dimension', data['sampling'].get('per_dimension', 3))} 项目 = {len(data['samples'])} 条",
        f"> 方法：{data['sampling']['method']}",
        "> 评分方式：人工评审填写 `human_score`（0–100）、`reviewer`、`review_notes`；工具分已给出。",
        "> 门禁：Spearman ρ ≥ 0.70 且 ±10 分一致率 ≥ 80%。",
        "",
        "## 样本明细（待人工评分）",
        "",
        "| sample_id | 维度 | 引擎 | 项目 | 类型 | 选取方式 | 工具分 | 人工分 | 评审者 |",
        "|---|---|---|---|---|---|---:|---:|---|",
    ]
    for s in data["samples"]:
        lines.append(
            f"| `{s['sample_id']}` | {s['dimension_name']} | {s['engine']} | {s['project']} "
            f"| {s.get('kind', 'real')} | {s['selection']} | {s['tool_score']} |  |  |"
        )
    lines += [
        "",
        "## 使用说明",
        "",
        "1. 两名评审（或 1 名评审 + 仲裁）在不知道工具分的情况下独立填写 `human_score`；",
        "2. 完成后保存 UTF-8 JSON，运行：",
        "   `python scripts/wp5_consistency.py --input docs/zh/计划/H4-WP5评分一致性抽样.json`",
        "3. 未填写人工分时只输出 `PENDING`，禁止伪造一致性结论。",
    ]
    return "\n".join(lines) + "\n"


def render_report_md(res):
    c = res["counts"]
    lines = [
        "# H4 WP-5.4 评分–人工一致性报告",
        "",
        f"> 生成日期：{res['generated']}",
        f"> 状态：**{res['status']}**（已评分 {c['scored_samples']}/{c['total_samples']}）",
        f"> 评审者：{', '.join(res['reviewers']) if res['reviewers'] else '待填写'}",
        f"> 阈值：Spearman ρ ≥ {res['thresholds'].get('spearman_min', SPEARMAN_MIN)}；"
        f"±10 分一致率 ≥ {res['thresholds'].get('within10_min', WITHIN10_MIN)}",
        *([f"> 评分说明：{res['human_confirmation_note']}"] if res.get('human_confirmation_note') else []),
        "",
        "## 1. 汇总",
        "",
        f"- 样本总数：{c['total_samples']}（{c['dimensions']} 维，目标每维 5 项，端点+随机非端点）",
        f"- 已评分：{c['scored_samples']}；待评分：{c['pending_samples']}",
        f"- 维度状态：PASS={c['dimensions_pass']}，WARN={c['dimensions_warn']}，INCOMPLETE={c.get('dimensions_incomplete', 0)}，PENDING={c['dimensions_pending']}",
        "",
        "## 2. 分维度指标",
        "",
        "| 维度 | 引擎 | n | Spearman ρ | Kendall τ-b | ICC(2,1) | ±10 分一致率 | MAE | 状态 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for d in res["dimensions"]:
        def fmt(v, pct=False):
            if v is None:
                return "-"
            return f"{v*100:.1f}%" if pct else f"{v:.3f}" if isinstance(v, float) and abs(v) < 10 else str(v)
        lines.append(
            f"| {d['dimension_name']} | {d['engine']} | {d['n']}/{d['n_expected']} "
            f"| {fmt(d['spearman_rho'])} | {fmt(d['kendall_tau_b'])} | {fmt(d['icc_2_1'])} "
            f"| {fmt(d['within10_rate'], pct=True)} | {fmt(d['mae'])} | {d['status']} |"
        )
    lines += ["", "## 3. 低一致维度与动作", ""]
    if not res["low_consistency_dimensions"]:
        lines.append("- 当前无 WARN/INCOMPLETE 维度（或全部尚未评分，待完成后重算）。")
    else:
        for d in res["low_consistency_dimensions"]:
            lines.append(
                f"- **{d['dimension_name']}**（{d['dimension_id']}，{d['engine']}）："
                f"状态={d['status']}，n={d['n']}；"
                f"需检查人工评分依据、工具规则误报/漏报与阈值适用性，并登记改进行动。"
            )
    lines += [
        "",
        "## 4. 口径与限制",
        "",
        "- `PENDING`：人工评分未完成，不输出通过结论；",
        "- `INCOMPLETE`：部分样本缺人工分；只按已配对样本计算但不可作为正式结论；",
        "- `WARN`：至少一个维度 Spearman ρ <0.70 或 ±10 分一致率 <80%；",
        "- `PASS`：全部样本已评分且所有维度达到阈值；",
        "- ICC(2,1) 当前将工具分与主人工分作为两位评分者（两列）计算；若有多名评审，建议在明细中保留各自分数并扩展多列 ICC；",
        "- ±10 分一致率与 MAE 使用原始 0–100 分；Spearman/Kendall 对排序敏感，恒定分数时返回 `-`；",
        "- 若人工评分由审核人确认 AI 建议分得到，属于 AI 锚定/非盲评分，一致性系数可能被高估，应在威胁效度报告中披露。",
        "",
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build-sample", action="store_true")
    ap.add_argument("--input", default=str(SAMPLE_JSON))
    ap.add_argument("--out-dir", default=str(PLAN_DIR))
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.build_sample:
        old_path = out_dir / "H4-WP5评分一致性抽样.json"
        existing = _load_json(old_path) if old_path.exists() else None
        data = build_sample_frame(existing=existing)
        jp = out_dir / "H4-WP5评分一致性抽样.json"
        mp = out_dir / "H4-WP5评分一致性抽样.md"
        jp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        mp.write_text(render_sample_md(data), encoding="utf-8")
        print(f"sample: {jp} ({len(data['samples'])} samples)")
        return
    data = _load_json(args.input)
    res = evaluate(data)
    dj = out_dir / "H4-WP5评分一致性明细.json"
    rm = out_dir / "H4-WP5评分一致性报告.md"
    dj.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rm.write_text(render_report_md(res), encoding="utf-8")
    print(f"detail: {dj}")
    print(f"report: {rm}")
    print(f"status={res['status']} scored={res['counts']['scored_samples']}/{res['counts']['total_samples']}")


if __name__ == "__main__":
    main()
