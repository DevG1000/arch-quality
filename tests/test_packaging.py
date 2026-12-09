# -*- coding: utf-8 -*-
"""WP-3.7 打包与 Docker 结构测试（兼容 Python 3.10）。"""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return f.read()


class TestPackaging(unittest.TestCase):
    def test_project_metadata(self):
        text = _read("pyproject.toml")
        self.assertIn('name = "arch-quality"', text)
        self.assertIn("version = ", text)
        self.assertIn('arch-quality = "arch_quality.arch_report:main"', text)
        self.assertIn("build>=1.0", text)

    def test_package_data_skills(self):
        self.assertIn("skills/*.md", _read("pyproject.toml"))

    def test_dockerfile(self):
        text = _read("Dockerfile")
        self.assertIn("FROM python:", text)
        self.assertIn("ENTRYPOINT", text)
        self.assertIn("arch-quality", text)

    def test_dockerignore(self):
        text = _read(".dockerignore")
        for k in (".git", "tests", "dist"):
            self.assertIn(k, text)

    def test_build_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "build_package.py")))


if __name__ == "__main__":
    unittest.main()