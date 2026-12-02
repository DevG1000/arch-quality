"""H3 WP-10: score trend dashboard from history.json."""

import argparse
import html
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from arch_quality.arch_core import load_history, get_report_base  # noqa: E402

SERIES = [
    ("overall_score", "总分", "#2563eb"),
    ("structural", "结构", "#16a34a"),
    ("design", "设计", "#f59e0b"),
    ("documentation", "文档", "#dc2626"),
    ("evolution", "演进", "#7c3aed"),
]
LABELS = {k: l for k, l, _ in SERIES}


def numeric_series(history):
    return [k for k, _, _ in SERIES if any(isinstance(h.get(k), (int, float)) for h in history)]


def chart_svg(history, keys):
    width, height, pad = 960, 320, 42
    n = len(history)
    if n == 0:
        return "<p>暂无历史数据。</p>"
    xs = [pad + (width - 2 * pad) * (i / max(1, n - 1)) for i in range(n)]

    def y(v):
        return height - pad - (max(0.0, min(100.0, float(v))) / 100.0) * (height - 2 * pad)

    parts = ['<svg viewBox="0 0 %d %d" role="img" aria-label="score trend">' % (width, height)]
    for gy in range(0, 101, 20):
        yy = y(gy)
        parts.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e5e7eb"/>' % (pad, yy, width-pad, yy))
        parts.append('<text x="8" y="%.1f" font-size="11" fill="#6b7280">%d</text>' % (yy+4, gy))
    for key, label, color in SERIES:
        if key not in keys:
            continue
        pts = []
        for i, h in enumerate(history):
            v = h.get(key)
            if isinstance(v, (int, float)):
                pts.append("%.1f,%.1f" % (xs[i], y(v)))
        if pts:
            parts.append('<polyline fill="none" stroke="%s" stroke-width="2.5" points="%s"/>' % (color, " ".join(pts)))
            for i, h in enumerate(history):
                v = h.get(key)
                if isinstance(v, (int, float)):
                    parts.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (xs[i], y(v), color))
    for i, h in enumerate(history):
        label = str(h.get("date", ""))[5:10]
        parts.append('<text x="%.1f" y="%d" font-size="10" text-anchor="middle" fill="#6b7280">%s</text>' % (xs[i], height-14, html.escape(label)))
    parts.append("</svg>")
    return "\n".join(parts)


def build_dashboard(history, project="project"):
    keys = numeric_series(history)
    first = next((h.get("overall_score") for h in history if isinstance(h.get("overall_score"), (int, float))), None)
    last = next((h.get("overall_score") for h in reversed(history) if isinstance(h.get("overall_score"), (int, float))), None)
    delta = (last - first) if first is not None and last is not None else None
    rows = []
    for h in history:
        vals = "".join("<td>%s</td>" % h.get(k, "-") for k in keys)
        rows.append("<tr><td>%s</td>%s</tr>" % (html.escape(str(h.get("date", ""))), vals))
    headers = "".join("<th>%s</th>" % LABELS.get(k, k) for k in keys)
    legend = " ".join('<span class="legend"><i style="background:%s"></i>%s</span>' % (c, l)
                      for k, l, c in SERIES if k in keys)
    delta_text = "—" if delta is None else "%+.2f" % delta
    kpis = ("<div class=\"kpi\">运行次数<b>%d</b></div>"
            "<div class=\"kpi\">最新总分<b>%s</b></div>"
            "<div class=\"kpi\">首末变化<b>%s</b></div>") % (len(history), last if last is not None else "—", delta_text)
    page = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>__PROJECT__ 评分趋势</title>
<style>
body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;margin:24px;color:#111827;background:#f9fafb}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:16px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
h1{font-size:22px;margin:0 0 6px} .muted{color:#6b7280;font-size:13px}
.kpis{display:flex;gap:16px;flex-wrap:wrap} .kpi{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:12px 16px;min-width:150px}
.kpi b{display:block;font-size:22px;margin-top:4px}
table{width:100%;border-collapse:collapse;font-size:13px} th,td{border-bottom:1px solid #e5e7eb;padding:6px 8px;text-align:right} th:first-child,td:first-child{text-align:left}
.legend{font-size:12px;margin-left:12px;color:#374151} .legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
</style></head><body>
<div class="card"><h1>__PROJECT__ 评分趋势看板</h1>
<div class="muted">基于 history.json 生成 · __DATE__</div></div>
<div class="kpis">__KPIS__</div>
<div class="card"><div>__LEGEND__</div>__CHART__</div>
<div class="card"><table><thead><tr><th>日期</th>__HEADERS__</tr></thead><tbody>__ROWS__</tbody></table></div>
</body></html>"""
    return (page.replace("__PROJECT__", html.escape(project))
            .replace("__DATE__", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            .replace("__KPIS__", kpis)
            .replace("__LEGEND__", legend)
            .replace("__CHART__", chart_svg(history, keys))
            .replace("__HEADERS__", headers)
            .replace("__ROWS__", "".join(rows)))


def render_markdown(history, project="project"):
    keys = numeric_series(history)
    lines = ["# %s 评分趋势" % project, "", "| 日期 | " + " | ".join(LABELS.get(k, k) for k in keys) + " |", "|:--|" + "|".join("--:" for _ in keys) + "|"]
    for h in history:
        vals = " | ".join(str(h.get(k, "-")) for k in keys)
        lines.append("| %s | %s |" % (h.get("date", ""), vals))
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="评分趋势看板")
    ap.add_argument("root", nargs="?", default=".", help="项目根目录")
    ap.add_argument("--mode", choices=["local", "central"], default="local")
    ap.add_argument("--project-name", default=None)
    ap.add_argument("--out", default=None, help="HTML 输出路径")
    args = ap.parse_args()
    history = load_history(args.root, mode=args.mode, project_name=args.project_name)
    out = args.out or str(Path(get_report_base(args.root, args.mode, args.project_name)) / "score-trend.html")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(build_dashboard(history, os.path.basename(os.path.abspath(args.root))))
    md = str(Path(out).with_suffix(".md"))
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_markdown(history, os.path.basename(os.path.abspath(args.root))))
    print("HTML: %s\nMD:   %s\nHistory entries: %d" % (out, md, len(history)))


if __name__ == "__main__":
    main()
