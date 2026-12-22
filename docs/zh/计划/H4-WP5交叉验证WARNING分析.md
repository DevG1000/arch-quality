# H4 WP-5.2 交叉验证 WARNING 分析

> 生成日期：2026-12-22
> 脚本：`scripts/wp5_warning_analysis.py`
> 范围：9 引擎 LOOCV，不修改分数

## 1. 总览

| 引擎 | 折数 | 范围内 | 比率 | 判定 | 判定口径 |
|------|-----:|------:|------|------|----------|
| 标准架构 (`standard`) | 9 | 7 | 7/9 | PASS | >=7/9 in-range |
| 多语言混合依赖 (`multilang`) | 9 | 7 | 7/9 | PASS | >=7/9 in-range |
| 数值精度 (`numerical`) | 9 | 8 | 8/9 | WARNING | strict legacy: all folds in-range only（8/9 -> WARNING） |
| 求解器物理场 (`solver_physics`) | 9 | 7 | 7/9 | WARNING | strict legacy: all folds in-range only（7/9 -> WARNING） |
| 几何一致性 (`geometry_consistency`) | 9 | 8 | 8/9 | PASS | >=7/9 in-range |
| 外部内核防腐 (`anti_corruption`) | 9 | 7 | 7/9 | PASS | >=7/9 in-range |
| 并行异构计算 (`hpc`) | 9 | 8 | 0.8889 | PASS | >=7/9 in-range (threshold=7) |
| 模板元编程 (`template`) | 12 | 10 | 10/12 | PASS | ratio >= 0.75 (12 folds -> >=9) |
| 化石代码 (`fossil`) | 9 | 7 | 7/9 | PASS | ratio >= 0.75 (9 applicable -> >=7) |

## 2. 离群折叠明细

### 标准架构 (`standard`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| arch-quality | 54.78 | 34.96 ~ 51.66 | - | 3.12 | 3.12 | - | - |
| freecad-cam | 34.96 | 37.50 ~ 54.78 | - | 2.54 | 2.54 | - | - |

### 多语言混合依赖 (`multilang`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| mfem | 82.50 | 61.84 ~ 82.20 | - | 0.30 | 0.30 | - | - |
| kratos | 61.84 | 62.13 ~ 82.50 | - | 0.29 | 0.29 | - | - |

### 数值精度 (`numerical`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| FEniCSx | 46.33 | 91.00 ~ 96.00 | 93.56 | 44.67 | 47.23 | NVR-001, NVR-003, NVR-005, NVR-007, NVR-008, NVR-012 | NVR-001, NVR-005, NVR-007, NVR-012 |

- **FEniCSx 维度明细**：numerical_stability=70.0；roundoff_sensitivity=55；mms_verification=0.0；error_estimation=30；regression_coverage=100.0；numerical_debt=33.33333333333334

### 求解器物理场 (`solver_physics`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| sp_moose | 70.50 | 41.00 ~ 69.25 | 56.34 | 1.25 | 14.16 | MPR-012 | - |
| sp_openfoam | 41.00 | 50.75 ~ 70.50 | 60.03 | 9.75 | 19.03 | MPR-001, MPR-003, MPR-008, MPR-009, MPR-012 | MPR-001, MPR-003 |

- **sp_moose 维度明细**：boundary_integrity=70；coupling_architecture=50；extension_support=100；data_transfer=65

- **sp_openfoam 维度明细**：boundary_integrity=50；coupling_architecture=35；extension_support=20；data_transfer=65

### 几何一致性 (`geometry_consistency`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| gcs_synth_unhealthy | 63.50 | 64.00 ~ 84.00 | 74.38 | 0.50 | 10.88 | - | - |

- **gcs_synth_unhealthy 维度明细**：geometry_kernel_consistency=70；precision_unit_consistency=100；scidata_organization=60；data_access_norm=30

### 外部内核防腐 (`anti_corruption`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| acl_gmsh | 24.00 | 35.00 ~ 87.50 | 45.75 | 11.00 | 21.75 | - | - |
| acl_synth_healthy | 87.50 | 24.00 ~ 47.50 | 37.81 | 40.00 | 49.69 | - | - |

- **acl_gmsh 维度明细**：external_access=30；wrapper_coverage=50；data_exchange=0；fidelity=30

- **acl_synth_healthy 维度明细**：external_access=100；wrapper_coverage=50；data_exchange=100；fidelity=80

### 并行异构计算 (`hpc`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| unhealthy_bad_project | 58.50 | 62.00 ~ 100.00 | - | 3.50 | - | - | - |

### 模板元编程 (`template`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| eigen | 18.06 | 23.52 ~ 50.02 | - | 5.46 | 5.46 | - | - |
| elmerfem | 50.02 | 18.06 ~ 42.23 | - | 7.79 | 7.79 | - | - |

### 化石代码 (`fossil`)

| 留出项目 | 测试 overall | 训练范围 | 训练均值 | 到区间距离 | 工具均值距离 | 测试规则 | 未预期规则 |
|----------|------------:|----------|--------:|----------:|------------:|----------|------------|
| brl-cad | 30.00 | 54.00 ~ 94.00 | - | 24.00 | 24.00 | - | - |
| legacy-c-kr-fossil | 94.00 | 30.00 ~ 88.00 | - | 6.00 | 6.00 | - | - |


## 3. 结论与行动

1. **numerical 8/9（WARNING）**：
   - 唯一离群为 `FEniCSx`（46.33），训练范围 91.0~96.0；
   - 低分来自 `mms_verification=0`、`error_estimation=30`、`numerical_debt=33.33` 与 NVR-001/003/005/007/008/012；
   - 判定为低端真实离群/需复核样本（非必然工具错误）；
   - 口径差异：numerical 脚本 legacy 要求 9/9，8/9 即 WARNING；其他引擎普遍 >=7/9。
2. **solver_physics 7/9（WARNING）**：
   - 两个离群：`sp_moose`（70.5，高于训练 max 69.25，仅 1.25）与 `sp_openfoam`（41.0，低于训练 min 50.75）；
   - `sp_openfoam` 5 条 MPR（MPR-001/003/008/009/012），低分维度为 extension_support=20；
   - `sp_moose` 仅 MPR-012，extension_support=100，属于高端边界样本；
   - 同样存在 legacy 9/9 严格口径 vs 其他 >=7/9 口径不一致。
3. **建议动作（不改分数）**：
   - 将 numerical/solver 的 PASS 口径在文档/脚本中统一为 `>=7/9`（或明确保留 9/9 并标注 legacy），避免同一 7/9 在不同引擎 PASS/WARNING 不一致；
   - 保留 FEniCSx/sp_openfoam 作为低端样本；后续 WP-5.1/5.3 复核其真实低分原因，不因 CV 范围调整分数；
   - 对 `sp_moose` 1.25 分的高端越界，登记为边界样本，不据此改阈值；
   - 修正 numerical `cross_validation_numerical.json` 中 `method` 仍写 `5-fold` 的过期元数据（实际 9 折）；
   - 若需更稳健的泛化判定，增加低端样本/补充样本（5.1），或并列报告 `[min,max]` 与均值±标准差区间。

## 4. 口径一致性说明

| 引擎 | 当前口径 | 同 8/9 或 7/9 时的判定 |
|------|----------|------------------------|
| standard/multilang/geometry/anti/hpc | ≥7/9 PASS | 7/9 PASS |
| template/fossil | ratio ≥0.75 PASS | 7/9、10/12 PASS |
| numerical/solver_physics | 仅全部 in-range PASS（legacy） | 8/9、7/9 WARNING |
