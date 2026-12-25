# H4 WP-5.3 假阳性校准记录

> **日期**：2026-12-22（初筛）/ 2026-12-23（校准复核、人工确认、第二轮校准）
> **状态**：**WP-5.3 收口**——初筛 FAIL → 第一轮校准 → Guo 人工确认 → 第二轮校准（配对 8.33%）→ v1 fresh FAIL（11.11%）→ 规则修复 → v2 fresh（seed 20261225）Guo 确认 **PASS（7.69%，2/26）**；残留 2 条 TPL-006 FP 登记 KNOWN_HOLE
> **输入**：`H4-WP5假阳性抽检样本.json`（115 条；核心规则 35 条）
> **汇总**：`H4-WP5假阳性研究报告.json/.md`
> **口径**：核心规则 FP ≤10%；本记录不直接修改分数/阈值。

## 1. 结论

- 标注：**AI 辅助初筛（需人工确认）**，115/115 条有 `label`/`reason`，`reviewer=AI-assisted first pass`；
- 核心规则：
  - TP = 18，FP = 14，UNCERTAIN = 3；
  - FP 率（TP+FP 口径）= **43.75%**（14/32，95% Wilson CI 28.2%–60.7%）；
  - 敏感性（UNCERTAIN 计入 FP）= 17/35 = 48.57%；
  - 判定：**FAIL（>10%）**。

## 2. 核心规则 FP 明细

| 规则 | 引擎 | FP 数 | 证据/原因 | 建议动作 |
|------|------|-----:|-----------|----------|
| TPL-010 | template | 7 | 正则命中 `std::` 包装、CRTP/有界递归 trait（`priority_tag`、`is_trivially_destructible`、`UnaryLambdaTraits`、`std::vector` 包装），不是实例化爆炸 | 限定同作用域同名继承；排除 `std::`/命名空间限定 base、模板别名与 trait 模式；降级 candidate 前先跑样本回归 |
| NVR-003 | numerical | 2 | 正则 `[a-z]\s*-\s*[a-z]` 命中普通单字母变量减法（循环/坐标），不等于浮点相消 | 限定浮点表达式/相关变量/上下文；或降级 candidate；补正反例 |
| MLR-003 | multilang | 2 | pybind11 `.def("name", &fn)` 缺 `py::arg` 不必然缺少默认参数；被列函数无默认实参 | 仅当 C++ 头文件函数签名确有默认参数时触发；补 py::arg 解析 |
| MLR-004 | multilang | 2 | `ctypes.CDLL` 加载 CoreText/CoreFoundation 或 `ctypes.pythonapi`，不是引擎内部符号 | 目标库/符号白名单；排除系统/Python API |
| MLR-008 | multilang | 1 | pybind11 绑定处于持有 GIL 上下文，未发现释放 GIL 的 Python 回调指针 | 限定真实 C++ 回调 Python 指针/GIL 释放路径 |

核心 UNCERTAIN（3）：TPL-006 ×2（“仅一种实例化类型/未实例化”需逐模板复核）、MPR-008 ×1（模块循环依赖需文件级复核）。

## 3. 非核心发现（供 WP-3 反馈）

- MLR-004b：Tcl `itcl/ttk/iwidgets` 等第三方命名空间被计入；`cadwidgets/hv3` 混入内部/第三方，需命名空间白名单与人工确认；
- MLR-010：AppCloud.cpp 手动 malloc 泄漏为 TP；配对 free/自动生成 `.tab.c`/示例文件多为 FP/UNCERTAIN；
- MLR-006 第三方 INFO、MLR-012 第三方 Fortran 应豁免或标注 `[third-party]`。

## 4. 下一步门禁

1. 人工复核本记录的 14 个核心 FP 标签与 3 个 UNCERTAIN；
2. 按 WP-3.1 假阳性闭环修规则/阈值（优先 TPL-010/NVR-003/MLR-003/MLR-004/MLR-008），不通过修改标注来“过线”；
3. 重新生成样本/快照并重跑 `wp5_fp_score.py`，目标核心 FP ≤10%；
4. 校准前不宣称通过 KPI4。

## 5. 校准执行与回归（2026-12-23）

