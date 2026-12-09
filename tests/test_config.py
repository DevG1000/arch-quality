# -*- coding: utf-8 -*-
"""WP-3.3 .archquality.yml 配置测试。"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality.config import (  # noqa: E402
    load_archquality_config, validate_config, filter_report_ignores, evaluate_fail_on,
    merge_weight_overrides,
)

try:
    import yaml  # noqa: F401
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False


class TestConfigDefaults(unittest.TestCase):
    def test_defaults_without_file(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = load_archquality_config(d)
            self.assertEqual(cfg["config_source"], "none")
            self.assertIsNone(cfg["profile"])
            self.assertEqual(cfg["engines"], {"enable": [], "disable": []})
            self.assertEqual(cfg["output"]["format"], [])


@unittest.skipUnless(HAVE_YAML, "pyyaml not installed")
class TestConfigFile(unittest.TestCase):
    def _write(self, d, text):
        p = os.path.join(d, ".archquality.yml")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def test_load_file(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "profile: [standard, multilang]\n"
                           "engines: { enable: [numerical], disable: [hpc] }\n"
                           "weights: { dim.numerical: 0.12 }\n"
                           "ignore: { paths: ['build/**'], rules: [SAR-009] }\n"
                           "thresholds: { fail_on: [{ level: error, severity: HIGH }] }\n"
                           "output: { format: [sarif, md] }\n")
            cfg = load_archquality_config(d)
            self.assertNotEqual(cfg["config_source"], "none")
            self.assertEqual(cfg["profile"], ["standard", "multilang"])
            self.assertEqual(cfg["engines"]["enable"], ["numerical"])
            self.assertEqual(cfg["weights"]["dim.numerical"], 0.12)
            self.assertEqual(cfg["output"]["format"], ["sarif", "md"])

    def test_unknown_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "foo: 1\n")
            with self.assertRaises(ValueError):
                load_archquality_config(d)

    def test_invalid_output_format_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "output: { format: [xml] }\n")
            with self.assertRaises(ValueError):
                load_archquality_config(d)

    def test_invalid_weight_dim_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "weights: { foo: 0.1 }\n")
            with self.assertRaises(ValueError):
                load_archquality_config(d)


    def test_missing_cli_path_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                load_archquality_config(d, os.path.join(d, "nope.yml"))

class TestConfigHelpers(unittest.TestCase):
    def test_filter_ignores(self):
        report = {"mlr_violations": [
            {"rule": "SAR-009", "detail": "x"},
            {"rule": "NVR-001", "detail": "y", "file": "build/a.cpp"},
            {"rule": "NVR-002", "detail": "z", "file": "src/b.cpp"},
        ]}
        out = filter_report_ignores(report, {"rules": ["SAR-009"], "paths": ["build/*"]})
        self.assertEqual([f["rule"] for f in out["findings"]], ["NVR-002"])

    def test_merge_weight_overrides_keeps_base(self):
        from arch_quality.arch_core import calc_activate_subset
        merged = merge_weight_overrides({"dim.numerical": 0.5})
        self.assertGreater(merged["dim.structural"], 0)
        self.assertEqual(merged["dim.numerical"], 0.5)
        norm = calc_activate_subset(["nvr"], weights=merged)
        self.assertAlmostEqual(sum(norm.values()), 1.0, places=6)

    def test_evaluate_fail_on(self):
        findings = [
            {"rule": "NVR-005", "level": "error", "severity": "HIGH"},
            {"rule": "SAR-009", "level": "note", "severity": "LOW"},
        ]
        self.assertTrue(evaluate_fail_on(findings, [{"level": "error", "severity": "HIGH"}]))
        self.assertTrue(evaluate_fail_on(findings, [{"rule": "NVR-005", "max": 0}]))
        self.assertFalse(evaluate_fail_on(findings, [{"rule": "NVR-005", "max": 1}]))
        self.assertFalse(evaluate_fail_on(findings, []))


if __name__ == "__main__":
    unittest.main()