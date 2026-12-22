# H4 WP-5.3 假阳性研究报告

> 生成日期：2026-12-22
> 输入：`D:\opensource\arch-quality\docs\zh\计划\H4-WP5假阳性抽检样本.json`
> 目标：核心规则 FP ≤ 10%
> 当前状态：**PENDING**（人工标注 尚未开始）

## 1. 汇总

- 抽检样本总数：90
- 已标注：0；TP=0，FP=0，UNCERTAIN=0，待标注=90
- 核心规则样本：52；已标注 TP+FP=0，TP=0，FP=0，待标注=52
- 核心规则 FP 率：None（0 条已标注）；95% Wilson CI=[None, None]

## 2. 规则级 FP

| 引擎 | 规则 | 核心 | TP | FP | UNCERTAIN | 待标注 | FP 率 |
|------|------|:---:|--:|--:|----------:|------:|------:|
| anti_corruption | ACL-001 | Y | 0 | 0 | 0 | 1 | - |
| anti_corruption | ACL-002 | N | 0 | 0 | 0 | 1 | - |
| anti_corruption | ACL-005 | N | 0 | 0 | 0 | 1 | - |
| anti_corruption | ACL-007 | Y | 0 | 0 | 0 | 1 | - |
| anti_corruption | ACL-012 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-001 | Y | 0 | 0 | 0 | 1 | - |
| fossil | FOS-002 | Y | 0 | 0 | 0 | 1 | - |
| fossil | FOS-003 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-004 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-005 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-006 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-007 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-008 | N | 0 | 0 | 0 | 1 | - |
| fossil | FOS-009 | N | 0 | 0 | 0 | 1 | - |
| geometry_consistency | GCS-004 | N | 0 | 0 | 0 | 1 | - |
| geometry_consistency | GCS-005 | N | 0 | 0 | 0 | 1 | - |
| multilang | ACL-001 | Y | 0 | 0 | 0 | 1 | - |
| multilang | ACL-002 | N | 0 | 0 | 0 | 1 | - |
| multilang | ACL-007 | Y | 0 | 0 | 0 | 1 | - |
| multilang | MLR-003 | Y | 0 | 0 | 0 | 2 | - |
| multilang | MLR-004 | Y | 0 | 0 | 0 | 2 | - |
| multilang | MLR-004b | N | 0 | 0 | 0 | 1 | - |
| multilang | MLR-008 | Y | 0 | 0 | 0 | 1 | - |
| multilang | MLR-010 | Y | 0 | 0 | 0 | 2 | - |
| multilang | MPR-008 | Y | 0 | 0 | 0 | 1 | - |
| multilang | MPR-012 | N | 0 | 0 | 0 | 1 | - |
| multilang | NVR-003 | Y | 0 | 0 | 0 | 2 | - |
| multilang | SAR-002 | N | 0 | 0 | 0 | 1 | - |
| multilang | SAR-004 | Y | 0 | 0 | 0 | 2 | - |
| multilang | SAR-005 | N | 0 | 0 | 0 | 1 | - |
| multilang | SAR-006 | Y | 0 | 0 | 0 | 2 | - |
| multilang | SAR-007 | N | 0 | 0 | 0 | 1 | - |
| multilang | SAR-010 | Y | 0 | 0 | 0 | 2 | - |
| multilang | SAR-012 | Y | 0 | 0 | 0 | 2 | - |
| multilang | TPL-001 | Y | 0 | 0 | 0 | 2 | - |
| multilang | TPL-002 | Y | 0 | 0 | 0 | 2 | - |
| multilang | TPL-006 | Y | 0 | 0 | 0 | 2 | - |
| multilang | TPL-010 | Y | 0 | 0 | 0 | 7 | - |
| multilang | TPL-012 | Y | 0 | 0 | 0 | 1 | - |
| standard | SAR-001 | N | 0 | 0 | 0 | 1 | - |
| standard | SAR-002 | N | 0 | 0 | 0 | 2 | - |
| standard | SAR-004 | Y | 0 | 0 | 0 | 2 | - |
| standard | SAR-005 | N | 0 | 0 | 0 | 2 | - |
| standard | SAR-006 | Y | 0 | 0 | 0 | 2 | - |
| standard | SAR-007 | N | 0 | 0 | 0 | 2 | - |
| standard | SAR-010 | Y | 0 | 0 | 0 | 2 | - |
| template | TPL-001 | Y | 0 | 0 | 0 | 2 | - |
| template | TPL-002 | Y | 0 | 0 | 0 | 2 | - |
| template | TPL-003 | N | 0 | 0 | 0 | 2 | - |
| template | TPL-004 | N | 0 | 0 | 0 | 2 | - |
| template | TPL-006 | Y | 0 | 0 | 0 | 2 | - |
| template | TPL-007 | N | 0 | 0 | 0 | 1 | - |
| template | TPL-008 | N | 0 | 0 | 0 | 2 | - |
| template | TPL-009 | N | 0 | 0 | 0 | 2 | - |
| template | TPL-010 | Y | 0 | 0 | 0 | 2 | - |
| template | TPL-011 | N | 0 | 0 | 0 | 2 | - |
| template | TPL-012 | Y | 0 | 0 | 0 | 2 | - |

## 3. 结论

- `PENDING`：人工标注未完成，不能给出 FP ≤10% 的通过结论；
- `FAIL`：核心规则 FP >10%，按 `H4-WP5假阳性研究方案.md` 记录校准/降级/KNOWN_HOLE；
- `PASS`：核心规则全部已标注且 FP ≤10%；
- `UNCERTAIN` 主口径排除，报告需另给敏感性口径（UNCERTAIN 计入 FP）。
