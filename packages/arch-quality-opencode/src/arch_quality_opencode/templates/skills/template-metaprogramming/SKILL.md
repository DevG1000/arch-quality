---
name: template-metaprogramming
description: >
  模板元编程与编译时依赖膨胀评估。 Use when the user asks to evaluate C++ template
  metaprogramming abuse, compile-time dependency bloat, hot template headers, template
  instantiation duplication, header impact radius, template nesting depth, binary bloat,
  or unnecessary templating. Covers 6 dimensions and 12 MLR rules (MLR-013 through MLR-024).
---

# 模板元编程与编译时依赖膨胀评估技能

评估 C++ 项目中模板的滥用程度和编译时依赖膨胀风险。本技能作为架构质量评估的结构质量增强维度（原始权重 15%，归一后 13.64%），在检测到 C++ 文件时自动启用。

> **版本绑定**：详细 skill 定义见 `src/arch_quality/skills/template-metaprogramming.md`
> - 版本：4.0（对齐《模板元编程与编译时依赖膨胀评估指南(4.0)版》）
> - 实现：`arch_metrics_template.py`

## 6 维评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 编译时扇入 | 20% | 头文件被多少编译单元包含，影响重编译范围 |
| 模板实例化重复率 | 20% | 同一模板在多少 .cc 中重复实例化 |
| 头文件影响半径 | 15% | 修改头文件通过 include 链影响多少文件 |
| 模板嵌套深度 | 10% | 递归模板或深层嵌套的复杂程度 |
| 二进制膨胀率 | 15% | 模板代码占总代码比 |
| 不必要的模板化 | 20% | 镜金模板：可用普通函数替代却使用了模板 |

评分算法详见 `src/arch_quality/skills/template-metaprogramming.md`。

## 12 条 MLR 规则

| 规则 | 名称 | output_level | 可豁免后 | 说明 |
|:-----|:------|:------------:|:----------------:|:------|
| MLR-013 | 热模板头文件 | WARNING | 否 | 影响编译单元>50 |
| MLR-014 | 模板重复实例化 | WARNING | INFO（专用注解） | 重复率>40%，无缓解 |
| MLR-015 | 头文件传染链过长 | WARNING | 否 | 影响半径>80 |
| MLR-016 | 模板嵌套深度过高 | WARNING | 否 | 深度>10 |
| MLR-017 | 二进制膨胀超出控制 | WARNING | INFO（专用注解+绩效证据） | 膨胀率>35% |
| MLR-018 | 虚泛型（镜金模板） | WARNING | INFO（预留接口） | 仅 1 个实例类型未实现 |
| MLR-019 | 未使用 extern template 优化 | INFO | 否 | 二进制级别 |
| MLR-020 | 头文件内不必要模板定义 | WARNING | 否 | 非 inline 模板定义 |
| MLR-021 | 模板定义乱放全局命名空间 | INFO | 否 | 二进制级别 |
| MLR-022 | 递归模板导致实例化爆炸 | **ERROR** | 否 | 无限递归模板 |
| MLR-023 | 同一模板在多处重复实例化 | WARNING | 否 | 与 MLR-014 合并计分 |
| MLR-024 | 头文件循环依赖 | **ERROR** | 否（模块化时 LOW） | 存在循环 |

## 豁免注解

- `@template_specialization_required` — MLR-014 专用，扫到后由 WARNING 降为 INFO
- `@allow_binary_bloat` — MLR-017 专用，**4 字段必填**（绩效证据），缺任一字段无效、保持 WARNING
- `@reserved_for_future_extension` — MLR-018 专用，扫到后由 WARNING 降为 INFO

## 使用场景

- 评估 CAD/CAE/CAx C++ 项目的编译时依赖膨胀
- 检测热模板头文件和模板实例化重复
- 检查头文件传染链与循环依赖
- 识别镜金模板和不必要的模板化

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/template-metaprogramming.md`
- 评估指南（4.0 版）：`docs/zh/模板元编程与编译时依赖膨胀评估指南（4.0版）.md`
- 验证案例库（4.1 版）：`docs/zh/模板元编程与编译时依赖膨胀验证案例库（4.1版）.md`
- 实现模块：`src/arch_quality/arch_metrics_template.py`
