# Workshop 4：CI 门禁与流水线（2 小时）

> 版本：1.1（培训包 v1.1）
> 适用对象：评估使用者、架构评估师、CI 管理员
> 前置：完成 Workshop 1 或了解 `arch-quality` 报告基本字段；Python 3.10+
> 材料：发布包内 `ci/` 与 `capabilities/04-培训包/`（无需源码仓库）

## 目标

完成本 workshop 后，学员能够：

1. 用发布包 CLI 在本地生成 Markdown / JSON / SARIF 报告；
2. 通过 `.archquality.yml` 的 `thresholds.fail_on` 配置门禁并解释退出码；
3. 把报告和 SARIF 接入 GitHub Actions / GitLab CI 等流水线；
4. 区分报告模式与阻断模式，避免把 `candidate`/误报直接当作强制失败；
5. 说明 `ci/` 用户模板与 `contributor/ci/` 维护者自检脚本的边界。

## 准备（10 分钟）

在发布 bundle 解压目录（或源码仓库）执行：

```bash
python -m pip install arch_quality-1.0.0-py3-none-any.whl pyyaml
arch-quality --help
```

确认当前目录包含：

```text
ci/examples/ci-demo/
ci/templates/github-actions.yml
ci/templates/gitlab-ci.yml
ci/config/archquality.example.yml
```

> 若已安装全局 CLI，请把命令中的示例项目路径替换为实际绝对/相对路径；`--config` 也需指向存在的配置文件。

## 模块 1：CI 门禁概念（25 分钟）

### 1.1 产物与判定

`arch-quality` 一次综合运行输出：

| 产物 | 用途 |
|---|---|
| `comprehensive-report.md` | 人读报告：总分、维度、关键发现、建议 |
| `comprehensive-report.json` | 机器读：findings、维度、gate、扫描信息 |
| `comprehensive-report.sarif` | SARIF 2.1.0，供代码扫描平台展示 |

### 1.2 findings 与 gate

- `severity`：概念严重度（HIGH / MEDIUM / LOW）；
- `level`：输出级别（error / warning / note）；
- `candidate` / `confirmed`：证据强度/人工确认状态；
- KNOWN_HOLES：已知误报/局限，必须披露；
- `.archquality.yml` 的 `thresholds.fail_on` 决定 CLI 退出码。

**原则**：报告是技术输入，CI 门禁是团队治理决策；不是所有 finding 都应当无条件阻断。

## 模块 2：本地运行与报告（35 分钟）

### 2.1 报告模式（预期退出码 0）

在 bundle 根目录执行：

```bash
arch-quality ci/examples/ci-demo \
  --config ci/examples/ci-demo/archquality.pass.yml \
  --json --md --sarif \
  --report-mode local \
  --output-dir reports-pass
```

检查输出：

```bash
ls ci/examples/ci-demo/reports-pass/
```

Windows PowerShell：

```powershell
$LASTEXITCODE
Get-ChildItem ci/examples/ci-demo/reports-pass
```

应看到：

```text
comprehensive-report.md
comprehensive-report.json
comprehensive-report.sarif
```

打开 JSON，找到：

- `overall_score` / 维度分；
- `findings_summary` 与 `findings`；
- 记录至少 1 条 finding 的 `rule`、`level`、`severity`、文件位置。

### 2.2 说明示例

`ci-demo` 为最小示例，触发数值/模板相关检查，其中包含 `NVR-005`（level=error，未检测到 MMS 验证）。这是演示门禁用的稳定 finding；真实项目应使用自己的规则。

## 模块 3：配置门禁与退出码（25 分钟）

查看 `ci-demo/archquality.fail.yml`：

```yaml
thresholds:
  fail_on:
    - level: error
```

运行失败门禁：

```bash
arch-quality ci/examples/ci-demo \
  --config ci/examples/ci-demo/archquality.fail.yml \
  --json --md --sarif \
  --report-mode local \
  --output-dir reports-fail
```

预期：

- 命令返回**非零退出码**；
- 报告文件仍然生成（便于查看原因和归档）。

PowerShell 检查：

```powershell
echo $LASTEXITCODE
```

Linux/macOS：

```bash
echo $?
```

### 3.1 另一种门禁写法

