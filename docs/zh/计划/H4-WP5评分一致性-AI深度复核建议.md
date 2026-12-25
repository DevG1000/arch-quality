# H4 WP-5.4 评分–人工一致性：AI 深度复核建议（36 条）

> 日期：2026-12-23
> 状态：**Guo 已确认（2026-12-23）** 将 36 条 AI 建议分作为人工评分；属于 AI 锚定/非盲确认，非独立双盲人工评分
> 说明：不要把 AI 建议分直接当 `human_score`；建议先盲评，再对照。

| sample_id | 维度 | 项目 | 工具分 | AI建议分 | Δ | 置信度 | 依据 |
|---|---|---|---:|---:|---:|---|---|
| `dim.structural/standard/FreeCAD-CAM` | 结构质量 | FreeCAD-CAM | 35.45 | **38** | +2.55 | medium | CAM 子模块有清晰领域边界，但 600 文件/68 God Class/6 克隆使结构复杂度偏高；工具 35.45 略偏严，人工可给 35-40。 |
| `dim.structural/standard/ElmerFEM` | 结构质量 | ElmerFEM | 46.46 | **48** | +1.54 | medium | 大型 FEM 遗留代码（3232 文件，25 God Class，503 SAR-007），模块化中等；工具 46.46 基本合理，建议 45-50。 |
| `dim.structural/standard/preCICE` | 结构质量 | preCICE | 62.36 | **64** | +1.64 | medium | 耦合库规模适中（765 文件），God Class/克隆少，模块边界相对清晰；工具 62.36 合理，建议 62-66。 |
| `dim.design/standard/OpenFOAM-apps` | 设计质量 | OpenFOAM-apps | 61.37 | **60** | -1.37 | medium | solver/application 分层与命名模式统一，但存在重复模板代码和宏/复杂性；工具 61.37 略高，建议 58-62。 |
| `dim.design/standard/FreeCAD-CAM` | 设计质量 | FreeCAD-CAM | 67.2 | **68** | +0.80 | medium | CAM 模块职责相对清楚，68 个 God Class 主要影响结构维度；设计模式与抽象可接受，建议 65-70。 |
| `dim.design/standard/Kratos` | 设计质量 | Kratos | 73.18 | **72** | -1.18 | medium | 多物理场应用框架有清晰扩展模式，但 1010 God Class/154 SAR-007 反映设计压力；工具 73.18 合理。 |
| `dim.documentation/standard/FreeCAD-CAM` | 文档质量 | FreeCAD-CAM | 18.0 | **20** | +2.00 | medium | CAM 模块自身 README/CHANGELOG/ADR 与 API 文档偏弱，18 分偏低但方向正确；主项目文档不计入该子模块时建议 18-24。 |
| `dim.documentation/standard/ElmerFEM` | 文档质量 | ElmerFEM | 32.0 | **32** | +0.00 | medium | 已有用户/理论文档，但模块 API/ADR/CHANGELOG 覆盖一般；工具 32 可接受。 |
| `dim.documentation/standard/preCICE` | 文档质量 | preCICE | 44.0 | **46** | +2.00 | medium | 教程/配置文档和示例较完整，架构/ADR 仍有限；建议略高于工具 44，取 44-48。 |
| `dim.evolution/standard/BRL-CAD` | 演进质量 | BRL-CAD | 3.81 | **12** | +8.19 | low | 工具 3.81 很可能是旧快照/Git 历史不足与遗留债务高的叠加；BRL-CAD 实际历史长但代码老化，人工建议 10-15 并注明证据依赖。 |
| `dim.evolution/standard/Kratos` | 演进质量 | Kratos | 22.86 | **28** | +5.14 | medium | 活跃开发但大规模 God Class 与历史债务仍在；工具 22.86 偏低，建议 25-30。 |
| `dim.evolution/standard/preCICE` | 演进质量 | preCICE | 32.14 | **36** | +3.86 | medium | 现代活跃项目、依赖与发布规范较好，历史/增量证据有限；工具 32.14 略低，建议 34-38。 |
| `dim.multilang/multilang/Kratos` | 多语言混合依赖 | Kratos | 61.84 | **60** | -1.84 | medium | 跨语言耦合与 Tcl 脚本越界/绑定一致性（18.99）拖累明显；工具 61.84 合理，建议 58-63。 |
| `dim.multilang/multilang/ElmerFEM` | 多语言混合依赖 | ElmerFEM | 67.5 | **66** | -1.50 | medium | Fortran/C++/Lua/Python 多语言边界和绑定一致性（30）是主要问题；工具 67.5 合理，建议 64-68。 |
| `dim.multilang/multilang/MFEM` | 多语言混合依赖 | MFEM | 82.5 | **78** | -4.50 | medium | 主要是 C++/Python 轻绑定，跨语言异常少；但 binding_consistency=30 表示仍有接口覆盖问题，工具 82.5 略乐观，建议 76-80。 |
| `dim.template/template/Eigen` | 模板元编程 | Eigen | 18.06 | **20** | +1.94 | medium | Eigen 以模板元编程为核心设计，fan-in/嵌套/二进制膨胀高属于有意选择；工具 18.06 方向一致，建议 18-22。 |
| `dim.template/template/Abseil` | 模板元编程 | Abseil | 31.48 | **33** | +1.52 | medium | 模板基础设施广泛但工程质量高；校准后 TPL-006=175、TPL-012=7；工具 31.48 合理。 |
| `dim.template/template/ElmerFEM` | 模板元编程 | ElmerFEM | 56.69 | **55** | -1.69 | medium | 编译时扇入/头文件影响高，binary_bloat=100、TPL-012=31；模板质量一般，工具 56.69 合理，建议 53-57。 |
| `dim.numerical/numerical/FEniCSx` | 数值算法精度 | FEniCSx | 55.33 | **55** | -0.33 | medium | MMS 验证缺失（0）是主要短板，稳定性 70/误差估计 30；roundoff/回归较好；工具 55.33 与证据一致。 |
| `dim.numerical/numerical/SU2` | 数值算法精度 | SU2 | 91.5 | **90** | -1.50 | medium | CFD 求解器稳定性/MMS/回归强，但静态 NVR-003=26 与误差估计 70；建议略低于工具 91.5，取 88-92。 |
| `dim.numerical/numerical/deal.II` | 数值算法精度 | deal.II | 96.0 | **94** | -2.00 | medium | MMS/回归/债务满分，NVR-003=36 是静态提示；工具 96 略高，建议 92-95。 |
| `dim.solver_physics/solver_physics/OpenFOAM` | 求解器/物理场 | OpenFOAM | 42.25 | **44** | +1.75 | medium | 边界 50/耦合 35/扩展 25，MPR-001/003/008/009 反映多物理场架构弱；工具 42.25 合理。 |
| `dim.solver_physics/solver_physics/deal.II` | 求解器/物理场 | deal.II | 57.25 | **58** | +0.75 | medium | 作为 FEM 库 multiphysics 边界/耦合中等，MPR-012 406 处转换分散；工具 57.25 合理。 |
| `dim.solver_physics/solver_physics/Kratos` | 求解器/物理场 | Kratos | 75.5 | **74** | -1.50 | medium | 扩展/数据传递较好，MPR-009 版本管理缺失；边界/耦合仍有提升空间；工具 75.5 接近。 |
| `dim.geometry_consistency/geometry_consistency/occt` | 几何内核与科学数据结构一致性 | occt | 64.0 | **63** | -1.00 | medium | GCS-003 39 处未检查内核失败状态、GCS-004 9 处手动 new/delete、GCS-005 1699 魔法数；工具 64 合理。 |
| `dim.geometry_consistency/geometry_consistency/kratos` | 几何内核与科学数据结构一致性 | kratos | 72.25 | **68** | -4.25 | medium | GCS-012 5 处跨模块直接访问内部数据、GCS-005 3488 魔法数；虽 scidata=100，但访问规范扣分应更明显，建议 66-70。 |
| `dim.geometry_consistency/geometry_consistency/salome_geom` | 几何内核与科学数据结构一致性 | salome_geom | 84.0 | **82** | -2.00 | medium | GCS-004 9 处手动生命周期和 GCS-005 180 魔法数；其余几何/科学数据组织较好；工具 84 略高。 |
| `dim.anti_corruption/anti_corruption/gmsh` | 外部科学内核与几何内核的封装与防腐层 | gmsh | 24.0 | **25** | +1.00 | medium | ACL-001 753 处白名单外直接内核访问、ACL-007 27 处格式散落、data_exchange=0；工具 24 合理。 |
| `dim.anti_corruption/anti_corruption/elmerfem` | 外部科学内核与几何内核的封装与防腐层 | elmerfem | 39.5 | **40** | +0.50 | medium | ACL-001 68、ACL-007 18，保真度 20；工具 39.5 合理。 |
| `dim.anti_corruption/anti_corruption/salome_geom` | 外部科学内核与几何内核的封装与防腐层 | salome_geom | 47.5 | **45** | -2.50 | medium | ACL-001 1693、ACL-005 60、ACL-011 3，直接访问和错误处理问题突出；工具 47.5 略高。 |
| `dim.hpc/hpc/mfem` | 并行/异构计算架构 | mfem | 86.5 | **85** | -1.50 | medium | HPC-006 warning、HPC-007 info，mpi_halo=55；总体 86.5 略高，建议 84-86。 |
| `dim.hpc/hpc/openfoam_v2512` | 并行/异构计算架构 | openfoam_v2512 | 100.0 | **96** | -4.00 | medium | 适用子集（hybrid/load/halo）无违规，gate PASS；工具 100 基于有限适用面，建议 95-97。 |
| `dim.hpc/hpc/su2` | 并行/异构计算架构 | su2 | 100.0 | **96** | -4.00 | medium | 适用子集无违规、gate PASS；与 OpenFOAM 类似，100 分表示静态规则未见问题，建议 95-97。 |
| `dim.fossil/fossil/brl-cad` | 化石代码与技术债 | brl-cad | 30.0 | **28** | -2.00 | medium | FOS-001/002/... 多类遗留与重复告警（如 FOS-002 257、FOS-006 159、FOS-007 200），legacy/clone=0；工具 30 合理偏低。 |
| `dim.fossil/fossil/openfoam` | 化石代码与技术债 | openfoam | 54.0 | **52** | -2.00 | medium | legacy=80，存在 FOS-003/004/005/006/007/009；工具 54 略高。 |
| `dim.fossil/fossil/code-aster` | 化石代码与技术债 | code-aster | 60.5 | **58** | -2.50 | medium | FOS-001 218 遗留 Fortran、dead=100/debt=75/legacy=60；工具 60.5 接近。 |

## 使用方式

1. 人工评审先盲评填写 `H4-WP5评分一致性抽样.json` 的 `human_score`；
2. 运行 `python scripts/wp5_consistency.py --input docs/zh/计划/H4-WP5评分一致性抽样.json`；
3. 再对照本文件分析人工–工具差异；AI 建议分只用于预审讨论，不替代人工结论。

## 人工确认

- 审核人：Guo
- 日期：2026-12-23
- 决定：确认 36 条 AI 建议分作为 `human_score`。
- 限制：该确认不是独立盲评，一致性系数可能偏高，已在威胁效度报告登记。
