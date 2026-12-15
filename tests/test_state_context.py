#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test integrasi state SQLite -> konteks /rag/chat (Evolution v4 #2/#6 fase 1).

Jalankan:
    python3 tests/test_state_context.py -v
    # via container (host tanpa Python):
    # docker compose run --rm --no-deps -v "${PWD}:/src" -w /src rag \
    #   python3 tests/test_state_context.py -v
"""
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

_TMP_ROOT = tempfile.mkdtemp(prefix="duoai-state-ctx-test-")
os.environ["STATE_DB_PATH"] = os.path.join(_TMP_ROOT, "api.db")

import app.state_db as state_db  # noqa: E402
import rag_engine  # noqa: E402
from app.rag_prompt import build_messages  # noqa: E402

SAMPLE_STATE = {
    "currentUser": {"id": "usr_rina", "name": "Rina", "email": "rina@example.com", "role": "user"},
    "daysLeftInMonth": 8,
    "safetyBuffer": 500000,
    "monthlyIncome": 12000000,
    "wallets": [
        {"id": "w_bca", "name": "Rina BCA", "type": "Bank", "balance": 4100000, "scope": "personal"},
        {"id": "w_gopay", "name": "Rina GoPay", "type": "E-wallet", "balance": 650000, "scope": "personal"},
        {"id": "w_cash", "name": "Rina Cash", "type": "Cash", "balance": 250000, "scope": "personal"},
        {"id": "w_joint", "name": "Joint BCA", "type": "Bank", "balance": 8850000, "scope": "collab"},
    ],
    "budgets": {
        "personal": [
            {"id": "b_food", "category": "Food & Drinks", "limit": 800000, "spent": 700000},
            {"id": "b_shop", "category": "Shopping", "limit": 500000, "spent": 580000},
        ],
        "collab": [{"id": "cb_groc", "category": "Groceries", "limit": 1400000, "spent": 1180000}],
    },
    "goals": {
        "personal": [
            {"id": "g1", "name": "New Headphones", "target": 500000, "saved": 150000,
             "status": "At risk", "monthlyCommitment": 300000},
        ],
        "collab": [
            {"id": "cg1", "name": "Anniversary Trip", "target": 4000000, "saved": 2400000,
             "status": "On track"},
        ],
    },
    "bills": {
        "personal": [
            {"id": "bill_telk", "name": "Telkomsel", "amount": 150000, "status": "Due soon"},
            {"id": "bill_anniv", "name": "Contribution", "amount": 220000, "status": "Scheduled"},
            {"id": "bill_gym", "name": "Gym membership", "amount": 250000, "status": "Due soon"},
            {"id": "bill_spot", "name": "Spotify", "amount": 86000, "status": "Upcoming"},
            {"id": "bill_paid", "name": "Already Paid", "amount": 999000, "status": "Paid"},
        ],
        "collab": [{"id": "cbill_pln", "name": "PLN Electricity", "amount": 450000, "status": "Due soon"}],
    },
    "transactions": [
        {"id": "t1", "merchant": "Indomaret", "category": "Groceries", "amount": -87500,
         "date": "24 Oct 2026", "shared": True, "dimasOwes": 43750, "isSettled": False},
        {"id": "t2", "merchant": "Grab", "category": "Transport", "amount": -32000,
         "date": "24 Oct 2026", "shared": False},
        {"id": "t3", "merchant": "Salary", "category": "Salary", "amount": 12000000,
         "date": "1 Oct 2026", "shared": False},
    ],
}


def _clear_api_db():
    conn = sqlite3.connect(os.environ["STATE_DB_PATH"])
    conn.executescript("DELETE FROM user_state; DELETE FROM users; DELETE FROM app_config;")
    conn.commit()
    conn.close()


class TestBuildUserStateContext(unittest.TestCase):
    def setUp(self):
        _clear_api_db()
        state_db.save_state("usr_rina", SAMPLE_STATE)

    def test_01_summary_contains_key_facts(self):
        ctx = rag_engine.build_user_state_context("usr_rina")
        self.assertIn("User aktif: Rina (rina@example.com, role=user)", ctx)
        self.assertIn("Total saldo pribadi: Rp5.000.000; kas bersama: Rp8.850.000", ctx)
        self.assertIn("Rina BCA (personal) Rp4.100.000", ctx)
        self.assertIn("Anggaran personal: Food & Drinks Rp700.000/Rp800.000", ctx)
        self.assertIn("Target tabungan personal: New Headphones Rp150.000/Rp500.000", ctx)
        self.assertIn("Tagihan personal: Telkomsel Rp150.000 (Due soon)", ctx)
        self.assertIn("Indomaret", ctx)
        self.assertIn("Total utang patungan belum lunas (Dimas owes): Rp43.750", ctx)
        # Safe-to-Spend: (5.000.000 - 706.000 - 300.000 - 500.000) / 8 = 436.750
        self.assertIn("Rp436.750/hari", ctx)
        self.assertIn("Pemasukan bulanan: Rp12.000.000", ctx)

    def test_02_missing_user_returns_empty(self):
        self.assertEqual(rag_engine.build_user_state_context(""), "")
        self.assertEqual(rag_engine.build_user_state_context(None), "")
        self.assertEqual(rag_engine.build_user_state_context("usr_tidak_ada"), "")

    def test_03_max_chars_caps_summary(self):
        ctx = rag_engine.build_user_state_context("usr_rina", max_chars=100)
        self.assertLessEqual(len(ctx), 160)
        self.assertIn("ringkasan dipotong", ctx)

    def test_04_odd_shapes_do_not_crash(self):
        state_db.save_state("usr_odd", {"wallets": "bukan-list", "transactions": [None, {"amount": "abc"}]})
        ctx = rag_engine.build_user_state_context("usr_odd")
        self.assertIn("Total saldo pribadi: Rp0", ctx)


class TestBuildMessages(unittest.TestCase):
    def test_01_without_user_context_backward_compatible(self):
        msgs = build_messages("halo", "KONTEKS KB")
        self.assertEqual(len(msgs), 3)
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("KONTEKS KNOWLEDGE BASE", msgs[1]["content"])

    def test_02_with_user_context(self):
        msgs = build_messages("halo", "KONTEKS KB", user_context="- Total saldo pribadi: Rp5.000.000")
        self.assertEqual(len(msgs), 4)
        self.assertIn("KONTEKS DATA PENGGUNA", msgs[2]["content"])
        self.assertIn("Rp5.000.000", msgs[2]["content"])
        self.assertEqual(msgs[-1]["content"], "halo")


def _http(method, url, body=None, headers=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdrs = dict(headers or {})
    if body is not None:
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            return resp.getcode(), (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, (json.loads(raw) if raw else {})
        except ValueError:
            return e.code, raw


class TestChatApiStateInjection(unittest.TestCase):
    """POST /chat harus menyuntikkan ringkasan state user dari SQLite (uid sendiri)."""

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
        _clear_api_db()
        state_db.save_state("usr_rina", SAMPLE_STATE)

    def _chat(self, payload, headers=None, captured=None):
        calls = captured if captured is not None else {}

        def fake_chat(question, context="", lf_trace=None, session_id=None, model=None, user_context=""):
            calls.update(question=question, user_context=user_context)
            return {"answer": "ok", "model": "stub", "engine": "ollama-chat", "elapsed_s": 0.01}

        with mock.patch.object(rag_engine, "embed_texts", return_value=[[]]), \
                mock.patch.object(rag_engine, "chat_answer", side_effect=fake_chat):
            return _http("POST", f"{self.base}/chat", payload, headers=headers)

    def test_01_header_user_injects_state(self):
        captured = {}
        code, out = self._chat({"query": "berapa saldo saya?", "top_k": 1},
                               headers={"X-DuoAI-User": "usr_rina"}, captured=captured)
        self.assertEqual(code, 200)
        self.assertTrue(out.get("user_state"))
        self.assertIn("Total saldo pribadi: Rp5.000.000", captured["user_context"])
        self.assertIn("Rina BCA", captured["user_context"])

    def test_02_payload_user_id_injects_state(self):
        captured = {}
        code, out = self._chat({"query": "hutang dimas berapa?", "top_k": 1, "user_id": "usr_rina"},
                               captured=captured)
        self.assertEqual(code, 200)
        self.assertTrue(out.get("user_state"))
        self.assertIn("Rp43.750", captured["user_context"])

    def test_03_without_user_no_state(self):
        captured = {}
        code, out = self._chat({"query": "harga bitcoin?", "top_k": 1}, captured=captured)
        self.assertEqual(code, 200)
        self.assertFalse(out.get("user_state"))
        self.assertEqual(captured["user_context"], "")

    def test_04_include_state_false_opts_out(self):
        captured = {}
        code, out = self._chat({"query": "berapa saldo saya?", "top_k": 1, "include_state": False},
                               headers={"X-DuoAI-User": "usr_rina"}, captured=captured)
        self.assertEqual(code, 200)
        self.assertFalse(out.get("user_state"))
        self.assertEqual(captured["user_context"], "")

    def test_05_unknown_user_no_state(self):
        captured = {}
        code, out = self._chat({"query": "halo", "top_k": 1},
                               headers={"X-DuoAI-User": "usr_tidak_ada"}, captured=captured)
        self.assertEqual(code, 200)
        self.assertFalse(out.get("user_state"))
        self.assertEqual(captured["user_context"], "")


if __name__ == "__main__":
    unittest.main()
