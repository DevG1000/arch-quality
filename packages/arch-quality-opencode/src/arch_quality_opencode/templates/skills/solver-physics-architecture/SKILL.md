---
name: solver-physics-architecture
description: >
  求解器和物理场模块化架构模式识别评估。Use when the user asks to evaluate
  multiphysics coupling architecture, solver modularity, plugin extension
  mechanisms, or cross-field data transfer. Covers 4 dimensions and 12 MPR rules
  (MPR-001 through MPR-012).
---

# 求解器和物理场模块化架构模式识别评估技能

评估工业软件中多物理场耦合系统的模块化架构质量。本技能作为架构质量评估的结构质量增强维度（权重 15%），在检测到多物理场项目时自动启用。

> **版本绑定**：详细 skill 定义见 `src/arch_quality/skills/solver-physics-architecture.md`
> - 指南版本：1.3
> - Skill 版本：1.0
> - 实现：`arch_metrics_solver_physics.py`（`SKILL_VERSION="1.0"`）

## 4 维评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 物理场模块边界完整性 | 25% | 模块职责边界、接口精简度、MMS 验证基准 |
| 多物理场耦合架构合理性 | 30% | 耦合架构模式选择、耦合逻辑集中度 |
| 插件式扩展架构支持度 | 25% | 统一接口动态加载、依赖关系形式化 |
| 跨场数据传递规范性 | 20% | 标准化数据结构、FMI 合规、格式转换统一性 |

评分算法详见 `src/arch_quality/skills/solver-physics-architecture.md`。

## 12 条 MPR 规则

| 规则 | 名称 | output_level | 说明 |
|:-----|:------|:------------:|:------|
| MPR-001 | 物理场模块边界识别 | **ERROR** | 多物理场求解器未以独立编译单元存在 |
| MPR-002 | 模块公开接口精简度 | **WARNING** | 模块导出 > 50 个公开接口 |
| MPR-003 | 模块数值验证基准完备性 | **ERROR** | 缺少 MMS 验证文件或目录 |
| MPR-004 | 耦合架构模式判定 | **WARNING** | 耦合架构模式与耦合强度不匹配 |
| MPR-005 | 耦合逻辑集中度 | **WARNING** | 耦合逻辑分散在各求解器文件中 |
| MPR-006 | 迭代收敛稳定性 | **WARNING** | 缺少收敛控制或迭代误差参数 |
| MPR-007 | 插件扩展完整性 | **WARNING** | 缺乏统一插件接口或注册机制 |
| MPR-008 | 跨模块依赖关系 | **ERROR** | 模块间依赖图中存在循环依赖 |
| MPR-009 | 接口版本管理 | **WARNING** | 接口变更未使用版本号/废弃标注 |
| MPR-010 | 跨场数据传递标准化 | **WARNING** | 缺乏统一 Field/Data 数据结构 |
| MPR-012 | 数据格式转换统一性 | **INFO** | 数据格式转换逻辑散落各处 |
| MPR-FMI | FMI 合规性 | **BONUS** | FMU 结构和接口合规性 |

## 使用场景

- 评估 CFD/CAE 求解器的模块化架构质量
- 检测多物理场耦合逻辑的集中度和合理性
- 检查插件扩展机制的统一性和完整性
- 评估跨场数据传递的规范性和标准化程度

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/solver-physics-architecture.md`
- 评估指南：`docs/zh/求解器和物理场模块化架构模式识别评估/求解器与物理场模块化架构模式识别评估指南.md`
- 验证案例集：`docs/zh/求解器和物理场模块化架构模式识别评估/求解器与物理场模块化架构模式识别评估验证案例集.md`
- 实现模块：`src/arch_quality/arch_metrics_solver_physics.py`
