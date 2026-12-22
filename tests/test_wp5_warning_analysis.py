# -*- coding: utf-8 -*-
"""H4 WP-5.2 交叉验证 WARNING 分析测试。"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestWP5WarningAnalysis(unittest.TestCase):
    def test_warning_analysis_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_warning_analysis.py"),
                 "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, r.stderr)
            jp = os.path.join(tmp, "H4-WP5交叉验证WARNING分析.json")
            mp = os.path.join(tmp, "H4-WP5交叉验证WARNING分析.md")
            self.assertTrue(os.path.exists(jp))
            self.assertTrue(os.path.exists(mp))
            data = json.loads(Path(jp).read_text(encoding="utf-8"))
            self.assertEqual(len(data["warnings"]), 2)
            by_engine = {e["engine"]: e for e in data["engines"]}
            num = by_engine["numerical"]
            self.assertEqual(num["verdict"], "WARNING")
            self.assertEqual([o["fold"] for o in num["outliers"]], ["FEniCSx"])
            solver = by_engine["solver_physics"]
            self.assertEqual(solver["verdict"], "WARNING")
            self.assertEqual({o["fold"] for o in solver["outliers"]},
                             {"sp_moose", "sp_openfoam"})
            self.assertIn("口径", Path(mp).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
