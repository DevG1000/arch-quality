# CHANGELOG — ARCHQ 标准发布

> 发布号：ARCHQ-2027.1
> 维护：arch-quality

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
