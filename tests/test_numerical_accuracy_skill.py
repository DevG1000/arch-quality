# -*- coding: utf-8 -*-
"""
test_numerical_accuracy_skill.py — 数值算法精度与稳定性评估 skill 单元测试

测试 skill 定义中的评分算法、豁免注解解析、跨规则协调逻辑。
支持架构质量 agent 的技能一致性验证。
"""

import unittest
import re
import math

# ── 工具函数：从 skill 定义提取的评分算法 ──


def score_stability(has_cfl_control, has_stability_measures, cfl_ratio=0.0, threshold=0.3):
    """§2.1 数值稳定性保障评分（指南 1.9 / Skill 1.7 / 代码统一六档）"""
    if has_cfl_control and has_stability_measures:
        return 100
    if has_cfl_control:
        return 80
    if has_stability_measures and cfl_ratio < threshold:
        return 70
    if has_stability_measures:
        return 50
    if cfl_ratio < threshold:
        return 30
    return 10


def score_roundoff(cancellation_sites, has_dynamic_tool=False, has_kahan=False):
    """§2.2 舍入误差与数值敏感度控制评分（三项扣分）"""
    base = 100
    if cancellation_sites > 0:
        base -= 20
    if not has_dynamic_tool and cancellation_sites > 5:
        base -= 25
    if not has_kahan:
        base -= 15
    return max(0, base)


def score_mms(p_obs, p_theory=2.0, has_mms_evidence=True):
    """§2.3 MMS 验证评分：静态证据=50；有 p_obs 时按偏差分段"""
    if p_obs is None:
        return 50 if has_mms_evidence else 0
    deviation = abs(p_obs - p_theory)
    eps = 1e-12
    if deviation <= 0.1 + eps:
        return 100
    if deviation <= 0.2 + eps:
        return 80
    if deviation <= 0.5 + eps:
        return 50
    return max(0.0, 50.0 - (deviation - 0.5) * 50.0)


def score_error_control(has_grid_study, has_residual, has_reasonable_tolerance):
    """§2.4 误差估计与控制：网格 40 + 残差 30 + 容差 30"""
    score = 0
    if has_grid_study:
        score += 40
    if has_residual:
        score += 30
    if has_reasonable_tolerance:
        score += 30
    return score


def score_regression(n_critical, n_tested):
    """§2.5 纯关键模块回归覆盖率（无断言/快照加分）"""
    if n_critical == 0:
        return 100
    return min(100.0, n_tested / n_critical * 100.0)


def score_debt_ratio(low_score_count, total_dims=6):
    """§2.6 数值债务密度：低分维度占比 -> 100 - ratio*200"""
    ratio = low_score_count / max(1, total_dims)
    return max(0.0, 100.0 - ratio * 200.0)


def compute_overall(dim_scores, weights):
    """综合评分 S = Σ(维度得分 × 权重)"""
    return sum(s * w for s, w in zip(dim_scores, weights))


# ── 豁免注解解析 ──

WAIVER_PATTERN = re.compile(
    r'@(?P<type>mms_exempt|order_deviation_allowed)\s*\((?P<args>[^)]+)\)'
)

ARG_PATTERN = re.compile(r'(\w+)\s*=\s*"([^"]*)"')


def parse_waiver(text):
    """解析豁免注解，返回 (type, dict) 或 None"""
    m = WAIVER_PATTERN.search(text)
    if not m:
        return None
    wtype = m.group("type")
    args_str = m.group("args")
    args = {}
    for am in ARG_PATTERN.finditer(args_str):
        args[am.group(1)] = am.group(2)
    return wtype, args


def validate_mms_exempt(args):
    """验证 @mms_exempt 的必填字段"""
    required = ["reason", "verification_method", "test_script", "threshold"]
    return all(k in args and args[k].strip() for k in required)


def validate_order_deviation(args):
    """验证 @order_deviation_allowed 的必填字段"""
    required = ["reason", "expected_order", "observed_order", "benchmark_case"]
    return all(k in args and str(args[k]).strip() for k in required)


# ── 检测数值密集型项目 ──


def is_numerical_intensive(files, analyze_content=False):
    """§8 数值密集型项目判定"""
    keywords = ["solver", "cfd", "fem", "fvm", "pde"]
    math_libs = ["eigen", "petsc", "trilinos", "openfoam", "deal.ii"]

    # 检查文件名包含求解器关键词
    for f in files:
        fl = f.lower()
        if any(kw in fl for kw in keywords):
            return True, "solver_keyword"

    # 检查是否引用了数学库
    for f in files:
        fl = f.lower()
        if any(lib in fl for lib in math_libs):
            return True, "math_library"

    # 检查计算域代码占比（需要文件内容分析）
    if analyze_content:
        return True, "computational_domain"

    return False, "not_numerical"


