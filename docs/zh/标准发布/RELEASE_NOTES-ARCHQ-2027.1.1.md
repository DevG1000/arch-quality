# ARCHQ-2027.1.1 发布说明（Release Notes）

> **发布日期**：2026-12-25
> **发布状态**：released（patch，不覆盖 ARCHQ-2027.1）
> **发布号**：`ARCHQ-2027.1.1`；标准版本：`1.0`（标准正文/规则/权重不变）；工具版本：`arch-quality 1.0.0`
> **前序发布**：`ARCHQ-2027.1`

## 1. 发布范围

本 patch 只增补 **CI 接入内容与培训内容**，不改变 12 维 / 9 引擎 / 108 规则、评分算法或标准正文：

- 对外用户 CI 资产：配置样例、GitHub Actions / GitLab CI / 通用 shell 模板、`ci-demo` 最小示例；
- 培训包 v1.1：新增 `Workshop 4：CI 门禁与流水线`（2 小时），更新 README / facilitator guide / 认证草案；
- 维护者 CI 参考：`contributor/ci/`（源码仓库 `ci_gate_*.bat` 与 `aggregate_runtime_checks.py`，标明不可从 bundle 直接运行）；
- 可重复构建/校验：`build_complete_bundle.py`、`validate_complete_bundle.py` 与 CI/bundle 测试。

## 2. 发布包内容变化

完整 bundle（`ARCHQ-2027.1.1-bundle/`）：

```text
ci/                           # 对外 CI：README、config、templates、examples/ci-demo
contributor/ci/               # 维护者 CI 参考（仅源码仓库使用）
capabilities/04-培训包/       # 含 workshop-04-CI门禁与流水线.md 等
tool/                         # 主 wheel、sdist、OpenCode wheel
standards/                    # 标准发布包
validation/                   # 证据与校验输出
governance/                   # 治理文件
RELEASE_MANIFEST.json         # 含 bundle.components/training_version
SHA256SUMS.txt
```

CI 模板与培训的边界：

- 用户 CI 通过 `arch-quality` CLI、`.archquality.yml`、`thresholds.fail_on`、`--sarif` 落地；
- `level` 匹配小写 `error` / `warning` / `note`（例如 `fail_on: [{level: error}]`）；
- `contributor/ci/ci_gate_*.bat` 依赖源码仓库 `tests/`、`scripts/`，不是安装 wheel 后的用户模板。

## 3. 验证方式

```bash
python scripts/build_standard_release.py
python scripts/build_complete_bundle.py
python scripts/validate_complete_bundle.py --smoke
python scripts/validate_standard_release.py --strict
python -m pytest tests/test_ci_assets.py tests/test_complete_bundle.py -q
```

`ci-demo` 的 pass 配置（`fail_on: []`）退出 0；fail 配置（`fail_on: [{level: error}]`）退出非零，且仍生成 md/json/sarif。

## 4. 兼容性与限制

- 已发布 `h4-closeout-2026-12-24.1`（`ARCHQ-2027.1`）资产保持不变；
- CI 示例使用 `arch_quality-1.0.0` wheel 占位路径，需按实际下载/构建路径替换；
- GitHub Code Scanning 上传依赖平台许可与 `security-events: write` 权限；
- `ci-demo` 的 fail 示例依赖当前触发 `NVR-005`（level=error）；若规则变化需同步更新示例；
- 外部采用度 KPI6、三方评审后的后续治理按既有记录执行（本次签署记录见 `H4-WP6外部三方评审签署表.md`）。
