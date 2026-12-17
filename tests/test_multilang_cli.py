# -*- coding: utf-8 -*-
"""多语言评估 CLI：默认 full、--scan 语义、md/json/sarif 输出。"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality import arch_metrics_multilang as mod  # noqa: E402


def _write_project(root):
    os.makedirs(os.path.join(root, "src"), exist_ok=True)
    with open(os.path.join(root, "src", "a.py"), "w", encoding="utf-8") as f:
        f.write("x = 1\n")
    with open(os.path.join(root, "src", "b.cpp"), "w", encoding="utf-8") as f:
        f.write("int f() { return 1; }\n")


def _run_main(tmp, *flags):
    old_argv = sys.argv
    sys.argv = ["arch-quality-multilang", tmp, *flags]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = mod.main()
    finally:
        sys.argv = old_argv
    return rc, buf.getvalue()


def _find(tmp, name):
    for dp, _, fs in os.walk(tmp):
        if name in fs:
            return os.path.join(dp, name)
    return ""


def _json_report(tmp):
    p = _find(tmp, "multilang-metrics.json")
    if not p:
        return {}
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)


def _fake_full():
    dims = ["coupling_intensity", "impact_radius", "call_depth",
            "binding_consistency", "script_boundary", "cross_lang_cycles"]
    return {
        "overall": 50.0,
        "weights_source": "test",
        "is_single_language": False,
        "languages": ["python", "cpp"],
        "dimensions": {k: {"score": 50.0, "detail": {}} for k in dims},
        "dim_names": {k: k for k in dims},
        "mlr_violations": [],
        "files": {"total": 2, "by_lang": {"python": 1, "cpp": 1}},
        "fortran_mapping": {},
    }


def _fake_mlr():
    return [{"rule": "MLR-001", "name": "测试规则", "severity": "HIGH",
             "output_level": "WARNING", "count": 1, "detail": "d"}]


class TestMultilangCli(unittest.TestCase):
    def test_default_outputs_and_full_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            rc, out = _run_main(tmp)
            self.assertEqual(rc, 0)
            self.assertIn("Scan mode: incremental", out)
            for name in ("multilang-metrics.md", "multilang-metrics.json",
                         "multilang-metrics.sarif"):
                self.assertTrue(_find(tmp, name), name)
            data = _json_report(tmp)
            self.assertIn("overall", data)
            self.assertEqual(len(data.get("dimensions", {})), 6)
            self.assertIn("mlr_violations", data)
            self.assertEqual(data["scan"]["mode"], "incremental")
            self.assertFalse(data["scan"]["cache_hit"])
            md = open(_find(tmp, "multilang-metrics.md"), encoding="utf-8-sig").read()
            self.assertIn("# 多语言混合依赖评估报告", md)
            self.assertIn("## 维度得分", md)
            self.assertIn("## MLR 规则违反", md)
            sarif = json.load(open(_find(tmp, "multilang-metrics.sarif"), encoding="utf-8"))
            self.assertEqual(sarif["version"], "2.1.0")

    def test_cache_scan_and_mlr_only_cache_are_separate(self):
        init_calls = []
        full_calls = []
        mlr_calls = []

        class FakeMetrics:
            def __init__(self, root, build_dir=""):
                init_calls.append(root)

            def all_metrics(self):
                full_calls.append(1)
                return _fake_full()

            def check_mlr_rules(self):
                mlr_calls.append(1)
                return _fake_mlr()

        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            with mock.patch.object(mod, "MultilangMetrics", FakeMetrics):
                rc, out = _run_main(tmp, "--full", "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=False", out)
                self.assertEqual(len(full_calls), 1)
                self.assertEqual(len(mlr_calls), 0)

                rc, out = _run_main(tmp, "--full", "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=True", out)
                self.assertEqual(len(full_calls), 1)

                rc, out = _run_main(tmp, "--scan", "--full", "--json")
                self.assertEqual(rc, 0)
                self.assertIn("Scan mode: full", out)
                self.assertEqual(len(full_calls), 2)
                self.assertEqual(_json_report(tmp)["scan"]["mode"], "full")

                # mlr-only 使用独立缓存，不应命中 full 缓存
                rc, out = _run_main(tmp, "--mlr-only", "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=False", out)
                self.assertEqual(len(mlr_calls), 1)
                data = _json_report(tmp)
                self.assertNotIn("overall", data)
                self.assertEqual(data["mlr_violations"][0]["rule"], "MLR-001")

                rc, out = _run_main(tmp, "--mlr-only", "--json")
                self.assertEqual(rc, 0)
                self.assertIn("cache_hit=True", out)
                self.assertEqual(len(mlr_calls), 1)

    def test_only_selected_format_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            rc, _ = _run_main(tmp, "--md")
            self.assertEqual(rc, 0)
            self.assertTrue(_find(tmp, "multilang-metrics.md"))
            self.assertFalse(_find(tmp, "multilang-metrics.json"))
            self.assertFalse(_find(tmp, "multilang-metrics.sarif"))


if __name__ == "__main__":
    unittest.main()
