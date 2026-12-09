# -*- coding: utf-8 -*-
"""arch-quality-opencode CLI — 安装/卸载/检查 OpenCode agent 与 skills。"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

__version__ = "1.0.0"
AGENT_NAME = "architecture-quality"
MANIFEST = ".arch-quality-opencode-manifest.json"
SKILLS = [
    "standard-quality", "multilang-dependency", "template-metaprogramming",
    "numerical-accuracy", "solver-physics-architecture", "geometry-consistency",
    "anti-corruption", "hpc-gpu-architecture", "fossil-code-debt",
]


def _templates() -> Path:
    return Path(__file__).resolve().parent / "templates"


def _target(scope: str, dest: str | None) -> Path:
    if dest:
        return Path(dest).expanduser().resolve()
    if scope == "project":
        return (Path.cwd() / ".opencode").resolve()
    base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return (base / "opencode").resolve()


def _files(target: Path, with_plugin: bool) -> dict:
    tpl = _templates()
    out = {target / "agents" / f"{AGENT_NAME}.md": tpl / "agents" / "architecture-quality.md"}
    for s in SKILLS:
        out[target / "skills" / s / "SKILL.md"] = tpl / "skills" / s / "SKILL.md"
    if with_plugin:
        out[target / "plugins" / "arch-quality-assert.js"] = tpl / "plugins" / "arch-quality-assert.js"
    return out


def _read_manifest(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"files": []}


def _write_manifest(p: Path, m: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _backup(p: Path) -> Path:
    bak = p.with_name(p.name + ".bak-" + datetime.now().strftime("%Y%m%d%H%M%S"))
    shutil.copy2(p, bak)
    return bak


def _config_snippet(target: Path) -> dict:
    try:
        rel = os.path.relpath(target / "skills", Path.cwd()).replace("\\", "/")
        skills_path = rel if not rel.startswith("..") else str(target / "skills")
    except ValueError:
        skills_path = str(target / "skills")
    return {
        "skills": {"paths": [skills_path]},
        "agent": {
            AGENT_NAME: {
                "description": "架构质量评估智能体",
                "prompt_file": str(target / "agents" / f"{AGENT_NAME}.md"),
                "mode": "primary",
                "permission": {
                    "read": "allow", "glob": "allow", "grep": "allow",
                    "skill": "allow", "task": "allow",
                    "bash": {"*": "ask", "arch-quality*": "allow", "python -m arch_quality*": "allow"},
                    "edit": "deny", "write": "deny",
                },
            }
        },
    }


def _print_config(target: Path) -> None:
    snippet = _config_snippet(target)
    print("\n把以下片段合并到 OpenCode 配置（opencode.jsonc / opencode.json）：\n")
    print(json.dumps(snippet, ensure_ascii=False, indent=2))


def _write_config(target: Path) -> None:
    cfg = target.parent / "opencode.json"
    snippet = _config_snippet(target)
    data = {}
    if cfg.exists():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except Exception:
            print(f"跳过写入：{cfg} 不是合法 JSON（可能是 JSONC），请手动合并。")
            _print_config(target)
            return
        _backup(cfg)
    data.setdefault("skills", {})
    paths = data["skills"].get("paths") or []
    for p in snippet["skills"]["paths"]:
        if p not in paths:
            paths.append(p)
    data["skills"]["paths"] = paths
    data.setdefault("agent", {})[AGENT_NAME] = snippet["agent"][AGENT_NAME]
    cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已写入 {cfg}")


def cmd_install(args) -> int:
    target = _target(args.scope, args.dest)
    files = _files(target, args.with_plugin)
    missing = [str(src) for src in files.values() if not src.exists()]
    if missing:
        print("模板缺失：", *missing, sep="\n  ", file=sys.stderr)
        return 1
    installed, skipped = [], 0
    for dst, src in files.items():
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and dst.read_bytes() == src.read_bytes():
            skipped += 1
            installed.append(str(dst))
            continue
        if dst.exists() and not args.force:
            bak = _backup(dst)
            print(f"备份：{dst} -> {bak}")
        shutil.copy2(src, dst)
        installed.append(str(dst))
    mp = target / MANIFEST
    m = _read_manifest(mp)
    m["version"] = __version__
    m["files"] = sorted(set(m.get("files", []) + installed))
    _write_manifest(mp, m)
    print(f"已安装到 {target}：{len(installed)} 个文件（内容相同跳过 {skipped}）")
    if args.write_config and args.scope == "project":
        _write_config(target)
    else:
        if args.write_config:
            print("全局配置通常是 JSONC，未自动改写；请手动合并：")
        _print_config(target)
    return 0


def cmd_status(args) -> int:
    target = _target(args.scope, args.dest)
    mp = target / MANIFEST
    m = _read_manifest(mp)
    print(f"target: {target}")
    print(f"installed_version: {m.get('version', 'none')}")
    files = m.get("files", [])
    print(f"files: {len(files)}")
    missing = [f for f in files if not Path(f).exists()]
    if missing:
        print("missing:")
        for f in missing:
            print("  -", f)
        return 1
    print("status: OK")
    return 0


def cmd_uninstall(args) -> int:
    target = _target(args.scope, args.dest)
    mp = target / MANIFEST
    m = _read_manifest(mp)
    removed = 0
    for f in m.get("files", []):
        p = Path(f)
        try:
            if p.exists() and target in p.resolve().parents:
                p.unlink()
                removed += 1
        except Exception:
            pass
    if mp.exists():
        mp.unlink()
    # remove empty dirs
    for d in sorted((target / "skills").glob("*"), reverse=True) if (target / "skills").exists() else []:
        try:
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
        except Exception:
            pass
    print(f"已卸载 {removed} 个文件（{target}）")
    return 0


def cmd_doctor(args) -> int:
    target = _target(args.scope, args.dest)
    ok = True
    print(f"python: {sys.version.split()[0]}")
    has_engine = importlib.util.find_spec("arch_quality") is not None
    print(f"arch_quality: {'OK' if has_engine else 'MISSING（pip install arch-quality）'}")
    ok = ok and has_engine
    cli = shutil.which("arch-quality")
    print(f"arch-quality cli: {'OK ' + cli if cli else 'MISSING（PATH 或 python -m arch_quality）'}")
    tpl = _templates()
    tpl_ok = (tpl / "agents" / "architecture-quality.md").exists() and all(
        (tpl / "skills" / s / "SKILL.md").exists() for s in SKILLS)
    print(f"templates: {'OK' if tpl_ok else 'MISSING'}")
    ok = ok and tpl_ok
    try:
        target.mkdir(parents=True, exist_ok=True)
        print(f"target writable: OK ({target})")
    except Exception as e:
        print(f"target writable: FAIL ({e})")
        ok = False
    print("doctor:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="arch-quality-opencode", description="Install arch-quality for OpenCode")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--scope", choices=["global", "project"], default="global")
        p.add_argument("--dest", default=None, help="自定义目标目录")

    p = sub.add_parser("install", help="安装 agent + skills")
    common(p)
    p.add_argument("--with-plugin", action="store_true", help="附带断言插件")
    p.add_argument("--force", action="store_true", help="覆盖且不备份")
    p.add_argument("--write-config", action="store_true", help="项目模式下尝试合并 opencode.json")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("status", help="查看安装状态")
    common(p)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("uninstall", help="卸载已安装文件")
    common(p)
    p.set_defaults(func=cmd_uninstall)

    p = sub.add_parser("doctor", help="检查环境")
    common(p)
    p.set_defaults(func=cmd_doctor)
    return ap


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())