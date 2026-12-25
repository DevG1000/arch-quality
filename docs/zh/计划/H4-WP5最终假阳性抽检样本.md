# H4 WP-5.3 假阳性抽检样本清单

> 生成日期：2026-12-24
> 脚本：`scripts/wp5_fp_sample.py`
> 种子：20261224；每 project×engine 上限：20；核心全量：True
> 核心规则定义：severity=HIGH 或 output_level=ERROR 或 confirmed=true
> 目标：核心规则 FP <= 10%；标注状态：pending_human_review
> 来源：输入原始报告：docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json, docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json；按 rule 前缀归属引擎；核心规则全量纳入（all_core=true）；fossil 来自当前综合原始报告。

## 1. 样本汇总

- 总样本：124
- 核心规则样本：27
- 按项目：{"BRL-CAD": 55, "FreeCAD": 69}
- 按引擎：{"fossil": 18, "geometry_consistency": 6, "multilang": 40, "numerical": 2, "solver_physics": 4, "standard": 15, "template": 34, "anti_corruption": 5}

## 2. 来源可用性

| 项目 | 引擎 | 状态 | 原始条目 | 说明/来源 |
|------|------|------|--------:|-----------|
| BRL-CAD | standard | present | 7 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | multilang | present | 174 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | template | present | 14 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | numerical | present | 1 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | solver_physics | present | 1 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | geometry_consistency | present | 3 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| BRL-CAD | anti_corruption | not_available | 0 | 该项目的综合原始报告/快照未产出此引擎违规（按 N/A 处理） |
| BRL-CAD | hpc | not_available | 0 | 该项目的综合原始报告/快照未产出此引擎违规（按 N/A 处理） |
| BRL-CAD | fossil | present | 9 | docs/zh/计划/baseline_data/h4_wp53_final_brl_cad.json |
| FreeCAD | standard | present | 8 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | multilang | present | 25 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | template | present | 46 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | numerical | present | 1 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | solver_physics | present | 3 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | geometry_consistency | present | 3 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | anti_corruption | present | 5 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |
| FreeCAD | hpc | not_available | 0 | 该项目的综合原始报告/快照未产出此引擎违规（按 N/A 处理） |
| FreeCAD | fossil | present | 9 | docs/zh/计划/baseline_data/h4_wp53_final_freecad_src.json |

## 3. 样本列表（按引擎/规则）

### anti_corruption（5）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| FreeCAD/anti_corruption/ACL-001/01 | ACL-001 | FreeCAD | HIGH/ERROR | 3153 | Y | rule_project |
| FreeCAD/anti_corruption/ACL-002/02 | ACL-002 | FreeCAD | LOW/INFO | 16 | N | rule_project |
| FreeCAD/anti_corruption/ACL-005/03 | ACL-005 | FreeCAD | MEDIUM/WARNING | 217 | N | rule_project |
| FreeCAD/anti_corruption/ACL-007/04 | ACL-007 | FreeCAD | HIGH/ERROR | 3759 | Y | rule_project |
| FreeCAD/anti_corruption/ACL-012/05 | ACL-012 | FreeCAD | MEDIUM/WARNING | 76 | N | rule_project |

