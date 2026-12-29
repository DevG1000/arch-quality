# 23-HPC与异构计算场景

> 案例编号：HPC-V1
> 目标：以本机已验证真实项目 MFEM 为例，新手从零完成一次 HPC/GPU 评估，并通过 UI 与智能体复核。

## 你将学会

- 运行 HPC 单引擎评估；
- 找到报告并读懂 4 个子维；
- 看懂主要 HPC 规则与 candidate/confirmed；
- 在 `arch-quality-ui` 中选择“并行异构计算”；
- 让智能体基于报告解释并给出下一步。

## 练习项目

| 项目 | 内容 |
|---|---|
| 项目 | MFEM |
| 本机目录 | `D:\OPENSOURCE\mfem` |
| 已验证参考 | `overall=86.5`，`is_hpc=true`（hpc/mfem） |
| 预计用时 | 20–30 分钟 |

> 本机项目版本/代码状态可能变化，实际数值以你运行后的报告为准。

## Step 0：开始前检查

```powershell
Test-Path 'D:\OPENSOURCE\mfem'
python -m pip show arch-quality
```

正常现象：

- 路径返回 `True`；
- 已安装 `arch-quality 1.0.0`。

## Step 1：运行 HPC 评估

```powershell
python -m arch_quality.arch_metrics_hpc 'D:\OPENSOURCE\mfem' `
  --scan --full --json --md --sarif
```

可选（只看 HPC 规则）：

```powershell
python -m arch_quality.arch_metrics_hpc 'D:\OPENSOURCE\mfem' `
  --scan --hpc-only --json --md
```

正常日志会给出报告路径，例如：

```text
JSON report: D:\OPENSOURCE\mfem\.opencode\arch-reports\<日期>\hpc-architecture-metrics.json
Report saved: ...\hpc-architecture-metrics.json
```

成功标志：退出码为 0，且生成 `hpc-architecture-metrics.md/json/sarif`。

## Step 2：找到报告并读关键结果

```powershell
Get-ChildItem 'D:\OPENSOURCE\mfem\.opencode\arch-reports' `
  -Recurse -Filter 'hpc-architecture-metrics.json' |
  Sort-Object LastWriteTime -Descending |
  Select-Object -First 1 -ExpandProperty FullName
```

把输出记为 `<REPORT_PATH>`。打开报告或查看 JSON 字段：

```powershell
python -c "import json; d=json.load(open(r'<REPORT_PATH>', encoding='utf-8-sig')); print(list(d.keys())); print('overall=', d.get('overall'), 'is_hpc=', d.get('is_hpc')); print('dims=', d.get('dimensions')); print('violations=', d.get('hpc_violations'))"
```

参考结果（本机 MFEM 验证基线）：

| 字段 | 参考值 | 新手理解 |
|---|---:|---|
| `is_hpc` | `true` | 识别为 HPC 项目 |
| `overall` | `86.5` | HPC 综合得分 |
| `applicability_set` | 4 个子维 | 后端/MPI halo/负载/混合并行均适用 |
| `backend_consistency` | `100` | 后端一致性 |
| `mpi_halo` | `55` | 主要失分项 |
| `load_topology` | `100` | 负载拓扑 |
| `hybrid_parallel` | `100` | 混合并行 |
| `HPC-006` | count=1 / WARNING / candidate | `linalg/hypre.cpp`，需复核 |
| `HPC-007` | count=2 / INFO | `fem/dfem/util.hpp`、`fem/gslib.cpp` |

> 如果 `overall` 不是 86.5，先确认本机 MFEM 的目录范围/版本是否一致；以实际报告为准，不强行套用参考值。

## Step 3：在 Web 面板完成同一任务

```powershell
arch-quality-ui --no-browser --port 8765
```

浏览器打开 `http://127.0.0.1:8765`：

1. 左侧命令选择：**并行异构计算**；
2. 根目录填写：`D:\OPENSOURCE\mfem`；
3. 保持 `--full` 与 Markdown/JSON/SARIF 勾选（只查规则时可选 `--hpc-only`，两项互斥）；
4. 点击**运行**；
5. 下方“实时日志”查看退出码和报告路径；
6. “报告预览”切换 Markdown/JSON/SARIF。

