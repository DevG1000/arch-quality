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
  - `scripts/cross_validate_fossil.py` → 5/7 WARNING（7 个适用样本，2 个阴性样本排除）
- 现有交叉验证：standard 7/9 PASS、multilang 7/9 PASS、numerical 8/9 WARNING、solver 7/9 WARNING、geometry 8/9 PASS、anti 7/9 PASS、hpc 8/9 PASS、template 10/12 PASS、fossil 5/7 WARNING。

## 2. 当前结论

- 参考数据集：9/9 包均满足 ≥9 样本，快照齐全（gaps=0）；
- 交叉验证：9/9 引擎已有报告；
- 待处理 WARNING：
  - numerical 8/9；
  - solver_physics 7/9；
  - fossil 5/7（适用样本少，需补样本/校准）；
- FP 研究、一致性、效度报告尚未执行（方案已就绪）。

## 3. 下一步

1. 5.1 对化石/数值/求解器优先补样本，提升 fossil 适用样本至 ≥9；
2. 5.2 分析 numerical/solver/fossil 的 LOOCV 离群项；
3. 5.3 按 `H4-WP5假阳性研究方案.md` 执行 BRL-CAD + FreeCAD 人工抽检；
4. 5.4 执行一致性抽样；
5. 5.5 输出威胁效度报告。
