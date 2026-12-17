# Workshop 1：快速入门（2 小时）

## 目标

- 能运行标准/多语言/综合评估；
- 能读懂 Markdown 报告与 JSON 关键字段；
- 能用 Web 操作面板运行并预览 Markdown/JSON/SARIF；
- 能解释 `candidate`/`confirmed` 与 `gate_status`。

## 准备

```powershell
cd arch-quality
pip install -e ".[ui,config]"
python -m pytest tests/test_ui.py tests/test_ui_security.py -q
```

准备一个练习项目（或使用 `tests/mutation/projects/` 下已有项目）。

## 步骤 1：运行标准评估（15 分钟）

```powershell
python -m arch_quality.arch_metrics_standard <项目路径>
```

观察输出：

- `Scan mode: incremental (cache_hit=False/True)`；
- `Markdown report: .../standard-metrics.md`；
- `JSON report: .../standard-metrics.json`；
- `SARIF report: .../standard-metrics.sarif`。

再次运行，观察 `cache_hit=True`；再加 `--scan` 强制全量。

## 步骤 2：读报告（25 分钟）

打开 `standard-metrics.md`，回答：

1. 总体分是多少？四个维度各多少？
2. `关键明细`/子项里哪些是扣分项？
3. SAR 违规表里有哪些 `HIGH/MEDIUM/LOW`？
4. 文件统计中主要语言是什么？

## 步骤 3：读 JSON（15 分钟）

```powershell
python -c "import json; d=json.load(open(r'<路径>/standard-metrics.json', encoding='utf-8-sig')); print(list(d.keys()))"
```

找到：`overall`、`structural`、`design`、`documentation`、`evolution`、`sar_conditions`/`sar_violations`、`scan`。

## 步骤 4：Web 操作面板（25 分钟）

```powershell
arch-quality-ui --no-browser --port 8765
```

练习：

- 选择“综合评估报告”，确认默认勾选 Markdown/JSON/SARIF；
- 选择项目根目录，运行；
- 在“报告预览”切换 Markdown / JSON / SARIF；
- 观察 `--profile` 9 个选项的 5×2 布局；
- 尝试取消全部格式，确认被拦截。

## 步骤 5：SARIF 与 gate（20 分钟）

打开 `.sarif` 文件，检查：

- `version: "2.1.0"`；
- `runs[0].tool.driver.name`；
- `runs[0].results[*].ruleId` / `level` / `location`。

思考：`candidate=true` 与 `confirmed=true` 在 gate 中有什么区别？

## 练习与验收

- 提交一份 1 页报告解读（总分、3 个主要问题、2 条建议）；
- 能独立解释 `--scan`、`--md/--json/--sarif`、`cache_hit` 的含义。
