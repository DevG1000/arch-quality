"""Merge the two pages of the 1201 summary deck into one page."""

import os
import tempfile

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs", "zh", "计划")
SRC = os.path.join(DOCS, "工业软件架构质量评估智能体-介绍1201-仅汇总页.pptx")
OUT = os.path.join(DOCS, "工业软件架构质量评估智能体-介绍1201-仅汇总页-单页整合版.pptx")
TMP = os.path.join(tempfile.gettempdir(), "arch_quality_ppt_merged")
os.makedirs(TMP, exist_ok=True)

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

# Read second page content before building a fresh one-page deck.
src = Presentation(SRC)
if len(src.slides) < 2:
    raise SystemExit("source deck must contain 2 slides")
s2 = src.slides[1]

# Extract the three picture snippets from page 2.
pics = []
for sh in s2.shapes:
    if sh.shape_type == 13:  # PICTURE
        ext = sh.image.ext or "png"
        path = os.path.join(TMP, f"evidence_{len(pics)}.{ext}")
        with open(path, "wb") as f:
            f.write(sh.image.blob)
        pics.append(path)
if len(pics) != 3:
    raise SystemExit(f"expected 3 picture snippets, got {len(pics)}")

# Read the 12-dimension table from page 2.
table_rows = []
for sh in s2.shapes:
    if getattr(sh, "has_table", False) and sh.has_table:
        for row in sh.table.rows:
            table_rows.append([cell.text for cell in row.cells])
        break
if not table_rows:
    raise SystemExit("table not found")

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = LIGHT


def rect(x, y, w, h, fill=CARD, line=LINE, radius=True):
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


