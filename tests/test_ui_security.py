# -*- coding: utf-8 -*-
"""WP-3.8 UI 加固测试：鉴权、路径限制、多项目、报告/趋势。"""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

try:
    from arch_quality.ui import server  # noqa: E402
    _HAVE_FLASK = True
except ImportError:
    server = None
    _HAVE_FLASK = False


@unittest.skipUnless(_HAVE_FLASK, "flask not installed (pip install .[ui])")
class TestUISecurity(unittest.TestCase):
    def setUp(self):
        self._saved = {k: server.app.config.get(k) for k in
                       ("ARCHQ_TOKEN", "ARCHQ_ROOTS", "ARCHQ_PROJECTS_FILE")}
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.inside = os.path.join(self.root, "inside")
        self.outside = os.path.join(self.root, "outside")
        os.makedirs(self.inside)
        os.makedirs(self.outside)
        server.app.config["ARCHQ_ROOTS"] = [self.inside]
        server.app.config["ARCHQ_PROJECTS_FILE"] = os.path.join(self.root, "projects.json")
        server.app.config["ARCHQ_TOKEN"] = ""
        server.app.config["TESTING"] = True
        self.client = server.app.test_client()

    def tearDown(self):
        for k, v in self._saved.items():
            if v is None:
                server.app.config.pop(k, None)
            else:
                server.app.config[k] = v
        self.tmp.cleanup()

    def test_health(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.get_json()["auth_enabled"])

    def test_auth_required(self):
        server.app.config["ARCHQ_TOKEN"] = "secret"
        self.assertEqual(self.client.get("/api/health").status_code, 401)
        self.assertEqual(self.client.get(
            "/api/health", headers={"Authorization": "Bearer secret"}).status_code, 200)
        self.assertEqual(self.client.get(
            "/api/health", headers={"X-ArchQ-Token": "secret"}).status_code, 200)

    def test_browse_restricted(self):
        self.assertEqual(self.client.post(
            "/api/browse", json={"path": self.inside}).status_code, 200)
        self.assertEqual(self.client.post(
            "/api/browse", json={"path": self.outside}).status_code, 403)

    def test_preview_restricted(self):
        ok = os.path.join(self.inside, "r.md")
        with open(ok, "w", encoding="utf-8") as f:
            f.write("# ok")
        self.assertEqual(self.client.post(
            "/api/preview", json={"path": ok}).status_code, 200)

        bad = os.path.join(self.outside, "x.md")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("# no")
        self.assertEqual(self.client.post(
            "/api/preview", json={"path": bad}).status_code, 403)

        exe = os.path.join(self.inside, "x.exe")
        with open(exe, "w", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(self.client.post(
            "/api/preview", json={"path": exe}).status_code, 400)

    def test_projects_crud(self):
        res = self.client.post("/api/projects", json={"name": "p1", "path": self.inside})
        self.assertEqual(res.status_code, 200)
        names = [p["name"] for p in self.client.get("/api/projects").get_json()]
        self.assertIn("p1", names)
        self.assertEqual(self.client.delete("/api/projects/p1").status_code, 200)
        names = [p["name"] for p in self.client.get("/api/projects").get_json()]
        self.assertNotIn("p1", names)

    def test_run_outside_root(self):
        res = self.client.post("/api/run", json={
            "command": "standard", "values": {"root": self.outside}})
        self.assertEqual(res.status_code, 403)

    def test_run_inside_root(self):
        with mock.patch.object(server.runner, "start", return_value="r1"):
            res = self.client.post("/api/run", json={
                "command": "standard",
                "values": {"root": self.inside, "metrics": True}})
            self.assertEqual(res.status_code, 200)

    def test_run_busy_returns_429(self):
        saved = server.runner.max_concurrent
        try:
            server.runner.max_concurrent = 0
            res = self.client.post("/api/run", json={
                "command": "standard",
                "values": {"root": self.inside, "metrics": True}})
            self.assertEqual(res.status_code, 429)
        finally:
            server.runner.max_concurrent = saved

    def test_index_title_and_sarif_tab(self):
        res = self.client.get("/")
        body = res.get_data(as_text=True)
        self.assertIn("工业软件架构质量评估操作面板", body)
        self.assertIn("tabSarif", body)
        self.assertIn("previewSarif", body)

    def test_preview_sarif(self):
        ok = os.path.join(self.inside, "r.sarif")
        with open(ok, "w", encoding="utf-8") as f:
            f.write('{"version":"2.1.0"}')
        res = self.client.post("/api/preview", json={"path": ok})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["ext"], ".sarif")

    def test_run_requires_output_format(self):
        for cmd_id in ("comprehensive", "standard", "multilang", "template",
                       "numerical", "solver", "geometry", "anti_corruption",
                       "fossil"):
            res = self.client.post("/api/run", json={
                "command": cmd_id,
                "values": {"root": self.inside, "json": False,
                           "md": False, "sarif": False},
            })
            self.assertEqual(res.status_code, 400, cmd_id)
            self.assertIn("至少选择一种输出格式", res.get_json()["error"])

    def test_browse_start_dir(self):
        self.assertEqual(self.client.post(
            "/api/browse", json={"path": os.getcwd()}).status_code, 200)

    def test_index_injects_token(self):
        server.app.config["ARCHQ_TOKEN"] = "secret"
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        self.assertIn("ARCHQ_TOKEN", body)
        self.assertIn("secret", body)

    def test_reports_and_trend(self):
        self.assertEqual(self.client.get(
            "/api/reports", query_string={"project": self.inside}).status_code, 200)
        self.assertEqual(self.client.get(
            "/api/trend", query_string={"project": self.inside}).status_code, 200)


if __name__ == "__main__":
    unittest.main()