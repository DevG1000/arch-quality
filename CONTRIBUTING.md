# 贡献指南（CONTRIBUTING）

感谢你愿意为 arch-quality 做贡献！本文说明如何提交 issue、代码、文档、插件与测试。

> 参与本项目即表示同意遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。

## 1. 快速开始

```powershell
git clone https://github.com/DevG1000/arch-quality.git
cd arch-quality
pip install -e ".[dev,ui,config]"
python -m pytest tests/test_ui.py tests/test_ui_security.py -q
```

> 全量 `pytest tests/` 包含重型回归/真实项目测试，耗时长；日常开发请先跑与改动相关的测试。

## 2. 可以贡献什么

| 类型 | 入口 | 说明 |
|------|------|------|
| Bug 修复 | issue + PR | 附复现步骤、环境、日志 |
| 新规则/维度 | 先读 `docs/zh/能力输出/02-Skill开发指南-v2.md` | 四件套 + 引擎 + 测试 + 文档 |
| 插件 | `docs/zh/能力输出/03-插件SDK指南.md` | 插件 SDK，不改核心即可扩展 |
| 文档/翻译 | `docs/zh/` | 修正过期描述、补示例 |
| 培训/社区 | `docs/zh/能力输出/04-培训包/` | workshop、案例、治理改进 |
| CI/打包 | `.github/`、`scripts/build_package.py` | 保持跨平台可复现 |

## 3. 开发约定

1. **编码**：文件读写使用 `arch_core` 的 `read_text_smart` / `write_text_utf8` / `write_text_safe`；不要对非 UTF-8 文件直接 `open('w')`。
2. **权重**：从 `src/arch_quality/skills/*.md` 解析，禁止在代码中硬编码权重。
3. **单引擎 CLI 契约**（新引擎必须遵守）：
   - `--full`（默认模式）、`--scan`（忽略缓存）、`--<x>-only`（互斥）
   - `--md / --json / --sarif`（默认全开；全不选前端/后端拦截）
   - 使用 `engine_cli.load_or_compute / parse_formats / emit_reports`
4. **结果结构**：`overall / dimensions / dim_names / *_violations / version_info`；`dim_names` 为**英文 key → 中文名**。
5. **候选/确认**：静态启发式默认 `candidate=true`；不要伪造成 `confirmed=true`。
6. **报告**：Markdown 含维度/明细/违规；SARIF 2.1.0 可由 `build_sarif` 生成。
7. **文档**：新维度至少包含指南、设计依据、验证案例集、Skill；更新 CHANGELOG。
8. **测试**：新功能需有单测；涉及报告/CLI 需有集成或 CLI 测试；修 bug 需回归测试。
9. **提交信息**：`feat(wpX): ...` / `fix(...): ...` / `docs(...): ...` / `test(...): ...`，一行摘要 + 可选正文。
10. **不要提交**：密钥、私有项目、未脱敏数据、`*.pptx`/`*.docx` 临时文件、构建缓存。

## 4. Pull Request 流程

1. Fork / 创建分支（如 `feat/xxx`）；
2. 修改 + 测试；
3. 更新文档/CHANGELOG（如需要）；
4. 提交 PR，填写模板；
5. 至少 1 名维护者评审 + CI 通过后合并。

PR 合并要求：

- 相关测试通过；
- 标准发布改动需 `python scripts/validate_standard_release.py --strict` 通过；
- 不破坏既有快照/权重合计 100%；
- 新增插件需通过 `tests/test_plugin_sdk.py` 与文档更新。

## 5. 插件贡献

插件可直接放在 `examples/plugins/` 或独立仓库：

```powershell
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins --list
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif
python -m pytest tests/test_plugin_sdk.py -q
```

插件需导出一个 `PLUGIN` 或 `get_plugin()`，规则 id 唯一，并说明限制/误报风险。

## 6. 报告问题

- 使用 `.github/ISSUE_TEMPLATE/` 模板；
- 附：项目类型/规模、命令、工具版本、报告片段（脱敏）、期望/实际；
- 安全问题请私下联系维护者，不要公开细节。

## 7. 发布

参见 [GOVERNANCE.md](GOVERNANCE.md) 与 [05-社区治理与发布节奏.md](docs/zh/能力输出/05-社区治理与发布节奏.md)。
