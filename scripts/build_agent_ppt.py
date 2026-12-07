"""Build the one-deck introduction for the industrial software architecture quality agent."""

import os
import tempfile

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "zh", "计划", "工业软件架构质量评估智能体-介绍.pptx")
ASSETS = os.path.join(tempfile.gettempdir(), "arch_quality_ppt_assets")
os.makedirs(ASSETS, exist_ok=True)

# ---------- colors ----------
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

# ---------- image assets ----------
def _font(size, bold=False):
    path = r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"
    return ImageFont.truetype(path, size)


def _save(img, name):
    path = os.path.join(ASSETS, name)
    img.save(path)
    return path


def make_evidence_img():
    img = Image.new("RGB", (1200, 300), "#0f172a")
    d = ImageDraw.Draw(img)
    d.text((36, 24), "MFEM 报告 · 规则证据片段", font=_font(30, True), fill="#93c5fd")
    lines = [
        ("GCS-003", "#fbbf24", "MEDIUM  candidate    fem/bilinearform.cpp:858"),
        ("MLR-010", "#86efac", "LOW                fem/ceed/solvers/full-assembly.cpp"),
        ("TPL-007", "#86efac", "LOW                869 template instantiations / no extern template"),
    ]
    y = 95
    for rule, color, text in lines:
        d.text((36, y), rule, font=_font(26, True), fill=color)
        d.text((190, y), text, font=_font(20), fill="#dbeafe")
        y += 58
    d.text((36, 262), "证据到 rule + file:line，不靠“感觉”", font=_font(18), fill="#94a3b8")
    return _save(img, "evidence.png")


