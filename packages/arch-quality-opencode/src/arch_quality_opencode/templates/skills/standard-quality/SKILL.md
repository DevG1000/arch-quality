---
name: standard-quality
description: >
  软件架构质量评估（基础维度）。Use when the user asks to evaluate software
  architecture quality, structural quality, design quality, documentation quality,
  evolution quality, modularity, coupling, cohesion, test coverage, SOLID principles,
  or architecture maintainability. Covers 4 dimensions, 16 sub-dimensions and 12 SAR
  rules (SAR-001 through SAR-012).
---

# 软件架构质量评估技能

评估通用软件架构质量，覆盖结构质量、设计质量、文档质量、演进质量 4 大维度（16 个子维度）和 12 条 SAR 内置规则。作为架构质量评估的**基础维度**，对所有项目自动启用（权重 30%）。

> **版本绑定**：详细 skill 定义见 `src/arch_quality/skills/arch-quality.md`
> - 指南版本：2.3
> - Skill 版本：2.3
> - 实现：`arch_metrics_standard.py`

## 4 维评分模型

| 维度 | 权重 | 子维度 | 说明 |
|:-----|:----:|:-------|:------|
| 结构质量 | 30% | 模块化/耦合度/内聚度/复杂度/测试覆盖度 | 代码库的模块组织与可维护性 |
| 设计质量 | 25% | SOLID/设计模式/架构风格/反模式 | 设计决策质量与设计债务 |
| 文档质量 | 20% | README/CHANGELOG/ADR/注释/JSDoc/架构文档 | 项目文档完备性 |
| 演进质量 | 25% | 历史追溯/债务趋势/依赖过时/废弃代码/增量质量/问题扣分 | 项目持续演进能力 |

评分算法详见 `src/arch_quality/skills/arch-quality.md`。

## 12 条 SAR 规则

| 规则 | 名称 | output_level | severity | 说明 |
|:-----|:------|:------------:|:--------:|:------|
| SAR-001 | 模块化失衡 | **WARNING** | MEDIUM | 平均每目录文件数偏离理想值 5 过远 |
| SAR-002 | 高耦合 | **WARNING** | MEDIUM | 平均导入数超标 |
| SAR-003 | 低内聚 | **WARNING** | MEDIUM | 超大文件占比过高 |
| SAR-004 | 高复杂度 | **WARNING** | HIGH | >200 行文件占比高 |
| SAR-005 | 测试覆盖不足 | **WARNING** | MEDIUM | 4 层测试覆盖度 < 50 |
| SAR-006 | God Class | **WARNING** | HIGH | 类 >300 行且方法 >10 |
| SAR-007 | Long Method | **WARNING** | MEDIUM | 函数 >100 行 |
| SAR-008 | 分层依赖方向违反 | **WARNING** | MEDIUM | 低层模块依赖高层 |
| SAR-009 | 接口膨胀 | **INFO** | LOW | 接口方法数 >5 |
| SAR-010 | 文档缺失 | **WARNING** | HIGH | 文档质量得分 < 50 |
| SAR-011 | 依赖严重过时 | **ERROR** | HIGH | 依赖版本严重过时 |
| SAR-012 | 项目不活跃 | **ERROR** | HIGH | 近 3 个月无 Git 提交 |

## 使用场景

- 全面评估软件架构质量（4 维综合评分）
- 检测模块化/耦合/内聚/复杂度问题
- 评估测试覆盖度（4 层：目录/语言/文件比/绑定层）
- 检查 SOLID 原则合规与设计债务（God Class/Long Method）
- 评估文档完备性（README/CHANGELOG/ADR）
- 监控项目演进健康度（Git 活跃度/债务趋势/依赖状态）

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/arch-quality.md`
- 评估指南：`docs/zh/架构质量标准/软件架构质量评估指南（2.3版）.md`
- 验证案例集：`docs/zh/架构质量标准/软件架构质量评估验证案例集（1.3).md`
- 开发方案：`docs/zh/架构质量标准/软件架构质量评估Skill开发方案.md`
- 实现模块：`src/arch_quality/arch_metrics_standard.py`
- 一致性检查：`scripts/consistency_check_standard.py`