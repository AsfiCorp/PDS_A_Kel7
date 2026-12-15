#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test Evolution v4 #3 — upload Knowledge Base (.md) via API (semua akun, tanpa hapus).

Jalankan:
    python3 tests/test_ingest_api.py -v
    # via container (host tanpa Python):
    # docker compose run --rm --no-deps -v "${PWD}:/src" -w /src rag \
    #   python3 tests/test_ingest_api.py -v
"""
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

_TMP_ROOT = tempfile.mkdtemp(prefix="duoai-ingest-test-")
os.environ["STATE_DB_PATH"] = os.path.join(_TMP_ROOT, "api.db")

import rag_engine  # noqa: E402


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


def fake_embed(texts):
    """Mock embedding deterministik (tanpa Ollama)."""
    return [[0.01 * (i + 1)] * 4 for i in range(len(texts))]


class FakeVectorStore:
    """Fake VectorStore: catat semua operasi tulis/hapus OpenSearch."""

    def __init__(self):
        self.indexed = []   # (doc_id, metadata)
        self.deleted_docs = []
        self.delete_queries = []
        self.ensure_calls = 0

    def ensure_index(self, index_name):
        self.ensure_calls += 1

    def index_document(self, index_name, doc_id, text, embedding, metadata):
        self.indexed.append((doc_id, metadata))

    def delete_document(self, index_name, doc_id):
        self.deleted_docs.append(doc_id)
        return False

    def delete_by_query(self, index_name, query):
        self.delete_queries.append(query)
        return 0

    def search(self, index_name, query_embedding, k=5):
        return []


SAMPLE_MD = """# SOP Beasiswa Unggulan

## Syarat Pendaftaran
1. Mahasiswa aktif semester 3.
2. IPK minimal 3.25.
3. Mengunggah surat rekomendasi dosen.

