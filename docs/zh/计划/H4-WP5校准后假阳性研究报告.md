# H4 WP-5.3 假阳性研究报告

> 生成日期：2026-12-23
> 输入：`docs/zh/计划/H4-WP5校准后假阳性抽检样本.json`
> 目标：核心规则 FP ≤ 10%
> 当前状态：**FAIL**（Guo 已人工确认 5 条核心 UNCERTAIN；其余沿用 AI 辅助初筛（待全量人工确认）；已标注 105/105）

## 1. 汇总

- 抽检样本总数：105
- 已标注：105；TP=38，FP=30，UNCERTAIN=37，待标注=0
- 核心规则样本：25；已标注 TP+FP=25，TP=22，FP=3，待标注=0
- 核心规则 FP 率：0.12（25 条 TP+FP）；95% Wilson CI=[0.0417, 0.2996]
- 敏感性（UNCERTAIN 计入 FP）：0.12

## 2. 规则级 FP

| 引擎 | 规则 | 核心 | TP | FP | UNCERTAIN | 待标注 | FP 率 |
|------|------|:---:|--:|--:|----------:|------:|------:|
| anti_corruption | ACL-001 | Y | 1 | 0 | 0 | 0 | 0.0% |
| anti_corruption | ACL-002 | N | 0 | 0 | 1 | 0 | - |
| anti_corruption | ACL-005 | N | 1 | 0 | 0 | 0 | 0.0% |
| anti_corruption | ACL-007 | Y | 1 | 0 | 0 | 0 | 0.0% |
| anti_corruption | ACL-012 | N | 1 | 0 | 0 | 0 | 0.0% |
| fossil | FOS-001 | Y | 1 | 0 | 0 | 0 | 0.0% |
| fossil | FOS-002 | Y | 1 | 0 | 0 | 0 | 0.0% |
| fossil | FOS-003 | N | 1 | 0 | 0 | 0 | 0.0% |
| fossil | FOS-004 | N | 0 | 0 | 1 | 0 | - |
| fossil | FOS-005 | N | 0 | 0 | 1 | 0 | - |
| fossil | FOS-006 | N | 0 | 0 | 1 | 0 | - |
| fossil | FOS-007 | N | 0 | 0 | 1 | 0 | - |
| fossil | FOS-008 | N | 0 | 0 | 1 | 0 | - |
| fossil | FOS-009 | N | 0 | 0 | 1 | 0 | - |
| geometry_consistency | GCS-004 | N | 1 | 0 | 0 | 0 | 0.0% |
| geometry_consistency | GCS-005 | N | 0 | 0 | 1 | 0 | - |
| multilang | MLR-001 | N | 0 | 1 | 0 | 0 | 100.0% |
| multilang | MLR-003 | Y | 2 | 0 | 0 | 0 | 0.0% |
| multilang | MLR-004b | N | 0 | 5 | 5 | 0 | 100.0% |
| multilang | MLR-005 | N | 0 | 0 | 1 | 0 | - |
| multilang | MLR-006 | N | 0 | 1 | 1 | 0 | 100.0% |
| multilang | MLR-007 | N | 0 | 0 | 1 | 0 | - |
| multilang | MLR-009 | N | 0 | 0 | 2 | 0 | - |
| multilang | MLR-010 | Y | 1 | 11 | 2 | 0 | 91.7% |
| multilang | MLR-011 | N | 0 | 0 | 2 | 0 | - |
| multilang | MLR-012 | N | 0 | 2 | 0 | 0 | 100.0% |
| numerical | NVR-003 | Y | 2 | 0 | 0 | 0 | 0.0% |
| solver_physics | MPR-006 | N | 0 | 0 | 1 | 0 | - |
| solver_physics | MPR-008 | Y | 0 | 1 | 0 | 0 | 100.0% |
| solver_physics | MPR-012 | N | 0 | 0 | 2 | 0 | - |
| standard | SAR-001 | N | 1 | 0 | 0 | 0 | 0.0% |
| standard | SAR-002 | N | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-004 | Y | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-005 | N | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-006 | Y | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-007 | N | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-010 | Y | 2 | 0 | 0 | 0 | 0.0% |
| standard | SAR-012 | Y | 2 | 0 | 0 | 0 | 0.0% |
| template | TPL-001 | Y | 2 | 0 | 0 | 0 | 0.0% |
| template | TPL-002 | Y | 2 | 0 | 0 | 0 | 0.0% |
| template | TPL-003 | N | 2 | 0 | 0 | 0 | 0.0% |
| template | TPL-004 | N | 2 | 0 | 0 | 0 | 0.0% |
| template | TPL-006 | Y | 0 | 2 | 0 | 0 | 100.0% |
| template | TPL-007 | N | 0 | 0 | 1 | 0 | - |
| template | TPL-008 | N | 0 | 0 | 11 | 0 | - |
| template | TPL-009 | N | 0 | 7 | 0 | 0 | 100.0% |
| template | TPL-012 | Y | 2 | 0 | 0 | 0 | 0.0% |

## 3. 结论

- `PENDING`：人工标注未完成，不能给出 FP ≤10% 的通过结论；
- `FAIL`：核心规则 FP >10%，按 `H4-WP5假阳性研究方案.md` 记录校准/降级/KNOWN_HOLE；
- `PASS`：核心规则全部已标注且 FP ≤10%；
- `UNCERTAIN` 主口径排除，报告需另给敏感性口径（UNCERTAIN 计入 FP）。
