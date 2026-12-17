"""server.py — arch-quality Web 操作界面的 Flask 应用与入口。

路由：
  /                         主面板页面
  /api/commands             GET   返回命令元数据
  /api/history              GET   历史/收藏组合列表
  /api/history              POST  保存当前组合
  /api/history/<id>         DELETE 删除收藏
  /api/run                  POST  启动命令（返回 run_id）
  /api/stream/<run_id>      GET   SSE 实时日志流
  /api/runs/<run_id>/cancel POST  取消运行
  /api/runs/<run_id>        GET   运行状态
  /api/preview              POST  读取报告文件（Markdown/JSON）
  /api/browse               POST  目录浏览
"""

import json
import os
import sys
import time
import webbrowser
import threading
import hmac
from pathlib import Path

from flask import Flask, jsonify, request, Response, render_template, stream_with_context

from .commands_meta import COMMANDS, COMMAND_ORDER, get_command, check_mutex, build_command_string
from .runner import Runner, RunnerBusy, summary
from arch_quality.arch_core import get_report_base, load_history

# ---------------------------------------------------------------------------
# 历史存储
# ---------------------------------------------------------------------------

HISTORY_DIR = Path(os.environ.get("USERPROFILE") or Path.home()) / ".config" / "opencode" / "arch-reports"
HISTORY_FILE = HISTORY_DIR / "ui-history.json"


def _load_history() -> list:
    if not HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_history(items: list):
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def _next_history_id(items: list) -> int:
    return max([i.get("id", 0) for i in items], default=0) + 1


# ---------------------------------------------------------------------------
# 应用
# ---------------------------------------------------------------------------

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
runner = Runner()


# ---------------------------------------------------------------------------
# 安全与多项目
# ---------------------------------------------------------------------------

def _token() -> str:
    return app.config.get("ARCHQ_TOKEN") or ""


def _authorized() -> bool:
    token = _token()
    if not token:
        return True
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        given = header[7:].strip()
    else:
        given = request.headers.get("X-ArchQ-Token", "")
    return bool(given) and hmac.compare_digest(given, token)


@app.before_request
def _check_auth():
    if request.path.startswith("/api/") and not _authorized():
        return jsonify({"error": "unauthorized"}), 401


def _projects_file() -> Path:
    p = app.config.get("ARCHQ_PROJECTS_FILE")
    return Path(p) if p else (HISTORY_DIR / "ui-projects.json")


def _load_projects() -> dict:
    p = _projects_file()
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_projects(data: dict) -> None:
    p = _projects_file()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _allowed_roots() -> list:
    roots = [Path(x).expanduser().resolve() for x in (app.config.get("ARCHQ_ROOTS") or [])]
    try:
        cwd = Path.cwd().resolve()
        roots.append(cwd)
        roots.append(cwd.parent)   # 允许从启动目录向上找同级项目
    except Exception:
        pass
    roots.append(HISTORY_DIR.resolve())
    for path in _load_projects().values():
        try:
            roots.append(Path(path).expanduser().resolve())
        except Exception:
            pass
    out = []
    for r in roots:
        if r not in out:
            out.append(r)
    return out


def _within_roots(path) -> bool:
    try:
        p = Path(path).expanduser().resolve()
    except Exception:
        return False
    for root in _allowed_roots():
        try:
            p.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def _resolve_project(name_or_path):
    projects = _load_projects()
    if name_or_path in projects:
        p = Path(projects[name_or_path]).expanduser().resolve()
        return p if p.is_dir() else None
    p = Path(name_or_path or ".").expanduser().resolve()
    return p if p.is_dir() else None



@app.route("/")
def index():
    resp = render_template("index.html", token=_token(), start_dir=str(Path.cwd()))
    # 禁用缓存：确保前端 CSS/JS 修改即时生效（历史收藏下拉文字等）
    resp = app.response_class(resp, mimetype="text/html")
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp


@app.route("/api/commands", methods=["GET"])
def api_commands():
    return jsonify({
        "order": COMMAND_ORDER,
        "commands": COMMANDS,
    })


@app.route("/api/history", methods=["GET"])
def api_history_get():
    return jsonify(_load_history())


