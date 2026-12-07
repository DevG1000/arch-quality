"""Build a 2-slide (cover + one-page summary) version of the agent deck."""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs", "zh", "计划")
OUT_COVER = os.path.join(DOCS, "工业软件架构质量评估智能体-介绍1201-封面加一页汇总.pptx")
OUT_ONLY = os.path.join(DOCS, "工业软件架构质量评估智能体-介绍1201-仅汇总页.pptx")

NAVY = RGBColor(0x0B, 0x1F, 0x3A)
NAVY2 = RGBColor(0x12, 0x3A, 0x67)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
BLUE2 = RGBColor(0x3B, 0x82, 0xF6)
LIGHT = RGBColor(0xF5, 0xF8, 0xFC)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xDB, 0xE3, 0xEE)
TEXT = RGBColor(0x10, 0x22, 0x3B)
MUTED = RGBColor(0x66, 0x75, 0x8A)
GREEN = RGBColor(0x0F, 0x9F, 0x6E)
ORANGE = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xDC, 0x26, 0x26)
SOFT_BLUE = RGBColor(0xE8, 0xEF, 0xFF)
SOFT_GREEN = RGBColor(0xE7, 0xF8, 0xF0)
SOFT_ORANGE = RGBColor(0xFF, 0xF1, 0xDC)
SOFT_GRAY = RGBColor(0xEE, 0xF2, 0xF7)

FONT = "Microsoft YaHei"
MONO = "Consolas"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def slide():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    return s


