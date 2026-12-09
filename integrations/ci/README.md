# CI 集成（arch-quality）

本目录提供 GitHub / GitLab / Jenkins 的 CI 模板，把 arch-quality 接入 PR 评审与发布门禁。

## 安装

```bash
pip install arch-quality          # 发布后
# 或本地：pip install -e /path/to/arch-quality
```

## 配置

复制 `archquality.example.yml` 为项目根 `.archquality.yml`，按需修改：

```bash
cp integrations/ci/archquality.example.yml .archquality.yml
```

## 运行

```bash
arch-quality . --sarif --output-dir .archquality-reports
```

- `--sarif`：输出 SARIF 2.1.0（可上传代码扫描）。
- `--output-dir`：稳定产物目录（`comprehensive-report.sarif/json/md`）。
- `--config .archquality.yml`：可选；配置 `fail_on` 后用于阻塞门禁。

## 非阻塞 vs 阻塞

| 模式 | GitHub | GitLab | Jenkins |
|:--|:--|:--|:--|
| 评审（非阻塞） | `continue-on-error: true` | `allow_failure: true` | `catchError(... stageResult: 'UNSTABLE')` |
| 门禁（阻塞） | 独立 gate job | `allow_failure: false` | 普通 stage（失败即失败） |

> 门禁是否失败取决于 `.archquality.yml` 的 `thresholds.fail_on`；未配置时只会出报告、不会失败。

## SARIF 上传

- GitHub：`github/codeql-action/upload-sarif@v3`，需要 `security-events: write`。
- GitLab / Jenkins：产物归档；具体 SARIF 消费能力取决于版本，建议在代码扫描/IDE 侧导入。

## 模板

- `github/action.yml`：composite action（可 vendor 到仓库）。
- `github/arch-quality-review.yml`：PR 评审 + 门禁 workflow 示例。
- `gitlab/arch-quality.gitlab-ci.yml`：GitLab CI 模板。
- `jenkins/Jenkinsfile.snippet`：Jenkins pipeline 片段。
