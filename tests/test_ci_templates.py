# -*- coding: utf-8 -*-
"""WP-3.4 CI 模板结构测试。"""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CI = os.path.join(ROOT, "integrations", "ci")

try:
    import yaml
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False


def _read(rel):
    with open(os.path.join(CI, rel), encoding="utf-8-sig") as f:
        return f.read()


@unittest.skipUnless(HAVE_YAML, "pyyaml not installed")
class TestCITemplates(unittest.TestCase):
    def test_action_composite(self):
        d = yaml.safe_load(_read("github/action.yml"))
        self.assertEqual(d["runs"]["using"], "composite")
        text = _read("github/action.yml")
        self.assertIn("arch-quality", text)
        self.assertIn("--sarif", text)

    def test_github_workflow_review_and_gate(self):
        d = yaml.safe_load(_read("github/arch-quality-review.yml"))
        jobs = d["jobs"]
        self.assertEqual(jobs["review"]["continue-on-error"], True)
        self.assertIn("gate", jobs)
        text = _read("github/arch-quality-review.yml")
        self.assertIn("upload-sarif", text)

    def test_gitlab_templates(self):
        d = yaml.safe_load(_read("gitlab/arch-quality.gitlab-ci.yml"))
        self.assertEqual(d["arch-quality-review"]["allow_failure"], True)
        self.assertEqual(d["arch-quality-gate"]["allow_failure"], False)

    def test_example_config_valid(self):
        d = yaml.safe_load(_read("archquality.example.yml"))
        self.assertIn("thresholds", d)
        self.assertIn("output", d)


class TestJenkinsSnippet(unittest.TestCase):
    def test_jenkins_nonblocking(self):
        text = _read("jenkins/Jenkinsfile.snippet")
        self.assertIn("catchError", text)
        self.assertIn("arch-quality", text)
        self.assertIn("--sarif", text)


if __name__ == "__main__":
    unittest.main()