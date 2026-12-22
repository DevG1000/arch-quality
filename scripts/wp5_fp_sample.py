#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_fp_sample.py — 生成 WP-5.3 BRL-CAD + FreeCAD 假阳性抽检样本。

数据来源：
- standard: tests/regression/snapshots/standard_{brl_cad,freecad_cam}.json
- multilang: docs/zh/计划/baseline_data/h3_pre_norm_{brl_cad,freecad_src}.json raw.mlr_violations
- template: tests/regression/snapshots/tpl_{brl_cad,freecad}.json
- geometry: tests/regression/snapshots/gcs_freecad.json
- anti_corruption: tests/regression/snapshots/acl_freecad.json
- fossil: tests/regression/snapshots/fossil_brl_cad.json

输出：
- docs/zh/计划/H4-WP5假阳性抽检样本.json
- docs/zh/计划/H4-WP5假阳性抽检样本.md
"""
import argparse
import datetime
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261222
LIMIT_PER_PROJECT_ENGINE = 20

PROJECTS = {
    "BRL-CAD": r"D:\opensource\BRL-CAD",
    "FreeCAD": r"D:\opensource\FreeCAD",
}

SAR_META = {
    "SAR-001": ("模块化失衡", "MEDIUM", "WARNING"),
    "SAR-002": ("高耦合", "MEDIUM", "WARNING"),
    "SAR-003": ("低内聚", "MEDIUM", "WARNING"),
    "SAR-004": ("高复杂度", "HIGH", "WARNING"),
    "SAR-005": ("测试覆盖不足", "MEDIUM", "WARNING"),
    "SAR-006": ("God Class", "HIGH", "WARNING"),
    "SAR-007": ("Long Method", "MEDIUM", "WARNING"),
    "SAR-008": ("分层依赖方向违反", "MEDIUM", "WARNING"),
    "SAR-009": ("接口膨胀", "LOW", "INFO"),
    "SAR-010": ("文档缺失", "HIGH", "WARNING"),
    "SAR-011": ("依赖严重过时", "HIGH", "ERROR"),
    "SAR-012": ("项目不活跃", "HIGH", "ERROR"),
}


def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _core(severity, output_level, confirmed=False):
    return (str(severity or "").upper() == "HIGH"
            or str(output_level or "").upper() == "ERROR"
            or bool(confirmed))


def _extract_file(detail):
    if not isinstance(detail, str):
        return None
    # 常见 detail 形如 "src/foo.tcl: 52 处 ..." 或 "path\file.cpp: ..."
    m = re.match(r"^\s*([^:\n]+?)(?::\s|:\d|\s+\()", detail)
    if m:
        cand = m.group(1).strip()
        if "." in cand:
            return cand
    return None


def _rr_select(items, limit, rng):
    """按 rule 分组轮转抽样，尽量覆盖不同规则。"""
    if len(items) <= limit:
        return list(items)
    core = [x for x in items if x.get("core_rule")]
    other = [x for x in items if not x.get("core_rule")]
    chosen = []

    def groups(seq):
        out = {}
        for x in seq:
            out.setdefault(x.get("rule") or "?", []).append(x)
        for g in out.values():
            rng.shuffle(g)
        return [out[k] for k in sorted(out)]

    for pool in (core, other):
        gs = groups(pool)
        idx = 0
        while len(chosen) < limit and any(idx < len(g) for g in gs):
            for g in gs:
                if idx < len(g) and len(chosen) < limit:
                    chosen.append(g[idx])
            idx += 1
        if len(chosen) >= limit:
            break
    return chosen


def _sample(project, engine, rule, name, severity, output_level, count,
            detail, unit_type, core=None, candidate=False, confirmed=False,
            file=None):
    return {
        "sample_id": "",
        "project": project,
        "project_root": PROJECTS.get(project, ""),
        "engine": engine,
        "rule": rule,
        "name": name or rule,
        "severity": severity or "UNKNOWN",
        "output_level": output_level or "UNKNOWN",
        "count": int(count or 1),
        "core_rule": _core(severity, output_level, confirmed) if core is None else bool(core),
        "candidate": bool(candidate),
        "confirmed": bool(confirmed),
        "unit_type": unit_type,
        "file": file,
        "detail": detail or "",
        "label": None,          # TP / FP / UNCERTAIN，待人工标注
        "reviewer": None,
        "reason": None,
    }


def _from_standard(project, snap):
    d = _load(snap)
    out = []
    for rule, count in (d.get("sar_violations") or {}).items():
        name, sev, outlvl = SAR_META.get(rule, (rule, "UNKNOWN", "UNKNOWN"))
        out.append(_sample(project, "standard", rule, name, sev, outlvl, count,
                           f"{rule} aggregate count={count}（规则级快照；人工复核需抽样项目文件）",
                           "rule_project"))
    return out


def _from_multilang(project, raw_path):
    d = _load(raw_path).get("raw", {})
    out = []
    for v in d.get("mlr_violations") or []:
        detail = v.get("detail") or ""
        out.append(_sample(project, "multilang", v.get("rule"), v.get("name"),
                           v.get("severity"), v.get("output_level", "WARNING"),
                           v.get("count", 1), detail, "violation_detail",
                           candidate=bool(v.get("candidate")),
                           confirmed=bool(v.get("confirmed")),
                           file=_extract_file(detail)))
    return out


def _from_template(project, snap):
    d = _load(snap)
    out = []
    for key, count in (d.get("mlr_violations") or {}).items():
        parts = key.split("|")
        rule = parts[0].split("+")[0]
        sev = parts[1] if len(parts) > 1 else "UNKNOWN"
        outlvl = parts[2] if len(parts) > 2 else "UNKNOWN"
        out.append(_sample(project, "template", rule, rule, sev, outlvl, count,
                           f"{key} aggregate count={count}（规则级快照；需抽样文件复核）",
                           "rule_project"))
    return out


def _from_list_snapshot(project, engine, snap, key):
    d = _load(snap)
    out = []
    for v in d.get(key) or []:
        out.append(_sample(project, engine, v.get("rule"), v.get("name"),
                           v.get("severity"), v.get("output_level"),
                           v.get("count", 1), v.get("detail", ""), "rule_project",
                           candidate=bool(v.get("candidate")),
                           confirmed=bool(v.get("confirmed"))))
    return out


def _from_fossil(project, snap):
    d = _load(snap)
    out = []
    for v in d.get("violations") or []:
        out.append(_sample(project, "fossil", v.get("rule"), v.get("rule"),
                           v.get("severity", "UNKNOWN"), v.get("output_level"),
                           v.get("count", 1),
                           f"{v.get('rule')} aggregate count={v.get('count', 1)}（规则级快照）",
                           "rule_project",
                           candidate=bool(v.get("candidate")),
                           confirmed=bool(v.get("confirmed"))))
    return out


def collect(root=ROOT):
    samples = []
    availability = []

    def add(project, engine, items):
        availability.append({"project": project, "engine": engine, "status": "present",
                             "raw_samples": len(items)})
        samples.extend(items)

    # standard
    for project, rel in [("BRL-CAD", "tests/regression/snapshots/standard_brl_cad.json"),
                         ("FreeCAD", "tests/regression/snapshots/standard_freecad_cam.json")]:
        add(project, "standard", _from_standard(project, os.path.join(root, rel)))
    # multilang
    for project, rel in [("BRL-CAD", "docs/zh/计划/baseline_data/h3_pre_norm_brl_cad.json"),
                         ("FreeCAD", "docs/zh/计划/baseline_data/h3_pre_norm_freecad_src.json")]:
        add(project, "multilang", _from_multilang(project, os.path.join(root, rel)))
    # template
    for project, rel in [("BRL-CAD", "tests/regression/snapshots/tpl_brl_cad.json"),
                         ("FreeCAD", "tests/regression/snapshots/tpl_freecad.json")]:
        add(project, "template", _from_template(project, os.path.join(root, rel)))
    # geometry / anti (FreeCAD only)
    add("FreeCAD", "geometry_consistency",
        _from_list_snapshot("FreeCAD", "geometry_consistency",
                            os.path.join(root, "tests/regression/snapshots/gcs_freecad.json"),
                            "gcs_violations"))
    add("FreeCAD", "anti_corruption",
        _from_list_snapshot("FreeCAD", "anti_corruption",
                            os.path.join(root, "tests/regression/snapshots/acl_freecad.json"),
                            "acl_violations"))
    # fossil (BRL-CAD only)
    add("BRL-CAD", "fossil",
        _from_fossil("BRL-CAD", os.path.join(root, "tests/regression/snapshots/fossil_brl_cad.json")))

    # 缺失/不适用引擎
    present = {(a["project"], a["engine"]) for a in availability}
    for project in PROJECTS:
        for engine in ("numerical", "solver_physics", "hpc"):
            if (project, engine) not in present:
                availability.append({"project": project, "engine": engine,
                                     "status": "not_available",
                                     "reason": "BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样"})

    # 每个 project×engine 限 20；rule-level 条目通常全保留
    rng = random.Random(SEED)
    selected = []
    by_pe = {}
    for s in samples:
        by_pe.setdefault((s["project"], s["engine"]), []).append(s)
    for (project, engine), items in sorted(by_pe.items()):
        picked = _rr_select(items, LIMIT_PER_PROJECT_ENGINE, rng)
        for i, s in enumerate(picked, 1):
            s["sample_id"] = f"{project}/{engine}/{s['rule']}/{i:02d}"
            selected.append(s)

    summary = {
        "total_samples": len(selected),
        "core_samples": sum(1 for s in selected if s["core_rule"]),
        "by_engine": {},
        "by_project": {},
        "availability": availability,
    }
    for s in selected:
        summary["by_engine"][s["engine"]] = summary["by_engine"].get(s["engine"], 0) + 1
        summary["by_project"][s["project"]] = summary["by_project"].get(s["project"], 0) + 1

    return {
        "generated": datetime.date.today().isoformat(),
        "seed": SEED,
        "limit_per_project_engine": LIMIT_PER_PROJECT_ENGINE,
        "core_rule_definition": "severity=HIGH 或 output_level=ERROR 或 confirmed=true",
        "target_fp": "核心规则 FP <= 10%",
        "annotation_status": "pending_human_review",
        "summary": summary,
        "samples": selected,
    }


def render_md(data):
    s = data["summary"]
    lines = [
        "# H4 WP-5.3 假阳性抽检样本清单",
        "",
        f"> 生成日期：{data['generated']}",
        "> 脚本：`scripts/wp5_fp_sample.py`",
        f"> 种子：{data['seed']}；每 project×engine 上限：{data['limit_per_project_engine']}",
        f"> 核心规则定义：{data['core_rule_definition']}",
        f"> 目标：{data['target_fp']}；标注状态：{data['annotation_status']}",
        "",
        "## 1. 样本汇总",
        "",
        f"- 总样本：{s['total_samples']}",
        f"- 核心规则样本：{s['core_samples']}",
        f"- 按项目：{json.dumps(s['by_project'], ensure_ascii=False)}",
        f"- 按引擎：{json.dumps(s['by_engine'], ensure_ascii=False)}",
        "",
        "## 2. 来源可用性",
        "",
        "| 项目 | 引擎 | 状态 | 原始条目 | 说明 |",
        "|------|------|------|--------:|------|",
    ]
    for a in s["availability"]:
        lines.append(
            f"| {a['project']} | {a['engine']} | {a['status']} "
            f"| {a.get('raw_samples', '-')} | {a.get('reason', '')} |"
        )
    lines += [
        "",
        "## 3. 样本列表（按引擎/规则）",
        "",
    ]
    by_engine = {}
    for x in data["samples"]:
        by_engine.setdefault(x["engine"], []).append(x)
    for engine in sorted(by_engine):
        items = by_engine[engine]
        lines += [f"### {engine}（{len(items)}）", "",
                  "| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |",
                  "|-----------|------|------|------|-----:|:---:|------|"]
        for x in items:
            lines.append(
                f"| {x['sample_id']} | {x['rule']} | {x['project']} "
                f"| {x['severity']}/{x['output_level']} | {x['count']} "
                f"| {'Y' if x['core_rule'] else 'N'} | {x['unit_type']} |"
            )
        lines.append("")
    lines += [
        "## 4. 人工标注说明",
        "",
        "- 标注文件：在 JSON 的每条 sample 中填写 `label`（TP / FP / UNCERTAIN）、`reviewer`、`reason`；",
        "- 汇总与 FP 计算：`python scripts/wp5_fp_score.py --input <annotated.json>`；",
        "- 不修改模型/阈值；如 FP >10%，在 `H4-WP5假阳性研究报告.md` 记录校准动作。",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate WP-5.3 FP sample frame")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "zh", "计划"))
    args = ap.parse_args(argv)
    data = collect()
    os.makedirs(args.out_dir, exist_ok=True)
    jp = os.path.join(args.out_dir, "H4-WP5假阳性抽检样本.json")
    mp = os.path.join(args.out_dir, "H4-WP5假阳性抽检样本.md")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(render_md(data))
    print(f"samples: {jp}")
    print(f"report:  {mp}")
    print(f"total={data['summary']['total_samples']} core={data['summary']['core_samples']} "
          f"engines={data['summary']['by_engine']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
