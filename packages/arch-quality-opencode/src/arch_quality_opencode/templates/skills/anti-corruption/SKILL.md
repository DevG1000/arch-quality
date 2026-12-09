---
name: anti-corruption
description: >
  外部科学内核与几何内核的封装与防腐层评估。Use when the user asks to evaluate
  anti-corruption layer quality, direct external kernel API access, kernel type
  leakage, STEP/IGES/IFC data exchange anti-corruption, wrapper coverage, or
  version guards. Covers 4 dimensions and 12 ACL rules (ACL-001 through ACL-012).
---

# 外部科学内核与几何内核的封装与防腐层评估技能

评估工业软件中外部内核（OCCT/CGAL 等）与外部标准数据交换（STEP/IGES/IFC）的防腐层质量。作为结构质量增强维度，权重候选 10%~15%（H2 归一化定案），在检测到外部内核/数据交换标准引用时自动启用。

> **版本绑定**：详细 skill 见 `src/arch_quality/skills/anti-corruption.md`
> - 指南版本：1.3
> - Skill 版本：1.0
> - 实现：`arch_metrics_anti_corruption.py`（`SKILL_VERSION="1.0"`）

## 4 维度评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 外部内核访问防腐 | 30% | 直连内核 API/类型泄漏/错误处理封装 |
| Wrapper 覆盖度与演进守卫 | 15% | 核心 API 覆盖度/版本守卫 |
| 数据交换防腐 | 30% | STEP/IGES/IFC 集中读写/错误处理/格式直连 |
| 保真度与外部标准一致性 | 25% | round-trip 测试/单位公差换算/AP 版本守卫（任一基础层<60 递进折半）|

评分算法见 `src/arch_quality/skills/anti-corruption.md`。科学内核（PETSc/deal.II/VTK）已接入检测（KSP/SNES/TS、dealii::Triangulation/DoFHandler、vtkSmartPointer/vtkPolyData）；A 类样本见 `科学内核A类样本.md`。

## 12 条 ACL 规则

| 规则 | 名称 | output_level | 说明 |
|:-----|:------|:------------:|:------|
| ACL-001 | 直连内核 API | **ERROR** | wrapper 白名单外引用内核符号 |
| ACL-002 | 核心 API wrapper 覆盖度 | **INFO** | 覆盖度 < 阈值（启发式）|
| ACL-003 | 内核版本守卫 | **INFO** | 缺少 `#if OCC_VERSION` |
| ACL-004 | 内核类型泄漏 | **WARNING** | wrapper 公开签名出现外部类型 |
| ACL-005 | 错误处理封装 | **WARNING** | 内核调用点失败未检查 |
| ACL-006 | 数据交换往返保真度测试存在性（加分项）| **INFO** | 缺失仅提示，非违规扣分 |
| ACL-007 | STEP/IGES/IFC 读写防腐 | **ERROR** | import/export 模块外格式符号散落 |
| ACL-008 | 单位换算魔法因子 | **INFO** | 数据交换上下文魔法因子 |
| ACL-009 | 公差换算魔法因子 | **INFO** | 公差魔法因子 |
| ACL-010 | 标准版本守卫 | **INFO** | 缺少 AP203/214/242 声明 |
| ACL-011 | 导入导出错误处理 | **WARNING** | reader/writer 无错误码检查 |
| ACL-012 | 格式直连检测 | **WARNING** | 专用模块外格式符号引用密度超阈值 |

## 使用场景

- 评估 CAD/CAE 平台外部内核封装（wrapper）质量与升级影响面
- 检查 STEP/IGES/IFC 数据交换的防腐形态（集中读写/错误处理/round-trip）
- 检查内核类型泄漏、版本守卫与布尔操作失败处理

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/anti-corruption.md`
- 评估指南：`docs/zh/外部科学内核与几何内核的封装与防腐层评估/外部科学内核与几何内核的封装与防腐层评估指南.md`
- 验证案例集：`docs/zh/外部科学内核与几何内核的封装与防腐层评估/外部科学内核与几何内核的封装与防腐层评估验证案例集.md`
- 实现模块：`src/arch_quality/arch_metrics_anti_corruption.py`