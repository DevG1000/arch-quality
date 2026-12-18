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

    def test_registry_packaged_and_synced(self):
        self.assertIn("meta_model_registry.json", _read("pyproject.toml"))
        pkg = os.path.join(ROOT, "src", "arch_quality", "meta_model_registry.json")
        self.assertTrue(os.path.exists(pkg))
        with open(os.path.join(ROOT, "meta_model_registry.json"), encoding="utf-8-sig") as f:
            root_reg = f.read()
        with open(pkg, encoding="utf-8-sig") as f:
            pkg_reg = f.read()
        self.assertEqual(root_reg, pkg_reg, "包内 registry 与根 registry 不一致")

    def test_build_smoke_covers_cli_plugin_opencode(self):
        text = _read("scripts/build_package.py")
        for token in ("arch-quality-plugin", "arch-quality-opencode",
                      "plugin-report.json", "--sarif", "--plugin-dir"):
            self.assertIn(token, text, token)

    def test_build_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "build_package.py")))


if __name__ == "__main__":
    unittest.main()