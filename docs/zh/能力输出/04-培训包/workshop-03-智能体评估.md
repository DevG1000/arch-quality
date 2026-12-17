# Workshop 3：智能体评估（可选，1.5–2 小时）

## 目标

- 安装并启动 `architecture-quality` 智能体；
- 让智能体选择正确命令、读取报告、给出有证据的建议；
- 理解智能体与引擎/插件/标准/门禁的边界；
- 了解 harness 如何验证智能体行为。

## 准备

```powershell
pip install -e ".[ui,config]"
pip install -e packages/arch-quality-opencode
arch-quality-opencode install --scope project --with-plugin
arch-quality-opencode status --scope project
```

阅读：[06-架构质量智能体指南.md](../06-架构质量智能体指南.md)、[07-用户提示词库/README.md](../07-用户提示词库/README.md)。

## 步骤 1：启动与配置（20 分钟）

- 按安装器提示把 agent 片段加入 `opencode.json` / `opencode.jsonc`；
- 确认 agent `architecture-quality` 为 primary；
- 浏览器/终端启动 OpenCode，选择 `architecture-quality`。

## 步骤 2：让智能体评估（35 分钟）

提示示例：

```text
请对 D:\project 做架构质量评估：
1) 先运行综合报告（md/json/sarif）；
2) 汇报总分、维度分、主要违规与证据；
3) 区分 candidate 与 confirmed，不要篡改分数。
```

观察：

- 智能体是否调用 `arch-quality` / `python -m arch_quality`；
- 是否读取报告并引用规则/文件；
- 是否区分 candidate/confirmed 与 gate。

## 步骤 3：单引擎 + 插件（25 分钟）

```text
先跑标准评估，再跑多语言评估；最后运行插件 SDK demo 并解释插件结果是否进入综合评分。
```

检查：

- 单引擎是否使用 `--scan`/`--md/--json/--sarif`；
- 插件结果是否被说明为独立报告、不自动进入综合 gate。

## 步骤 4：Harness 与边界（20 分钟）

```powershell
python scripts/run_agent_harness.py
```

讨论：

- 哪些行为必须由断言/harness 验证，而不是 LLM 自证？
- 智能体能否修改代码/权重/报告？（应不能）
- 标准发布为什么保持 agent-agnostic？

## 验收

- 完成一次智能体评估并提交 5 条有证据的发现；
- 能说明智能体/标准/引擎/插件/门禁五者关系；
- 知道模板多副本同步与 harness 验证方式。
