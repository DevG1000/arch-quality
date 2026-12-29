# H4 WP-6 外部采用度调查表

> **用途**：采集 KPI6 外部采用项目数 / 集成企业数 / 外部社区贡献者数；
> **状态模板**：按季度发放/回收，结果写入 `H4-WP6采用度数据.json` 后运行 `python scripts/wp6_adoption_metrics.py`。

## 1. 指标定义

| 指标 | 定义 | 目标 |
|---|---|---:|
| 外部采用项目数 | 非维护者项目中实际使用本工具/标准并留有可验证记录（仓库链接、报告/引用） | 3 |
| 集成企业数 | 正式在团队/流程中集成或签署试点的企业/组织 | 1 |
| 外部社区贡献者数 | 维护者之外提交被合并 PR / 有效 issue / 文档贡献的人数 | 3 |

## 2. 调查项（每个采用项目/企业填写一表）

### 2.1 采用项目
- 项目名称：
- 仓库/公开链接：
- 联系人/角色：
- 使用版本（ARCHQ / wheel）：
- 使用方式（CLI / CI / SDK / 标准对标 / 培训）：
- 首次使用日期：
- 可公开引用证据（报告/issue/PR/链接）：
- 是否允许公开致谢：是/否

### 2.2 集成企业/组织
- 组织名称：
- 部门/场景：
- 使用方式（内部标准/CI 门禁/培训/咨询）：
- 验证材料（可脱敏）：
- 是否符合“集成企业”口径：是/否

### 2.3 外部贡献者
- GitHub/GitLab 用户名：
- 贡献类型（PR/issue/文档/测试/示例）：
- 链接：
- 是否已合并/接受：是/否

## 3. 归集与更新

填写汇总：

```json
{
  "external_adopted_projects": {"baseline": 0, "current": 1, "target": 3, "status": "verified", "source": "Q4 问卷"},
  "integrating_enterprises": {"baseline": 0, "current": 0, "target": 1, "status": "pending_external_survey", "source": "Q4 问卷"},
  "community_contributors": {"baseline": 0, "current": 0, "target": 3, "status": "pending_external_survey", "source": "GitHub contributor 统计"}
}
```

保存为 `H4-WP6采用度数据.json` 后复现看板：

```powershell
python scripts/wp6_adoption_metrics.py
```

## 4. 当前公开可观测基线（2026-12-28）

- GitHub Stars：0
- Forks：0
- Watchers：0
- Contributors：仅 `DevG1000`（维护者）；外部贡献者 0
- 外部采用项目/企业：尚未调查，保持 pending，不把 star/fork 当作采用。

> 注意：没有可验证证据时，current 保持 0 且状态保持 pending，不能把 GitHub star 或 fork 当作“已采用项目”。

> 2026Q4 调查记录：`H4-WP6采用度调查记录-2026Q4.md`（本轮可验证外部样本 0，保持 pending）。
