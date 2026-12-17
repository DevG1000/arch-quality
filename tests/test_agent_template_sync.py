# -*- coding: utf-8 -*-
"""H4 WP-4.6：智能体模板多副本同步测试。"""

import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG_AGENT = ROOT / "packages" / "arch-quality-opencode" / "src" / "arch_quality_opencode" / "templates" / "agents" / "architecture-quality.md"
INTEG_AGENT = ROOT / "integrations" / "opencode" / "architecture-quality.md"


class TestAgentTemplateSync(unittest.TestCase):
    def test_package_and_integrations_synced(self):
        pkg = PKG_AGENT.read_text(encoding="utf-8-sig")
        integ = INTEG_AGENT.read_text(encoding="utf-8-sig")
        self.assertEqual(pkg, integ,
                         "智能体模板不一致：请同步 packages 模板与 integrations/opencode 副本")

    def test_template_covers_core_capabilities(self):
        text = PKG_AGENT.read_text(encoding="utf-8-sig")
        for token in ("化石代码", "plugin_sdk", "--scan", "--sarif", "mode: primary"):
            self.assertIn(token, text, token)


if __name__ == "__main__":
    unittest.main()