按第 2/4 节优先级修复 5 条核心高 FP 规则；未修改旧标注、未调整权重/阈值、未通过删样本过线。

| 规则 | 代码修改 | 校准后实测 | 对旧 FP 样本的影响 |
|------|----------|------------|--------------------|
| TPL-010 | 仅匹配直接、无限定继承自身模板的类定义头；剥离注释/字符串；有显式/偏特化终止的有界 trait 不再命中 | BRL-CAD `4→0`；FreeCAD/src `3→0` | 7 个旧 FP 样本（含 `std::vector` 包装、`priority_tag`、`UnaryLambdaTraits`、跨前向声明）不再触发 |
| MLR-003 | 解析头文件函数默认实参（类作用域 + 自由函数）；仅当 `.def("name", &Class::method)` 对应类头文件声明确有 `= default` 且缺少 `py::arg` 时触发 | BRL-CAD 0；FreeCAD/src 2 条违规（pyarea 3 处：On/OffsetForward/FitArcs；MeshFlatteningPy 1 处：transform，合计 4 处，旧 21 处）；FreeCAD-CAM 快照 `20→3` | 2 个旧 FP 样本已缩窄为真实默认参数遗漏；需人工复核改判 TP |
| MLR-004 | 仅标记加载非系统/非 Python API 库的 `ctypes.CDLL`；排除 CoreText/CoreFoundation 等系统库与 `ctypes.pythonapi`；裸 `c_void_p` 由 MLR-009 负责 | BRL-CAD 0；FreeCAD/src 0 | 2 个旧 FP 样本（CoreText/CoreFoundation、pythonapi）不再触发 |
| MLR-008 | 要求 pybind11/CPython 上下文 + 真实线程/释放 GIL 交接 + Python 回调，且无 GIL 重新获取守卫；普通持有 GIL 的 pybind11 绑定不再命中 | BRL-CAD 0；FreeCAD/src 0；ElmerFEM 0 | 旧 `tsp_solver_pybind.cpp` FP 不再触发；合成正例（std::thread + 回调）仍触发 1 条 |
| NVR-003 | 剥离注释/字符串；仅识别高置信形态：平方差、非线性函数差（sqrt/exp/log 等）、聚合量差，且平方/聚合需浮点上下文；计数改为“处”而非文件数 | BRL-CAD `187→14`；FreeCAD/src `99→17`；FEniCSx 快照 `6→0`（roundoff 55→100，overall 46.33→55.33）；MOOSE 108→21、deal.II 388→36、MFEM 86→25、FreeFEM 83→13 | 普通单字母索引/坐标减法与注释/字符串不再命中；旧项目级样本仍有 14/17 处高置信形态，需人工复评 TP/候选 |

### 5.1 测试与快照

- 新增/更新单测：`tests/test_template_metrics.py`（TPL-010 正反例）、`tests/test_numerical_accuracy.py`（NVR-003 正反例与按处计数）、`tests/test_mlr_synthetic_projects.py`（MLR-003/004/008 正反例）；
- 变异测试：`tests/mutation/mutation_cases.json` MUT-006 改为高置信相消形态；`tests/mutation/test_numerical_mutation.py` 6 passed；
- 回归快照：`tests/regression/snapshots/` 中 template/numerical/multilang 受影响快照已刷新（TPL-010 计数、NVR-003 计数、MLR-003/008 计数；FreeCAD-CAM MLR-003=3；ElmerFEM/FreeCAD-CAM 移除已不存在的 MLR-008 必需项）；`tests/regression/test_regression.py` 文档同步；
- 规则覆盖矩阵：`scripts/gen_rule_coverage_matrix.py --check` 通过 108/108；MLR-008 由合成回归持续覆盖。

### 5.2 规范判定与待办

- 旧 `H4-WP5假阳性研究报告` 仍保留 AI 初筛 FAIL 基线，未自动改判；
- 按旧样本最保守估计（历史估算，已由 §5.3 实测取代：已消除 10 条 FP；MLR-003 真实默认参数改判 TP；NVR-003 仍计 FP）：核心 FP 约 `2/22 = 9.09%`；若 MLR-003 仍按旧标 FP 则为 `4/22 = 18.18%`，因此**仍需人工复核**两类边界样本；
- 下一步：人工确认复评后的核心 UNCERTAIN 5 条；重新生成 BRL-CAD/FreeCAD 原始报告并做随机重抽复评；通过后推进 WP-5.4 一致性与 WP-5.5 效度。

