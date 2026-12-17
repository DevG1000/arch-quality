# arch-quality 培训包

> **版本**：1.0
> **日期**：2026-12-17
> **状态**：H4 WP-4.4 交付物

## 1. 适用对象

| 角色 | 目标 |
|------|------|
| 评估使用者 | 会运行 CLI/UI，能读懂 md/json/sarif 报告与 gate 含义 |
| 架构评估师 | 能选引擎/配置 profile、解释维度/规则、识别候选与确认项 |
| 扩展开发者 | 能用插件 SDK 或正式引擎新增维度/规则并提交测试与文档 |

## 2. 前置条件

- Python 3.10+；
- 已按 [安装部署指南](../../安装部署指南.md) 安装 `pip install -e ".[ui,config]"`；
- 了解 Git/命令行；扩展开发者需了解 pytest 与 Python 基础。

## 3. 课程结构

| 模块 | 内容 | 时长 |
|------|------|-----:|
| Workshop 1 | 快速入门：运行评估、读报告、用面板、看 SARIF | 2 小时 |
| Workshop 2 | 扩展开发：插件 SDK、自定义维度/规则、测试 | 2 小时 |
| Workshop 3 | 智能体评估：安装 agent、解读报告、harness 验证（可选） | 1.5–2 小时 |
| 认证草案 | 能力分级、考核方式、复评与伦理 | 自学/考核 |

## 4. 材料

- [workshop-01-快速入门.md](workshop-01-快速入门.md)
- [workshop-02-插件开发.md](workshop-02-插件开发.md)
- [workshop-03-智能体评估.md](workshop-03-智能体评估.md)
- [认证草案.md](认证草案.md)
- [facilitator-guide.md](facilitator-guide.md)
- 公开文档：`docs/zh/能力输出/02-Skill开发指南-v2.md`、`03-插件SDK指南.md`、`07-用户提示词库/README.md`
- 示例项目：`tests/mutation/projects/`、任意本地 Git 项目

## 5. 学习产出

完成两个 workshop 后，学员应能：

1. 独立运行 `arch-quality` / 单引擎 / 插件 SDK；
2. 解释总分、维度分、关键明细、findings、candidate/confirmed、gate；
3. 阅读 Markdown/JSON/SARIF 报告并定位到文件/规则；
4. 编写一个最小插件并生成三种格式报告；
5. 知道何时用插件、何时升级为正式引擎。

## 6. 考核建议

- Workshop 1：完成一次评估并提交报告解读（≥5 条发现/结论）；
- Workshop 2：提交一个可运行的插件 + 测试 + md/json/sarif 报告；
- 认证：见 `认证草案.md`（草案，不构成正式认证）。

> 培训材料随工具版本演进；以 `docs/zh/标准发布/` 与 `docs/zh/能力输出/` 最新版本为准。
