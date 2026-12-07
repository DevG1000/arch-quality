# -*- coding: utf-8 -*-
"""aggregate_runtime_checks.py 双版本 api_compat 汇总测试。"""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import aggregate_runtime_checks as agg  # noqa: E402


def _write(tmp, name, version, euler="PASS", closure="PASS", api="KNOWN_HOLE"):
    p = os.path.join(tmp, name)
    data = {"occt_version": version, "checks": [
        {"check": "euler", "status": euler},
        {"check": "closure", "status": closure},
        {"check": "api_compat", "status": api},
    ]}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return p


def _run(paths):
    buf = io.StringIO()
    with redirect_stdout(buf):
        agg.main(paths)
    return buf.getvalue()


class TestAggregateRuntimeChecks(unittest.TestCase):
    def test_single_known_hole(self):
        with tempfile.TemporaryDirectory() as d:
            out = _run([_write(d, "a.json", "8.0.1")])
            self.assertIn("api_compat=KNOWN_HOLE", out)

    def test_dual_same_version_known_hole(self):
        with tempfile.TemporaryDirectory() as d:
            out = _run([_write(d, "a.json", "8.0.1"), _write(d, "b.json", "8.0.1")])
            self.assertIn("api_compat=KNOWN_HOLE", out)

    def test_dual_different_pass(self):
        with tempfile.TemporaryDirectory() as d:
            out = _run([_write(d, "a.json", "7.6.3"), _write(d, "b.json", "8.0.1")])
            self.assertIn("api_compat=PASS", out)

    def test_dual_one_warn(self):
        with tempfile.TemporaryDirectory() as d:
            out = _run([_write(d, "a.json", "7.6.3", euler="WARN"),
                        _write(d, "b.json", "8.0.1")])
            self.assertIn("api_compat=WARN", out)

    def test_unreadable_graceful(self):
        with tempfile.TemporaryDirectory() as d:
            out = _run([os.path.join(d, "missing.json")])
            self.assertIn("unreadable", out)


if __name__ == "__main__":
    unittest.main()