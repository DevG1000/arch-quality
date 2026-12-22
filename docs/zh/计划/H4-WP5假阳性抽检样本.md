# H4 WP-5.3 假阳性抽检样本清单

> 生成日期：2026-12-22
> 脚本：`scripts/wp5_fp_sample.py`
> 种子：20261222；每 project×engine 上限：20
> 核心规则定义：severity=HIGH 或 output_level=ERROR 或 confirmed=true
> 目标：核心规则 FP <= 10%；标注状态：pending_human_review

## 1. 样本汇总

- 总样本：90
- 核心规则样本：52
- 按项目：{"BRL-CAD": 46, "FreeCAD": 44}
- 按引擎：{"fossil": 9, "multilang": 40, "standard": 13, "template": 21, "anti_corruption": 5, "geometry_consistency": 2}

## 2. 来源可用性

| 项目 | 引擎 | 状态 | 原始条目 | 说明 |
|------|------|------|--------:|------|
| BRL-CAD | standard | present | 6 |  |
| FreeCAD | standard | present | 7 |  |
| BRL-CAD | multilang | present | 202 |  |
| FreeCAD | multilang | present | 95 |  |
| BRL-CAD | template | present | 11 |  |
| FreeCAD | template | present | 10 |  |
| FreeCAD | geometry_consistency | present | 2 |  |
| FreeCAD | anti_corruption | present | 5 |  |
| BRL-CAD | fossil | present | 9 |  |
| BRL-CAD | numerical | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |
| BRL-CAD | solver_physics | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |
| BRL-CAD | hpc | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |
| FreeCAD | numerical | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |
| FreeCAD | solver_physics | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |
| FreeCAD | hpc | not_available | - | BRL-CAD/FreeCAD 无该引擎参考报告；按 N/A 处理或后续补抽样 |

## 3. 样本列表（按引擎/规则）

### anti_corruption（5）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| FreeCAD/anti_corruption/ACL-001/01 | ACL-001 | FreeCAD | HIGH/ERROR | 3422 | Y | rule_project |
| FreeCAD/anti_corruption/ACL-002/02 | ACL-002 | FreeCAD | LOW/INFO | 16 | N | rule_project |
| FreeCAD/anti_corruption/ACL-005/03 | ACL-005 | FreeCAD | MEDIUM/WARNING | 217 | N | rule_project |
| FreeCAD/anti_corruption/ACL-007/04 | ACL-007 | FreeCAD | HIGH/ERROR | 3759 | Y | rule_project |
| FreeCAD/anti_corruption/ACL-012/05 | ACL-012 | FreeCAD | MEDIUM/WARNING | 76 | N | rule_project |

### fossil（9）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/fossil/FOS-001/01 | FOS-001 | BRL-CAD | UNKNOWN/WARNING | 2 | Y | rule_project |
| BRL-CAD/fossil/FOS-002/02 | FOS-002 | BRL-CAD | UNKNOWN/WARNING | 257 | Y | rule_project |
| BRL-CAD/fossil/FOS-003/03 | FOS-003 | BRL-CAD | UNKNOWN/WARNING | 62 | N | rule_project |
| BRL-CAD/fossil/FOS-004/04 | FOS-004 | BRL-CAD | UNKNOWN/WARNING | 10 | N | rule_project |
| BRL-CAD/fossil/FOS-005/05 | FOS-005 | BRL-CAD | UNKNOWN/WARNING | 157 | N | rule_project |
| BRL-CAD/fossil/FOS-006/06 | FOS-006 | BRL-CAD | UNKNOWN/WARNING | 159 | N | rule_project |
| BRL-CAD/fossil/FOS-007/07 | FOS-007 | BRL-CAD | UNKNOWN/WARNING | 200 | N | rule_project |
| BRL-CAD/fossil/FOS-008/08 | FOS-008 | BRL-CAD | UNKNOWN/INFO | 1234 | N | rule_project |
| BRL-CAD/fossil/FOS-009/09 | FOS-009 | BRL-CAD | UNKNOWN/WARNING | 35 | N | rule_project |

### geometry_consistency（2）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| FreeCAD/geometry_consistency/GCS-004/01 | GCS-004 | FreeCAD | MEDIUM/WARNING | 11 | N | rule_project |
| FreeCAD/geometry_consistency/GCS-005/02 | GCS-005 | FreeCAD | LOW/INFO | 981 | N | rule_project |

