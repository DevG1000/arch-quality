# Workshop 2：插件开发（2 小时）

## 目标

- 理解插件 SDK 生命周期；
- 编写/修改一个自定义维度插件；
- 生成 md/json/sarif 并跑通测试。

## 准备

```powershell
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins --list
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif
```

阅读：`docs/zh/能力输出/03-插件SDK指南.md`。

## 步骤 1：运行 demo（15 分钟）

查看 `examples/plugins/demo_plugin.py`，确认：

- `PLUGIN = DemoPlugin()`；
- `dimensions()` 返回 `DimensionSpec`；
- 两条规则 `DEMO-001/002` 的 detector 返回 `Finding`。

观察输出中的 `demo.docs` 维度分与 `plugin_violations`。

## 步骤 2：新增一条规则（35 分钟）

在 demo 插件中新增 `DEMO-003`：

- 规则名：`禁止裸 print`（或自定义规则）；
- 检测 `.py` 文件中 `print(`；
- weight 20，severity LOW，output_level INFO；
- 返回 `Finding(file=..., line=..., candidate=True)`。

运行：

```powershell
python -m pytest tests/test_plugin_sdk.py -q
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif
```

检查：`DEMO-003` 是否出现在 `plugin_violations` 与 SARIF `results` 中。

## 步骤 3：写测试（30 分钟）

新增测试用例：

1. 临时项目含 `print(` → 规则命中；
2. 临时项目不含 → 不命中且维度分 100；
3. 重复规则 id → `PluginError`；
4. md/json/sarif 文件生成。

## 步骤 4：结果解读（20 分钟）

思考并回答：

- 插件维度分怎么算？总分怎么加权？
- 为什么 `Finding` 的 `severity`/`output_level` 可以为空？
- 插件默认是否参与综合报告 gate？如何升级为正式引擎？
- 插件输出如何进入 SARIF？

## 步骤 5：展示与评审（20 分钟）

每人/每组展示：

- 插件 id/维度/规则；
- 一次真实运行结果；
- 一条误报/漏报风险与改进。

## 验收

- 插件可运行，`plugin-report.md/json/sarif` 生成；
- 至少 3 条测试通过；
- 能解释插件的边界（不自动进入综合评分/CI gate）。
