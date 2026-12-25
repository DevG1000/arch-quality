#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_fp_sample.py — 生成 WP-5.3 BRL-CAD + FreeCAD 假阳性抽检样本。

数据来源：
- 综合原始报告：docs/zh/计划/baseline_data/h3_pre_norm_{brl_cad,freecad_src}.json
  其 raw.mlr_violations 实际包含全部前缀（MLR/TPL/SAR/NVR/MPR/GCS/ACL），
  本脚本按 rule 前缀重新归属引擎，避免把其他引擎误标为 multilang。
- fossil：tests/regression/snapshots/fossil_brl_cad.json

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
RAW_FILES = {
    "BRL-CAD": "docs/zh/计划/baseline_data/h3_pre_norm_brl_cad.json",
    "FreeCAD": "docs/zh/计划/baseline_data/h3_pre_norm_freecad_src.json",
}
PREFIX_ENGINE = {
    "SAR": "standard",
    "MLR": "multilang",
    "TPL": "template",
    "NVR": "numerical",
    "MPR": "solver_physics",
    "GCS": "geometry_consistency",
    "ACL": "anti_corruption",
    "HPC": "hpc",
    "FOS": "fossil",
}
ENGINE_NAMES = {
    "standard": "标准架构", "multilang": "多语言混合依赖", "template": "模板元编程",
    "numerical": "数值精度", "solver_physics": "求解器物理场",
    "geometry_consistency": "几何一致性", "anti_corruption": "外部内核防腐",
    "hpc": "并行异构计算", "fossil": "化石代码",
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
    m = re.match(r"^\s*([^:\n]+?)(?::\s|:\d|\s+\()", detail)
    if m:
        cand = m.group(1).strip()
        if "." in cand and not cand.startswith("发现"):
            return cand
    return None


def _sample(project, engine, rule, name, severity, output_level, count,
            detail, unit_type, candidate=False, confirmed=False, file=None,
            source=""):
    return {
        "sample_id": "",
        "project": project,
        "project_root": PROJECTS.get(project, ""),
        "engine": engine,
        "engine_name": ENGINE_NAMES.get(engine, engine),
        "rule": rule,
        "name": name or rule,
        "severity": severity or "UNKNOWN",
        "output_level": output_level or "UNKNOWN",
        "count": int(count or 1),
        "core_rule": _core(severity, output_level, confirmed),
        "candidate": bool(candidate),
        "confirmed": bool(confirmed),
        "unit_type": unit_type,
        "file": file,
        "detail": detail or "",
        "source": source,
        "label": None,
        "reviewer": None,
        "reason": None,
    }


def _from_raw(project, raw_path, root):
    path = os.path.join(root, raw_path)
    raw = _load(path).get("raw", {})
    out = []
    for v in raw.get("mlr_violations") or []:
        rule = str(v.get("rule") or "")
        prefix = rule.split("-", 1)[0]
        engine = PREFIX_ENGINE.get(prefix)
        if not engine:
            continue
        detail = str(v.get("detail") or "")
        file = _extract_file(detail)
        out.append(_sample(
            project, engine, rule, v.get("name"), v.get("severity"),
            v.get("output_level", "WARNING"), v.get("count", 1), detail,
            "violation_detail" if file else "rule_project",
            candidate=bool(v.get("candidate")), confirmed=bool(v.get("confirmed")),
            file=file, source=raw_path,
        ))
    return out


def _from_fossil(project, root):
    path = os.path.join(root, "tests/regression/snapshots/fossil_brl_cad.json")
    d = _load(path)
    out = []
    for v in d.get("violations") or []:
        out.append(_sample(
            project, "fossil", v.get("rule"), v.get("rule"), v.get("severity", "UNKNOWN"),
            v.get("output_level"), v.get("count", 1),
            f"{v.get('rule')} aggregate count={v.get('count', 1)}（规则级快照）",
            "rule_project", candidate=bool(v.get("candidate")),
            confirmed=bool(v.get("confirmed")),
            source="tests/regression/snapshots/fossil_brl_cad.json",
        ))
    return out


def _rr_select(items, limit, rng, include_all_core=False):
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

    if include_all_core:
        # fresh/最终复核：所有核心规则 finding 全量纳入；非核心按 limit 剩余额度补足
        gs_core = groups(core)
        idx = 0
        while any(idx < len(g) for g in gs_core):
            for g in gs_core:
                if idx < len(g):
                    chosen.append(g[idx])
            idx += 1
        remaining = max(0, limit - len(chosen))
        if remaining > 0 and other:
            gs_other = groups(other)
            idx = 0
            while remaining > 0 and any(idx < len(g) for g in gs_other):
                for g in gs_other:
                    if remaining <= 0:
                        break
                    if idx < len(g):
                        chosen.append(g[idx])
                        remaining -= 1
                idx += 1
        return chosen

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


def collect(root=ROOT, seed=SEED, raw_files=None, limit=LIMIT_PER_PROJECT_ENGINE,
            include_all_core=False):
    raw_files = raw_files or RAW_FILES
    raw_samples = []
    for project, rel in raw_files.items():
        raw_samples.extend(_from_raw(project, rel, root))
    # 旧 h3 基线不含 FOS；若当前全量报告已包含 FOS 则不重复追加快照
    if not any(x.get("engine") == "fossil" for x in raw_samples):
        raw_samples.extend(_from_fossil("BRL-CAD", root))

    # 可用性矩阵
    availability = []
    present = set()
    by_pe = {}
    for s in raw_samples:
        key = (s["project"], s["engine"])
        by_pe.setdefault(key, []).append(s)
        present.add(key)
    all_engines = ["standard", "multilang", "template", "numerical", "solver_physics",
                   "geometry_consistency", "anti_corruption", "hpc", "fossil"]
    for project in PROJECTS:
        for engine in all_engines:
            items = by_pe.get((project, engine))
            if items:
                availability.append({
                    "project": project, "engine": engine, "status": "present",
                    "raw_samples": len(items),
                    "source": items[0].get("source", ""),
                })
            else:
                availability.append({
                    "project": project, "engine": engine, "status": "not_available",
                    "raw_samples": 0,
                    "reason": "该项目的综合原始报告/快照未产出此引擎违规（按 N/A 处理）",
                })

    rng = random.Random(seed)
    selected = []
    for (project, engine), items in sorted(by_pe.items()):
        picked = _rr_select(items, limit, rng, include_all_core=include_all_core)
        for i, s in enumerate(picked, 1):
            s["sample_id"] = f"{project}/{engine}/{s['rule']}/{i:02d}"
            selected.append(s)

    summary = {
        "total_samples": len(selected),
        "core_samples": sum(1 for s in selected if s["core_rule"]),
        "by_engine": {},
        "by_project": {},
        "by_project_engine": {},
        "availability": availability,
    }
    for s in selected:
        summary["by_engine"][s["engine"]] = summary["by_engine"].get(s["engine"], 0) + 1
        summary["by_project"][s["project"]] = summary["by_project"].get(s["project"], 0) + 1
        key = f"{s['project']}/{s['engine']}"
        summary["by_project_engine"][key] = summary["by_project_engine"].get(key, 0) + 1

    return {
        "generated": datetime.date.today().isoformat(),
        "seed": seed,
        "limit_per_project_engine": limit,
        "all_core": bool(include_all_core),
        "core_rule_definition": "severity=HIGH 或 output_level=ERROR 或 confirmed=true",
        "target_fp": "核心规则 FP <= 10%",
        "annotation_status": "pending_human_review",
        "source_note": (
            f"输入原始报告：{', '.join(raw_files.values())}；按 rule 前缀归属引擎；"
            + ("核心规则全量纳入（all_core=true）；" if include_all_core else "")
            + ("fossil 来自 BRL-CAD 回归快照。" if not any(
                x.get("engine") == "fossil" for x in raw_samples) else "fossil 来自当前综合原始报告。")
        ),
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
        f"> 种子：{data['seed']}；每 project×engine 上限：{data['limit_per_project_engine']}；核心全量：{data.get('all_core', False)}",
        f"> 核心规则定义：{data['core_rule_definition']}",
        f"> 目标：{data['target_fp']}；标注状态：{data['annotation_status']}",
        f"> 来源：{data['source_note']}",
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
        "| 项目 | 引擎 | 状态 | 原始条目 | 说明/来源 |",
        "|------|------|------|--------:|-----------|",
    ]
    for a in s["availability"]:
        lines.append(
            f"| {a['project']} | {a['engine']} | {a['status']} "
            f"| {a.get('raw_samples', '-')} | {a.get('source') or a.get('reason', '')} |"
        )
    lines += ["", "## 3. 样本列表（按引擎/规则）", ""]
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
        "- 在 JSON 每条 sample 填写 `label`（TP / FP / UNCERTAIN）、`reviewer`、`reason`；",
        "- 汇总与 FP 计算：`python scripts/wp5_fp_score.py --input <annotated.json>`；",
        "- 不修改模型/阈值；如核心规则 FP >10%，在 `H4-WP5假阳性研究报告.md` 记录校准动作。",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate WP-5.3 FP sample frame")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "zh", "计划"))
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--limit", type=int, default=LIMIT_PER_PROJECT_ENGINE)
    ap.add_argument("--raw-prefix", default="",
                    help="baseline_data 中原始报告前缀；例 h4_wp53_final -> h4_wp53_final_brl_cad.json")
    ap.add_argument("--out-prefix", default="H4-WP5假阳性抽检样本",
                    help="输出文件前缀，默认旧行为 H4-WP5假阳性抽检样本")
    ap.add_argument("--all-core", action="store_true",
                    help="核心规则 finding 全量纳入，不受每 project×engine limit 截断")
    args = ap.parse_args(argv)
    raw_files = None
    if args.raw_prefix:
        pfx = args.raw_prefix
        raw_files = {
            "BRL-CAD": f"docs/zh/计划/baseline_data/{pfx}_brl_cad.json",
            "FreeCAD": f"docs/zh/计划/baseline_data/{pfx}_freecad_src.json",
        }
    data = collect(root=ROOT, seed=args.seed, raw_files=raw_files,
                   limit=args.limit, include_all_core=args.all_core)
    os.makedirs(args.out_dir, exist_ok=True)
    jp = os.path.join(args.out_dir, args.out_prefix + ".json")
    mp = os.path.join(args.out_dir, args.out_prefix + ".md")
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
