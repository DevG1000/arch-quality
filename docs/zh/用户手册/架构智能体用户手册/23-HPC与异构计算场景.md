# 23-HPC与异构计算场景

> 适用：MPI / OpenMP / 线程 / CUDA / HIP / SYCL / Kokkos 项目
> 入口：CLI `python -m arch_quality.arch_metrics_hpc`；UI “并行异构计算”；智能体 Skill `hpc-gpu-architecture`

## 23.1 场景索引

| 场景 ID | 场景 | 主要角色 | 重点维度/规则 |
|---|---|---|---|
| HPC-S1 | MPI/GPU 求解器并行架构体检 | 架构师、评估师 | 4 子维 + HPC-001~012 |
| HPC-S2 | CPU/GPU 双实现与设备守卫审计 | 异构架构师 | 后端接口一致性：HPC-001/002/003/004 |
| HPC-S3 | halo 交换与通信正确性专项 | 并行开发、评估师 | MPI halo：HPC-005/006/007 |
| HPC-S4 | 混合并行与负载拓扑专项 | 性能架构师 | 混合并行/负载：HPC-008~012 |
| HPC-S5 | 扩展性与运行期验证规划 | 评估师、测试负责人 | HPC-013/014 KNOWN_HOLES |

### 4 个子维（权重）

| 子维 | 权重 | 关注点 |
|---|---:|---|
| `backend_consistency` 后端接口一致性 | 30% | CPU/GPU 双实现、设备守卫、launch 配置、H2D/D2H |
| `mpi_halo` MPI 域分解与 halo | 30% | halo 配对/宽度、热循环集合通信、通信/计算重叠 |
| `load_topology` 负载均衡与进程拓扑 | 20% | 加权分区、通信域/拓扑隔离 |
| `hybrid_parallel` 混合并行 | 20% | 线程安全 MPI、共享变量、并行域嵌套 |

### 12 条规则速查

| 规则 | 名称 | severity | output_level | 置信度 |
|---|---|---|---|---:|
| HPC-001 | CPU/GPU 双实现一致性 | MEDIUM | WARNING | 中低 |
| HPC-002 | 设备可用性守卫 | MEDIUM | WARNING | **高**（直接命中为 confirmed） |
| HPC-003 | kernel launch 配置硬编码 | LOW | INFO | 低 |
| HPC-004 | H2D/D2H 冗余搬运 | MEDIUM | WARNING | 中低 |
| HPC-005 | halo 交换配对/宽度 | HIGH | WARNING | 中低 |
| HPC-006 | 热循环集合通信滥用 | MEDIUM | WARNING | 中低 |
| HPC-007 | 通信/计算未重叠 | LOW | INFO | 低 |
| HPC-008 | 负载划分未加权（候选） | MEDIUM | WARNING | 中低 |
| HPC-009 | 通信域/拓扑未隔离 | LOW | INFO | 低 |
| HPC-010 | 非线程安全 MPI 调用 | HIGH | WARNING（首期） | 低 |
| HPC-011 | OpenMP 共享变量误用 | MEDIUM | WARNING | 中低 |
| HPC-012 | 并行域嵌套违规 | HIGH | WARNING | 中低 |

> 判定语义：仅 HPC-002（高置信直接命中）为 `confirmed`；其余为 `candidate`，需 LLM 语义精判 / TAU 实测 / 人工复核对门禁或封顶产生影响。`gate_status` 单独呈现；confirmed ERROR/HIGH 仅对 HPC 子分封顶“需改进”，不回写总分。

## 场景 HPC-S1：MPI/GPU 求解器并行架构体检

| 项目 | 内容 |
|---|---|
| 场景 ID | HPC-S1 |
| 角色 | 架构师、架构评估师、技术负责人 |
| 触发 | 新接手 CFD/FEM/多物理场求解器、架构/性能评审前 |
| 产出 | 4 子维评估、适用集、HPC 风险清单、P0/P1/P2 建议 |

### 前置条件

- `<PROJECT_PATH>` 可达；
- 已安装 `arch-quality 1.0.0`；
- 使用智能体时已选择 `architecture-quality` / 工业软件架构质量评估智能体；
- 确认项目并行信号（MPI/OpenMP/CUDA/HIP/SYCL/Kokkos）；`Kokkos::` 只表 HPC，GPU 适用需要 `KOKKOS_ENABLE_*` 等后端信号；
- HPC 静态评估不替代运行期扩展曲线/性能剖析。

### CLI 命令

```powershell
# 1) 综合基线（上下文）
arch-quality <PROJECT_PATH> ^
  --json --md --sarif --report-mode local --output-dir reports-baseline

# 2) HPC 单引擎完整评估
python -m arch_quality.arch_metrics_hpc <PROJECT_PATH> ^
  --scan --full --json --md --sarif

# 3) 仅 HPC 规则快速排查
python -m arch_quality.arch_metrics_hpc <PROJECT_PATH> ^
  --scan --hpc-only --json --md
```

报告通常包含 `hpc-architecture-metrics.md/json/sarif`（以实际日志/输出路径为准）。

### Web 面板

1. `arch-quality-ui --no-browser --port 8765`；
2. 命令选择：**并行异构计算**；
3. 填写 `<PROJECT_PATH>`；
4. 选择 `--full`（默认）/`--scan`/`--hpc-only` 与报告格式；
5. 运行后在实时日志与报告预览查看结果。

### 智能体提示词

