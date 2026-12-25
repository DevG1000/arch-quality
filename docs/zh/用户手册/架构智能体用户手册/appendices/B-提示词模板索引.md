# 附录 B：提示词模板索引

提示词模板统一入口：

- [用户提示词库 README](../../../能力输出/07-用户提示词库/README.md)
- [通用提示词模板](../../../能力输出/07-用户提示词库/00-通用提示词模板.md)
- [综合评估提示词模板](../../../能力输出/07-用户提示词库/01-综合评估提示词模板.md)
- [插件 SDK 提示词模板](../../../能力输出/07-用户提示词库/02-插件SDK提示词模板.md)

按维度快速选择：

| 场景 | Skill / 维度 | 提示词入口 |
|---|---|---|
| 标准架构质量 | `standard-quality` | 提示词库 README 对应行 |
| 多语言混合依赖 | `multilang-dependency` | 提示词库 README 对应行 |
| 模板元编程 | `template-metaprogramming` | 提示词库 README 对应行 |
| 数值算法精度 | `numerical-accuracy` | 提示词库 README 对应行 |
| 求解器/物理场 | `solver-physics-architecture` | 提示词库 README 对应行 |
| 几何/科学数据结构 | `geometry-consistency` | 提示词库 README 对应行 |
| 外部内核防腐 | `anti-corruption` | 提示词库 README 对应行 |
| 并行/异构计算 | `hpc-gpu-architecture` | 提示词库 README 对应行 |
| 化石代码/技术债 | `fossil-code-debt` | 提示词库 README 对应行 |

提示词基本骨架：

```text
请对 <PROJECT_PATH> 使用 <命令/引擎> 运行评估：
1) 生成 md/json/sarif 报告并给出报告路径；
2) 只根据报告内容解释，不重新计算分数；
3) 引用规则 ID、文件、行号/证据；
4) 区分 candidate 与 confirmed，说明 KNOWN_HOLES；
5) 输出主要问题、改进建议与限制。
```
