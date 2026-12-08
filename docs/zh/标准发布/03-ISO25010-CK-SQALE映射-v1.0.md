# 03 ISO/IEC 25010 / CK / SQALE 映射 v1.0

> **版本**：v1.1
> **日期**：2026-12-07
> **发布号**：ARCHQ-2027.1
> **性质**：**信息性（informative）技术映射**，不改变评分权重，不构成 ISO/CK/SQALE 认证。

## 1. 目的与定位

本文件把 arch-quality 的 12 个评估维度（9 个引擎、108 条规则）映射到：

1. **ISO/IEC 25010** 产品质量模型的特性/子特性；
2. **CK 度量**（Chidamber & Kemerer 面向对象度量）；
3. **SQALE** 技术债与可维护性概念。

目的：让外部读者理解「ARCHQ 在评什么、对应业界哪个标准面」，并为架构决策提供对照；**不是**复刻 CK 逐类度量，也不是 ISO 认证评分。

## 2. 方法与口径

- **ISO/IEC 25010**：以 2011 版 8 特性为主，附 2023 版更名注记（Usability → Interaction capability；Portability → Flexibility）。
- **CK 度量**：类级面向对象度量；ARCHQ 为文件/模块级启发式，映射用于解释，非逐类复刻。
- **SQALE**：技术债（Technical Debt）、修复成本（Remediation Cost）、可维护性/可靠性/安全等质量特征。
- **证据**：`meta_model_registry.json` v1.5（12 维 / 108 规则）；规则前缀 SAR/MLR/TPL/NVR/MPR/GCS/ACL/HPC/FOS。

## 3. 总表（12 维 → ISO 主特性 → SQALE）

| 维度 | ISO/IEC 25010 主特性 | SQALE | 引擎/规则 |
|:--|:--|:--|:--|
| 结构质量 `dim.structural` | 可维护性 | Maintainability | 标准 / SAR |
| 设计质量 `dim.design` | 可维护性、功能适合性 | Maintainability | 标准 / SAR |
| 文档质量 `dim.documentation` | 可维护性、易用性（2023 交互能力） | Maintainability | 标准 / SAR |
| 演进质量 `dim.evolution` | 可维护性、可靠性 | Technical Debt | 标准 / SAR |
| 多语言混合依赖 `dim.multilang` | 兼容性、可维护性 | Maintainability | MLR |
| 模板元编程 `dim.template` | 性能效率、可维护性 | Performance Efficiency | TPL |
| 数值算法精度 `dim.numerical` | 功能适合性、可靠性 | Reliability | NVR |
| 求解器/物理场 `dim.solver_physics` | 功能适合性、兼容性、可维护性 | Maintainability | MPR |
| 几何内核/科学数据 `dim.geometry_consistency` | 兼容性、可靠性 | Reliability | GCS |
| 外部内核防腐 `dim.anti_corruption` | 兼容性、可维护性、可移植性 | Maintainability / Portability | ACL |
| 并行/异构计算 `dim.hpc` | 性能效率、可靠性 | Performance Efficiency / Reliability | HPC |
| 化石代码/技术债 `dim.fossil` | 可维护性、安全（遗留风险） | Technical Debt / Remediation Cost | FOS |

## 4. 条款级映射

### 4.1 结构质量 `dim.structural`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 模块化（0.20） | 可维护性·模块化 | — / Maintainability | SAR |
| 耦合度（0.20） | 可维护性·可修改性/可复用性 | CBO、RFC / Maintainability | SAR |
| 内聚度（0.20） | 可维护性·模块化 | LCOM / Maintainability | SAR |
| 复杂度（0.20） | 可维护性·可分析性 | WMC / Maintainability | SAR |
| 测试覆盖度（0.20） | 可维护性·可测试性 | — / Maintainability | SAR |