def text(x, y, w, h, value, size=10, bold=False, color=TEXT, font=FONT,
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


def chip(x, y, w, h, label, fill=SOFT_BLUE, color=BLUE, size=7.5):
    rect(x, y, w, h, fill, None)
    text(x, y + 0.02, w, h - 0.04, label, size, True, color, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def card_title(x, y, w, title, color=BLUE):
    text(x, y, w, 0.22, title, 9.5, True, color)


def add_table(x, y, w, h, rows, widths, font_size=7.8, row_h=0.22):
    shape = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    for i, width in enumerate(widths):
        tbl.columns[i].width = Inches(width)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h)
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = ""
            cell.margin_left = Inches(0.035)
            cell.margin_right = Inches(0.035)
            cell.margin_top = Inches(0.005)
            cell.margin_bottom = Inches(0.005)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(value)
            run.font.name = FONT
            run.font.size = Pt(font_size)
            run.font.bold = r == 0
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if r == 0 else TEXT
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r == 0 else CARD


# Header
rect(0, 0, W, 0.07, BLUE, None, False)
text(0.45, 0.18, 12.4, 0.4, "工业软件架构质量评估智能体 · 一页总览（含报告证据）", 20, True, TEXT)
text(0.46, 0.58, 12.4, 0.22, "原 2 页：总览 + 报告证据 → 1 页；13 页正文内容压缩", 8.8, False, MUTED)

# LEFT: summary
LX = 0.45
LW = 6.0

rect(LX, 0.9, LW, 1.35, CARD, LINE)
card_title(LX + 0.15, 1.0, LW - 0.3, "它是什么 / 不是什么", GREEN)
text(LX + 0.15, 1.27, LW - 0.3, 0.5,
     "是：评估编排者。识别项目 → 按适用性编排 9 引擎 → 归一化聚合 → 证据/趋势。",
     7.7, False, TEXT, spacing=1.12)
text(LX + 0.15, 1.78, LW - 0.3, 0.35,
     "不是：不自动改代码；candidate≠confirmed；N/A≠0；SKIPPED≠失败。",
     7.5, True, RED, spacing=1.08)

rect(LX, 2.37, LW, 0.72, CARD, LINE)
card_title(LX + 0.15, 2.44, LW - 0.3, "五步工作流 + Harness", BLUE)
steps = ["01 扫描", "02 判定", "03 编排", "04 聚合", "05 报告"]
for i, st in enumerate(steps):
    x = LX + 0.15 + i * 0.94
    chip(x, 2.72, 0.84, 0.22, st, SOFT_BLUE, BLUE, 6.4)
    if i < 4:
        text(x + 0.84, 2.72, 0.08, 0.2, "›", 9, True, BLUE2, align=PP_ALIGN.CENTER)
text(LX + 0.15, 2.95, LW - 0.3, 0.12,
     "Harness：工具调用 / 输出结构 / 分数合理 / 边界行为。", 6.5, False, MUTED)

rect(LX, 3.17, LW, 0.48, CARD, LINE)
for i, (v, l) in enumerate([("9", "引擎"), ("12", "维度"), ("108", "规则"), ("108/108", "覆盖")]):
    x = LX + 0.18 + i * 1.45
    text(x, 3.24, 0.8, 0.2, v, 11, True, ORANGE if i == 2 else BLUE)
    text(x, 3.48, 0.8, 0.1, l, 6.2, False, MUTED)

rect(LX, 3.73, LW, 0.88, CARD, LINE)
card_title(LX + 0.15, 3.8, LW - 0.3, "12 个维度：4 基础 + 8 增强", BLUE)
base = ["结构", "设计", "文档", "演进"]
enh = ["多语言", "模板", "数值", "物理场", "GCS", "ACL", "HPC", "化石"]
for i, name in enumerate(base):
    chip(LX + 0.15 + i * 0.72, 4.06, 0.66, 0.2, name, SOFT_BLUE, BLUE, 6.3)
for i, name in enumerate(enh):
    chip(LX + 3.08 + i * 0.35, 4.06, 0.33, 0.2, name, SOFT_GREEN, GREEN, 5.6)
text(LX + 0.15, 4.34, LW - 0.3, 0.12,
     "每引擎 12 条规则；增强维度按项目信号 / profile 选择。", 6.2, False, MUTED)

rect(LX, 4.69, LW, 0.75, CARD, LINE)
card_title(LX + 0.15, 4.76, LW - 0.3, "六类适用场合", GREEN)
cases = [
    ("架构评审", "模块/依赖/设计"), ("老项目接手", "债务/死代码"), ("内核升级", "OCCT/PETSc/VTK"),
    ("多语言", "C++/Python/Fortran"), ("数值/物理场", "稳定/MMS/耦合"), ("HPC/GPU", "MPI/并行"),
]
for i, (t, b) in enumerate(cases):
    x = LX + 0.15 + (i % 3) * 1.9
    y = 5.0 + (i // 3) * 0.2
    text(x, y, 1.7, 0.12, "• " + t, 6.3, True, TEXT)
    text(x + 0.08, y + 0.1, 1.7, 0.1, b, 5.7, False, MUTED)

rect(LX, 5.52, LW, 1.28, CARD, LINE)
card_title(LX + 0.15, 5.59, LW - 0.3, "开源项目应用", RGBColor(0x7C, 0x3A, 0xED))
groups = [
    ("CAD/CAE", "OCCT · SALOME · FreeCAD · BRL-CAD · KiCad · Gmsh · Code_Aster"),
    ("FEM", "MFEM · deal.II · FEniCSx · FreeFEM · MOOSE · ElmerFEM · Kratos"),
    ("CFD/HPC", "OpenFOAM · SU2 · preCICE"),
    ("模板", "Eigen · Boost · Folly · Abseil · range-v3"),
]
for i, (g, names) in enumerate(groups):
    y = 5.83 + i * 0.21
    text(LX + 0.15, y, 0.7, 0.12, g, 5.9, True, MUTED)
    text(LX + 0.85, y, 4.9, 0.12, names, 5.7, False, TEXT)
text(LX + 0.15, 6.64, LW - 0.3, 0.1,
     "覆盖用于验证泛化，不代表项目质量最终结论。", 5.7, False, MUTED)

# RIGHT: page 2 report evidence
RX = 6.7
RW = 6.2
text(RX, 0.87, RW, 0.28, "报告证据怎么读", 14, True, TEXT)
text(RX, 1.15, RW, 0.18, "先看维度与状态，再看规则证据", 7.5, False, MUTED)

# table from source page 2
widths = [1.45, 1.35, 1.45, 1.35]
add_table(RX + 0.05, 1.38, 5.95, 1.57, table_rows, widths, font_size=6.8, row_h=0.22)

# picture snippets
for i, path in enumerate(pics):
    y = 3.03 + i * 1.27
    rect(RX + 0.05, y - 0.02, 6.0, 1.18, CARD, LINE)
    s.shapes.add_picture(path, Inches(RX + 0.12), Inches(y), width=Inches(5.85), height=Inches(1.13))

text(RX, 6.92, RW, 0.15,
     "MFEM 报告片段（真实数据）；截图位可替换为实际报告图片。", 6.2, False, MUTED)

# Footer
text(0.45, 7.16, 8.0, 0.16, "arch-quality · 工业软件架构质量评估", 6.8, False, MUTED)
text(11.55, 7.16, 1.25, 0.16, "单页整合版", 6.8, False, MUTED, align=PP_ALIGN.RIGHT)

s.notes_slide.notes_text_frame.text = "将 1201 仅汇总页的第 1 页总览与第 2 页报告证据合并为一页。"
prs.save(OUT)
print(OUT)
print(f"slides={len(prs.slides)}")
