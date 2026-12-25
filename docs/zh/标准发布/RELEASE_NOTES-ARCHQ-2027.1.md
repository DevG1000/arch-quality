# ARCHQ-2027.1 发布说明（Release Notes）

> **发布日期**：2026-12-24
> **发布状态**：released
> **发布号**：`ARCHQ-2027.1`；标准版本：1.0；registry schema：1.5
> **工具版本**：`arch-quality 1.0.0`（MIT）

## 1. 发布范围

本发布是 **事实标准 / 技术报告 + 测量规程白皮书 + 可安装评估工具**，不构成 ISO/IEC、团体标准或任何认证声明。

- 9 个评估引擎
- 12 个顶层维度
- 108 条规则
- 9 引擎四件套（指南 / 设计依据 / 案例集 / Skill）
- 参考数据集与回归快照
- Python 工具包、插件 SDK、OpenCode 集成包
- 验证证据与威胁效度报告

## 2. 主要交付物

### 标准内容
- `docs/zh/标准发布/00-定位与范围.md` ~ `05-测量规程白皮书.md`、附录 A
- `RELEASE_MANIFEST.json`（status=released，日期 2026-12-24）
- `reference_dataset.json`
- 9 引擎四件套与 `meta_model_registry.json` v1.5

### 工具包
- `arch_quality-1.0.0-py3-none-any.whl`
- `arch_quality-1.0.0.tar.gz`
- OpenCode 包：`arch_quality_opencode-1.0.0-py3-none-any.whl`
- CLI、SARIF 2.1.0、`.archquality.yml`、豁免审批、插件 SDK、Web 面板

### 能力输出与培训
完整发布 bundle 的 `capabilities/` 目录包含 H4 WP-4 能力输出（`docs/zh/能力输出/`）：
- 培训包：培训师指南、3 个 workshop、认证/考核材料；
- Skill 开发指南 v2；
- 插件 SDK 指南与 demo 说明；
- 架构质量智能体指南；
- 用户提示词库（9 维度提示词 + 综合/插件/通用模板）；
- 社区治理文档（README、CONTRIBUTING、CoC、GOVERNANCE）。

> 标准发布包 `dist/ARCHQ-2027.1/` 仍保持“标准/测量规程”范围；完整发布 bundle/zip 才包含 `capabilities/`。

### 验证证据
- `validate_standard_release.py --strict`：PASS（0 error / 0 warning，9 packages）
- 规则覆盖矩阵：108/108
- WP-5.3 v2 fresh sample：核心 `TP=24 / FP=2`，FP **7.69%**（Wilson 95% CI 2.14%–24.14%），残 2 条 TPL-006 FP 登记 KNOWN_HOLE
- WP-5.4 评分一致性：扩样 60/60；12/12 维度 PASS；Spearman 0.872–1.0、±10 一致率 100%、ICC 0.881–0.993
- WP-5.5 威胁效度报告：11 项 KNOWN_HOLES
- `build_package.py --smoke`：主包 CLI/综合报告/插件 SDK 与 OpenCode 安装/卸载冒烟通过

## 3. 修复与变更（H4 周期）

- 统一 findings 模型与 SARIF 2.1.0、增量扫描、豁免审批、配置与 CI 模板；
- 修复 MPR-008 模块映射全通用目录回退问题与 1-2 循环输出级别；
- 修复 TPL-006 重复计数、非类型参数误判、小写模板使用漏检、vendored 目录过滤；
- 修复 NVR-003、TPL-010、MLR-003/004/008 的系统性误报；
- 同步 template/solver 回归快照与 `reference_dataset.json` expected。

## 4. 已知限制与 KNOWN_HOLES

- TPL-006 仍残余 2 条核心 FP（BRL-CAD 16/155、FreeCAD 34/175）；
- FP 样本量仍小（2/26），CI 上限 24.14% > 10%；
- WP-5.4 一致性评分为 Guo 确认 AI 建议分（AI 锚定/非盲），独立盲评待补；
- 静态规则近似（NVR-003/MPR-008/MLR-003 等仍需 AST/动态确认）；
- 外部采用度指标仍 pending_external_survey；
- 完整清单见 `docs/zh/计划/H4-WP5威胁效度报告.md`。

## 5. 安装与使用

```powershell
pip install arch_quality-1.0.0-py3-none-any.whl
arch-quality --help
arch-quality D:\path\to\project --md --json --sarif
```

OpenCode 集成：

```powershell
pip install arch_quality_opencode-1.0.0-py3-none-any.whl
arch-quality-opencode install
arch-quality-opencode doctor
```

## 6. 验证与兼容性

- Python：>=3.10（开发验证 3.14）
- 入口：`arch-quality`、`arch-quality-standard`、`arch-quality-multilang`、`arch-quality-template`、`arch-quality-fossil`、`arch-quality-ui`、`arch-quality-plugin`
- 标准发布包：`dist/ARCHQ-2027.1/`
- 校验：`python scripts/validate_standard_release.py --strict`