### 4.2 设计质量 `dim.design`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| SOLID 原则（0.40） | 可维护性·可修改性 | DIT、NOC / Maintainability | SAR |
| 设计模式（0.15） | 可维护性·可复用性 | — / Maintainability | SAR |
| 架构风格（0.20） | 可维护性·模块化 | — / Maintainability | SAR |
| 反模式（0.25） | 可维护性·可分析性 | — / Maintainability | SAR |

### 4.3 文档质量 `dim.documentation`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| README 完整性（0.25） | 可维护性·可分析性；易用性·可学习性 | — / Maintainability | SAR |
| CHANGELOG 完整性（0.15） | 可维护性·可分析性 | — / Maintainability | SAR |
| ADR 覆盖率（0.20） | 可维护性·可修改性 | — / Maintainability | SAR |
| 代码注释密度（0.15） | 可维护性·可分析性 | — / Maintainability | SAR |
| JSDoc 覆盖率（0.15） | 可维护性·可分析性 | — / Maintainability | SAR |
| 架构文档完整性（0.10） | 可维护性·可分析性 | — / Maintainability | SAR |

### 4.4 演进质量 `dim.evolution`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 历史可追溯性（0.16） | 可维护性·可分析性 | — / Maintainability | SAR |
| 技术债务趋势（0.20） | 可维护性·可修改性 | — / Technical Debt | SAR |
| 依赖过时程度（0.16） | 可维护性·可修改性；安全性（依赖风险） | — / Maintainability | SAR |
| 废弃代码比例（0.12） | 可维护性·可分析性 | — / Remediation Cost | SAR |
| 增量质量（0.16） | 可维护性 | — / Maintainability | SAR |
| 问题扣分（0.20） | 可靠性 | — / Reliability | SAR |

### 4.5 多语言混合依赖 `dim.multilang`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 跨语言调用强度（0.15） | 兼容性·互操作性 | CBO / Maintainability | MLR-001/002 |
| 跨语言影响半径（0.20） | 兼容性·互操作性；可维护性·可修改性 | RFC / Maintainability | MLR-003 |
| 跨语言回调深度（0.10） | 可维护性·可分析性 | — / Maintainability | MLR-005 |
| 绑定层接口一致性（0.25） | 兼容性·互操作性；功能适合性·功能正确性 | — / Maintainability | MLR-006/007 |
| 脚本越界访问（0.15） | 安全性·完整性；可靠性·容错 | — / Reliability | MLR-004/008 |
| 跨语言循环依赖（0.15） | 可维护性·模块化 | CBO / Maintainability | MLR-009/012 |

### 4.6 模板元编程 `dim.template`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 编译时扇入（0.20） | 性能效率·时间行为（编译期） | — / Performance Efficiency | TPL-001 |
| 模板实例化重复率（0.20） | 可维护性·可复用性 | — / Maintainability | TPL-002/007 |
| 头文件影响半径（0.15） | 性能效率·时间行为；可维护性·可分析性 | — / Performance Efficiency | TPL-003/012 |
| 模板嵌套深度（0.10） | 可维护性·可分析性 | — / Maintainability | TPL-004/010 |
| 二进制膨胀率（0.15） | 性能效率·资源利用 | — / Performance Efficiency | TPL-005 |
| 不必要的模板化（0.20） | 可维护性·可修改性 | — / Maintainability | TPL-006/008 |

### 4.7 数值算法精度 `dim.numerical`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 数值稳定性保障（0.25） | 功能适合性·功能正确性；可靠性·容错 | — / Reliability | NVR-001/002 |
| 舍入误差与敏感度（0.20） | 功能适合性·功能正确性 | — / Reliability | NVR-003/004 |
| 验证完备性（MMS）（0.20） | 可维护性·可测试性；功能正确性 | — / Reliability | NVR-005 |
| 误差估计与控制（0.15） | 可靠性·容错 | — / Reliability | NVR-006/007 |
| 数值回归测试覆盖（0.10） | 可维护性·可测试性 | — / Reliability | NVR-008 |
| 数值债务密度（0.10） | 可维护性·可修改性 | — / Technical Debt | NVR-009~012 |