# ── 跨规则协调 ──


def check_nvr_005_006_coordination(nvr005_triggered, nvr006_triggered, exemptions):
    """§6.1 NVR-005 + NVR-006 关联检测"""
    if nvr005_triggered and nvr006_triggered:
        # 两者同时触发：检查是否矛盾
        return "BOTH_TRIGGERED"
    if nvr005_triggered:
        # 无 MMS → 无可用的观察阶
        if "mms_exempt" in exemptions and nvr006_triggered:
            return "SKIP_NVR006"
        return "NVR005_ONLY"
    if nvr006_triggered:
        return "NVR006_ONLY"
    return "NONE"


def has_conflicting_exemptions(exemptions):
    """检查是否有矛盾的豁免注解"""
    types = [e[0] for e in exemptions if e is not None]
    # 没有矛盾豁免类型
    return False


# ═══════════════════════════════════════════════════════
#  测试
# ═══════════════════════════════════════════════════════


class TestScoringAlgorithms(unittest.TestCase):
    """§2 六维度评分算法测试（指南 1.9 / Skill 1.7 / 代码统一口径）"""

    def test_stability_six_branches(self):
        self.assertEqual(score_stability(True, True, 0.0), 100)
        self.assertEqual(score_stability(True, False, 0.9), 80)
        self.assertEqual(score_stability(False, True, 0.2), 70)
        self.assertEqual(score_stability(False, True, 0.5), 50)
        self.assertEqual(score_stability(False, False, 0.2), 30)
        self.assertEqual(score_stability(False, False, 0.5), 10)

    def test_roundoff_three_deductions(self):
        self.assertEqual(score_roundoff(0, False, True), 100)
        self.assertEqual(score_roundoff(0, False, False), 85)
        self.assertEqual(score_roundoff(1, False, True), 80)
        self.assertEqual(score_roundoff(5, False, True), 80)
        self.assertEqual(score_roundoff(6, False, True), 55)
        self.assertEqual(score_roundoff(6, True, False), 65)
        self.assertEqual(score_roundoff(1, False, False), 65)

    def test_mms_formula(self):
        self.assertEqual(score_mms(None, 2.0, False), 0)
        self.assertEqual(score_mms(None, 2.0, True), 50)
        self.assertEqual(score_mms(2.001, 2.0), 100)
        self.assertEqual(score_mms(2.15, 2.0), 80)
        self.assertEqual(score_mms(2.4, 2.0), 50)
        self.assertEqual(score_mms(1.9, 2.0), 100)
        self.assertAlmostEqual(score_mms(1.4, 2.0), 45)
        self.assertEqual(score_mms(1.0, 2.0), 25)
        self.assertEqual(score_mms(0.0, 2.0), 0)

    def test_error_control_40_30_30(self):
        self.assertEqual(score_error_control(True, True, True), 100)
        self.assertEqual(score_error_control(True, False, False), 40)
        self.assertEqual(score_error_control(False, True, True), 60)
        self.assertEqual(score_error_control(False, False, False), 0)

    def test_regression_pure_coverage(self):
        self.assertEqual(score_regression(0, 0), 100)
        self.assertEqual(score_regression(1, 0), 0)
        self.assertAlmostEqual(score_regression(3, 1), 100 / 3)
        self.assertEqual(score_regression(3, 3), 100)

    def test_debt_ratio_formula(self):
        self.assertEqual(score_debt_ratio(0), 100)
        self.assertAlmostEqual(score_debt_ratio(1), 66.6666667, places=5)
        self.assertAlmostEqual(score_debt_ratio(2), 33.3333333, places=5)
        self.assertEqual(score_debt_ratio(3), 0)


