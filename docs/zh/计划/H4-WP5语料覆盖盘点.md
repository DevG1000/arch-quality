# H4 WP-5 语料与验证覆盖盘点

> 生成日期：2026-12-21
> 脚本：`scripts/wp5_inventory.py`

## 1. 参考数据集覆盖

目标：每包 ≥ 9 样本。

| 引擎包 | 样本数 | 目标 | 快照缺失 |
|--------|-----:|-----:|---------:|
| anti_corruption | 9 | 9 | 0 |
| fossil | 9 | 9 | 0 |
| geometry_consistency | 9 | 9 | 0 |
| hpc | 9 | 9 | 0 |
| multilang | 9 | 9 | 0 |
| numerical | 9 | 9 | 0 |
| solver_physics | 9 | 9 | 0 |
| standard | 9 | 9 | 0 |
| template | 12 | 9 | 0 |

## 2. 交叉验证状态

| 引擎 | 状态 | 折数 | 范围内 | 比率 | 判定 |
|------|------|-----:|------:|------|------|
| standard | present | 9 | 7 | 7/9 | PASS |
| multilang | present | 9 | 7 | 7/9 | PASS |
| numerical | present | 9 | 8 | 8/9 | WARNING |
| solver_physics | present | 9 | 7 | 7/9 | WARNING |
| geometry_consistency | present | 9 | 8 | 8/9 | PASS |
| anti_corruption | present | 9 | 7 | 7/9 | PASS |
| hpc | present | 9 | 8 | 0.8889 | PASS |
| template | present | 12 | 10 | 10/12 | PASS |
| fossil | present | 7 | 5 | 5/7 | WARNING |

## 3. WP-7 语料清单

| 引擎 | 样本数 |
|------|-----:|
| gcs | 9 |
| acl | 9 |
| standard | 9 |
| multilang | 9 |
| numerical | 9 |
| solver_physics | 9 |

## 4. 假阳性基线

- H2 `WP5假阳性基线.json` 存在：True
- 键：scan_date, engine_before_wp5, dealii, existing_tpl_snapshots
- H4 WP-5 需重新执行 BRL-CAD + FreeCAD 人工抽检（见 `H4-WP5假阳性研究方案.md`）。

## 5. 缺口

无。

## 6. 警告 / 待校准

- cross_validation:numerical verdict=WARNING (8/9)
- cross_validation:solver_physics verdict=WARNING (7/9)
- cross_validation:fossil verdict=WARNING (5/7)
