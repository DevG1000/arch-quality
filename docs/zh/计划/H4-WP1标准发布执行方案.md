# H4 WP-1 标准发布执行方案

**版本**：v1.0（已确认）
**日期**：2026-12-07
**阶段**：H4 生态化 · WP-1 标准发布（7 周）
**主目标**：把 12 维评估能力整理成可对外发布、可复现、可机器校验的「事实标准 + 测量规程白皮书」。

---

## 一、目标与边界

- **定位**：事实标准 / 技术报告（不做 ISO/团体标准认证申报）；措辞用「事实标准 / 测量规程」。
- **范围**：12 维 / 108 规则 / 9 引擎 / 72 快照 / registry v1.5。
- **E2（H5）**：作为**信息性附录**登记，不计分。
- **不做**：不改评分算法/权重；不重新编号全部文档；不产出认证证书。

---

## 二、现状盘点

| 引擎包 | 指南 | 设计依据 | 案例集 | Skill |
|:--|:--|:--|:--|:--|
| standard（4 维） | ✅ 2.3 | ❌ 待补 | ✅ 1.3 | ✅ arch-quality.md |
| multilang | ✅ | ❌ 待补 | ✅ | ✅ multilang-dependency.md |
| template | ✅ 4.0 | ❌ 待补 | ✅ 4.1 | ✅ template-metaprogramming.md |
| numerical | ✅ 1.5 | ❌ 待补 | ✅ 1.1 | ✅ numerical-accuracy.md |
| solver_physics | ✅ | ✅ | ✅ | ✅ solver-physics-architecture.md |
| geometry_consistency | ✅ | ✅ | ✅ | ✅ geometry-consistency.md |
| anti_corruption | ✅ | ✅ | ✅ | ✅ anti-corruption.md |
| hpc | ✅ | ✅ | ✅ | ✅ hpc-architecture.md |
| fossil | ✅ | ✅ | ✅ | ✅ fossil-code-debt.md |

> 结论：文档「有」但「不成包」。核心工作是**统一清单 + 版本规范 + 机检**；4 个 legacy 引擎需补设计依据。

---

## 三、方案总览：清单驱动的发布包

不重复拷贝文档（避免漂移），采用「事实源 + 生成包」：

```text
docs/zh/标准发布/
  README.md
  RELEASE_MANIFEST.json
  CHANGELOG.md
  00-定位与范围.md
  01-术语表.md
  02-参考数据集.md  + reference_dataset.json
  03-ISO25010-CK-SQALE映射-v1.0.md
  04-维度完备性证明与边界裁决-v1.0.md
  05-测量规程白皮书.md
scripts/
  validate_standard_release.py
  build_standard_release.py
```

**版本策略**：文档保留自身版本；发布包用统一发布号 `ARCHQ-2027.1`，经 manifest 聚合。

---

## 四、工作分解

| WP | 内容 | 产物 | 验收 |
|:--|:--|:--|:--|
| W1.1 | 定位与体例 + 资产盘点 + manifest + 校验骨架 | 本方案、`00-定位与范围.md`、`RELEASE_MANIFEST.json`、`validate_standard_release.py` | 清单齐全、校验可跑 |
| W1.2 | 术语表 | `01-术语表.md` | 覆盖 12 维/9 规则前缀/豁免/级别体系 |
| W1.3 | 参考数据集 | `02-参考数据集.md` + `reference_dataset.json` | 每维 ≥9 样本，ref/checksum/快照可核 |
| W1.4 | 正式映射 v1.0 | `03-ISO25010-CK-SQALE映射-v1.0.md` | 12 维条款级、信息性声明 |
| W1.5 | 12 维四件套发布版 | manifest 定稿 + front-matter + `build_standard_release.py` | 12×4 齐全、版本一致、哈希可核 |
| W1.6 | 完备性证明 + 边界裁决正式版 | `04-...v1.0.md` | 8+4 维映射、四栏裁决矩阵、E2 附录 |
| W1.7 | 测量规程白皮书 | `05-测量规程白皮书.md` | 协议/置信区间/容差/跨环境/效度 |

---

## 五、关键设计

