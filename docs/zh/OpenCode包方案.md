# OpenCode 包方案（arch-quality-opencode）

> **版本**：v1.0（已确认 D1–D3）
> **日期**：2026-12-09
> **状态**：Phase 1 已启动

## 1. 结论

可以。OpenCode 的 agent / skill 都是文件，引擎是 Python；做一个「安装器包」把 agent + 9 个维度 Skill 装到 OpenCode 配置目录即可。

**推荐形态**：Python 包 `arch-quality-opencode`（依赖 `arch-quality`），提供 `install/status/doctor/uninstall`，而不是先做 npm 插件。

## 2. 形态对比

| 方案 | 做法 | 结论 |
|:--|:--|:--|
| **A（采用）** | Python 安装器 + 模板 | ✅ 与引擎同版本、无 npm 双运行时、跨平台 |
| B | npm 插件 | 后续（需要插件市场时） |
| C | MCP server | 后续（工具型调用） |
| D | 目录包（zip/git） | 不采用（无安装/版本管理） |

## 3. 包结构

```text
packages/arch-quality-opencode/
  pyproject.toml
  README.md
  src/arch_quality_opencode/
    __init__.py
    cli.py
    templates/
      agents/architecture-quality.md
      skills/{standard-quality,multilang-dependency,...}/SKILL.md   # 9 个维度
      plugins/arch-quality-assert.js                                # 可选
  tests/test_cli.py
```

> 模板从 `.opencode/`（gitignore）复制为受控文件，解决“模板不在版本库”的问题。

## 4. 安装位置

| scope | agent | skills |
|:--|:--|:--|
| global（默认） | `~/.config/opencode/agents/architecture-quality.md` | `~/.config/opencode/skills/<name>/SKILL.md` |
| project | `.opencode/agents/…` | `.opencode/skills/…` |

- 默认只打印 OpenCode 配置片段，不擅自改用户配置；
- `--write-config` 仅在项目模式尝试合并 `opencode.json`（JSON；JSONC 则提示手动）；
- 覆盖前备份；`--force` 覆盖且不备份；
- `uninstall` 依据 manifest 只删自己装的文件。

## 5. CLI

```bash
arch-quality-opencode install [--scope global|project] [--dest DIR] [--with-plugin] [--force] [--write-config]
arch-quality-opencode status [--scope ...] [--dest DIR]
arch-quality-opencode doctor [--scope ...] [--dest DIR]
arch-quality-opencode uninstall [--scope ...] [--dest DIR]
```

## 6. 版本与安全

- 包版本与 `arch-quality` 同号（1.0.0）；`status` 显示已装版本；
- `doctor` 检查 Python、`arch_quality`、CLI、模板、目标目录可写；
- manifest：`.arch-quality-opencode-manifest.json`。

## 7. 测试与 CI

- 安装/状态/卸载/插件/备份/doctor 测试（5 项）；
- CI job `opencode-package`：安装引擎 + 子包 → 测试 → 构建子包 wheel。

## 8. 可选后续

- **Phase 2**：`arch-quality-mcp`（MCP server，暴露 assess/sarif/list_rules）。
- **Phase 3**：npm 插件 `@arch-quality/opencode-plugin`。

## 9. 决策记录

| # | 决策 | 结论 |
|:-:|:--|:--|
| D1 | 独立包 vs 主包 extra | ✅ 独立 `arch-quality-opencode` |
| D2 | 默认 scope | ✅ global；项目用 `--scope project` |
| D3 | 是否自动改配置 | ✅ 默认只打印片段；`--write-config` 可选 |
| D4 | 是否带插件 | ✅ 可选 `--with-plugin` |

## 版本历史

| 版本 | 日期 | 变更 |
|:-----|:-----|:-----|
| v1.0 | 2026-12-09 | 首版：确认 D1–D4；Phase 1 包骨架 + 安装器 + 模板 + 测试 |