### 5.3 校准后配对复核（2026-12-23）

- 采集命令：`python scripts/wp5_calibration_recheck.py --collect` → `docs/zh/计划/baseline_data/h4_wp53_calibration_changed_findings.json`（仅受影响规则当前输出：TPL-010/MLR-003/MLR-004/MLR-008/NVR-003）。
- 复核命令：`python scripts/wp5_calibration_recheck.py` → `H4-WP5校准后假阳性抽检样本.json/.md`、`H4-WP5校准后假阳性研究报告.json/.md`（不覆盖原始报告）。
- 配对口径：沿用原 115 条样本清单，不随机重抽；校准后不再存在的 finding 移除，仍存在的保留原标注，变更规则按当前输出 AI 辅助复评（`annotation_status=ai_first_pass_pending_human_confirmation`）。
- 样本去向：`115 → 105`（移除 10 条已消除 FP；变更 4 条：MLR-003×2 复评 TP、NVR-003×2 复评 UNCERTAIN；保留 101 条）。
- 核心规则结果（25 条）：`TP=20 / FP=0 / UNCERTAIN=5`；
  - 主口径 `FP/(TP+FP) = 0/20 = 0.00%`（Wilson 95% CI `0–16.11%`），AI 复评 **PASS**；
  - 敏感性口径 `(FP+UNCERTAIN)/(TP+FP+UNCERTAIN) = 5/25 = 20.00%`（>10%，因 5 条 UNCERTAIN：旧样本 3 条 + NVR-003×2），需人工确认；
  - 旧报告仍为 FAIL 基线（`TP=18/FP=14/UNCERTAIN=3`，FP 43.75%）。
- 同时修复 `wp5_fp_score.py` 的敏感性公式（此前 `_rate` 参数颠倒；修复后旧报告 `0.4857` 与文档一致、新报告 `0.20`），并在 `tests/test_wp5_fp_study.py` 增加回归测试。
- 结论：AI 辅助复评口径达标，但**不能替代人工确认**；正式 KPI4 通过需人工确认 5 条 UNCERTAIN 并执行随机重抽。

### 5.4 AI 深度复核建议（人工确认前，2026-12-23）

已对 5 条核心 `UNCERTAIN` 做源码/工具实现级复核，输出：
- `H4-WP5核心UNCERTAIN-AI深度复核建议.json/.md`

| sample_id | 原标签 | AI 强建议 | 主要依据 |
|---|---|---|---|
| BRL-CAD/numerical/NVR-003/01 | UNCERTAIN | **TP** | 14 处为平方差/函数差/聚合差，约 10 处项目生产数值几何代码；含 `sqrt(R^2-x^2)`、Gram 行列式、`exp/log` 差、焦距公式等真实潜在相消 |
| FreeCAD/numerical/NVR-003/01 | UNCERTAIN | **TP** | 17 处几乎全为椭圆焦距/余弦定理/网格平方差（15 处项目 Mod 源码），近圆/退化时有效位损失风险明确 |
| BRL-CAD/solver_physics/MPR-008/01 | UNCERTAIN | **FP** | 唯一循环为 `include/rt/tree.h` ↔ `include/rt/resource.h`，同属 `rt` 相关头文件；非跨模块循环；另发现 1-2 循环应 WARNING 但实现输出 ERROR |
| BRL-CAD/template/TPL-006/05 | UNCERTAIN | **FP** | 859 声明仅 302 唯一名/331 唯一(文件,名)；567 命中仅 174 唯一(文件,名)；`using` 75、`CONSTCD14` 63、非类型参数 `LEN` 误判、前向声明/条件编译重复、`details[:20]` 等系统性测量缺陷 |
| FreeCAD/template/TPL-006/03 | UNCERTAIN | **FP** | 1668 声明仅 562 唯一名；888 命中中 401 条位于 `3rdParty`；`using` 106、`Real` 91、`WM4_FOUNDATION_ITEM` 86、`INLINE` 72、`T` 58 等伪模板名；888 条中 762 never_instantiated + 126 only_one，口径不可靠（明细仅前20） |