### fossil（18）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/fossil/FOS-001/01 | FOS-001 | BRL-CAD | HIGH/WARNING | 2 | Y | rule_project |
| BRL-CAD/fossil/FOS-002/02 | FOS-002 | BRL-CAD | MEDIUM/WARNING | 257 | Y | rule_project |
| BRL-CAD/fossil/FOS-003/03 | FOS-003 | BRL-CAD | MEDIUM/WARNING | 62 | N | rule_project |
| BRL-CAD/fossil/FOS-004/04 | FOS-004 | BRL-CAD | MEDIUM/WARNING | 10 | N | rule_project |
| BRL-CAD/fossil/FOS-005/05 | FOS-005 | BRL-CAD | MEDIUM/WARNING | 157 | N | rule_project |
| BRL-CAD/fossil/FOS-006/06 | FOS-006 | BRL-CAD | LOW/WARNING | 159 | N | rule_project |
| BRL-CAD/fossil/FOS-007/07 | FOS-007 | BRL-CAD | MEDIUM/WARNING | 200 | N | rule_project |
| BRL-CAD/fossil/FOS-008/08 | FOS-008 | BRL-CAD | LOW/INFO | 1234 | N | rule_project |
| BRL-CAD/fossil/FOS-009/09 | FOS-009 | BRL-CAD | MEDIUM/WARNING | 35 | N | rule_project |
| FreeCAD/fossil/FOS-002/01 | FOS-002 | FreeCAD | MEDIUM/WARNING | 18 | Y | rule_project |
| FreeCAD/fossil/FOS-003/02 | FOS-003 | FreeCAD | MEDIUM/WARNING | 15 | N | rule_project |
| FreeCAD/fossil/FOS-004/03 | FOS-004 | FreeCAD | MEDIUM/WARNING | 13 | N | rule_project |
| FreeCAD/fossil/FOS-005/04 | FOS-005 | FreeCAD | MEDIUM/WARNING | 75 | N | rule_project |
| FreeCAD/fossil/FOS-006/05 | FOS-006 | FreeCAD | LOW/WARNING | 121 | N | rule_project |
| FreeCAD/fossil/FOS-007/06 | FOS-007 | FreeCAD | MEDIUM/WARNING | 200 | N | rule_project |
| FreeCAD/fossil/FOS-008/07 | FOS-008 | FreeCAD | LOW/INFO | 209 | N | rule_project |
| FreeCAD/fossil/FOS-009/08 | FOS-009 | FreeCAD | MEDIUM/WARNING | 102 | N | rule_project |
| FreeCAD/fossil/FOS-012/09 | FOS-012 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |

### geometry_consistency（6）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/geometry_consistency/GCS-005/01 | GCS-005 | BRL-CAD | LOW/INFO | 231 | N | rule_project |
| BRL-CAD/geometry_consistency/GCS-012/02 | GCS-012 | BRL-CAD | HIGH/ERROR | 7 | Y | rule_project |
| BRL-CAD/geometry_consistency/GCS-003/03 | GCS-003 | BRL-CAD | MEDIUM/WARNING | 58 | N | violation_detail |
| FreeCAD/geometry_consistency/GCS-004/01 | GCS-004 | FreeCAD | MEDIUM/WARNING | 11 | N | rule_project |
| FreeCAD/geometry_consistency/GCS-005/02 | GCS-005 | FreeCAD | LOW/INFO | 914 | N | rule_project |
| FreeCAD/geometry_consistency/GCS-003/03 | GCS-003 | FreeCAD | MEDIUM/WARNING | 178 | N | violation_detail |

