# Skill 开发指南 v2（从 0 到新维度）

> **版本**：2.0
> **日期**：2026-12-17
> **状态**：H4 WP-4.2 交付物
> **定位**：外部可复现的新维度/Skill 开发流程。
> **历史版本**：[基于 OPENCODE 的架构质量评估 SKILL 开发指南 v1.4](../基于OPENCODE的架构质量评估SKILL开发指南.md)（保留为完整背景与评审记录）。

## 0. 先选路径

| 目标 | 推荐路径 | 入口 |
|------|----------|------|
| 快速验证新维度/规则，第三方扩展 | **插件** | `arch_quality.plugin_sdk` + `examples/plugins/demo_plugin.py` |
| 进入标准发布包 / CI 门禁 | **正式引擎** | `arch_metrics_xxx.py` + `engine_cli.py` + 四件套 |
| 只做一次性检查 | 临时脚本/插件 | 插件 SDK，不进入标准 |

本文覆盖**完整路径**；快速路径见 [03-插件SDK指南.md](03-插件SDK指南.md)。

## 1. 交付物清单

一个新维度进入标准体系，至少需要：

| 交付物 | 路径约定 | 说明 |
|--------|----------|------|
| Skill | `src/arch_quality/skills/<name>.md` | 权重、维度算法、规则、阈值、豁免 |
| 引擎 | `src/arch_quality/arch_metrics_<name>.py` | 可执行静态分析 |
| 指南 | `docs/zh/<领域>/<name>评估指南.md` | 外部标准定义 |
| 设计依据 | `docs/zh/<领域>/...设计依据.md` | 方法论、边界、决策 |
| 验证案例集 | `docs/zh/<领域>/...验证案例集.md` | 阳性/阴性样本 |
| 测试 | `tests/test_<name>*.py` | 单测 + 集成/回归/变异/harness |
| 注册 | `meta_model_registry.json` + `commands_meta.py` | 维度/规则/UI 入口 |
| 报告 | `engine_cli.py` 统一渲染 | md/json/sarif + 中文维度名 |

## 2. 从 0 到新维度：10 步

### 第 1 步：定义维度与边界

- 维度 id（如 `dim.custom`）、中文名、权重；
- 明确**不测什么**（与已有 12 维的边界裁决）；
- 权重合计必须 100%（或明确是增强引擎的独立权重）。

### 第 2 步：定义规则

- 规则前缀 + 3 位编号（如 `CUS-001`），全项目唯一；
- 每条规则写清：触发条件、`severity`、`output_level`、`weight`、`candidate/confirmed`、豁免；
- 规则数量建议 12 条，与现有标准一致；至少覆盖正反例边界。

### 第 3 步：写 Skill 文件

```markdown
# <维度名>评估 Skill

## 权重分配
| 维度 | 权重 |
|------|-----:|
| ... | 30% |
| ... | 25% |

## 评分算法
score = max(0, 100 - penalty)

## 规则清单
| 规则 | 名称 | 严重度 | output_level |
|------|------|:-----:|:-----------:|
| CUS-001 | ... | MEDIUM | WARNING |
```

要求：

- 权重表可被 `load_weights_from_skill()` 解析，合计 100%；
- 算法与规则描述可被工具实现一一对应；
- 豁免注解必须写清作用范围与降级行为。

### 第 4 步：实现引擎

使用 `engine_cli.py` 统一 CLI 语义（`--scan`、`--full`、`--*-only`、`--md/--json/--sarif`）：

```python
from arch_quality.engine_cli import load_or_compute, parse_formats, emit_reports

SKILL_PATH = ".../skills/<name>.md"

def main():
    parser = build_arg_parser()  # root + --full --scan --<x>-only --md --json --sarif
    args = parser.parse_args()
    fmts = parse_formats(args)

    def compute():
        metrics = MyMetrics(args.root)
        if args.x_only:
            return {"x_violations": metrics.check_x_rules()}
        return metrics.all_metrics()

    tag = "my-x" if args.x_only else "my-full"
    result = load_or_compute(args.root, tag, compute, scan=args.scan,
                             extra_paths=[SKILL_PATH])
    emit_reports(result, args.root, fmts, "my-metrics", "<维度名>评估报告")
    return 0
```

约定：

- `all_metrics()` 返回 `overall`、`dimensions`、`dim_names`、`*_violations`、`version_info`、`weights_source`；
- `dim_names` 必须是**英文 key → 中文名**，否则 Markdown 会显示英文 key；
- 不在代码里硬编码权重；从 Skill 文件解析；
- 非适用项目返回 `overall: None`（N/A），不要给 0 分。

### 第 5 步：注册到控制面板

在 `src/arch_quality/ui/commands_meta.py` 添加命令：

