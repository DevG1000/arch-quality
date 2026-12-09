---
name: multilang-dependency
description: >
  多语言混合依赖评估。 Use when the user asks to evaluate cross-language
  coupling intensity, cross-language impact radius, callback depth, binding-layer
  interface consistency, script out-of-bounds access, or cross-language circular
  dependencies. Covers 6 dimensions and 12 MLR rules (MLR-001 through MLR-012).
---

# 多语言混合依赖评估技能

多语言混合依赖评估：衡量混合语言项目中跨语言调用的耦合度、影响半径和绑定质量。本技能作为架构质量评估的结构质量增强维度（原始权重 15%，归一后 13.64%），在检测到多语言文件时自动启用。

> **版本绑定**：详细 skill 定义见 `src/arch_quality/skills/multilang-dependency.md`
> - 实现：`arch_metrics_multilang.py`

## 6 维评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 跨语言调用强度 | 15% | 模块被其他语言调用的频率 |
| 跨语言影响半径 | 20% | 修改一处跨语言接口影响多少模块 |
| 跨语言回调深度 | 10% | 跨语言调用链的最大深度 |
| 绑定层接口一致性 | 25% | 原生 API 与绑定 API 签名是否匹配 |
| 脚本越界访问 | 15% | 脚本层是否直接访问引擎内部结构 |
| 跨语言循环依赖 | 15% | 跨语言依赖图中是否存在循环 |

评分算法详见 `src/arch_quality/skills/multilang-dependency.md`。

## 12 条 MLR 规则

| 规则 | 名称 | severity | 说明 |
|:-----|:------|:--------:|:------|
| MLR-001 | 跨语言循环依赖检测 | HIGH | 跨语言依赖图存在循环 |
| MLR-001b | 同语言模块级循环检测 | MEDIUM/INFO | 同语言模块循环 |
| MLR-002 | 绑定层接口缺失 | HIGH | 原生接口未在绑定层注册 |
| MLR-003 | 绑定层签名不匹配 | HIGH | 绑定签名与原生 API 不匹配 |
| MLR-004 | 脚本直接访问内部 | HIGH | 脚本越过 API 边界直接访问内部 |
| MLR-004b | Tcl 命名空间违规 | MEDIUM/INFO | Tcl 命名空间违规 |
| MLR-005 | 跨语言回调深度超标 | MEDIUM | 回调链深度过深 |
| MLR-006 | 热点模块（高频调用） | MEDIUM | 高频被跨语言调用的热点模块 |
| MLR-007 | TNT 模块（影响半径超标） | MEDIUM | 影响半径过大 |
| MLR-008 | GIL 死锁风险 | HIGH | GIL 释放不当导致死锁 |
| MLR-009 | 绑定层使用通用类型 | MEDIUM | 绑定使用 void*/通用类型 |
| MLR-010 | FFI 内存所有权混乱 | HIGH/MEDIUM/LOW | C/C++ malloc 直接跨语言传递 |
| MLR-011 | 小数据频繁跨语言传输 | LOW | 小数据频繁跨语言调用 |
| MLR-012 | Fortran 缺少 ISO_C_BINDING | MEDIUM/INFO | Fortran 未使用 ISO_C_BINDING |

## 使用场景

- 评估混合语言项目（C++/C/Fortran + Python/Tcl/SWIG）的跨语言耦合
- 检测绑定层（pybind11/SWIG/ctypes）接口一致性问题
- 检查脚本层越界访问与内存所有权混乱
- 识别跨语言循环依赖和热点模块

## 相关文件

- 详细 skill 定义：`src/arch_quality/skills/multilang-dependency.md`
- 评估指南：`docs/zh/多语言混合依赖评估指南.md`
- 验证案例库：`docs/zh/多语言混合依赖验证案例库.md`
- 实现模块：`src/arch_quality/arch_metrics_multilang.py`
