# -*- coding: utf-8 -*-
"""单引擎 CLI 公共层 + 模板~化石六引擎 JSON 输出。"""

import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality import engine_cli  # noqa: E402
from arch_quality import arch_metrics_template as template_mod  # noqa: E402
from arch_quality import arch_metrics_numerical_accuracy as numerical_mod  # noqa: E402
from arch_quality import arch_metrics_solver_physics as solver_mod  # noqa: E402
from arch_quality import arch_metrics_geometry_consistency as geometry_mod  # noqa: E402
from arch_quality import arch_metrics_anti_corruption as anti_mod  # noqa: E402
from arch_quality import arch_metrics_fossil_code as fossil_mod  # noqa: E402


def _run_main(mod, tmp, *flags):
    old_argv = sys.argv
    sys.argv = ["arch-quality-engine", tmp, *flags]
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


class TestEngineCliHelpers(unittest.TestCase):
    def test_parse_formats_default_all(self):
        class A:
            md = json = sarif = False
        self.assertEqual(engine_cli.parse_formats(A()), {"md", "json", "sarif"})

        class B:
            md = True
            json = False
            sarif = False
        self.assertEqual(engine_cli.parse_formats(B()), {"md"})

    def test_cache_and_scan(self):
        call_count = []

        def compute():
            call_count.append(1)
            return {"overall": 50.0, "dimensions": {}}

        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stdout(io.StringIO()):
                r1 = engine_cli.load_or_compute(tmp, "demo-full", compute)
                r2 = engine_cli.load_or_compute(tmp, "demo-full", compute)
                r3 = engine_cli.load_or_compute(tmp, "demo-full", compute, scan=True)
            self.assertEqual(len(call_count), 2)
            self.assertFalse(r1["scan"]["cache_hit"])
            self.assertTrue(r2["scan"]["cache_hit"])
            self.assertEqual(r3["scan"]["mode"], "full")
            self.assertFalse(r3["scan"]["cache_hit"])

    def test_render_markdown_basic(self):
        md = engine_cli.render_markdown({
            "overall": 60.0,
            "dimensions": {"d1": {"score": 70.0, "detail": {"x": 1}}},
            "nvr_violations": [{"rule": "NVR-001", "name": "n", "severity": "HIGH",
                                "output_level": "ERROR", "count": 1, "detail": "d"}],
        }, "/tmp/proj", "测试报告")
        self.assertIn("# 测试报告", md)
        self.assertIn("## 维度得分", md)
        self.assertIn("## NVR 规则违反", md)


class TestSixEngineJson(unittest.TestCase):
    def test_all_engines_json(self):
        engines = [
            ("template", template_mod, "template-metrics"),
            ("numerical", numerical_mod, "numerical-accuracy"),
            ("solver", solver_mod, "solver-physics-metrics"),
            ("geometry", geometry_mod, "geometry-consistency-metrics"),
            ("anti", anti_mod, "anti-corruption-metrics"),
            ("fossil", fossil_mod, "fossil-code-metrics"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "src"), exist_ok=True)
            with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as f:
                f.write("# Demo\n")
            with open(os.path.join(tmp, "src", "main.cpp"), "w", encoding="utf-8") as f:
                f.write("#include <vector>\ntemplate<typename T> T add(T a,T b){return a+b;}\n"
                        "int use(){ std::vector<int> v; return add(1,2); }\n")
            with open(os.path.join(tmp, "src", "main.py"), "w", encoding="utf-8") as f:
                f.write("x = 1\n")
            for name, mod, prefix in engines:
                rc, out = _run_main(mod, tmp, "--json")
                self.assertEqual(rc, 0, name)
                self.assertIn("JSON report:", out, name)
                self.assertTrue(_find(tmp, prefix + ".json"), name)


if __name__ == "__main__":
    unittest.main()
