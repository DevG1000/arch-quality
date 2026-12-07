# H3 流程固化 SOP：新增评估维度与文档包

> 版本：1.0
> 日期：2026-11-25
> 关联：《基于 OPENCODE 的架构质量评估 SKILL 开发指南》

## 1. 适用范围

新增/修改一个评估维度时使用，覆盖 5 类文档：

1. 评估指南（Guide）
2. 设计依据（Design Rationale）
3. 验证案例集（Case Set）
4. Skill 定义（src + .opencode）
5. 工具、测试、回归与 CI 门禁

## 2. 标准流程

```text
范围与边界
  → 维度/规则设计
  → 元模型注册
  → 文档包（Guide/Design/Cases/Skill）
  → 工具实现
  → 测试/变异/回归
  → validator/consistency/coverage
  → CI 门禁
  → 知识库沉淀
```

## 3. 五类文档要求

| 类型 | 必填内容 | 校验 |
|:--|:--|:--|
| 指南 | 维度定义、权重、规则表、评分算法、可行性矩阵 | 与 Skill/Tool 规则 ID 一致 |
| 设计依据 | 必要性、边界裁决、四层催化模型、失败案例 | 与指南作用域一致 |
| 案例集 | A/B/C 类案例、合成正反例、覆盖矩阵 | 每条规则 ≥1 用例 |
| Skill | 领域知识 + 评分算法 + 规则说明 | GUIDE/SKILL 版本绑定 |
| 工具/测试 | 引擎、单元/变异/集成/回归、CI 门禁 | validator/consistency/coverage PASS |

## 4. 评审门禁

- P0 = 0；
- P1 必须修复或有明确豁免；
- 权重必须由用户确认；
- 不可静态判定项必须登记 KNOWN_HOLES，不得伪造覆盖；
- 低置信度规则不得直接 ERROR。

## 5. 校验命令

```text
python scripts/validate_meta_model.py
python scripts/consistency_check.py --engine all
python scripts/gen_rule_coverage_matrix.py --check
python -m pytest tests/
```

## 6. 规则

- 规则 ID 连续，每引擎 12 条；
- 权重和 = 100%；
- 文档/Skill/Tool 三方一致；
- 新增维度不得劣化既有回归；
- 跨环境必须满足 WP-11 矩阵。
