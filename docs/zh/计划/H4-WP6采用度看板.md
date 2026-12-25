# H4 WP-6 采用度基线看板

> 生成日期：2026-12-25
> 状态：baseline_collected_external_survey_pending
> 数据源：本地 Git 仓库 + `H4-WP6采用度数据.json`（如填写）+ 发布清单

## 1. 外部采用指标（基线 → 目标）

| 指标 | baseline | current | target | 状态 | 采集来源 |
|---|---:|---:|---:|---|---|
| 外部采用项目数 | 0 | 0 | 3 | pending_external_survey | GitHub/GitLab 引用 + 用户登记/季度问卷（当前未采集外部样本） |
| 集成企业数 | 0 | 0 | 1 | pending_external_survey | 企业采用登记/合同或公开案例（当前未采集） |
| 社区贡献者数（外部） | 0 | 0 | 3 | pending_external_survey | 排除维护者后的外部 PR/issue/代码贡献者（当前仅本地 git 维护者 1 人，外部未采集） |

## 2. GitHub 可观测信号

- 仓库：DevG1000/arch-quality (https://github.com/DevG1000/arch-quality)
- Stars：0；Forks：0；Watchers：0；Open issues：0
- Contributors：DevG1000；外部贡献者：0
- 采集时间：2026-12-25T13:22:41

> Star/Forks 不等于采用；外部采用项目/企业仍需调查登记。

## 3. 仓库侧客观基线

- Git 提交数：157
- Git 作者数（本地维护者）：1
- 本地贡献者：DevG1000 <wenxiaoguo@hotmail.com>
- Tags：h4-baseline-2026-12-04, h4-closeout-2026-12-24, h4-closeout-2026-12-24.1
- 最新提交时间：2026-12-25T13:18:12+08:00
- 发布清单：ARCHQ-2027.1 / status=released

## 4. 口径与限制

- 本看板不做外部指标推断；0 表示尚未采集/未验证，不代表真实为 0 或为负。
- Git contributors 为本地仓库作者计数（当前是维护者），不能当作外部社区贡献者。
- GitHub star/fork 是可观测信号，不等于外部采用项目；采用项目/企业仍需季度问卷/登记。
- RELEASE_MANIFEST 已转 released；已发布 GitHub Release tag h4-closeout-2026-12-24.1；外部三方评审/采用度采集待补。

## 5. 复现

```powershell
python scripts/wp6_adoption_metrics.py
```
