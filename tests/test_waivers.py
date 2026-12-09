# -*- coding: utf-8 -*-
"""WP-3.5 豁免审批流测试。"""

import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from arch_quality.waivers import (  # noqa: E402
    validate_waiver, load_waivers, apply_waivers,
)
from arch_quality.sarif import build_sarif  # noqa: E402

TODAY = date(2026, 12, 8)
BASE = {"rule": "SAR-009", "reason": "legacy", "owner": "@team",
        "expires": "2030-01-01", "approved_by": "board"}


class TestWaiverValidation(unittest.TestCase):
    def test_missing_field(self):
        with self.assertRaises(ValueError):
            validate_waiver({"rule": "SAR-009"})

    def test_invalid_expires(self):
        w = dict(BASE, expires="not-a-date")
        with self.assertRaises(ValueError):
            validate_waiver(w)

    def test_invalid_action(self):
        with self.assertRaises(ValueError):
            validate_waiver(dict(BASE, action="ignore"))


class TestWaiverApply(unittest.TestCase):
    def _report(self):
        return {"mlr_violations": [
            {"rule": "SAR-009", "output_level": "WARNING", "detail": "x"},
            {"rule": "NVR-001", "output_level": "ERROR", "detail": "y"},
        ]}

    def test_downgrade(self):
        out = apply_waivers(self._report(), [BASE], today=TODAY)
        fs = {f["rule"]: f for f in out["findings"]}
        self.assertTrue(fs["SAR-009"]["waived"])
        self.assertEqual(fs["SAR-009"]["level"], "note")
        self.assertEqual(fs["NVR-001"]["level"], "error")
        self.assertEqual(len(out["waiver_audit"]["applied"]), 1)

    def test_suppress(self):
        w = dict(BASE, rule="NVR-001", action="suppress")
        out = apply_waivers(self._report(), [w], today=TODAY)
        self.assertEqual([f["rule"] for f in out["findings"]], ["SAR-009"])

    def test_expired_not_applied(self):
        w = dict(BASE, expires="2000-01-01")
        out = apply_waivers(self._report(), [w], today=TODAY)
        fs = {f["rule"]: f for f in out["findings"]}
        self.assertFalse(fs["SAR-009"]["waived"])
        self.assertEqual(fs["SAR-009"]["level"], "warning")
        self.assertEqual(len(out["waiver_audit"]["expired"]), 1)

    def test_path_match(self):
        w = dict(BASE, rule=None, path="src/legacy/**")
        report = {"mlr_violations": [
            {"rule": "SAR-009", "file": "src/legacy/a.cpp", "output_level": "WARNING", "detail": "x"},
            {"rule": "SAR-009", "file": "src/new/b.cpp", "output_level": "WARNING", "detail": "y"},
        ]}
        out = apply_waivers(report, [w], today=TODAY)
        waived = [f for f in out["findings"] if f["waived"]]
        self.assertEqual(len(waived), 1)
        self.assertEqual(waived[0]["file"], "src/legacy/a.cpp")


class TestWaiverSarif(unittest.TestCase):
    def test_suppressions(self):
        report = {"findings": [{
            "rule": "SAR-009", "level": "note", "message": "x",
            "waived": True, "waiver_reason": "legacy",
        }]}
        sarif = build_sarif(report)
        result = sarif["runs"][0]["results"][0]
        self.assertEqual(result["suppressions"][0]["kind"], "external")


@unittest.skipUnless(__import__("importlib").util.find_spec("yaml") is not None, "pyyaml not installed")
class TestWaiverFile(unittest.TestCase):
    def test_load_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "waivers.yml")
            with open(p, "w", encoding="utf-8") as f:
                f.write("waivers:\n"
                        "  - rule: SAR-009\n"
                        "    reason: legacy\n"
                        "    owner: '@team'\n"
                        "    expires: '2030-01-01'\n"
                        "    approved_by: board\n")
            waivers, src = load_waivers(d, "waivers.yml")
            self.assertEqual(len(waivers), 1)
            self.assertTrue(src.endswith("waivers.yml"))


if __name__ == "__main__":
    unittest.main()