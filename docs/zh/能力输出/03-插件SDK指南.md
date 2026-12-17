# 插件 SDK 指南

> **版本**：1.0（SDK 1.0.0）
> **日期**：2026-12-17
> **状态**：H4 WP-4.3 交付物

## 1. 目标

让第三方**不修改 arch-quality 核心代码**即可注册自定义维度和规则，并复用统一的 md/json/sarif 报告输出。

## 2. 快速开始

```powershell
# 等价入口：arch-quality-plugin --plugin-dir examples/plugins . --md --json --sarif
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif
```

只列插件：

```powershell
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins --list
```

输出文件：

```text
<项目>/.opencode/arch-reports/<日期>/plugin-report.md
<项目>/.opencode/arch-reports/<日期>/plugin-report.json
<项目>/.opencode/arch-reports/<日期>/plugin-report.sarif
```

## 3. 最小插件

```python
from arch_quality.plugin_sdk import (
    Plugin, DimensionSpec, RuleSpec, Finding, PluginContext,
)

class MyPlugin(Plugin):
    id = "my-plugin"
    name = "我的插件"
    version = "1.0.0"

    def dimensions(self):
        return [
            DimensionSpec(
                id="my.dim",
                name="我的维度",
                weight=1.0,
                rules=[
                    RuleSpec(
                        id="MY-001",
                        name="规则名",
                        weight=50,
                        severity="MEDIUM",
                        output_level="WARNING",
                        detector=self.detect,
                    )
                ],
            )
        ]

    @staticmethod
    def detect(ctx: PluginContext):
        out = []
        for f in ctx.source_files({".py"}):
            if "TODO" in ctx.read_text(f["path"]):
                out.append(Finding(rule="MY-001", message="发现 TODO",
                                   file=f["path"], candidate=True))
        return out

PLUGIN = MyPlugin()
```

- 文件需导出 `PLUGIN = instance` 或 `get_plugin()`；
- 插件 id、维度 id、规则 id 必须唯一；
- `detector(ctx)` 返回 `Finding` / `dict` / `str` 的可迭代对象。

## 4. API 参考

### `Finding`

| 字段 | 默认 | 说明 |
|------|------|------|
| `rule` | `""` | 规则 id；空时用 `RuleSpec.id` |
| `message` | `""` | 命中说明 |
| `file` / `line` | `None` | 代码位置（可空） |
| `severity` | `""` | 空时用 `RuleSpec.severity` |
| `output_level` | `""` | 空时用 `RuleSpec.output_level` |
| `count` | `1` | 命中数量 |
| `candidate` | `False` | 是否候选（需人工确认） |

### `RuleSpec`

`id`、`name`、`detector`、`weight`（默认 20）、`severity`（MEDIUM）、`output_level`（WARNING）、`description`。

### `DimensionSpec`

`id`、`name`、`rules`、`weight`（默认 1.0）、`description`。

### `Plugin`

类属性 `id`/`name`/`version`/`description`，实现 `dimensions()`。

### `PluginContext`

- `root`：项目绝对路径；
- `files`：`FileIndex` 文件清单（`path`、`abs_path`、`ext`、`lang`）；
- `read_text(path)`：安全读取（自动编码探测）；
- `source_files(exts=None)`：按扩展名过滤文件。

### 函数

- `load_plugin_file(path)` / `load_plugins(paths, include_entry_points=True)`；
- `run_plugins(plugins, root)`：运行并返回核心兼容结果；
- `PluginError`：加载/校验/执行错误。

## 5. 入口发现

1. `--plugin-dir <目录>`：加载目录下所有非 `_` 开头的 `.py`；
2. `--plugin <文件>`：加载单个文件；
3. 未传路径时发现 entry point：

```toml
[project.entry-points."arch_quality.plugins"]
my_plugin = "my_pkg.my_plugin:PLUGIN"
```

## 6. 结果结构

```json
{
  "overall": 70.0,
  "is_plugin": true,
  "plugins": [{"id": "...", "name": "...", "version": "..."}],
  "dimensions": {"my.dim": {"score": 70.0, "weight": 1.0,
                             "detail": {"triggered": ["MY-001"], "penalty": 30}}},
  "dim_names": {"my.dim": "我的维度"},
  "plugin_violations": [{"rule": "MY-001", "name": "...",
                          "severity": "MEDIUM", "output_level": "WARNING",
                          "count": 1, "detail": "..."}],
  "findings": [{"rule": "MY-001", "engine": "my-plugin", "dimension": "my.dim",
                "level": "warning", "message": "...", "file": "src/a.py",
                "line": 1, "candidate": true}],
  "files": {"total": 10, "by_lang": {"python": 10}},
  "version_info": {"sdk_version": "1.0.0"}
}
```

- `findings` 可直接进入 SARIF（`build_sarif`）；
- 维度得分：`max(0, 100 - Σ 触发规则 weight)`；
- 总分为维度得分按 `weight` 加权平均。

## 7. 测试与质量门禁

- `tests/test_plugin_sdk.py` 覆盖：demo 运行、CLI JSON、重复规则 id、无导出文件、文件过滤；
- 插件新增后至少补：
  - 正/反例检测；
  - 重复 id / 缺 detector 校验；
  - md/json/sarif 输出；
  - 无命中时 score=100。

## 8. 限制

- 插件报告是**独立报告**（`plugin-report.*`），不自动并入综合评分；
- 插件结果默认不参与综合报告的 CI gate；进入门禁需升级为正式引擎并完成 WP-5 验证；
- 不做缓存/`--scan`（插件应保持轻量；需要缓存时自行实现）；
- 插件是受信任本地 Python 代码，运行即可执行任意代码；CI 中只加载受审插件；
- 静态分析启发式存在误报/漏报；`candidate` 标注需人工复核。
