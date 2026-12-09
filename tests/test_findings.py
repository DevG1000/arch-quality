# -*- coding: utf-8 -*-
"""WP-3.1 统一 findings 模型测试。"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality.findings import (  # noqa: E402
    normalize_report_findings, attach_findings, PREFIX_ENGINE, LEVEL_MAP,
)


class TestFindings(unittest.TestCase):
    def test_prefix_mapping(self):
        self.assertEqual(PREFIX_ENGINE["NVR"][0], "numerical")
        self.assertEqual(PREFIX_ENGINE["GCS"][1], "dim.geometry_consistency")
        self.assertEqual(PREFIX_ENGINE["FOS"][0], "fossil")

    def test_normalize_mapping(self):
        report = {"mlr_violations": [
            {"rule": "NVR-004", "name": "累积误差失控", "severity": "MEDIUM",
             "output_level": "WARNING", "count": 1, "detail": "..."},
            {"rule": "HPC-002", "name": "x", "output_level": "ERROR", "detail": "y"},
            {"rule": "SAR-011", "output_level": "INFO", "detail": "z"},
        ]}
        fs = normalize_report_findings(report)
        self.assertEqual(len(fs), 3)
        self.assertEqual(fs[0]["engine"], "numerical")
        self.assertEqual(fs[0]["dimension"], "dim.numerical")
        self.assertEqual(fs[0]["level"], "warning")
        self.assertEqual(fs[1]["level"], "error")
        self.assertEqual(fs[1]["engine"], "hpc")
        self.assertEqual(fs[2]["engine"], "standard")
        self.assertIsNone(fs[2]["dimension"])
        self.assertEqual(fs[2]["level"], "note")

    def test_dedup(self):
        v = {"rule": "GCS-001", "output_level": "WARNING", "detail": "x"}
        fs = normalize_report_findings({"a_violations": [dict(v)], "b_violations": [dict(v)]})
        self.assertEqual(len(fs), 1)

    def test_attach_summary(self):
        r = attach_findings({"mlr_violations": [
            {"rule": "FOS-001", "output_level": "ERROR", "detail": "d"},
            {"rule": "NVR-001", "output_level": "WARNING", "detail": "w"},
        ]})
        self.assertIn("findings", r)
        self.assertEqual(r["findings_summary"]["total"], 2)
        self.assertEqual(r["findings_summary"]["error"], 1)
        self.assertEqual(r["findings_summary"]["warning"], 1)

    def test_drilldown(self):
        r = attach_findings({"mlr_violations": [
            {"rule": "NVR-001", "output_level": "ERROR", "detail": "a"},
            {"rule": "NVR-002", "output_level": "WARNING", "detail": "b"},
            {"rule": "HPC-002", "output_level": "WARNING", "detail": "c"},
        ]})
        dd = r["findings_drilldown"]
        self.assertEqual(dd["numerical"]["total"], 2)
        self.assertEqual(
            dd["numerical"]["by_dimension"]["dim.numerical"]["by_rule"]["NVR-001"]["levels"]["error"], 1)
        self.assertEqual(dd["hpc"]["total"], 1)

    def test_real_report(self):
        from arch_quality.arch_report import ComprehensiveReport
        d = ComprehensiveReport("tests/mutation/projects/good_multiphysics").generate()
        self.assertIn("findings", d)
        self.assertIn("findings_summary", d)
        self.assertIsInstance(d["findings"], list)
        self.assertEqual(d["findings_summary"]["total"], len(d["findings"]))


if __name__ == "__main__":
    unittest.main()