- 这些是 **AI 深度复核强建议**，未写回正式 `label`，不改变当前 `UNCERTAIN=5`；正式结论仍需人工确认/仲裁后更新样本并重跑 `wp5_fp_score.py`。
- 若人工接受该建议：核心 25 条变为 `TP=22, FP=3, UNCERTAIN=0`（NVR-003×2→TP；MPR-008×1→FP；TPL-006×2→FP），FP 率 `3/25=12.00%`（Wilson 95% CI `4.17%–29.96%`），超过 10%，**主口径 FAIL，需第二轮规则校准**（MPR-008 模块口径/输出级别、TPL-006 去重/参数/使用追踪）；该数值仍需以人工确认后的正式评分输出为准。
### 5.5 人工确认（Guo，2026-12-23）

- 审核人：**Guo**；确认对象：5 条核心 `UNCERTAIN` 的 AI 深度复核强建议；
- 确认结果：
  - `BRL-CAD/numerical/NVR-003/01` → **TP**
  - `FreeCAD/numerical/NVR-003/01` → **TP**
  - `BRL-CAD/solver_physics/MPR-008/01` → **FP**
  - `BRL-CAD/template/TPL-006/05` → **FP**
  - `FreeCAD/template/TPL-006/03` → **FP**
- 已写回 `H4-WP5校准后假阳性抽检样本.json`（`reviewer=Guo`、`human_confirmed=true`、`confirmed_by=Guo`、`confirmed_at=2026-12-23`），
  `annotation_status=human_confirmed_deep_review_by_guo_others_ai_first_pass`；
- 重跑评分：核心 25 条 `TP=22 / FP=3 / UNCERTAIN=0`，FP `3/25=12.00%`（Wilson 95% CI `4.17%–29.96%`）→ **FAIL**；
  触发第二轮规则校准。

### 5.6 第二轮规则校准与配对复核（2026-12-23）

**规则修改：**

1. **TPL-006**
   - 只统计 `class/struct` 定义，跳过前向声明；要求至少一个类型模板参数；排除纯非类型参数模板（如 `template<int LEN>`）；
   - 按 `(文件, 模板名)` 去重条件编译/重复定义；引用 `arch_origin` 排除第三方路径；
   - 解析模板参数种类（type / non-type），只记录类型位置实参，过滤数字/常量实参；支持小写模板名（`dvec<2>`）与嵌套实参；
   - 详情补充 `file/line`；移除 `T/T1`、全大写宏等伪模板名；
   - 实测计数：BRL-CAD `567→80`（模板总数 `859→244`）；FreeCAD `888→42`（`1668→175`）；
   - 单测新增纯非类型/前向声明去重/小写模板使用/第三方排除 4 项；全部通过。

2. **MPR-008**
   - 文件级 include/import 图聚合为**模块级**图（`include/rt`→`rt`；`src/libX`→`x`；`src/Mod/X`→`x` 等），仅从实现源文件（排除 `.h/.hpp` 头文件作为边源）推导跨模块依赖；
   - 同模块头文件循环不再报告；同名头文件优先同模块；
   - 输出级别按 skill 修正：`1–2` 循环 `WARNING`，`≥3` 循环 `ERROR`（此前 1 个循环误为 ERROR）；
   - 实测：BRL-CAD MPR-008 消失（原 1 个同模块头文件循环）；FreeCAD MPR-008 新发现 30 个模块级循环（未进入本轮配对样本）；
   - 单测更新跨模块正例、同模块反例、输出级别断言；通过。

3. **回归快照**
   - template 11 个项目快照 TPL-006 计数与维度/总分已刷新（如 BRL `567→80`、FreeCAD `888→42`、ElmerFEM dim `0→33.33`）；
   - solver 9 个项目 MPR-008/维度/总分快照已刷新（如 deal.II overall `54→57.25`、Kratos `69.25→75.5`、ElmerFEM 新出现 MPR-008）；
   - 配对采集缓存：`baseline_data/h4_wp53_round2_calibration_findings.json`。

**第二轮配对复核结果：**

