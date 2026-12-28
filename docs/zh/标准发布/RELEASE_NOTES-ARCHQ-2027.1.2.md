# ARCHQ-2027.1.2 发布说明（Release Notes）

> **发布日期**：2026-12-28
> **发布状态**：released（patch，不覆盖 ARCHQ-2027.1.1 / ARCHQ-2027.1）
> **发布号**：`ARCHQ-2027.1.2`；标准版本：`1.0`（标准正文/规则/权重不变）；工具版本：`arch-quality 1.0.0`
> **前序发布**：`ARCHQ-2027.1.1`（CI + 培训）、`ARCHQ-2027.1`

## 1. 发布范围

本 patch 将**用户手册**和**标准体系元模型 v1.0 草案**纳入完整发布包，并同步发布包校验：

- 用户手册 v1.0：`capabilities/08-用户手册/`（智能体 + `arch-quality-ui` Web 面板 + CLI/CI + 安全/排障 + 附录）；
- 元模型文件：`standards/meta-model/`：
  - `标准体系元模型v1.0草案.md`
  - `标准体系元模型使用场景.md`
  - `meta_model_registry.json`
  - `standard_meta_model.schema.json`
- `RELEASE_MANIFEST.json` 增加 `meta_model` 元数据与文件映射；
- `build_standard_release.py` 将元模型文件复制到标准包 `meta-model/`；
- `build_complete_bundle.py` 自动纳入用户手册（`capabilities/08-用户手册/`），完整 bundle 的标准目录包含 `standards/meta-model/`；
- `validate_standard_release.py` / `validate_complete_bundle.py` 增加元模型/用户手册检查；
- 新增用户手册测试 `tests/test_agent_user_manual.py` 与元模型打包校验。

标准正文、12 维 / 9 引擎 / 108 规则、评分算法、`arch-quality 1.0.0` 工具 API 不变。

## 2. 发布包位置

完整 bundle（`ARCHQ-2027.1.2-bundle/`）：

```text
capabilities/08-用户手册/架构智能体用户手册/
  README.md
  00-封面与阅读约定.md
  ...
  07-Web操作面板（arch-quality-ui）.md
  assets/ui-home.png
  ...
standards/meta-model/
  标准体系元模型v1.0草案.md
  标准体系元模型使用场景.md
  meta_model_registry.json
  standard_meta_model.schema.json
standards/RELEASE_MANIFEST.json
RELEASE_MANIFEST.json
SHA256SUMS.txt
```

标准发布包 `ARCHQ-2027.1.2/` 的 `meta-model/` 含同一组四份元模型文件（由 `build_standard_release.py` 生成并写入 sha256）。

## 3. 验证

```bash
python scripts/validate_standard_release.py --strict
python scripts/build_standard_release.py
python scripts/build_complete_bundle.py
python scripts/validate_complete_bundle.py --smoke
python -m pytest tests/test_agent_user_manual.py tests/test_complete_bundle.py tests/test_validate_standard_release.py -q
```

## 4. 已知限制与说明

- `ARCHQ-2027.1.1` / `h4-closeout-2026-12-25.1` 与 `ARCHQ-2027.1` / `h4-closeout-2026-12-24.1` 已发布资产保持不变；
- 元模型为 v1.0 草案，仍需迭代评审；本轮只确保草案、使用场景、注册表和 Schema 随发布包可获取且可校验；
- 用户手册 v1.0 与 `ARCHQ-2027.1.1/1.2` 兼容；手册内容评审与外部反馈可进入后续 patch；
- KPI6 外部采用度与 H5 立项仍按既有治理记录为后续运营/立项项。
