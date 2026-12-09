# -*- coding: utf-8 -*-
"""arch-quality-opencode 安装器测试。"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(REPO / "src"))

from arch_quality_opencode import cli  # noqa: E402


def test_install_status_uninstall(tmp_path):
    dest = tmp_path / ".opencode"
    assert cli.main(["install", "--scope", "project", "--dest", str(dest)]) == 0
    assert (dest / "agents" / "architecture-quality.md").exists()
    assert (dest / "skills" / "standard-quality" / "SKILL.md").exists()
    manifest = json.loads((dest / cli.MANIFEST).read_text(encoding="utf-8"))
    assert manifest["version"] == cli.__version__
    assert cli.main(["status", "--dest", str(dest)]) == 0
    assert cli.main(["uninstall", "--dest", str(dest)]) == 0
    assert not (dest / "agents" / "architecture-quality.md").exists()


def test_with_plugin(tmp_path):
    dest = tmp_path / ".opencode"
    assert cli.main(["install", "--scope", "project", "--dest", str(dest), "--with-plugin"]) == 0
    assert (dest / "plugins" / "arch-quality-assert.js").exists()


def test_write_config(tmp_path):
    assert cli.main(["install", "--scope", "project", "--dest", str(tmp_path / ".opencode"),
                     "--write-config"]) == 0
    cfg = json.loads((tmp_path / "opencode.json").read_text(encoding="utf-8"))
    assert "architecture-quality" in cfg["agent"]
    assert cfg["skills"]["paths"]


def test_backup_on_overwrite(tmp_path):
    dest = tmp_path / ".opencode"
    agent = dest / "agents" / "architecture-quality.md"
    agent.parent.mkdir(parents=True)
    agent.write_text("old", encoding="utf-8")
    assert cli.main(["install", "--scope", "project", "--dest", str(dest)]) == 0
    assert list(agent.parent.glob("*.bak-*"))


def test_doctor(tmp_path):
    assert cli.main(["doctor", "--dest", str(tmp_path / ".opencode")]) == 0