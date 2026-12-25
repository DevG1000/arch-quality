#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp5_fp_score.py — 汇总 WP-5.3 假阳性人工标注并计算 FP。

输入：H4-WP5假阳性抽检样本.json（每条 sample 填 label=TP/FP/UNCERTAIN）
输出：
- H4-WP5假阳性研究报告.json
- H4-WP5假阳性研究报告.md

未标注时输出 PENDING，不伪造 FP 结果。
"""
import argparse
import datetime
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_FP = 0.10
VALID_LABELS = {"TP", "FP", "UNCERTAIN"}


def _wilson(k, n, z=1.96):
    if n <= 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def _rate(tp, fp):
    n = tp + fp
    if n == 0:
        return None
    return round(fp / n, 4)


def score(data):
    samples = data.get("samples") or []
    counts = {"tp": 0, "fp": 0, "uncertain": 0, "pending": 0, "invalid": 0}
    labeled = []
    for s in samples:
        raw = s.get("label")
        if raw is None or str(raw).strip() == "":
            counts["pending"] += 1
            continue
        label = str(raw).strip().upper()
        if label not in VALID_LABELS:
            counts["invalid"] += 1
            continue
        s["_label"] = label
        labeled.append(s)
        counts[label.lower() if label != "UNCERTAIN" else "uncertain"] += 1

    def calc(items):
        tp = sum(1 for x in items if x.get("_label") == "TP")
        fp = sum(1 for x in items if x.get("_label") == "FP")
        unc = sum(1 for x in items if x.get("_label") == "UNCERTAIN")
        pending = sum(1 for x in items if x.get("_label") not in VALID_LABELS)
        return {
            "total": len(items),
            "tp": tp, "fp": fp, "uncertain": unc, "pending": pending,
            "fp_rate": _rate(tp, fp),
            "wilson_95ci": _wilson(fp, tp + fp),
        }

    by_rule = {}
    for s in samples:
        key = (s.get("engine") or "?", s.get("rule") or "?")
        by_rule.setdefault(key, []).append(s)
    per_rule = []
    for (engine, rule), items in sorted(by_rule.items()):
        r = calc(items)
        r.update({"engine": engine, "rule": rule,
                  "core_rule": any(x.get("core_rule") for x in items)})
        per_rule.append(r)

    core_all = [s for s in samples if s.get("core_rule")]
    # calc 需要 _label；未标注项不在 labeled 中，这里直接统计
    core_tp = sum(1 for s in core_all if s.get("_label") == "TP")
    core_fp = sum(1 for s in core_all if s.get("_label") == "FP")
    core_unc = sum(1 for s in core_all if s.get("_label") == "UNCERTAIN")
    core_pending = sum(1 for s in core_all if s.get("_label") not in VALID_LABELS)
    core_rate = _rate(core_tp, core_fp)
    core_unc_rate = _rate(core_tp, core_fp + core_unc)
    if core_tp + core_fp == 0:
        status = "PENDING" if core_pending else "NO_CORE_LABELED"
    elif core_rate is not None and core_rate <= TARGET_FP and core_pending == 0:
        status = "PASS"
    elif core_rate is not None and core_rate > TARGET_FP:
        status = "FAIL"
    else:
        status = "INCOMPLETE"

    return {
        "generated": datetime.date.today().isoformat(),
        "target_fp": TARGET_FP,
        "source_total": len(samples),
        "annotation_status": data.get("annotation_status", "unknown"),
        "human_confirmed": ("ai" not in str(data.get("annotation_status", "")).lower()
                            and bool(labeled)),
        "counts": counts,
        "labeled": len(labeled),
        "core": {
            "total": len(core_all),
            "tp": core_tp, "fp": core_fp, "uncertain": core_unc,
            "pending": core_pending,
            "fp_rate": core_rate,
            "wilson_95ci": _wilson(core_fp, core_tp + core_fp),
            "uncertain_as_fp_rate": core_unc_rate,
            "status": status,
        },
        "per_rule": per_rule,
    }


def render_md(res, input_path):
    c = res["counts"]
    core = res["core"]
    _status = str(res.get("annotation_status", "")).lower()
    if "deep_review_by_guo" in _status:
        status_note = "Guo 已人工确认 5 条核心 UNCERTAIN；其余沿用 AI 辅助初筛（待全量人工确认）"
    elif "ai" in _status:
        status_note = "AI 辅助初筛（需人工确认）"
    else:
        status_note = "人工标注已完成" if res.get("human_confirmed") else "尚未人工标注"
    lines = [
        "# H4 WP-5.3 假阳性研究报告",
        "",
        f"> 生成日期：{res['generated']}",
        f"> 输入：`{input_path}`",
        f"> 目标：核心规则 FP ≤ {res['target_fp']*100:.0f}%",
        f"> 当前状态：**{core['status']}**（{status_note}；已标注 {res['labeled']}/{res['source_total']}）",
        "",
        "## 1. 汇总",
        "",
        f"- 抽检样本总数：{res['source_total']}",
        f"- 已标注：{res['labeled']}；TP={c['tp']}，FP={c['fp']}，UNCERTAIN={c['uncertain']}，待标注={c['pending']}",
        f"- 核心规则样本：{core['total']}；已标注 TP+FP={core['tp']+core['fp']}，TP={core['tp']}，FP={core['fp']}，待标注={core['pending']}",
        f"- 核心规则 FP 率：{core['fp_rate']}（{core['tp']+core['fp']} 条 TP+FP）；95% Wilson CI={core['wilson_95ci']}",
        f"- 敏感性（UNCERTAIN 计入 FP）：{core.get('uncertain_as_fp_rate')}",
        "",
        "## 2. 规则级 FP",
        "",
        "| 引擎 | 规则 | 核心 | TP | FP | UNCERTAIN | 待标注 | FP 率 |",
        "|------|------|:---:|--:|--:|----------:|------:|------:|",
    ]
    for r in res["per_rule"] if "per_rule" in res else []:
        rate = "-" if r["fp_rate"] is None else f"{r['fp_rate']*100:.1f}%"
        lines.append(
            f"| {r['engine']} | {r['rule']} | {'Y' if r['core_rule'] else 'N'} "
            f"| {r['tp']} | {r['fp']} | {r['uncertain']} | {r['pending']} | {rate} |"
        )
    if not res.get("per_rule"):
        lines.append("| - | - | - | - | - | - | - | - |")
    lines += [
        "",
        "## 3. 结论",
        "",
        "- `PENDING`：人工标注未完成，不能给出 FP ≤10% 的通过结论；",
        "- `FAIL`：核心规则 FP >10%，按 `H4-WP5假阳性研究方案.md` 记录校准/降级/KNOWN_HOLE；",
        "- `PASS`：核心规则全部已标注且 FP ≤10%；",
        "- `UNCERTAIN` 主口径排除，报告需另给敏感性口径（UNCERTAIN 计入 FP）。",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score WP-5.3 FP annotations")
    ap.add_argument("--input", default=os.path.join(ROOT, "docs", "zh", "计划",
                                                    "H4-WP5假阳性抽检样本.json"))
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "docs", "zh", "计划"))
    ap.add_argument("--prefix", default="H4-WP5假阳性研究报告",
                    help="输出文件名前缀（默认 H4-WP5假阳性研究报告）")
    args = ap.parse_args(argv)
    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)
    res = score(data)
    os.makedirs(args.out_dir, exist_ok=True)
    jp = os.path.join(args.out_dir, args.prefix + ".json")
    mp = os.path.join(args.out_dir, args.prefix + ".md")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(render_md(res, args.input))
    print(f"report: {jp}")
    print(f"markdown: {mp}")
    print(f"status={res['core']['status']} labeled={res['labeled']}/{res['source_total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