### multilang（40）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/multilang/MPR-008/01 | MPR-008 | BRL-CAD | MEDIUM/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/NVR-003/02 | NVR-003 | BRL-CAD | HIGH/WARNING | 187 | Y | violation_detail |
| BRL-CAD/multilang/SAR-004/03 | SAR-004 | BRL-CAD | HIGH/WARNING | 1 | Y | violation_detail |
| BRL-CAD/multilang/SAR-006/04 | SAR-006 | BRL-CAD | HIGH/WARNING | 70 | Y | violation_detail |
| BRL-CAD/multilang/SAR-010/05 | SAR-010 | BRL-CAD | HIGH/WARNING | 1 | Y | violation_detail |
| BRL-CAD/multilang/SAR-012/06 | SAR-012 | BRL-CAD | HIGH/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/TPL-001/07 | TPL-001 | BRL-CAD | HIGH/WARNING | 256 | Y | violation_detail |
| BRL-CAD/multilang/TPL-002/08 | TPL-002 | BRL-CAD | HIGH/WARNING | 51 | Y | violation_detail |
| BRL-CAD/multilang/TPL-006/09 | TPL-006 | BRL-CAD | HIGH/WARNING | 567 | Y | violation_detail |
| BRL-CAD/multilang/TPL-010/10 | TPL-010 | BRL-CAD | HIGH/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/TPL-012/11 | TPL-012 | BRL-CAD | HIGH/ERROR | 12 | Y | violation_detail |
| BRL-CAD/multilang/TPL-010/12 | TPL-010 | BRL-CAD | HIGH/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/TPL-010/13 | TPL-010 | BRL-CAD | HIGH/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/TPL-010/14 | TPL-010 | BRL-CAD | HIGH/ERROR | 1 | Y | violation_detail |
| BRL-CAD/multilang/MLR-004b/15 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 117 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/16 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 2 | N | violation_detail |
| BRL-CAD/multilang/MPR-012/17 | MPR-012 | BRL-CAD | LOW/INFO | 13 | N | violation_detail |
| BRL-CAD/multilang/SAR-002/18 | SAR-002 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/SAR-005/19 | SAR-005 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/SAR-007/20 | SAR-007 | BRL-CAD | MEDIUM/WARNING | 83 | N | violation_detail |
| FreeCAD/multilang/ACL-001/01 | ACL-001 | FreeCAD | HIGH/ERROR | 3153 | Y | violation_detail |
| FreeCAD/multilang/ACL-007/02 | ACL-007 | FreeCAD | HIGH/ERROR | 3759 | Y | violation_detail |
| FreeCAD/multilang/MLR-003/03 | MLR-003 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/MLR-004/04 | MLR-004 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/MLR-008/05 | MLR-008 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/MLR-010/06 | MLR-010 | FreeCAD | HIGH/WARNING | 6 | Y | violation_detail |
| FreeCAD/multilang/NVR-003/07 | NVR-003 | FreeCAD | HIGH/WARNING | 99 | Y | violation_detail |
| FreeCAD/multilang/SAR-004/08 | SAR-004 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/SAR-006/09 | SAR-006 | FreeCAD | HIGH/WARNING | 446 | Y | violation_detail |
| FreeCAD/multilang/SAR-010/10 | SAR-010 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/SAR-012/11 | SAR-012 | FreeCAD | HIGH/ERROR | 1 | Y | violation_detail |
| FreeCAD/multilang/TPL-001/12 | TPL-001 | FreeCAD | HIGH/WARNING | 438 | Y | violation_detail |
| FreeCAD/multilang/TPL-002/13 | TPL-002 | FreeCAD | HIGH/WARNING | 306 | Y | violation_detail |
| FreeCAD/multilang/TPL-006/14 | TPL-006 | FreeCAD | HIGH/WARNING | 888 | Y | violation_detail |
| FreeCAD/multilang/TPL-010/15 | TPL-010 | FreeCAD | HIGH/ERROR | 1 | Y | violation_detail |
| FreeCAD/multilang/MLR-003/16 | MLR-003 | FreeCAD | HIGH/WARNING | 20 | Y | violation_detail |
| FreeCAD/multilang/MLR-004/17 | MLR-004 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/TPL-010/18 | TPL-010 | FreeCAD | HIGH/ERROR | 1 | Y | violation_detail |
| FreeCAD/multilang/TPL-010/19 | TPL-010 | FreeCAD | HIGH/ERROR | 1 | Y | violation_detail |
| FreeCAD/multilang/ACL-002/20 | ACL-002 | FreeCAD | LOW/INFO | 16 | N | violation_detail |