```yaml
thresholds:
  fail_on:
    - rule: NVR-005
      max: 0
```

解释：

- `level: error`：任意 `error` level finding 触发失败；
- `rule: NVR-005` + `max: 0`：该规则 finding 数量 >0 时失败；
- `fail_on: []`：报告模式，不因 findings 返回失败；
- 可按项目风险叠加多条条件。

### 3.2 从报告模式到阻断模式

建议分三步上线：

1. 先报告模式，收集 2–4 周数据；
2. 人工复核 candidate/confirmed、KNOWN_HOLES 与误报；
3. 只对稳定的规则/level 启用阻断，并配置基线/豁免流程。

## 模块 4：接入 CI 平台（30 分钟）

### 4.1 GitHub Actions

打开 `ci/templates/github-actions.yml`：

- checkout；
- setup-python；
- `pip install arch_quality-1.0.0-py3-none-any.whl pyyaml`；
- 运行 `arch-quality . --config .archquality.yml --json --md --sarif --report-mode local --output-dir reports`；
- `actions/upload-artifact@v4` 归档 `reports/`；
- `github/codeql-action/upload-sarif@v3` 上传 `reports/comprehensive-report.sarif`（需要权限/平台支持）。

练习：

1. 复制模板为 `.github/workflows/arch-quality.yml`；
2. 在真实项目根目录提供 `.archquality.yml`（可从 `ci/config/archquality.example.yml` 开始）；
3. 检查 job 的退出码是否会使 PR 失败；仅报告模式可临时 `continue-on-error`；
4. 注意：`--output-dir reports` 是相对**被评估项目根目录**。

### 4.2 GitLab CI

打开 `ci/templates/gitlab-ci.yml`，把 job 合并到 `.gitlab-ci.yml`：

- `script` 中运行 CLI；
- `artifacts.paths: [reports/]` 归档报告；
- 门禁模式默认由 CLI 非零退出使 job 失败；报告模式设置 `allow_failure: true`。

### 4.3 其他平台

按 `ci/templates/generic-shell.md` 的三步：

```bash
pip install arch_quality-1.0.0-py3-none-any.whl pyyaml
arch-quality . --config .archquality.yml --json --md --sarif --report-mode local --output-dir reports
```

上传/归档 `reports/`，并让非零退出码按团队策略生效。

## 模块 5：排错与边界（15 分钟）

| 现象 | 处理 |
|---|---|
| `配置需要 PyYAML` | `pip install pyyaml` 或使用 `pip install -e ".[config]"` |
| 找不到 `--config` | 检查路径相对当前工作目录；bundle 根目录下使用 `ci/examples/...` |
| 找不到报告 | 报告在**项目根目录**的 `--output-dir` 下，不是当前 cwd 下 |
| 报告模式也退出非零 | 构建/参数错误，不是门禁；查看 stderr |
| 误报导致阻断 | 先报告模式，调整 `fail_on`/baseline/waiver，不要直接关闭规则 |
| SARIF 上传失败 | 检查 GitHub 权限、仓库 Code Scanning 可用性和路径 |

### 5.1 与维护者脚本的边界

- `ci/`：面向发布包用户，使用 wheel + CLI + 配置；
- `contributor/ci/ci_gate_*.bat`：源码仓库自检脚本，依赖 `tests/`、`scripts/`，**不能**从发布 bundle 直接执行；
- 培训与外部 CI 不要拿维护者 `.bat` 当作通用模板。

## 验收任务

提交以下材料（可合并为一份 1–2 页实验记录）：

1. 报告模式命令与退出码 0 的证据；
2. 失败门禁命令与退出码非零的证据；
3. 生成的 `comprehensive-report.md/json/sarif`（至少列出三个文件）；
4. 一份 CI 模板（GitHub Actions 或 GitLab CI）及关键字段说明；
5. 一段说明：为什么不能把 candidate/误报直接设为强制阻断，以及你会如何分阶段上线门禁。

## 评分参考

| 项目 | 分值 |
|---|---:|
| 两种模式运行正确、报告生成 | 30 |
| `fail_on` 配置与退出码解释正确 | 25 |
| CI 模板可落地（安装、运行、归档、门禁） | 25 |
| 风险边界与上线策略说明 | 20 |
