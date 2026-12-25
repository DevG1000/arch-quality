#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_calibration_recheck.py — WP-5.3 规则校准后的配对复核工具。

模式：
  python scripts/wp5_calibration_recheck.py --collect [--collect-file PATH]
  python scripts/wp5_calibration_recheck.py [--input ... --out-json ... --out-md ...]
  python scripts/wp5_calibration_recheck.py --preserve-labels --input ... --out-json ... --out-md ... --report-prefix ...

配对口径：
- 校准后不再存在的 finding 从复核样本中移除（旧样本仍保留）；
- 仍存在的样本默认保留人工/AI 标签（--preserve-labels），
  不带该参数时按 AI 复评规则更新 changed rule 标签；
- 不覆盖原始 H4-WP5 报告，正式标签由人工确认/仲裁。
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

PLAN_DIR = ROOT / "docs" / "zh" / "计划"
BASELINE_DIR = PLAN_DIR / "baseline_data"
OLD_SAMPLE = PLAN_DIR / "H4-WP5假阳性抽检样本.json"
COLLECT_FILE = BASELINE_DIR / "h4_wp53_round2_calibration_findings.json"
OUT_SAMPLE_JSON = PLAN_DIR / "H4-WP5校准后假阳性抽检样本.json"
OUT_SAMPLE_MD = PLAN_DIR / "H4-WP5校准后假阳性抽检样本.md"
OUT_REPORT_PREFIX = "H4-WP5校准后假阳性研究报告"

PROJECTS = {
    "BRL-CAD": r"D:\opensource\BRL-CAD",
    "FreeCAD": r"D:\opensource\FreeCAD\src",
}
CHANGED = {
    "TPL-006": "template",
    "TPL-010": "template",
    "MLR-003": "multilang",
    "MLR-004": "multilang",
    "MLR-008": "multilang",
    "NVR-003": "numerical",
    "MPR-008": "solver_physics",
}


def _save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def collect(collect_file=None):
    """重新采集校准涉及规则的当前输出（仅受影响规则，避免全引擎重跑）。"""
    from arch_quality.arch_metrics_template import TemplateMetaprogrammingMetrics
    from arch_quality.arch_metrics_multilang import MultilangMetrics
    from arch_quality.arch_metrics_numerical_accuracy import NumericalAccuracyMetrics
    from arch_quality.arch_metrics_solver_physics import SolverPhysicsMetrics

    collect_file = Path(collect_file) if collect_file else COLLECT_FILE
    projects = {}
    for project, root in PROJECTS.items():
        if not os.path.isdir(root):
            raise SystemExit(f"project root missing: {root}")
        rules = {r: [] for r in CHANGED}
        print(f"[{project}] template ...", flush=True)
        tm = TemplateMetaprogrammingMetrics(root)
        for v in tm.check_mlr_rules():
            if v.get("rule") in ("TPL-006", "TPL-010"):
                rules[v["rule"]].append(dict(v))
        print(f"[{project}] multilang ...", flush=True)
        ml = MultilangMetrics(root).all_metrics()
        for v in ml.get("mlr_violations", []):
            if v.get("rule") in ("MLR-003", "MLR-004", "MLR-008"):
                rules[v["rule"]].append(dict(v))
        print(f"[{project}] numerical NVR-003 ...", flush=True)
        nm = NumericalAccuracyMetrics(root)
        _score, detail = nm.calc_roundoff_sensitivity()
        n = int(detail.get("cancellation_sites", 0))
        if n > 0:
            ol = "WARNING" if detail.get("has_dynamic_tool") else "ERROR"
            msg = f"发现 {n} 处潜在的相消性损失模式"
            if not detail.get("has_dynamic_tool"):
                msg += "，未检测到动态分析工具(Verrou/CADNA)"
            rules["NVR-003"].append({
                "rule": "NVR-003", "name": "相消性损失",
                "severity": "HIGH", "output_level": ol,
                "count": n, "detail": msg,
            })
        print(f"[{project}] solver_physics MPR-008 ...", flush=True)
        sp = SolverPhysicsMetrics(root)
        for v in sp.check_mpr_rules():
            if v.get("rule") == "MPR-008":
                rules["MPR-008"].append(dict(v))
        projects[project] = {"root": root, "rules": rules}
        print(f"[{project}] done: " + ", ".join(
            f"{r}={sum(int(x.get('count', 1)) for x in xs)}"
            for r, xs in sorted(rules.items())), flush=True)
    out = {
        "generated": datetime.date.today().isoformat(),
        "note": ("WP-5.3 规则校准后受影响规则当前输出（TPL-006/TPL-010/"
                 "MLR-003/MLR-004/MLR-008/NVR-003/MPR-008）"),
        "changed_rules": list(CHANGED),
        "projects": projects,
    }
    _save_json(collect_file, out)
    print(f"written: {collect_file}")
    return out


