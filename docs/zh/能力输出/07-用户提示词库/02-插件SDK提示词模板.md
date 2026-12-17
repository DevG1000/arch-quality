# 插件 SDK 用户提示词模板

> 面向第三方自定义维度/规则（不修改核心）。

```text
请运行插件评估 [项目路径]：
- 命令：python -m arch_quality.plugin_sdk --plugin-dir [插件目录] [项目路径] --md --json --sarif
- 读取 plugin-report.json / .md / .sarif，汇报：
  1) 插件 id/name/version 与维度得分；
  2) plugin_violations 与 findings（rule/file/line、candidate/confirmed）；
  3) 插件结果与综合报告/CI gate 的关系（默认独立报告，不自动进入综合 gate）；
  4) 插件输出的局限与误报风险。
- 不要修改插件结果或把插件维度并入综合总分；不要把 candidate 升级为 confirmed；评估只读。
```

示例插件：`examples/plugins/demo_plugin.py`；API 见 `../03-插件SDK指南.md`。
