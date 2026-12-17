# H4 WP-4 能力输出

> **状态**：WP-4.1–4.7 已完成
> **日期**：2026-12-17
> **定位**：把 arch-quality 的评估能力从“内部工具”输出为可复用、可扩展、可培训的公共能力。

## 交付物

| 编号 | 交付物 | 文件 |
|------|--------|------|
| 4.1 | 方法论白皮书（与 WP-1 共享测量规程正文） | [01-方法论与测量规程白皮书.md](01-方法论与测量规程白皮书.md) |
| 4.2 | Skill 开发指南 v2（从 0 到新维度） | [02-Skill开发指南-v2.md](02-Skill开发指南-v2.md) |
| 4.3 | 插件/扩展 SDK 与 demo | [03-插件SDK指南.md](03-插件SDK指南.md)；`examples/plugins/demo_plugin.py`；`tests/test_plugin_sdk.py` |
| 4.4 | 培训包 / workshop / 认证草案 | [04-培训包/README.md](04-培训包/README.md) |
| 4.5 | 社区治理与发布节奏 | [05-社区治理与发布节奏.md](05-社区治理与发布节奏.md)；根目录 `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`GOVERNANCE.md` |
| 4.6 | 架构质量智能体指南与模板同步 | [06-架构质量智能体指南.md](06-架构质量智能体指南.md)；`packages/arch-quality-opencode/`；`integrations/opencode/architecture-quality.md` |
| 4.7 | 用户提示词库（9 维度 + 综合/插件/通用） | [07-用户提示词库/README.md](07-用户提示词库/README.md) |

## 快速体验

```powershell
# 1. 插件 SDK demo：不需要改核心代码
python -m arch_quality.plugin_sdk --plugin-dir examples/plugins . --md --json --sarif

# 2. 插件 SDK 测试
python -m pytest tests/test_plugin_sdk.py -q

# 3. 标准发布严格校验（WP-1 基线）
python scripts/validate_standard_release.py --strict
```

## 阅读顺序

1. 先读 [01-方法论与测量规程白皮书.md](01-方法论与测量规程白皮书.md) 了解“测量”与“扩展”的边界；
2. 想新增维度/规则：读 [02-Skill开发指南-v2.md](02-Skill开发指南-v2.md)；
3. 想快速做第三方扩展：读 [03-插件SDK指南.md](03-插件SDK指南.md)；
4. 想培训/认证：读 [04-培训包/README.md](04-培训包/README.md)；
5. 想参与社区：读 [CONTRIBUTING.md](../../../CONTRIBUTING.md) 与 [GOVERNANCE.md](../../../GOVERNANCE.md)；
6. 想使用/扩展智能体：读 [06-架构质量智能体指南.md](06-架构质量智能体指南.md)；
7. 想用提示词发起评估：读 [07-用户提示词库/README.md](07-用户提示词库/README.md)。

## 与 H4 其他 WP 的关系

- WP-1：标准发布包（测量规程、参考数据集、映射、四件套）；
- WP-3：产品化（findings、SARIF、配置、CI 模板、豁免、增量、打包、UI）；
- **WP-4：能力输出（本目录）**；
- WP-5：语料与验证规模化（FP 研究、交叉验证、效度）；
- WP-6：治理与运营（季度评审、采用度、H5 Roadmap）。

> 本目录文档与工具是技术能力输出，不构成 ISO/团体标准认证或商业认证。
