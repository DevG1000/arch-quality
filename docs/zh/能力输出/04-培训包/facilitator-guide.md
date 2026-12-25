# 培训讲师指南

> 版本：1.1（2026-12-25，含 Workshop 4 CI 门禁与流水线）

## 时间安排（核心 4 小时 + CI 扩展 2 小时）

| 时间 | 内容 | 形式 |
|------|------|------|
| 0:00–0:15 | 背景：12 维/9 引擎/证据模型 | 讲授 |
| 0:15–1:00 | Workshop 1：运行标准评估 | 实操 |
| 1:00–1:45 | 报告解读 + Web 面板 + SARIF | 实操/讨论 |
| 1:45–2:00 | 休息 | — |
| 2:00–2:30 | 插件 SDK 架构与 demo | 讲授/演示 |
| 2:30–3:30 | Workshop 2：新增规则 + 测试 | 实操 |
| 3:30–4:00 | 展示、评审、认证说明 | 讨论 |
| — | **扩展：Workshop 4（2 小时）** | 实操 |
| 0:00–0:25 | CI 门禁原理、findings/fail_on/退出码 | 讲授 |
| 0:25–1:00 | 本地报告模式 + 失败门禁实验 | 实操 |
| 1:00–1:30 | GitHub Actions/GitLab CI/SARIF 上传 | 实操 |
| 1:30–2:00 | 排错、边界、验收与讨论 | 讨论 |

## 材料清单

- 可运行环境（Python 3.10+、`pip install -e ".[ui,config]"` 或发布包 wheel + `pyyaml`）；
- 示例项目：发布包 `ci/examples/ci-demo/`（CI 课程优先）；源码开发可用 `tests/mutation/projects/` 或自带 Git 项目；
- 文档：`02-Skill开发指南-v2.md`、`03-插件SDK指南.md`；
- CI 材料：`ci/README.md`、`ci/config/archquality.example.yml`、`ci/templates/github-actions.yml`、`ci/templates/gitlab-ci.yml`、`ci/examples/ci-demo/`；
- 报告样例：md/json/sarif 各一份。

## 评分建议（Workshop）

| 维度 | 权重 | 说明 |
|------|-----:|------|
| 运行正确性 | 30% | 命令/输出文件/格式正确 |
| 报告解读 | 30% | 总分/维度/关键发现/局限 |
| 扩展实现 | 25% | 插件规则/测试/校验 |
| 表达与边界 | 15% | 能说明 candidate/confirmed、gate、不构成认证 |

Workshop 4 单独评分（100 分）：两种模式运行与报告 30、`fail_on` 与退出码 25、CI 模板落地 25、风险边界与上线策略 20。

## 常见问题

- 没有 UI 依赖：`pip install -e ".[ui]"` 或跳过 Web 步骤；
- 没有 Git：`--scan` 仍可运行，缓存指纹基于文件系统；
- 插件未发现：检查 `PLUGIN` 导出、`--plugin-dir` 路径、文件名是否以 `_` 开头；
- SARIF 为空：检查规则 detector 是否返回 findings；
- CI 配置报 PyYAML 缺失：`pip install pyyaml`；
- `--config` 找不到文件：注意路径相对当前工作目录；报告 `--output-dir` 相对被评估项目根目录；
- 失败门禁没有阻断：检查 `.archquality.yml` 的 `thresholds.fail_on`、finding 的 rule/level 与命令退出码；
- 维护者 `contributor/ci/ci_gate_*.bat` 无法运行：它们依赖源码仓库 `tests/`/`scripts/`，不是对外 CI 模板。