### 4.8 求解器/物理场 `dim.solver_physics`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 物理场模块边界完整性（0.25） | 功能适合性·功能完备性；可维护性·模块化 | — / Maintainability | MPR-001/002 |
| 多物理场耦合架构合理性（0.30） | 兼容性·互操作性；可维护性·可修改性 | — / Maintainability | MPR-004/005 |
| 插件式扩展架构支持度（0.25） | 可维护性·可复用性；可移植性·可替换性 | — / Maintainability | MPR-007/008 |
| 跨场数据传递规范性（0.20） | 兼容性·互操作性 | — / Maintainability | MPR-010/011 |

### 4.9 几何内核/科学数据 `dim.geometry_consistency`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 几何内核数据一致性（0.30） | 兼容性·互操作性；可靠性·容错 | — / Reliability | GCS-001~004 |
| 内核精度/单位一致性（0.20） | 功能适合性·功能正确性 | — / Reliability | GCS-005/006 |
| 科学数据结构组织一致性（0.25） | 可维护性·模块化；可靠性 | — / Reliability | GCS-007/008 |
| 数据表示与访问规范性（0.25） | 可维护性·可分析性；可靠性 | — / Reliability | GCS-009~012 |

### 4.10 外部内核防腐 `dim.anti_corruption`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 外部内核访问防腐（0.30） | 兼容性·互操作性；可维护性·可修改性 | — / Maintainability | ACL-001~004 |
| Wrapper 覆盖度与演进守卫（0.15） | 可移植性·可替换性；可维护性 | — / Portability | ACL-002/005 |
| 数据交换防腐（0.30） | 兼容性·互操作性 | — / Maintainability | ACL-007/008 |
| 保真度与外部标准一致性（0.25） | 功能适合性·功能正确性；兼容性 | — / Portability | ACL-009~012 |

### 4.11 并行/异构计算 `dim.hpc`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 后端接口一致性（0.30） | 性能效率·时间行为；功能正确性 | — / Performance Efficiency | HPC-001/002 |
| MPI 域分解与 halo（0.30） | 性能效率·资源利用；可靠性·容错 | — / Performance Efficiency | HPC-005/006 |
| 负载均衡与进程拓扑（0.20） | 性能效率·容量 | — / Performance Efficiency | HPC-007/008 |
| 混合并行冲突（0.20） | 可靠性·容错；性能效率 | — / Reliability | HPC-009/010 |

### 4.12 化石代码/技术债 `dim.fossil`

| 子维度（权重） | ISO 25010 子特性 | CK / SQALE | 证据 |
|:--|:--|:--|:--|
| 历史遗留 API 与语言方言（0.30） | 可维护性·可分析性；安全性（遗留风险） | — / Technical Debt | FOS-001~003 |
| 死代码与不可达逻辑（0.20） | 可维护性·可分析性 | — / Remediation Cost | FOS-004/005 |
| 重复代码与重复实现（0.20） | 可维护性·可修改性 | — / Technical Debt | FOS-006~009 |
| 技术债密度与可维护性（0.30） | 可维护性·可修改性 | — / Remediation Cost | FOS-010~012 |

## 5. ISO 25010 子特性覆盖矩阵

| ISO 25010 特性 | 子特性 | 覆盖维度 | 覆盖度 |
|:--|:--|:--|:--|
| 功能适合性 | 功能完备性/正确性/适合性 | 数值、物理场、GCS、ACL、HPC | 部分—较强 |
| 性能效率 | 时间行为/资源利用/容量 | 模板、HPC | 较强 |
| 兼容性 | 共存性/互操作性 | 多语言、物理场、GCS、ACL | 强 |
| 易用性（2023 交互能力） | 可学习性等 | 文档质量 | 弱（仅文档） |
| 可靠性 | 容错/可用性/可恢复性 | 数值、GCS、HPC、演进 | 较强 |
| 安全性 | 保密/完整/不可否认/可审计/真实性 | 化石（遗留风险）、E2（H5 预留） | 弱—预留 |
| 可维护性 | 模块化/可复用/可分析/可修改/可测试 | 结构、设计、文档、演进、多语言、模板、物理场、GCS、ACL、化石 | 强 |
| 可移植性（2023 灵活性） | 适应性/可安装/可替换 | ACL、多语言 | 中 |

