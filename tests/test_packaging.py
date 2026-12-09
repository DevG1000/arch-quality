# -*- coding: utf-8 -*-
"""WP-3.7 打包与 Docker 结构测试。"""

import os
import tomllib
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestPackaging(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "pyproject.toml"), "rb") as f:
            self.p = tomllib.load(f)

    def test_project_metadata(self):
        p = self.p["project"]
        self.assertEqual(p["name"], "arch-quality")
        self.assertTrue(p["version"])
        self.assertIn("arch-quality", p["scripts"])
        self.assertTrue(any(d.startswith("build") for d in p["optional-dependencies"]["dev"]))

    def test_package_data_skills(self):
        data = self.p["tool"]["setuptools"]["package-data"]["arch_quality"]
        self.assertIn("skills/*.md", data)

    def test_dockerfile(self):
        text = open(os.path.join(ROOT, "Dockerfile"), encoding="utf-8").read()
        self.assertIn("FROM python:", text)
        self.assertIn("ENTRYPOINT", text)
        self.assertIn("arch-quality", text)

    def test_dockerignore(self):
        text = open(os.path.join(ROOT, ".dockerignore"), encoding="utf-8").read()
        for k in (".git", "tests", "dist"):
            self.assertIn(k, text)

    def test_build_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "build_package.py")))


if __name__ == "__main__":
    unittest.main()
