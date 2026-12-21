# 化石代码评估 LOOCV 报告

**方法**：Leave-One-Out Cross Validation (7-fold applicable)
**项目**：brl-cad, code-aster, openfoam, clone-fossil, debt-fossil, legacy-cpp-fossil, legacy-fortran-fossil
**判定口径**：LOOCV overall in [train_min, train_max]; PASS if ratio >= 0.75; N/A excluded
**日期**：2026-12-21

## 汇总

| 指标 | 数值 |
|:--|--:|
| 总轮数 | 7 |
| 范围内 | 5/7 |
| 泛化率 | 5/7 |
| 判定 | WARNING |

## 排除样本（非化石项目/缺失）

- good-project-fossil: not a fossil project (overall=None)
- good-project-standard: not a fossil project (overall=None)

## 逐轮结果

| 轮次 | 测试分 | 训练范围 | 范围内 | 离群距离 |
|:--|--:|:--:|:--:|--:|
| brl-cad | 30.00 | 54.00 ~ 88.00 | 否 | 24.00 |
| code-aster | 60.50 | 30.00 ~ 88.00 | 是 | 0.00 |
| openfoam | 54.00 | 30.00 ~ 88.00 | 是 | 0.00 |
| clone-fossil | 74.00 | 30.00 ~ 88.00 | 是 | 0.00 |
| debt-fossil | 73.00 | 30.00 ~ 88.00 | 是 | 0.00 |
| legacy-cpp-fossil | 78.00 | 30.00 ~ 88.00 | 是 | 0.00 |
| legacy-fortran-fossil | 88.00 | 30.00 ~ 78.00 | 否 | 10.00 |
