---
name: fossil-code-debt
description: 化石代码与技术债评估。Use when the user asks to evaluate F77/COMMON/IMPLICIT, deprecated C++ APIs, K&R C, dead code, clones, or technical-debt density. Covers 4 dimensions and 12 FOS rules (FOS-001 through FOS-012).
---

# 化石代码与技术债评估

## 快速入口

```bash
python -m arch_quality.arch_metrics_fossil_code <项目路径> --json
arch-quality-fossil <项目路径> --json
```

## 4 子维（权重）

| 子维 | 权重 |
|:--|:-:|
| 历史遗留 API 与语言方言 | 30% |
| 死代码与不可达逻辑 | 20% |
| 重复代码与重复实现 | 20% |
| 技术债密度与可维护性 | 30% |

## 12 规则

| 规则 | 名称 | severity | output_level | 置信度 |
|:--|:--|:--:|:--:|:--:|
| FOS-001 | F77 固定格式/COMMON/IMPLICIT | HIGH | WARNING | 高 |
| FOS-002 | 废弃 C++ API | MEDIUM | WARNING | 高 |
| FOS-003 | K&R C/非标准方言 | MEDIUM | WARNING | 中 |
| FOS-004 | 未引用函数/变量/文件 | MEDIUM | WARNING | 中低 |
| FOS-005 | 不可达分支 | MEDIUM | WARNING | 中 |
| FOS-006 | 成块注释代码 | LOW | INFO/WARNING（>10 行） | 中低 |
| FOS-007 | 函数/文件级克隆 | MEDIUM | WARNING | 中低 |
| FOS-008 | 跨文件重复常量 | LOW | INFO | 中低 |
| FOS-009 | 同一算法多份实现 | MEDIUM | WARNING | 中低 |
| FOS-010 | 债务标记密度 | LOW | INFO | 中 |
| FOS-011 | SQALE 修复成本比率 | MEDIUM | WARNING | 中低 |
| FOS-012 | 遗留模块无测试 | MEDIUM | WARNING | 中低 |

> FOS-013/014 为 KNOWN_HOLES，不计分。

- 高置信：FOS-001/002；中：FOS-003/005/010；中低：其余。
- 低置信不得设 ERROR；候选需人工/LLM 复核。
- 豁免：`@fossil_legacy_ok`、`@fossil_deferred`、`@fossil_not_dead`。

## 详细文档

- `docs/zh/化石代码与技术债评估/化石代码与技术债评估指南.md`（v0.3）
- `docs/zh/化石代码与技术债评估/化石代码与技术债评估验证案例集.md`（v0.3）
- `docs/zh/化石代码与技术债评估/阶段B专家校对报告.md`
