#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_user_manual_pdf.py - 将 Markdown 用户手册构建为专业排版的 PDF。

流程：
  1. Markdown -> 带打印 CSS 的 HTML（封面 + 目录 + 正文 + 附录）；
  2. Edge headless (CDP) 打印 PDF；
  3. 两遍生成目录页码（按章节分页定位）；
  4. 合并封面与正文，写入 PDF 元数据与书签目录。

用法：
  python scripts/build_user_manual_pdf.py
  python scripts/build_user_manual_pdf.py --out docs/zh/用户手册/架构智能体用户手册/工业软件架构质量评估智能体用户手册-v1.2.pdf
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "docs" / "zh" / "用户手册" / "架构智能体用户手册"
def _find_edge():
    cands = [
        os.environ.get("ARCHQ_EDGE_PATH", ""),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/usr/bin/microsoft-edge", "/usr/bin/google-chrome", "/usr/bin/chromium",
    ]
    for c in cands:
        if c and Path(c).is_file():
            return Path(c)
    return Path(cands[1])


EDGE = _find_edge()
DEFAULT_OUT = MANUAL / "工业软件架构质量评估智能体用户手册-v1.2.pdf"
VERSION = "1.2"
RELEASE = "ARCHQ-2027.1.2"

CHAPTERS = [
    ("00-封面与阅读约定.md", "preface", "前言：文档信息与阅读约定"),
    ("01-产品概览.md", "ch01", "第 1 章 产品概览"),
    ("02-安装与首次配置.md", "ch02", "第 2 章 安装与首次配置"),
    ("03-快速开始.md", "ch03", "第 3 章 快速开始"),
    ("04-核心概念与边界.md", "ch04", "第 4 章 核心概念与边界"),
    ("05-典型工作流.md", "ch05", "第 5 章 典型工作流"),
    ("06-报告与结果解释.md", "ch06", "第 6 章 报告与结果解释"),
    ("07-Web操作面板（arch-quality-ui）.md", "ch07", "第 7 章 Web 操作面板（arch-quality-ui）"),
    ("08-配置与CI门禁.md", "ch08", "第 8 章 配置与 CI 门禁"),
    ("09-安全权限与合规.md", "ch09", "第 9 章 安全权限与合规"),
    ("10-故障排查与维护.md", "ch10", "第 10 章 故障排查与维护"),
    ("11-最佳实践与FAQ.md", "ch11", "第 11 章 最佳实践与 FAQ"),
    ("12-命令与文件参考.md", "ch12", "第 12 章 命令与文件参考"),
    ("13-反馈与支持.md", "ch13", "第 13 章 反馈与支持"),
    ("14-场景索引与角色路径.md", "ch14", "第 14 章 场景索引与角色路径"),
    ("15-综合评估场景.md", "ch15", "第 15 章 综合评估场景"),
    ("16-标准架构场景.md", "ch16", "第 16 章 标准架构场景"),
    ("17-多语言依赖场景.md", "ch17", "第 17 章 多语言依赖场景"),
    ("18-模板元编程场景.md", "ch18", "第 18 章 模板元编程场景"),
    ("19-数值精度场景.md", "ch19", "第 19 章 数值精度场景"),
    ("20-求解器与物理场场景.md", "ch20", "第 20 章 求解器与物理场场景"),
    ("21-几何与科学数据场景.md", "ch21", "第 21 章 几何与科学数据场景"),
    ("22-外部内核防腐场景.md", "ch22", "第 22 章 外部内核防腐场景"),
    ("23-HPC与异构计算场景.md", "ch23", "第 23 章 HPC 与异构计算场景"),
    ("24-化石代码与技术债场景.md", "ch24", "第 24 章 化石代码与技术债场景"),
    ("appendices/A-术语表.md", "app-a", "附录 A：术语表"),
    ("appendices/B-提示词模板索引.md", "app-b", "附录 B：提示词模板索引"),
    ("appendices/C-版本兼容与修订记录.md", "app-c", "附录 C：版本兼容与修订记录"),
    ("appendices/D-已知限制与KNOWN_HOLES.md", "app-d", "附录 D：已知限制与 KNOWN_HOLES"),
]

