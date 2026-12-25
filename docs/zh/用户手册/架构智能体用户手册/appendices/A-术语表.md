# 附录 A：术语表

| 术语 | 英文/字段 | 说明 |
|---|---|---|
| 智能体 | Agent | OpenCode 中的 `architecture-quality` 编排与解释层 |
| 技能 | Skill | 智能体可调用的维度评估知识文件 |
| 引擎 | Engine | 实现一组维度/规则的评估模块 |
| 维度 | Dimension | 架构质量评估方面（如结构、设计、数值精度） |
| 规则 | Rule | 可机检的架构反模式/缺陷编号（如 SAR-011） |
| finding | findings | 一条评估发现（规则、消息、文件、级别等） |
| severity | severity | 概念严重度：HIGH / MEDIUM / LOW |
| level | level | 输出级别：error / warning / note（小写） |
| output_level | output_level | 报告中输出级别字段（常见为大写，如 ERROR） |
| candidate | candidate | 候选发现，需要证据/人工复核 |
| confirmed | confirmed | 已确认发现 |
| gate | gate / gate_status | 质量门禁判定或状态；不是认证 |
| fail_on | thresholds.fail_on | 配置的 CI 失败条件 |
| SARIF | SARIF 2.1.0 | 静态分析结果交换格式 |
| waiver | waivers | 经审批的豁免记录（原因/负责人/期限） |
| profile | profile | 评估引擎集合/配置选项 |
| report-mode | local / central | 报告存储位置模式 |
| build-dir | --build-dir | SWIG/构建生成文件目录 |
| KNOWN_HOLE | KNOWN_HOLES | 已知误报/局限 |
| Web 面板 | arch-quality-ui | 本地 Web 操作面板 |
| token | --token / ARCHQ_UI_TOKEN | 面板 API 认证 token |
| allow-root | --allow-root | 面板允许访问的根目录 |
| MMS | Method of Manufactured Solutions | 数值求解器验证方法 |

完整标准术语见 [01-术语表](../../../标准发布/01-术语表.md)。
