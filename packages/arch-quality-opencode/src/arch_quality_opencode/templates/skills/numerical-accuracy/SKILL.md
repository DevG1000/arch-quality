---
name: numerical-accuracy
description: >
  数值算法正确性与精度保障评估。Use when the user asks to evaluate numerical algorithm correctness,
  numerical stability, round-off error, MMS verification, discretization error, or numerical regression
  coverage. Covers 6 dimensions and 12 NVR rules (NVR-001 through NVR-012).
---

# 数值算法正确性与精度保障评估技能

评估工业软件中数值算法的正确性与精度保障水平。本技能作为架构质量评估的结构质量增强维度（权重 10%），在检测到数值密集型项目时自动启用。

> **版本绑定**：详细 skill 定义见 `src/arch_quality/skills/numerical-accuracy.md`
> - 指南版本：1.7
> - Skill 版本：1.5
> - 实现：`arch_metrics_numerical_accuracy.py`（`GUIDE_VERSION="1.7"`）

## 6 维评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 数值稳定性保障 | 25% | 算法在病态输入或扰动下是否稳定 |
| 舍入误差与数值敏感度控制 | 20% | 浮点误差累积、相消性损失等是否受控 |
| 验证完备性 | 20% | 是否通过 MMS 等方法进行系统验证 |
| 误差估计与控制 | 15% | 离散误差和迭代误差是否被估计和控制 |
| 数值回归测试覆盖 | 10% | 关键数值模块是否具备回归测试保护 |
| 数值债务密度 | 10% | 历史累积的数值技术债占比 |

评分算法详见 `src/arch_quality/skills/numerical-accuracy.md`。

## 12 条 NVR 规则

| 规则 | 名称 | output_level | 说明 |
|:-----|:------|:------------:|:------|
| NVR-001 | 数值稳定性溢出 | **ERROR** | 未检测到 CFL 稳定性措施或时间步控制 |
| NVR-002 | 条件数超限 | ❌ **不触发**（已修正为检测预处理器）| 有预处理器则条件数可控 |
| NVR-003 | 相消性损失 | **WARNING** | 有动态工具时降级（默认 ERROR）|
| NVR-004 | 累积误差失控 | **WARNING** | 浮点累加未使用补偿算法 |
| NVR-005 | MMS 验证缺失 | **ERROR** | 数值算法模块缺少方法制解验证 |
| NVR-006 | 观察阶偏差 | **ERROR** | 观察阶与理论阶偏差 > 0.2 |
| NVR-007 | 离散误差未控 | **WARNING** | 网格收敛性研究缺失 |
| NVR-008 | 迭代误差未控 | **WARNING** | 未检测到合理的迭代容差 |
| NVR-010 | 回归测试缺失 | **WARNING** | 关键数值模块缺少回归测试 |
| NVR-011 | 回归允许值缺失 | **INFO** | 回归测试未设精度断言阈值 |
| NVR-012 | 数值债务密度 | **INFO** | 数值技术债密度 > 30% |

## 使用场景

- 评估 CFD/CAE/FEM 求解器的数值稳定性
- 检测浮点舍入误差导致的精度退化风险
- 检查方法制解验证（MMS）的完备性
- 评估数值回归测试覆盖率和质量
- 识别数值技术债集中的模块

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/numerical-accuracy.md`
- 评估指南：`docs/zh/数值算法正确性与精度保障评估指南.md`
- 验证案例集：`docs/zh/数值算法正确性与精度保障评估验证案例集.md`
- 实现模块：`src/arch_quality/arch_metrics_numerical_accuracy.py`
- FAW：`docs/zh/数值算法精度与稳定性评估FAQ.md`
- 阈值评审：`docs/zh/数值稳定性阈值评审意见书.md`
- 一致性分析：`docs/zh/指南_Skill_实现一致性分析.md`
