# H4 WP-5.3 核心 UNCERTAIN — AI 深度复核建议

> **生成日期**：2026-12-23
> **状态**：human_confirmed_by_guo_2026-12-23（审核人：Guo；已确认 5 条强建议并进入第二轮规则校准）
> **范围**：H4-WP5校准后抽检样本中的 5 条核心 UNCERTAIN

## 汇总建议

| sample_id | 原标签 | AI 强建议 | 置信度/说明 |
|---|---|---|---|
| `BRL-CAD/numerical/NVR-003/01` | UNCERTAIN | **TP** | 中等偏高（静态模式成立；建议动态工具确认实际数值损失） |
| `FreeCAD/numerical/NVR-003/01` | UNCERTAIN | **TP** | 高（模式明确；严重性需动态确认） |
| `BRL-CAD/solver_physics/MPR-008/01` | UNCERTAIN | **FP** | 高（规则口径/实现范围不一致） |
| `BRL-CAD/template/TPL-006/05` | UNCERTAIN | **FP** | 高（规则测量口径存在系统性错误） |
| `FreeCAD/template/TPL-006/03` | UNCERTAIN | **FP** | 高（规则测量口径存在系统性错误） |

## 逐条证据

### BRL-CAD/numerical/NVR-003/01 — TP

- 规则：`NVR-003`
- 结论摘要：校准后 14 处均为浮点平方差/非线性函数差/聚合量差形态，多数位于项目数值几何代码，存在真实有效位损失风险。
- 证据：
  - src/adrt/librender/render_util.c:96 sqrt(id->dist) - sqrt(shotline->seglist[i].thickness)
  - src/conv/step/step-g/OpenNurbsInterfaces.cpp:2551 b*b - m*m 作为 sqrt 分母
  - src/libbrep/tests/test_point_intersect.cpp:153,182,184 radius*radius-x*x（测试代码 3 处）
  - src/libdm/fontstash/stb_truetype.h:3590 longlen*longlen-shortlen*shortlen（vendored 单头文件）
  - src/libnmg/tri.c:2496 dot00*dot11 - dot01*dot01（近共线三角形 Gram 行列式）
  - src/liboptical/sh_air.c:410 exp(-Zo) - exp(-Ze)
  - src/liboptical/sh_wood.c:611 pow(A,2.0) - pow(B,2.0)
  - src/librt/primitives/rhc/rhc.c:2011,2050 log(sqrt_ra + r) - log(sqrt_ra - r)
  - src/proc-db/cchannel.c:222 topR^2 - (.5*thickness)^2
  - src/sig/butter.c:68 pow(w,4) - pow(w,6)
  - src/sig/butter.c:56 pow(2,1/6)-pow(2,-1/6) 为弱站点（常量差约0.23，非近等相消）
- 残余风险/备注：14 处中约 10 处为项目生产/几何数值形态、3 处在测试、1 处常量差较弱、1 处为 vendored 字体头文件；聚合 finding 的代表性证据成立，但不能推断每次运行都发生严重精度损失，动态分析仍可提高置信度。

### FreeCAD/numerical/NVR-003/01 — TP

- 规则：`NVR-003`
- 结论摘要：校准后 17 处几乎全部是椭圆焦距/余弦定理/网格计算中的平方差，近圆或近退化时会发生 catastrophic cancellation；15 处位于项目 Mod 源码。
- 证据：
  - src/3rdParty/salomesmesh/src/StdMeshers/StdMeshers_QuadToTriaAdaptor.cpp:408 b*b-c*c（第三方，2 处计数）
  - src/Mod/Mesh/App/Core/Elements.cpp:1046 fLenAC*fLenAC - cy*cy
  - src/Mod/Mesh/App/Core/TopoAlgorithm.cpp:258-260 余弦定理中的平方和差（3 处）
  - src/Mod/Mesh/App/WildMagic4/Wm4PolynomialRoots.cpp:640 fC3*fC3 - fR*fR
  - src/Mod/Sketcher/App/Sketch.cpp:1051,1735,4773 sqrt(radmaj^2 - radmin^2) 等焦距计算（3 处）
  - src/Mod/Sketcher/App/SketchObjectGeometry.cpp:522,662 majord*majord - minord*minord（2 处）
  - src/Mod/Sketcher/App/SketchObjectOperations.cpp:1746,1766,1918,1936 同类焦距公式（4 处）
  - src/Mod/Sketcher/Gui/DrawSketchHandler.cpp:732,824 a*a - b*b（2 处）
- 残余风险/备注：平方差在 a≈b/x≈radius/近共线时确有相消；部分公式在几何域内可被数值容差或运行范围约束缓解，且存在重复表达式与第三方 2 处，但项目级聚合 finding 成立。

### BRL-CAD/solver_physics/MPR-008/01 — FP

- 规则：`MPR-008`
- 结论摘要：唯一循环是 include/rt/tree.h 与 include/rt/resource.h 的互相包含，两者同属 rt 头文件目录；没有发现跨模块循环依赖。
- 证据：
  - 复现图算法得到 cycles=1: include/rt/tree.h -> include/rt/resource.h -> include/rt/tree.h
  - include/rt/tree.h:40 #include "rt/resource.h"
  - include/rt/resource.h:36 #include "rt/tree.h"
  - 两者路径同属 include/rt/（同一 rt 模块头文件集合）
  - 规则文档 MPR-008 定义为“跨模块依赖关系/模块间依赖图循环”，但实现把单个项目文件作为节点，未按模块聚合
  - 技能文档写明 1-2 个循环触发 WARNING；实现当前对 cycle_count=1 却输出 output_level=ERROR（样本为 ERROR，属核心规则的原因）
