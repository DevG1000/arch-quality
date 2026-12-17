# -*- coding: utf-8 -*-
"""incremental.py — 增量/差异评估（WP-3.6）。

能力：
  - 变更文件检测（git diff / 显式列表）
  - 项目指纹与报告缓存（避免无变化时全量重扫）
  - findings 过滤（仅变更文件；跨文件引擎回退全量）
  - 基线比对（new / unchanged / absent）与 SARIF baselineState

说明：当前为“报告级增量”——全量/缓存产出报告后，按变更文件过滤 findings；
跨文件引擎（多语言/模板/GCS/ACL/HPC/物理场）默认回退全量并标注。
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

TOOL_VERSION = "1.0.0"
CROSS_FILE_ENGINES = {
    "multilang", "template", "solver_physics",
    "geometry_consistency", "anti_corruption", "hpc",
}
FILE_LOCAL_ENGINES = {"standard", "numerical", "fossil"}


def _norm(p) -> str:
    return str(p).replace("\\", "/").lstrip("./")


def _git(root, *args):
    try:
        r = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=60)
        if r.returncode != 0:
            return None
        return r.stdout
    except Exception:
        return None


def has_git(root) -> bool:
    return _git(root, "rev-parse", "--is-inside-work-tree") is not None


def git_changed_files(root, base=None):
    """返回相对路径列表；无 Git/失败返回 None。base 可为 origin/main 等。"""
    if not has_git(root):
        return None
    files = set()
    if base:
        out = _git(root, "diff", "--name-only", f"{base}...HEAD")
        if out is None:
            return None
        files.update(x.strip() for x in out.splitlines() if x.strip())
    for args in (["diff", "--name-only"], ["diff", "--name-only", "--cached"]):
        out = _git(root, *args)
        if out:
            files.update(x.strip() for x in out.splitlines() if x.strip())
    return sorted(_norm(f) for f in files)


def read_changed_files(path_or_list):
    """支持逗号分隔列表或文件（每行一个路径）。"""
    if not path_or_list:
        return []
    if os.path.exists(path_or_list):
        with open(path_or_list, encoding="utf-8-sig") as f:
            return sorted(_norm(x.strip()) for x in f if x.strip())
    return sorted(_norm(x.strip()) for x in str(path_or_list).split(",") if x.strip())


def config_hash(cfg) -> str:
    try:
        raw = json.dumps(cfg, ensure_ascii=False, sort_keys=True, default=str)
    except Exception:
        raw = str(cfg)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def project_fingerprint(root, cfg=None, tool_version=TOOL_VERSION, ignore_paths=None):
    head = _git(root, "rev-parse", "HEAD")
    if head is None:
        return None
    status = _git(root, "status", "--porcelain=v1") or ""
    if ignore_paths:
        ignore = [_norm(x) for x in ignore_paths]
        kept = []
        for line in status.splitlines():
            path = line[3:].strip() if len(line) > 3 else ""
            if " -> " in path:
                path = path.split(" -> ")[-1]
            np = _norm(path)
            if any(np == ig or np.startswith(ig.rstrip("/") + "/") for ig in ignore):
                continue
            kept.append(line)
        status = "\n".join(kept)
    h = hashlib.sha256()
    h.update(head.strip().encode())
    h.update(b"\0")
    h.update(status.encode())
    h.update(b"\0")
    h.update(config_hash(cfg or {}).encode())
    h.update(b"\0")
    h.update(str(tool_version).encode())
    return h.hexdigest()


def cache_file(cache_dir, fingerprint) -> Path:
    return Path(cache_dir) / f"report-{fingerprint}.json"


def load_cached_report(cache_dir, fingerprint):
    p = cache_file(cache_dir, fingerprint)
    if not p.exists():
        return None, None
    try:
        return json.loads(p.read_text(encoding="utf-8")), str(p)
    except Exception:
        return None, None


def save_cached_report(cache_dir, fingerprint, report) -> str:
    p = cache_file(cache_dir, fingerprint)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
    return str(p)


def filter_findings(findings, changed_files, fallback_engines=None):
    """保留变更文件相关的 findings；跨文件引擎/无文件定位的保守保留。"""
    changed = {_norm(c) for c in (changed_files or [])}
    fallback = set(fallback_engines or [])
    kept = []
    for f in findings or []:
        eng = f.get("engine")
        fpath = _norm(f.get("file")) if f.get("file") else None
        if eng in fallback:
            kept.append(f)
            continue
        if fpath is None:
            kept.append(f)
            continue
        if fpath in changed:
            kept.append(f)
    return kept


def _finding_key(f):
    return (f.get("rule"), _norm(f.get("file")) if f.get("file") else None,
            f.get("message"))


def compare_baseline(current, baseline):
    """为 current 标注 baseline_state，并返回 baseline 中已消失的 findings。"""
    base = baseline or []
    base_keys = {_finding_key(f) for f in base}
    cur_keys = {_finding_key(f) for f in current or []}
    for f in current or []:
        f["baseline_state"] = "unchanged" if _finding_key(f) in base_keys else "new"
    absent = [f for f in base if _finding_key(f) not in cur_keys]
    return current or [], absent


def _summarize(findings):
    return {
        "total": len(findings),
        "error": sum(1 for f in findings if f.get("level") == "error"),
        "warning": sum(1 for f in findings if f.get("level") == "warning"),
        "note": sum(1 for f in findings if f.get("level") == "note"),
    }


def build_incremental_view(report, changed_files, baseline_findings=None,
                           cache_hit=False, cache_path=None, fallback_engines=None):
    """把全量/缓存报告收敛为增量视图（findings + baselineState + 元信息）。"""
    from arch_quality.findings import build_drilldown

    findings = report.get("findings") or []
    filtered = filter_findings(findings, changed_files, fallback_engines)
    filtered, absent = compare_baseline(filtered, baseline_findings)
    report["findings"] = filtered
    report["findings_summary"] = _summarize(filtered)
    report["findings_drilldown"] = build_drilldown(filtered)
    report["incremental"] = {
        "enabled": True,
        "changed_files": list(changed_files or []),
        "fallback_engines": sorted(set(fallback_engines or [])),
        "cache_hit": bool(cache_hit),
        "cache_path": cache_path,
        "baseline_state_counts": {
            "new": sum(1 for f in filtered if f.get("baseline_state") == "new"),
            "unchanged": sum(1 for f in filtered if f.get("baseline_state") == "unchanged"),
            "absent": len(absent),
        },
        "absent_findings": absent,
        "score_scope": "full-cache" if cache_hit else "full",
    }
    # 规则级同步旧 *_violations，避免报告层展示与 findings 不一致
    kept_rules = {f.get("rule") for f in filtered}
    for key in list(report.keys()):
        if isinstance(key, str) and key.endswith("_violations"):
            report[key] = [v for v in report.get(key, [])
                           if isinstance(v, dict) and v.get("rule") in kept_rules]
    return report