def rect(s, x, y, w, h, fill=CARD, line=LINE, radius=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = s.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    return sh


def text(s, x, y, w, h, value, size=12, bold=False, color=TEXT, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = str(value)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def chip(s, x, y, w, h, label, fill=SOFT_BLUE, color=BLUE, size=9):
    rect(s, x, y, w, h, fill, None)
    text(s, x, y + 0.04, w, h - 0.08, label, size, True, color, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def card_title(s, x, y, w, title, color=BLUE):
    text(s, x, y, w, 0.25, title, 10.5, True, color)


def add_cover():
    s = slide()
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    rect(s, 0, 0, W, 0.08, fill=BLUE2, line=None, radius=False)
    text(s, 0.8, 1.2, 11.7, 0.9, "工业软件架构质量评估智能体", 39, True, RGBColor(0xFF, 0xFF, 0xFF))
    text(s, 0.84, 2.15, 11.2, 0.45, "从源码到证据，从维度到趋势", 18, False, RGBColor(0xCF, 0xE0, 0xFF))
    text(s, 0.84, 2.95, 10.8, 0.5,
         "给新手的 1 页总览 · 适用场合 / 智能体特点 / 12 维度 / 开源应用",
         14, False, RGBColor(0xDB, 0xE7, 0xFF))
    for i, (v, l) in enumerate([("9", "评估引擎"), ("12", "评估维度"), ("108", "规则"), ("9/9", "跨环境一致")]):
        x = 0.84 + i * 2.05
        rect(s, x, 4.25, 1.75, 1.1, NAVY2, RGBColor(0x2B, 0x4F, 0x7F))
        text(s, x + 0.12, 4.4, 1.5, 0.5, v, 24, True, RGBColor(0xFF, 0xFF, 0xFF), align=PP_ALIGN.CENTER)
        text(s, x + 0.12, 4.92, 1.5, 0.25, l, 9.5, False, RGBColor(0xCF, 0xE0, 0xFF), align=PP_ALIGN.CENTER)
    text(s, 0.84, 6.35, 11.2, 0.3, "2026-12 · 面向初级工程师 / 架构评审 / 技术负责人", 10, False, RGBColor(0x94, 0xA3, 0xB8))
    s.notes_slide.notes_text_frame.text = "封面。用于替换原 1201 版本的封面。"
    return s


def add_summary():
    s = slide()
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    rect(s, 0, 0, W, 0.07, fill=BLUE, line=None, radius=False)
    text(s, 0.55, 0.22, 12.2, 0.4, "工业软件架构质量评估智能体 · 一页总览", 22, True, TEXT)
    text(s, 0.57, 0.64, 12.2, 0.25,
         "13 页内容压缩为一页：它是什么 / 适用场合 / 12 维度 / 开源应用 / 行为验证",
         9.5, False, MUTED)

    # Row 1: what/not, workflow, numbers
    y1 = 1.0
    rect(s, 0.5, y1, 4.2, 1.65, CARD, LINE)
    card_title(s, 0.68, y1 + 0.1, 3.8, "它是什么 / 不是什么", GREEN)
    text(s, 0.68, y1 + 0.42, 3.85, 0.55,
         "是：评估编排者。识别项目 → 按适用性编排 9 引擎 → 归一化聚合 → 证据/趋势。",
         8.7, False, TEXT, spacing=1.12)
    text(s, 0.68, y1 + 1.05, 3.85, 0.5,
         "不是：不自动改代码；candidate≠confirmed；N/A≠0；SKIPPED≠失败。",
         8.7, True, RED, spacing=1.12)

    rect(s, 4.9, y1, 4.25, 1.65, CARD, LINE)
    card_title(s, 5.08, y1 + 0.1, 3.9, "五步工作流 + Harness", BLUE)
    steps = ["01 扫描", "02 判定", "03 编排", "04 聚合", "05 报告"]
    for i, st in enumerate(steps):
        x = 5.08 + i * 0.79
        chip(s, x, y1 + 0.45, 0.72, 0.28, st, SOFT_BLUE, BLUE, 7.5)
        if i < 4:
            text(s, x + 0.72, y1 + 0.46, 0.08, 0.2, "›", 11, True, BLUE2, align=PP_ALIGN.CENTER)
    text(s, 5.08, y1 + 0.9, 3.9, 0.55,
         "Harness：工具调用 / 输出结构 / 分数合理 / 边界行为。",
         8.5, False, MUTED, spacing=1.1)

    rect(s, 9.35, y1, 3.45, 1.65, CARD, LINE)
    card_title(s, 9.52, y1 + 0.1, 3.1, "评估规模", ORANGE)
    for i, (v, l) in enumerate([("9", "引擎"), ("12", "维度"), ("108", "规则"), ("108/108", "覆盖")]):
        x = 9.52 + (i % 2) * 1.5
        yy = y1 + 0.42 + (i // 2) * 0.55
        text(s, x, yy, 1.3, 0.3, v, 16, True, ORANGE if i == 2 else BLUE)
        text(s, x + 0.02, yy + 0.3, 1.3, 0.18, l, 7.5, False, MUTED)

    # Row 2: 12 dims
    y2 = 2.8
    rect(s, 0.5, y2, 12.3, 1.1, CARD, LINE)
    card_title(s, 0.68, y2 + 0.08, 11.9, "12 个维度引擎：4 个基础 + 8 个工业软件增强", BLUE)
    base = ["结构质量", "设计质量", "文档质量", "演进质量"]
    enh = ["多语言", "模板", "数值", "物理场", "GCS", "ACL", "HPC", "化石代码"]
    for i, name in enumerate(base):
        chip(s, 0.68 + i * 1.25, y2 + 0.42, 1.15, 0.25, name, SOFT_BLUE, BLUE, 7.6)
    for i, name in enumerate(enh):
        chip(s, 5.75 + i * 0.87, y2 + 0.42, 0.82, 0.25, name, SOFT_GREEN, GREEN, 7.2)
    text(s, 0.68, y2 + 0.8, 11.8, 0.18,
         "每个引擎 12 条规则；共 108 条。增强维度按项目信号 / profile 选择。",
         7.8, False, MUTED)

    # Row 3: use cases + open source
    y3 = 4.05
    rect(s, 0.5, y3, 5.95, 1.35, CARD, LINE)
    card_title(s, 0.68, y3 + 0.08, 5.6, "六类适用场合", GREEN)
    cases = [
        ("架构评审", "模块/依赖/设计"),
        ("老项目接手", "债务/死代码/文档"),
        ("内核升级", "OCCT/PETSc/VTK"),
        ("多语言", "C++/Python/Fortran"),
        ("数值/多物理场", "稳定/MMS/耦合"),
        ("HPC/GPU", "MPI/OpenMP/并行"),
    ]
    for i, (t, b) in enumerate(cases):
        x = 0.68 + (i % 3) * 1.9
        yy = y3 + 0.4 + (i // 3) * 0.42
        text(s, x, yy, 1.8, 0.18, "• " + t, 7.6, True, TEXT)
        text(s, x + 0.12, yy + 0.17, 1.8, 0.16, b, 6.7, False, MUTED)

    rect(s, 6.7, y3, 6.1, 1.35, CARD, LINE)
    card_title(s, 6.88, y3 + 0.08, 5.7, "开源项目应用情况", RGBColor(0x7C, 0x3A, 0xED))
    groups = [
        ("CAD/CAE", "OCCT · SALOME · FreeCAD · BRL-CAD · KiCad · Gmsh · Code_Aster"),
        ("FEM/数值", "MFEM · deal.II · FEniCSx · FreeFEM · MOOSE · ElmerFEM · Kratos"),
        ("CFD/HPC", "OpenFOAM · SU2 · preCICE"),
        ("模板", "Eigen · Boost · Folly · Abseil · range-v3"),
    ]
    for i, (g, names) in enumerate(groups):
        yy = y3 + 0.38 + i * 0.22
        text(s, 6.88, yy, 1.0, 0.18, g, 6.8, True, MUTED)
        text(s, 7.85, yy, 4.75, 0.18, names, 6.6, False, TEXT)

    # Row 4: evidence + summary
    y4 = 5.62
    rect(s, 0.5, y4, 7.0, 0.95, CARD, LINE)
    card_title(s, 0.68, y4 + 0.07, 6.5, "证据链与命令", BLUE)
    text(s, 0.68, y4 + 0.35, 6.5, 0.2,
         "源码信号 → 规则命中 → rule + file:line → candidate/confirmed → 维度分 → 归一化 → 趋势",
         7.2, False, TEXT)
    text(s, 0.68, y4 + 0.62, 6.5, 0.2,
         "python -m arch_quality <项目> --json --md   ·   trend: scripts/score_trend_dashboard.py",
         7.0, False, BLUE, font=MONO)

    rect(s, 7.7, y4, 5.1, 0.95, CARD, LINE)
    card_title(s, 7.88, y4 + 0.07, 4.6, "记住三件事", ORANGE)
    text(s, 7.88, y4 + 0.36, 4.7, 0.5,
         "看边界：N/A / candidate / SKIPPED\n看证据：rule + file:line\n看趋势：单次分数 → 历史变化",
         7.8, False, TEXT, spacing=1.12)

    text(s, 0.55, 7.08, 8.0, 0.2, "arch-quality · 工业软件架构质量评估", 8.2, False, MUTED)
    text(s, 11.4, 7.08, 1.35, 0.2, "一页汇总", 8.2, False, MUTED, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = "一页汇总：合并 1201 版本除封面外的 13 页内容。"
    return s


add_cover()
add_summary()
prs.save(OUT_COVER)

# Save a summary-only deck too.
summary_prs = Presentation()
summary_prs.slide_width = Inches(W)
summary_prs.slide_height = Inches(H)
# Reuse by rebuilding into a fresh presentation is simpler through a temp copy:
# Copy the summary slide XML from the first deck.
src_slide = prs.slides[1]
# python-pptx has no public slide copy; use the same builder in a separate deck.
# Rebuild summary-only with the global prs is not possible, so save cover deck and
# create the single-page variant from it by deleting slide 0 via XML.
# Remove first slide relationship.
xml_slides = prs.slides._sldIdLst
slides = list(xml_slides)
rId = slides[0].rId
prs.part.drop_rel(rId)
xml_slides.remove(slides[0])
prs.save(OUT_ONLY)

print(OUT_COVER)
print(OUT_ONLY)
print("cover+summary slides=2")
