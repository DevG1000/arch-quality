# -*- coding: utf-8 -*-
"""CI 培训与发布包对外 CI 资产测试。"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, "ci", "examples", "ci-demo")


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return f.read()


class TestCIAssets(unittest.TestCase):
    def test_ci_files_exist(self):
        for rel in (
            "ci/README.md",
            "ci/config/archquality.example.yml",
            "ci/templates/github-actions.yml",
            "ci/templates/gitlab-ci.yml",
            "ci/templates/generic-shell.md",
            "ci/examples/ci-demo/README.md",
            "ci/examples/ci-demo/archquality.pass.yml",
            "ci/examples/ci-demo/archquality.fail.yml",
            "ci/examples/ci-demo/src/main.cpp",
            "contributor/ci/README.md",
        ):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), rel)

    def test_user_templates_have_ci_essentials(self):
        gha = _read("ci/templates/github-actions.yml")
        for needle in ("arch-quality", "--sarif", "--config", "upload-artifact", "upload-sarif"):
            self.assertIn(needle, gha)
        gitlab = _read("ci/templates/gitlab-ci.yml")
        for needle in ("arch-quality", "--config", "artifacts", "reports/"):
            self.assertIn(needle, gitlab)
        readme = _read("ci/README.md")
        for needle in ("fail_on", "contributor/ci", "level: error", "reports-pass"):
            self.assertIn(needle, readme)

    def test_training_ci_content(self):
        w4 = _read("docs/zh/能力输出/04-培训包/workshop-04-CI门禁与流水线.md")
        for needle in ("Workshop 4", "fail_on", "GitHub Actions", "GitLab CI", "SARIF", "ci/examples/ci-demo"):
            self.assertIn(needle, w4)
        readme = _read("docs/zh/能力输出/04-培训包/README.md")
        self.assertIn("Workshop 4", readme)
        self.assertIn("workshop-04-CI门禁与流水线.md", readme)
        guide = _read("docs/zh/能力输出/04-培训包/facilitator-guide.md")
        self.assertIn("Workshop 4", guide)

    def test_demo_configs_are_valid_and_lowercase(self):
        import yaml
        pass_cfg = yaml.safe_load(_read("ci/examples/ci-demo/archquality.pass.yml"))
        fail_cfg = yaml.safe_load(_read("ci/examples/ci-demo/archquality.fail.yml"))
        self.assertEqual(pass_cfg["thresholds"]["fail_on"], [])
        self.assertEqual(fail_cfg["thresholds"]["fail_on"], [{"level": "error"}])

    def test_demo_pass_and_fail_exit_codes(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            demo = os.path.join(d, "ci-demo")
            shutil.copytree(DEMO, demo)
            env = dict(os.environ)
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUTF8"] = "1"
            base = [sys.executable, "-m", "arch_quality", demo, "--json", "--md", "--sarif",
                    "--report-mode", "local"]
            r = subprocess.run(base + ["--config", os.path.join(demo, "archquality.pass.yml"),
                                       "--output-dir", "reports-pass"],
                               cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for fn in ("comprehensive-report.md", "comprehensive-report.json", "comprehensive-report.sarif"):
                self.assertTrue(os.path.isfile(os.path.join(demo, "reports-pass", fn)), fn)
            r = subprocess.run(base + ["--config", os.path.join(demo, "archquality.fail.yml"),
                                       "--output-dir", "reports-fail"],
                               cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(os.path.join(demo, "reports-fail", "comprehensive-report.json"), encoding="utf-8-sig") as f:
                data = json.load(f)
            self.assertTrue(any(x.get("level") == "error" for x in data.get("findings", [])))


if __name__ == "__main__":
    unittest.main()
