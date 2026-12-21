#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H4 WP-5.2: template LOOCV over 12 project snapshots."""
import json
import math
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP_DIR = os.path.join(ROOT, "tests", "regression", "snapshots")
OUT_JSON = os.path.join(ROOT, "docs", "zh", "模板元编程与编译时依赖膨胀评估", "template_cross_validation.json")
OUT_MD = os.path.join(ROOT, "docs", "zh", "模板元编程与编译时依赖膨胀评估", "template_cross_validation.md")

PROJECTS = {
    "abseil": "tpl_abseil",
    "boost-gil": "tpl_boost_gil",
    "boost-mpl": "tpl_boost_mpl",
    "boost-hana": "tpl_hana",
    "brl-cad": "tpl_brl_cad",
    "dealii": "tpl_dealii",
    "eigen": "tpl_eigen",
    "elmerfem": "tpl_elmerfem",
    "folly": "tpl_folly",
    "freecad": "tpl_freecad",
    "openfoam": "tpl_openfoam_v2512",
    "range-v3": "tpl_range_v3",
}


def load_scores():
    scores = {}
    for name, snap in PROJECTS.items():
        path = os.path.join(SNAP_DIR, snap + ".json")
        if not os.path.exists(path):
            print(f"[SKIP] {name}: {path}")
            continue
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        score = data.get("template_overall")
        if score is not None:
            scores[name] = float(score)
    return scores


def run_loocv(scores):
    folds = []
    for holdout, test in scores.items():
        train = [v for k, v in scores.items() if k != holdout]
        lo, hi = min(train), max(train)
        in_range = lo <= test <= hi
        distance = 0.0 if in_range else (lo - test if test < lo else test - hi)
        folds.append({
            "fold": holdout, "test_overall": test,
            "train_min": lo, "train_max": hi,
            "in_range": in_range, "outlier_distance": round(distance, 2),
        })
    passed = sum(1 for f in folds if f["in_range"])
    return folds, passed


def render_md(report):
    s = report["summary"]
    lines = [
        "# 模板元编程评估 LOOCV 报告",
        "",
        f"**方法**：{report['method']}",
        f"**项目**：{', '.join(report['projects'])}",
        f"**判定口径**：{report['criterion']}",
        f"**日期**：{time.strftime('%Y-%m-%d')}",
        "",
        "## 汇总",
        "",
        "| 指标 | 数值 |",
        "|:--|--:|",
        f"| 总轮数 | {s['total_folds']} |",
        f"| 测试分在训练范围内 | {s['in_range_count']}/{s['total_folds']} |",
        f"| 泛化率 | {s['generalization_rate']} |",
        f"| 判定 | {s['generalization_verdict']} |",
        "",
        "## 逐轮结果",
        "",
        "| 轮次 | 测试分 | 训练范围 | 范围内 | 离群距离 |",
        "|:--|--:|:--:|:--:|--:|",
    ]
    for f in report["folds"]:
        lines.append(
            f"| {f['fold']} | {f['test_overall']:.2f} | "
            f"{f['train_min']:.2f} ~ {f['train_max']:.2f} | "
            f"{'是' if f['in_range'] else '否'} | {f['outlier_distance']:.2f} |"
        )
    return "\n".join(lines) + "\n"


def main():
    scores = load_scores()
    folds, passed = run_loocv(scores)
    n = len(folds)
    verdict = "PASS" if n and passed / n >= 0.75 else "WARNING"
    report = {
        "dimension": "template",
        "method": f"Leave-One-Out Cross Validation ({n}-fold)",
        "criterion": "LOOCV overall in [train_min, train_max]; PASS if ratio >= 0.75",
        "projects": list(scores.keys()),
        "folds": folds,
        "summary": {
            "total_folds": n,
            "in_range_count": passed,
            "generalization_rate": f"{passed}/{n}",
            "generalization_verdict": verdict,
        },
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(render_md(report))
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(f"JSON: {OUT_JSON}")
    print(f"MD:   {OUT_MD}")


if __name__ == "__main__":
    main()
