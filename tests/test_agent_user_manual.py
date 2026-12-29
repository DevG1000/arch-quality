# -*- coding: utf-8 -*-
"""架构智能体用户手册结构与链接测试。"""
import os
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANUAL = os.path.join(ROOT, "docs", "zh", "用户手册", "架构智能体用户手册")

REQUIRED = [
    "README.md",
    "00-封面与阅读约定.md",
    "01-产品概览.md",
    "02-安装与首次配置.md",
    "03-快速开始.md",
    "04-核心概念与边界.md",
    "05-典型工作流.md",
    "06-报告与结果解释.md",
    "07-Web操作面板（arch-quality-ui）.md",
    "08-配置与CI门禁.md",
    "09-安全权限与合规.md",
    "10-故障排查与维护.md",
    "11-最佳实践与FAQ.md",
    "12-命令与文件参考.md",
    "13-反馈与支持.md",
    "14-场景索引与角色路径.md",
    "15-综合评估场景.md",
    "16-标准架构场景.md",
    "17-多语言依赖场景.md",
    "18-模板元编程场景.md",
    "19-数值精度场景.md",
    "20-求解器与物理场场景.md",
    "21-几何与科学数据场景.md",
    "22-外部内核防腐场景.md",
    "23-HPC与异构计算场景.md",
    "24-化石代码与技术债场景.md",
    "appendices/A-术语表.md",
    "appendices/B-提示词模板索引.md",
    "appendices/C-版本兼容与修订记录.md",
    "appendices/D-已知限制与KNOWN_HOLES.md",
]

ASSETS = [
    "assets/three-entrypoints.svg",
    "assets/agent-overview.svg",
    "assets/agent-workflow.svg",
    "assets/permission-model.svg",
    "assets/ui-layout.svg",
    "assets/ui-home.png",
    "assets/ui-hpc.png",
    "assets/ui-run.png",
    "工业软件架构质量评估智能体用户手册-v1.4.pdf",
]


def _read(rel):
    return open(os.path.join(MANUAL, rel), encoding="utf-8-sig").read()


