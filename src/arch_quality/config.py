# -*- coding: utf-8 -*-
"""config.py — .archquality.yml 产品配置（WP-3.3）。

职责：
  - 加载/校验 .archquality.yml（兼容 arch-quality.yaml）
  - 提供默认值与合并
  - 过滤报告中的 ignore（规则/路径）
  - 计算 fail_on（CI 退出码）

设计：CLI > 配置 > profile > 默认。
"""
from __future__ import annotations

import copy
import fnmatch
import os

CONFIG_FILENAME = ".archquality.yml"
LEGACY_FILENAMES = ()  # 旧 profile 配置由 load_profile_config 处理；--config 可显式指向
OUTPUT_FORMATS = {"json", "md", "sarif"}

DEFAULT = {
    "profile": None,
    "engines": {"enable": [], "disable": []},
    "weights": {},
    "ignore": {"paths": [], "rules": []},
    "thresholds": {"fail_on": []},
    "waivers": None,
    "incremental": {"enabled": False, "diff": None, "cache_dir": None},
    "output": {"format": [], "dir": None},
    "baseline": None,
    "test_dirs": [],
    "enable_engines": [],
    "skip_engines": [],
}


def _load_yaml(path):
    try:
        import yaml
    except ImportError:
        raise ValueError("配置需要 PyYAML（pip install .[config]）")
    with open(path, encoding="utf-8-sig") as f:
        return yaml.safe_load(f) or {}


def _deep_merge(base, override):
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _find_config(root, cli_path=None):
    if cli_path:
        if not os.path.exists(cli_path):
            raise ValueError(f"配置文件不存在: {cli_path}")
        return cli_path
    for name in (CONFIG_FILENAME,) + LEGACY_FILENAMES:
        p = os.path.join(root, name)
        if os.path.exists(p):
            return p
    return None


def validate_config(cfg):
    """校验配置；非法抛 ValueError，返回 warnings 列表。"""
    if not isinstance(cfg, dict):
        raise ValueError("配置根必须是映射")
    allowed = set(DEFAULT)
    unknown = [k for k in cfg if k not in allowed]
    if unknown:
        raise ValueError(f"未知配置项: {unknown}")

    profile = cfg.get("profile")
    if profile is not None and not isinstance(profile, (str, list)):
        raise ValueError("profile 必须是字符串或列表")

    engines = cfg.get("engines") or {}
    if not isinstance(engines, dict):
        raise ValueError("engines 必须是映射")
    for k in ("enable", "disable"):
        v = engines.get(k) or []
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise ValueError(f"engines.{k} 必须是字符串列表")

    weights = cfg.get("weights") or {}
    if not isinstance(weights, dict):
        raise ValueError("weights 必须是映射")
    for k, v in weights.items():
        if not isinstance(v, (int, float)) or not (0 < v <= 1):
            raise ValueError(f"weights.{k} 必须在 (0,1]")
    if weights:
        try:
            from arch_quality.arch_core import load_dimension_weights
            valid = set(load_dimension_weights().keys())
            bad = [k for k in weights if k not in valid]
            if bad:
                raise ValueError(f"未知维度权重: {bad}")
        except FileNotFoundError:
            pass

    ignore = cfg.get("ignore") or {}
    if not isinstance(ignore, dict):
        raise ValueError("ignore 必须是映射")
    for k in ("paths", "rules"):
        v = ignore.get(k) or []
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise ValueError(f"ignore.{k} 必须是字符串列表")

    thresholds = cfg.get("thresholds") or {}
    if not isinstance(thresholds, dict):
        raise ValueError("thresholds 必须是映射")
    fail_on = thresholds.get("fail_on") or []
    if not isinstance(fail_on, list) or not all(isinstance(x, dict) for x in fail_on):
        raise ValueError("thresholds.fail_on 必须是对象列表")

    output = cfg.get("output") or {}
    if not isinstance(output, dict):
        raise ValueError("output 必须是映射")
    fmt = output.get("format") or []
    if not isinstance(fmt, list) or any(x not in OUTPUT_FORMATS for x in fmt):
        raise ValueError(f"output.format 仅支持 {sorted(OUTPUT_FORMATS)}")

    for k in ("test_dirs", "enable_engines", "skip_engines"):
        v = cfg.get(k) or []
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise ValueError(f"{k} 必须是字符串列表")

    inc = cfg.get("incremental") or {}
    if not isinstance(inc, dict):
        raise ValueError("incremental 必须是映射")
    if "enabled" in inc and not isinstance(inc["enabled"], bool):
        raise ValueError("incremental.enabled 必须是布尔")
    if inc.get("cache_dir") is not None and not isinstance(inc["cache_dir"], str):
        raise ValueError("incremental.cache_dir 必须是字符串")

    return []


def load_archquality_config(root, cli_path=None):
    """加载配置并合并默认值；返回含 config_source 的 dict。"""
    cfg = copy.deepcopy(DEFAULT)
    path = _find_config(root, cli_path)
    cfg["config_source"] = "none"
    if path:
        data = _load_yaml(path)
        validate_config(data)
        cfg = _deep_merge(cfg, data)
        cfg["config_source"] = path
    return cfg


def merge_weight_overrides(overrides):
    """把局部权重覆盖合并到 registry 默认权重，避免未指定维度被清零。"""
    if not overrides:
        return None
    from arch_quality.arch_core import load_dimension_weights
    base = load_dimension_weights()
    base.update(overrides)
    return base


def filter_report_ignores(report, ignore):
    """按 ignore.rules / ignore.paths 过滤报告违规，并重建 findings。"""
    from arch_quality.findings import attach_findings

    rules = set((ignore or {}).get("rules") or [])
    paths = list((ignore or {}).get("paths") or [])
    if not isinstance(report, dict):
        return report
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
            if v.get("rule") in rules:
                continue
            fpath = v.get("file") or v.get("path")
            if fpath and any(fnmatch.fnmatch(str(fpath), p) for p in paths):
                continue
            kept.append(v)
        report[key] = kept
    return attach_findings(report)


def evaluate_fail_on(findings, fail_on):
    """按 thresholds.fail_on 判定是否失败（True=失败）。"""
    if not fail_on:
        return False
    for cond in fail_on:
        if not isinstance(cond, dict):
            continue
        rule = cond.get("rule")
        if rule:
            count = sum(1 for f in findings if f.get("rule") == rule)
            if count > int(cond.get("max", 0)):
                return True
            continue
        level = cond.get("level")
        if level:
            severity = cond.get("severity")
            for f in findings:
                if f.get("level") == level and (severity is None or f.get("severity") == severity):
                    return True
    return False