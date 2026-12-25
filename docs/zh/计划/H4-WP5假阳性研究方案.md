# H4 WP-5 假阳性研究方案

> **版本**：1.0
> **日期**：2026-12-21
> **目标**：BRL-CAD + FreeCAD 人工抽检，核心规则 **FP ≤10%**。

## 0. 执行进展（2026-12-22）

- 已生成样本框架：`docs/zh/计划/H4-WP5假阳性抽检样本.json/.md`（`scripts/wp5_fp_sample.py`）；
  - 2026-12-22 修正：`h3_pre_norm` 的 `mlr_violations` 实际混有 SAR/TPL/NVR/MPR/GCS/ACL、MLR 多前缀，已按 rule 前缀归属引擎；
- 共 **115** 条（核心规则 **35** 条），8 个引擎：standard 15、multilang 40、template 38、numerical 2、solver_physics 4、geometry 2、anti_corruption 5、fossil 9；hpc 0（N/A）；
- numerical / solver_physics 由 raw 前缀归属获得样本；hpc 无 BRL-CAD/FreeCAD 样本，登记 not_available（不伪造样本）；
- 标注：2026-12-22 **AI 辅助初筛**完成，115/115 有 label（TP/FP/UNCERTAIN）；`reviewer=AI-assisted first pass`，需人工确认；
- 汇总工具：`scripts/wp5_fp_score.py` → 核心 FP 14/32=**43.75% FAIL**（95% CI 28.2%–60.7%；UNCERTAIN 计入 FP 时 48.57%）；明细见 `H4-WP5假阳性研究报告.md` 与 `H4-WP5假阳性校准记录.md`。
- 2026-12-23：完成第一轮校准（TPL-010/NVR-003/MLR-003/MLR-004/MLR-008），配对复核 105 条、核心 25（TP20/FP0/UNCERTAIN5）；Guo 人工确认 5 条核心 UNCERTAIN（NVR-003×2 TP、MPR-008×1 FP、TPL-006×2 FP），复评核心 TP22/FP3/UNCERTAIN0=12% FAIL；随后完成第二轮规则校准（TPL-006 去重/类型参数/小写模板/第三方排除；MPR-008 模块聚合/source-only 依赖/1-2 循环 WARNING）与配对复核：核心 24 条 TP22/FP2/UNCERTAIN0，主口径 8.33% PASS（Wilson 95% CI 2.32%–25.85%）；残留 2 条 TPL-006 FP 及未全量人工确认仍需注明；详见 `H4-WP5假阳性校准记录.md` §5.5–5.6。

## 1. 范围

### 1.1 项目
- `BRL-CAD`（D:\opensource\BRL-CAD）
- `FreeCAD`（D:\opensource\FreeCAD）

### 1.2 引擎与规则
覆盖 9 个引擎：

```text
standard / multilang / template / numerical / solver_physics /
geometry_consistency / anti_corruption / hpc / fossil
```

**核心规则**定义（满足任一）：

- `severity = HIGH` 或 `output_level = ERROR` 的规则；
- 每个引擎按命中数量排序的前 5 条规则；
- 本次报告中 `confirmed=true` 的规则；
- 人工指定的高风险规则（记录理由）。

### 1.3 抽样单元

- 以 **finding**（`rule + file + line`，无 file 时用 `rule + detail`）为单元；
- 每个项目 × 每个引擎最多抽 20 条；不足 20 条则全量；
- 分层：核心规则优先；其余规则随机；固定随机种子（如 `seed=20261218`）；
- 记录抽样清单：`project/engine/rule/severity/output_level/file/line/candidate/confirmed`。

## 2. 标注流程

1. 使用统一 CLI 生成报告：
   ```powershell
   arch-quality D:\opensource\BRL-CAD --md --json --sarif
   arch-quality D:\opensource\FreeCAD --md --json --sarif
   ```
2. 从 JSON 的 `findings`/`*_violations` 提取样本；
3. 两名评审独立判断（或 1 名评审 + 1 名仲裁）：
   - **TP**：规则条件成立且有证据；
   - **FP**：规则条件不成立/误报；
   - **UNCERTAIN**：证据不足，需进一步查看；
4. 盲评建议：先看代码/证据，后看工具判定；
5. 不一致由仲裁者裁定，记录理由。

标注模板可复用 `scripts/manual_review_template.md` / `review_schema.json`，扩展字段：

```json
{
  "sample_id": "fossil/FOS-007/...",
  "project": "BRL-CAD",
  "engine": "fossil",
  "rule": "FOS-007",
  "rule_core": true,
  "file": "...",
  "line": 123,
  "tool_level": "WARNING",
  "candidate": true,
  "confirmed": false,
  "label": "TP|FP|UNCERTAIN",
  "reason": "证据说明",
  "reviewer": "A",
  "adjudicated": false
}
```

## 3. 指标

### 3.1 规则级 FP

```text
FP_rate(rule) = FP / (TP + FP)
```

- `UNCERTAIN` 主口径排除，并报告含 UNCERTAIN 的敏感性口径；
- 给出 95% Wilson 置信区间（样本量小时避免点估计误导）；
- 对无样本/样本过少规则标 `N/A`，不强行计算。

### 3.2 汇总口径

- **核心规则 FP 率**：核心规则所有样本合并（或按规则宏平均，报告两者）；
- 分引擎/分维度 FP；
- 按 `candidate` vs `confirmed` 分层：确认项 FP 应显著低于候选；
- 总抽检量、UNCERTAIN 比例。

### 3.3 验收

- 核心规则 FP ≤ **10%**；
- 若任一核心规则 FP >10%：
  - 校准阈值/正则；
  - 降级为 candidate 或 KNOWN_HOLE；
  - 记录在 `H4-WP5假阳性校准记录.md`（修正前后对比）。

## 4. 输出

- `H4-WP5假阳性研究报告.md`
- `H4-WP5假阳性抽检明细.json`（可复现样本 + 标注）
- `H4-WP5假阳性校准记录.md`（如有校准）

## 5. 复现要求

报告必须记录：

- 项目路径/ref/checksum；
- 工具版本/Skill 版本；
- 命令与输出路径；
- 随机种子；
- 评审者与仲裁规则；
- 抽样脚本/JSON 明细。