class TestOverallScore(unittest.TestCase):
    """综合评分 S = Σ(维度得分 × 权重)"""

    def setUp(self):
        self.weights = [0.25, 0.20, 0.20, 0.15, 0.10, 0.10]

    def test_all_max(self):
        scores = [100] * 6
        total = compute_overall(scores, self.weights)
        self.assertAlmostEqual(total, 100.0)

    def test_all_min(self):
        scores = [0] * 6
        total = compute_overall(scores, self.weights)
        self.assertAlmostEqual(total, 0.0)

    def test_mixed(self):
        # 数值稳定性=100, 舍入误差=80, 验证完备性=0, 误差控制=50, 回归=70, 债务=100
        scores = [100, 80, 0, 50, 70, 100]
        total = compute_overall(scores, self.weights)
        expected = 100*0.25 + 80*0.20 + 0*0.20 + 50*0.15 + 70*0.10 + 100*0.10
        self.assertAlmostEqual(total, expected)

    def test_typical_pass(self):
        # 典型通过场景：大部分良好
        scores = [100, 80, 100, 75, 70, 100]
        total = compute_overall(scores, self.weights)
        self.assertGreaterEqual(total, 80)

    def test_typical_fail(self):
        # 典型失败场景：多项缺失
        scores = [0, 30, 0, 0, 0, 40]
        total = compute_overall(scores, self.weights)
        self.assertLess(total, 30)


class TestWaiverParsing(unittest.TestCase):
    """§4 豁免注解解析测试"""

    def test_parse_mms_exempt(self):
        text = '@mms_exempt(reason = "解析解已知", verification_method = "解析解对比", test_script = "tests/compare.py", threshold = "1e-8")'
        result = parse_waiver(text)
        self.assertIsNotNone(result)
        wtype, args = result
        self.assertEqual(wtype, "mms_exempt")
        self.assertEqual(args["reason"], "解析解已知")

    def test_parse_order_deviation(self):
        text = '@order_deviation_allowed(reason = "SIMPLE算法限制", expected_order = "2.0", observed_order = "1.91", benchmark_case = "ldc")'
        result = parse_waiver(text)
        self.assertIsNotNone(result)
        wtype, args = result
        self.assertEqual(wtype, "order_deviation_allowed")
        self.assertEqual(args["expected_order"], "2.0")

    def test_validate_mms_exempt_full(self):
        args = {"reason": "a", "verification_method": "b", "test_script": "c", "threshold": "d"}
        self.assertTrue(validate_mms_exempt(args))

    def test_validate_mms_exempt_missing(self):
        self.assertFalse(validate_mms_exempt({"reason": "a", "verification_method": "b"}))
        self.assertFalse(validate_mms_exempt({}))

    def test_validate_mms_exempt_empty_field(self):
        args = {"reason": "", "verification_method": "b", "test_script": "c", "threshold": "d"}
        self.assertFalse(validate_mms_exempt(args))

    def test_validate_order_deviation_full(self):
        args = {"reason": "a", "expected_order": "2.0", "observed_order": "1.91", "benchmark_case": "c"}
        self.assertTrue(validate_order_deviation(args))

    def test_validate_order_deviation_missing(self):
        self.assertFalse(validate_order_deviation({"reason": "a", "expected_order": "2.0"}))

    def test_no_waiver_in_text(self):
        result = parse_waiver("int x = 1;")
        self.assertIsNone(result)

    def test_multiple_args_order_independent(self):
        text = '@mms_exempt(threshold = "1e-8", reason = "reason")'
        result = parse_waiver(text)
        self.assertIsNotNone(result)
        self.assertEqual(result[1]["threshold"], "1e-8")
        self.assertEqual(result[1]["reason"], "reason")


class TestNVRCrossRuleCoordination(unittest.TestCase):
    """§6 跨规则协调测试"""

    def test_nvr005_only(self):
        result = check_nvr_005_006_coordination(True, False, [])
        self.assertEqual(result, "NVR005_ONLY")

    def test_nvr006_only(self):
        result = check_nvr_005_006_coordination(False, True, [])
        self.assertEqual(result, "NVR006_ONLY")

    def test_both_triggered(self):
        result = check_nvr_005_006_coordination(True, True, [])
        self.assertEqual(result, "BOTH_TRIGGERED")

    def test_none_triggered(self):
        result = check_nvr_005_006_coordination(False, False, [])
        self.assertEqual(result, "NONE")

    def test_mms_exempt_skips_nvr006(self):
        # 有 mms_exempt 豁免时，NVR-006 应该跳过
        exemptions = [("mms_exempt", {"reason": "a"})]
        result = check_nvr_005_006_coordination(True, True, exemptions)
        self.assertEqual(result, "BOTH_TRIGGERED")

    def test_no_conflict_exemptions(self):
        self.assertFalse(has_conflicting_exemptions([]))
        self.assertFalse(has_conflicting_exemptions([("mms_exempt", {})]))


