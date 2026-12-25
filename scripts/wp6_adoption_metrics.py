#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp6_adoption_metrics.py — H4 WP-6 采用度基线采集/看板。

只采集仓库内可客观验证的数据（Git 提交/贡献者/tag、发布清单状态）；
外部采用项目、集成企业、外部社区贡献者需季度问卷/GitHub 等登记，未采集时明确为 0/pending，不伪造。
"""
import argparse
import datetime
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN_DIR = ROOT / "docs" / "zh" / "计划"
MANIFEST = ROOT / "docs" / "zh" / "标准发布" / "RELEASE_MANIFEST.json"


def _git(root, args):
    try:
        r = subprocess.run(["git"] + args, cwd=str(root), capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=20)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def collect_repo_metrics(root=ROOT):
    authors = [x.strip() for x in _git(root, ["log", "--format=%an <%ae>"]).splitlines() if x.strip()]
    contributors = sorted(set(authors))
    tags = [x.strip() for x in _git(root, ["tag", "--list"]).splitlines() if x.strip()]
    commits = _git(root, ["rev-list", "--count", "HEAD"])
    latest = _git(root, ["log", "-1", "--format=%cI"])
    manifest_status = None
    if MANIFEST.exists():
        try:
            d = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
            manifest_status = d.get("status")
            manifest_version = d.get("release")
        except Exception:
            manifest_version = None
    else:
        manifest_version = None
    return {
        "commit_count": int(commits) if commits.isdigit() else None,
        "git_contributors": len(contributors),
        "git_contributor_list": contributors[:20],
        "tags": tags,
        "latest_commit_at": latest,
        "release_manifest_status": manifest_status,
        "release_manifest_version": manifest_version,
    }


def collect_metrics(root=ROOT):
    repo = collect_repo_metrics(root)
    # 外部采用指标：默认 0/待采集；可由季度人工登记文件覆盖（不自动编造）
    manual_path = PLAN_DIR / "H4-WP6采用度数据.json"
    manual = {}
    if manual_path.exists():
        try:
            manual = json.loads(manual_path.read_text(encoding="utf-8-sig"))
        except Exception:
            manual = {}
    def metric(key, target, source):
        m = manual.get(key, {})
        return {
            "baseline": int(m.get("baseline", 0)),
            "current": int(m.get("current", 0)),
            "target": int(m.get("target", target)),
            "status": m.get("status", "pending_external_survey"),
            "source": m.get("source", source),
        }
    out = {
        "generated": datetime.date.today().isoformat(),
        "status": "baseline_collected_external_survey_pending",
        "repo": repo,
        "metrics": {
            "external_adopted_projects": metric(
                "external_adopted_projects", 3,
                "GitHub/GitLab 引用 + 用户登记/季度问卷（当前未采集外部样本）"),
            "integrating_enterprises": metric(
                "integrating_enterprises", 1,
                "企业采用登记/合同或公开案例（当前未采集）"),
            "community_contributors": metric(
                "community_contributors", 3,
                "排除维护者后的外部 PR/issue/代码贡献者（当前仅本地 git 维护者 1 人，外部未采集）"),
        },
        "notes": [
            "本看板不做外部指标推断；0 表示尚未采集/未验证，不代表真实为 0 或为负。",
            "Git contributors 为本地仓库作者计数（当前是维护者），不能当作外部社区贡献者。",
            "RELEASE_MANIFEST 已转 released；已发布 GitHub Release tag h4-closeout-2026-12-24.1；外部三方评审/采用度采集待补。",
        ],
    }
    return out


def render_md(d):
    r = d["repo"]
    lines = [
        "# H4 WP-6 采用度基线看板",
        "",
        f"> 生成日期：{d['generated']}",
        f"> 状态：{d['status']}",
        f"> 数据源：本地 Git 仓库 + `H4-WP6采用度数据.json`（如填写）+ 发布清单",
        "",
        "## 1. 外部采用指标（基线 → 目标）",
        "",
        "| 指标 | baseline | current | target | 状态 | 采集来源 |",
        "|---|---:|---:|---:|---|---|",
    ]
    labels = {
        "external_adopted_projects": "外部采用项目数",
        "integrating_enterprises": "集成企业数",
        "community_contributors": "社区贡献者数（外部）",
    }
    for k, v in d["metrics"].items():
        lines.append(f"| {labels.get(k, k)} | {v['baseline']} | {v['current']} | {v['target']} | {v['status']} | {v['source']} |")
    lines += [
        "",
        "## 2. 仓库侧客观基线",
        "",
        f"- Git 提交数：{r.get('commit_count')}",
        f"- Git 作者数（本地维护者）：{r.get('git_contributors')}",
        f"- 本地贡献者：{', '.join(r.get('git_contributor_list') or []) or '-'}",
        f"- Tags：{', '.join(r.get('tags') or []) or '-'}",
        f"- 最新提交时间：{r.get('latest_commit_at') or '-'}",
        f"- 发布清单：{r.get('release_manifest_version') or '-'} / status={r.get('release_manifest_status') or '-'}",
        "",
        "## 3. 口径与限制",
        "",
    ] + [f"- {x}" for x in d.get("notes", [])]
    lines += [
        "",
        "## 4. 复现",
        "",
        "```powershell",
        "python scripts/wp6_adoption_metrics.py",
        "```",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", default=str(PLAN_DIR))
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    d = collect_metrics()
    jp = out_dir / "H4-WP6采用度看板.json"
    mp = out_dir / "H4-WP6采用度看板.md"
    jp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mp.write_text(render_md(d), encoding="utf-8")
    print(f"adoption: {jp}\nmarkdown: {mp}")


if __name__ == "__main__":
    main()