CSS = r"""
@page { size: A4; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  margin: 0; padding: 0;
  font-family: "Microsoft YaHei", "Noto Sans CJK SC", "Segoe UI", "PingFang SC", sans-serif;
  color: #1f2937; font-size: 10.2pt; line-height: 1.62;
}
.toc-page { page-break-after: always; padding-top: 6mm; }
.toc-heading {
  font-size: 16pt; color: #0b3b66; margin: 0 0 6mm 0;
  border-bottom: 2px solid #2563eb; padding-bottom: 6px; letter-spacing: 2px;
}
.toc-item {
  display: flex; align-items: baseline; gap: 6px;
  font-size: 9.6pt; margin: 0; padding: 2.4px 0;
}
.toc-item.appendix { margin-top: 4px; }
.toc-label { flex: 0 0 auto; }
.toc-dots { flex: 1 1 auto; border-bottom: 1px dotted #94a3b8; margin: 0 4px 0 6px; transform: translateY(-3px); }
.toc-page-num { flex: 0 0 28px; text-align: right; color: #0f3b66; font-variant-numeric: tabular-nums; }
.toc-note { margin-top: 8mm; font-size: 8.5pt; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 4mm; }
.chapter { page-break-before: always; }
.chapter h1 {
  font-size: 22pt; line-height: 1.25; color: #0b3b66;
  border-bottom: 2.5px solid #2563eb; padding-bottom: 8px;
  margin: 0 0 8mm 0; page-break-after: avoid;
}
.chapter h2 {
  font-size: 14pt; color: #0f4c81; margin: 7mm 0 3mm 0;
  border-left: 4px solid #60a5fa; padding-left: 8px; page-break-after: avoid;
}
.chapter h3 { font-size: 11.6pt; color: #1e3a5f; margin: 5mm 0 2mm 0; page-break-after: avoid; }
.chapter p { margin: 0 0 3mm 0; text-align: justify; }
.chapter ul, .chapter ol { margin: 0 0 3mm 0; padding-left: 7mm; }
.chapter li { margin: 1mm 0; }
.chapter strong { color: #0f3b66; }
.chapter a { color: #1d4ed8; text-decoration: none; }
.chapter code {
  font-family: "Consolas", "Cascadia Code", "Courier New", monospace;
  font-size: 8.8pt; background: #f1f5f9; color: #0f172a;
  padding: 1px 4px; border-radius: 3px;
}
.chapter pre {
  background: #0f172a; color: #e2e8f0; padding: 8px 10px;
  border-radius: 6px; font-size: 8.2pt; line-height: 1.45;
  white-space: pre-wrap; word-break: break-word; page-break-inside: avoid;
  margin: 3mm 0 4mm 0;
}
.chapter pre code { background: transparent; color: inherit; padding: 0; font-size: 8.2pt; }
.chapter table {
  border-collapse: collapse; width: 100%; margin: 3mm 0 4mm 0;
  font-size: 8.8pt; page-break-inside: auto;
}
.chapter tr { page-break-inside: avoid; }
.chapter th {
  background: #e8f1fb; color: #0b3b66; font-weight: 700;
  border: 1px solid #cbd5e1; padding: 4px 6px; text-align: left;
}
.chapter td { border: 1px solid #cbd5e1; padding: 4px 6px; vertical-align: top; }
.chapter img {
  display: block; max-width: 100%; max-height: 150mm; width: auto; height: auto;
  margin: 3mm auto 4mm auto; border: 1px solid #dbe4ee; border-radius: 4px;
  page-break-inside: avoid;
}
.chapter blockquote {
  margin: 3mm 0; padding: 2.5mm 4mm; background: #eff6ff;
  border-left: 4px solid #93c5fd; color: #334155;
}
.chapter hr { border: none; border-top: 1px solid #e2e8f0; margin: 5mm 0; }
"""

COVER_CSS = r"""
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Microsoft YaHei", "Segoe UI", sans-serif; }
.cover {
  width: 210mm; height: 297mm; background: #0b2545; color: #ffffff;
  padding: 30mm 22mm 22mm 22mm; position: relative; overflow: hidden;
}
.cover .accent { position: absolute; top: 0; left: 0; width: 100%; height: 7mm; background: #2563eb; }
.cover .brand { font-size: 11pt; letter-spacing: 3px; color: #93c5fd; font-weight: 700; }
.cover h1 { font-size: 32pt; line-height: 1.3; margin: 32mm 0 6mm 0; font-weight: 800; letter-spacing: 1px; }
.cover .subtitle { font-size: 15pt; color: #bfdbfe; line-height: 1.5; margin: 0 0 16mm 0; }
.cover .rule { width: 32mm; height: 2.2mm; background: #60a5fa; margin: 0 0 16mm 0; }
.cover .meta { border-top: 1px solid rgba(191,219,254,.35); border-bottom: 1px solid rgba(191,219,254,.35); padding: 8mm 0; }
.cover .meta-row { display: flex; justify-content: space-between; font-size: 10.5pt; padding: 2.2mm 0; color: #dbeafe; }
.cover .meta-row strong { color: #ffffff; font-weight: 600; }
.cover .note { position: absolute; left: 22mm; right: 22mm; bottom: 22mm; font-size: 9pt; color: #bfdbfe; line-height: 1.7; }
.cover .note .line { height: 1px; background: rgba(191,219,254,.25); margin-bottom: 5mm; }
"""


