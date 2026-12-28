# H4 WP-6 发布节奏与 semver 版本策略

> **日期**：2026-12-24
> **归属**：WP-6.2 发布节奏
> **状态**：策略已定义；最终 H4 release 需待正式评审后执行

## 1. 版本对象（三件套 + 工具）

| 对象 | 版本载体 | 规则 |
|---|---|---|
| 标准/标准发布包 | `docs/zh/标准发布/RELEASE_MANIFEST.json` `release`（如 `ARCHQ-2027.1`） | 年度/季度发布线；内容变更走 manifest 版本 |
| 标准/指南/Skill 文档 | 各文档 front-matter/版本行 + `meta_model_registry.json` schema | 规则/指南/Skill 三方一致；strict 校验 |
| 工具包 | `pyproject.toml` `version`（当前 `1.0.0`） | semver：MAJOR 不兼容、MINOR 兼容能力、PATCH 修复 |
| 基线 tag | `h4-baseline-YYYY-MM-DD` / `h4-closeout-YYYY-MM-DD` | 只对可复现冻结基线打 tag |

## 2. 节奏

- **季度评审/发布线**：每季度做一次采用度与一致性复评，必要时发标准/工具版本；
- **PATCH**：规则误报修复、文档勘误、快照同步，保持接口/权重语义不变；
- **MINOR**：新增引擎/维度/规则、插件 API 兼容扩展（新维度需四件套 + 回归）；
- **MAJOR**：权重语义、评分算法、registry schema 不兼容变更；
- 任一方（指南/Skill/工具）版本变化必须同步三方并跑 `consistency_check` / `validate_standard_release` / 回归快照。

## 3. H4 当前状态

- `pyproject.toml`：`1.0.0`；
- `RELEASE_MANIFEST.json`：`ARCHQ-2027.1`，`status=released`（2026-12-24 转正式）；
- 基线 tag：`h4-baseline-2026-12-04`；
- 发布归档：`dist/ARCHQ-2027.1/`（标准包 45 文件）、`dist/ARCHQ-2027.1-complete.zip`（bundle + SHA256，见 `H4发布归档记录.md`）；
- 已发布 GitHub Release：`h4-closeout-2026-12-24.1`（https://github.com/DevG1000/arch-quality/releases/tag/h4-closeout-2026-12-24.1）；
- 后续 patch：`ARCHQ-2027.1.1`（CI 培训与 CI 模板整合；2026-12-25；标准版本仍 1.0；`.1` 资产不可覆盖；tag `h4-closeout-2026-12-25.1`，https://github.com/DevG1000/arch-quality/releases/tag/h4-closeout-2026-12-25.1）；
- 后续 patch：`ARCHQ-2027.1.2`（用户手册 v1.0 + 标准体系元模型 v1.0 草案；2026-12-28；tag `h4-closeout-2026-12-28.1`，https://github.com/DevG1000/arch-quality/releases/tag/h4-closeout-2026-12-28.1）；
- H4 最终收口 release 需在本轮校验 + 正式评审后：
  1. manifest 已转 `released`（2026-12-24）；最终 tag 待打；
  2. 打 `h4-closeout-YYYY-MM-DD` tag；
  3. 归档 wheel/sdist 与参考快照校验结果。

## 4. 发布前检查

- `python scripts/validate_standard_release.py --strict`
- `python scripts/gen_rule_coverage_matrix.py --check`
- 回归测试与关键引擎快照（含 `reference_dataset.json` expected 同步）
- 变更记录与 KNOWN_HOLES 更新
- 正式三方评审签署（见 `H4-WP6季度评审记录-2026Q4.md`）
