---
name: hpc-gpu-architecture
description: >
  并行/异构计算架构（HPC/GPU）评估。Use when the user asks to evaluate MPI/OpenMP/GPU
  architecture, halo exchange, load balancing, hybrid parallel correctness, or Kokkos/CUDA/HIP/SYCL.
  Covers 4 dimensions and 12 HPC rules (HPC-001 through HPC-012).
---

# 并行/异构计算架构（HPC/GPU）评估技能

评估工业软件中 MPI / OpenMP / 线程 / GPU（CUDA/HIP/SYCL/Kokkos）并行执行面的架构质量。作为结构质量增强维度，权重 15%，在检测到并行/异构信号时自动启用。

> **版本绑定**：详细 skill 见 `src/arch_quality/skills/hpc-architecture.md`
> - 指南版本：0.8
> - Skill 版本：1.0
> - 实现：`arch_metrics_hpc.py`（`GUIDE_VERSION="0.8"`, `SKILL_VERSION="1.0"`）

## 4 维度评分模型

| 维度 | 权重 | 说明 |
|:-----|:----:|:------|
| 后端接口一致性 | 30% | CPU/GPU 双实现、设备守卫、launch 配置、H2D/D2H 搬运 |
| MPI 域分解与 halo 交换 | 30% | halo 配对/宽度、热循环集合通信、通信/计算重叠 |
| 负载均衡与进程拓扑 | 20% | 加权分区、通信域/拓扑隔离 |
| 混合并行（MPI×OpenMP）冲突 | 20% | 线程安全 MPI、共享变量、并行域嵌套 |

## 12 条 HPC 规则

| 规则 | 名称 | severity | output_level | 置信度 |
|:-----|:------|:--------:|:------------:|:------:|
| HPC-001 | CPU/GPU 双实现一致性 | MEDIUM | WARNING | 中低 |
| HPC-002 | 设备可用性守卫 | MEDIUM | WARNING | **高** |
| HPC-003 | kernel launch 配置硬编码 | LOW | INFO | 中 |
| HPC-004 | H2D/D2H 冗余搬运 | MEDIUM | WARNING | 中低 |
| HPC-005 | halo 交换配对/宽度 | HIGH | WARNING | 中低 |
| HPC-006 | 热循环集合通信滥用 | MEDIUM | WARNING | 中低 |
| HPC-007 | 通信/计算未重叠 | LOW | INFO | 低 |
| HPC-008 | 负载划分未加权（候选）| MEDIUM | WARNING | 中低 |
| HPC-009 | 通信域/拓扑未隔离 | LOW | INFO | 低 |
| HPC-010 | 非线程安全 MPI 调用 | HIGH | WARNING（首期）| 中 |
| HPC-011 | OpenMP 共享变量误用 | MEDIUM | WARNING | 中低 |
| HPC-012 | 并行域嵌套违规 | HIGH | WARNING | 中 |

## 使用场景

- 评估 CFD/FEM/多物理场求解器的 MPI 域分解、halo 交换与集合通信
- 检查 CPU/GPU 双实现一致性、设备守卫与数据搬运冗余
- 检查 OpenMP/线程与 MPI 混合并行的线程安全与嵌套
- 评估负载划分加权与通信域隔离

## 命令示例

```powershell
# 单引擎
python -m arch_quality.arch_metrics_hpc <项目路径> --json

# 综合报告（自动探测）
python -m arch_quality <项目路径> --json --md
```

## 判定语义

- **candidate vs confirmed**：仅 HPC-002（高置信）直接命中为 confirmed；其余为 candidate，需 LLM 语义精判 / TAU 实测 / 人工确认后才影响门禁与封顶。
- **适用性**：不适用子维剔除后剩余权重归一化；`score_scope=subset`，不同适用集不可直接比较。
- **门禁与封顶**：`gate_status` 单独呈现；confirmed ERROR/HIGH 仅对 HPC 维度子分封顶"需改进"，不回写项目总分。
- **HPC-001 属 Verification**（code-to-code），不是对实验的 Validation。

## 豁免体系

| 注解 | 作用 | 影响 |
|:--|:--|:--|
| `@hpc_benchmark_ok` | 基准/教学/微基准 | HPC-003 不计数（影响 scoring）|
| `@hpc_deferred` | 已知待整改 | 降一级（仅 output_level）|
| `@hpc_gpu_only` | 明确 GPU-only 部署 | HPC-002 降 INFO（仅 output_level）|

- reason 必填；缺失 → 豁免无效并留痕。
- 三通道合计占比 **> 30%** → `abuse_warning`。

## KNOWN_HOLES

- **HPC-013**：强/弱扩展曲线（需运行测量）。
- **HPC-014**：各 rank 实际负载不均衡度（需运行时剖析）。

## 跨规则协调

- **HPC-010 与 HPC-012** 在“omp 内调 MPI”同点触发时**合并报告**，避免重复扣分。
- **HPC-008（是否加权）** 与 **HPC-006（集合通信频率）** 正交：前者属负载划分，后者属通信模式。
- **HPC-001 是 code-to-code Verification**，不替代 Validation（E/U_V）。

## 相关文件

- 详细 skill / 权重源：`src/arch_quality/skills/hpc-architecture.md`
- 评估指南 v0.8：`docs/zh/并行异构计算架构评估/并行异构计算架构评估指南.md`
- 验证案例集 v0.4：`docs/zh/并行异构计算架构评估/并行异构计算架构评估验证案例集.md`
- 设计依据 v0.5：`docs/zh/并行异构计算架构评估/并行异构计算架构评估设计依据.md`
- 实现：`src/arch_quality/arch_metrics_hpc.py`
- 回归：`tests/regression/test_hpc_regression.py`（5 基线）
- 用户提示词模板：`docs/zh/并行异构计算架构评估/并行异构计算架构评估用户交互提示词模板.md`
- 报告模板：`docs/zh/并行异构计算架构评估/并行异构计算架构评估报告模板.md`
- Harness：`opencode-harness/cases/case-7-hpc-good.json`（good）、`case-8-hpc-flawed.json`、`case-9-hpc-non.json`