- 输入：第一轮人工确认样本 105 条（Guo 确认 5 条核心 UNCERTAIN）；
- 规则采集当前输出后复核（`--preserve-labels`）：
  - `MPR-008` 样本 1 条因第二轮模块口径不再输出 → 移除；
  - 其余 104 条保留；`changed=6`（NVR-003×2、MLR-003×2、TPL-006×2，证据计数更新，既有标签沿用）；
- 核心 24 条：
  - `TP=22 / FP=2 / UNCERTAIN=0`
  - 主口径 FP 率 `2/24 = 8.33%`（Wilson 95% CI `2.32%–25.85%`）
  - 敏感性口径 `8.33%`
  - 对照目标 `≤10%`：**PASS**（AI/部分人工确认口径；仍残留 2 条 TPL-006 FP）
- 输出：
  - `H4-WP5第二轮校准后抽检样本.json/.md`
  - `H4-WP5第二轮校准后假阳性研究报告.json/.md`
- 注意：残留 2 条 TPL-006 样本沿用 Guo 原 FP 标签；第二轮修正后计数已从 567/888 降至 80/42，理由需人工按新证据复核（建议保留 FP，但属于残余风险）。剩余 98 条未全量人工确认，正式 KPI4 签核仍需全量人工评审或批准 AI 辅助口径。

### 5.7 fresh random sample 收口结果（2026-12-24）

- 原始报告：`baseline_data/h4_wp53_final_brl_cad.json`、`baseline_data/h4_wp53_final_freecad_src.json`（当前规则/快照版本，未覆盖 h3 冻结基线）；
- 抽样：`scripts/wp5_fp_sample.py --seed 20261224 --raw-prefix h4_wp53_final --out-prefix H4-WP5最终假阳性抽检样本 --all-core`；
- 样本：124 条（核心 27 条；核心规则全量纳入）；
- AI 初筛：124/124（80 条沿用同证据既有标注 + 44 条逐条 AI 初筛）；
- Guo 人工确认：`human_confirmed_by_guo_2026-12-24`（审核人 Guo）；
- 结果：核心 `TP=24 / FP=3 / UNCERTAIN=0`，`FP=3/27=11.11%`（Wilson 95% CI `3.85%–28.06%`，敏感性 11.11%）→ **FAIL**；
- 3 条 FP：
  - `BRL-CAD/template/TPL-006/05`（残余 80/244）
  - `FreeCAD/template/TPL-006/03`（残余 42/175）
  - `FreeCAD/solver_physics/MPR-008/02`（`_module_of_path` 对 `src/App/...` fallback 到文件名，产出 30 个伪模块循环；按 App 归并同模块后复算 cycles=0）
- 结论：WP-5.3 尚未完成；需修订 MPR-008 模块回退与 TPL-006 残余过滤后，重新生成当前原始报告并重新做 fresh sample。

### 5.8 v2 fresh sample 最终收口（2026-12-24）

- 规则修复：
  - MPR-008 `_module_of_path()` 全通用目录回退到最后一个通用目录（`src/App/* -> app`），消除 FreeCAD 30 个伪模块循环；
  - TPL-006 排除 geogram/GTE/QuickHull/detria/earcut 等 vendored 路径，且跳过依赖模板自身参数名（T/Real/Scalar 等）的使用。
- 当前全量原始报告：`baseline_data/h4_wp53_final2_{brl_cad,freecad_src}.json`；
- v2 fresh sample：`H4-WP5最终假阳性抽检样本-v2.json/.md`（seed=20261225，123 条，核心 26；MPR-008 已消失；TPL-006 降为 BRL 16/155、FreeCAD 34/175）；
- AI 初筛 123/123；
- **Guo 确认**：`human_confirmed_by_guo_2026-12-24`（审核人 Guo）；
- 最终结果：核心 `TP=24 / FP=2 / UNCERTAIN=0`，`FP=2/26=7.69%`（Wilson 95% CI `2.14%–24.14%`，敏感性 7.69%）→ **PASS**；
- 残余 2 条核心 FP 均为 TPL-006（BRL/FreeCAD 的 16/155、34/175），作为 KNOWN_HOLE 保留在威胁效度报告；
- 报告：`H4-WP5最终假阳性研究报告-v2.json/.md`。