@app.route("/api/history", methods=["POST"])
def api_history_post():
    body = request.get_json(silent=True) or {}
    cmd_id = body.get("command")
    values = body.get("values", {})
    name = (body.get("name") or "").strip()
    if cmd_id not in COMMANDS:
        return jsonify({"error": f"未知命令: {cmd_id}"}), 400
    items = _load_history()
    hid = _next_history_id(items)
    items.append({
        "id": hid,
        "command": cmd_id,
        "label": name or f"{get_command(cmd_id)['label']} #{hid}",
        "values": values,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    _save_history(items)
    return jsonify({"ok": True, "id": hid})


@app.route("/api/history/<int:hid>", methods=["DELETE"])
def api_history_delete(hid):
    items = [i for i in _load_history() if i.get("id") != hid]
    _save_history(items)
    return jsonify({"ok": True})


@app.route("/api/run", methods=["POST"])
def api_run():
    body = request.get_json(silent=True) or {}
    cmd_id = body.get("command")
    values = body.get("values", {})
    if cmd_id not in COMMANDS:
        return jsonify({"error": f"未知命令: {cmd_id}"}), 400

    violations = check_mutex(cmd_id, values)
    if violations:
        return jsonify({"error": f"互斥参数冲突: {violations}"}), 400

    if cmd_id in ("comprehensive", "standard", "multilang", "template", "numerical", "solver", "geometry", "anti_corruption", "fossil") and isinstance(values, dict):
        fmt_keys = ("json", "md", "sarif")
        # 缺省视为 True（与 build_argv 的 bool default 一致）；仅当三者都显式为 False 时拦截
        if not any(values.get(k, True) for k in fmt_keys):
            return jsonify({"error": "至少选择一种输出格式（Markdown/JSON/SARIF）"}), 400

    from .commands_meta import build_argv
    cmd_list = [sys.executable, "-m", get_command(cmd_id)["module"].split(":")[0]] + build_argv(cmd_id, values)
    cwd = values.get("root") or "."
    if not os.path.isdir(cwd):
        return jsonify({"error": f"项目根目录不存在: {cwd}"}), 400
    if not _within_roots(cwd):
        return jsonify({"error": "项目根不在允许范围内"}), 403

    try:
        run_id = runner.start(cmd_list, cwd=cwd)
    except RunnerBusy as e:
        return jsonify({"error": str(e)}), 429
    return jsonify({"run_id": run_id, "command": " ".join(cmd_list)})


@app.route("/api/stream/<run_id>")
def api_stream(run_id):
    state = runner.get(run_id)
    if state is None:
        return jsonify({"error": "未知运行"}), 404

    def generate():
        yield "data: {\"run_id\": %s, \"command\": %s}\n\n" % (
            json.dumps(run_id), json.dumps(state.command_string))
        for channel, text in runner.iter_lines(run_id):
            payload = json.dumps({"channel": channel, "text": text}, ensure_ascii=False)
            yield f"data: {payload}\n\n"
        yield f"data: {json.dumps({'done': True, 'summary': summary(state)}, ensure_ascii=False)}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/runs/<run_id>", methods=["GET"])
def api_run_status(run_id):
    state = runner.get(run_id)
    if state is None:
        return jsonify({"error": "未知运行"}), 404
    return jsonify(summary(state))


@app.route("/api/runs/<run_id>/cancel", methods=["POST"])
def api_run_cancel(run_id):
    ok = runner.cancel(run_id)
    return jsonify({"ok": ok})



@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({
        "ok": True,
        "version": "1.0.0",
        "auth_enabled": bool(_token()),
        "allowed_roots": len(_allowed_roots()),
        "projects": len(_load_projects()),
        "active_runs": runner.active_count(),
        "max_runs": runner.max_concurrent,
        "start_dir": str(Path.cwd()),
        "roots": [str(r) for r in _allowed_roots()],
    })


@app.route("/api/projects", methods=["GET"])
def api_projects_get():
    return jsonify([{"name": k, "path": v} for k, v in _load_projects().items()])


@app.route("/api/projects", methods=["POST"])
def api_projects_post():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    path = (body.get("path") or "").strip()
    if not name or not path:
        return jsonify({"error": "name 和 path 必填"}), 400
    p = Path(path).expanduser().resolve()
    if not p.is_dir():
        return jsonify({"error": f"目录不存在: {path}"}), 400
    data = _load_projects()
    if name in data:
        return jsonify({"error": f"项目已存在: {name}"}), 409
    data[name] = str(p)
    _save_projects(data)
    return jsonify({"ok": True, "name": name, "path": str(p)})


@app.route("/api/projects/<name>", methods=["DELETE"])
def api_projects_delete(name):
    data = _load_projects()
    if name not in data:
        return jsonify({"error": f"项目不存在: {name}"}), 404
    del data[name]
    _save_projects(data)
    return jsonify({"ok": True})


@app.route("/api/reports", methods=["GET"])
def api_reports():
    name = request.args.get("project") or "."
    root = _resolve_project(name)
    if root is None:
        return jsonify({"error": f"项目不存在: {name}"}), 404
    if not _within_roots(root):
        return jsonify({"error": "项目不在允许范围内"}), 403
    base = Path(get_report_base(str(root), mode="central"))
    reports = []
    if base.exists():
        for day in sorted(base.iterdir(), reverse=True):
            if not day.is_dir():
                continue
            files = {}
            for f in day.iterdir():
                if f.is_file() and f.name.startswith("comprehensive-report"):
                    files[f.suffix.lower().lstrip(".")] = str(f)
            if files:
                reports.append({"date": day.name, "files": files})
    return jsonify({"project": str(root), "reports": reports})


@app.route("/api/trend", methods=["GET"])
def api_trend():
    name = request.args.get("project") or "."
    root = _resolve_project(name)
    if root is None:
        return jsonify({"error": f"项目不存在: {name}"}), 404
    if not _within_roots(root):
        return jsonify({"error": "项目不在允许范围内"}), 403
    return jsonify({"project": str(root),
                    "history": load_history(str(root), mode="central")})


@app.route("/api/preview", methods=["POST"])
def api_preview():
    body = request.get_json(silent=True) or {}
    path = body.get("path", "")
    if not path or not os.path.isfile(path):
        return jsonify({"error": f"文件不存在: {path}"}), 404
    if not _within_roots(path):
        return jsonify({"error": "文件不在允许范围内"}), 403
    ext = os.path.splitext(path)[1].lower()
    if ext not in (".md", ".json", ".sarif", ".txt", ".log", ".csv", ".html"):
        return jsonify({"error": f"不支持预览的类型: {ext}"}), 400
    try:
        content = Path(path).read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return jsonify({"error": f"读取失败: {e}"}), 500
    ext = os.path.splitext(path)[1].lower()
    return jsonify({"path": path, "ext": ext, "content": content})


@app.route("/api/browse", methods=["POST"])
def api_browse():
    body = request.get_json(silent=True) or {}
    raw = body.get("path") or "."
    if not os.path.isdir(raw):
        return jsonify({"error": f"目录不存在: {raw}"}), 400
    # 规范化为绝对路径，保证界面显示/返回的一致
    path = os.path.abspath(raw)
    if not _within_roots(path):
        return jsonify({"error": "目录不在允许范围内"}), 403
    entries = []
    try:
        for name in sorted(os.listdir(path)):
            full = os.path.join(path, name)
            entries.append({
                "name": name,
                "is_dir": os.path.isdir(full),
                "path": os.path.abspath(full),
            })
    except OSError as e:
        return jsonify({"error": str(e)}), 500
    return jsonify({"path": path, "entries": entries})


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="arch-quality Web 操作界面")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址")
    parser.add_argument("--port", type=int, default=8765, help="监听端口")
    parser.add_argument("--no-browser", action="store_true", help="不自动打开浏览器")
    parser.add_argument("--token", default=None, help="API token（也可用 ARCHQ_UI_TOKEN）")
    parser.add_argument("--allow-root", action="append", default=[], help="允许访问的根目录（可重复）")
    parser.add_argument("--projects-file", default=None, help="项目注册文件")
    parser.add_argument("--max-runs", type=int, default=2, help="最大并发运行数")
    parser.add_argument("--timeout", type=int, default=3600, help="单次运行超时（秒）")
    args = parser.parse_args(argv)

    token = args.token or os.environ.get("ARCHQ_UI_TOKEN") or ""
    if args.host not in ("127.0.0.1", "localhost", "::1") and not token:
        print("错误: 监听非本机地址必须设置 --token（或 ARCHQ_UI_TOKEN）", file=sys.stderr)
        return 1
    app.config["ARCHQ_TOKEN"] = token
    app.config["ARCHQ_ROOTS"] = list(args.allow_root or [])
    app.config["ARCHQ_PROJECTS_FILE"] = args.projects_file or str(HISTORY_DIR / "ui-projects.json")
    runner.max_concurrent = max(1, args.max_runs)
    runner.timeout = max(1, args.timeout)

    if not args.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(f"http://{args.host}:{args.port}")).start()
    print(f"arch-quality UI: http://{args.host}:{args.port}")
    if token:
        print("API token: enabled")
    app.run(host=args.host, port=args.port, threaded=True, debug=False)
    return 0


if __name__ == "__main__":
    main()