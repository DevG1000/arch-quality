# -*- coding: utf-8 -*-
"""数值精度指南 1.9 / Skill 1.7 / 代码一致性修订测试。"""
import os
import shutil
import tempfile
import unittest

from arch_quality.arch_metrics_numerical_accuracy import (
    NumericalAccuracyMetrics, GUIDE_VERSION, SKILL_VERSION,
)


def make_project(files):
    tmp = tempfile.mkdtemp()
    for rel, content in files.items():
        full = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
    return tmp


class TestNumericalConsistencyRevision(unittest.TestCase):
    def test_versions(self):
        self.assertEqual(GUIDE_VERSION, "1.9")
        self.assertEqual(SKILL_VERSION, "1.7")

    def test_mms_static_evidence_50_without_pobs(self):
        tmp = make_project({"tests/mms/test_mms.f90": "program mms_verification\n ! manufactured solution\nend program\n"})
        try:
            m = NumericalAccuracyMetrics(tmp)
            score, d = m.calc_mms_verification()
            self.assertEqual(score, 50.0)
            self.assertTrue(d["has_mms_evidence"])
            self.assertFalse(d["accuracy_order_verified"])
            self.assertEqual(d["score_mode"], "static_evidence_only")
        finally:
            shutil.rmtree(tmp)

    def test_mms_pobs_formula(self):
        tmp = make_project({"tests/mms/test_mms.f90": "program mms_verification\n ! manufactured solution\nend program\n"})
        try:
            for p_obs, expected in [(2.0, 100.0), (2.15, 80.0), (2.4, 50.0), (1.0, 25.0)]:
                m = NumericalAccuracyMetrics(tmp, mms_pobs=p_obs)
                score, d = m.calc_mms_verification()
                self.assertAlmostEqual(score, expected)
                self.assertEqual(d["p_obs"], p_obs)
                self.assertTrue(d["accuracy_order_verified"])
        finally:
            shutil.rmtree(tmp)

    def test_no_mms_zero(self):
        tmp = make_project({"src/solver.f90": "program solver\nend program\n"})
        try:
            m = NumericalAccuracyMetrics(tmp)
            score, d = m.calc_mms_verification()
            self.assertEqual(score, 0.0)
            self.assertFalse(d["has_mms_evidence"])
        finally:
            shutil.rmtree(tmp)

    def test_regression_pure_module_coverage(self):
        tmp = make_project({
            "src/solver.f90": "program solver\nend program\n",
            "tests/test_solver.f90": "program test_solver\n ! check tolerance\nend program\n",
        })
        try:
            m = NumericalAccuracyMetrics(tmp)
            score, d = m.calc_regression_coverage()
            self.assertEqual(d["N_critical"], 1)
            self.assertEqual(d["N_tested"], 1)
            self.assertEqual(score, 100.0)
        finally:
            shutil.rmtree(tmp)

    def test_regression_no_bonus_without_matching_test(self):
        tmp = make_project({
            "src/solver.f90": "program solver\nend program\n",
            "tests/other.f90": "program other\n ! check assert baseline snapshot\nend program\n",
        })
        try:
            m = NumericalAccuracyMetrics(tmp)
            score, d = m.calc_regression_coverage()
            self.assertEqual(d["N_critical"], 1)
            self.assertEqual(d["N_tested"], 0)
            self.assertEqual(score, 0.0)
        finally:
            shutil.rmtree(tmp)