## 6. CK 度量映射（说明）

| CK 度量 | ARCHQ 对应 | 说明 |
|:--|:--|:--|
| CBO（对象耦合） | 结构·耦合度；多语言跨语言边 | 文件/模块级启发式 |
| LCOM（内聚缺乏） | 结构·内聚度 | 启发式 |
| WMC（加权方法复杂度） | 结构·复杂度 | 启发式 |
| DIT（继承深度） | 设计·SOLID/继承 | 启发式 |
| RFC（类响应集） | 结构·耦合/影响半径 | 启发式 |
| NOC（子类数） | 设计·继承/扩展 | 启发式 |

> ARCHQ 不做逐类 CK 计算；上述为解释性对照。

## 7. SQALE 映射（说明）

| SQALE 概念 | ARCHQ 对应 |
|:--|:--|
| Technical Debt | 演进·技术债趋势；化石·技术债密度 |
| Remediation Cost | 化石·死代码/重复/债务规则 |
| Maintainability | 结构/设计/文档/演进/多语言/模板/物理场 |
| Reliability | 数值/GCS/HPC/演进 |
| Security | 化石（遗留风险）；E2（H5 预留，未计分） |
| Performance Efficiency | 模板（编译期）/HPC |

## 8. 相关标准补充映射（v1.1）

> 完整标准清单见 `附录A-相关标准参考.md`。本节给出「维度 → 标准」补充对照与覆盖矩阵。

### 8.1 维度 → 相关标准（补充）

| 维度 | 主要相关标准 | 对应点 |
|:--|:--|:--|
| 结构/设计/文档/演进 | ISO/IEC 25010、ISO/IEC 5055、ISO/IEC/IEEE 42010、GB/T 25000、GJB 5000B | 质量模型 / 源码度量 / 架构描述 / 国标军标 |
| 多语言混合依赖 | ISO/IEC 25010（兼容性）、ISO C++、Fortran 2018、ISO/IEC TS 29113、MISRA/CERT | 互操作 / 语言与绑定 |
| 模板元编程 | ISO C++、MISRA C++ | 编译期开销 / 编码规范 |
| 数值算法精度 | ASME V&V 10/20、NASA-STD-7009、AIAA CFD V&V、MMS/GCI | V&V / 代码验证 |
| 求解器/物理场 | ASME V&V 20、ISO/IEC 25010（兼容性/可维护性） | 耦合与验证 |
| 几何内核/科学数据 | ISO 10303（STEP）、IGES、ISO 16739（IFC）、ISO 15926、ISO 14306（JT）、ISO 13584、ISO 8000 | 数据交换 / 数据质量 |
| 外部内核防腐 | ISO 10303/IGES/IFC、IEC 62443、ISO/IEC 27001 | 数据交换防腐 / 安全 |
| 并行/异构计算 | MPI、OpenMP、Fortran 2018、ISO C++、Kokkos/CUDA/HIP/SYCL | 并行接口与可移植 |
| 化石代码/技术债 | MISRA C/C++、CERT C/C++、ISO/IEC 5055、SQALE | 编码规范 / 技术债 |
| E2（H5：安全/合规/可观测/可移植） | IEC 62443、ISO/IEC 27001/27017/27018/27701、ISO/IEC 42001/23894、ISO/IEC 19086、GB/T 22239 | 安全 / 合规 / 云 / AI |

### 8.2 标准覆盖矩阵

