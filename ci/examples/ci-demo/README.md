# ci-demo — CI 培训最小示例

此项目用于 `Workshop 4：CI 门禁与流水线` 与发布包冒烟，不依赖源码仓库。

内容：

- `src/main.cpp`：触发模板/NVR 检查的最小 C++ 示例；
- `src/main.py`：最小 Python 文件；
- `archquality.pass.yml`：报告模式（`fail_on: []`），退出 0；
- `archquality.fail.yml`：演示门禁（`level: error`），退出非零；
- `README.md`：本说明。

从发布 bundle 根目录运行：

```bash
arch-quality ci/examples/ci-demo \
  --config ci/examples/ci-demo/archquality.pass.yml \
  --json --md --sarif --report-mode local --output-dir reports-pass
```

失败配置：

```bash
arch-quality ci/examples/ci-demo \
  --config ci/examples/ci-demo/archquality.fail.yml \
  --json --md --sarif --report-mode local --output-dir reports-fail
```

> 失败配置预期非零退出：示例会触发 `NVR-005`（ERROR）。若工具版本/规则变化导致示例不再触发该 finding，应更新示例或改用当前确认的 finding，而不是删除门禁测试。
