# 维护者 CI 参考（contributor/ci）

本目录内容来自 `arch-quality` 源码仓库，**仅用于源码维护者/审计参考**。

- 需要源码 checkout 及 `tests/`、`scripts/`、回归数据等依赖；
- 不能从发布 bundle 直接作为外部用户 CI 模板运行；
- 外部用户请使用 bundle 根目录的 `ci/` 与 `arch-quality` CLI；
- `ci_gate_*.bat` 是源码仓库自检门禁，路径和依赖基于仓库结构；
- `aggregate_runtime_checks.py` 是运行期检查结果汇总辅助脚本。

源码仓库内入口位于 `scripts/ci_gate_*.bat` 和 `scripts/aggregate_runtime_checks.py`。
