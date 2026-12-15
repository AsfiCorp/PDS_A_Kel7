#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit + API test Evolution v4 #2 (state.js -> SQLite).

Jalankan:
    python3 tests/test_state_db.py -v
    # via container (host tanpa Python):
    # docker compose run --rm --no-deps -v "${PWD}:/src" -w /src rag \
    #   python3 tests/test_state_db.py -v
"""
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

_TMP_ROOT = tempfile.mkdtemp(prefix="duoai-state-test-")
os.environ["STATE_DB_PATH"] = os.path.join(_TMP_ROOT, "api.db")

import app.state_db as state_db  # noqa: E402
import rag_engine  # noqa: E402


class TestStateDb(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="state-db-")
        self.db = os.path.join(self.dir, "duowallet.db")
        state_db.init_db(self.db)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_01_init_idempotent(self):
        state_db.init_db(self.db)
        state_db.init_db(self.db)
        self.assertIsNone(state_db.get_state("usr_rina", self.db))

    def test_02_save_get_delete_state(self):
        data = {"wallets": [{"id": "w1", "balance": 1000}], "transactions": []}
        ts = state_db.save_state("usr_rina", data, self.db)
        self.assertTrue(ts.endswith("Z"))
        row = state_db.get_state("usr_rina", self.db)
        self.assertEqual(row["data"], data)
        # UPSERT (update, bukan duplikasi)
        data["wallets"][0]["balance"] = 5000
        state_db.save_state("usr_rina", data, self.db)
        self.assertEqual(state_db.get_state("usr_rina", self.db)["data"]["wallets"][0]["balance"], 5000)
        self.assertTrue(state_db.delete_state("usr_rina", self.db))
        self.assertIsNone(state_db.get_state("usr_rina", self.db))
        self.assertFalse(state_db.delete_state("usr_rina", self.db))

    def test_03_state_validation(self):
        with self.assertRaises(ValueError):
            state_db.save_state("usr_rina", ["bukan-dict"], self.db)
        with self.assertRaises(ValueError):
            state_db.save_state("bad id!", {"wallets": []}, self.db)
        big = {"wallets": [], "pad": "x" * (state_db.MAX_STATE_BYTES + 10)}
        with self.assertRaises(ValueError):
            state_db.save_state("usr_rina", big, self.db)

    def test_04_users_roundtrip(self):
        users = [
            {"id": "usr_a", "name": "A", "email": "a@x.com", "role": "user",
             "password": "rahasia", "avatarColor": "#111", "bio": "hello"},
            {"id": "adm_b", "name": "B", "email": "b@x.com", "role": "super_admin",
             "password": "admin123"},
        ]
        self.assertEqual(state_db.save_users(users, self.db), 2)
        got = state_db.list_users(self.db)
        self.assertEqual(len(got), 2)
        by_id = {u["id"]: u for u in got}
        self.assertEqual(by_id["usr_a"]["avatarColor"], "#111")
        self.assertEqual(by_id["usr_a"]["bio"], "hello")
        self.assertEqual(by_id["usr_a"]["password"], "rahasia")
        # full-sync: user yang dihapus dari list ikut terhapus
        self.assertEqual(state_db.save_users([users[0]], self.db), 1)
        self.assertEqual([u["id"] for u in state_db.list_users(self.db)], ["usr_a"])

    def test_05_config_roundtrip(self):
        self.assertIsNone(state_db.get_config("site_config", self.db))
        value = {"appName": "DuoWallet", "featuresEnabled": {"aiCopilot": False}}
        state_db.set_config("site_config", value, self.db)
        self.assertEqual(state_db.get_config("site_config", self.db), value)
        value["appName"] = "DuoWallet v2"
        state_db.set_config("site_config", value, self.db)
        self.assertEqual(state_db.get_config("site_config", self.db)["appName"], "DuoWallet v2")


def _http(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return resp.getcode(), (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, (json.loads(raw) if raw else {})
        except ValueError:
            return e.code, raw


class TestStateApi(unittest.TestCase):
    """Uji endpoint HTTP /state/<id>, /users, /site-config di rag_engine.Handler."""

    @classmethod
    def setUpClass(cls):
        cls.server = rag_engine.ThreadingHTTPServer(("127.0.0.1", 0), rag_engine.Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        conn = sqlite3.connect(os.environ["STATE_DB_PATH"])
        conn.executescript("DELETE FROM user_state; DELETE FROM users; DELETE FROM app_config;")
        conn.commit()
        conn.close()

    def test_01_state_put_get_delete(self):
        data = {"wallets": [{"id": "w1", "balance": 250000}], "transactions": [{"id": "t1"}]}
        code, out = _http("PUT", f"{self.base}/state/usr_rina", {"data": data})
        self.assertEqual(code, 200)
        self.assertTrue(out.get("ok"))
        code, out = _http("GET", f"{self.base}/state/usr_rina")
        self.assertEqual(code, 200)
        self.assertEqual(out["data"], data)
        self.assertTrue(out.get("updated_at"))
        code, _ = _http("DELETE", f"{self.base}/state/usr_rina")
        self.assertEqual(code, 200)
        code, _ = _http("GET", f"{self.base}/state/usr_rina")
        self.assertEqual(code, 404)

    def test_02_state_validation_http(self):
        code, _ = _http("PUT", f"{self.base}/state/bad%20id", {"data": {"wallets": []}})
        self.assertEqual(code, 400)
        code, _ = _http("PUT", f"{self.base}/state/usr_rina", {"foo": "bar"})
        self.assertEqual(code, 400)
        big = {"wallets": [], "pad": "x" * (state_db.MAX_STATE_BYTES + 10)}
        code, _ = _http("PUT", f"{self.base}/state/usr_rina", {"data": big})
        self.assertEqual(code, 413)
        code, _ = _http("GET", f"{self.base}/state/bad%20id")
        self.assertEqual(code, 400)

    def test_03_users_and_site_config(self):
        users = [{"id": "usr_a", "name": "A", "email": "a@x.com", "role": "user",
                  "password": "pw", "bio": "keep"}]
        code, out = _http("PUT", f"{self.base}/users", {"users": users})
        self.assertEqual(code, 200)
        self.assertEqual(out.get("count"), 1)
        code, out = _http("GET", f"{self.base}/users")
        self.assertEqual(code, 200)
        self.assertEqual(out["users"][0]["bio"], "keep")
        # POST /users sebagai alias PUT (sesuai rencana GET/POST /users)
        code, _ = _http("POST", f"{self.base}/users", {"users": []})
        self.assertEqual(code, 200)
        self.assertEqual(_http("GET", f"{self.base}/users")[1]["users"], [])

        cfg = {"appName": "DuoWallet", "featuresEnabled": {"aiCopilot": True}}
        code, _ = _http("PUT", f"{self.base}/site-config", {"value": cfg})
        self.assertEqual(code, 200)
        code, out = _http("GET", f"{self.base}/site-config")
        self.assertEqual(code, 200)
        self.assertEqual(out["value"], cfg)
        code, _ = _http("PUT", f"{self.base}/site-config", {"value": "bukan-objek"})
        self.assertEqual(code, 400)

    def test_04_migration_semantics(self):
        # Fresh deploy: 404 dulu -> frontend melakukan PUT migrasi -> 200
        code, _ = _http("GET", f"{self.base}/state/usr_dimas")
        self.assertEqual(code, 404)
        code, out = _http("PUT", f"{self.base}/state/usr_dimas",
                          {"data": {"wallets": [], "transactions": []}})
        self.assertEqual(code, 200)
        code, out = _http("GET", f"{self.base}/state/usr_dimas")
        self.assertEqual(code, 200)


if __name__ == "__main__":
    unittest.main()