class TestAgentUserManual(unittest.TestCase):
    def test_required_files_and_assets_exist(self):
        for rel in REQUIRED + ASSETS:
            self.assertTrue(os.path.isfile(os.path.join(MANUAL, rel)), rel)

    def test_manual_links_resolve(self):
        link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
        missing = []
        for dp, _, fs in os.walk(MANUAL):
            for fn in fs:
                if not fn.endswith(".md"):
                    continue
                path = os.path.join(dp, fn)
                text = open(path, encoding="utf-8-sig").read()
                for raw in link_re.findall(text):
                    target = raw.strip().split("#")[0]
                    if not target or target.startswith(("http://", "https://", "mailto:")):
                        continue
                    full = os.path.normpath(os.path.join(dp, target))
                    if not os.path.exists(full):
                        missing.append("%s -> %s" % (os.path.relpath(path, ROOT), raw))
        self.assertFalse(missing, "broken links: " + "; ".join(missing[:20]))

    def test_readme_and_scopes(self):
        readme = _read("README.md")
        for needle in ("ARCHQ-2027.1.2", "工业软件架构质量评估智能体", "architecture-quality", "arch-quality-ui", "9 引擎", "108", "1.4", "2026-12-28"):
            self.assertIn(needle, readme)
        self.assertIn("07-Web操作面板（arch-quality-ui）.md", readme)
        self.assertIn("# 工业软件架构质量评估智能体用户手册", readme)
        self.assertNotIn("# 架构智能体用户手册", readme)

    def test_ui_chapter_has_usage_and_security(self):
        text = _read("07-Web操作面板（arch-quality-ui）.md")
        for needle in (
            "arch-quality-ui", "127.0.0.1", "8765", "--no-browser", "--host", "--port",
            "--token", "ARCHQ_UI_TOKEN", "--allow-root", "--max-runs", "--timeout",
            "/api/health", "实时日志", "报告预览", "收藏", "历史", "Flask",
            "9 引擎", "fail_on", "candidate", "confirmed", "ui-history.json",
            "追加允许访问的根目录", "不是排他白名单",
            "assets/ui-home.png", "assets/ui-hpc.png", "assets/ui-run.png",
        ):
            self.assertIn(needle, text)
        self.assertNotIn("具体以当前代码", text)
        self.assertNotIn("按当前实现检查", text)
        self.assertNotIn("没有独立的 HPC 单引擎按钮", text)
        for cmd in ("综合评估报告", "标准评估", "多语言评估", "模板元编程", "数值精度",
                    "求解器物理场", "几何一致性", "防腐层评估", "并行异构计算", "化石代码评估"):
            self.assertIn(cmd, text)

    def test_manual_mentions_agent_and_ci_essentials(self):
        joined = _read("README.md")
        for rel in REQUIRED:
            joined += "\n" + _read(rel)
        for needle in ("fail_on", "SARIF", "candidate", "KNOWN_HOLES", "arch-quality-opencode",
                       "level: error", "不构成", "文档维护与支持"):
            self.assertIn(needle, joined)
        self.assertIn("prompt injection", joined.lower())
        self.assertNotIn("8 引擎 / 96 规则", joined)

    def test_svg_and_png_assets_are_valid(self):
        for rel in ASSETS:
            path = os.path.join(MANUAL, rel)
            if rel.endswith(".svg"):
                ET.parse(path)
            elif rel.endswith(".png"):
                with open(path, "rb") as f:
                    self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
            elif rel.endswith(".pdf"):
                with open(path, "rb") as f:
                    self.assertEqual(f.read(5), b"%PDF-")
                self.assertGreater(os.path.getsize(path), 200000)

    def test_ui_command_contract_from_source(self):
        from arch_quality.ui.commands_meta import COMMANDS
        text = _read("07-Web操作面板（arch-quality-ui）.md")
        for cid, cmd in COMMANDS.items():
            self.assertIn(cmd["label"], text, cid)

    def test_profile_contract_from_source(self):
        from arch_quality.arch_core import PROFILE_ENGINE_MAP
        text = _read("12-命令与文件参考.md")
        for profile in PROFILE_ENGINE_MAP:
            self.assertIn("`%s`" % profile, text, profile)

    def test_standard_cli_help_contract(self):
        r = subprocess.run(
            [sys.executable, "-m", "arch_quality.arch_metrics_standard", "--help"],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("--full", r.stdout)
        text = _read("12-命令与文件参考.md")
        self.assertNotIn("arch_metrics_standard <PROJECT> --scan --full", text)
        self.assertIn("标准引擎仅支持 `--scan`", text)


    def test_scenario_practice_chapters(self):
        import re
        files = [f for f in REQUIRED if f.startswith(("15-", "16-", "17-", "18-", "19-", "20-", "21-", "22-", "23-", "24-"))]
        self.assertEqual(len(files), 10)
        for rel in files:
            text = _read(rel)
            self.assertIn("## ", text, rel)
            self.assertIn("## Step 0", text, rel)
            self.assertIn("## Step 1", text, rel)
            self.assertIn("## Step 5", text, rel)
            self.assertRegex(text, r"(--scan|--full|arch-quality|arch_metrics_)", rel)
        hpc = _read("23-HPC与异构计算场景.md")
        for needle in ("HPC-S1", "HPC-S2", "HPC-S3", "HPC-S4", "HPC-S5", "backend_consistency",
                       "mpi_halo", "load_topology", "hybrid_parallel", "HPC-001", "HPC-012",
                       "--hpc-only", "applicability_set", "candidate", "confirmed",
                       "HPC-V1", "MFEM", "86.5", "951cf8886b9c0c33fb36a2f0ede268c8d6a0d8b5",
                       "hpc_mfem.json", "hpc_cv_healthy_mfem.json", "linalg/hypre.cpp",
                       "HPC-006", "HPC-007", "test_hpc_regression.py"):
            self.assertIn(needle, hpc)
        index = _read("14-场景索引与角色路径.md")
        for needle in ("架构师", "架构评估师", "HPC/异构计算", "并行异构计算", "新手教程模板"):
            self.assertIn(needle, index)

    def test_version_and_revision_metadata(self):
        c = _read("appendices/C-版本兼容与修订记录.md")
        for needle in ("ARCHQ-2027.1.2", "| 1.4 | 2026-12-28 |", "手册 | 1.4"):
            self.assertIn(needle, c)
        self.assertIn("2026-12-28", _read("00-封面与阅读约定.md"))


if __name__ == "__main__":
    unittest.main()
