# H3 WP-9 收口报告：H2 遗留缺陷 G1~G4

> **版本**：1.0
> **日期**：2026-11-25
> **状态**：G1~G4 全部收口

## 1. 结论

| 项 | 内容 | 状态 |
|:--|:--|:--|
| G1 | GCS 启用条件路径判定（H2-002） | ✅ |
| G2 | GCS §2.1 表述与实现对齐（H2-003） | ✅ |
| G3 | `@kernel_exempt` reason 含 `*`（P2-1） | ✅ |
| G4 | ACL import/export 目录 + 内核自身目录校准 | ✅ |

H2 待办清单中 H2-002/H2-003/P2-1 均已标记“已解决（H3 G1/G2/G3）”。

## 2. G1：GCS 路径判定

实现：

- `GEOMETRY_PATH_KEYWORDS = ("occt", "opencascade", "open_cascade", "cascade", "brep")`
- `_path_geometry_signal()` 检查根路径与前 3000 个文件的相对目录名；
- `_detect_geometry()` 先做路径判定，再做源码信号判定。

测试：

- `TestG1PathDetection.test_path_keyword_enables`
- `test_plain_path_disabled`
- `test_subdir_keyword_enables`

## 3. G2：§2.1 文档对齐

GCS Skill v1.2 已修正 §2.1：

- 失败状态检查明确为 `IsDone()` / `try-catch`；
- 移除未实现的 `IsNull` / `!IsValid` 表述；
- 与实现 `DONE_CHECK_RE` / GCS-003 一致。

此项为文档一致性修复，无引擎代码变更。

## 4. G3：豁免 reason 含 `*`

`KERNEL_EXEMPT_RE` / `ACL_EXEMPT_RE` 的 reason 首字符为非空白，后续允许 `*`：

```cpp
/* @kernel_exempt: fix * legacy * path */
/* @acl_exempt: vendored *occt* sdk */
```

测试：

- `TestG3ExemptStar.test_kernel_exempt_reason_with_star`
- `test_acl_exempt_reason_with_star`

## 5. G4：ACL 白名单/误报校准

实现：

- `IMPORT_EXPORT_DIR_NAMES` 包含 `stepplugin`、`igesplugin`、`brepplugin`、`stlplugin`、`xaoplugin` 等；
- `ACL_KERNEL_SELF_DIRS` 排除 vendored 内核目录；
- `_skip()` 统一排除第三方、内核自身、`@acl_exempt`、测试目录；
- `_in_import_export_dir()` 识别 `STEPPlugin`/`IGESPlugin` 等。

测试：

- `TestG4AclCalibration.test_import_export_plugin_dirs`
- `test_kernel_self_excluded`

## 6. 验证

```text
tests/test_wp9_legacy_fixes.py
tests/test_geometry_consistency.py
tests/test_anti_corruption.py
tests/test_anti_corruption_science.py
→ 76 passed
```

ACL 回归（此前）：

```text
tests/regression/test_anti_corruption_regression.py → 12 passed
```

## 7. 残余

- WP-9 无新增残余；
- CI unit/perf 环境依赖问题仍归独立事项；
- 下一阶段：WP-10/11/12。
