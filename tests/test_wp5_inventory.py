# -*- coding: utf-8 -*-
"""H4 WP-5 语料/交叉验证盘点测试。"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestWP5Inventory(unittest.TestCase):
    def test_inventory_outputs_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_inventory.py"),
                 "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, r.stderr)
            jp = os.path.join(tmp, "H4-WP5语料覆盖盘点.json")
            mp = os.path.join(tmp, "H4-WP5语料覆盖盘点.md")
            self.assertTrue(os.path.exists(jp))
            self.assertTrue(os.path.exists(mp))
            with open(jp, encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(len(data["reference_dataset"]["packages"]), 9)
            for pkg, info in data["reference_dataset"]["packages"].items():
                self.assertGreaterEqual(info["count"], info["target"], pkg)
                self.assertEqual(info["missing_snapshots"], [], pkg)
            cv = data["cross_validation"]
            self.assertEqual(len(cv), 9)
            for engine, info in cv.items():
                self.assertEqual(info["status"], "present", engine)
            self.assertEqual(data["gaps"], [])
            self.assertFalse(any("fossil" in w for w in data.get("warnings", [])))
            self.assertTrue(any("numerical" in w for w in data.get("warnings", [])))

    def test_template_and_fossil_cross_validation_files(self):
        tpl = json.loads((ROOT / "docs" / "zh" / "模板元编程与编译时依赖膨胀评估" /
                          "template_cross_validation.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(tpl["summary"]["total_folds"], 12)
        self.assertEqual(tpl["summary"]["generalization_verdict"], "PASS")
        fos = json.loads((ROOT / "docs" / "zh" / "化石代码与技术债评估" /
                          "fossil_cross_validation.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(fos["summary"]["total_folds"], 9)
        self.assertEqual(len(fos.get("excluded", [])), 2)
        self.assertEqual(fos["summary"]["generalization_verdict"], "PASS")


if __name__ == "__main__":
    unittest.main()
