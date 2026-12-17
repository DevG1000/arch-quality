# -*- coding: utf-8 -*-
"""单引擎 CLI 公共能力：扫描缓存、full/only 输出、md/json/sarif 报告。

供 template / numerical / solver / geometry / anti_corruption / fossil 使用，
与 standard / multilang 的 CLI 语义保持一致：
- --scan     全量扫描（忽略缓存）
- 默认       增量模式（指纹未变时复用缓存）
- --md/--json/--sarif 缺省全开
- --full 为默认评估模式；--*-only 为仅规则模式（互斥）
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess

from arch_quality.arch_core import (
    FileIndex, ensure_output_dir, write_report, write_markdown,
    write_text_utf8, read_text_smart,
)

CACHE_VERSION = 1
CACHE_DIR = ".archquality-cache"

DIMENSION_LABELS = {
    # template
    "compile_time_fanin": "编译时扇入",
    "template_redundancy": "模板实例化重复率",
    "header_influence_radius": "头文件影响半径",
    "template_nesting_depth": "模板嵌套深度",
    "binary_bloat_ratio": "二进制膨胀率",
    "unnecessary_templating": "不必要的模板化",
    # numerical
    "numerical_stability": "数值稳定性保障",
    "roundoff_sensitivity": "舍入误差与数值敏感度控制",
    "mms_verification": "验证完备性（MMS）",
    "error_estimation": "误差估计与控制",
    "regression_coverage": "数值回归测试覆盖",
    "numerical_debt": "数值债务密度",
    # solver physics
    "boundary_integrity": "物理场模块边界完整性",
    "coupling_architecture": "多物理场耦合架构合理性",
    "extension_support": "插件式扩展架构支持度",
    "data_transfer": "跨场数据传递规范性",
    # geometry consistency
    "geometry_kernel_consistency": "几何内核数据一致性",
    "precision_unit_consistency": "内核精度/单位一致性",
    "scidata_organization": "科学数据结构组织一致性",
    "data_access_norm": "数据表示与访问规范性",
    # anti-corruption
    "external_access": "外部内核访问防腐",
    "wrapper_coverage": "Wrapper 覆盖度与演进守卫",
    "data_exchange": "数据交换防腐",
    "fidelity": "保真度与外部标准一致性",
    # fossil
    "legacy": "历史遗留 API 与语言方言",
    "dead": "死代码与不可达逻辑",
    "clone": "重复代码与重复实现",
    "debt": "技术债密度与可维护性",
}

VIOLATION_LABELS = {
    "mlr_violations": "MLR 规则违反",
    "nvr_violations": "NVR 规则违反",
    "mpr_violations": "MPR 规则违反",
    "gcs_violations": "GCS 规则违反",
    "acl_violations": "ACL 规则违反",
    "fossil_violations": "FOS 规则违反",
    "plugin_violations": "插件规则违反",
}


def fingerprint(root, tag, extra_paths=(), build_dir="", extra="", version=CACHE_VERSION):
    """项目缓存指纹：文件元数据 + Git HEAD + 权重文件 + build_dir + extra。"""
    h = hashlib.sha256()
    h.update(f"{tag}-cache-v{version}".encode())
    if extra:
        h.update(str(extra).encode("utf-8"))
    root_abs = os.path.abspath(root)
    skip = set(FileIndex.EXCLUDE_DIRS) | {CACHE_DIR}
    for dirpath, dirnames, filenames in os.walk(root_abs):
        dirnames[:] = sorted(d for d in dirnames if d not in skip)
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            try:
                st = os.stat(p)
            except OSError:
                continue
            rel = os.path.relpath(p, root_abs).replace("\\", "/")
            h.update(rel.encode("utf-8")); h.update(b"\0")
            h.update(str(st.st_mtime_ns).encode()); h.update(b"\0")
            h.update(str(st.st_size).encode()); h.update(b"\0")
    if build_dir:
        bd = os.path.abspath(build_dir)
        h.update(bd.encode("utf-8"))
        try:
            st = os.stat(bd)
            h.update(str(st.st_mtime_ns).encode())
        except OSError:
            pass
    for ep in extra_paths or ():
        if not ep:
            continue
        try:
            st = os.stat(ep)
            h.update(str(st.st_mtime_ns).encode())
            h.update(str(st.st_size).encode())
        except OSError:
            pass
    try:
        r = subprocess.run(["git", "-C", root_abs, "rev-parse", "HEAD"],
                           capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            h.update(r.stdout.strip().encode())
    except Exception:
        pass
    return h.hexdigest()


def cache_path(root, tag, fp):
    return os.path.join(root, CACHE_DIR, f"{tag}-{fp}.json")


def load_cache(path, tag, fp):
    try:
        payload = json.loads(read_text_smart(path))
    except Exception:
        return None
    if not isinstance(payload, dict):
        return None
    if (payload.get("cache_version") != CACHE_VERSION
            or payload.get("tag") != tag
            or payload.get("fingerprint") != fp):
        return None
    data = payload.get("report")
    return data if isinstance(data, dict) else None


def save_cache(path, tag, fp, result):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write_text_utf8(path, json.dumps({
            "cache_version": CACHE_VERSION,
            "tag": tag,
            "fingerprint": fp,
            "report": result,
        }, ensure_ascii=False))
    except Exception:
        pass


def load_or_compute(root, tag, compute, scan=False, build_dir="", extra="", extra_paths=()):
    """--scan=true 强制全量；否则按指纹复用缓存。返回带 scan 元数据的结果。"""
    fp = fingerprint(root, tag, extra_paths=extra_paths, build_dir=build_dir, extra=extra)
    path = cache_path(root, tag, fp)
    result = None
    cache_hit = False
    if not scan:
        result = load_cache(path, tag, fp)
        cache_hit = result is not None
    if result is None:
        result = compute()
        save_cache(path, tag, fp, result)
    mode = "full" if scan else "incremental"
    result["scan"] = {
        "mode": mode,
        "cache_hit": cache_hit,
        "fingerprint": fp[:12],
    }
    print(f"Scan mode: {mode} (cache_hit={cache_hit})")
    return result


def parse_formats(args):
    """解析 --md/--json/--sarif；三者为空时默认全开。"""
    fmts = set()
    if getattr(args, "md", False):
        fmts.add("md")
    if getattr(args, "json", False):
        fmts.add("json")
    if getattr(args, "sarif", False):
        fmts.add("sarif")
    return fmts or {"md", "json", "sarif"}


def _md_cell(value):
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def _fmt_num(value):
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return str(value)


def render_markdown(result, root, title):
    """通用单引擎 Markdown 渲染（维度/明细/违规/文件/豁免等）。"""
    lines = [f"# {title}", "", f"- 项目: `{root}`"]
    if "overall" in result:
        ov = result.get("overall")
        lines.append(f"- 总体得分: **{_fmt_num(ov) if ov is not None else 'N/A'} / 100**"
                     if ov is not None else "- 总体得分: N/A")
    for k, v in result.items():
        if k.startswith("is_") and isinstance(v, bool):
            lines.append(f"- {k}: {v}")
    for k in ("gate_status", "score_scope", "confirmed_max_severity"):
        if result.get(k) not in (None, ""):
            lines.append(f"- {k}: {result.get(k)}")
    if result.get("applicability_set"):
        lines.append(f"- applicability_set: {result.get('applicability_set')}")
    if result.get("weights_source"):
        lines.append(f"- 权重来源: `{result.get('weights_source')}`")
    plugins = result.get("plugins")
    if isinstance(plugins, list) and plugins:
        for p in plugins:
            if isinstance(p, dict):
                lines.append(
                    f"- 插件: {p.get('id', '?')} ({p.get('name', '')}) v{p.get('version', '?')}"
                )
    vi = result.get("version_info")
    if isinstance(vi, dict):
        gv = vi.get("guide_version")
        sv = vi.get("skill_version")
        if gv or sv:
            lines.append(f"- 版本: guide={gv or '?'}, skill={sv or '?'}")
    scan = result.get("scan") or {}
    if scan:
        lines.append(
            f"- 扫描模式: `{scan.get('mode', '')}`（cache_hit={scan.get('cache_hit', False)}）"
        )

    dims = result.get("dimensions") or {}
    names = result.get("dim_names") or {}
    if isinstance(dims, dict) and dims:
        has_weight = any(isinstance(d, dict) and "weight" in d for d in dims.values())
        lines += ["", "## 维度得分", ""]
        if has_weight:
            lines += ["| 维度 | 得分 | 权重 |", "|------|-----:|-----:|"]
        else:
            lines += ["| 维度 | 得分 |", "|------|-----:|"]
        for key, d in dims.items():
            dd = d if isinstance(d, dict) else {"score": d}
            label = names.get(key) or DIMENSION_LABELS.get(key, key)
            row = f"| {_md_cell(label)} | {_fmt_num(dd.get('score', 0))} |"
            if has_weight:
                row += f" {_fmt_num(dd.get('weight', 0))} |"
            lines.append(row)

        lines += ["", "## 关键明细", "", "| 维度 | 明细项 | 值 |", "|------|------|----|"]
        for key, d in dims.items():
            detail = (d if isinstance(d, dict) else {}).get("detail") or {}
            if not isinstance(detail, dict):
                continue
            label = names.get(key) or DIMENSION_LABELS.get(key, key)
            for k, v in detail.items():
                if isinstance(v, (int, float, str, bool)):
                    lines.append(f"| {_md_cell(label)} | {_md_cell(k)} | {_md_cell(v)} |")
                elif isinstance(v, (list, tuple)):
                    lines.append(
                        f"| {_md_cell(label)} | {_md_cell(k)}（数量） | {len(v)} |"
                    )

    for vkey, violations in result.items():
        if not (vkey.endswith("_violations") and isinstance(violations, list)):
            continue
        lines += ["", f"## {VIOLATION_LABELS.get(vkey, vkey)}", ""]
        if not violations:
            lines.append("无。")
            continue
        lines += [
            "| 规则 | 名称 | 严重度 | 输出级别 | 数量 | 说明 |",
            "|------|------|:-----:|:-------:|-----:|------|",
        ]
        for v in violations:
            if isinstance(v, dict):
                lines.append(
                    f"| {_md_cell(v.get('rule'))} | {_md_cell(v.get('name'))} "
                    f"| {_md_cell(v.get('severity'))} | {_md_cell(v.get('output_level'))} "
                    f"| {_md_cell(v.get('count', 1))} | {_md_cell(v.get('detail'))} |"
                )
            else:
                lines.append(f"| - | - | - | - | 1 | {_md_cell(v)} |")

    files = result.get("files")
    if isinstance(files, dict) and files:
        lines += ["", "## 文件统计", ""]
        if "total" in files:
            lines.append(f"- 文件数: {files.get('total')}")
        if "total_lines" in files:
            lines.append(f"- 总行数: {files.get('total_lines')}")
        by_lang = files.get("by_lang")
        if isinstance(by_lang, dict) and by_lang:
            lines += ["", "| 语言 | 文件数 |", "|------|-----:|"]
            for lang, count in by_lang.items():
                lines.append(f"| {_md_cell(lang)} | {count} |")

    for lkey in ("gcs_candidates", "legacy_untested_modules"):
        val = result.get(lkey)
        if isinstance(val, list) and val:
            lines += ["", f"- {lkey}: {len(val)}"]

    wa = result.get("waiver_audit")
    if isinstance(wa, dict) and wa:
        lines += ["", "## 豁免审计", ""]
        for k, v in wa.items():
            if isinstance(v, (int, float, str, bool)):
                lines.append(f"- {k}: {v}")
    return "\n".join(lines) + "\n"


def emit_reports(result, root, fmts, prefix, title):
    """按 fmts 写出 .md/.json/.sarif，并输出 UI 可识别的路径标记。"""
    out_dir = ensure_output_dir(root)
    paths = {}
    if "md" in fmts:
        md_path = os.path.join(out_dir, f"{prefix}.md")
        write_markdown(out_dir, f"{prefix}.md", render_markdown(result, root, title))
        print(f"\nMarkdown report: {md_path}")
        paths["md"] = md_path
    if "json" in fmts:
        json_path = write_report(out_dir, f"{prefix}.json", result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"\nJSON report: {json_path}")
        print(f"Report saved: {json_path}")
        paths["json"] = json_path
    if "sarif" in fmts:
        from arch_quality.sarif import build_sarif
        sarif = build_sarif({**result, "overall_score": result.get("overall")})
        sarif_path = os.path.join(out_dir, f"{prefix}.sarif")
        with open(sarif_path, "w", encoding="utf-8") as f:
            json.dump(sarif, f, ensure_ascii=False, indent=2)
        results = (sarif.get("runs") or [{}])[0].get("results", [])
        print(f"\nSARIF report: {sarif_path}")
        print(f"SARIF results: {len(results)}")
        paths["sarif"] = sarif_path
    return paths
