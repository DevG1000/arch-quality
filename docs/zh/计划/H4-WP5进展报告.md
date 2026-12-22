# H4 WP-5 进展报告（启动）

> **日期**：2026-12-21
> **状态**：WP-5 已启动

## 1. 本轮完成

- 建立 `H4-WP5执行方案.md`；
- 建立 `H4-WP5假阳性研究方案.md`、`H4-WP5一致性与效度研究方案.md`；
- 新增 `scripts/wp5_inventory.py`，生成：
  - `H4-WP5语料覆盖盘点.json`
  - `H4-WP5语料覆盖盘点.md`
- 补齐缺失交叉验证：
  - `scripts/cross_validate_template.py` → 10/12 PASS
  - `scripts/cross_validate_fossil.py` → 7/9 PASS（新增 2 个适用样本；2 个阴性样本排除）
- 现有交叉验证：standard 7/9 PASS、multilang 7/9 PASS、numerical 8/9 WARNING、solver 7/9 WARNING、geometry 8/9 PASS、anti 7/9 PASS、hpc 8/9 PASS、template 10/12 PASS、fossil 7/9 PASS。
- 5.1 样本扩容：新增 `legacy_c_kr_fossil`、`dead_branch_fossil`，fossil 11 样本（9 适用 + 2 阴性）。
- 5.2 WARNING 分析：`scripts/wp5_warning_analysis.py` → `H4-WP5交叉验证WARNING分析.json/.md`；numerical 离群 FEniCSx（46.33），solver 离群 sp_moose（70.5）/sp_openfoam（41.0）；legacy 9/9 严格判定口径与其他引擎 >=7/9 不一致已登记。
- 5.3 假阳性研究启动：`scripts/wp5_fp_sample.py` 生成 90 条抽检样本（核心 52 条，6 个可用引擎；numerical/solver/hpc 无适用快照登记 not_available）；`scripts/wp5_fp_score.py` 输出 `PENDING`（待人工标注）。

## 2. 当前结论

- 参考数据集：9/9 包均满足 ≥9 样本，快照齐全（gaps=0）；
- 交叉验证：9/9 引擎已有报告；
- 待处理 WARNING：
  - numerical 8/9；
  - solver_physics 7/9；
  - fossil 已 7/9 PASS（新增 2 个适用样本）
- FP 研究、一致性、效度报告尚未执行（方案已就绪）。

## 3. 下一步

1. 5.1 fossil 已补 2 个阳性样本（适用 9），继续按需扩容；
2. 5.2 分析 numerical/solver 的 LOOCV 离群项；
3. 5.2 后续：统一 numerical/solver 与其余引擎的 PASS 口径或明确标注 legacy；修复 numerical `method` 5-fold 过时元数据；
4. 5.3 按 `H4-WP5假阳性抽检样本.json` 执行人工标注（TP/FP/UNCERTAIN），运行 `scripts/wp5_fp_score.py`；
5. 5.4 执行一致性抽样；
6. 5.5 输出威胁效度报告。
