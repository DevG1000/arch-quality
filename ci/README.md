# CI 接入（ARCHQ-2027.1.1）

> 适用对象：使用发布包评估自己项目的团队与 CI 管理员
> 工具版本：`arch-quality 1.0.0`
> 边界：本目录是**对外用户 CI 模板**；`contributor/ci/` 是源码仓库维护者参考，不是安装 wheel 后的通用门禁。

## 1. 安装

在 CI 环境安装发布包中的工具 wheel，并安装配置所需的 PyYAML：

```bash
python -m pip install arch_quality-1.0.0-py3-none-any.whl pyyaml
arch-quality --help
```

如果直接使用源码仓库：`pip install -e ".[config]"`。

## 2. 本地冒烟

以下命令假设当前目录是发布 bundle 根目录（包含 `ci/`、`tool/`、`capabilities/`）：

```bash
arch-quality ci/examples/ci-demo   --config ci/examples/ci-demo/archquality.pass.yml   --json --md --sarif   --report-mode local   --output-dir reports-pass
```

报告写入示例项目目录内：`ci/examples/ci-demo/reports-pass/`：

- `comprehensive-report.md`
- `comprehensive-report.json`
- `comprehensive-report.sarif`

演示失败门禁：

```bash
arch-quality ci/examples/ci-demo   --config ci/examples/ci-demo/archquality.fail.yml   --json --md --sarif   --report-mode local   --output-dir reports-fail
```

演示项目会触发 `NVR-005`（ERROR）且失败配置使用 `level: error`，所以该命令预期返回非零退出码，同时仍生成报告文件。

> Windows PowerShell 用 `$LASTEXITCODE` 查看退出码；Linux/macOS 用 `echo $?`。

## 3. 配置与退出码

`.archquality.yml` 的 `thresholds.fail_on` 控制 CLI 退出码：

```yaml
thresholds:
  fail_on:
    - rule: NVR-005
      max: 0
    - level: error
```

- `rule` + `max`：某规则 findings 数量超过 `max` 时失败；
- `level`（可选 `severity`）：存在指定 level 的 finding 时失败；
- 空列表 `fail_on: []`：只生成报告，不因 findings 返回失败（报告模式）；
- 未显式传 `--config` 时，自动查找项目根目录的 `.archquality.yml`；两者都没有则不启用 `fail_on`。

参考配置：`ci/config/archquality.example.yml`。

> **门禁建议**：真实项目先以报告模式运行，观察结果与误报，再把确定的规则/级别设为阻断；不要把 `candidate` 发现直接当成无条件阻断依据。

## 4. CI 模板

- `ci/templates/github-actions.yml`：GitHub Actions 完整作业；
- `ci/templates/gitlab-ci.yml`：GitLab CI 作业；
- `ci/templates/generic-shell.md`：任意 CI 平台通用命令。

模板使用占位路径 `arch_quality-1.0.0-py3-none-any.whl`，请按流水线下载/构建路径替换。CI 平台需要：

1. checkout 项目；
2. Python 3.10+，安装工具 wheel 与 PyYAML；
3. 运行 `arch-quality`，保留报告目录为 artifact；
4. 若启用门禁，确保非零退出码使作业失败；仅在报告模式使用 `continue-on-error` 或显式容错；
5. GitHub Code Scanning 上传 SARIF 需要 `security-events: write` 权限；私有仓库可用性依平台许可而定。

GitHub Actions 示例要点：

```yaml
- name: Run arch-quality gate
  run: |
    arch-quality . --config .archquality.yml --json --md --sarif --report-mode local --output-dir reports
- name: Upload reports
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: arch-quality-reports
    path: reports/
```

`--output-dir` 相对被评估项目根目录；项目为 `.` 时即仓库根下的 `reports/`。

## 5. 推荐落地策略

1. **报告模式**：先运行，保存 md/json/sarif，不阻断 PR；
2. **观察模式**：对 `candidate`/`confirmed`、KNOWN_HOLES 与误报进行人工复核；
3. **阻断模式**：只对明确的 `rule`/`level` 启用 `fail_on`；
4. **增量/基线**：使用 `--diff`、`--changed-files` 或 `--baseline` 控制新问题；
5. **豁免治理**：使用 `.archquality.yml` 的 `waivers` 与审批记录，不通过删除规则绕过。

## 6. 与维护者 CI 的区别

`contributor/ci/` 中的 `ci_gate_*.bat` 是 `arch-quality` 源码仓库的自检脚本，依赖源码仓库的 `tests/`、`scripts/` 和内部测试数据，不能作为安装 wheel 后的用户 CI 模板直接运行。培训与外部 CI 以本目录和 CLI 为准。