> ✓ 覆盖；◐ 部分/间接；— 不覆盖。

| 维度 | ISO 25010 | CK | SQALE | ASME V&V | STEP/IGES/IFC | IEC 62443 | MISRA/CERT | ISO 42010 | ISO 5055 | GB/T 25000·GJB 5000B |
|:--|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 结构质量 | ✓ | ✓ | ✓ | — | — | — | ◐ | ✓ | ✓ | ✓ |
| 设计质量 | ✓ | ✓ | ✓ | — | — | — | ◐ | ✓ | ◐ | ✓ |
| 文档质量 | ✓ | — | ✓ | — | — | — | — | ◐ | — | ✓ |
| 演进质量 | ✓ | — | ✓ | — | — | — | ◐ | ◐ | ◐ | ✓ |
| 多语言混合依赖 | ✓ | ◐ | ◐ | — | — | — | ◐ | ◐ | ◐ | ◐ |
| 模板元编程 | ✓ | — | ◐ | — | — | — | ◐ | — | ◐ | ◐ |
| 数值算法精度 | ✓ | — | ◐ | ✓ | — | — | — | — | — | ◐ |
| 求解器/物理场 | ✓ | — | ◐ | ◐ | — | — | — | ◐ | — | ◐ |
| 几何内核/科学数据 | ✓ | — | ◐ | — | ✓ | — | — | ◐ | ◐ | ◐ |
| 外部内核防腐 | ✓ | — | ◐ | — | ✓ | ◐ | — | ◐ | — | ◐ |
| 并行/异构计算 | ✓ | — | ◐ | — | — | — | ◐ | — | ◐ | ◐ |
| 化石代码/技术债 | ✓ | — | ✓ | — | — | — | ✓ | — | ◐ | ◐ |
| E2（H5，信息性） | ✓ | — | ◐ | — | — | ✓ | — | — | — | ◐ |

> 说明：HPC 另与 MPI/OpenMP/Fortran/C++/Kokkos 生态相关，矩阵中不单列；E2 为 H5 预留，不计分。

## 9. 不覆盖与边界

- 本映射**不改变**评分算法、权重与总分口径。
- 不做 ISO/IEC 25010 认证评分、不计算 SQALE 货币化债务、不逐类复刻 CK。
- 易用性/无障碍等交互能力大多超出架构质量范围，仅文档维度弱覆盖。
- 安全性完整覆盖延至 E2（H5：SEC/CMP/OBS/PRT）。
- 术语以 `01-术语表.md` 为准。

## 10. 参考

- ISO/IEC 25010:2011 / ISO/IEC 25010:2023（产品质量模型）
- ISO/IEC 24765（SEVOCAB）
- IEEE 1012（V&V）
- Chidamber & Kemerer (1994)：CK 度量
- SQALE（Letouzey）：技术债与修复成本
- 上游技术对照：`docs/zh/计划/H3-WP10-ISO25010-CK-SQALE映射.md`
- 相关标准清单：`附录A-相关标准参考.md`
- ASME V&V 10/20、NASA-STD-7009、AIAA CFD V&V Guide
- ISO 10303（STEP）/ IGES / ISO 16739（IFC）/ ISO 15926 / ISO 14306（JT）
- IEC 62443、ISO/IEC 27001/27017/27018/27701、ISO/IEC 42001/23894
- MISRA C/C++、CERT C/C++、ISO/IEC/IEEE 42010、ISO/IEC 5055
- GB/T 25000 系列、GJB 5000B

## 版本历史

| 版本 | 日期 | 变更 |
|:-----|:-----|:-----|
| v1.0 | 2026-12-07 | 首版：12 维条款级 ISO/CK/SQALE 映射；覆盖矩阵；信息性声明 |
| v1.1 | 2026-12-07 | 新增「相关标准补充映射 + 标准覆盖矩阵」；链接附录 A；补充 ASME V&V / STEP / IEC 62443 / MISRA / GB/GJB 等 |