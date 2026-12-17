# -*- coding: utf-8 -*-
"""H4 WP-4.3 插件 SDK 测试。"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality import plugin_sdk  # noqa: E402
from arch_quality.sarif import build_sarif  # noqa: E402

PLUGIN_DIR = os.path.join(os.path.dirname(__file__), "..", "examples", "plugins")


def _write_project(root):
    os.makedirs(os.path.join(root, "src"), exist_ok=True)
    with open(os.path.join(root, "src", "good.py"), "w", encoding="utf-8") as f:
        f.write("# SPDX-License-Identifier: MIT\nx = 1\n")
    with open(os.path.join(root, "src", "bad.py"), "w", encoding="utf-8") as f:
        f.write("# TODO fix me\nx = 2\n")


class TestPluginSDK(unittest.TestCase):
    def test_demo_plugin_result_and_sarif(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            plugins = plugin_sdk.load_plugins([PLUGIN_DIR])
            self.assertGreaterEqual(len(plugins), 1)
            result = plugin_sdk.run_plugins(plugins, tmp)
            self.assertEqual(result["plugins"][0]["id"], "demo-docs")
            self.assertIn("demo.docs", result["dimensions"])
            self.assertLess(result["overall"], 100)
            rules = {v["rule"]: v for v in result["plugin_violations"]}
            self.assertIn("DEMO-001", rules)
            self.assertIn("DEMO-002", rules)
            self.assertEqual(rules["DEMO-002"]["severity"], "LOW")
            self.assertEqual(rules["DEMO-002"]["output_level"], "INFO")
            self.assertTrue(any(f["rule"] == "DEMO-002" for f in result["findings"]))
            sarif = build_sarif(result)
            self.assertEqual(sarif["version"], "2.1.0")
            self.assertGreaterEqual(len(sarif["runs"][0]["results"]), 2)

    def test_cli_outputs_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            old_argv = sys.argv
            sys.argv = ["plugin-sdk", "--plugin-dir", PLUGIN_DIR, tmp, "--json"]
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc = plugin_sdk.main()
            finally:
                sys.argv = old_argv
            self.assertEqual(rc, 0)
            self.assertIn("JSON report:", buf.getvalue())
            found = ""
            for dp, _, fs in os.walk(tmp):
                if "plugin-report.json" in fs:
                    found = os.path.join(dp, "plugin-report.json")
            self.assertTrue(found)
            with open(found, encoding="utf-8-sig") as f:
                data = json.load(f)
            self.assertEqual(data["plugins"][0]["id"], "demo-docs")

    def test_cli_outputs_md_json_sarif(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            old_argv = sys.argv
            sys.argv = ["plugin-sdk", "--plugin-dir", PLUGIN_DIR, tmp,
                        "--md", "--json", "--sarif"]
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc = plugin_sdk.main()
            finally:
                sys.argv = old_argv
            self.assertEqual(rc, 0)
            names = set()
            for dp, _, fs in os.walk(tmp):
                names.update(fs)
            self.assertIn("plugin-report.md", names)
            self.assertIn("plugin-report.json", names)
            self.assertIn("plugin-report.sarif", names)

    def test_duplicate_rule_id_rejected(self):
        def detector(ctx):
            return []

        bad = type("BadPlugin", (plugin_sdk.Plugin,), {
            "id": "bad",
            "name": "bad",
            "dimensions": lambda self: [
                plugin_sdk.DimensionSpec(
                    id="bad.dim",
                    name="bad",
                    rules=[
                        plugin_sdk.RuleSpec(id="BAD-001", name="a", detector=detector),
                        plugin_sdk.RuleSpec(id="BAD-001", name="b", detector=detector),
                    ],
                )
            ],
        })()
        with self.assertRaises(plugin_sdk.PluginError):
            plugin_sdk.run_plugins([bad], ".")

    def test_load_plugin_without_export_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "empty_plugin.py")
            with open(p, "w", encoding="utf-8") as f:
                f.write("x = 1\n")
            with self.assertRaises(plugin_sdk.PluginError):
                plugin_sdk.load_plugin_file(p)

    def test_source_files_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_project(tmp)
            with open(os.path.join(tmp, "src", "a.cpp"), "w", encoding="utf-8") as f:
                f.write("int f();\n")
            ctx = plugin_sdk.PluginContext.from_root(tmp)
            py_files = ctx.source_files([".py"])
            self.assertEqual(len(py_files), 2)
            self.assertTrue(all(f["ext"] == ".py" for f in py_files))


if __name__ == "__main__":
    unittest.main()
