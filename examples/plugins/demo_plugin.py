# -*- coding: utf-8 -*-
"""最小插件示例（H4 WP-4.3）。

演示：不修改 arch-quality 核心，注册一个自定义维度 + 两条规则。

运行：
    python -m arch_quality.plugin_sdk --plugin-dir examples/plugins \
        <项目路径> --md --json --sarif
"""
from __future__ import annotations

import re

from arch_quality.plugin_sdk import (
    DimensionSpec, Finding, Plugin, PluginContext, RuleSpec,
)

SOURCE_EXTS = {".py", ".cxx", ".cpp", ".cc", ".hxx", ".hpp", ".h", ".c", ".txx"}
_TODO_RE = re.compile(r"\b(?:TODO|FIXME)\b")


class DemoPlugin(Plugin):
    id = "demo-docs"
    name = "Demo 文档规范插件"
    version = "1.0.0"
    description = "示例插件：检查源文件许可证头与 TODO/FIXME 标记。"

    def dimensions(self):
        return [
            DimensionSpec(
                id="demo.docs",
                name="示例：许可证头与 TODO 标记",
                weight=1.0,
                description="演示如何在插件中注册自定义维度与规则。",
                rules=[
                    RuleSpec(
                        id="DEMO-001",
                        name="缺少许可证头",
                        weight=50,
                        severity="MEDIUM",
                        output_level="WARNING",
                        description="源文件前 5 行未发现 SPDX-License-Identifier 或 Copyright。",
                        detector=self._detect_license,
                    ),
                    RuleSpec(
                        id="DEMO-002",
                        name="存在 TODO/FIXME 标记",
                        weight=30,
                        severity="LOW",
                        output_level="INFO",
                        description="源文件中发现 TODO/FIXME 待办标记。",
                        detector=self._detect_todo,
                    ),
                ],
            )
        ]

    @staticmethod
    def _detect_license(ctx: PluginContext):
        findings = []
        for f in ctx.source_files(SOURCE_EXTS):
            try:
                head = "\n".join(ctx.read_text(f["path"]).splitlines()[:5])
            except Exception:
                continue
            if "SPDX-License-Identifier" not in head and "Copyright" not in head:
                findings.append(Finding(
                    rule="DEMO-001",
                    message="源文件前 5 行未发现 SPDX/Copyright 头",
                    file=f["path"],
                    line=1,
                    candidate=True,
                ))
        return findings

    @staticmethod
    def _detect_todo(ctx: PluginContext):
        findings = []
        for f in ctx.source_files(SOURCE_EXTS):
            try:
                text = ctx.read_text(f["path"])
            except Exception:
                continue
            n = len(_TODO_RE.findall(text))
            if n:
                findings.append(Finding(
                    rule="DEMO-002",
                    message=f"发现 {n} 处 TODO/FIXME 标记",
                    file=f["path"],
                    count=n,
                    candidate=True,
                ))
        return findings


PLUGIN = DemoPlugin()
