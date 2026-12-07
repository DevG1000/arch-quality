"""H3 WP-11: cross-environment probe/summary tests."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import cross_env_summary as summary

try:
    import yaml  # noqa: F401
    _HAVE_YAML = True
except ImportError:
    _HAVE_YAML = False


def probe(os_name, py, overall=70.42, **dims):
    return {"os": os_name, "python": py, "overall": overall,
            "dimensions": dims or {"structural": 79.32, "numerical": 87.0}}


class TestCrossEnvSummary(unittest.TestCase):
    def test_identical_probes_pass(self):
        r = summary.compare([probe("Linux", "3.12"), probe("Windows", "3.11")])
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["rows"]), 2)
        self.assertEqual(r["rows"][0]["overall_diff"], 0.0)

    def test_score_drift_fails(self):
        r = summary.compare([
            probe("Linux", "3.12", overall=70.42),
            probe("Windows", "3.11", overall=72.0),
        ])
        self.assertFalse(r["ok"])
        self.assertGreater(r["rows"][1]["overall_diff"], 0.5)

    def test_markdown_contains_verdict(self):
        r = summary.compare([probe("Linux", "3.12"), probe("macOS", "3.10")])
        md = summary.render_md(r)
        self.assertIn("H3 WP-11", md)
        self.assertIn("PASS", md)


@unittest.skipUnless(_HAVE_YAML, "pyyaml not installed (pip install .[config])")
class TestWorkflowMatrix(unittest.TestCase):
    def test_cross_env_jobs_declared(self):
        import yaml
        path = os.path.join(os.path.dirname(__file__), "..", ".github", "workflows", "arch-quality-ci.yml")
        with open(path, encoding="utf-8") as f:
            wf = yaml.safe_load(f)
        self.assertIn("cross-env", wf["jobs"])
        self.assertIn("cross-env-summary", wf["jobs"])
        matrix = wf["jobs"]["cross-env"]["strategy"]["matrix"]
        self.assertEqual(set(matrix["os"]), {"ubuntu-latest", "windows-latest", "macos-latest"})
        self.assertEqual(matrix["python-version"], ["3.10", "3.11", "3.12"])


if __name__ == "__main__":
    unittest.main()
