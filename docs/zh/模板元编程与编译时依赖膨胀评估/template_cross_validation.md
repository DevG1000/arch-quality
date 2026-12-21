# 模板元编程评估 LOOCV 报告

**方法**：Leave-One-Out Cross Validation (12-fold)
**项目**：abseil, boost-gil, boost-mpl, boost-hana, brl-cad, dealii, eigen, elmerfem, folly, freecad, openfoam, range-v3
**判定口径**：LOOCV overall in [train_min, train_max]; PASS if ratio >= 0.75
**日期**：2026-12-21

## 汇总

| 指标 | 数值 |
|:--|--:|
| 总轮数 | 12 |
| 测试分在训练范围内 | 10/12 |
| 泛化率 | 10/12 |
| 判定 | PASS |

## 逐轮结果

| 轮次 | 测试分 | 训练范围 | 范围内 | 离群距离 |
|:--|--:|:--:|:--:|--:|
| abseil | 31.48 | 18.06 ~ 50.02 | 是 | 0.00 |
| boost-gil | 25.20 | 18.06 ~ 50.02 | 是 | 0.00 |
| boost-mpl | 40.18 | 18.06 ~ 50.02 | 是 | 0.00 |
| boost-hana | 23.72 | 18.06 ~ 50.02 | 是 | 0.00 |
| brl-cad | 40.03 | 18.06 ~ 50.02 | 是 | 0.00 |
| dealii | 29.35 | 18.06 ~ 50.02 | 是 | 0.00 |
| eigen | 18.06 | 23.52 ~ 50.02 | 否 | 5.46 |
| elmerfem | 50.02 | 18.06 ~ 42.23 | 否 | 7.79 |
| folly | 30.82 | 18.06 ~ 50.02 | 是 | 0.00 |
| freecad | 39.42 | 18.06 ~ 50.02 | 是 | 0.00 |
| openfoam | 42.23 | 18.06 ~ 50.02 | 是 | 0.00 |
| range-v3 | 23.52 | 18.06 ~ 50.02 | 是 | 0.00 |