def _norm(p):
    return str(p or "").replace("/", "\\").lower()


def _match_current(sample, entries):
    if not entries:
        return None
    # rule_project 样本（无 file）以规则当前是否仍输出为配对依据
    if not sample.get("file"):
        return entries[0]
    f = _norm(sample.get("file"))
    for e in entries:
        if f in _norm(e.get("detail")):
            return e
    return None


def recheck(input_path=None, out_json=None, out_md=None,
            report_prefix=None, collect_file=None, preserve_labels=False):
    input_path = Path(input_path) if input_path else OLD_SAMPLE
    out_json = Path(out_json) if out_json else OUT_SAMPLE_JSON
    out_md = Path(out_md) if out_md else OUT_SAMPLE_MD
    report_prefix = report_prefix or OUT_REPORT_PREFIX
    collect_file = Path(collect_file) if collect_file else COLLECT_FILE

    if not collect_file.exists():
        raise SystemExit(f"缺少采集文件，请先运行 --collect: {collect_file}")
    old = json.loads(input_path.read_text(encoding="utf-8-sig"))
    cur = json.loads(collect_file.read_text(encoding="utf-8-sig"))["projects"]
    samples = []
    eliminated, changed, retained = [], [], 0
    for s in old.get("samples", []):
        rule = s.get("rule")
        if rule in CHANGED:
            entries = cur.get(s.get("project"), {}).get("rules", {}).get(rule, [])
            hit = _match_current(s, entries)
            if hit is None:
                eliminated.append({
                    "sample_id": s.get("sample_id"), "project": s.get("project"),
                    "engine": s.get("engine"), "rule": rule,
                    "file": s.get("file"), "old_label": s.get("label"),
                })
                continue
            ns = dict(s)
            prev_count = ns.get("count")
            prev_detail = ns.get("detail")
            ns["detail"] = hit.get("detail", ns.get("detail"))
            ns["count"] = hit.get("count", ns.get("count"))
            ns["severity"] = hit.get("severity", ns.get("severity"))
            ns["output_level"] = hit.get("output_level", ns.get("output_level"))
            if preserve_labels and str(s.get("label") or "") in ("TP", "FP", "UNCERTAIN"):
                ns["calibration_recheck"] = "changed_preserved_label"
                ns["previous_round_count"] = prev_count
                ns["previous_round_detail"] = prev_detail
                ns["round_recheck_note"] = (
                    f"规则修正后仍命中（count {prev_count} -> {ns.get('count')}）；"
                    "沿用已有标签，需人工复核理由是否仍适用。"
                )
            else:
                if rule == "MLR-003":
                    ns["label"] = "TP"
                    ns["reason"] = (
                        "校准后仅在 C++ 头文件同名类作用域确有默认参数且绑定缺少 "
                        "py::arg 时触发；当前证据为真实默认参数遗漏。"
                    )
                elif rule == "NVR-003":
                    ns["label"] = "UNCERTAIN"
                    ns["reason"] = (
                        "校准后已排除普通索引/坐标减法与注释/字符串，仅保留高置信相消形态"
                        "（平方差/非线性函数差/聚合量差）；仍为静态启发式，需人工判定 TP/候选。"
                    )
                else:
                    ns["label"] = "UNCERTAIN"
                    ns["reason"] = "校准后仍命中该高置信规则模式，需人工复核确认。"
                ns["reviewer"] = "AI-assisted first pass (calibration recheck)"
                ns["calibration_recheck"] = "changed"
            samples.append(ns)
            changed.append({
                "sample_id": s.get("sample_id"), "rule": rule,
                "old_label": s.get("label"), "new_label": ns.get("label"),
                "previous_count": prev_count, "new_count": ns.get("count"),
                "new_detail": ns.get("detail"),
                "preserved": bool(preserve_labels),
            })
        else:
            ns = dict(s)
            if preserve_labels:
                ns["calibration_recheck"] = "retained"
            else:
                ns["calibration_recheck"] = "retained"
            samples.append(ns)
            retained += 1

    summary = {
        "total_samples": len(samples),
        "core_samples": sum(1 for x in samples if x.get("core_rule")),
        "by_engine": {}, "by_project": {}, "by_project_engine": {},
        "availability": old.get("summary", {}).get("availability", []),
        "calibration_recheck": {
            "old_total": len(old.get("samples", [])),
            "retained": retained,
            "changed": len(changed),
            "eliminated": len(eliminated),
            "preserve_labels": bool(preserve_labels),
        },
    }
    for x in samples:
        summary["by_engine"][x.get("engine")] = summary["by_engine"].get(x.get("engine"), 0) + 1
        summary["by_project"][x.get("project")] = summary["by_project"].get(x.get("project"), 0) + 1
        k = f"{x.get('project')}/{x.get('engine')}"
        summary["by_project_engine"][k] = summary["by_project_engine"].get(k, 0) + 1
    out = {
        "generated": datetime.date.today().isoformat(),
        "seed": old.get("seed"),
        "limit_per_project_engine": old.get("limit_per_project_engine"),
        "core_rule_definition": old.get("core_rule_definition"),
        "target_fp": old.get("target_fp"),
        "annotation_status": old.get(
            "annotation_status", "ai_first_pass_pending_human_confirmation"
        ),
        "source_note": (
            f"配对复核输入：{input_path.name}；移除当前规则不再输出的 finding；"
            + ("保留已有标签并更新证据。" if preserve_labels else
               "变更规则按当前输出 AI 辅助复评（待人工确认）。")
        ),
        "summary": summary,
        "calibration_recheck": {"changed": changed, "eliminated": eliminated},
        "samples": samples,
    }
    _save_json(out_json, out)
    sys.path.insert(0, str(ROOT / "scripts"))
    from wp5_fp_sample import render_md
    out_md.write_text(render_md(out), encoding="utf-8")
    print(f"recheck samples: {out_json} total={len(samples)} "
          f"eliminated={len(eliminated)} changed={len(changed)} retained={retained}")
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "wp5_fp_score.py"),
         "--input", str(out_json), "--out-dir", str(PLAN_DIR),
         "--prefix", report_prefix],
        cwd=str(ROOT), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        raise SystemExit(r.stderr or r.stdout)
    print(r.stdout.strip())
    rep = json.loads((PLAN_DIR / (report_prefix + ".json")).read_text(encoding="utf-8"))
    print("core:", json.dumps(rep.get("core", {}), ensure_ascii=False))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--collect-file", default="")
    ap.add_argument("--input", default="")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--out-md", default="")
    ap.add_argument("--report-prefix", default="")
    ap.add_argument("--preserve-labels", action="store_true")
    args = ap.parse_args()
    if args.collect:
        collect(args.collect_file or None)
    else:
        recheck(
            args.input or None, args.out_json or None, args.out_md or None,
            args.report_prefix or None, args.collect_file or None,
            args.preserve_labels,
        )


if __name__ == "__main__":
    main()
