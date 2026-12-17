# -*- coding: utf-8 -*-
"""WP-3.6 增量/缓存测试。"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality.incremental import (  # noqa: E402
    git_changed_files, read_changed_files, project_fingerprint,
    load_cached_report, save_cached_report, filter_findings,
    compare_baseline, build_incremental_view,
)
from arch_quality.sarif import build_sarif  # noqa: E402


def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, check=True)


class TestGitChangedFiles(unittest.TestCase):
    def test_no_git(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(git_changed_files(d))

    def test_modified_file(self):
        with tempfile.TemporaryDirectory() as d:
            _git(d, "init")
            _git(d, "config", "user.email", "t@example.com")
            _git(d, "config", "user.name", "t")
            p = os.path.join(d, "a.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write("a")
            _git(d, "add", ".")
            _git(d, "commit", "-m", "init")
            with open(p, "w", encoding="utf-8") as f:
                f.write("b")
            self.assertIn("a.txt", git_changed_files(d))


class TestFingerprintCache(unittest.TestCase):
    def test_fingerprint_changes(self):
        with tempfile.TemporaryDirectory() as d:
            _git(d, "init")
            _git(d, "config", "user.email", "t@example.com")
            _git(d, "config", "user.name", "t")
            p = os.path.join(d, "a.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write("a")
            _git(d, "add", ".")
            _git(d, "commit", "-m", "init")
            fp1 = project_fingerprint(d, {"profile": ["standard"]})
            with open(p, "w", encoding="utf-8") as f:
                f.write("b")
            fp2 = project_fingerprint(d, {"profile": ["standard"]})
            self.assertNotEqual(fp1, fp2)

    def test_cache_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            save_cached_report(d, "fp", {"x": 1})
            data, path = load_cached_report(d, "fp")
            self.assertEqual(data, {"x": 1})
            self.assertTrue(path.endswith(".json"))


class TestFilterBaseline(unittest.TestCase):
    def test_filter(self):
        findings = [
            {"rule": "SAR-001", "engine": "standard", "file": "src/a.cpp", "message": "a"},
            {"rule": "SAR-002", "engine": "standard", "file": "src/b.cpp", "message": "b"},
            {"rule": "HPC-001", "engine": "hpc", "file": "src/c.cpp", "message": "c"},
            {"rule": "NVR-001", "engine": "numerical", "file": None, "message": "d"},
        ]
        kept = filter_findings(findings, ["src/a.cpp"], {"hpc"})
        rules = [f["rule"] for f in kept]
        self.assertIn("SAR-001", rules)
        self.assertNotIn("SAR-002", rules)
        self.assertIn("HPC-001", rules)
        self.assertIn("NVR-001", rules)

    def test_baseline(self):
        cur = [{"rule": "A", "file": "a", "message": "m1"},
               {"rule": "B", "file": "b", "message": "m2"}]
        base = [{"rule": "A", "file": "a", "message": "m1"},
                {"rule": "C", "file": "c", "message": "m3"}]
        cur, absent = compare_baseline(cur, base)
        self.assertEqual(cur[0]["baseline_state"], "unchanged")
        self.assertEqual(cur[1]["baseline_state"], "new")
        self.assertEqual(absent[0]["rule"], "C")

    def test_build_view(self):
        report = {"findings": [
            {"rule": "SAR-001", "engine": "standard", "file": "a.cpp",
             "level": "warning", "message": "x"}],
            "mlr_violations": [{"rule": "SAR-001", "detail": "x"},
                               {"rule": "SAR-002", "detail": "y"}]}
        out = build_incremental_view(report, ["a.cpp"], baseline_findings=[],
                                     cache_hit=True, cache_path="p", fallback_engines={"hpc"})
        self.assertTrue(out["incremental"]["enabled"])
        self.assertEqual(len(out["findings"]), 1)
        self.assertEqual(out["findings"][0]["baseline_state"], "new")
        self.assertTrue(out["incremental"]["cache_hit"])
        self.assertEqual([v["rule"] for v in out["mlr_violations"]], ["SAR-001"])

    def test_read_changed_files_list(self):
        self.assertEqual(read_changed_files("a.cpp,b.py"), ["a.cpp", "b.py"])


class TestSarifBaselineState(unittest.TestCase):
    def test_unchanged(self):
        report = {"findings": [{"rule": "A", "level": "note", "message": "m",
                                "baseline_state": "unchanged"}]}
        sarif = build_sarif(report)
        self.assertEqual(sarif["runs"][0]["results"][0]["baselineState"], "unchanged")


if __name__ == "__main__":
    unittest.main()