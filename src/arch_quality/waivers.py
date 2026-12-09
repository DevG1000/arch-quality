# -*- coding: utf-8 -*-
"""waivers.py — 豁免审批流（WP-3.5）。

waivers.yml 条目：
  rule, path, reason, owner, expires, approved_by, action(downgrade|suppress)

职责：
  - 加载/校验豁免
  - 应用到报告违规（降级 INFO 或抑制）
  - 过期判定与审计（applied / expired / unmatched）
"""
from __future__ import annotations

import copy
import fnmatch
import os
from datetime import date

REQUIRED_FIELDS = ("reason", "owner", "expires", "approved_by")
ACTIONS = {"downgrade", "suppress"}


def _load_yaml(path):
    try:
        import yaml
    except ImportError:
        raise ValueError("豁免文件需要 PyYAML（pip install .[config]）")
    with open(path, encoding="utf-8-sig") as f:
        return yaml.safe_load(f) or {}


def validate_waiver(w):
    if not isinstance(w, dict):
        raise ValueError("豁免条目必须是映射")
    for f in REQUIRED_FIELDS:
        if not w.get(f):
            raise ValueError(f"豁免缺少字段: {f}")
    if not (w.get("rule") or w.get("path")):
        raise ValueError("豁免必须指定 rule 或 path")
    action = w.get("action", "downgrade")
    if action not in ACTIONS:
        raise ValueError(f"豁免 action 仅支持 {sorted(ACTIONS)}")
    try:
        date.fromisoformat(str(w["expires"]))
    except ValueError:
        raise ValueError(f"豁免 expires 需为 YYYY-MM-DD: {w.get('expires')}")
    return w


def load_waivers(root, path):
    """从 path（相对 root）加载并校验豁免列表。返回 (waivers, source)。"""
    if not path:
        return [], None
    if not os.path.isabs(path):
        path = os.path.join(root, path)
    if not os.path.exists(path):
        raise ValueError(f"豁免文件不存在: {path}")
    data = _load_yaml(path)
    items = data.get("waivers") if isinstance(data, dict) and "waivers" in data else data
    if not isinstance(items, list):
        raise ValueError("豁免文件格式应为列表或 {waivers: [...]}")
    for w in items:
        validate_waiver(w)
    return items, path


def _match(v, w):
    rule = w.get("rule")
    if rule and v.get("rule") != rule:
        return False
    path = w.get("path")
    if path:
        fpath = v.get("file") or v.get("path")
        if not fpath or not fnmatch.fnmatch(str(fpath), path):
            return False
    return True


def _is_expired(w, today):
    try:
        return date.fromisoformat(str(w["expires"])) < today
    except Exception:
        return True


def apply_waivers(report, waivers, today=None):
    """应用豁免；降级/抑制违规并写 waiver_audit，随后重建 findings。"""
    from arch_quality.findings import attach_findings

    today = today or date.today()
    audit = {"total": len(waivers), "applied": [], "expired": [], "unmatched": []}
    applied = {}
    expired = {}
    matched_idx = set()

    if isinstance(report, dict) and waivers:
        for key in list(report.keys()):
            if not (isinstance(key, str) and key.endswith("_violations")):
                continue
            value = report.get(key)
            if not isinstance(value, list):
                continue
            kept = []
            for v in value:
                if not isinstance(v, dict):
                    kept.append(v)
                    continue
                hit = None
                for idx, w in enumerate(waivers):
                    if _match(v, w):
                        hit = (idx, w)
                        break
                if hit is None:
                    kept.append(v)
                    continue
                idx, w = hit
                matched_idx.add(idx)
                if _is_expired(w, today):
                    # expired
                    expired[idx] = {
                        "rule": w.get("rule"), "path": w.get("path"),
                        "owner": w.get("owner"), "expires": w.get("expires"),
                        "occurrences": expired.get(idx, {}).get("occurrences", 0) + 1,
                    }
                    kept.append(v)
                    continue
                action = w.get("action", "downgrade")
                rec = applied.setdefault(idx, {
                    "rule": w.get("rule"), "path": w.get("path"),
                    "owner": w.get("owner"), "expires": w.get("expires"),
                    "action": action, "occurrences": 0,
                })
                rec["occurrences"] += 1
                if action == "suppress":
                    continue
                nv = copy.deepcopy(v)
                nv["output_level"] = "INFO"
                nv["waived"] = True
                nv["waiver_reason"] = w.get("reason")
                nv["waiver_owner"] = w.get("owner")
                nv["waiver_expires"] = w.get("expires")
                kept.append(nv)
            report[key] = kept

    audit["applied"] = list(applied.values())
    audit["expired"] = list(expired.values())
    audit["unmatched"] = [w for i, w in enumerate(waivers) if i not in matched_idx]
    report["waiver_audit"] = audit
    return attach_findings(report)