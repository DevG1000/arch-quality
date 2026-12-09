# H4 WP-3 企业级 CI 门禁产品化执行方案

**版本**：v1.0（已确认）
**日期**：2026-12-08
**阶段**：H4 生态化 · WP-3 产品化（9 周 · 产品层主线）
**主目标**：把「能跑的评估」变成「企业能集成的门禁产品」：可配置、可下钻、可增量、可豁免审批、可打包、多平台。

---

## 一、目标与边界

- 对齐 Roadmap 采用门槛：**假阳性控制 > 单分数不可行动 > 中文化 > 构建产物依赖 > Git 依赖**。
- 不做：新维度/改评分（归其他 WP）；云化多租户（H5）。

## 二、现状与差距

| 能力 | 现状 | 差距 |
|---|---|---|
| CLI | 6 entry + `-m` 模块 | 无 `--format sarif` / `--diff` / `--fail-on` |
| 报告 | JSON + Markdown | violations 为聚合结构，缺结构化 file:line |
| 配置 | profile 走 `arch-quality.yaml` / `[tool.arch-quality]` | 无统一产品配置 |
| CI | 8 个 `ci_gate_*.bat` + GitHub Actions | 无可复用模板、无非阻塞 review |
| 豁免 | 注解 | 无审批流/owner/期限/审计 |
| 增量 | 无 | 无 `--diff`/changed-files/缓存 |
| SARIF | 无 | 需 findings 模型 + SARIF 2.1.0 |
| 打包 | 仅 pyproject | 无 wheel/Docker/standalone |
| UI | Flask 单用户 | 无多项目/趋势集成/鉴权 |

## 三、产品形态

1. CLI 增强：`--format json|md|sarif`、`--config`、`--diff <rev>`、`--changed`、`--fail-on`、`--baseline`。
2. 配置文件 `.archquality.yml`：引擎/权重/忽略/阈值/豁免/输出/增量/基线。
3. SARIF 2.1.0 输出（Code Scanning 兼容）。
4. CI 模板：GitHub composite action + GitLab CI + Jenkins；非阻塞 review + 可选阻塞 gate。
5. 豁免审批流：`waivers.yml` + owner/expiry + 审计。
6. 增量/差异模式：`git diff` + 基线 + 缓存。
7. 打包：wheel + Docker（standalone 可选）。
8. UI 加固：多项目、趋势看板、报告索引、可选 token 鉴权。

## 四、工作分解

| WP | 内容 | 验收 |
|:--|:--|:--|
| WP-3.1 | 统一 findings 模型（engine/rule/level/message/file/line/count/candidate） | 报告含结构化 findings |
| WP-3.2 | 模块级下钻 + SARIF 2.1.0 | SARIF schema 通过、可上传 |
| WP-3.3 | `.archquality.yml` 配置 + 校验 + 优先级 | 加载/校验/兼容旧配置 |
| WP-3.4 | GitHub/GitLab/Jenkins 模板 + 非阻塞 review | ≥3 平台可跑 |
| WP-3.5 | 豁免审批流（owner/期限/审计） | 过期告警、审计报告 |
| WP-3.6 | 增量/差异 + 缓存 | 结果与全量一致 |
| WP-3.7 | wheel + Docker 打包 | 安装/运行冒烟通过 |
| WP-3.8 | UI 多项目 + 趋势 + 可选鉴权 | 多项目看板可用 |

## 五、配置草案（`.archquality.yml`）

```yaml
profile: [standard, multilang, numerical]
engines: { enable: [multilang], disable: [hpc] }
weights: { dim.numerical: 0.12 }
ignore:
  paths: ["third_party/**", "build/**"]
  rules: [SAR-009]
thresholds:
  fail_on:
    - {level: ERROR, severity: HIGH}
waivers: .archquality-waivers.yml
incremental: { enabled: true, diff: origin/main }
output: { format: [sarif, markdown], dir: .archquality-reports }
baseline: .archquality-baseline.json
```

## 六、SARIF 设计

- SARIF 2.1.0：`tool.driver`（name/version/rules）、`results`（ruleId/level/message/locations）、`suppressions`（豁免）、`baselineState`（增量）。
- `output_level` 映射：ERROR→error、WARNING→warning、INFO→note。
- 规则元数据取自 `meta_model_registry.json`。

## 七、排期（9 周）

| 周 | 工作 |
|---|---|
| W1–W2 | WP-3.1 findings + WP-3.2 SARIF |
| W2–W3 | WP-3.3 配置 |
| W4–W5 | WP-3.4 CI 模板 + 非阻塞 review |
| W5–W6 | WP-3.5 豁免审批 |
| W6–W7 | WP-3.6 增量/缓存 |
| W7–W8 | WP-3.7 打包 |
| W8–W9 | WP-3.8 UI + 文档 + 试点 |

## 八、KPI/验收

- 全部引擎产出结构化 findings（或 `file:null`）；SARIF schema 通过。
- `.archquality.yml` 加载/校验/优先级正确；旧配置兼容。
- ≥3 平台 CI 模板；非阻塞 review 可跑；SARIF 可上传。
- 豁免审批生效；增量结果与全量一致。
- wheel/Docker 可安装运行；UI 多项目 + 趋势可用。

## 九、风险

| 风险 | 缓解 |
|---|---|
| 9 引擎 findings 回填量大 | 优先 file:line 引擎；`file:null` 兜底 |
| SARIF 位置/元数据不准 | schema 测试 + registry 规则元数据 |
| 增量跨文件分析失真 | 不适用回退全量 |
| 豁免滥用 | owner/期限/审计 |
| 打包跨平台差异 | wheel 优先 + Docker 统一 |

## 十、决策记录（已确认 2026-12-08）

| # | 决策 | 结论 |
|:-:|:--|:--|
| D-WP3.1 | 配置文件名 | ✅ `.archquality.yml`（兼容旧名） |
| D-WP3.2 | SARIF 范围 | ✅ 先覆盖有 file:line 的引擎，其余 file:null |
| D-WP3.3 | 打包形态 | ✅ wheel + Docker（standalone 可选） |
| D-WP3.4 | CI 默认模式 | ✅ 非阻塞 review 默认，阻塞 gate 可开 |
| D-WP3.5 | UI 鉴权 | ✅ 可选 token（默认关闭） |
| D-WP3.6 | 增量默认 | ✅ 默认关闭，显式启用 |

## 版本历史

| 版本 | 日期 | 变更 |
|:-----|:-----|:-----|
| v1.0 | 2026-12-08 | 首版：确认 D-WP3.1–6；8 工作包 + 配置/SARIF 设计 + 排期 + KPI |