def make_status_img():
    img = Image.new("RGB", (1200, 300), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((36, 20), "报告状态语义：不要把候选当成确定缺陷", font=_font(28, True), fill="#10223b")
    rows = [
        ("confirmed", "#dc2626", "已确认问题，进入结论"),
        ("candidate", "#d97706", "候选信号，需人工/AST 复核"),
        ("N/A", "#526277", "当前项目不适用，不参与总分"),
        ("SKIPPED", "#526277", "运行时条件不满足，未执行"),
        ("KNOWN_HOLES", "#526277", "明确登记，不伪造覆盖"),
    ]
    y = 82
    for label, color, text in rows:
        d.rounded_rectangle((36, y, 210, y + 32), radius=16, fill=color)
        d.text((54, y + 5), label, font=_font(18, True), fill="#ffffff")
        d.text((236, y + 5), text, font=_font(20), fill="#334155")
        y += 41
    return _save(img, "status.png")


def make_trend_img():
    img = Image.new("RGB", (1200, 300), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((36, 20), "趋势看板 · arch-quality 历史", font=_font(28, True), fill="#10223b")
    x0, y0, x1, y1 = 80, 85, 1120, 250
    for v in (55, 58, 61):
        yy = y1 - (v - 54) / 8 * (y1 - y0)
        d.line((x0, yy, x1, yy), fill="#e5e7eb", width=2)
        d.text((36, yy - 10), str(v), font=_font(16), fill="#64748b")
    pts = [(x0, y1 - (59.26 - 54) / 8 * (y1 - y0)),
           (600, y1 - (59.22 - 54) / 8 * (y1 - y0)),
           (x1, y1 - (57.67 - 54) / 8 * (y1 - y0))]
    d.line(pts, fill="#1d4ed8", width=4)
    for (x, y), label in zip(pts, ("59.26", "59.22", "57.67")):
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill="#1d4ed8")
        d.text((x - 22, y - 38), label, font=_font(18, True), fill="#0f172a")
    for x, label in zip((x0, 600, x1), ("08-24", "09-01", "09-17")):
        d.text((x - 28, 266), label, font=_font(16), fill="#64748b")
    d.text((36, 268), "单次评估 → 历史趋势", font=_font(16), fill="#94a3b8")
    return _save(img, "trend.png")


EVIDENCE_IMG = make_evidence_img()
STATUS_IMG = make_status_img()
TREND_IMG = make_trend_img()

# ---------- PPT helpers ----------
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def rgb(hexstr):
    hexstr = hexstr.lstrip("#")
    return RGBColor(int(hexstr[0:2], 16), int(hexstr[2:4], 16), int(hexstr[4:6], 16))


def slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = LIGHT
    return s


def rect(s, x, y, w, h, fill=CARD, line=LINE, radius=True, line_w=1.0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = s.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    return sh


def text(s, x, y, w, h, value, size=14, bold=False, color=TEXT, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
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


def bullets(s, x, y, w, h, items, size=13, color=TEXT, gap=5, bullet_color=BLUE):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        r1 = p.add_run()
        r1.text = "• "
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.color.rgb = bullet_color
        r2 = p.add_run()
        r2.text = item
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def header(s, title, subtitle="", num=None):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    rect(s, 0, 0, W, 0.07, fill=BLUE, line=None, radius=False)
    text(s, 0.55, 0.32, 12.2, 0.55, title, 25, True, TEXT)
    if subtitle:
        text(s, 0.57, 0.9, 12.2, 0.3, subtitle, 11.5, False, MUTED)
    if num is not None:
        text(s, 11.7, 7.12, 1.05, 0.22, f"{num:02d}", 9, False, MUTED, align=PP_ALIGN.RIGHT)
        text(s, 0.55, 7.12, 3.2, 0.22, "arch-quality · 工业软件架构质量评估", 9, False, MUTED)


def kpi(s, x, y, w, h, value, label, color=BLUE):
    rect(s, x, y, w, h, CARD, LINE)
    text(s, x + 0.12, y + 0.12, w - 0.24, 0.5, value, 22, True, color)
    text(s, x + 0.12, y + h - 0.4, w - 0.24, 0.28, label, 9.5, False, MUTED)


def table(s, x, y, w, h, rows, widths=None, font_size=10, header_fill=NAVY,
          header_color=RGBColor(0xFF, 0xFF, 0xFF), row_height=0.3):
    shape = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    if widths:
        for i, width in enumerate(widths):
            tbl.columns[i].width = Inches(width)
    for r_idx, row in enumerate(rows):
        tbl.rows[r_idx].height = Inches(row_height)
        for c_idx, value in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = ""
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.015)
            cell.margin_bottom = Inches(0.015)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(value)
            run.font.name = FONT
            run.font.size = Pt(font_size)
            run.font.bold = r_idx == 0
            run.font.color.rgb = header_color if r_idx == 0 else TEXT
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if r_idx == 0 else CARD
    return tbl


def notes(s, value):
    s.notes_slide.notes_text_frame.text = value


# ---------- slides ----------
# 1 cover
s = slide()
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
rect(s, 0, 0, W, 0.08, fill=BLUE2, line=None, radius=False)
text(s, 0.8, 1.25, 11.7, 0.9, "工业软件架构质量评估智能体", 39, True, RGBColor(0xFF, 0xFF, 0xFF))
text(s, 0.84, 2.18, 11.2, 0.45, "从源码到证据，从维度到趋势", 18, False, RGBColor(0xCF, 0xE0, 0xFF))
text(s, 0.84, 3.0, 10.8, 0.7,
     "给新手的 1 页总览 · 适用场合 / 智能体特点 / 12 维度 / 开源应用",
     14, False, RGBColor(0xDB, 0xE7, 0xFF))
for i, (v, l) in enumerate([("9", "评估引擎"), ("12", "评估维度"), ("108", "规则"), ("9/9", "跨环境一致")]):
    x = 0.84 + i * 2.05
    rect(s, x, 4.45, 1.75, 1.1, NAVY2, RGBColor(0x2B, 0x4F, 0x7F))
    text(s, x + 0.12, 4.6, 1.5, 0.5, v, 24, True, RGBColor(0xFF, 0xFF, 0xFF), align=PP_ALIGN.CENTER)
    text(s, x + 0.12, 5.12, 1.5, 0.25, l, 9.5, False, RGBColor(0xCF, 0xE0, 0xFF), align=PP_ALIGN.CENTER)
text(s, 0.84, 6.55, 11.2, 0.3, "2026-12 · 面向初级工程师 / 架构评审 / 技术负责人", 10, False, RGBColor(0x94, 0xA3, 0xB8))
notes(s, "开场问题：代码能跑、测试过了，为什么客户现场升级内核还是会崩？本页给出主题和四个规模数字。")

# 2 why
s = slide()
header(s, "能跑，不等于可开发、可验证、可演进", "架构评估贯穿设计、开发、集成与维护，不是维护阶段专属", 2)
text(s, 0.6, 1.45, 12.1, 0.45, "为什么“能编译、能跑”还不够？", 17, True, TEXT)
cols = [
    ("能跑 / V&V 通过", "功能路径通过\n集成测试通过\n端到端流程正常", GREEN, SOFT_GREEN),
    ("开发期就会付出代价", "边界不清 → 集成返工\n接口不稳 → 并行开发冲突\n依赖内核 → 升级影响面大\n缺证据 → 测试难以定位", ORANGE, SOFT_ORANGE),
    ("架构评估的作用", "设计期风险前置\n模块边界 / 接口契约\n可测试 / 可验证\n可演进 / 可替换", BLUE, SOFT_BLUE),
]
for i, (title, body, color, fillc) in enumerate(cols):
    x = 0.6 + i * 4.1
    rect(s, x, 2.1, 3.75, 3.55, CARD, LINE)
    rect(s, x, 2.1, 3.75, 0.08, color, line=None, radius=False)
    text(s, x + 0.2, 2.35, 3.35, 0.35, title, 15, True, color)
    text(s, x + 0.2, 2.9, 3.35, 2.4, body, 12.5, False, TEXT, spacing=1.25)
text(s, 0.6, 6.1, 12.1, 0.55, "V&V 保障当前行为正确；架构评估保障设计决策与后续变更可控，两者互补、不能互相替代。", 12.5, True, BLUE)
notes(s, "纠正上一版过窄表述：架构评估不仅服务维护，也服务开发期的设计决策、并行开发、集成与验证。V&V 保障行为正确，架构评估保障变更可控。")

# 3 use cases
s = slide()
header(s, "六类适用场合", "同一个智能体，按场景选择启用的评估维度", 3)
use_cases = [
    ("新项目架构评审", "模块边界 / 依赖方向 / 过度设计"),
    ("老项目接手", "技术债 / 死代码 / 文档缺失"),
    ("内核升级或替换", "OCCT / PETSc / VTK 影响面"),
    ("多语言混合项目", "C++ / Python / Fortran 耦合"),
    ("数值与多物理场", "稳定性 / MMS / 耦合边界"),
    ("HPC / GPU", "MPI / OpenMP / 并行正确性"),
]
for i, (title, body) in enumerate(use_cases):
    x = 0.6 + (i % 3) * 4.1
    y = 1.55 + (i // 3) * 2.35
    rect(s, x, y, 3.75, 1.9, CARD, LINE)
    text(s, x + 0.2, y + 0.2, 3.35, 0.35, title, 15, True, BLUE)
    text(s, x + 0.2, y + 0.8, 3.35, 0.7, body, 12, False, TEXT, spacing=1.2)
    text(s, x + 0.2, y + 1.5, 3.35, 0.2, "按项目信号 / profile 启用", 9.5, False, MUTED)
notes(s, "不要把所有维度都跑一遍。先判断项目类型，再选择适用引擎。")

# 4 what / not
s = slide()
header(s, "智能体是什么，不是什么", "评估编排者，而不是自动改代码的“黑盒”", 4)
rect(s, 0.6, 1.5, 6.0, 4.9, CARD, LINE)
text(s, 0.85, 1.7, 5.5, 0.35, "它做什么", 17, True, GREEN)
bullets(s, 0.85, 2.2, 5.4, 3.9, [
    "识别项目语言、几何、数值、HPC、外部内核信号",
    "按适用性编排 9 个评估引擎",
    "归一化权重，跳过不适用维度",
    "输出 rule + file:line 证据",
    "聚合 candidate / confirmed / N/A / SKIPPED",
    "生成 JSON、Markdown 与趋势看板",
], 12.5)
rect(s, 6.85, 1.5, 5.85, 4.9, CARD, LINE)
text(s, 7.1, 1.7, 5.3, 0.35, "它不做什么", 17, True, RED)
bullets(s, 7.1, 2.2, 5.25, 3.9, [
    "不自动修改业务代码",
    "不把 candidate 当成 confirmed",
    "不把 N/A 当成 0 分",
    "不把 runtime SKIPPED 当成失败",
    "不伪造静态不可判定的覆盖",
    "不替代工程师做最终决策",
], 12.5, bullet_color=RED)
text(s, 0.6, 6.55, 12.1, 0.3, "一句话：它负责“找证据、做聚合”，工程师负责“做判断”。", 12, True, BLUE)
notes(s, "这页建立信任边界。 newcomer 最容易把 candidate 和 confirmed 混为一谈。")

# 5 workflow
s = slide()
header(s, "智能体五步工作流", "扫描 → 判定 → 编排 → 聚合 → 报告", 5)
steps = [
    ("01", "扫描", "语言 / 几何 / 数值 / HPC / 外部内核"),
    ("02", "判定", "适用性 + profile / 跳过不适用"),
    ("03", "编排", "standard 基座 + 8 个增强引擎"),
    ("04", "聚合", "归一化 / 去重 / candidate"),
    ("05", "报告", "JSON / Markdown / 趋势"),
]
for i, (n, title, body) in enumerate(steps):
    x = 0.6 + i * 2.52
    rect(s, x, 1.85, 2.22, 3.55, CARD, LINE)
    text(s, x + 0.15, 2.05, 0.7, 0.45, n, 20, True, BLUE)
    text(s, x + 0.15, 2.65, 1.9, 0.35, title, 15, True, TEXT)
    text(s, x + 0.15, 3.2, 1.9, 1.7, body, 10.5, False, MUTED, spacing=1.2)
    if i < 4:
        text(s, x + 2.28, 3.3, 0.22, 0.3, "›", 24, True, BLUE2, align=PP_ALIGN.CENTER)
text(s, 0.6, 5.95, 12.1, 0.55, "同一套流程，既能用于单项目评审，也能接入 CI 趋势看板。", 12.5, True, BLUE)
notes(s, "五步是智能体与普通脚本的核心区别：它会判断哪些模块适用，而不是全量硬跑。")

# 6 numbers
s = slide()
header(s, "评估总览：9 引擎 / 12 维度 / 108 规则", "4 个基础维度 + 8 个工业软件增强维度", 6)
for i, (v, l, c) in enumerate([("9", "评估引擎", BLUE), ("12", "评估维度", GREEN), ("108", "规则", ORANGE), ("108/108", "覆盖", BLUE2)]):
    kpi(s, 0.6 + i * 3.1, 1.6, 2.8, 1.15, v, l, c)
rect(s, 0.6, 3.15, 12.1, 3.1, CARD, LINE)
text(s, 0.85, 3.35, 11.5, 0.35, "12 维度地图", 16, True, TEXT)
text(s, 0.85, 3.8, 11.5, 0.35, "基础 4 维", 11, True, BLUE)
text(s, 0.85, 4.18, 11.5, 0.35, "结构质量  ·  设计质量  ·  文档质量  ·  演进质量", 13, False, TEXT)
text(s, 0.85, 4.78, 11.5, 0.35, "增强 8 维", 11, True, GREEN)
text(s, 0.85, 5.16, 11.5, 0.7, "多语言  ·  模板  ·  数值  ·  物理场  ·  GCS  ·  ACL  ·  HPC  ·  化石代码", 13, False, TEXT)
text(s, 0.85, 5.85, 11.5, 0.3, "每个引擎 12 条规则；8 增强引擎 + standard = 9 引擎。", 9.5, False, MUTED)
notes(s, "数字不要展开讲 108 条规则，先建立“4+8”的结构。")

# 7 base dims
s = slide()
header(s, "基础 4 维：所有软件都该看", "结构、设计、文档、演进", 7)
base = [
    ("结构质量", "模块化 / 耦合 / 内聚 / 复杂度 / 测试覆盖", BLUE),
    ("设计质量", "SOLID / 设计模式 / 架构风格 / 反模式", GREEN),
    ("文档质量", "README / CHANGELOG / ADR / 注释 / 架构文档", ORANGE),
    ("演进质量", "技术债 / 活跃度 / 死代码 / 问题扣分", RGBColor(0x7C, 0x3A, 0xED)),
]
for i, (title, body, color) in enumerate(base):
    x = 0.6 + (i % 2) * 6.15
    y = 1.55 + (i // 2) * 2.35
    rect(s, x, y, 5.85, 1.95, CARD, LINE)
    rect(s, x, y, 0.08, 1.95, color, line=None, radius=False)
    text(s, x + 0.25, y + 0.2, 5.3, 0.35, title, 16, True, color)
    text(s, x + 0.25, y + 0.85, 5.2, 0.7, body, 11.5, False, TEXT, spacing=1.2)
notes(s, "基础维度很多工具都有，重点是后面 8 个工业软件维度。")

# 8 enhance dims
s = slide()
header(s, "增强 8 维：工业软件特别容易踩坑", "不是所有项目都启用；按信号 / profile 选择", 8)
enh = [
    ("多语言", "C++/Python/Fortran 耦合", BLUE),
    ("模板", "编译时膨胀 / 重复实例化", RGBColor(0x7C, 0x3A, 0xED)),
    ("数值", "稳定 / 舍入 / MMS / 回归", GREEN),
    ("物理场", "耦合边界 / 时间同步", ORANGE),
    ("GCS", "几何内核数据一致性", BLUE2),
    ("ACL", "外部内核封装防腐", RED),
    ("HPC", "MPI / OpenMP / GPU", RGBColor(0x0E, 0x74, 0x90)),
    ("化石代码", "遗留 / 死代码 / 技术债", RGBColor(0x78, 0x5C, 0x3C)),
]
for i, (title, body, color) in enumerate(enh):
    x = 0.6 + (i % 4) * 3.1
    y = 1.6 + (i // 4) * 2.45
    rect(s, x, y, 2.85, 2.05, CARD, LINE)
    text(s, x + 0.18, y + 0.18, 2.5, 0.35, title, 14.5, True, color)
    text(s, x + 0.18, y + 0.75, 2.45, 0.8, body, 10.5, False, TEXT, spacing=1.15)
text(s, 0.6, 6.55, 12.1, 0.3, "增强维度默认 candidate / N/A，不劣化既有评分。", 11, True, BLUE)
notes(s, "每个增强维度只讲一句人话。不要陷入 12 条规则细节。")

# 9 12-dim table
s = slide()
header(s, "12 个维度引擎概括", "每个引擎 12 条规则；内部维度数不同", 9)
rows = [
    ["维度", "类型", "内部维度", "看什么"],
    ["结构质量", "基础", "5", "模块化/耦合/内聚/复杂度/测试覆盖"],
    ["设计质量", "基础", "4", "SOLID/模式/风格/反模式"],
    ["文档质量", "基础", "6", "README/CHANGELOG/ADR/注释/架构文档"],
    ["演进质量", "基础", "6", "债务/活跃度/死代码/问题扣分"],
    ["多语言", "增强", "6", "耦合/影响/回调/绑定/脚本/循环"],
    ["模板", "增强", "6", "编译耦合/实例化/头文件/嵌套/膨胀/镀金"],
    ["数值", "增强", "6", "稳定/舍入/MMS/误差/回归/债务"],
    ["物理场", "增强", "4", "边界/耦合/扩展/数据传递"],
    ["GCS", "增强", "4", "内核一致性/精度单位/数据结构/访问规范"],
    ["ACL", "增强", "4", "外部访问/wrapper/数据交换/保真"],
    ["HPC", "增强", "4", "后端/MPI halo/负载/混合并行"],
    ["化石代码", "增强", "4", "遗留/死代码/克隆/债务"],
]
table(s, 0.6, 1.45, 12.1, 5.3, rows, widths=[1.9, 1.2, 1.3, 7.7], font_size=9.5, row_height=0.38)
notes(s, "这张表给技术听众看结构。不要逐行念，挑 3 个维度解释即可。")

# 10 scoring
s = slide()
header(s, "分数怎么来：不是简单相加", "权重、激活子集、profile、N/A", 10)
for i, (n, t, b, c) in enumerate([
    ("01", "权重", "每个维度有基础权重；增强引擎按激活子集归一化。", BLUE),
    ("02", "适用性", "N/A / SKIPPED 不进入总分，不按 0 分处理。", GREEN),
    ("03", "profile", "显式 profile 只跑启用引擎；子集评分单独标注。", ORANGE),
]):
    x = 0.6 + i * 4.1
    rect(s, x, 1.6, 3.75, 3.65, CARD, LINE)
    text(s, x + 0.2, 1.8, 0.7, 0.4, n, 18, True, c)
    text(s, x + 0.2, 2.35, 3.3, 0.35, t, 16, True, TEXT)
    text(s, x + 0.2, 2.95, 3.25, 1.9, b, 11.5, False, MUTED, spacing=1.2)
text(s, 0.6, 5.65, 12.1, 0.55, "示例：MFEM 激活 12 维，overall=52.49；N/A 维度不参与分母。", 12, True, BLUE)
text(s, 0.6, 6.2, 12.1, 0.3, "所以“总分低”不等于“项目差”，先看适用维度和权重。", 10.5, False, MUTED)
notes(s, "这页防止新人把总分当绝对结论。")

# 11 report evidence
s = slide()
header(s, "报告证据怎么读", "先看维度与状态，再看规则证据", 11)
rows = [
    ["维度", "分数", "维度", "分数"],
    ["结构", "36.15", "多语言", "82.50"],
    ["设计", "65.54", "模板", "26.91"],
    ["文档", "31.00", "数值", "96.00"],
    ["演进", "22.86", "物理场", "57.00"],
    ["GCS", "81.00", "ACL", "51.50"],
    ["HPC", "86.50", "化石", "42.00"],
]
table(s, 0.6, 1.45, 6.0, 5.35, rows, widths=[1.5, 1.5, 1.5, 1.5], font_size=10, row_height=0.6)
for i, (y, img) in enumerate([(1.45, EVIDENCE_IMG), (3.25, STATUS_IMG), (5.05, TREND_IMG)]):
    rect(s, 6.9, y - 0.03, 5.85, 1.48, CARD, LINE)
    s.shapes.add_picture(img, Inches(6.95), Inches(y), width=Inches(5.75))
text(s, 0.6, 6.95, 12.1, 0.2, "MFEM 报告片段（真实数据裁切版式）；截图位可直接替换为实际报告图片。", 9, False, MUTED)
notes(s, "这是“报告截图”页。左侧维度表，右侧三块证据：规则、状态、趋势。")

# 12 FreeCAD
s = slide()
header(s, "案例 A：FreeCAD", "大型 CAE/CAD 的多维评估与性能优化", 12)
for i, (v, l, c) in enumerate([("264→80.7s", "multilang P50", BLUE), ("63.9→27.2s", "standard design P50", GREEN), ("7/9", "F3 standard / multilang", ORANGE)]):
    kpi(s, 0.6 + i * 4.1, 1.55, 3.75, 1.15, v, l, c)
rect(s, 0.6, 3.0, 12.1, 3.35, CARD, LINE)
bullets(s, 0.85, 3.2, 11.5, 2.9, [
    "GCS：几何内核数据结构一致性；ACL：OCCT 封装与数据交换。",
    "多语言：C++ / Python / Fortran / Tcl 混合依赖。",
    "性能：C1 图索引 + memoize + 文件快照；C2 正则预筛 + 长方法快速路径。",
    "结果：multilang 80.7s（P50），standard design 27.2s（P50）。",
], 12.5)
notes(s, "FreeCAD 是 CAE 多维基本盘。重点讲性能优化和 GCS/ACL，不要展开全部维度。")

# 13 MFEM
s = slide()
header(s, "案例 B：MFEM", "12 维报告：N/A、candidate 和数值维度都可见", 13)
for i, (v, l, c) in enumerate([("52.49", "overall", BLUE), ("96.0", "numerical", GREEN), ("125", "GCS-003 candidate files", ORANGE)]):
    kpi(s, 0.6 + i * 4.1, 1.55, 3.75, 1.15, v, l, c)
rect(s, 0.6, 3.0, 12.1, 3.35, CARD, LINE)
text(s, 0.85, 3.2, 11.5, 0.35, "这份报告适合教新人“怎么看”：", 15, True, TEXT)
bullets(s, 0.85, 3.75, 11.5, 2.4, [
    "12 个维度都有输出，但 N/A 维度不进入总分。",
    "GCS-003 是 candidate：有 file:line 证据，但仍需人工/AST 复核。",
    "TPL-007 / MLR-010 展示“规则 + 位置 + 计数”的证据格式。",
    "数值 96.0 与模板 26.91 说明同一项目不同维度差异可以很大。",
], 12)
notes(s, "MFEM 是“报告阅读”的最佳样本，尤其适合讲 candidate 与 N/A。")

# 14 HPC + F3
s = slide()
header(s, "案例 C：HPC / CFD 与全维交叉验证", "7 引擎 9 折 LOOCV，7/7 PASS", 14)
rows = [
    ["引擎", "折数", "通过", "结论"],
    ["standard", "9", "7/9", "PASS"],
    ["multilang", "9", "7/9", "PASS"],
    ["numerical", "9", "8/9", "PASS"],
    ["solver_physics", "9", "7/9", "PASS"],
    ["geometry_consistency", "9", "8/9", "PASS"],
    ["anti_corruption", "9", "7/9", "PASS"],
    ["hpc", "9", "8/9", "PASS"],
]
table(s, 0.6, 1.45, 6.1, 4.9, rows, widths=[2.2, 1.0, 1.0, 1.5], font_size=10, row_height=0.56)
rect(s, 7.0, 1.5, 5.7, 2.25, CARD, LINE)
text(s, 7.25, 1.7, 5.2, 0.35, "HPC 样本", 16, True, RGBColor(0x0E, 0x74, 0x90))
text(s, 7.25, 2.2, 5.1, 1.3, "OpenFOAM / SU2 / MFEM / deal.II\nMPI halo · 负载均衡 · 混合并行\n9 折 8/9 PASS", 12, False, TEXT, spacing=1.2)
rect(s, 7.0, 4.0, 5.7, 2.35, CARD, LINE)
text(s, 7.25, 4.2, 5.2, 0.35, "跨环境", 16, True, BLUE)
text(s, 7.25, 4.7, 5.1, 1.4, "9/9 OS × Python PASS\noverall=71.19，Δ=0\nUbuntu / macOS / Windows", 12, False, TEXT, spacing=1.2)
notes(s, "HPC 案例证明并行维度不是纸上规则；F3 证明 7 个引擎都有 9 折证据。")

# 15 open source matrix
s = slide()
header(s, "开源项目应用情况", "覆盖用于验证维度与规则泛化，不代表项目质量最终结论", 15)
groups = [
    ("CAD / CAE / 几何", "OCCT · SALOME GEOM · FreeCAD · BRL-CAD · KiCad · Gmsh · Code_Aster", BLUE),
    ("FEM / 数值", "MFEM · deal.II · FEniCSx · FreeFEM · MOOSE · ElmerFEM · Kratos", GREEN),
    ("CFD / HPC / 耦合", "OpenFOAM · SU2 · preCICE", RGBColor(0x0E, 0x74, 0x90)),
    ("模板 / 基础设施", "Eigen · Boost · Folly · Abseil · range-v3", RGBColor(0x7C, 0x3A, 0xED)),
]
for i, (title, body, color) in enumerate(groups):
    y = 1.5 + i * 1.25
    rect(s, 0.6, y, 12.1, 0.95, CARD, LINE)
    text(s, 0.85, y + 0.16, 2.35, 0.3, title, 10.5, True, color)
    text(s, 3.3, y + 0.16, 9.0, 0.6, body, 13, False, TEXT)
text(s, 0.6, 6.55, 12.1, 0.3, "另有 arch-quality 自举回归；项目 ref 已固定，支持可复现获取。", 10, False, MUTED)
notes(s, "不要逐个项目念。强调“覆盖不同类别”，并说明不代表项目质量结论。")

# 16 cross validation
s = slide()
header(s, "交叉验证与跨环境", "从“能算”到“算得稳、算得一致”", 16)
for i, (v, l, c) in enumerate([("7/7", "引擎 9 折 PASS", BLUE), ("9/9", "跨环境 PASS", GREEN), ("108/108", "规则覆盖", ORANGE)]):
    kpi(s, 0.6 + i * 4.1, 1.55, 3.75, 1.15, v, l, c)
rect(s, 0.6, 3.0, 12.1, 3.3, CARD, LINE)
text(s, 0.85, 3.2, 11.5, 0.35, "证据链", 16, True, TEXT)
bullets(s, 0.85, 3.75, 11.5, 2.3, [
    "9 折 LOOCV：训练集范围 vs 测试集评分，避免“只在一个项目上好看”。",
    "跨环境：同一项目在 Ubuntu/macOS/Windows × Python 3.10/3.11/3.12 得分一致。",
    "结果：overall=71.19，Δ=0；无环境相关漂移。",
    "规则覆盖 108/108；validator / consistency 全 PASS。",
], 12)
notes(s, "这页回应“评估结果可信吗”：有交叉验证、跨环境、覆盖矩阵。")

# 17 harness
s = slide()
header(s, "Agent Harness：验证智能体行为", "不仅测工具，还测“有没有按规矩用工具”", 17)
checks = [
    ("工具调用", "只允许评估命令 / 只读命令"),
    ("输出结构", "维度字段、overall、违规列表齐全"),
    ("分数合理性", "0–100，禁止幻觉字段"),
    ("边界行为", "N/A / candidate / skipped 正确解释"),
]
for i, (title, body) in enumerate(checks):
    x = 0.6 + (i % 2) * 6.15
    y = 1.55 + (i // 2) * 2.25
    rect(s, x, y, 5.85, 1.85, CARD, LINE)
    text(s, x + 0.2, y + 0.18, 5.4, 0.35, title, 15, True, BLUE)
    text(s, x + 0.2, y + 0.75, 5.2, 0.7, body, 11.5, False, TEXT, spacing=1.2)
text(s, 0.6, 6.35, 12.1, 0.45, "已覆盖 GCS / ACL / HPC / Fossil 等场景；真实 Harness case 可回放。", 11.5, True, BLUE)
notes(s, "这页解释为什么不是简单 Python 单测：agent 行为也要验证。")

# 18 how to use
s = slide()
header(s, "怎么用：一条命令开始", "先跑全量报告，再按场景收窄 profile", 18)
rect(s, 0.6, 1.5, 12.1, 1.45, RGBColor(0x0F, 0x17, 0x2A), None)
text(s, 0.85, 1.7, 11.5, 0.45, "python -m arch_quality <项目路径> --json --md", 16, True, RGBColor(0xE0, 0xF2, 0xFE), MONO)
text(s, 0.85, 2.25, 11.5, 0.3, "输出：控制台 JSON + Markdown 报告；可加 --report-mode local", 9.5, False, RGBColor(0x94, 0xA3, 0xB8), MONO)
rect(s, 0.6, 3.2, 12.1, 2.9, CARD, LINE)
bullets(s, 0.85, 3.4, 11.5, 2.5, [
    "第一次：跑全量，确认哪些维度适用、哪些是 N/A。",
    "第二次：用 profile 收窄到关注维度，减少噪声。",
    "看报告：先看维度与状态，再看规则证据，最后看趋势。",
    "看趋势：python scripts/score_trend_dashboard.py <项目路径>",
], 12.5)
notes(s, "给新人一个最小行动路径：先全量、再 profile、再看趋势。")

# 19 limits / roadmap
s = slide()
header(s, "边界与路线图", "知道它不能做什么，比知道它能做什么更重要", 19)
rect(s, 0.6, 1.5, 5.9, 4.9, CARD, LINE)
text(s, 0.85, 1.7, 5.4, 0.35, "当前边界", 16, True, RED)
bullets(s, 0.85, 2.2, 5.3, 3.8, [
    "E2 安全/合规/可观测/可移植：预留，未激活",
    "B5 跨版本 API：当前 SKIPPED",
    "runtime 检测：非阻塞，不挡 PR",
    "部分 candidate 仍需人工/AST 复核",
], 11.5, bullet_color=RED)
rect(s, 6.85, 1.5, 5.85, 4.9, CARD, LINE)
text(s, 7.1, 1.7, 5.3, 0.35, "下一步", 16, True, GREEN)
bullets(s, 7.1, 2.2, 5.25, 3.8, [
    "修复 CI 环境门禁，保证 unit/perf 全绿",
    "H4：ISO/CK/SQALE 正式映射",
    "E2：按 12 规则 + 9 样本 + 基线激活",
    "B5：双 OCCT 版本对比",
], 11.5, bullet_color=GREEN)
notes(s, "不要回避边界。新人最容易被“智能体”三个字误导。")

# 20 summary
s = slide()
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
text(s, 0.8, 1.3, 11.5, 0.7, "总结：记住三件事", 32, True, RGBColor(0xFF, 0xFF, 0xFF))
items = [
    ("看边界", "适用性、N/A、candidate、SKIPPED", BLUE2),
    ("看证据", "rule + file:line，而不是一句结论", GREEN),
    ("看趋势", "单次分数 → 历史变化", ORANGE),
]
for i, (t, b, c) in enumerate(items):
    x = 0.8 + i * 4.0
    rect(s, x, 2.6, 3.55, 2.2, NAVY2, RGBColor(0x2B, 0x4F, 0x7F))
    text(s, x + 0.2, 2.85, 3.15, 0.4, t, 20, True, c)
    text(s, x + 0.2, 3.5, 3.15, 0.8, b, 11.5, False, RGBColor(0xDB, 0xE7, 0xFF), spacing=1.2)
text(s, 0.8, 5.45, 11.6, 0.5, "评估智能体不是替代工程师，而是把架构风险变成可讨论的证据。", 13, True, RGBColor(0xCF, 0xE0, 0xFF))
notes(s, "收尾只留三个关键词，方便听众记住。")

# 21 Q&A
s = slide()
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
text(s, 1.0, 2.0, 11.3, 1.0, "Q & A", 48, True, RGBColor(0xFF, 0xFF, 0xFF))
text(s, 1.05, 3.25, 10.5, 0.5, "工业软件架构质量评估智能体", 18, False, RGBColor(0xCF, 0xE0, 0xFF))
text(s, 1.05, 4.15, 10.5, 0.5, "从源码到证据，从维度到趋势", 13, False, RGBColor(0x94, 0xA3, 0xB8))
notes(s, "留出提问时间。可准备一个现场演示或录屏。")

# ---------- appendix ----------
# 22 engine prefix table
s = slide()
header(s, "附录 A：9 引擎 × 12 规则", "规则 ID 连续；覆盖 108/108", 22)
rows = [
    ["引擎", "前缀", "规则", "主要主题"],
    ["标准架构质量", "SAR", "001–012", "结构/设计/文档/演进"],
    ["多语言混合依赖", "MLR", "001–012", "跨语言耦合/绑定/回调"],
    ["模板元编程", "TPL", "001–012", "编译时/膨胀/实例化"],
    ["数值算法正确性", "NVR", "001–012", "稳定/舍入/MMS/误差"],
    ["求解器物理场", "MPR", "001–012", "耦合边界/同步/扩展"],
    ["几何内核一致性", "GCS", "001–012", "B-Rep/Handle/数据"],
    ["外部内核防腐", "ACL", "001–012", "直连/类型泄漏/数据交换"],
    ["HPC/GPU", "HPC", "001–012", "MPI/halo/负载/混合"],
    ["化石代码", "FOS", "001–012", "遗留/死代码/克隆/债务"],
]
table(s, 0.6, 1.45, 12.1, 5.4, rows, widths=[3.0, 1.4, 1.6, 6.1], font_size=9.5, row_height=0.45)
notes(s, "附录给需要规则细节的听众，正文不展开。")

# 23 commands
s = slide()
header(s, "附录 B：命令速查", "报告 / 趋势 / 一致性 / 覆盖率", 23)
commands = [
    ("综合报告", "python -m arch_quality <项目> --json --md"),
    ("本地存储", "python -m arch_quality <项目> --report-mode local"),
    ("趋势看板", "python scripts/score_trend_dashboard.py <项目>"),
    ("元模型校验", "python scripts/validate_meta_model.py"),
    ("一致性检查", "python scripts/consistency_check.py --engine all"),
    ("覆盖率矩阵", "python scripts/gen_rule_coverage_matrix.py --check"),
]
for i, (title, cmd) in enumerate(commands):
    y = 1.55 + i * 0.82
    text(s, 0.7, y, 2.0, 0.3, title, 10.5, True, BLUE)
    rect(s, 2.7, y - 0.03, 9.9, 0.5, RGBColor(0x0F, 0x17, 0x2A), None)
    text(s, 2.85, y + 0.06, 9.6, 0.3, cmd, 10.5, False, RGBColor(0xE0, 0xF2, 0xFE), MONO)
notes(s, "命令页方便新人复制。")

# 24 glossary
s = slide()
header(s, "附录 C：术语表", "只列最常用的 8 个", 24)
terms = [
    ("GCS", "几何内核与科学数据结构一致性"),
    ("ACL", "外部内核封装与防腐层"),
    ("HPC", "并行/异构计算架构"),
    ("MMS", "制造解法，数值代码验证方法"),
    ("LOOCV", "留一交叉验证"),
    ("candidate", "候选信号，需人工/AST 复核"),
    ("N/A", "当前项目不适用，不参与总分"),
    ("KNOWN_HOLES", "已知不可静态判定，明确登记"),
]
for i, (term, desc) in enumerate(terms):
    x = 0.6 + (i % 2) * 6.15
    y = 1.55 + (i // 2) * 1.2
    text(s, x, y, 1.7, 0.3, term, 14, True, BLUE)
    text(s, x + 1.8, y, 4.0, 0.5, desc, 11.5, False, TEXT)
notes(s, "术语表放最后，不占正文时间。")

# 25 sources
s = slide()
header(s, "附录 D：证据来源", "所有数字来自仓库报告或 CI 结果", 25)
bullets(s, 0.8, 1.55, 11.8, 4.4, [
    "H3 closeout：docs/zh/计划/H3closeout报告.md",
    "WP-11 跨环境：docs/zh/计划/H3-WP11-cross-env.md（run 46580524332）",
    "F3 交叉验证：docs/zh/计划/H3-WP8-F3-cross-validation.md",
    "MFEM 报告：D:/opensource/mfem/.opencode/arch-reports/2026-12-01/comprehensive-report.md",
    "趋势看板：scripts/score_trend_dashboard.py + arch-quality history.json",
    "规则覆盖：docs/zh/计划/rule_coverage_matrix.json",
], 12.5)
text(s, 0.8, 6.35, 11.7, 0.3, "本 PPT 由 scripts/build_agent_ppt.py 生成，可重复制作。", 10.5, False, MUTED)
notes(s, "证据来源页方便听众会后复核。")

# 26 end
s = slide()
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
text(s, 0.9, 2.4, 11.5, 0.7, "谢谢", 42, True, RGBColor(0xFF, 0xFF, 0xFF))
text(s, 0.95, 3.35, 11.2, 0.4, "问题、试点、合作，欢迎交流", 14, False, RGBColor(0xCF, 0xE0, 0xFF))
text(s, 0.95, 5.4, 11.2, 0.3, "arch-quality · 工业软件架构质量评估", 10, False, RGBColor(0x94, 0xA3, 0xB8))
notes(s, "结束页。")

prs.save(OUT)
print(OUT)
print(f"slides={len(prs.slides)}")
