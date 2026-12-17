# -*- coding: utf-8 -*-
"""WP-3.2 SARIF 2.1.0 输出测试。"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality.sarif import build_sarif, SARIF_VERSION, SARIF_SCHEMA  # noqa: E402


class TestSarif(unittest.TestCase):
    def test_build_structure(self):
        report = {
            "release": "ARCHQ-2027.1", "overall_score": 42.0,
            "findings": [
                {"rule": "NVR-005", "name": "MMS 验证缺失", "engine": "numerical",
                 "dimension": "dim.numerical", "level": "error", "severity": "HIGH",
                 "message": "m", "file": "src/a.cpp", "line": 10,
                 "candidate": False, "count": 1},
                {"rule": "HPC-002", "name": "x", "engine": "hpc", "dimension": "dim.hpc",
                 "level": "warning", "message": "w", "file": None, "line": None,
                 "candidate": True, "count": 2},
            ],
        }
        sarif = build_sarif(report, "1.2.3")
        self.assertEqual(sarif["version"], SARIF_VERSION)
        self.assertEqual(sarif["$schema"], SARIF_SCHEMA)
        run = sarif["runs"][0]
        self.assertEqual(run["tool"]["driver"]["name"], "arch-quality")
        self.assertEqual(run["tool"]["driver"]["version"], "1.2.3")
        self.assertEqual(len(run["tool"]["driver"]["rules"]), 2)
        self.assertEqual(len(run["results"]), 2)
        r0 = run["results"][0]
        self.assertEqual(r0["ruleId"], "NVR-005")
        self.assertEqual(r0["level"], "error")
        self.assertEqual(r0.get("baselineState"), "new")
        loc = r0["locations"][0]["physicalLocation"]
        self.assertEqual(loc["artifactLocation"]["uri"], "src/a.cpp")
        self.assertEqual(loc["region"]["startLine"], 10)
        r1 = run["results"][1]
        self.assertNotIn("locations", r1)
        self.assertTrue(r1["properties"]["candidate"])
        self.assertEqual(r1["properties"]["count"], 2)

    def test_normalizes_when_no_findings(self):
        sarif = build_sarif({"mlr_violations": [
            {"rule": "FOS-001", "output_level": "ERROR", "detail": "d"}]})
        self.assertEqual(len(sarif["runs"][0]["results"]), 1)

    def test_cli_default_outputs_include_sarif(self):
        import contextlib
        import io
        import json
        import tempfile
        from arch_quality.arch_report import main as report_main

        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "src"), exist_ok=True)
            with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as f:
                f.write("# Demo\n")
            with open(os.path.join(tmp, "src", "main.py"), "w", encoding="utf-8") as f:
                f.write("def f():\n    return 1\n")
            old_argv = sys.argv
            sys.argv = ["arch-quality", tmp, "--report-mode", "local"]
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc = report_main()
            finally:
                sys.argv = old_argv
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn("Markdown report:", out)
            self.assertIn("JSON report:", out)
            self.assertIn("SARIF report:", out)
            self.assertIn("SARIF results:", out)
            self.assertNotIn('"$schema"', out)  # SARIF 只打印摘要，不刷完整 JSON
            sarif_files = [
                os.path.join(dp, f)
                for dp, _, fs in os.walk(tmp) for f in fs if f.endswith(".sarif")
            ]
            self.assertEqual(len(sarif_files), 1)
            with open(sarif_files[0], encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["version"], SARIF_VERSION)
            names = set()
            for dp, _, fs in os.walk(tmp):
                names.update(fs)
            self.assertIn("comprehensive-report.md", names)
            self.assertIn("comprehensive-report.json", names)

    def test_real_report(self):
        from arch_quality.arch_report import ComprehensiveReport
        d = ComprehensiveReport("tests/mutation/projects/bad_project_hpc").generate()
        sarif = build_sarif(d)
        self.assertGreaterEqual(len(sarif["runs"][0]["results"]), 1)


if __name__ == "__main__":
    unittest.main()