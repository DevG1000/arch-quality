# CHANGELOG — ARCHQ 标准发布

> 发布号：ARCHQ-2027.1.2
> 维护：arch-quality

## [0.6] - 2026-12-28（ARCHQ-2027.1.2 patch）

### Added
- 用户手册 v1.0：`docs/zh/用户手册/架构智能体用户手册/`（含智能体、`arch-quality-ui`、CLI/CI、安全、排障、附录；真实 UI 截图与 SVG 图示）；完整 bundle 的 `capabilities/08-用户手册/`；
- 标准体系元模型 v1.0 草案随包交付：`standards/meta-model/`（草案、使用场景、`meta_model_registry.json`、`standard_meta_model.schema.json`）；
- `RELEASE_MANIFEST.json` 增加 `meta_model` 元数据；标准发布包增加 `meta-model/` 目录；
- 打包/校验：`build_standard_release.py`、`build_complete_bundle.py`、`validate_standard_release.py`、`validate_complete_bundle.py` 支持用户手册与元模型文件。

### Changed
- release 升为 `ARCHQ-2027.1.2`（标准版本仍 1.0；工具版本仍 1.0.0）；
- 已发布 `ARCHQ-2027.1.1` / `.1` 资产不覆盖。

## [0.5] - 2026-12-25（ARCHQ-2027.1.1 patch）

### Added
- `ci/`：对外 CI README、`archquality.example.yml`、GitHub Actions/GitLab CI/通用 shell 模板、`ci-demo` 示例（pass/fail `fail_on`）；
- 培训包 v1.1：`Workshop 4：CI 门禁与流水线`（2 小时），更新培训 README、讲师指南、认证草案；
- `contributor/ci/`：源码仓库 CI 参考（8 个 `ci_gate_*.bat` + `aggregate_runtime_checks.py`），明确标记不可从 bundle 直接运行；
- `scripts/build_complete_bundle.py`、`scripts/validate_complete_bundle.py` 与 CI/bundle 测试。

### Changed
- `RELEASE_MANIFEST.json`：release 升为 `ARCHQ-2027.1.1`（标准版本仍 1.0），发布日期 2026-12-25；
- bundle manifest 增加 `bundle.components.ci` / `contributor_ci` / `training_version=1.1`；
- 文档/笔记明确按 `level: error`（小写）配置 `fail_on`。

### Known
- 已发布 `ARCHQ-2027.1` / `h4-closeout-2026-12-24.1` 资产不覆盖；
- CI 模板中的 wheel 路径为占位路径；
- KPI6 外部采用度与 H5 立项为后续治理/运营项。

## [0.4] - 2026-12-24

### Changed
- `RELEASE_MANIFEST.json`：`status: draft` → `released`，发布日期更新为 2026-12-24；
- 发布元数据与 `reference_dataset.json`（第二轮规则校准后 expected 同步）、回归快照一致。

### Added
- H4 WP-6 发布节奏/版本策略、季度评审记录、采用度基线看板、H4→H5 移交清单。

### Known
- 最终 `h4-closeout-*` tag、外部三方评审签署与外部采用度采集仍待完成。

## [0.3] - 2026-12-21

### Added
- H4 WP-5.1 fossil 阳性参考样本：`legacy_c_kr_fossil`、`dead_branch_fossil`
- `reference_dataset.json` fossil 计数 9 → 11（9 适用 + 2 阴性）

### Changed
- template/fossil LOOCV 纳入参考数据验证：template 10/12 PASS、fossil 7/9 PASS

### Pending
- numerical 8/9、solver 7/9 LOOCV WARNING 分析

## [0.2] - 2026-12-07

### Added
- `04-维度完备性证明与边界裁决-v1.0.md`
- `05-测量规程白皮书.md`

### Changed
- CI gate 切换 `validate_standard_release.py --strict`（0 error / 0 warning）
- 原始设计依据归档：multilang .docx → Markdown；numerical GBK → UTF-8

### Pending
- H5 E2 激活（SEC/CMP/OBS/PRT）
- template / fossil 纳入统一 LOOCV

## [0.1] - 2026-12-07（草案）

### Added
- 标准发布目录 `docs/zh/标准发布/`
- `00-定位与范围.md`：事实标准定位、适用边界、发布号规则、E2 附录、免责
- `01-术语表.md`：体系/评分/12 维/9 规则前缀/19 豁免注解/外部标准
- `02-参考数据集.md` + `reference_dataset.json`：9 引擎包 ≥9 样本（template 12；fossil 含阴性样本）
- `03-ISO25010-CK-SQALE映射-v1.0.md` → v1.1：12 维条款级映射 + 相关标准补充映射 + 覆盖矩阵
- `附录A-相关标准参考.md`：11 类工业软件标准 + 与 ARCHQ 维度对应
- 四件套设计依据补齐：standard / multilang / template / numerical
- `RELEASE_MANIFEST.json`：9 引擎包四件套路径/版本
- `scripts/validate_standard_release.py`：清单/术语/映射/数据集/附录校验
- `scripts/build_standard_release.py`：生成发布包（副本 + sha256）

### Changed
- standard / multilang / template / numerical 的 `design` 从 `embedded-in-guide` 改为独立设计依据

### Pending
- `04-维度完备性证明与边界裁决-v1.0.md`（W1.6）
- `05-测量规程白皮书.md`（W1.7）
- front-matter 全量滚动（`normalize_standard_docs.py --apply`）
- CI `--strict` 切换（W1.6/W1.7 产出 04/05 后）