- `entry` / `module` / `label` / `description`；
- 参数：`root`、`full`（默认 True）、`scan`、`<x>_only`、`md/json/sarif`（默认 True）；
- `mutex: [["full", "<x>_only"]]`；
- `server.py` 的格式全不选校验自动覆盖（命令 id 不在列表时需加入）；
- `index.html` 的前端全不选校验列表同步。

### 第 6 步：测试矩阵

| 层级 | 内容 | 最低要求 |
|------|------|----------|
| 单元测试 | 规则检测、评分公式、阈值、豁免 | 每条规则至少正/反例 |
| 边界测试 | 空项目/非适用/单语言/无 Git | 不崩溃、N/A 正确 |
| 集成测试 | 报告生成、findings、SARIF | 结构完整 |
| CLI 测试 | `--scan` 缓存、`--*-only`、`--md/json/sarif` | 文件与标记正确 |
| 回归测试 | 固定快照/基线 | 分数稳定 |
| Mutation | 种子缺陷能检出 | 至少覆盖核心规则 |

### 第 7 步：报告与显示

- Markdown：`engine_cli.render_markdown()` 会自动渲染维度、明细、违规、文件统计；
- SARIF：`engine_cli.emit_reports()` 调用 `build_sarif(result)`；
- 中文维度名：在结果里提供 `dim_names`，并在 `engine_cli.DIMENSION_LABELS` 注册；
- 违规表：`<x>_violations` 字段自动识别；规则的 `detail` 应可读。

### 第 8 步：写标准文档

- 指南：定义、边界、维度、规则、评分、豁免、启用条件；
- 设计依据：为什么这样划分、与已有维度的边界裁决；
- 验证案例集：每条规则至少一个阳性/阴性样本；
- 在 `meta_model_registry.json` 注册维度与规则（如需进入标准发布包）。

### 第 9 步：发布与门禁

```powershell
python scripts/validate_standard_release.py --strict
python -m pytest tests/ -q
```

- CI gate 使用严格模式；
- 更新 `RELEASE_MANIFEST.json`（若进入标准发布包）；
- 更新 CHANGELOG 与版本号。

### 第 10 步：复现验证

在新目录/新环境执行：

```powershell
python -m arch_quality.<module> <项目路径> --scan --md --json --sarif
```

记录：命令、版本、样本、结果；确认 JSON/MD/SARIF 与预期一致。

## 3. 最小结果 Schema

```json
{
  "overall": 72.5,
  "dimensions": {
    "dim_custom": {"score": 72.5, "detail": {"triggered": ["CUS-001"], "penalty": 27.5}}
  },
  "dim_names": {"dim_custom": "自定义维度"},
  "x_violations": [
    {"rule": "CUS-001", "name": "...", "severity": "MEDIUM",
     "output_level": "WARNING", "count": 1, "detail": "..."}
  ],
  "version_info": {"guide_version": "1.0", "skill_version": "1.0"},
  "scan": {"mode": "incremental", "cache_hit": false, "fingerprint": "..."}
}
```

## 4. 常见坑

| 坑 | 表现 | 修正 |
|----|------|------|
| `dim_names` 映射写反 | Markdown 显示英文 key | 用 `{english_key: 中文名}` |
| 权重硬编码 | 改 Skill 不生效 | 从 Skill 解析并校验合计 100% |
| 全不选格式 | 输出不确定 | 保持“默认三格式、全不选拦截” |
| 缓存键漏参数 | 结果串用 | 把影响结果的参数放入 `extra`/tag |
| 候选当确认 | gate 误阻断 | candidate/confirmed 分离 |
| 非适用给 0 分 | 总分被拉低 | 返回 `overall: None` / N/A |
| 只写文档不测试 | 规则漂移 | 单测 + CLI + 回归 + 变异 |

## 5. 验收检查清单

- [ ] Skill 权重合计 100%，可被 `load_weights_from_skill()` 解析
- [ ] 所有规则 id 唯一、有 severity/output_level/weight/描述
- [ ] 引擎支持 `--scan`、`--full`、`--*-only`、`--md/--json/--sarif`
- [ ] `all_metrics()` 输出 `overall/dimensions/dim_names/*_violations`
- [ ] 非适用项目返回 N/A
- [ ] 单测/集成/CLI/回归通过
- [ ] Markdown/SARIF/JSON 可生成且 SARIF 2.1.0
- [ ] UI 命令元数据与后端校验已注册
- [ ] 四件套文档齐全（指南/设计依据/案例集/Skill）
- [ ] `validate_standard_release.py --strict` 通过（若进入标准包）

## 6. 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0 | 2026-12-17 | H4 WP-4.2：外部可复现版；补齐 engine_cli 统一 CLI、插件快速路径、检查清单与常见坑 |
| 1.4 | 2026-10-16 | 历史版（完整背景与双专家评审记录） |
