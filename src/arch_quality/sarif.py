# -*- coding: utf-8 -*-
"""sarif.py — 将综合报告 findings 转为 SARIF 2.1.0（WP-3.2）。

SARIF = Static Analysis Results Interchange Format（OASIS）。
结果可被 GitHub Code Scanning / VS Code SARIF Viewer / Azure DevOps 等消费。
"""
from __future__ import annotations

from arch_quality.findings import normalize_report_findings

SARIF_VERSION = "2.1.0"
SARIF_SCHEMA = ("https://docs.oasis-open.org/sarif/sarif/v2.1.0/cs01/"
                "schemas/sarif-schema-2.1.0.json")
TOOL_NAME = "arch-quality"
TOOL_INFO_URI = "https://github.com/DevG1000/arch-quality"


def build_sarif(report: dict, tool_version: str = "1.0.0") -> dict:
    """把报告 findings 转为 SARIF 2.1.0 文档（不修改原报告）。"""
    findings = report.get("findings")
    if not isinstance(findings, list):
        findings = normalize_report_findings(report)

    rules = []
    rule_index = {}
    for f in findings:
        rid = f.get("rule") or "unknown"
        if rid in rule_index:
            continue
        rule_index[rid] = len(rules)
        rules.append({
            "id": rid,
            "shortDescription": {"text": f.get("name") or rid},
            "defaultConfiguration": {"level": f.get("level") or "warning"},
            "properties": {
                "engine": f.get("engine"),
                "dimension": f.get("dimension"),
                "severity": f.get("severity"),
            },
        })

    results = []
    for f in findings:
        rid = f.get("rule") or "unknown"
        result = {
            "ruleId": rid,
            "ruleIndex": rule_index.get(rid, 0),
            "level": f.get("level") or "warning",
            "message": {"text": f.get("message") or f.get("name") or rid},
            "baselineState": f.get("baseline_state") or "new",
        }
        loc = None
        if f.get("file"):
            region = {"startLine": f.get("line") or 1}
            loc = {"physicalLocation": {
                "artifactLocation": {"uri": str(f["file"]).replace("\\", "/")},
                "region": region,
            }}
        if loc:
            result["locations"] = [loc]
        props = {}
        if f.get("candidate"):
            props["candidate"] = True
        if f.get("count") and f.get("count") != 1:
            props["count"] = f.get("count")
        if props:
            result["properties"] = props
        if f.get("waived"):
            result["suppressions"] = [{
                "kind": "external",
                "justification": f.get("waiver_reason") or "waived",
            }]
        results.append(result)

    return {
        "$schema": SARIF_SCHEMA,
        "version": SARIF_VERSION,
        "runs": [{
            "tool": {"driver": {
                "name": TOOL_NAME,
                "version": tool_version,
                "informationUri": TOOL_INFO_URI,
                "rules": rules,
            }},
            "results": results,
            "properties": {
                "release": report.get("release") or "ARCHQ-2027.1",
                "overall_score": report.get("overall_score"),
            },
        }],
    }