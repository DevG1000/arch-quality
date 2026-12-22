# H4 WP-5.3 假阳性校准记录

> **日期**：2026-12-22
> **状态**：初筛 FAIL，待人工确认/规则校准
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