## Tahapan
1. Isi formulir di portal beasiswa.
2. Unggah dokumen pendukung.
3. Wawancara seleksi.
"""


class TestIngestApi(unittest.TestCase):
    """POST /ingest (semua akun), GET /ingest/files, dan tidak ada DELETE /ingest."""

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
        self.kb = tempfile.mkdtemp(prefix="kb-")
        self.cache = os.path.join(self.kb, "cache.json")
        self.fake_vs = FakeVectorStore()
        rag_engine._chunks, rag_engine._vectors, rag_engine._ready = [], [], False
        self.patches = [
            mock.patch.object(rag_engine, "kb_folder", return_value=self.kb),
            mock.patch.object(rag_engine, "CACHE", self.cache),
            mock.patch.object(rag_engine, "embed_texts", side_effect=fake_embed),
            mock.patch.object(rag_engine, "_vector_store", self.fake_vs),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        shutil.rmtree(self.kb, ignore_errors=True)

    # --- GET /ingest/files -------------------------------------------------
    def test_01_files_empty(self):
        code, out = _http("GET", f"{self.base}/ingest/files")
        self.assertEqual(code, 200)
        self.assertEqual(out.get("files"), [])

    # --- POST /ingest: sukses untuk semua akun (tanpa header / role apa pun) ----
    def test_02_upload_anonymous_ok(self):
        code, out = _http("POST", f"{self.base}/ingest",
                          {"filename": "sop-beasiswa.md", "content": SAMPLE_MD})
        self.assertEqual(code, 200, out)
        self.assertTrue(out.get("ok"))
        self.assertEqual(out.get("file"), "sop-beasiswa.md")
        self.assertGreater(out.get("chunks", 0), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.kb, "sop-beasiswa.md")))
        self.assertIsNone(out.get("uploaded_by"))
        # chunk masuk ke index memori (in-memory fallback)
        sources = [c["source"] for c in rag_engine._chunks]
        self.assertTrue(any(s.startswith("sop-beasiswa.md") for s in sources), "chunk file harus ada di _chunks")
        self.assertTrue(rag_engine._ready)
        self.assertTrue(os.path.isfile(self.cache), "cache index harus ditulis ulang")

    def test_03_upload_any_user_role_ok(self):
        code, out = _http("POST", f"{self.base}/ingest",
                          {"filename": "sop-beasiswa.md", "content": SAMPLE_MD},
                          headers={"X-DuoAI-User": "usr_rina"})
        self.assertEqual(code, 200, out)
        self.assertEqual(out.get("uploaded_by"), "usr_rina")

    def test_04_files_listed_after_upload(self):
        _http("POST", f"{self.base}/ingest",
              {"filename": "sop-beasiswa.md", "content": SAMPLE_MD})
        code, out = _http("GET", f"{self.base}/ingest/files")
        self.assertEqual(code, 200)
        names = [f["file"] for f in out.get("files", [])]
        self.assertEqual(names, ["sop-beasiswa.md"])
        self.assertGreater(out["files"][0].get("size", 0), 0)

    # --- Validasi -----------------------------------------------------------
    def test_05_reject_non_md(self):
        code, out = _http("POST", f"{self.base}/ingest",
                          {"filename": "catatan.txt", "content": SAMPLE_MD})
        self.assertEqual(code, 400, out)

    def test_06_reject_path_traversal(self):
        for bad in ["../evil.md", "sub/dir.md", "..\\evil.md", ".hidden.md"]:
            code, out = _http("POST", f"{self.base}/ingest",
                              {"filename": bad, "content": SAMPLE_MD})
            self.assertEqual(code, 400, f"{bad} harus ditolak: {out}")
        self.assertEqual(os.listdir(self.kb), [], "tidak boleh ada file tertulis")

    def test_07_reject_empty_content(self):
        code, _ = _http("POST", f"{self.base}/ingest", {"filename": "a.md", "content": "   "})
        self.assertEqual(code, 400)
        code, _ = _http("POST", f"{self.base}/ingest", {"filename": "a.md"})
        self.assertEqual(code, 400)

    def test_08_reject_too_large(self):
        big = "# Judul\n\n" + ("teks panjang " * 200000)  # ~2.6 MB > 2 MB
        code, out = _http("POST", f"{self.base}/ingest", {"filename": "besar.md", "content": big})
        self.assertEqual(code, 413, out)
        self.assertFalse(os.path.exists(os.path.join(self.kb, "besar.md")))

    # --- Replace idempotent (upload ulang file yang sama) --------------------
    def test_09_reupload_replaces_chunks(self):
        _http("POST", f"{self.base}/ingest",
              {"filename": "sop-beasiswa.md", "content": SAMPLE_MD})
        n1 = len([c for c in rag_engine._chunks if c["source"].startswith("sop-beasiswa.md")])
        self.fake_vs.indexed.clear()
        code, out2 = _http("POST", f"{self.base}/ingest",
                           {"filename": "sop-beasiswa.md", "content": SAMPLE_MD})
        self.assertEqual(code, 200)
        n2 = len([c for c in rag_engine._chunks if c["source"].startswith("sop-beasiswa.md")])
        self.assertEqual(n1, n2, "upload ulang tidak boleh menduplikasi chunk")
        # OpenSearch: doc_id chunk-level filename#i dan delete_by_query metadata.file
        doc_ids = [d for d, _ in self.fake_vs.indexed]
        self.assertTrue(doc_ids and all(d.startswith("sop-beasiswa.md#") for d in doc_ids), doc_ids)
        self.assertTrue(
            any(q.get("term", {}).get("metadata.file.keyword") == "sop-beasiswa.md"
                for q in self.fake_vs.delete_queries),
            "harus ada delete_by_query metadata.file sebelum re-index")

    # --- Embedding gagal -> rollback (file tidak tertulis) --------------------
    def test_10_embed_failure_no_file_written(self):
        with mock.patch.object(rag_engine, "embed_texts", return_value=[]):
            code, out = _http("POST", f"{self.base}/ingest",
                              {"filename": "gagal.md", "content": SAMPLE_MD})
        self.assertEqual(code, 502, out)
        self.assertFalse(os.path.exists(os.path.join(self.kb, "gagal.md")))

    # --- Tidak ada fitur hapus dokumen ---------------------------------------
    def test_11_delete_route_not_available(self):
        _http("POST", f"{self.base}/ingest",
              {"filename": "sop-beasiswa.md", "content": SAMPLE_MD})
        code, _ = _http("DELETE", f"{self.base}/ingest/sop-beasiswa.md")
        self.assertEqual(code, 404, "DELETE /ingest/<file> harus tidak tersedia")
        self.assertTrue(os.path.isfile(os.path.join(self.kb, "sop-beasiswa.md")),
                        "file tetap ada setelah DELETE (tidak ada fitur hapus)")


if __name__ == "__main__":
    unittest.main()
