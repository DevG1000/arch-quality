# -*- coding: utf-8 -*-
"""标准评估 CLI：--scan 语义 + md/json/sarif 输出 + 缓存。"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality import arch_metrics_standard as mod  # noqa: E402


def _write_project(root):
    os.makedirs(os.path.join(root, "src"), exist_ok=True)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Demo\n")
    with open(os.path.join(root, "src", "main.py"), "w", encoding="utf-8") as f:
        f.write("def add(a, b):\n    return a + b\n")


def _run_main(tmp, *flags):
    old_argv = sys.argv
    sys.argv = ["arch-quality-standard", tmp, *flags]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = mod.main()
    finally:
        sys.argv = old_argv
    return rc, buf.getvalue()


def _json_report(tmp):
    for dp, _, fs in os.walk(tmp):
        if "standard-metrics.json" in fs:
            with open(os.path.join(dp, "standard-metrics.json"), encoding="utf-8-sig") as f:
                return json.load(f)
    return {}


def _find(tmp, name):
    for dp, _, fs in os.walk(tmp):
        if name in fs:
            return os.path.join(dp, name)
    return ""


class TestStandardCli(unittest.TestCase):
    def test_default_outputs_are_md_json_sarif(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            rc, out = _run_main(tmp)
            self.assertEqual(rc, 0)
            self.assertIn("Scan mode: incremental", out)
            for name in ("standard-metrics.md", "standard-metrics.json",
                         "standard-metrics.sarif"):
                self.assertTrue(_find(tmp, name), name)
            md = open(_find(tmp, "standard-metrics.md"), encoding="utf-8-sig").read()
            self.assertIn("# 标准架构质量评估报告", md)
            self.assertIn("## SAR 规则违反", md)
            sarif = json.load(open(_find(tmp, "standard-metrics.sarif"), encoding="utf-8"))
            self.assertEqual(sarif["version"], "2.1.0")
            data = _json_report(tmp)
            self.assertEqual(data["scan"]["mode"], "incremental")
            self.assertFalse(data["scan"]["cache_hit"])

    def test_incremental_cache_and_scan_bypass(self):
        calls = []

        class FakeMetrics:
            def __init__(self, root):
                calls.append(root)

            def all_metrics(self):
                return {
                    "overall": 50.0,
                    "structural": {"score": 50.0, "weight": 0.3,
                                   "details": {"modularity": 50.0}},
                    "design": {"score": 50.0, "weight": 0.25,
                               "details": {"solid": 50.0}},
                    "documentation": {"score": 50.0, "weight": 0.2,
                                      "details": {"readme": 50.0}},
                    "evolution": {"score": 50.0, "weight": 0.25,
                                  "details": {"scores": {"git_activity": 50.0}}},
                    "files": {"total": 1, "total_lines": 2,
                              "by_lang": {"python": 1}, "files_detail": []},
                    "weights_source": "test",
                    "sar_violations": [],
                }

        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            with mock.patch.object(mod, "StandardMetrics", FakeMetrics):
                rc, out = _run_main(tmp, "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=False", out)
                self.assertEqual(len(calls), 1)
                self.assertFalse(_json_report(tmp)["scan"]["cache_hit"])

                rc, out = _run_main(tmp, "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=True", out)
                self.assertEqual(len(calls), 1)
                self.assertTrue(_json_report(tmp)["scan"]["cache_hit"])

                rc, out = _run_main(tmp, "--json", "--scan")
                self.assertEqual(rc, 0)
                self.assertIn("Scan mode: full", out)
                self.assertIn("cache_hit=False", out)
                self.assertEqual(len(calls), 2)
                data = _json_report(tmp)
                self.assertEqual(data["scan"]["mode"], "full")
                self.assertFalse(data["scan"]["cache_hit"])

    def test_only_selected_format_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            rc, _ = _run_main(tmp, "--md")
            self.assertEqual(rc, 0)
            self.assertTrue(_find(tmp, "standard-metrics.md"))
            self.assertFalse(_find(tmp, "standard-metrics.json"))
            self.assertFalse(_find(tmp, "standard-metrics.sarif"))


if __name__ == "__main__":
    unittest.main()
