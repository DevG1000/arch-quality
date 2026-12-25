# 通用 CI 命令模板

任意 CI 平台的最小步骤：

```bash
python -m pip install arch_quality-1.0.0-py3-none-any.whl pyyaml
arch-quality . --config .archquality.yml --json --md --sarif --report-mode local --output-dir reports
```

要点：

- 退出码非零 = `thresholds.fail_on` 条件满足（门禁失败）；
- 报告位于项目根目录下 `reports/`（若 `output-dir` 为相对路径）；
- 归档 `reports/comprehensive-report.{md,json,sarif}`；
- 如果没有 `.archquality.yml`，不启用 fail_on 时通常只报告、退出 0；请据项目实际配置调整；
- `candidate`/`confirmed` 与 KNOWN_HOLES 需要人工复核后再决定是否阻断。
