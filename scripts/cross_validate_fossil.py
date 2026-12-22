#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H4 WP-5.2: fossil LOOCV over applicable project snapshots.

fossil 语料包含 is_fossil=False 的阴性样本（overall=None），LOOCV 只对
is_fossil=True 的可用样本计算，并在报告中列出排除项。
"""
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP_DIR = os.path.join(ROOT, "tests", "regression", "snapshots")
OUT_JSON = os.path.join(ROOT, "docs", "zh", "化石代码与技术债评估", "fossil_cross_validation.json")
OUT_MD = os.path.join(ROOT, "docs", "zh", "化石代码与技术债评估", "fossil_cross_validation.md")

PROJECTS = {
    "brl-cad": "fossil_brl_cad",
    "code-aster": "fossil_code_aster",
    "openfoam": "fossil_openfoam",
    "clone-fossil": "fossil_clone_fossil",
    "debt-fossil": "fossil_debt_fossil",
    "good-project-fossil": "fossil_good_project_fossil",
    "legacy-cpp-fossil": "fossil_legacy_cpp_fossil",
    "legacy-fortran-fossil": "fossil_legacy_fortran_fossil",
    "good-project-standard": "fossil_good_project_standard",
    "legacy-c-kr-fossil": "fossil_legacy_c_kr_fossil",
    "dead-branch-fossil": "fossil_dead_branch_fossil",
}


def load_scores():
    scores = {}
    excluded = []
    for name, snap in PROJECTS.items():
        path = os.path.join(SNAP_DIR, snap + ".json")
        if not os.path.exists(path):
            excluded.append({f"name": name, "reason": "snapshot missing"})
            continue
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        score = data.get("overall")
        if score is None:
            excluded.append({"name": name, "reason": "not a fossil project (overall=None)"})
            continue
        scores[name] = float(score)
    return scores, excluded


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
        "# 化石代码评估 LOOCV 报告",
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
        f"| 范围内 | {s['in_range_count']}/{s['total_folds']} |",
        f"| 泛化率 | {s['generalization_rate']} |",
        f"| 判定 | {s['generalization_verdict']} |",
        "",
        "## 排除样本（非化石项目/缺失）",
        "",
    ]
    if report.get("excluded"):
        for e in report["excluded"]:
            lines.append(f"- {e.get('name')}: {e.get('reason')}")
    else:
        lines.append("无。")
    lines += [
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
    scores, excluded = load_scores()
    folds, passed = run_loocv(scores)
    n = len(folds)
    verdict = "PASS" if n and passed / n >= 0.75 else "WARNING"
    report = {
        "dimension": "fossil",
        "method": f"Leave-One-Out Cross Validation ({n}-fold applicable)",
        "criterion": "LOOCV overall in [train_min, train_max]; PASS if ratio >= 0.75; N/A excluded",
        "projects": list(scores.keys()),
        "excluded": excluded,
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
