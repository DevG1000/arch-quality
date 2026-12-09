# -*- coding: utf-8 -*-
"""findings.py — 统一 findings 模型（WP-3.1）。

把各引擎的聚合违规（rule/name/severity/output_level/count/detail）规范化为
结构化 findings，供 SARIF（WP-3.2）、模块下钻、增量与 PR 注释消费。

字段：
  rule, name, engine, dimension, severity, output_level, level,
  message, count, file, line, candidate
"""
from __future__ import annotations

PREFIX_ENGINE = {
    "SAR": ("standard", None),
    "MLR": ("multilang", "dim.multilang"),
    "TPL": ("template", "dim.template"),
    "NVR": ("numerical", "dim.numerical"),
    "MPR": ("solver_physics", "dim.solver_physics"),
    "GCS": ("geometry_consistency", "dim.geometry_consistency"),
    "ACL": ("anti_corruption", "dim.anti_corruption"),
    "HPC": ("hpc", "dim.hpc"),
    "FOS": ("fossil", "dim.fossil"),
}

LEVEL_MAP = {"ERROR": "error", "WARNING": "warning", "INFO": "note"}


def _finding_from_violation(v: dict) -> dict:
    rule = v.get("rule") or v.get("id") or ""
    prefix = rule.split("-", 1)[0] if rule else ""
    engine, dimension = PREFIX_ENGINE.get(prefix, (None, None))
    output_level = str(v.get("output_level") or v.get("level") or "WARNING").upper()
    level = LEVEL_MAP.get(output_level, "warning")
    count = v.get("count", 1)
    return {
        "rule": rule,
        "name": v.get("name"),
        "engine": engine,
        "dimension": dimension,
        "severity": v.get("severity"),
        "output_level": output_level,
        "level": level,
        "message": v.get("detail") or v.get("message") or v.get("name") or "",
        "count": count if isinstance(count, int) else 1,
        "file": v.get("file") or v.get("path"),
        "line": v.get("line"),
        "candidate": bool(v.get("candidate", False)),
        "waived": bool(v.get("waived", False)),
        "waiver_reason": v.get("waiver_reason"),
        "waiver_owner": v.get("waiver_owner"),
        "waiver_expires": v.get("waiver_expires"),
    }


def normalize_report_findings(report: dict) -> list:
    """从报告的所有 *_violations 列表提取去重后的 findings。"""
    findings = []
    seen = set()
    if not isinstance(report, dict):
        return findings
    for key, value in report.items():
        if not (isinstance(key, str) and key.endswith("_violations")):
            continue
        if not isinstance(value, list):
            continue
        for v in value:
            if not isinstance(v, dict):
                continue
            f = _finding_from_violation(v)
            fid = (f["rule"], f["message"], f["file"], f["line"])
            if fid in seen:
                continue
            seen.add(fid)
            findings.append(f)
    return findings


def build_drilldown(findings: list) -> dict:
    """按 engine → dimension → rule 汇总，供模块级下钻。"""
    tree = {}
    for f in findings or []:
        e = f.get("engine") or "unknown"
        d = f.get("dimension") or "-"
        r = f.get("rule") or "unknown"
        le = tree.setdefault(e, {"total": 0, "by_dimension": {}})
        le["total"] += 1
        ld = le["by_dimension"].setdefault(d, {"total": 0, "by_rule": {}})
        ld["total"] += 1
        lr = ld["by_rule"].setdefault(r, {"name": f.get("name"), "count": 0, "levels": {}})
        lr["count"] += 1
        lvl = f.get("level") or "warning"
        lr["levels"][lvl] = lr["levels"].get(lvl, 0) + 1
    return tree


def attach_findings(report: dict) -> dict:
    """为综合报告附加 findings 与摘要（不改变既有字段）。"""
    findings = normalize_report_findings(report)
    report["findings"] = findings
    report["findings_drilldown"] = build_drilldown(findings)
    report["findings_summary"] = {
        "total": len(findings),
        "error": sum(1 for f in findings if f["level"] == "error"),
        "warning": sum(1 for f in findings if f["level"] == "warning"),
        "note": sum(1 for f in findings if f["level"] == "note"),
    }
    return report