```text
请作为工业软件架构质量评估智能体，对 <PROJECT_PATH> 执行并行/异构计算架构评估：
1) 先运行综合评估和 HPC 单引擎评估：
   arch-quality <PROJECT_PATH> --json --md --sarif --report-mode local --output-dir reports-baseline
   python -m arch_quality.arch_metrics_hpc <PROJECT_PATH> --scan --full --json --md --sarif
2) 汇报 overall、4 个子维（backend_consistency / mpi_halo / load_topology / hybrid_parallel）、applicability_set、score_scope、gate_status 和 HPC-001~012 清单；
3) 每条结论引用规则/文件/位置/原始消息，区分 candidate 与 confirmed；
4) 不修改分数、报告或源码，不将 candidate 升级为 confirmed；
5) 按 P0（正确性/死锁）、P1（一致性/负载）、P2（性能/卫生）给出修复建议与验证方式；
6) 说明静态评估无法覆盖 HPC-013/HPC-014（扩展曲线、实际 rank 负载不均衡）。
```

### 结果解读

- `applicability_set`：哪些子维适用；不适用子维剔除后剩余权重归一化；
- `score_scope=subset`：不同适用集项目不可直接比较；
- HPC-002 直接命中为 confirmed，其余规则需复核；
- HPC-010 首期 output_level=WARNING（severity=HIGH），不能直接当阻断；
- HPC-001 属于 code-to-code Verification，不是实验 Validation；
- `gate_status` 单独呈现；HPC 子分封顶不回写项目总分。

### 行动与验证

| 优先级 | 典型问题 | 验证方式 |
|---|---|---|
| P0 | HPC-005 halo 配对/宽度、HPC-012 并行域嵌套、HPC-010 线程安全 MPI | 多进程/多线程运行、死锁复现、回归测试 |
| P1 | HPC-002 设备守卫、HPC-001 双实现一致性、HPC-004 数据搬运 | 设备不可用场景、CPU/GPU 结果对照、profiling |
| P2 | HPC-003 launch 硬编码、HPC-007 通信/计算重叠、HPC-009 拓扑隔离 | benchmark、配置化改造、通信分析 |

## 场景 HPC-S2：CPU/GPU 双实现与设备守卫审计

关注 `backend_consistency`：HPC-001/002/003/004；检查 CPU/GPU 实现分支、设备可用性守卫、kernel launch 配置、H2D/D2H 冗余搬运。

```text
请检查 <PROJECT_PATH> 中 CPU/GPU 双实现与设备守卫：
- 是否存在 GPU 不可用时缺少回退/保护路径（HPC-002）；
- CPU/GPU 数值/边界行为是否一致（HPC-001）；
- launch 配置是否硬编码（HPC-003，benchmark 可用 @hpc_benchmark_ok 注释豁免）；
- H2D/D2H 是否存在冗余搬运（HPC-004）。
```

## 场景 HPC-S3：halo 交换与通信正确性专项

关注 `mpi_halo`：HPC-005/006/007；检查 Isend/Irecv 配对、halo 宽度、热循环集合通信与通信/计算重叠。

```text
请聚焦 <PROJECT_PATH> 的 halo 交换与通信：
- 列出 Isend 未配对/等待不足、halo 宽度不足的证据（HPC-005）；
- 高频循环内集合通信是否可合并/替换（HPC-006）；
- 通信与计算是否可重叠（HPC-007）；
- 给出静态复核清单与运行期验证建议。
```

## 场景 HPC-S4：混合并行与负载拓扑专项

关注 `hybrid_parallel` + `load_topology`：HPC-008~012；检查加权分区、通信域隔离、线程安全 MPI、OpenMP 共享变量、并行域嵌套。

```text
请检查 <PROJECT_PATH> 的混合并行与负载拓扑：
- 负载划分是否考虑权重/边界（HPC-008，候选）；
- 通信域/拓扑是否隔离（HPC-009）；
- MPI 调用是否在线程安全上下文中（HPC-010，首期 WARNING）；
- OpenMP 共享变量是否正确（HPC-011）；
- 并行域嵌套是否违规（HPC-012）。
```

## 场景 HPC-S5：扩展性与运行期验证规划

HPC-013（强/弱扩展曲线）与 HPC-014（各 rank 实际负载不均衡）是 KNOWN_HOLES，需运行期测量：

- 设计强/弱扩展实验矩阵（进程数、网格规模、硬件）；
- 记录每 rank 计算/通信/等待时间；
- 与静态报告问题对应验证；
- 不把静态报告当作扩展性结论。

### 豁免注解

| 注解 | 作用 |
|---|---|
| `@hpc_benchmark_ok` | 基准/教学/微基准：HPC-003 不计数 |
| `@hpc_deferred` | 已知待整改：降低一级 output_level |
| `@hpc_gpu_only` | 明确 GPU-only 部署：HPC-002 降为 INFO |

reason 必填；三通道合计占比 > 30% 会触发 `abuse_warning`。

### 场景验收

- [ ] 综合 + HPC 单引擎报告生成；
- [ ] 4 子维、适用集、score_scope、gate_status 有记录；
- [ ] candidate/confirmed 区分正确；
- [ ] 关键发现引用规则/文件证据；
- [ ] 给出 P0/P1/P2 验证计划；
- [ ] 说明 HPC-013/014 与 KNOWN_HOLES。

### 局限

- 静态近似，可能误报/漏报；`Kokkos::` 不等于 GPU 适用；
- HPC-010 首期为 WARNING，需运行时确认线程安全；
- HPC 结果不构成认证，需人工复核与运行验证。