### standard（13）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/standard/SAR-002/01 | SAR-002 | BRL-CAD | MEDIUM/WARNING | 1 | N | rule_project |
| BRL-CAD/standard/SAR-004/02 | SAR-004 | BRL-CAD | HIGH/WARNING | 1 | Y | rule_project |
| BRL-CAD/standard/SAR-005/03 | SAR-005 | BRL-CAD | MEDIUM/WARNING | 1 | N | rule_project |
| BRL-CAD/standard/SAR-006/04 | SAR-006 | BRL-CAD | HIGH/WARNING | 70 | Y | rule_project |
| BRL-CAD/standard/SAR-007/05 | SAR-007 | BRL-CAD | MEDIUM/WARNING | 83 | N | rule_project |
| BRL-CAD/standard/SAR-010/06 | SAR-010 | BRL-CAD | HIGH/WARNING | 1 | Y | rule_project |
| FreeCAD/standard/SAR-001/01 | SAR-001 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-002/02 | SAR-002 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-004/03 | SAR-004 | FreeCAD | HIGH/WARNING | 1 | Y | rule_project |
| FreeCAD/standard/SAR-005/04 | SAR-005 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-006/05 | SAR-006 | FreeCAD | HIGH/WARNING | 68 | Y | rule_project |
| FreeCAD/standard/SAR-007/06 | SAR-007 | FreeCAD | MEDIUM/WARNING | 6 | N | rule_project |
| FreeCAD/standard/SAR-010/07 | SAR-010 | FreeCAD | HIGH/WARNING | 1 | Y | rule_project |

### template（21）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/template/TPL-001/01 | TPL-001 | BRL-CAD | HIGH/WARNING | 256 | Y | rule_project |
| BRL-CAD/template/TPL-002/02 | TPL-002 | BRL-CAD | HIGH/WARNING | 51 | Y | rule_project |
| BRL-CAD/template/TPL-003/03 | TPL-003 | BRL-CAD | MEDIUM/WARNING | 270 | N | rule_project |
| BRL-CAD/template/TPL-004/04 | TPL-004 | BRL-CAD | MEDIUM/WARNING | 12 | N | rule_project |
| BRL-CAD/template/TPL-006/05 | TPL-006 | BRL-CAD | HIGH/WARNING | 567 | Y | rule_project |
| BRL-CAD/template/TPL-007/06 | TPL-007 | BRL-CAD | LOW/INFO | 1 | N | rule_project |
| BRL-CAD/template/TPL-008/07 | TPL-008 | BRL-CAD | MEDIUM/WARNING | 3 | N | rule_project |
| BRL-CAD/template/TPL-009/08 | TPL-009 | BRL-CAD | LOW/INFO | 4 | N | rule_project |
| BRL-CAD/template/TPL-010/09 | TPL-010 | BRL-CAD | HIGH/ERROR | 4 | Y | rule_project |
| BRL-CAD/template/TPL-011/10 | TPL-011 | BRL-CAD | MEDIUM/WARNING | 329 | N | rule_project |
| BRL-CAD/template/TPL-012/11 | TPL-012 | BRL-CAD | HIGH/ERROR | 12 | Y | rule_project |
| FreeCAD/template/TPL-001/01 | TPL-001 | FreeCAD | HIGH/WARNING | 445 | Y | rule_project |
| FreeCAD/template/TPL-002/02 | TPL-002 | FreeCAD | HIGH/WARNING | 309 | Y | rule_project |
| FreeCAD/template/TPL-003/03 | TPL-003 | FreeCAD | MEDIUM/WARNING | 1162 | N | rule_project |
| FreeCAD/template/TPL-004/04 | TPL-004 | FreeCAD | MEDIUM/WARNING | 50 | N | rule_project |
| FreeCAD/template/TPL-006/05 | TPL-006 | FreeCAD | HIGH/WARNING | 888 | Y | rule_project |
| FreeCAD/template/TPL-008/06 | TPL-008 | FreeCAD | MEDIUM/WARNING | 37 | N | rule_project |
| FreeCAD/template/TPL-009/07 | TPL-009 | FreeCAD | LOW/INFO | 3 | N | rule_project |
| FreeCAD/template/TPL-010/08 | TPL-010 | FreeCAD | HIGH/ERROR | 3 | Y | rule_project |
| FreeCAD/template/TPL-011/09 | TPL-011 | FreeCAD | MEDIUM/WARNING | 4656 | N | rule_project |
| FreeCAD/template/TPL-012/10 | TPL-012 | FreeCAD | LOW/LOW | 8 | N | rule_project |

## 4. 人工标注说明

- 标注文件：在 JSON 的每条 sample 中填写 `label`（TP / FP / UNCERTAIN）、`reviewer`、`reason`；
- 汇总与 FP 计算：`python scripts/wp5_fp_score.py --input <annotated.json>`；
- 不修改模型/阈值；如 FP >10%，在 `H4-WP5假阳性研究报告.md` 记录校准动作。
