"""H3 WP-11: compare cross-environment probes and emit a consistency report."""

import argparse
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(ROOT, "docs", "zh", "计划", "H3-WP11-cross-env.json")
OUT_MD = os.path.join(ROOT, "docs", "zh", "计划", "H3-WP11-cross-env.md")
TOL = 0.5


def load_probes(directory):
    probes = []
    for path in sorted(glob.glob(os.path.join(directory, "**", "cross-env-*.json"), recursive=True)):
        try:
            with open(path, encoding="utf-8") as f:
                p = json.load(f)
            p["_file"] = os.path.basename(path)
            probes.append(p)
        except Exception as e:
            probes.append({"_file": os.path.basename(path), "_error": str(e)})
    return probes


def compare(probes):
    valid = [p for p in probes if "_error" not in p]
    if not valid:
        return {"errors": ["no valid probes"], "probes": probes}
    baseline = valid[0]
    rows = []
    ok = True
    for p in valid:
        diffs = {}
        for key, value in baseline.get("dimensions", {}).items():
            other = p.get("dimensions", {}).get(key)
            if other is None:
                diffs[key] = "missing"
                ok = False
            elif abs(other - value) > TOL:
                diffs[key] = round(other - value, 4)
                ok = False
        overall_diff = abs(p.get("overall", 0) - baseline.get("overall", 0))
        if overall_diff > TOL:
            ok = False
        rows.append({
            "file": p.get("_file"),
            "os": p.get("os"),
            "platform": p.get("platform"),
            "python": p.get("python"),
            "overall": p.get("overall"),
            "overall_diff": round(overall_diff, 4),
            "dimension_diffs": diffs,
        })
    return {
        "baseline": {
            "file": baseline.get("_file"),
            "os": baseline.get("os"),
            "python": baseline.get("python"),
            "overall": baseline.get("overall"),
        },
        "tolerance": TOL,
        "probes": probes,
        "rows": rows,
        "ok": ok,
    }


def render_md(result):
    lines = [
        "# H3 WP-11 跨环境可复现性报告",
        "",
        f"**容差**：±{result.get('tolerance', TOL)}",
        f"**判定**：{'PASS' if result.get('ok') else 'FAIL'}",
        "",
        "| 文件 | OS | Python | overall | Δoverall | 维度差异 |",
        "|:--|:--|:--|--:|--:|:--|",
    ]
    for r in result.get("rows", []):
        diffs = ", ".join(f"{k}:{v}" for k, v in (r.get("dimension_diffs") or {}).items()) or "无"
        lines.append(f"| {r['file']} | {r.get('os')} | {r.get('python')} | {r.get('overall')} | {r.get('overall_diff')} | {diffs} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts", required=True)
    ap.add_argument("--out-json", default=OUT_JSON)
    ap.add_argument("--out-md", default=OUT_MD)
    args = ap.parse_args()
    result = compare(load_probes(args.artifacts))
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    with open(args.out_md, "w", encoding="utf-8") as f:
        f.write(render_md(result))
    print(json.dumps({"ok": result.get("ok"), "probes": len(result.get("probes", []))}, ensure_ascii=False))
    print(f"JSON: {args.out_json}\nMD: {args.out_md}")
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
