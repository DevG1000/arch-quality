# 插件示例

本目录包含 arch-quality 插件 SDK 的最小可运行示例。

## 运行示例插件

```powershell
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif
```

输出写入当前项目的 `.opencode/arch-reports/<日期>/`：

- `plugin-report.md`
- `plugin-report.json`
- `plugin-report.sarif`

## 插件文件约定

- 导出 `PLUGIN = YourPlugin()`；
- 或导出 `get_plugin()` 返回插件实例；
- 插件继承 `arch_quality.plugin_sdk.Plugin`，实现 `dimensions()`；
- 维度/规则 id 在本次运行中必须唯一；
- 规则 `detector(ctx)` 返回 `Finding` / `dict` / `str` 的可迭代对象。

详细 API 见 `docs/zh/能力输出/03-插件SDK指南.md`。
