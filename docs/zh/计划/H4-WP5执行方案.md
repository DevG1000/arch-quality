# H4 WP-5 语料与验证规模化执行方案

> **版本**：1.0
> **日期**：2026-12-21
> **状态**：进行中（WP-5 启动）
> **依据**：`docs/zh/计划/H4生态化执行计划v1.md`（v3.8）
> **KPI**：KPI4 质量 — 核心规则 FP ≤10%；评分–人工一致性系数达标；样本扩容；效度报告。

## 1. 目标

把“可评估”推进到“可验证、可解释、可规模化”：

1. 参考样本覆盖 12 维 / 9 引擎，每维 ≥9，快照可复现；
2. 交叉验证覆盖全部 9 引擎，报告泛化率与告警；
3. BRL-CAD + FreeCAD 人工抽检，核心规则 FP ≤10%；
4. 评分–人工一致性系数按维度统计并季度复评；
5. 输出威胁效度（threats to validity）报告，明确边界与改进项。

## 2. 当前基线（2026-12-21 盘点）

自动盘点：`scripts/wp5_inventory.py` → `H4-WP5语料覆盖盘点.json/.md`

### 2.1 参考样本

| 项目 | 结果 |
|------|------|
| 参考数据集 | 9/9 包均 ≥9 样本；全部快照存在 |
| 缺口 | 0 |

### 2.2 交叉验证

| 引擎 | 轮数 | 范围内 | 判定 |
|------|-----:|------:|------|
| standard | 9 | 7/9 | PASS |
| multilang | 9 | 7/9 | PASS |
| numerical | 9 | 8/9 | WARNING |
| solver_physics | 9 | 7/9 | WARNING |
| geometry_consistency | 9 | 8/9 | PASS |
| anti_corruption | 9 | 7/9 | PASS |
| hpc | 9 | 8/9 | PASS |
| template | 12 | 10/12 | PASS（本轮新增） |
| fossil | 9* | 7/9 | PASS（新增样本后） |

\* fossil 语料含 2 个 `is_fossil=False` 阴性样本（`overall=None`），LOOCV 仅对适用样本计算，排除项记录在 `fossil_cross_validation.json`。

### 2.3 假阳性基线

- H2 `WP5假阳性基线.json` 是模板 MLR-018 的单规则对照，**不能替代** H4 全维度 FP 研究；
- H4 需按 `H4-WP5假阳性研究方案.md` 重新抽检。

## 3. 工作分解

### 5.1 参考样本扩容
- 保持 9 包每包 ≥9 样本；
- 对 **template / fossil / numerical / solver** 等薄弱或高风险引擎优先补充真实/合成样本；
  - 2026-12-21：fossil 新增 `legacy_c_kr_fossil`、`dead_branch_fossil`，11 样本（9 适用 + 2 阴性）；
- 每个新增样本记录：`project/ref/checksum/dir/snapshot/expected`；
- 更新 `reference_dataset.json`，确保快照存在且可复现；
- 验收：`wp5_inventory.py` gaps=0。

### 5.2 交叉验证规模化
- 已补齐 template/fossil LOOCV 脚本与结果；
- 对 WARNING 项（numerical 8/9、solver 7/9）做误差分析；
  - 2026-12-22 已完成：`scripts/wp5_warning_analysis.py` → `H4-WP5交叉验证WARNING分析.json/.md`；确认 numerical 离群 FEniCSx 46.33、solver 离群 sp_moose 70.5 / sp_openfoam 41.0；同时发现 numerical/solver legacy 9/9 严格口径与其他引擎 >=7/9 不一致；
- 对不适用样本（fossil 阴性样本）显式排除并记录；
- 验收：9 引擎全部有 LOOCV JSON/MD；每个 WARNING 有原因与动作（校准/样本/说明）。

### 5.3 假阳性研究（核心）
- 样本：BRL-CAD + FreeCAD；
  - 2026-12-22 修正样本框架：按 rule 前缀归属引擎，115 条（核心 35）；raw 中 SAR/TPL/NVR/MPR/GCS/ACL/MLR 已正确归属；hpc N/A；
  - AI 辅助初筛已完成 115/115，核心 FP 14/32=43.75% FAIL；需人工确认并按 `H4-WP5假阳性校准记录.md` 校准；
- 方法：见 `H4-WP5假阳性研究方案.md`；
- 输出：
  - `H4-WP5假阳性研究报告.md`
  - `H4-WP5假阳性抽检明细.json`（或 csv）
  - 校准/降级记录（若 FP >10%）
- 验收：**核心规则 FP ≤10%**。

### 5.4 评分–人工一致性
- 方法：见 `H4-WP5一致性与效度研究方案.md`；
- 按维度抽样人工评分 vs 工具评分；
- 统计 Spearman / Kendall / ICC 与 ±10 分一致率；
- 输出：`H4-WP5评分一致性报告.md`；
- 验收：达到约定系数阈值；未达标维度登记原因与改进行动。

### 5.5 威胁效度研究
- 覆盖构念效度、内部效度、外部效度、结论效度；
- 输出：`H4-WP5威胁效度报告.md`；
- 验收：列出主要威胁、证据、缓解措施与 KNOWN_HOLES。

## 4. 时间安排（建议 6 周）

| 周 | 内容 |
|----|------|
| W1 | 执行方案、覆盖盘点、FP/一致性/效度方案（本轮完成） |
| W2 | 5.1 样本扩容 + 5.2 WARNING 项分析 |
| W3–W4 | 5.3 FP 人工抽检（BRL-CAD + FreeCAD） |
| W5 | 5.4 一致性系数统计 |
| W6 | 5.5 效度报告 + WP-5 收口 |

## 5. 交付物

- `H4-WP5语料覆盖盘点.json/.md`
- 9 引擎 `*_cross_validation.json/.md`
- `H4-WP5假阳性研究报告.md` + 抽检明细
- `H4-WP5评分一致性报告.md`
- `H4-WP5威胁效度报告.md`
- 更新后的 `reference_dataset.json`（如扩容）

## 6. 风险与应对

| 风险 | 应对 |
|------|------|
| 人工抽检工作量大 | 分层抽样（规则×项目），先抽核心规则；固定随机种子可复现 |
| 真实项目构建/扫描耗时 | 优先使用快照/已生成报告；增量扫描用 `--scan` 仅必要时 |
| fossil 适用样本少 | 已补 2 个阳性合成样本，达到 9 适用；保留阴性排除记录 |
| FP 超 10% | 阈值校准/降级 candidate/KNOWN_HOLE 登记，不掩盖 |
| 一致性系数不达标 | 按维度分析原因，区分规则误报与人工评分主观性 |
