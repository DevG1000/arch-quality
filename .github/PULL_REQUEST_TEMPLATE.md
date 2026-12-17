## 变更摘要

<!-- 说明改了什么、为什么 -->

## 变更类型

- [ ] Bug 修复
- [ ] 新功能 / 新规则 / 新引擎
- [ ] 插件 / SDK
- [ ] 文档 / 培训
- [ ] 测试 / CI / 打包
- [ ] 破坏性变更（请说明迁移方式）

## 测试

```powershell
python -m pytest <相关测试> -q
```

- [ ] 相关单测/集成/CLI 测试通过
- [ ] 标准发布变更已跑 `python scripts/validate_standard_release.py --strict`
- [ ] 如涉及评分/权重，已说明期望分数变化

## 检查清单

- [ ] 遵循 `CONTRIBUTING.md` 与 `CODE_OF_CONDUCT.md`
- [ ] 未硬编码权重；权重合计仍为 100%
- [ ] 单引擎 CLI 保持 `--scan/--full/--*-only/--md/--json/--sarif` 契约
- [ ] 结果包含 `overall/dimensions/dim_names/*_violations`
- [ ] 更新了文档 / CHANGELOG / 相关示例
- [ ] 未提交密钥、私有数据、临时文件（pptx/docx 等）

## 关联 Issue

Closes #
