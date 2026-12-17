# -*- coding: utf-8 -*-
"""plugin_sdk.py — 第三方维度/规则扩展 SDK（H4 WP-4.3）。

插件不修改 arch-quality 核心代码，即可：
1. 注册自定义维度与规则；
2. 通过 `--plugin-dir` 或 entry point `arch_quality.plugins` 被加载；
3. 输出与核心引擎一致的 JSON / Markdown / SARIF 报告。

最小插件示例见 `examples/plugins/demo_plugin.py`。
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

from arch_quality.arch_core import FileIndex, read_text_smart
from arch_quality import engine_cli

SDK_VERSION = "1.0.0"
ENTRY_POINT_GROUP = "arch_quality.plugins"
_LEVEL_MAP = {"ERROR": "error", "WARNING": "warning", "INFO": "note"}


class PluginError(ValueError):
    """插件定义/加载错误。"""


@dataclass
class Finding:
    """一条规则命中（可映射为 SARIF result）。"""

    rule: str = ""
    message: str = ""
    file: str | None = None
    line: int | None = None
    severity: str = ""
    output_level: str = ""
    count: int = 1
    candidate: bool = False
    name: str | None = None


@dataclass
class RuleSpec:
    """规则定义：id/name + 检测函数 + 子维内扣分。"""

    id: str
    name: str
    detector: Callable[["PluginContext"], Iterable[Any]]
    weight: int = 20
    severity: str = "MEDIUM"
    output_level: str = "WARNING"
    description: str = ""


@dataclass
class DimensionSpec:
    """维度定义：包含若干规则与权重。"""

    id: str
    name: str
    rules: list[RuleSpec] = field(default_factory=list)
    weight: float = 1.0
    description: str = ""


class Plugin:
    """插件基类。子类实现 id/name/version 与 dimensions()。"""

    id = ""
    name = ""
    version = "1.0.0"
    description = ""

    def dimensions(self) -> list[DimensionSpec]:
        raise NotImplementedError


@dataclass
class PluginContext:
    """插件运行上下文：项目根目录、文件索引与安全读取。"""

    root: str
    files: list[dict]
    index: FileIndex | None = None

    @classmethod
    def from_root(cls, root: str) -> "PluginContext":
        idx = FileIndex(root)
        return cls(root=os.path.abspath(root), files=list(idx.files), index=idx)

    def read_text(self, path: str) -> str:
        p = path if os.path.isabs(path) else os.path.join(self.root, path)
        return read_text_smart(p)

    def source_files(self, exts: Iterable[str] | None = None) -> list[dict]:
        if exts is None:
            return list(self.files)
        wanted = {
            (e if str(e).startswith(".") else "." + str(e)).lower()
            for e in exts
        }
        return [f for f in self.files if str(f.get("ext", "")).lower() in wanted]


def _coerce_finding(item: Any, rule: RuleSpec) -> Finding:
    if isinstance(item, Finding):
        return item
    if isinstance(item, str):
        return Finding(rule=rule.id, name=rule.name, message=item,
                       severity=rule.severity, output_level=rule.output_level)
    # 允许插件以 `python -m arch_quality.plugin_sdk` 方式运行时
    # 导入到另一份 Finding 类实例；按属性鸭子类型转换。
    if (not isinstance(item, dict)
            and hasattr(item, "rule") and hasattr(item, "message")):
        return Finding(
            rule=getattr(item, "rule", "") or rule.id,
            name=getattr(item, "name", None) or rule.name,
            message=getattr(item, "message", "") or rule.name,
            file=getattr(item, "file", None),
            line=getattr(item, "line", None),
            severity=getattr(item, "severity", None) or rule.severity,
            output_level=str(getattr(item, "output_level", None) or rule.output_level).upper(),
            count=getattr(item, "count", 1),
            candidate=bool(getattr(item, "candidate", False)),
        )
    if isinstance(item, dict):
        out_level = str(item.get("output_level") or rule.output_level).upper()
        return Finding(
            rule=item.get("rule") or rule.id,
            name=item.get("name") or rule.name,
            message=item.get("message") or item.get("detail") or rule.name,
            file=item.get("file") or item.get("path"),
            line=item.get("line"),
            severity=item.get("severity") or rule.severity,
            output_level=out_level,
            count=item.get("count", 1),
            candidate=item.get("candidate", False),
        )
    raise PluginError(f"规则 {rule.id} 返回了不支持的 finding 类型: {type(item).__name__}")


def _finding_dict(f: Finding, rule: RuleSpec, plugin_id: str, dimension_id: str) -> dict:
    out_level = (f.output_level or rule.output_level or "WARNING").upper()
    return {
        "rule": f.rule or rule.id,
        "name": f.name or rule.name,
        "engine": plugin_id,
        "dimension": dimension_id,
        "severity": f.severity or rule.severity,
        "output_level": out_level,
        "level": _LEVEL_MAP.get(out_level, "warning"),
        "message": f.message or f.name or rule.name,
        "count": int(f.count or 1),
        "file": f.file,
        "line": f.line,
        "candidate": bool(f.candidate),
    }


def _plugin_dimensions(plugin: Any) -> list[DimensionSpec]:
    dims = getattr(plugin, "dimensions", None)
    if callable(dims):
        dims = dims()
    if not dims:
        raise PluginError(f"插件 {getattr(plugin, 'id', '?')} 未定义任何维度")
    return list(dims)


def _validate_plugins(plugins: list[Any]) -> None:
    plugin_ids: set[str] = set()
    dim_ids: set[str] = set()
    rule_ids: set[str] = set()
    for p in plugins:
        pid = getattr(p, "id", "")
        if not pid:
            raise PluginError("插件缺少 id")
        if pid in plugin_ids:
            raise PluginError(f"插件 id 重复: {pid}")
        plugin_ids.add(pid)
        for dim in _plugin_dimensions(p):
            if not getattr(dim, "id", ""):
                raise PluginError(f"插件 {pid} 存在缺少 id 的维度")
            if dim.id in dim_ids:
                raise PluginError(f"维度 id 重复: {dim.id}")
            dim_ids.add(dim.id)
            if not getattr(dim, "rules", None):
                raise PluginError(f"维度 {dim.id} 未定义规则")
            for rule in dim.rules:
                if not getattr(rule, "id", ""):
                    raise PluginError(f"维度 {dim.id} 存在缺少 id 的规则")
                if rule.id in rule_ids:
                    raise PluginError(f"规则 id 重复: {rule.id}")
                if not callable(getattr(rule, "detector", None)):
                    raise PluginError(f"规则 {rule.id} 的 detector 不可调用")
                rule_ids.add(rule.id)


def run_plugins(plugins: list[Any], root: str,
                context: PluginContext | None = None) -> dict:
    """运行插件，输出与核心引擎兼容的结果结构。"""
    plugins = list(plugins)
    if not plugins:
        raise PluginError("未提供插件")
    _validate_plugins(plugins)
    ctx = context or PluginContext.from_root(root)

    dimensions: dict[str, dict] = {}
    dim_names: dict[str, str] = {}
    findings: list[dict] = []
    violations: list[dict] = []
    plugin_info: list[dict] = []

    for plugin in plugins:
        pid = getattr(plugin, "id", "")
        plugin_info.append({
            "id": pid,
            "name": getattr(plugin, "name", pid),
            "version": getattr(plugin, "version", "0.0.0"),
            "description": getattr(plugin, "description", ""),
        })
        for dim in _plugin_dimensions(plugin):
            triggered: list[str] = []
            penalty = 0
            dim_findings: list[dict] = []
            for rule in dim.rules:
                raw = rule.detector(ctx) or []
                items = list(raw)
                if not items:
                    continue
                triggered.append(rule.id)
                penalty += int(rule.weight)
                rule_findings = []
                for item in items:
                    f = _coerce_finding(item, rule)
                    fd = _finding_dict(f, rule, pid, dim.id)
                    rule_findings.append(fd)
                    dim_findings.append(fd)
                findings.extend(rule_findings)
                violations.append({
                    "rule": rule.id,
                    "name": rule.name,
                    "engine": pid,
                    "dimension": dim.id,
                    "severity": rule.severity,
                    "output_level": rule.output_level,
                    "count": sum(int(x.get("count", 1)) for x in rule_findings),
                    "detail": rule.description or rule.name,
                })
            score = max(0, 100 - penalty)
            dimensions[dim.id] = {
                "score": score,
                "weight": dim.weight,
                "detail": {"triggered": triggered, "penalty": penalty},
            }
            dim_names[dim.id] = dim.name

    total_w = sum(float(d.get("weight", 1.0)) for d in dimensions.values())
    if total_w > 0:
        overall = sum(float(d["score"]) * float(d.get("weight", 1.0))
                      for d in dimensions.values()) / total_w
    else:
        overall = 0.0

    by_lang: dict[str, int] = {}
    for f in ctx.files:
        lang = f.get("lang", "unknown")
        by_lang[lang] = by_lang.get(lang, 0) + 1

    return {
        "overall": round(overall, 2),
        "is_plugin": True,
        "plugins": plugin_info,
        "dimensions": dimensions,
        "dim_names": dim_names,
        "plugin_violations": violations,
        "findings": findings,
        "files": {"total": len(ctx.files), "by_lang": by_lang},
        "version_info": {"sdk_version": SDK_VERSION},
    }


def _instantiate(obj: Any) -> Any:
    if isinstance(obj, type):
        obj = obj()
    return obj


def load_plugin_file(path: str | Path) -> Any:
    p = Path(path).resolve()
    if not p.is_file():
        raise PluginError(f"插件文件不存在: {p}")
    mod_name = f"archq_plugin_{hashlib.sha1(str(p).encode()).hexdigest()[:12]}"
    spec = importlib.util.spec_from_file_location(mod_name, p)
    if spec is None or spec.loader is None:
        raise PluginError(f"无法加载插件: {p}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    obj = getattr(mod, "PLUGIN", None)
    if obj is None:
        getter = getattr(mod, "get_plugin", None)
        if callable(getter):
            obj = getter()
    if obj is None:
        raise PluginError(f"插件文件未导出 PLUGIN 或 get_plugin(): {p}")
    return _instantiate(obj)


def _discover_entry_points() -> list[Any]:
    try:
        eps = importlib.metadata.entry_points()
        if hasattr(eps, "select"):
            eps = eps.select(group=ENTRY_POINT_GROUP)
        else:
            eps = eps.get(ENTRY_POINT_GROUP, [])
        return [_instantiate(ep.load()) for ep in eps]
    except Exception:
        return []


def load_plugins(paths: Iterable[str | Path] | None = None,
                 include_entry_points: bool = True) -> list[Any]:
    plugins: list[Any] = []
    seen: set[Path] = set()
    for raw in paths or []:
        p = Path(raw).resolve()
        files = sorted(p.glob("*.py")) if p.is_dir() else [p]
        for f in files:
            if f.name.startswith("_") or f.name == "__init__.py":
                continue
            if f in seen:
                continue
            seen.add(f)
            plugins.append(load_plugin_file(f))
    if include_entry_points:
        plugins.extend(_discover_entry_points())
    return plugins


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="arch-quality 插件 SDK 运行器")
    parser.add_argument("root", nargs="?", default=".", help="项目根目录")
    parser.add_argument("--plugin-dir", action="append", default=[],
                        help="插件目录（可重复）")
    parser.add_argument("--plugin", action="append", default=[],
                        help="插件 .py 文件（可重复）")
    parser.add_argument("--list", action="store_true", help="只列出发现的插件")
    parser.add_argument("--md", action="store_true", help="输出 Markdown 报告")
    parser.add_argument("--json", action="store_true", help="输出 JSON 报告")
    parser.add_argument("--sarif", action="store_true", help="输出 SARIF 2.1.0 报告")
    parser.add_argument("--output-prefix", default="plugin-report", help="输出文件前缀")
    args = parser.parse_args(argv)

    paths = list(args.plugin_dir) + list(args.plugin)
    plugins = load_plugins(paths, include_entry_points=not paths)
    if args.list:
        for p in plugins:
            print(f"{getattr(p, 'id', '?')}\t{getattr(p, 'name', '')}\t{getattr(p, 'version', '')}")
        return 0
    if not plugins:
        print("错误: 未发现插件（使用 --plugin-dir/--plugin 或 entry point arch_quality.plugins）",
              file=sys.stderr)
        return 2

    result = run_plugins(plugins, args.root)
    fmts = engine_cli.parse_formats(args)
    engine_cli.emit_reports(result, args.root, fmts, args.output_prefix,
                            "插件扩展评估报告")
    return 0


if __name__ == "__main__":
    sys.exit(main())