- 残余风险/备注：若团队把“任意文件级头文件循环”也视为违规，则这一条可判文件级 TP；按 MPR-008 的跨模块定义应为 FP。建议同时修复输出级别（1-2 个循环应为 WARNING）与模块聚合口径。

### BRL-CAD/template/TPL-006/05 — FP

- 规则：`TPL-006`
- 结论摘要：567/859 是未去重、混合前向声明/定义/条件编译与正则伪模板名的聚合计数，不能证明存在 567 个镀金模板；核心证据还包含把非类型参数 LEN 误当类型。
- 证据：
  - 按工具相同正则复现：859 条 template 声明记录，仅 302 个唯一模板名、331 个唯一(文件,模板名)；567 条 unnecessary 记录中仅 174 个唯一(文件,名)
  - 第一批判定 20 条明细反复出现 dvec/dvec_internal/fvec_internal 等重复项
  - include/bn/dvec.h:49,53 前向声明与 150/155、461/466 条件编译定义被重复计入
  - include/bn/dvec.h: dvec_internal/fvec_internal 为 template<int LEN>，LEN 是整数长度非类型参数，不是类型；工具却输出 types_used=["LEN"]、issue=only_one_type
  - 工具仅追踪 name[0].isupper() or '_' in name 的模板使用，小写 dvec<2>/<4>/<8> 的使用被漏掉
  - 567 条明细中大量伪模板名：using 75、CONSTCD14 63、T 43、CONSTCD11 35；42 条参数为非类型参数
  - src/libbu/json.hpp、src/libbu/date.h 等 vendored 第三方头文件贡献大量模板声明（src/libbu 目录 266 条）
  - 工具中 calc_unnecessary_templating 返回 details[:20] 且不输出去重/文件行号；score=0 由未校正比例直接算出
- 残余风险/备注：BRL-CAD 中可能仍有少量真实镀金模板，但当前聚合 finding 的计数和证据链不成立，不能作为 TPL-006 的 TP；建议判 FP 并修复规则后再抽检。

### FreeCAD/template/TPL-006/03 — FP

- 规则：`TPL-006`
- 结论摘要：888/1668 的大量命中来自第三方头文件和正则把 using/宏/标识符当模板名，不能代表 888 个不必要的模板化。
- 证据：
  - 按工具相同正则复现：1668 条 template 声明记录，562 个唯一模板名、821 个唯一(文件,名)；888 条 unnecessary 记录中 401 条位于 3rdParty 路径，762 条为 never_instantiated、126 条为 only_one_type
  - 第一 20 条明细全部来自 3rdParty\3Dconnexion、3rdParty\Clipper2、3rdParty\FastSignals 等第三方目录
  - 伪模板名统计：using 106、Real 91、WM4_FOUNDATION_ITEM 86、INLINE 72、T 58、PyObject 28；明显包含宏/别名/提取伪影
  - 工具把 template<class/typename...> 后的任意词法 token 当模板名；小写模板/别名/宏实例化无法正确追踪
  - calc_unnecessary_templating 仅返回前 20 条明细，不返回完整 888 条文件行号
  - FreeCAD/TPL-006 的 567 类重复计数问题同样是模板声明/定义/条件编译未去重
- 残余风险/备注：FreeCAD 中可能仍有真实不必要的模板化，但当前 888 这个聚合证据主要由第三方与提取伪影主导，判定 FP 更符合规则原意；应先修复规则再重采样。

## 使用方式

本文件原为 AI 深度复核建议；Guo 已于 2026-12-23 人工确认，标签已写回 `H4-WP5校准后假阳性抽检样本.json`，再执行：

```powershell
python scripts/wp5_fp_score.py --input docs/zh/计划/H4-WP5校准后假阳性抽检样本.json --prefix H4-WP5校准后假阳性研究报告
```
## 汇总影响（若人工采纳全部 AI 建议）

- `NVR-003 x2 -> TP`
- `MPR-008 x1 -> FP`
- `TPL-006 x2 -> FP`
- 结果：核心 25 条 `TP=22 / FP=3 / UNCERTAIN=0`
- 主口径 FP 率：`3/(22+3) = 12.00%`（Wilson 95% CI `4.17%–29.96%`）
- 对照目标 `FP ≤10%`：**FAIL**

因此，不能把当前 AI 深度复核结果直接当成 KPI4 通过；需要先进行第二轮规则校准（重点 MPR-008 模块口径/输出级别、TPL-006 去重与模板参数/使用追踪）并重跑复核，或由人工评审给出不同但有证据支持的标签。


## 人工确认

- 审核人：Guo
- 日期：2026-12-23
- 确认结果：NVR-003×2 → TP；MPR-008×1 → FP；TPL-006×2 → FP。
- 后续：按第二轮规则校准修复 MPR-008 / TPL-006，并做第二次配对复核。