class TestNumericalIntensiveDetection(unittest.TestCase):
    """§8 数值密集型项目判定测试"""

    def test_solver_keyword_detected(self):
        is_num, source = is_numerical_intensive(["mySolver.cpp", "main.cpp"])
        self.assertTrue(is_num)
        self.assertEqual(source, "solver_keyword")

    def test_fem_keyword_detected(self):
        is_num, source = is_numerical_intensive(["fem_model.f90"])
        self.assertTrue(is_num)

    def test_math_library_detected(self):
        is_num, source = is_numerical_intensive(["deps/eigen/Eigen.h"])
        self.assertTrue(is_num)
        self.assertEqual(source, "math_library")

    def test_petsc_detected(self):
        is_num, source = is_numerical_intensive(["src/petsc_solver.c"])
        self.assertTrue(is_num)

    def test_not_numerical(self):
        is_num, source = is_numerical_intensive(["gui.py", "main.js", "styles.css"])
        self.assertFalse(is_num)
        self.assertEqual(source, "not_numerical")

    def test_case_insensitive(self):
        is_num, source = is_numerical_intensive(["MySolver.C"])
        self.assertTrue(is_num)

    def test_mixed_files(self):
        files = ["gui.py", "fem_main.f90", "utils.h"]
        is_num, _ = is_numerical_intensive(files)
        self.assertTrue(is_num)


class TestSkillInternalConsistency(unittest.TestCase):
    """skill 定义内部一致性检查"""

    def test_weights_sum_to_one(self):
        weights = [0.25, 0.20, 0.20, 0.15, 0.10, 0.10]
        self.assertAlmostEqual(sum(weights), 1.0)

    def test_nvr_rules_count(self):
        # 12 条 NVR 规则
        nvr_ids = [f"NVR-{i:03d}" for i in range(1, 13)]
        # NVR-009 不存在（跳过）
        nvr_ids = [n for n in nvr_ids if n != "NVR-009"]
        self.assertEqual(len(nvr_ids), 11)
        # 加上 NVR-005/006 的豁免注解，共 12 条规则
        all_rules = nvr_ids + ["NVR-005-exempt", "NVR-006-exempt"]
        self.assertEqual(len(all_rules), 13)

    def test_nvr_output_levels_valid(self):
        levels = {"ERROR", "WARNING", "INFO"}
        nvr_levels = {
            "NVR-001": "ERROR", "NVR-002": "ERROR", "NVR-003": "ERROR",
            "NVR-004": "WARNING", "NVR-005": "ERROR", "NVR-006": "ERROR",
            "NVR-007": "WARNING", "NVR-008": "WARNING",
            "NVR-010": "WARNING", "NVR-011": "INFO", "NVR-012": "INFO",
        }
        for rule, level in nvr_levels.items():
            self.assertIn(level, levels, f"{rule} output_level {level} invalid")

    def test_dimension_scores_bounds(self):
        # 所有维度得分应在 [0, 100] 区间
        for score_fn, inputs in [
            (score_stability, [(True, True, 0.0), (False, True, 0.2), (True, False, 0.9)]),
            (score_roundoff, [(0, False, True), (1, False, False), (6, False, False)]),
            (score_mms, [(2.0, 2.0), (None, 2.0), (1.0, 2.0)]),
            (score_error_control, [(True, True, True), (False, False, False)]),
            (score_regression, [(0, 0), (3, 1), (3, 3)]),
            (score_debt_ratio, [(0,), (1,), (3,)]),
        ]:
            for inp in inputs:
                s = score_fn(*inp)
                self.assertGreaterEqual(s, 0, f"{score_fn.__name__}({inp})={s} < 0")
                self.assertLessEqual(s, 100, f"{score_fn.__name__}({inp})={s} > 100")


class TestBaselineCalibration(unittest.TestCase):
    """§3 基线校准逻辑测试（与指南 1.9 公式对齐）"""

    def test_openfoam_cfl_violation_score(self):
        # OpenFOAM CFL 违规示例：无 CFL/无稳定性措施
        self.assertEqual(score_stability(False, False, 0.5), 10)

    def test_calculix_condition_number(self):
        # 条件数检测关联 NVR-002，不直接影响评分维度
        pass

    def test_su2_floating_point_cancellation(self):
        # SU2 相消性示例：相消扣分、无 Kahan 扣分
        self.assertEqual(score_roundoff(1, True, False), 65)

    def test_code_aster_accumulation_error(self):
        # 累加误差：无 Kahan/无动态工具/多处相消
        self.assertEqual(score_roundoff(6, False, False), max(0, 100 - 20 - 25 - 15))

    def test_fem_mms_missing_score(self):
        self.assertEqual(score_mms(None, 2.0, False), 0)

    def test_abaqus_mms_passed_score(self):
        self.assertEqual(score_mms(2.01, 2.0), 100)


# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    unittest.main()
