"""H3 WP-10: score trend dashboard tests."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import score_trend_dashboard as dash


HISTORY = [
    {"date": "2026-11-01 10:00:00", "overall_score": 50.0, "structural": 55.0,
     "design": 60.0, "documentation": 40.0, "evolution": 45.0},
    {"date": "2026-11-10 10:00:00", "overall_score": 55.0, "structural": 58.0,
     "design": 62.0, "documentation": 42.0, "evolution": 47.0},
    {"date": "2026-11-20 10:00:00", "overall_score": 58.0, "structural": 60.0,
     "design": 63.0, "documentation": 44.0, "evolution": 50.0},
]


class TestTrendDashboard(unittest.TestCase):
    def test_html_contains_chart_and_values(self):
        html = dash.build_dashboard(HISTORY, "demo")
        self.assertIn("demo 评分趋势看板", html)
        self.assertIn("<svg", html)
        self.assertIn("首末变化", html)
        self.assertIn("+8.00", html)
        self.assertIn("2026-11-20", html)

    def test_markdown_table(self):
        md = dash.render_markdown(HISTORY, "demo")
        self.assertIn("| 日期 | 总分 | 结构 | 设计 | 文档 | 演进 |", md)
        self.assertIn("| 2026-11-20 10:00:00 | 58.0 | 60.0 | 63.0 | 44.0 | 50.0 |", md)

    def test_empty_history(self):
        html = dash.build_dashboard([], "empty")
        self.assertIn("暂无历史数据", html)


if __name__ == "__main__":
    unittest.main()
