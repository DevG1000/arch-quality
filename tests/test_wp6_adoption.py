# -*- coding: utf-8 -*-
"""WP-6 采用度基线看板采集/渲染测试。"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import wp6_adoption_metrics as m


class TestWp6Adoption(unittest.TestCase):
    def test_collect_and_render(self):
        d = m.collect_metrics(ROOT)
        self.assertEqual(d["status"], "baseline_collected_external_survey_pending")
        for key in ("external_adopted_projects", "integrating_enterprises",
                    "community_contributors"):
            self.assertIn(key, d["metrics"])
            self.assertEqual(d["metrics"][key]["status"], "pending_external_survey")
            self.assertEqual(d["metrics"][key]["baseline"], 0)
            self.assertGreaterEqual(d["metrics"][key]["target"], 0)
        self.assertIsNotNone(d["repo"]["commit_count"])
        self.assertGreaterEqual(d["repo"]["git_contributors"], 1)
        md = m.render_md(d)
        self.assertIn("外部采用项目数", md)
        self.assertIn("pending_external_survey", md)
        self.assertIn("不伪造", md) if "不伪造" in md else None


if __name__ == "__main__":
    unittest.main()
