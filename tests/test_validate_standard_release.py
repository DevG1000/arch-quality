# -*- coding: utf-8 -*-
"""validate_standard_release.py 测试。"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "validate_standard_release.py")
MANIFEST = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")


def run(*args):
    return subprocess.run(
        [sys.executable, SCRIPT, *args], cwd=ROOT,
        capture_output=True, text=True, encoding="utf-8", errors="replace")


class TestValidateStandardRelease(unittest.TestCase):
    def test_real_manifest_passes_non_strict(self):
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_strict_passes_release(self):
        r = run("--strict")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_missing_package_fails(self):
        with open(MANIFEST, encoding="utf-8-sig") as f:
            m = json.load(f)
        m["packages"].pop("fossil")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(m, f, ensure_ascii=False)
            r = run("--manifest", p)
            self.assertEqual(r.returncode, 1)
            self.assertIn("packages", r.stdout)

    def test_missing_guide_file_fails(self):
        with open(MANIFEST, encoding="utf-8-sig") as f:
            m = json.load(f)
        m["packages"]["hpc"]["guide"]["path"] = "docs/zh/标准发布/nonexistent.md"
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(m, f, ensure_ascii=False)
            r = run("--manifest", p)
            self.assertEqual(r.returncode, 1)
            self.assertIn("guide", r.stdout)


if __name__ == "__main__":
    unittest.main()