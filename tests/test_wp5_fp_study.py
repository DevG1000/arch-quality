# -*- coding: utf-8 -*-
"""H4 WP-5.3 假阳性抽检样本/统计工具测试。"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestWP5FPStudy(unittest.TestCase):
    def test_sample_frame_and_pending_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_fp_sample.py"),
                 "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, r.stderr)
            jp = os.path.join(tmp, "H4-WP5假阳性抽检样本.json")
            self.assertTrue(os.path.exists(jp))
            data = json.loads(Path(jp).read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["total_samples"], 115)
            self.assertEqual(data["summary"]["core_samples"], 35)
            self.assertEqual(data["annotation_status"], "pending_human_review")
            ids = [s["sample_id"] for s in data["samples"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(len(data["summary"]["by_engine"]), 8)
            # HPC 无 BRL-CAD/FreeCAD 样本；numerical/solver 已由 raw 前缀归属
            self.assertTrue(any(a["engine"] == "hpc" and a["status"] == "not_available"
                                for a in data["summary"]["availability"]))
            self.assertTrue(any(a["engine"] == "numerical" and a["status"] == "present"
                                for a in data["summary"]["availability"]))
            r2 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_fp_score.py"),
                 "--input", jp, "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r2.returncode, 0, r2.stderr)
            rep = json.loads(Path(tmp, "H4-WP5假阳性研究报告.json").read_text(encoding="utf-8"))
            self.assertEqual(rep["core"]["status"], "PENDING")
            self.assertEqual(rep["labeled"], 0)

    def test_uncertain_as_fp_sensitivity(self):
        """敏感性口径 = (FP+UNCERTAIN)/(TP+FP+UNCERTAIN)，不能取倒数。"""
        sys.path.insert(0, str(ROOT / "scripts"))
        from wp5_fp_score import score
        data = {"annotation_status": "ai_first_pass_pending_human_confirmation",
                "samples": [
                    {"engine": "template", "rule": "TPL-001", "core_rule": True, "label": "TP"},
                    {"engine": "template", "rule": "TPL-002", "core_rule": True, "label": "UNCERTAIN"},
                    {"engine": "template", "rule": "TPL-003", "core_rule": True, "label": "FP"},
                ]}
        res = score(data)
        self.assertEqual(res["core"]["tp"], 1)
        self.assertEqual(res["core"]["fp"], 1)
        self.assertEqual(res["core"]["uncertain"], 1)
        self.assertAlmostEqual(res["core"]["fp_rate"], 0.5, places=4)
        self.assertAlmostEqual(res["core"]["uncertain_as_fp_rate"], 2 / 3, places=4)

    def test_annotated_pass_and_fail_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_fp_sample.py"),
                 "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 0, r.stderr)
            src = os.path.join(tmp, "H4-WP5假阳性抽检样本.json")
            data = json.loads(Path(src).read_text(encoding="utf-8"))
            core = [s for s in data["samples"] if s["core_rule"]]
            # 1 个 FP / 52 核心 -> PASS
            for i, s in enumerate(core):
                s["label"] = "FP" if i == 0 else "TP"
                s["reviewer"] = "test"
                s["reason"] = "unit-test"
            annotated = os.path.join(tmp, "annotated-pass.json")
            Path(annotated).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            r2 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_fp_score.py"),
                 "--input", annotated, "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r2.returncode, 0, r2.stderr)
            rep = json.loads(Path(tmp, "H4-WP5假阳性研究报告.json").read_text(encoding="utf-8"))
            self.assertEqual(rep["core"]["status"], "PASS")
            self.assertAlmostEqual(rep["core"]["fp_rate"], 1 / 35, places=4)
            # 10 FP / 35 -> FAIL
            for i, s in enumerate(core):
                s["label"] = "FP" if i < 10 else "TP"
            annotated2 = os.path.join(tmp, "annotated-fail.json")
            Path(annotated2).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            r3 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "wp5_fp_score.py"),
                 "--input", annotated2, "--out-dir", tmp],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            self.assertEqual(r3.returncode, 0, r3.stderr)
            rep2 = json.loads(Path(tmp, "H4-WP5假阳性研究报告.json").read_text(encoding="utf-8"))
            self.assertEqual(rep2["core"]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