成功标志：日志显示退出码 0，报告预览能看到 `overall` 和 `mpi_halo`。

## Step 4：让智能体解释报告

在 OpenCode 中选择工业软件架构质量评估智能体，复制（替换报告路径）：

```text
请读取 HPC 报告：
<REPORT_PATH>

请用新手能理解的方式回答：
1) 汇报 overall、is_hpc、applicability_set、score_scope、gate_status；
2) 四个子维分别多少分，哪个最低？
3) HPC-006、HPC-007 分别是什么问题？引用规则、文件和证据；
4) 哪些是 candidate，哪些是 confirmed？
5) 下一步先看什么、怎么验证？
6) 不修改报告、分数或项目源码。
```

正常回答应包含：

- `overall=86.5`、`mpi_halo=55`；
- HPC-006 是 candidate（`linalg/hypre.cpp`）；
- HPC-007 是 INFO（`fem/dfem/util.hpp`、`fem/gslib.cpp`）；
- 没有 confirmed 违规；
- 说明 HPC-013/HPC-014（扩展曲线/实际负载均衡）需要运行期验证；
- 不把 `gate_status=PASS` 说成“没有风险”。

如果智能体没有引用文件或把 candidate 说成 confirmed，追问：

```text
请只依据报告重新回答：逐条列出 rule、candidate、confirmed、文件和原始消息；没有证据不要下结论。
```

## Step 5：完成一个小任务

1. 打开 `D:\OPENSOURCE\mfem\linalg\hypre.cpp`，查看 HPC-006 对应位置附近代码；
2. 记录：这是 candidate 还是 confirmed？为什么需要人工复核？
3. 向智能体追问：
   ```text
   请基于报告，按 P0/P1/P2 给出下一步建议，并说明每项如何验证。
   ```
4. 至少写出一条下一步动作（如复核 HPC-006、评估 HPC-007 通信重叠、补扩展性运行实验）。

## 完成检查清单

- [ ] HPC 命令成功并生成 `hpc-architecture-metrics.*`；
- [ ] 能说出 4 个子维及最低项（`mpi_halo=55`）；
- [ ] 能说明 HPC-006 candidate 与 HPC-007 INFO 的区别；
- [ ] 在 UI 中完成“并行异构计算”；
- [ ] 智能体回答引用规则/文件且未修改报告；
- [ ] 能说出至少 1 条下一步验证。

## 常见问题

| 现象 | 处理 |
|---|---|
| 找不到报告 | 用日志的 `Report saved` 路径，或按 Step 2 列出最新 `hpc-architecture-metrics.json` |
| 结果与参考值不同 | 检查 MFEM 版本/目录是否一致；记录实际结果，不伪造基线 |
| 把 `gate_status=PASS` 理解为无风险 | 复核 candidate、KNOWN_HOLES 和运行期验证 |
| 想直接阻断 CI | 先报告模式；HPC-010 首期为 WARNING，不要直接当阻断 |

## 场景范围（HPC-S1~S5）

| 场景 | 用途 |
|---|---|
| HPC-S1 | MPI/GPU 求解器并行架构体检（本教程主线） |
| HPC-S2 | CPU/GPU 双实现与设备守卫：HPC-001/002/003/004 |
| HPC-S3 | halo 交换与通信：HPC-005/006/007 |
| HPC-S4 | 混合并行与负载拓扑：HPC-008~HPC-012 |
| HPC-S5 | 扩展性与运行期验证：HPC-013/014 KNOWN_HOLES |

## 验证来源（不要求新手操作）

- 本项目为 `reference_dataset.json` 的 `hpc/mfem` 已验证真实项目；
- 主快照：`tests/regression/snapshots/hpc_mfem.json`；
- 交叉验证快照：`tests/regression/snapshots/hpc_cv/hpc_cv_healthy_mfem.json`；
- 固定 ref：`951cf8886b9c0c33fb36a2f0ede268c8d6a0d8b5`；
- 回归测试：`python -m pytest tests/regression/test_hpc_regression.py -q -k mfem`（本次验证通过）。
