# H4 WP-5.4 评分一致性抽样框

> 生成日期：2026-12-24
> 状态：partially_scored_pending_new_samples
> 抽样：12 维 × 目标 5 项目 = 60 条
> 方法：每维保留已确认样本并覆盖 low/high 端，再从非端点项目随机补足到目标样本数
> 评分方式：人工评审填写 `human_score`（0–100）、`reviewer`、`review_notes`；工具分已给出。
> 门禁：Spearman ρ ≥ 0.70 且 ±10 分一致率 ≥ 80%。

## 样本明细（待人工评分）

| sample_id | 维度 | 引擎 | 项目 | 类型 | 选取方式 | 工具分 | 人工分 | 评审者 |
|---|---|---|---|---|---|---:|---:|---|
| `dim.structural/standard/FreeCAD-CAM` | 结构质量 | standard | FreeCAD-CAM | real | low | 35.45 |  |  |
| `dim.structural/standard/MFEM` | 结构质量 | standard | MFEM | real | random_1 | 36.15 |  |  |
| `dim.structural/standard/ElmerFEM` | 结构质量 | standard | ElmerFEM | real | median | 46.46 |  |  |
| `dim.structural/standard/Kratos` | 结构质量 | standard | Kratos | real | random_2 | 48.41 |  |  |
| `dim.structural/standard/preCICE` | 结构质量 | standard | preCICE | real | high | 62.36 |  |  |
| `dim.design/standard/OpenFOAM-apps` | 设计质量 | standard | OpenFOAM-apps | real | low | 61.37 |  |  |
| `dim.design/standard/MFEM` | 设计质量 | standard | MFEM | real | random_1 | 65.54 |  |  |
| `dim.design/standard/FreeCAD-CAM` | 设计质量 | standard | FreeCAD-CAM | real | median | 67.2 |  |  |
| `dim.design/standard/ElmerFEM` | 设计质量 | standard | ElmerFEM | real | random_2 | 69.3 |  |  |
| `dim.design/standard/Kratos` | 设计质量 | standard | Kratos | real | high | 73.18 |  |  |
| `dim.documentation/standard/FreeCAD-CAM` | 文档质量 | standard | FreeCAD-CAM | real | low | 18.0 |  |  |
| `dim.documentation/standard/MFEM` | 文档质量 | standard | MFEM | real | random_1 | 29.0 |  |  |
| `dim.documentation/standard/BRL-CAD` | 文档质量 | standard | BRL-CAD | real | median | 32.0 |  |  |
| `dim.documentation/standard/ElmerFEM` | 文档质量 | standard | ElmerFEM | real | random_2 | 32.0 |  |  |
| `dim.documentation/standard/preCICE` | 文档质量 | standard | preCICE | real | high | 44.0 |  |  |
| `dim.evolution/standard/BRL-CAD` | 演进质量 | standard | BRL-CAD | real | low | 3.81 |  |  |
| `dim.evolution/standard/ElmerFEM` | 演进质量 | standard | ElmerFEM | real | random_1 | 3.81 |  |  |
| `dim.evolution/standard/Kratos` | 演进质量 | standard | Kratos | real | median | 22.86 |  |  |
| `dim.evolution/standard/SU2` | 演进质量 | standard | SU2 | real | random_2 | 22.86 |  |  |
| `dim.evolution/standard/preCICE` | 演进质量 | standard | preCICE | real | high | 32.14 |  |  |
| `dim.multilang/multilang/Kratos` | 多语言混合依赖 | multilang | Kratos | real | low | 61.84 |  |  |
| `dim.multilang/multilang/FreeCAD-CAM` | 多语言混合依赖 | multilang | FreeCAD-CAM | real | random_1 | 65.34 |  |  |
| `dim.multilang/multilang/ElmerFEM` | 多语言混合依赖 | multilang | ElmerFEM | real | median | 67.5 |  |  |
| `dim.multilang/multilang/preCICE` | 多语言混合依赖 | multilang | preCICE | real | random_2 | 72.5 |  |  |
| `dim.multilang/multilang/MFEM` | 多语言混合依赖 | multilang | MFEM | real | high | 82.5 |  |  |
| `dim.template/template/Eigen` | 模板元编程 | template | Eigen | real | low | 18.06 |  |  |
| `dim.template/template/Boost.GIL` | 模板元编程 | template | Boost.GIL | real | random_1 | 25.2 |  |  |
| `dim.template/template/Abseil` | 模板元编程 | template | Abseil | real | median | 31.48 |  |  |
| `dim.template/template/OpenFOAM-v2512` | 模板元编程 | template | OpenFOAM-v2512 | real | random_2 | 42.23 |  |  |
| `dim.template/template/ElmerFEM` | 模板元编程 | template | ElmerFEM | real | high | 56.69 |  |  |
| `dim.numerical/numerical/FEniCSx` | 数值算法精度 | numerical | FEniCSx | real | low | 55.33 |  |  |
| `dim.numerical/numerical/Code_Aster` | 数值算法精度 | numerical | Code_Aster | real | random_1 | 91.0 |  |  |
| `dim.numerical/numerical/SU2` | 数值算法精度 | numerical | SU2 | real | median | 91.5 |  |  |
| `dim.numerical/numerical/FreeFEM` | 数值算法精度 | numerical | FreeFEM | real | random_2 | 96.0 |  |  |
| `dim.numerical/numerical/deal.II` | 数值算法精度 | numerical | deal.II | real | high | 96.0 |  |  |
| `dim.solver_physics/solver_physics/OpenFOAM` | 求解器/物理场 | solver_physics | OpenFOAM | real | low | 42.25 |  |  |
| `dim.solver_physics/solver_physics/preCICE` | 求解器/物理场 | solver_physics | preCICE | real | random_1 | 50.75 |  |  |
| `dim.solver_physics/solver_physics/MFEM` | 求解器/物理场 | solver_physics | MFEM | real | median | 57.0 |  |  |
| `dim.solver_physics/solver_physics/deal.II` | 求解器/物理场 | solver_physics | deal.II | real | random_2 | 57.25 |  |  |
| `dim.solver_physics/solver_physics/Kratos` | 求解器/物理场 | solver_physics | Kratos | real | high | 75.5 |  |  |
| `dim.geometry_consistency/geometry_consistency/occt` | 几何内核与科学数据结构一致性 | geometry_consistency | occt | real | low | 64.0 |  |  |
| `dim.geometry_consistency/geometry_consistency/gmsh` | 几何内核与科学数据结构一致性 | geometry_consistency | gmsh | real | random_1 | 65.25 |  |  |
| `dim.geometry_consistency/geometry_consistency/code_aster` | 几何内核与科学数据结构一致性 | geometry_consistency | code_aster | real | median | 72.25 |  |  |
| `dim.geometry_consistency/geometry_consistency/kratos` | 几何内核与科学数据结构一致性 | geometry_consistency | kratos | real | random_2 | 72.25 |  |  |
| `dim.geometry_consistency/geometry_consistency/salome_geom` | 几何内核与科学数据结构一致性 | geometry_consistency | salome_geom | real | high | 84.0 |  |  |
| `dim.anti_corruption/anti_corruption/gmsh` | 外部科学内核与几何内核的封装与防腐层 | anti_corruption | gmsh | real | low | 24.0 |  |  |
| `dim.anti_corruption/anti_corruption/occt` | 外部科学内核与几何内核的封装与防腐层 | anti_corruption | occt | real | random_1 | 36.5 |  |  |
| `dim.anti_corruption/anti_corruption/freecad` | 外部科学内核与几何内核的封装与防腐层 | anti_corruption | freecad | real | median | 38.0 |  |  |
| `dim.anti_corruption/anti_corruption/elmerfem` | 外部科学内核与几何内核的封装与防腐层 | anti_corruption | elmerfem | real | random_2 | 39.5 |  |  |
| `dim.anti_corruption/anti_corruption/salome_geom` | 外部科学内核与几何内核的封装与防腐层 | anti_corruption | salome_geom | real | high | 47.5 |  |  |
| `dim.hpc/hpc/bad_project-synth` | 并行/异构计算架构 | hpc | bad_project-synth | synthetic | low | 58.5 |  |  |
| `dim.hpc/hpc/mfem` | 并行/异构计算架构 | hpc | mfem | real | random_1 | 86.5 |  |  |
| `dim.hpc/hpc/deal.II` | 并行/异构计算架构 | hpc | deal.II | real | median | 100.0 |  |  |
| `dim.hpc/hpc/openfoam_v2512` | 并行/异构计算架构 | hpc | openfoam_v2512 | real | random_2 | 100.0 |  |  |
| `dim.hpc/hpc/su2` | 并行/异构计算架构 | hpc | su2 | real | high | 100.0 |  |  |
| `dim.fossil/fossil/brl-cad` | 化石代码与技术债 | fossil | brl-cad | real | low | 30.0 |  |  |
| `dim.fossil/fossil/openfoam` | 化石代码与技术债 | fossil | openfoam | real | random_1 | 54.0 |  |  |
| `dim.fossil/fossil/code-aster` | 化石代码与技术债 | fossil | code-aster | real | median | 60.5 |  |  |
| `dim.fossil/fossil/legacy-cpp-fossil` | 化石代码与技术债 | fossil | legacy-cpp-fossil | synthetic | random_2 | 78.0 |  |  |
| `dim.fossil/fossil/legacy-c-kr-fossil` | 化石代码与技术债 | fossil | legacy-c-kr-fossil | synthetic | high | 94.0 |  |  |

## 使用说明

1. 两名评审（或 1 名评审 + 仲裁）在不知道工具分的情况下独立填写 `human_score`；
2. 完成后保存 UTF-8 JSON，运行：
   `python scripts/wp5_consistency.py --input docs/zh/计划/H4-WP5评分一致性抽样.json`
3. 未填写人工分时只输出 `PENDING`，禁止伪造一致性结论。
