# arch-quality-opencode

把 arch-quality 的 OpenCode agent 与 9 个维度 Skill 安装到 OpenCode 配置目录。

```bash
pip install arch-quality-opencode
arch-quality-opencode install --scope global
# 按提示把 agent 片段加入 ~/.config/opencode/opencode.jsonc
```

命令：

- `arch-quality-opencode install [--scope global|project] [--dest DIR] [--with-plugin] [--force] [--write-config]`
- `arch-quality-opencode status [--dest DIR]`
- `arch-quality-opencode doctor [--dest DIR]`
- `arch-quality-opencode uninstall [--dest DIR]`