### 5.1 RELEASE_MANIFEST.json

按 9 个引擎包组织；每包记录 `dims`、`guide`、`design`、`cases`、`skill` 的路径与版本；`design` 允许 `status: embedded-in-guide` 或 `to-be-added`（W1.5 补齐）。

### 5.2 校验器 `validate_standard_release.py`

1. 9 包齐全，guide/cases/skill 路径存在；
2. design 存在，或 status 为 embedded/to-be-added（WARNING）；
3. 维度集合与 registry 一致；
4. 版本字段存在（缺失 WARNING）；
5. 哈希（如提供）与文件一致；
6. 退出码：ERROR→1，否则 0。

### 5.3 四件套 front-matter（W1.5）

`dimension / doc_type / version / release / registry`，不重写正文。

---

## 六、排期（7 周）

| 周 | 工作 |
|:--|:--|
| W1 | W1.1 定位/体例 + 盘点 + manifest + validator |
| W2 | W1.2 术语表 + W1.3 参考数据集 |
| W3–W4 | W1.4 正式映射 + W1.6 完备性/边界裁决正式版 |
| W4–W5 | W1.5 四件套规范化 + build/validate |
| W6 | W1.7 测量规程白皮书 |
| W7 | 评审 + 修订 + 发布号 + changelog + tag |

---

## 七、验收 KPI

| KPI | 口径 |
|:--|:--|
| KPI1 完备 | 9 包 / 12 维四件套入 manifest；validator PASS |
| KPI2 术语 | 覆盖 12 维 + 9 规则前缀 + 豁免/级别 |
| KPI3 映射 | 12 维条款级 ISO/CK/SQALE 映射 v1.0 |
| KPI4 数据 | 每维参考样本 ≥9，ref/checksum/快照可复现 |
| KPI5 规程 | 协议 + 置信区间 + 容差 + 跨环境 9/9 + LOOCV |
| KPI6 发布 | `ARCHQ-2027.1` manifest + changelog + tag |

---

## 八、风险

| 风险 | 缓解 |
|:--|:--|
| 文档版本各异 | manifest 聚合 + 保留自身版本 |
| 过度声明 | 「事实标准/技术报告」+ 免责声明 |
| 文档与 registry 漂移 | 校验器检查维度/规则/版本 |
| 参考样本外部依赖 | 复用 projects.yaml 固定 ref + 快照 |
| 评审周期 | 内部 AI 校对 + 定向专家确认 |

---

## 九、决策记录（已确认 2026-12-07）

| # | 决策 | 结论 |
|:-:|:--|:--|
| D-WP1.1 | 发布号命名 | ✅ `ARCHQ-2027.1` |
| D-WP1.2 | 版本策略 | ✅ 文档保留自身版本 + manifest 聚合 |
| D-WP1.3 | 语言 | ✅ 中文为主，可选英文摘要 |
| D-WP1.4 | 发布格式 | ✅ Markdown 源 + 生成包 |
| D-WP1.5 | E2 处理 | ✅ 信息性附录，不计分 |
| D-WP1.6 | 评审方式 | ✅ 内部 AI 校对 + 定向专家确认 |

---

## 十、交付物清单

| 交付物 | 归属 |
|:--|:--|
| 本方案 | W1.1 |
| `docs/zh/标准发布/README.md`、`00-定位与范围.md`、`RELEASE_MANIFEST.json` | W1.1 |
| `scripts/validate_standard_release.py` | W1.1 |
| `01-术语表.md` | W1.2 |
| `02-参考数据集.md` + `reference_dataset.json` | W1.3 |
| `03-ISO25010-CK-SQALE映射-v1.0.md` | W1.4 |
| `04-维度完备性证明与边界裁决-v1.0.md` | W1.6 |
| `05-测量规程白皮书.md` | W1.7 |
| `scripts/build_standard_release.py` + `CHANGELOG.md` | W1.5 |

---

## 版本历史

| 版本 | 日期 | 变更 |
|:-----|:-----|:-----|
| v1.0 | 2026-12-07 | 首版：确认 D-WP1.1~6；7 工作包 + 清单驱动发布包 + 校验器 + KPI |