def _md_to_html(text):
    import markdown
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])


def _data_uri(path):
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return "data:%s;base64,%s" % (mime, data)


def _github_url(path):
    rel = path.resolve().relative_to(ROOT).as_posix()
    return "https://github.com/DevG1000/arch-quality/blob/main/" + urllib.parse.quote(rel, safe="/")


def _rewrite_noncode(segment, file_path, anchor_by_path):
    # images -> data URI (keeps HTML self-contained for headless print)
    def img_repl(m):
        alt, raw = m.group(1), m.group(2)
        if raw.startswith(("http://", "https://", "data:")):
            return m.group(0)
        target = (file_path.parent / raw.split("#", 1)[0]).resolve()
        if target.is_file():
            return "![%s](%s)" % (alt, _data_uri(target))
        return m.group(0)

    segment = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", img_repl, segment)

    def link_repl(m):
        label, raw = m.group(1), m.group(2)
        if raw.startswith(("http://", "https://", "mailto:", "#", "data:")):
            return m.group(0)
        path_part = raw.split("#", 1)[0]
        target = (file_path.parent / path_part).resolve()
        if target.is_file():
            if target in anchor_by_path:
                return "[%s](#%s)" % (label, anchor_by_path[target])
            if target.name == "README.md" and target.parent == MANUAL:
                return "[%s](#toc-page)" % label
            if target.is_relative_to(ROOT):
                return "[%s](%s)" % (label, _github_url(target))
        return label

    return re.sub(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", link_repl, segment)


def _prepare_markdown(file_path, display_title, anchor_by_path):
    text = file_path.read_text(encoding="utf-8-sig")
    # replace first H1 with display title
    text = re.sub(r"^#\s+.*$", "# " + display_title, text, count=1, flags=re.M)
    # process outside fenced code blocks
    parts = re.split(r"(^```.*?^```\s*$)", text, flags=re.M | re.S)
    for i in range(0, len(parts), 2):
        parts[i] = _rewrite_noncode(parts[i], file_path, anchor_by_path)
    text = "".join(parts)
    html = _md_to_html(text)
    html = re.sub(r"<h1>(.*?)</h1>", lambda m: "<h1>%s</h1>" % display_title, html, count=1)
    return html


def _cover_html():
    tpl = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>__CSS__</style></head><body>
<div class="cover">
  <div class="accent"></div>
  <div class="brand">ARCHQ · ARCHITECTURE QUALITY</div>
  <h1>工业软件<br>架构质量评估智能体</h1>
  <div class="subtitle">用户手册<br>architecture-quality Agent &amp; arch-quality-ui 操作指南<br>CLI / CI · 安全 · 排障 · 参考</div>
  <div class="rule"></div>
  <div class="meta">
    <div class="meta-row"><span>手册版本</span><strong>v__VERSION__</strong></div>
    <div class="meta-row"><span>适用发布</span><strong>__RELEASE__（兼容 ARCHQ-2027.1.1）</strong></div>
    <div class="meta-row"><span>工具版本</span><strong>arch-quality 1.0.0</strong></div>
    <div class="meta-row"><span>发布日期</span><strong>2026-12-28</strong></div>
    <div class="meta-row"><span>文档类型</span><strong>产品用户手册</strong></div>
  </div>
  <div class="note">
    <div class="line"></div>
    技术参考文档，不构成 ISO/IEC、团体标准或任何官方认证结论。<br>
    © 2026 arch-quality contributors · MIT License
  </div>
</div></body></html>"""
    return tpl.replace("__CSS__", COVER_CSS).replace("__VERSION__", VERSION).replace("__RELEASE__", RELEASE)


def _build_body_html(page_map=None):
    page_map = page_map or {}
    anchor_by_path = {(MANUAL / fn).resolve(): anchor for fn, anchor, _ in CHAPTERS}
    toc_rows = []
    for fn, anchor, display in CHAPTERS:
        cls = "toc-item appendix" if anchor.startswith("app") else "toc-item"
        pg = str(page_map.get(anchor, "—"))
        toc_rows.append(
            '<div class="%s"><span class="toc-label">%s</span><span class="toc-dots"></span><span class="toc-page-num">%s</span></div>'
            % (cls, display.replace("&", "&amp;").replace("<", "&lt;"), pg)
        )
    toc_html = (
        '<section class="toc-page" id="toc-page"><div class="toc-heading">目录</div>%s'
        '<div class="toc-note">本 PDF 由用户手册 Markdown 源自动构建；章节标题、表格、图示与真实界面截图保持与发布包一致。</div></section>'
        % "".join(toc_rows)
    )
    content = [toc_html]
    for fn, anchor, display in CHAPTERS:
        html = _prepare_markdown(MANUAL / fn, display, anchor_by_path)
        content.append('<section class="chapter" id="%s">%s</section>' % (anchor, html))
    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>'
        + CSS + '</style></head><body>' + "".join(content) + '</body></html>'
    )


# ---------------- minimal CDP WebSocket client (stdlib only) ----------------
class EdgeCDP:
    def __init__(self, port):
        self.port = port
        self.proc = None
        self.sock = None
        self.buf = b""
        self.mid = 0

    def start(self):
        ud = tempfile.mkdtemp(prefix="archq-pdf-edge-")
        self.proc = subprocess.Popen(
            [str(EDGE), "--headless=new", "--disable-gpu", "--no-first-run",
             "--remote-debugging-port=%d" % self.port, "--remote-allow-origins=*",
             "--window-size=1440,1200", "--user-data-dir=" + ud, "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        target = None
        for _ in range(80):
            try:
                data = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % self.port, timeout=2))
                pages = [t for t in data if t.get("type") == "page"]
                if pages:
                    target = pages[0]
                    break
            except Exception:
                pass
            time.sleep(0.25)
        if not target:
            raise RuntimeError("Edge CDP page target not available")
        u = urllib.parse.urlparse(target["webSocketDebuggerUrl"])
        s = socket.create_connection((u.hostname, u.port), timeout=15)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (("?" + u.query) if u.query else "")
        s.sendall((
            "GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
            "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\nOrigin: http://127.0.0.1:%d\r\n\r\n"
            % (path, u.hostname, u.port, key, u.port)
        ).encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += s.recv(4096)
        if b"101" not in buf.split(b"\r\n")[0]:
            raise RuntimeError("Edge CDP websocket handshake failed")
        self.sock = s
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self.cdp("Page.enable")
        self.cdp("Runtime.enable")

    def close(self):
        try:
            if self.proc:
                self.proc.terminate()
        except Exception:
            pass
        try:
            if self.sock:
                self.sock.close()
        except Exception:
            pass

    def _send(self, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        mask = os.urandom(4)
        n = len(data)
        if n < 126:
            hdr = bytes([0x81, 0x80 | n])
        elif n < 65536:
            hdr = bytes([0x81, 0x80 | 126]) + struct.pack(">H", n)
        else:
            hdr = bytes([0x81, 0x80 | 127]) + struct.pack(">Q", n)
        self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _read_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("CDP socket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _recv_text(self):
        while True:
            b1, b2 = self._read_exact(2)
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", self._read_exact(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", self._read_exact(8))[0]
            payload = self._read_exact(ln)
            if op == 1:
                return payload.decode("utf-8", "replace")
            if op == 8:
                raise RuntimeError("CDP close frame")
            if op == 9:
                self.sock.sendall(bytes([0x8A, 0]) + payload)

    def cdp(self, method, params=None, timeout=30):
        self.mid += 1
        mid = self.mid
        self._send({"id": mid, "method": method, "params": params or {}})
        end = time.time() + timeout
        while time.time() < end:
            obj = json.loads(self._recv_text())
            if obj.get("id") == mid:
                if "error" in obj:
                    raise RuntimeError("%s: %s" % (method, obj["error"]))
                return obj.get("result", {})
        raise RuntimeError("CDP timeout: " + method)

    def eval(self, expr):
        r = self.cdp("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        return r.get("result", {}).get("value")

    def open_file(self, path):
        url = path.resolve().as_uri()
        self.cdp("Page.navigate", {"url": url})
        for _ in range(80):
            try:
                if self.eval("document.readyState") == "complete":
                    break
            except Exception:
                pass
            time.sleep(0.15)
        time.sleep(0.4)

    def print_pdf(self, out_path, header="", footer="", display_header_footer=False,
                  margins=(0.7, 0.7, 0.6, 0.6), prefer_css=False):
        top, bottom, left, right = margins
        params = {
            "printBackground": True,
            "displayHeaderFooter": bool(display_header_footer),
            "headerTemplate": header,
            "footerTemplate": footer,
            "paperWidth": 8.27,
            "paperHeight": 11.69,
            "marginTop": top,
            "marginBottom": bottom,
            "marginLeft": left,
            "marginRight": right,
            "preferCSSPageSize": bool(prefer_css),
        }
        res = self.cdp("Page.printToPDF", params, timeout=60)
        out_path.write_bytes(base64.b64decode(res["data"]))


def _heading_pages(pdf_path):
    import fitz
    doc = fitz.open(pdf_path)
    pages = {}
    for i, page in enumerate(doc):
        texts = []
        d = page.get_text("dict")
        for b in d.get("blocks", []):
            for line in b.get("lines", []):
                for span in line.get("spans", []):
                    if float(span.get("size", 0)) >= 18.0:
                        texts.append(span.get("text", ""))
        joined = re.sub(r"\s+", "", " ".join(texts))
        for fn, anchor, display in CHAPTERS:
            key = re.sub(r"\s+", "", display)
            if key[:10] and key[:10] in joined:
                pages.setdefault(anchor, i + 1)
    doc.close()
    return pages


def build(out_path=DEFAULT_OUT, keep_html=False):
    import fitz
    out_path = Path(out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmpdir = tempfile.mkdtemp(prefix="archq-manual-pdf-")
    cover_html = Path(tmpdir) / "cover.html"
    body_html = Path(tmpdir) / "body.html"
    cover_pdf = Path(tmpdir) / "cover.pdf"
    body_pdf = Path(tmpdir) / "body.pdf"
    cover_html.write_text(_cover_html(), encoding="utf-8")
    cdp = EdgeCDP(port=9340)
    try:
        cdp.start()
        cdp.open_file(cover_html)
        cdp.print_pdf(cover_pdf, display_header_footer=False, margins=(0, 0, 0, 0), prefer_css=True)
        header = ('<div style="width:100%%;font-family:Microsoft YaHei,Segoe UI,sans-serif;font-size:8px;color:#64748b;padding:0 2mm;display:flex;justify-content:space-between;">'
                  '<span>工业软件架构质量评估智能体用户手册 · v%s</span><span>%s</span></div>' % (VERSION, RELEASE))
        footer = ('<div style="width:100%%;font-family:Microsoft YaHei,Segoe UI,sans-serif;font-size:8px;color:#64748b;padding:0 2mm;display:flex;justify-content:space-between;">'
                  '<span>arch-quality · 工业软件架构质量评估智能体 / arch-quality-ui</span>'
                  '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        page_map = {}
        body_pdf.write_bytes(b"")
        for attempt in range(4):
            body_html.write_text(_build_body_html(page_map), encoding="utf-8")
            cdp.open_file(body_html)
            cdp.print_pdf(body_pdf, header=header, footer=footer,
                          display_header_footer=True, margins=(0.72, 0.68, 0.58, 0.58))
            new_map = _heading_pages(body_pdf)
            print("pass %d headings: %s" % (attempt + 1, {k: new_map.get(k) for k in ["preface", "ch01", "ch07", "app-a"]}))
            if new_map == page_map:
                break
            page_map = new_map
        else:
            raise RuntimeError("目录页码多次迭代未收敛")
    finally:
        cdp.close()
    # merge cover + body, add metadata and outline
    out = fitz.open()
    cov = fitz.open(cover_pdf)
    body = fitz.open(body_pdf)
    out.insert_pdf(cov)
    out.insert_pdf(body)
    toc = []
    for fn, anchor, display in CHAPTERS:
        if anchor in page_map:
            toc.append([1, display, page_map[anchor] + 1])  # +1 for cover page
    out.set_toc(toc)
    out.set_metadata({
        "title": "工业软件架构质量评估智能体用户手册 v%s" % VERSION,
        "author": "arch-quality contributors",
        "subject": "工业软件架构质量评估智能体（architecture-quality）与 arch-quality-ui 操作指南（%s）" % RELEASE,
        "keywords": "arch-quality, architecture-quality, 工业软件架构质量评估智能体, arch-quality-ui, 用户手册, ARCHQ-2027.1.2",
        "creator": "arch-quality build_user_manual_pdf.py",
        "producer": "Edge headless / PyMuPDF",
    })
    out.save(out_path, garbage=3, deflate=True)
    pages = len(out)
    out.close(); cov.close(); body.close()
    if keep_html:
        print("html:", body_html)
    print("PAGES=%d" % pages)
    print("BYTES=%d" % out_path.stat().st_size)
    print("OUT=%s" % out_path)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build professional PDF user manual")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--keep-html", action="store_true")
    args = ap.parse_args(argv)
    try:
        build(args.out, keep_html=args.keep_html)
    except Exception as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
