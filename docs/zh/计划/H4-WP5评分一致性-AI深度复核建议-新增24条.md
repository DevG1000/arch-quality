# H4 WP-5.4 新增 24 条样本 AI 深度复核建议

> 日期：2026-12-24
> 状态：**Guo 已于 2026-12-24 人工确认**（真实样本同 AI 建议分；synthetic 样本在 AI 建议分基础上减 2 分）

| sample_id | 维度 | 项目 | 类型 | 工具分 | AI建议分 | Δ | 置信度 | 依据 |
|---|---|---|---|---:|---:|---:|---|---|
| `dim.structural/standard/MFEM` | 结构质量 | MFEM | real | 36.15 | **38** | +1.85 | medium | MFEM 模块规模大、116 God Class/12 克隆导致结构复杂度高，但作为有限元库分层清晰；工具 36.15 基本合理，建议 38。 |
| `dim.structural/standard/Kratos` | 结构质量 | Kratos | real | 48.41 | **48** | -0.41 | medium | 8512 文件大型多物理场，1010 God Class/154 克隆反映规模复杂性；工具 48.41 合理，建议 46-50。 |
| `dim.design/standard/MFEM` | 设计质量 | MFEM | real | 65.54 | **66** | +0.46 | medium | MFEM 设计抽象与功能分离较好；工具设计分 65.54，建议 65-67。 |
| `dim.design/standard/ElmerFEM` | 设计质量 | ElmerFEM | real | 69.3 | **70** | +0.70 | medium | ElmerFEM 模块设计总体清晰，但遗留 Fortran/C++ 混合与 503 SAR-007 带来压力；工具 69.3 合理。 |
| `dim.documentation/standard/MFEM` | 文档质量 | MFEM | real | 29.0 | **28** | -1.00 | medium | MFEM 有 Doxygen/示例文档，但模块级 README/CHANGELOG/ADR 覆盖不足；工具 29 合理偏低。 |
| `dim.documentation/standard/BRL-CAD` | 文档质量 | BRL-CAD | real | 32.0 | **32** | +0.00 | medium | BRL-CAD 有较多历史文档与手册，但 ADR/模块文档和 CHANGELOG 规范性一般；工具 32 合理。 |
| `dim.evolution/standard/ElmerFEM` | 演进质量 | ElmerFEM | real | 3.81 | **10** | +6.19 | low | 工具 3.81 可能受旧快照/Git 历史与遗留债务叠加影响；ElmerFEM 活跃但代码老化，建议 8-12 并注明低置信度。 |
| `dim.evolution/standard/SU2` | 演进质量 | SU2 | real | 22.86 | **30** | +7.14 | medium | SU2 现代活跃项目，工具 22.86 对历史/Git 指标偏严；建议 28-32。 |
| `dim.multilang/multilang/FreeCAD-CAM` | 多语言混合依赖 | FreeCAD-CAM | real | 65.34 | **62** | -3.34 | medium | FreeCAD-CAM binding_consistency=23.06、script_boundary=0，且 MLR-003=3/MLR-010 等；工具 65.34 偏高，建议 60-64。 |
| `dim.multilang/multilang/preCICE` | 多语言混合依赖 | preCICE | real | 72.5 | **72** | -0.50 | medium | 跨语言耦合/影响/调用深度均优，但 binding_consistency=50、script_boundary=0；工具 72.5 接近，建议 70-74。 |
| `dim.template/template/Boost.GIL` | 模板元编程 | Boost.GIL | real | 25.2 | **26** | +0.80 | medium | Boost.GIL 模板密集但属于库设计，TPL-001=138、TPL-012=8、TPL-006=79；工具 25.2 合理。 |
| `dim.template/template/OpenFOAM-v2512` | 模板元编程 | OpenFOAM-v2512 | real | 42.23 | **40** | -2.23 | medium | OpenFOAM 模板扇入/头文件影响高、TPL-006=602、TPL-001=367；工具 42.23 略乐观，建议 38-42。 |
| `dim.numerical/numerical/Code_Aster` | 数值算法精度 | Code_Aster | real | 91.0 | **88** | -3.00 | medium | 数值稳定性/MMS/误差/回归均强，NVR-003=49 且 roundoff=55；工具 91 偏高，建议 86-90。 |
| `dim.numerical/numerical/FreeFEM` | 数值算法精度 | FreeFEM | real | 96.0 | **93** | -3.00 | medium | 稳定性/MMS/回归强，NVR-003=13、roundoff=80；工具 96 偏高，建议 91-95。 |
| `dim.solver_physics/solver_physics/preCICE` | 求解器/物理场 | preCICE | real | 50.75 | **46** | -4.75 | medium | boundary=55/coupling=50/extension=20，MPR-008=65 循环 ERROR、MPR-005 322 文件；工具 50.75 偏高，建议 44-48。 |
| `dim.solver_physics/solver_physics/MFEM` | 求解器/物理场 | MFEM | real | 57.0 | **55** | -2.00 | medium | boundary=55/extension=37，MPR-008=5 循环 ERROR；工具 57 合理，建议 54-57。 |
| `dim.geometry_consistency/geometry_consistency/gmsh` | 几何内核与科学数据结构一致性 | gmsh | real | 65.25 | **62** | -3.25 | medium | GCS-007 网格语义混用 ERROR、GCS-012=13 直接访问、魔法数 1859；工具 65.25 略高，建议 60-64。 |
| `dim.geometry_consistency/geometry_consistency/code_aster` | 几何内核与科学数据结构一致性 | code_aster | real | 72.25 | **70** | -2.25 | medium | GCS-012=1、魔法数 919、无 B-Rep 闭合测试；scidata=100，整体工具 72.25 略高，建议 68-72。 |
| `dim.anti_corruption/anti_corruption/occt` | 外部科学内核与几何内核的封装与防腐层 | occt | real | 36.5 | **35** | -1.50 | medium | ACL-001=47695 白名单外内核访问、ACL-007=156 格式散落、128/109 错误处理点；工具 36.5 略高，建议 33-37。 |
| `dim.anti_corruption/anti_corruption/freecad` | 外部科学内核与几何内核的封装与防腐层 | freecad | real | 38.0 | **36** | -2.00 | medium | ACL-001=3422、ACL-007=3759、ACL-012=76，格式访问/防腐边界问题突出；工具 38 略高，建议 34-37。 |
| `dim.hpc/hpc/bad_project-synth` | 并行/异构计算架构 | bad_project-synth | synthetic | 58.5 | **58** | -0.50 | medium | 合成不健康样本按设计触发 HPC-002/005/009/010/011；工具 58.5 与预期一致，建议 58。 |
| `dim.hpc/hpc/deal.II` | 并行/异构计算架构 | deal.II | real | 100.0 | **96** | -4.00 | medium | 适用子集无规则违规、gate PASS；工具 100 基于有限适用子集，建议 95-97。 |
| `dim.fossil/fossil/legacy-cpp-fossil` | 化石代码与技术债 | legacy-cpp-fossil | synthetic | 78.0 | **76** | -2.00 | medium | legacy=60/dead=50，FOS-002/FOS-004 告警；clone/debt=100；工具 78 略高，建议 75-77。 |
| `dim.fossil/fossil/legacy-c-kr-fossil` | 化石代码与技术债 | legacy-c-kr-fossil | synthetic | 94.0 | **92** | -2.00 | medium | legacy=80，FOS-003 1 条；其余 clone/dead/debt=100；工具 94 接近，建议 91-93。 |

## 使用方式

1. 人工评审确认/修改这 24 条 `ai_suggested_score` 后，写回 `H4-WP5评分一致性抽样.json` 的 `human_score`；
2. 更新 reviewer/confirmed_by/confirmed_at；
3. 运行 `python scripts/wp5_consistency.py --input docs/zh/计划/H4-WP5评分一致性抽样.json` 重新计算扩样后的 60 条一致性报告。

## 人工确认

- 审核人：Guo
- 日期：2026-12-24
- 规则：真实样本确认 AI 建议分；synthetic 样本（bad_project-synth、legacy-cpp-fossil、legacy-c-kr-fossil）在 AI 建议分基础上 **减 2 分**。
- 结果：bad_project-synth 58→56；legacy-cpp-fossil 76→74；legacy-c-kr-fossil 92→90。
