#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test self-check untuk Module 17 (chunking lanjutan, vision, Langfuse, prompt).

Tidak membutuhkan Ollama / OpenSearch / Langfuse — semua fungsi murni.
Jalankan: python3 test_module_17.py -v
"""
import json
import os
import unittest

import rag_engine as R
from app.rag_prompt import SYSTEM_PROMPT, build_messages


class TestChunkingV2(unittest.TestCase):
    def test_breadcrumb_lengkap(self):
        md = "# Judul\n\n## Bab Satu\n\n### Sub Bab\n\nIsi sub bab.\n"
        chunks = R._split_md(md, "uji.md")
        tags = [c["source"] for c in chunks]
        self.assertTrue(any("Judul > Bab Satu > Sub Bab" in t for t in tags),
                        f"breadcrumb tidak lengkap: {tags}")

    def test_overlap_antar_chunk(self):
        para = "kalimat panjang sekali " * 40
        md = "## Bagian\n\n" + "\n\n".join([f"Paragraf {i} {para}" for i in range(8)])
        chunks = R._split_md(md, "uji.md")
        self.assertGreater(len(chunks), 1, "dokumen panjang harus terpecah")
        # Ekor chunk ke-1 harus muncul di awal badan chunk ke-2 (overlap)
        head1 = chunks[0]["text"].split("\n", 1)[1]
        head2 = chunks[1]["text"].split("\n", 1)[1]
        tail = head1[-R.CHUNK_OVERLAP:].split(" ", 1)[-1][:40]
        self.assertTrue(tail.strip(), "tail overlap kosong")
        self.assertIn(tail, head2, "overlap antar chunk tidak terpasang")

    def test_tabel_tidak_terpotong(self):
        table = "| kolom1 | kolom2 |\n|---|---|\n" + "\n".join(f"| a{i} | b{i} |" for i in range(20))
        md = "## Tabel\n\n" + ("teks pengisi " * 90) + "\n\n" + table + "\n"
        chunks = R._split_md(md, "uji.md")
        joined = "\n\n".join(c["text"] for c in chunks)
        self.assertIn("| a19 | b19 |", joined, "baris terakhir tabel hilang")
        # Header tabel harus berada di chunk yang sama dengan baris terakhirnya
        holder = [c for c in chunks if "| a19 | b19 |" in c["text"]]
        self.assertTrue(holder and "| kolom1 | kolom2 |" in holder[0]["text"],
                        "tabel terpotong antar chunk")

    def test_code_fence_tidak_terpotong(self):
        code = "```python\n" + "\n".join(f"print('baris {i}')" for i in range(40)) + "\n```"
        md = "## Kode\n\n" + ("pengisi " * 120) + "\n\n" + code + "\n"
        chunks = R._split_md(md, "uji.md")
        holders = [c for c in chunks if "print('baris 39')" in c["text"]]
        self.assertTrue(holders and "```python" in holders[0]["text"],
                        "code fence terpotong antar chunk")

    def test_max_chunk_dihormati(self):
        md = "## Besar\n\n" + "\n\n".join(["paragraf " * 60 for _ in range(30)])
        chunks = R._split_md(md, "uji.md")
        for c in chunks:
            self.assertLessEqual(len(c["text"]), R.MAX_CHUNK + R.MIN_CHUNK,
                                 "chunk melebihi batas maksimum")

    def test_knowledge_base_terchunk(self):
        kb = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge-base")
        total = 0
        for fname in sorted(os.listdir(kb)):
            if fname.endswith(".md"):
                with open(os.path.join(kb, fname), encoding="utf-8") as f:
                    chunks = R._split_md(f.read(), fname)
                self.assertTrue(chunks, f"{fname} tidak menghasilkan chunk")
                total += len(chunks)
        self.assertGreater(total, 10, "jumlah chunk KB terlalu sedikit")


class TestPrompt(unittest.TestCase):
    def test_system_prompt_ada(self):
        self.assertIn("DuoAI", SYSTEM_PROMPT)

    def test_build_messages_dengan_konteks(self):
        msgs = build_messages("Apa itu Settle Up?", "KONTEKS: Settle Up adalah ...")
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[-1], {"role": "user", "content": "Apa itu Settle Up?"})
        self.assertTrue(any("KONTEKS" in m["content"] for m in msgs if m["role"] == "system"))

    def test_build_messages_tanpa_konteks(self):
        msgs = build_messages("Halo", "")
        self.assertEqual(len(msgs), 2)


class TestVisionHelpers(unittest.TestCase):
    def test_split_data_url(self):
        mime, b64 = R._split_data_url("data:image/png;base64,AAAA")
        self.assertEqual(mime, "image/png")
        self.assertEqual(b64, "AAAA")

    def test_split_base64_murni(self):
        mime, b64 = R._split_data_url("AAAA")
        self.assertIsNone(mime)
        self.assertEqual(b64, "AAAA")

    def test_vision_candidates_unik(self):
        chain = R._vision_candidates()
        self.assertEqual(chain, list(dict.fromkeys(chain)), "kandidat model duplikat")
        self.assertIn(R.VISION_MODEL, chain)

    def test_normalize_usage(self):
        self.assertEqual(R._normalize_usage({"prompt_eval_count": 10, "eval_count": 5}),
                         {"input": 10, "output": 5, "total": 15})
        self.assertIsNone(R._normalize_usage({}))


class TestLangfuseClient(unittest.TestCase):
    def test_nonaktif_tanpa_key(self):
        lf = R.Langfuse("http://localhost:3000", "", "")
        self.assertFalse(lf.enabled)
        self.assertIsNone(lf.start("x"))          # no-op
        self.assertFalse(lf.score("tid", "s", 1))  # no-op

    def test_auth_header_base64(self):
        lf = R.Langfuse("http://localhost:3000", "pk", "sk")
        self.assertTrue(lf.enabled)
        self.assertTrue(lf._auth.startswith("Basic "))
        import base64
        self.assertEqual(base64.b64decode(lf._auth.split(" ")[1]).decode(), "pk:sk")

    def test_enabled_butuh_host(self):
        self.assertFalse(R.Langfuse("", "pk", "sk").enabled)


class TestCacheSignature(unittest.TestCase):
    def test_cache_sig_memuat_versi_chunker(self):
        import hashlib
        import inspect
        src = inspect.getsource(R.build_index)
        self.assertIn("CHUNKER_VERSION", src,
                      "signature cache harus memuat CHUNKER_VERSION agar re-embed terpicu")
        chunks = [{"text": "a"}, {"text": "b"}]
        expected = hashlib.md5(
            (R.CHUNKER_VERSION + "\x00" + "\x00".join(c["text"] for c in chunks)).encode("utf-8")
        ).hexdigest()
        self.assertEqual(len(expected), 32)


if __name__ == "__main__":
    unittest.main(verbosity=2)
