# -*- coding: utf-8 -*-
"""H4 WP-4.7：用户提示词库覆盖与契约测试。"""

import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROMPTS = {
    "standard": "docs/zh/架构质量标准/软件架构质量评估用户交互提示词模板.md",
    "multilang": "docs/zh/多语言混合依赖评估/多语言混合依赖评估用户交互提示词模板.md",
    "template": "docs/zh/模板元编程与编译时依赖膨胀评估/模板元编程与编译时依赖膨胀评估用户交互提示词模板.md",
    "numerical": "docs/zh/数值算法正确性与精度保障评估/数值算法正确性与精度保障评估用户交互提示词模板.md",
    "solver": "docs/zh/求解器和物理场模块化架构模式识别评估/求解器与物理场模块化架构模式识别评估用户交互提示词模板.md",
    "geometry": "docs/zh/几何内核与科学数据结构一致性评估/几何内核与科学数据结构一致性评估用户交互提示词模板.md",
    "anti_corruption": "docs/zh/外部科学内核与几何内核的封装与防腐层评估/外部科学内核与几何内核的封装与防腐层评估用户交互提示词模板.md",
    "hpc": "docs/zh/并行异构计算架构评估/并行异构计算架构评估用户交互提示词模板.md",
    "fossil": "docs/zh/化石代码与技术债评估/化石代码与技术债评估用户交互提示词模板.md",
}

INDEX = "docs/zh/能力输出/07-用户提示词库/README.md"
GENERIC = [
    "docs/zh/能力输出/07-用户提示词库/00-通用提示词模板.md",
    "docs/zh/能力输出/07-用户提示词库/01-综合评估提示词模板.md",
    "docs/zh/能力输出/07-用户提示词库/02-插件SDK提示词模板.md",
]


class TestPromptTemplates(unittest.TestCase):
    def test_all_dimensions_covered(self):
        for key, rel in PROMPTS.items():
            p = ROOT / rel
            self.assertTrue(p.is_file(), f"{key} 缺少用户提示词: {rel}")

    def test_prompt_contract_tokens(self):
        required = ("architecture-quality", "--scan", "--full", "--md", "--json",
                    "--sarif", "candidate", "confirmed", "C3-用户提示词")
        for key, rel in PROMPTS.items():
            text = (ROOT / rel).read_text(encoding="utf-8-sig")
            for token in required:
                self.assertIn(token, text, f"{key} 缺 {token}")

    def test_index_links_all_prompts(self):
        text = (ROOT / INDEX).read_text(encoding="utf-8-sig")
        for rel in PROMPTS.values():
            self.assertIn(os.path.basename(rel), text)

    def test_generic_templates_exist(self):
        for rel in GENERIC:
            self.assertTrue((ROOT / rel).is_file(), rel)
        t0 = (ROOT / GENERIC[0]).read_text(encoding="utf-8-sig")
        for token in ("--scan", "--sarif", "candidate", "confirmed"):
            self.assertIn(token, t0)


if __name__ == "__main__":
    unittest.main()
