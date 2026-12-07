"""H3 WP-11: run one project under the current OS/Python and emit a compact probe."""

import argparse
import json
import os
import platform
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from arch_quality.arch_report import ComprehensiveReport  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    data = ComprehensiveReport(args.project).generate()
    dims = {}
    for key, val in data.get("dimensions", {}).items():
        if isinstance(val, dict) and isinstance(val.get("score"), (int, float)):
            dims[key] = round(val["score"], 4)
    probe = {
        "project": os.path.basename(os.path.abspath(args.project)),
        "os": platform.system(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "overall": round(data.get("overall_score", 0), 4),
        "dimensions": dims,
        "languages": data.get("project_languages", []),
        "profile_active": bool((data.get("profile") or {}).get("active")),
    }
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(probe, f, ensure_ascii=False, indent=2)
    print(json.dumps(probe, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
