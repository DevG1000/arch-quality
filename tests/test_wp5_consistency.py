# -*- coding: utf-8 -*-
"""WP-5.4 评分一致性工具测试（统计函数 / 抽样框 / PENDING 与完成态）。"""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import wp5_consistency as c


class TestConsistencyMetrics(unittest.TestCase):
    def test_spearman_perfect_and_reverse(self):
        self.assertAlmostEqual(c.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0, places=6)
        self.assertAlmostEqual(c.spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0, places=6)

    def test_spearman_ties(self):
        rho = c.spearman([1, 2, 2, 3], [1, 2, 3, 4])
        self.assertIsNotNone(rho)
        self.assertGreater(rho, 0.8)

    def test_kendall_tau_b(self):
        self.assertAlmostEqual(c.kendall_tau_b([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, places=6)
        self.assertAlmostEqual(c.kendall_tau_b([1, 2, 3, 4], [4, 3, 2, 1]), -1.0, places=6)

    def test_icc_2_1_perfect(self):
        self.assertAlmostEqual(c.icc_2_1([10, 20, 30, 40], [10, 20, 30, 40]), 1.0, places=6)

    def test_icc_2_1_mismatch_lower(self):
        icc = c.icc_2_1([10, 20, 30, 40], [40, 30, 20, 10])
        self.assertIsNotNone(icc)
        self.assertLess(icc, 0.0)

    def test_sample_frame_12_dims_60_samples(self):
        data = c.build_sample_frame()
        self.assertEqual(len(data["samples"]), 60)
        dims = {s["dimension_id"] for s in data["samples"]}
        self.assertEqual(len(dims), 12)
        for dim in dims:
            rows = [s for s in data["samples"] if s["dimension_id"] == dim]
            self.assertEqual(len(rows), 5)
            roles = {r["selection"] for r in rows}
            self.assertTrue({"low", "median", "high"}.issubset(roles))
            self.assertTrue(any(x.startswith("random") for x in roles))
            scores = [r["tool_score"] for r in rows]
            self.assertEqual(scores, sorted(scores))
            for r in rows:
                self.assertIsInstance(r["tool_score"], (int, float))
                self.assertIsNone(r["human_score"])

    def test_sample_frame_deterministic_and_preserves_confirmed(self):
        d1 = c.build_sample_frame()
        d2 = c.build_sample_frame()
        self.assertEqual([x["sample_id"] for x in d1["samples"]],
                         [x["sample_id"] for x in d2["samples"]])
        # 模拟已确认样本在新一轮抽样中保留人工分
        d1["samples"][0]["human_score"] = 88
        d1["samples"][0]["reviewer"] = "Guo"
        d1["samples"][0]["human_confirmed"] = True
        d3 = c.build_sample_frame(existing=d1)
        hit = [x for x in d3["samples"] if x["sample_id"] == d1["samples"][0]["sample_id"]]
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0]["human_score"], 88)
        self.assertEqual(hit[0]["reviewer"], "Guo")

    def test_pending_evaluation(self):
        data = c.build_sample_frame()
        res = c.evaluate(data)
        self.assertEqual(res["status"], "PENDING")
        self.assertEqual(res["counts"]["scored_samples"], 0)
        self.assertEqual(res["counts"]["total_samples"], 60)
        self.assertEqual(res["counts"]["dimensions_pending"], 12)

    def test_completed_pass_and_warn(self):
        # 构造 12 维各 3 条已完成人工评分
        data = c.build_sample_frame()
        for s in data["samples"]:
            s["human_score"] = s["tool_score"]
            s["reviewer"] = "test"
        res = c.evaluate(data)
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["counts"]["dimensions_pass"], 12)
        self.assertTrue(all(abs(d["mae"] or 0) < 1e-9 for d in res["dimensions"]))
        # 改一个维度低于阈值 -> WARN
        dim = "dim.template"
        for s in data["samples"]:
            if s["dimension_id"] == dim:
                s["human_score"] = max(0.0, min(100.0, 100.0 - s["tool_score"]))
        res2 = c.evaluate(data)
        self.assertEqual(res2["status"], "WARN")
        warn = [d for d in res2["dimensions"] if d["dimension_id"] == dim][0]
        self.assertEqual(warn["status"], "WARN")

    def test_partial_scoring_incomplete(self):
        data = c.build_sample_frame()
        for s in data["samples"][:3]:
            s["human_score"] = s["tool_score"]
        res = c.evaluate(data)
        self.assertEqual(res["status"], "INCOMPLETE")
        self.assertGreater(res["counts"]["dimensions_incomplete"], 0)

    def test_render_pending_report_mentions_pending(self):
        data = c.build_sample_frame()
        res = c.evaluate(data)
        md = c.render_report_md(res)
        self.assertIn("PENDING", md)
        self.assertIn("待评分", md)


if __name__ == "__main__":
    unittest.main()
