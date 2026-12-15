#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit test scripts/setup_dashboards.py memakai fake Dashboards API (stdlib only).

Jalankan:
    python3 tests/test_setup_dashboards.py -v
    # via container (host tanpa Python):
    # docker compose run --rm --no-deps -v "${PWD}:/src" -w /src rag \
    #   python3 tests/test_setup_dashboards.py -v
"""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import setup_dashboards as S  # noqa: E402


class FakeDashboards:
    """Fake HTTP server yang meniru endpoint saved objects & settings Dashboards 2.11."""

    def __init__(self):
        self.patterns = {}      # id -> title
        self.default_index = None
        self.calls = []         # (method, path)
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, code, obj):
                body = json.dumps(obj).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _read(self):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n).decode("utf-8") if n else "{}"
                return json.loads(raw or "{}")

            def do_GET(self):
                path = urlparse(self.path).path
                fake.calls.append(("GET", path))
                if path == "/api/status":
                    return self._send(200, {"status": {"overall": {"state": "green"}}})
                if path == "/api/saved_objects/_find":
                    items = [
                        {"type": "index-pattern", "id": pid, "attributes": {"title": title}}
                        for pid, title in fake.patterns.items()
                    ]
                    return self._send(200, {"page": 1, "per_page": 100,
                                            "total": len(items), "saved_objects": items})
                if path == "/api/opensearch-dashboards/settings":
                    settings = {}
                    if fake.default_index:
                        settings["defaultIndex"] = {"userValue": fake.default_index}
                    return self._send(200, {"settings": settings})
                return self._send(404, {"error": "not found"})

            def do_POST(self):
                path = urlparse(self.path).path
                fake.calls.append(("POST", path))
                if self.headers.get("osd-xsrf") != "true":
                    return self._send(400, {"error": "osd-xsrf header wajib"})
                body = self._read()
                if path.startswith("/api/saved_objects/index-pattern/"):
                    pid = path.rsplit("/", 1)[-1]
                    if pid in fake.patterns:
                        return self._send(409, {"error": "exists"})
                    fake.patterns[pid] = (body.get("attributes") or {}).get("title")
                    return self._send(200, {"id": pid, "type": "index-pattern",
                                            "attributes": body.get("attributes")})
                if path == "/api/opensearch-dashboards/settings":
                    changes = body.get("changes") or {}
                    if "defaultIndex" in changes:
                        fake.default_index = changes["defaultIndex"]
                    return self._send(200, {"settings": {
                        "defaultIndex": {"userValue": fake.default_index}}})
                return self._send(404, {"error": "not found"})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.base_url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    def count(self, method, prefix):
        return sum(1 for m, p in self.calls if m == method and p.startswith(prefix))


class TestSetupDashboards(unittest.TestCase):
    def setUp(self):
        self.fake = FakeDashboards()

    def tearDown(self):
        self.fake.stop()

    def _run(self, **kw):
        return S.setup(base_url=self.fake.base_url, wait=0, log=lambda *_: None, **kw)

    def test_01_create_when_missing(self):
        result = self._run()
        self.assertTrue(result["created"])
        self.assertEqual(result["id"], S.DEFAULT_ID)
        self.assertTrue(result["default"])
        self.assertEqual(self.fake.patterns, {S.DEFAULT_ID: S.DEFAULT_PATTERN})
        self.assertEqual(self.fake.default_index, S.DEFAULT_ID)

    def test_02_idempotent_second_run(self):
        self._run()
        result = self._run()
        self.assertFalse(result["created"])
        self.assertTrue(result["default"])
        self.assertEqual(len(self.fake.patterns), 1)
        self.assertEqual(self.fake.count("POST", "/api/saved_objects/index-pattern/"), 1)
        self.assertEqual(self.fake.count("POST", "/api/opensearch-dashboards/settings"), 1)

    def test_03_existing_manual_pattern_kept(self):
        self.fake.patterns["uuid-manual-123"] = S.DEFAULT_PATTERN
        result = self._run()
        self.assertFalse(result["created"])
        self.assertEqual(result["id"], "uuid-manual-123")
        self.assertEqual(self.fake.count("POST", "/api/saved_objects/index-pattern/"), 0)
        self.assertEqual(self.fake.default_index, "uuid-manual-123")

    def test_04_default_already_set_no_settings_post(self):
        self.fake.patterns["uuid-manual-123"] = S.DEFAULT_PATTERN
        self.fake.default_index = "uuid-manual-123"
        result = self._run()
        self.assertTrue(result["default"])
        self.assertEqual(self.fake.count("POST", "/api/opensearch-dashboards/settings"), 0)

    def test_05_wait_ready_error_when_unreachable(self):
        fake2 = FakeDashboards()
        url = fake2.base_url
        fake2.stop()
        with self.assertRaises(RuntimeError):
            S.wait_ready(url, wait_seconds=0, log=lambda *_: None)


if __name__ == "__main__":
    unittest.main()