### multilang（40）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/multilang/MLR-004b/01 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 170 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/02 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/03 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 10 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/04 | MLR-010 | BRL-CAD | LOW/WARNING | 6 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/05 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 115 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/06 | MLR-010 | BRL-CAD | LOW/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/07 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 8 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/08 | MLR-010 | BRL-CAD | LOW/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/09 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 84 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/10 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 2 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/11 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 11 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/12 | MLR-010 | BRL-CAD | LOW/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/13 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 112 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/14 | MLR-010 | BRL-CAD | LOW/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/15 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 2 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/16 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 3 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/17 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/18 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/multilang/MLR-004b/19 | MLR-004b | BRL-CAD | MEDIUM/WARNING | 14 | N | violation_detail |
| BRL-CAD/multilang/MLR-010/20 | MLR-010 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-003/01 | MLR-003 | FreeCAD | HIGH/WARNING | 3 | Y | violation_detail |
| FreeCAD/multilang/MLR-010/02 | MLR-010 | FreeCAD | HIGH/WARNING | 6 | Y | violation_detail |
| FreeCAD/multilang/MLR-003/03 | MLR-003 | FreeCAD | HIGH/WARNING | 1 | Y | violation_detail |
| FreeCAD/multilang/MLR-001/04 | MLR-001 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/multilang/MLR-005/05 | MLR-005 | FreeCAD | MEDIUM/WARNING | 10 | N | rule_project |
| FreeCAD/multilang/MLR-006/06 | MLR-006 | FreeCAD | MEDIUM/WARNING | 408 | N | rule_project |
| FreeCAD/multilang/MLR-007/07 | MLR-007 | FreeCAD | MEDIUM/WARNING | 128 | N | rule_project |
| FreeCAD/multilang/MLR-009/08 | MLR-009 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-010/09 | MLR-010 | FreeCAD | LOW/WARNING | 2 | N | violation_detail |
| FreeCAD/multilang/MLR-011/10 | MLR-011 | FreeCAD | LOW/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-012/11 | MLR-012 | FreeCAD | INFO/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-006/12 | MLR-006 | FreeCAD | INFO/WARNING | 15 | N | rule_project |
| FreeCAD/multilang/MLR-009/13 | MLR-009 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-010/14 | MLR-010 | FreeCAD | LOW/WARNING | 9 | N | violation_detail |
| FreeCAD/multilang/MLR-011/15 | MLR-011 | FreeCAD | LOW/WARNING | 2 | N | violation_detail |
| FreeCAD/multilang/MLR-012/16 | MLR-012 | FreeCAD | INFO/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-010/17 | MLR-010 | FreeCAD | LOW/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-011/18 | MLR-011 | FreeCAD | LOW/WARNING | 2 | N | violation_detail |
| FreeCAD/multilang/MLR-010/19 | MLR-010 | FreeCAD | LOW/WARNING | 1 | N | violation_detail |
| FreeCAD/multilang/MLR-010/20 | MLR-010 | FreeCAD | LOW/WARNING | 1 | N | violation_detail |

### numerical（2）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/numerical/NVR-003/01 | NVR-003 | BRL-CAD | HIGH/WARNING | 14 | Y | rule_project |
| FreeCAD/numerical/NVR-003/01 | NVR-003 | FreeCAD | HIGH/WARNING | 17 | Y | rule_project |

### solver_physics（4）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/solver_physics/MPR-012/01 | MPR-012 | BRL-CAD | LOW/INFO | 13 | N | rule_project |
| FreeCAD/solver_physics/MPR-006/01 | MPR-006 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/solver_physics/MPR-008/02 | MPR-008 | FreeCAD | MEDIUM/ERROR | 30 | Y | rule_project |
| FreeCAD/solver_physics/MPR-012/03 | MPR-012 | FreeCAD | LOW/INFO | 41 | N | rule_project |

### standard（15）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/standard/SAR-002/01 | SAR-002 | BRL-CAD | MEDIUM/WARNING | 1 | N | rule_project |
| BRL-CAD/standard/SAR-004/02 | SAR-004 | BRL-CAD | HIGH/WARNING | 1 | Y | rule_project |
| BRL-CAD/standard/SAR-005/03 | SAR-005 | BRL-CAD | MEDIUM/WARNING | 1 | N | rule_project |
| BRL-CAD/standard/SAR-006/04 | SAR-006 | BRL-CAD | HIGH/WARNING | 70 | Y | rule_project |
| BRL-CAD/standard/SAR-007/05 | SAR-007 | BRL-CAD | MEDIUM/WARNING | 83 | N | rule_project |
| BRL-CAD/standard/SAR-010/06 | SAR-010 | BRL-CAD | HIGH/WARNING | 1 | Y | rule_project |
| BRL-CAD/standard/SAR-012/07 | SAR-012 | BRL-CAD | HIGH/ERROR | 1 | Y | rule_project |
| FreeCAD/standard/SAR-001/01 | SAR-001 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-002/02 | SAR-002 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-004/03 | SAR-004 | FreeCAD | HIGH/WARNING | 1 | Y | rule_project |
| FreeCAD/standard/SAR-005/04 | SAR-005 | FreeCAD | MEDIUM/WARNING | 1 | N | rule_project |
| FreeCAD/standard/SAR-006/05 | SAR-006 | FreeCAD | HIGH/WARNING | 446 | Y | rule_project |
| FreeCAD/standard/SAR-007/06 | SAR-007 | FreeCAD | MEDIUM/WARNING | 142 | N | rule_project |
| FreeCAD/standard/SAR-010/07 | SAR-010 | FreeCAD | HIGH/WARNING | 1 | Y | rule_project |
| FreeCAD/standard/SAR-012/08 | SAR-012 | FreeCAD | HIGH/ERROR | 1 | Y | rule_project |

