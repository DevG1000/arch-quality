# 附录 C：版本兼容与修订记录

## 1. 兼容矩阵

| 对象 | 版本 |
|---|---|
| 标准发布 | `ARCHQ-2027.1.2`（兼容 `ARCHQ-2027.1.1`） |
| 标准版本 | 1.0 |
| 工具 | `arch-quality 1.0.0` |
| registry schema | 1.5 |
| 手册 | 1.1 |
| 评估范围 | 9 引擎 / 12 维度 / 108 规则 |
| Python | 3.10+ |
| UI 依赖 | Flask >= 2.0 |
| 配置依赖 | PyYAML >= 6.0 |

## 2. 手册修订记录

| 手册版本 | 日期 | 适用发布 | 修订 |
|---|---|---|---|
| 1.0 | 2026-12-25 | ARCHQ-2027.1.2（兼容 .1.1） | 首版：智能体、arch-quality-ui、CLI/CI、安全、排障、参考；随 .1.2 纳入发布包 |
| 1.1 | 2026-12-28 | ARCHQ-2027.1.2（兼容 .1.1） | 校对修订：HPC UI 命令、命令/参数一致性、UI 默认根目录与历史存储、API 边界、参考表与维护信息 |

## 3. 版本升级检查

升级发布或工具后：

- [ ] 重新核对 `RELEASE_MANIFEST.json` 与 registry 数量；
- [ ] 执行 `arch-quality --help` / `arch-quality-ui --help` 核对参数；
- [ ] 执行 `arch-quality-opencode status/doctor`；
- [ ] 用 `ci/examples/ci-demo` 做 pass/fail 冒烟；
- [ ] 检查报告中字段/路径是否变化；
- [ ] 更新手册兼容矩阵与修订记录。
