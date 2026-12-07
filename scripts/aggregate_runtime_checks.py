#!/usr/bin/env python3
"""aggregate_runtime_checks.py - summarize H3 WP-5 runtime check JSON (non-blocking).

Usage:
    python scripts/aggregate_runtime_checks.py <runtime_checks.json> [more.json ...]

- 1 file: print per-check summary; api_compat SKIPPED/KNOWN_HOLE -> KNOWN_HOLE.
- >=2 files: dual-version API compat comparison; api_compat = PASS/WARN/KNOWN_HOLE.
"""
import json
import sys


def _load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def _statuses(data):
    return {c.get("check"): c.get("status") for c in (data.get("checks") or [])}


def _summary(data):
    st = _statuses(data)
    return (f"OCCT {data.get('occt_version','unknown')}: "
            f"euler={st.get('euler','MISSING')} "
            f"closure={st.get('closure','MISSING')} "
            f"api_compat={st.get('api_compat','MISSING')}")


def compare_dual(datas):
    """Return (verdict, detail) for two+ OCCT builds."""
    versions = [d.get("occt_version") for d in datas]
    if len(set(versions)) < 2:
        return "KNOWN_HOLE", "same OCCT version repeated; need 7.6.3 vs 8.0.1"
    oks = []
    for d in datas:
        st = _statuses(d)
        oks.append(st.get("euler") == "PASS" and st.get("closure") == "PASS")
    if all(oks):
        return "PASS", f"versions={versions}"
    return "WARN", f"versions={versions} per_version_ok={oks}"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: aggregate_runtime_checks.py <json> [json ...]")
        return 0
    datas = []
    for p in argv:
        try:
            datas.append(_load(p))
        except Exception as exc:
            print(f"runtime aggregate: unreadable {p} ({exc})")
    if not datas:
        return 0
    for d in datas:
        print(_summary(d))
        for c in (d.get("checks") or []):
            if c.get("status") == "WARN":
                print(f"  WARN {c.get('check')}: {c}")
    if len(datas) == 1:
        api = _statuses(datas[0]).get("api_compat", "MISSING")
        if api in ("SKIPPED", "KNOWN_HOLE"):
            print("api_compat=KNOWN_HOLE (dual OCCT matrix not run)")
    else:
        verdict, detail = compare_dual(datas)
        print(f"api_compat={verdict} ({detail})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