### template（34）

| sample_id | 规则 | 项目 | 级别 | 数量 | 核心 | 单位 |
|-----------|------|------|------|-----:|:---:|------|
| BRL-CAD/template/TPL-001/01 | TPL-001 | BRL-CAD | HIGH/WARNING | 256 | Y | rule_project |
| BRL-CAD/template/TPL-002/02 | TPL-002 | BRL-CAD | HIGH/WARNING | 51 | Y | rule_project |
| BRL-CAD/template/TPL-003/03 | TPL-003 | BRL-CAD | MEDIUM/WARNING | 270 | N | rule_project |
| BRL-CAD/template/TPL-004/04 | TPL-004 | BRL-CAD | MEDIUM/WARNING | 12 | N | rule_project |
| BRL-CAD/template/TPL-006/05 | TPL-006 | BRL-CAD | HIGH/WARNING | 80 | Y | rule_project |
| BRL-CAD/template/TPL-007/06 | TPL-007 | BRL-CAD | LOW/INFO | 1 | N | rule_project |
| BRL-CAD/template/TPL-008/07 | TPL-008 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/template/TPL-008/08 | TPL-008 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/template/TPL-008/09 | TPL-008 | BRL-CAD | MEDIUM/WARNING | 1 | N | violation_detail |
| BRL-CAD/template/TPL-009/10 | TPL-009 | BRL-CAD | LOW/INFO | 1 | N | violation_detail |
| BRL-CAD/template/TPL-009/11 | TPL-009 | BRL-CAD | LOW/INFO | 1 | N | violation_detail |
| BRL-CAD/template/TPL-009/12 | TPL-009 | BRL-CAD | LOW/INFO | 1 | N | violation_detail |
| BRL-CAD/template/TPL-009/13 | TPL-009 | BRL-CAD | LOW/INFO | 1 | N | violation_detail |
| BRL-CAD/template/TPL-012/14 | TPL-012 | BRL-CAD | HIGH/ERROR | 12 | Y | rule_project |
| FreeCAD/template/TPL-001/01 | TPL-001 | FreeCAD | HIGH/WARNING | 438 | Y | rule_project |
| FreeCAD/template/TPL-002/02 | TPL-002 | FreeCAD | HIGH/WARNING | 306 | Y | rule_project |
| FreeCAD/template/TPL-006/03 | TPL-006 | FreeCAD | HIGH/WARNING | 42 | Y | rule_project |
| FreeCAD/template/TPL-003/04 | TPL-003 | FreeCAD | MEDIUM/WARNING | 1139 | N | rule_project |
| FreeCAD/template/TPL-004/05 | TPL-004 | FreeCAD | MEDIUM/WARNING | 50 | N | rule_project |
| FreeCAD/template/TPL-008/06 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-009/07 | TPL-009 | FreeCAD | LOW/INFO | 1 | N | violation_detail |
| FreeCAD/template/TPL-012/08 | TPL-012 | FreeCAD | LOW/LOW | 8 | N | rule_project |
| FreeCAD/template/TPL-008/09 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-009/10 | TPL-009 | FreeCAD | LOW/INFO | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/11 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-009/12 | TPL-009 | FreeCAD | LOW/INFO | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/13 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/14 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/15 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/16 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/17 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/18 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/19 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |
| FreeCAD/template/TPL-008/20 | TPL-008 | FreeCAD | MEDIUM/WARNING | 1 | N | violation_detail |

## 4. 人工标注说明

- 在 JSON 每条 sample 填写 `label`（TP / FP / UNCERTAIN）、`reviewer`、`reason`；
- 汇总与 FP 计算：`python scripts/wp5_fp_score.py --input <annotated.json>`；
- 不修改模型/阈值；如核心规则 FP >10%，在 `H4-WP5假阳性研究报告.md` 记录校准动作。
