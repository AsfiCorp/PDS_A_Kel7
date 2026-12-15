# MODUL UTS — DuoAI Copilot: RAG + SLM On-Device

### Panduan Bedah Kode Lengkap: Semua File Proyek Ditampilkan Utuh, Baris-demi-Baris

> **Versi 2.0 — "Full Source Edition".** Semua kode di modul ini **disalin verbatim** dari file proyek asli oleh `doc/tools/build_listings.py`, bukan diketik ulang. Setiap baris punya nomor asli di kiri (`142 │ …`) sehingga bisa langsung dicocokkan dengan VS Code. Total **26 file / 6.342 baris kode** ditampilkan tanpa potongan.
>
> **Aturan main**: Bagian 0–2 untuk *memahami alur*, Bagian 3 untuk *bedah kode*, Bagian 4–8 untuk *hafalan & sidang*, Lampiran A–C untuk *rujukan lengkap + regenerasi dokumen*.

---

## 📖 BAGIAN 0 — CARA MEMAKAI MODUL INI (WAJIB DIBACA 5 MENIT)

### 0.1 Legenda Ikon

| Ikon | Arti | Kapan Dipakai |
|---|---|---|
| 🧠 | **WAJIB HAFAL** | Angka, rumus, nama fungsi — penguji bisa tanya kapan saja |
| 💡 | **Analogi** | Cara cepat *ngerti konsep* pakai perbandingan sehari-hari |
| ⚠️ | **Jebakan Dosen** | Pertanyaan jebakan yang sering membeduk mahasiswa |
| 📏 | **Baris Kode Kunci** | Patokan letak kode di file (untuk bedah hidung) |
| 📄 | **Listing Lengkap** | Kode utuh file tersebut, bernomor baris asli |
| 🗺️ | **Peta Baris** | Tabel navigasi: baris berapa memuat blok apa |
| 🔁 | **Kartu Kilat** | Latihan tanya-jawab singkat untuk hafalan |

### 0.2 Tiga Jalur Baca (pilih sesuai situasi)

| Situasi | Jalur | Estimasi |
|---|---|---|
| **H-3 UTS, belum paham apa pun** | Bagian 0 → 1 → 2 → 4 → 6 → 8 (lewati Bagian 3 dulu) | 2 jam |
| **Mau benar-benar paham kode** | Bagian 2 → 3.1–3.10 → Lampiran A | 1 hari |
| **Cari 1 baris tertentu saat sidang** | PDF → Daftar Isi bernomor halaman → sub-bab file → kolom nomor baris | < 1 menit |

### 0.3 Jadwal Belajar 3 Hari (kelompok 4 orang)

| Hari | Target | Durasi |
|---|---|---|
| Hari 1 | Bagian 1–2 (peta sistem & alur) + Bagian 4 (konsep dasar) | 2 jam |
| Hari 2 | Bagian 3 (bedah file sesuai role) + Bagian 5 (fitur baru) | 3 jam |
| Hari 3 | Bagian 6–7 (kisi-kisi role + Q&A) + Bagian 8 (flashcards) | 2 jam |

### 0.4 Cara Membaca Listing Kode di Modul Ini

Semua blok kode di Bagian 3 dan Lampiran punya bentuk **sama**:

```
  13 │ import hashlib
  14 │ import json
  15 │ import math
```

| Kolom | Arti |
|---|---|
| `  13 │` | **Nomor baris asli file** (bukan nomor urut tampilan). `13` = baris ke-13 file asli. |
| `│` | Garis pemisah — bukan bagian kode. Jangan ikut di-copy. |
| sesudah `│` | Isi baris **persis** seperti di file (spasi/indentasi dipertahankan). |

**3 hal yang dijamin oleh modul ini:**

1. **Tidak ada `…` di dalam listing.** Kalau sebuah file 2.015 baris, yang tampil 2.015 baris. Tidak ada "kode dipotong karena terlalu panjang".
2. **Nomor baris tidak pernah bergeser.** Nomor di-*generate* dari file asli, jadi kalau dosen bilang *"coba buka baris 1637"*, isinya pasti `body: JSON.stringify({ query: userQuery, top_k: 5 }),`.
3. **Bisa diverifikasi sendiri.** Jalankan `python3 doc/tools/build_listings.py --verify` → alat membuang semua nomor baris lalu `diff` dengan file asli. Hasil wajib **0 baris berbeda**.

> ⚠️ **Kenapa versi lama tidak ada kodenya?** Versi 1.0 hanya memuat tabel penjelasan + rujukan nomor baris. Itu cukup untuk hafalan, tapi gagal saat dosen berkata *"tunjukkan kodenya"*. Versi 2.0 menutup celah itu: penjelasan **dan** kode lengkapnya ada di halaman yang sama.

### 0.5 Peta Dokumen (file mana dibahas di mana)

| Lokasi di modul | Isi | Jumlah baris kode |
|---|---|---|
| Bagian 3.1–3.10 | 10 file inti (RAG engine, `app/`, Docker, frontend AI) | 3.471 |
| Lampiran A.1–A.10 | 14 file pendukung (state, dataset, test, KB, Modelfile) | 1.670 |
| Lampiran B.1–B.2 | 2 file layar (personal & collab) untuk role DA | 1.201 |
| Lampiran C | Cara regenerasi & verifikasi dokumen | — |
| **Total** | **26 file** | **6.342 baris verbatim** |

---

## 🗺️ BAGIAN 1 — PETA BESAR: 1 APLIKASI, 5 CONTAINER

### 1.1 Analogi Restoran 💡
Bayangkan DuoAI adalah sebuah **restoran**:

| Container | Peran Restoran | Port |
|---|---|---|
| `duoai-web` (Nginx) | **Pramusaji** — terima pesanan pelanggan & antar ke meja yang tepat | 🧠 **8080** |
| `duoai-rag` (Python stdlib) | **Kepala gudang** — cari bahan/bumbu relevan di rak | 🧠 **8000** |
| `duoai-opensearch` | **Rak bumbu pintar** — simpan bahan & tahu mana yang mirip pesanan | 🧠 **9200** |
| `duoai-opensearch-dashboards` | **CCTV gudang** — layar monitor isi rak (GUI browser) | 🧠 **5601** |
| `duoai-ollama` | **Koki** — masak jawaban dari bahan yang disodorkan | 🧠 **11434** |

**Mnemonic port "WAKO-D"**: **W**eb 8080 → **A**PI RAG 8000 → **K**atalog 9200 → **O**bservasi 5601 → **D**apur AI 11434.

### 1.2 Tabel Rute (siapa bicara ke siapa)

```
Browser pengguna
   │  http://localhost:8080
   ▼
[Nginx :8080] ──/api/*──► [Ollama :11434]   (inferensi model llama3.2:3b)
   │            └─/rag/*─► [RAG Engine :8000] ──► [OpenSearch :9200]
   │                                │
   │                                └──► [Ollama :11434] (embedding nomic-embed-text)
   ▼
[OpenSearch Dashboards :5601]  (dibuka manusia langsung via browser)
```

⚠️ **Jebakan dosen #1**: *"Kenapa browser tidak CORS error padahal ada 3 backend?"*
✅ **Jawab**: Karena semua request lewat **satu pintu port 8080 (same-origin)**. Nginx mem-proxy `/api/*` ke Ollama dan `/rag/*` ke RAG engine — browser menganggap semuanya satu domain. Bukti kodenya: `docker/nginx.conf` baris 21–44 (Bagian 3.5b).

⚠️ **Jebakan dosen #2**: *"Apa gunanya Dashboards kalau user tidak pakai?"*
✅ **Jawab**: Alat **debugging & monitoring** — cek kesehatan cluster (green/yellow/red), jumlah dokumen index, dan uji kueri k-NN langsung di Dev Tools.

### 1.3 Inventaris File Proyek (26 file yang ditampilkan utuh)

| File | Baris | Peran satu kalimat | Dibahas di |
|---|---|---|---|
| `rag_engine.py` | 327 | Orkestrator retrieval: chunking, embedding, index, HTTP `/rag/query` | 3.1 |
| `app/embeddings.py` | 33 | 1 teks → vektor 768-D via Ollama (endpoint baru + lama) | 3.2 |
| `app/vector_store.py` | 136 | Klien OpenSearch: ensure_index, index_document, knn search | 3.3 |
| `app/ingest.py` | 55 | Pipeline ingestion knowledge-base → OpenSearch | 3.4 |
| `app/__init__.py` | 1 | Penanda bahwa `app/` adalah Python package | 3.10 |
| `docker-compose.yml` | 101 | Orkestrasi 5 container + volume + profile | 3.5a |
| `docker/nginx.conf` | 49 | Gateway same-origin: `/api`, `/ollama`, `/rag` | 3.5b |
| `websitekeuangan-v2/app.js` | 2.015 | Seluruh UI + pipeline GARIP-OF (`generateAiResponse`) | 3.6 |
| `websitekeuangan-v2/desktop.js` | 537 | Shell desktop + toggle mode & engine AI | 3.7 |
| `websitekeuangan-v2/index.html` | 217 | Markup mobile/desktop + tombol toggle + urutan `<script>` | 3.8 |
| `websitekeuangan-v2/state.js` | 982 | `DuoState` + `DuoAuth` + `Security` + `DataBible` | A.1 |
| `generate_dataset.py` | 298 | Generator 66 dialog ChatML (4 pilar) | A.2 |
| `duoai_training_dataset.jsonl` | 66 | Dataset latih/benchmark, 1 baris = 1 dialog | A.10 |
| `doc/Modelfile` | 64 | Resep model `duoai-copilot` (base + parameter + system) | A.6 |
| `docker/Dockerfile.rag` | 16 | Image RAG, 100% stdlib | A.7 |
| `docker/init-ollama.sh` | 13 | Pull embedding + create model saat container naik | A.8 |
| `test_modules_13_16.py` | 67 | Uji pipeline ingest → search → response | A.3 |
| `test_inference_prompt.py` | 40 | Uji prompt & inferensi ke Ollama | A.4 |
| `tests/test_mode_guard.js` | 33 | Uji regex guard domain | A.5 |
| `knowledge-base/*.md` (5 file) | 91 | Sumber fakta RAG: presiden, KRS, cuti, rules, panduan | A.9 |
| `screens_personal.js` | 726 | 14 layar personal (S12–S25) | B.1 |
| `screens_collab.js` | 475 | 8 layar collab (S26–S33) | B.2 |

> **Catatan transparansi**: 6 file frontend tidak dimuat karena tidak dirujuk satu pun bagian modul (murni presentasi/CRUD): `styles.css`, `components_overlays.js`, `screens_system.js`, `screens_auth.js`, `admin.js`, `layout.js`. Alasan lengkapnya di Lampiran C.3 — dan cara menambahkannya hanya 1 baris di manifest.

---

## 🚉 BAGIAN 2 — ALUR HIDUP 1 PERTANYAAN: 7 STASIUN "GARIP-OF"

> Ini **tulang punggung seluruh materi**. Kalau hafal 7 stasiun ini, ±70% pertanyaan dosen bisa dijawab dengan menceritakan alur.

### 2.1 Mnemonic 🧠: **G-A-R-I-P-O-F**

| # | Stasiun | Fungsi | Lokasi (`app.js`) 📏 |
|---|---|---|---|
| **G** | **Guard** | Pre-guard regex: tolak topik terlarang saat mode App-Only | l.1608–1612 |
| **A** | **Ambil State** | Baca saldo, hutang, safe-to-spend dari `DuoState` | l.1584–1589 |
| **R** | **RAG fetch** | `POST /rag/query` → konteks knowledge base | l.1626–1659 |
| **I** | **Interceptor** | Jawaban deterministik hutang Dimas (tanpa AI!) | l.1614–1621 + 1661–1676 |
| **P** | **Prompt assembly** | Susun system prompt + riwayat multi-turn 4 pesan | l.1679–1745 |
| **O** | **Ollama infer** | `POST /api/chat` model `duoai-copilot`, temp 0.1 | l.1747–1792 |
| **F** | **Fallback** | Regex parser offline jika Ollama mati | l.1797–1971 |

**Batas fungsi**: `async generateAiResponse(userQuery)` mulai **baris 1579**, kurung tutup fungsi di **baris 1971**. Ketujuh stasiun hidup di dalam 393 baris itu — seluruh isinya bisa dibaca di Bagian 3.6.

### 2.2 Cerita 1 Pertanyaan (hafalkan narasi ini) 💡
> Pengguna mengetik *"Beli baso aci 25rb pake gopay"*.
> 1. **G**: Bukan topik terlarang → lolos.
> 2. **A**: JS membaca saldo GoPay, anggaran, dan hutang Dimas terkini dari LocalStorage.
> 3. **R**: Query dikirim ke RAG engine → OpenSearch balas 5 potongan dokumen paling mirip.
> 4. **I**: Bukan pertanyaan hutang → dilewati.
> 5. **P**: System prompt disusun: identitas DuoAI + data saldo user + konteks RAG + 4 pesan riwayat terakhir.
> 6. **O**: Ollama memproses → keluar blok JSON `{"action":"record_transaction",...}`.
> 7. **F**: (Jika Ollama mati) regex lokal menangkap `25rb` + `gopay` → transaksi tetap tercatat!

### 2.3 Peta Blok `generateAiResponse()` (baris 1579–1971)

| Baris | Blok | Yang terjadi |
|---|---|---|
| 1579–1589 | Kepala fungsi + ambil state | `q` lowercase, `lang`, saldo pribadi/collab, hutang, `safeDaily`, `spentBudget`, `daysLeft = 8` |
| 1591–1595 | Identitas & privasi | Siapa login (`Rina`/`Dimas`) → `partnerName` untuk aturan isolasi data |
| 1597–1600 | Endpoint | `duoai_endpoint` dari localStorage; default `''` = same-origin lewat nginx |
| 1602–1606 | Dua toggle | `duoai_app_only` (cakupan) + `duoai_engine_mode` (hybrid/model_only) |
| 1608–1612 | **G** Guard | Regex topik luar domain → tolak instan tanpa panggil AI |
| 1614–1621 | Deteksi intent hutang | Regex `isAskingDimasDebt` + `debtStatusPromptText` untuk prompt |
| 1623 | AbortController | `ctrl` untuk batas waktu chat 120 s |
| 1626–1659 | **R** RAG fetch | `POST /rag/query` `top_k:5`, timeout 15 s, filter ketat saat App-Only |
| 1661–1676 | **I** Interceptor | 3 bahasa (su/id/en) × 2 sudut pandang (Dimas/Rina) → jawaban angka mati |
| 1679–1727 | **P** Prompt | Dua template: App-Only (1681–1701) vs Full KB (1703–1726) |
| 1729–1745 | Multi-turn memory | `filter(...).slice(-4)` → `chatMessages` |
| 1747–1760 | **O** Panggil Ollama | `POST /api/chat`, `stream:false`, `temperature:0.1`, timeout 120 s |
| 1762–1792 | Parsing JSON action | Ekstrak blok berpagar `json`, `JSON.parse`, normalisasi nominal, `executeAiAction` |
| 1793–1795 | Catch | Gagal koneksi → diam, lanjut fallback |
| 1797–1971 | **F** Fallback | Regex intent (expense/collab/income), parse nominal, parse wallet, kategori |

### 2.4 Kartu Kilat 🔁
- **Q**: Apa itu GARIP-OF? → **A**: 7 tahap pipeline chat DuoAI: Guard, Ambil state, RAG, Interceptor, Prompt, Ollama, Fallback.
- **Q**: Tahap mana yang tidak butuh AI sama sekali? → **A**: Interceptor (jawab hutang Dimas) dan Fallback (regex offline).
- **Q**: Kalau Ollama mati, apakah app error? → **A**: Tidak — *graceful degradation*; regex fallback (stasiun F) menangani.
- **Q**: Satu fungsi apa yang memuat ketujuh stasiun? → **A**: `generateAiResponse()`, `app.js` baris 1579–1971.

---

## 🔬 BAGIAN 3 — BEDAH FILE: KODE LENGKAP + PENJELASAN

### 3.0 Cara Membaca Bagian Ini

Setiap sub-bab file memakai **template identik** agar mudah dihafal dan dicari:

| Bagian | Isi |
|---|---|
| **📌 Ringkasan** | Apa file ini, berapa baris, peran dalam arsitektur |
| **🗺️ Peta Baris** | Tabel: baris → blok → fungsi |
| **📄 Kode Lengkap** | **Seluruh isi file verbatim**, bernomor baris asli |
| **🔍 Bedah Baris** | Penjelasan baris-per-baris untuk blok penting |
| **🧠 Sorotan Hafalan** | 3–6 angka/fakta yang wajib nempel |

**Cara cepat mencari**: di PDF, gunakan `Ctrl+F` lalu ketik nama fungsi (mis. `build_index`). Karena nomor baris asli ikut tercetak, hasil pencarian langsung menunjukkan posisi di file asli.

---

### 3.1 `rag_engine.py` (327 baris) — Otak Retrieval

**📌 Ringkasan.** Ini **satu-satunya** komponen RAG yang berjalan sebagai server. Ditulis 100% memakai *standard library* Python (`hashlib`, `json`, `math`, `os`, `re`, `sys`, `time`, `http.server`, `urllib`) — **tanpa pip, tanpa numpy**. Ia punya 4 tanggung jawab:

1. **Chunking** — memecah knowledge base menjadi potongan ±800 karakter (`_split_md`, `_split_jsonl`).
2. **Embedding** — mengubah tiap chunk menjadi vektor 768-D lewat Ollama (`embed_texts`).
3. **Retrieval** — mencari 5 chunk paling mirip: OpenSearch k-NN bila aktif, jika tidak *in-memory cosine* (`query`).
4. **HTTP API** — melayani `GET /health` dan `POST /query` di port 8000 (`Handler`).

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–12 | Docstring | 3 perintah CLI: `--serve`, `--selftest`, `--rebuild` |
| 13–21 | Imports | 7 modul stdlib + `http.server` + `urllib` |
| 23–26 | Line buffering | `stdout.reconfigure` agar log langsung muncul di `docker logs` |
| 28–29 | Import internal | `VectorStore` & `ingest_documents` dari package `app/` |
| 31–42 | Konfigurasi | `OLLAMA_HOST`, `EMBED_MODEL`, `OPENSEARCH_*`, `TOP_K=5`, `MAX_CHUNK=800`, `BATCH=32`, `CACHE` |
| 44 | Vector store opsional | Dibuat **hanya jika** `OPENSEARCH_BASE_URL` di-set |
| 46–51 | State global | `_chunks`, `_vectors`, `_ready` |
| 54–82 | `_split_md` | Pecah per heading `#{1,3}` lalu bungkus per `MAX_CHUNK` |
| 85–104 | `_split_jsonl` | 1 baris JSONL → 1 chunk FAQ (Tanya/Jawab) |
| 107–114 | `_post` | Helper POST JSON ke Ollama |
| 117–139 | `embed_texts` | Batch 32 → `/api/embed`, fallback `/api/embeddings` per item |
| 142–148 | `_cos` | Cosine similarity manual (dot product / norma) |
| 151–210 | `build_index` | 3 sumber dokumen + sidik jari MD5 + cache |
| 213–248 | `query` | OpenSearch dulu, fallback in-memory top-k |
| 251–289 | `Handler` | `_send`, `do_OPTIONS`, `do_GET`, `do_POST`, `log_message` |
| 292–302 | `selftest` | 3 pertanyaan uji + assert sumber tidak kosong |
| 305–311 | `ingest_opensearch` | CLI `--ingest-opensearch` |
| 314–327 | `__main__` | 4 cabang argumen + retry 10 detik sampai Ollama siap |

**📄 Kode Lengkap `rag_engine.py`**

````python
   1 │ #!/usr/bin/env python3
   2 │ # -*- coding: utf-8 -*-
   3 │ """
   4 │ DuoAI RAG Engine — retrieval-augmented context untuk DuoAI Copilot.
   5 │ Embedding: nomic-embed-text via Ollama (/api/embed, fallback /api/embeddings).
   6 │ 100% stdlib Python (tanpa pip), sesuai prinsip zero-dependency DuoWallet.
   7 │ 
   8 │ Perintah:
   9 │   python3 rag_engine.py --serve      # bangun index lalu serve HTTP :8000
  10 │   python3 rag_engine.py --selftest   # uji retrieval (butuh Ollama + nomic-embed-text)
  11 │   python3 rag_engine.py --rebuild    # paksa bangun ulang index embedding
  12 │ """
  13 │ import hashlib
  14 │ import json
  15 │ import math
  16 │ import os
  17 │ import re
  18 │ import sys
  19 │ import time
  20 │ from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
  21 │ from urllib import request as urlreq
  22 │ 
  23 │ try:
  24 │     sys.stdout.reconfigure(line_buffering=True)
  25 │ except Exception:
  26 │     pass
  27 │ 
  28 │ from app.vector_store import VectorStore
  29 │ from app.ingest import ingest_documents
  30 │ 
  31 │ OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
  32 │ EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")
  33 │ # Module 12-16: OpenSearch VectorStore
  34 │ OPENSEARCH_BASE_URL = os.environ.get("OPENSEARCH_BASE_URL", "")
  35 │ OPENSEARCH_INDEX = os.environ.get("OPENSEARCH_INDEX", "nala-academic-docs")
  36 │ BASE_DIR = os.path.dirname(os.path.abspath(__file__))
  37 │ KB_DIR = os.environ.get("KB_DIR", BASE_DIR)
  38 │ # Module 15 & 16: dinaikkan ke 5 karena top-3 terlalu kecil (dokumen SOP kalah tipis dari kalimat pendek presiden)
  39 │ TOP_K = int(os.environ.get("RAG_TOP_K", "5"))
  40 │ MAX_CHUNK = 800
  41 │ BATCH = 32
  42 │ CACHE = os.path.join(BASE_DIR, ".rag_index_cache.json")
  43 │ 
  44 │ _vector_store = VectorStore(base_url=OPENSEARCH_BASE_URL) if OPENSEARCH_BASE_URL else None
  45 │ 
  46 │ _MD_DOCS = ["PANDUAN_PENGGUNA.md", "JOBDESK.md", "LAPORAN_STRATEGI_TRAINING_DUOAI.md"]
  47 │ _JSONL_DOCS = ["duoai_training_dataset.jsonl"]
  48 │ 
  49 │ _chunks = []
  50 │ _vectors = []
  51 │ _ready = False
  52 │ 
  53 │ 
  54 │ def _split_md(text, source):
  55 │     """Pecah markdown per heading (## dst), lalu per paragraf ~MAX_CHUNK karakter."""
  56 │     lines = text.splitlines()
  57 │     sections, title, buf = [], "pendahuluan", []
  58 │     for ln in lines:
  59 │         if re.match(r"^#{1,3} ", ln):
  60 │             if buf:
  61 │                 sections.append((title, "\n".join(buf)))
  62 │             title, buf = ln.lstrip("# ").strip(), [ln]
  63 │         else:
  64 │             buf.append(ln)
  65 │     if buf:
  66 │         sections.append((title, "\n".join(buf)))
  67 │ 
  68 │     out = []
  69 │     for sec_title, body in sections:
  70 │         paras, pbuf, size = [], [], 0
  71 │         for p in body.split("\n\n"):
  72 │             if size + len(p) > MAX_CHUNK and pbuf:
  73 │                 paras.append("\n\n".join(pbuf))
  74 │                 pbuf, size = [], 0
  75 │             pbuf.append(p)
  76 │             size += len(p)
  77 │         if pbuf:
  78 │             paras.append("\n\n".join(pbuf))
  79 │         for i, para in enumerate(paras):
  80 │             tag = f"{source} > {sec_title}" + (f" (bagian {i + 1})" if len(paras) > 1 else "")
  81 │             out.append({"text": f"[{tag}]\n{para}", "source": tag})
  82 │     return out
  83 │ 
  84 │ 
  85 │ def _split_jsonl(path, source):
  86 │     """Pecah dataset ChatML menjadi chunk FAQ Q/A."""
  87 │     out = []
  88 │     with open(path, encoding="utf-8") as f:
  89 │         for line in f:
  90 │             line = line.strip()
  91 │             if not line:
  92 │                 continue
  93 │             try:
  94 │                 rec = json.loads(line)
  95 │             except ValueError:
  96 │                 continue
  97 │             msgs = rec.get("messages", [])
  98 │             u = next((m.get("content", "") for m in msgs if m.get("role") == "user"), "")
  99 │             a = next((m.get("content", "") for m in msgs if m.get("role") == "assistant"), "")
 100 │             if u and a:
 101 │                 cat = rec.get("category", "umum")
 102 │                 text = f"[FAQ {cat}] Tanya: {u}\nJawab: {a}"[: MAX_CHUNK + 200]
 103 │                 out.append({"text": text, "source": f"{source}#{cat}"})
 104 │     return out
 105 │ 
 106 │ 
 107 │ def _post(path, payload, timeout=120):
 108 │     req = urlreq.Request(
 109 │         OLLAMA_HOST.rstrip("/") + path,
 110 │         data=json.dumps(payload).encode("utf-8"),
 111 │         headers={"Content-Type": "application/json"},
 112 │     )
 113 │     with urlreq.urlopen(req, timeout=timeout) as r:
 114 │         return json.loads(r.read().decode("utf-8"))
 115 │ 
 116 │ 
 117 │ def embed_texts(texts):
 118 │     """Embed daftar teks via /api/embed (batch), fallback per-item /api/embeddings."""
 119 │     embs = []
 120 │     for i in range(0, len(texts), BATCH):
 121 │         part = texts[i : i + BATCH]
 122 │         got = None
 123 │         try:
 124 │             res = _post("/api/embed", {"model": EMBED_MODEL, "input": part})
 125 │             e = res.get("embeddings")
 126 │             if e and len(e) == len(part):
 127 │                 got = e
 128 │         except Exception:
 129 │             got = None
 130 │         if got is None:
 131 │             got = []
 132 │             for t in part:
 133 │                 try:
 134 │                     res = _post("/api/embeddings", {"model": EMBED_MODEL, "prompt": t[:2000]})
 135 │                     got.append(res.get("embedding") or [])
 136 │                 except Exception:
 137 │                     got.append([])
 138 │         embs.extend(got)
 139 │     return embs
 140 │ 
 141 │ 
 142 │ def _cos(a, b):
 143 │     if not a or not b or len(a) != len(b):
 144 │         return 0.0
 145 │     dot = sum(x * y for x, y in zip(a, b))
 146 │     na = math.sqrt(sum(x * x for x in a))
 147 │     nb = math.sqrt(sum(y * y for y in b))
 148 │     return dot / (na * nb) if na and nb else 0.0
 149 │ 
 150 │ 
 151 │ def build_index(force=False):
 152 │     """Bangun (atau muat dari cache) index vektor seluruh knowledge base."""
 153 │     global _chunks, _vectors, _ready
 154 │     chunks = []
 155 │     # 1. Dokumen JSONL
 156 │     for name in _JSONL_DOCS:
 157 │         for folder in [KB_DIR, BASE_DIR]:
 158 │             p = os.path.join(folder, name)
 159 │             if os.path.exists(p):
 160 │                 chunks += _split_jsonl(p, name)
 161 │                 break
 162 │     # 2. Dokumen akademik di knowledge-base/ (Module 10-16: presiden-indonesia, sop-cuti, sop-krs)
 163 │     kb_folder = os.path.join(BASE_DIR, "knowledge-base") if os.path.isdir(os.path.join(BASE_DIR, "knowledge-base")) else KB_DIR
 164 │     if os.path.isdir(kb_folder):
 165 │         for fname in sorted(os.listdir(kb_folder)):
 166 │             if fname.endswith(".md"):
 167 │                 fp = os.path.join(kb_folder, fname)
 168 │                 with open(fp, encoding="utf-8") as f:
 169 │                     chunks += _split_md(f.read(), fname)
 170 │     # 3. Fallback dokumen panduan DuoAI jika knowledge-base tidak ditemukan
 171 │     if not chunks:
 172 │         for name in _MD_DOCS:
 173 │             for folder in [KB_DIR, BASE_DIR, os.path.join(BASE_DIR, "doc")]:
 174 │                 p = os.path.join(folder, name)
 175 │                 if os.path.exists(p):
 176 │                     with open(p, encoding="utf-8") as f:
 177 │                         chunks += _split_md(f.read(), name)
 178 │                     break
 179 │ 
 180 │     if not chunks:
 181 │         print("[rag] PERINGATAN: tidak ada dokumen knowledge base ditemukan")
 182 │         return False
 183 │ 
 184 │     # Sidik jari isi KB: dokumen bisa di-edit (bind mount) tanpa jumlah chunk berubah.
 185 │     sig = hashlib.md5("\x00".join(ch["text"] for ch in chunks).encode("utf-8")).hexdigest()
 186 │ 
 187 │     if not force and os.path.exists(CACHE):
 188 │         try:
 189 │             with open(CACHE, encoding="utf-8") as f:
 190 │                 c = json.load(f)
 191 │             if c.get("model") == EMBED_MODEL and c.get("sig") == sig:
 192 │                 _chunks, _vectors, _ready = c["chunks"], c["vectors"], True
 193 │                 print(f"[rag] index dimuat dari cache: {len(_chunks)} chunk")
 194 │                 return True
 195 │         except Exception:
 196 │             pass
 197 │ 
 198 │     t0 = time.time()
 199 │     _chunks = chunks
 200 │     _vectors = embed_texts([c["text"] for c in chunks])
 201 │     ok = all(len(v) > 0 for v in _vectors)
 202 │     _ready = ok
 203 │     if ok:
 204 │         try:
 205 │             with open(CACHE, "w", encoding="utf-8") as f:
 206 │                 json.dump({"model": EMBED_MODEL, "sig": sig, "chunks": _chunks, "vectors": _vectors}, f)
 207 │         except Exception:
 208 │             pass
 209 │     print(f"[rag] index dibangun: {len(_chunks)} chunk dalam {time.time() - t0:.1f}s (ready={ok})")
 210 │     return ok
 211 │ 
 212 │ 
 213 │ def query(q, top_k=TOP_K):
 214 │     """Retrieve top-k chunk paling relevan untuk pertanyaan q via OpenSearch k-NN (fallback: in-memory)."""
 215 │     qv = embed_texts([q])[0]
 216 │ 
 217 │     # Module 16: coba retrieval lewat OpenSearch VectorStore jika tersedia
 218 │     if _vector_store:
 219 │         try:
 220 │             hits = _vector_store.search(OPENSEARCH_INDEX, qv, k=top_k)
 221 │             if hits:
 222 │                 parts, sources = [], []
 223 │                 for h in hits:
 224 │                     src = h.get("_source", {})
 225 │                     text = src.get("text", "")
 226 │                     meta = src.get("metadata", {})
 227 │                     source_name = meta.get("source", h.get("_id", "opensearch"))
 228 │                     score = h.get("_score", 0.0)
 229 │                     if text:
 230 │                         parts.append(text)
 231 │                         sources.append({"source": source_name, "score": round(score, 4)})
 232 │                 if parts:
 233 │                     return {"context": "\n\n---\n\n".join(parts), "sources": sources, "engine": "opensearch"}
 234 │         except Exception as e:
 235 │             # OpenSearch tidak aktif / belum ter-index, lanjut fallback in-memory
 236 │             pass
 237 │ 
 238 │     if not _ready:
 239 │         return {"context": "", "sources": []}
 240 │ 
 241 │     scored = sorted(((_cos(qv, v), i) for i, v in enumerate(_vectors)), reverse=True)
 242 │     parts, sources = [], []
 243 │     for score, i in scored[: max(1, min(top_k, 8))]:
 244 │         if score <= 0.0:
 245 │             continue
 246 │         parts.append(_chunks[i]["text"])
 247 │         sources.append({"source": _chunks[i]["source"], "score": round(score, 4)})
 248 │     return {"context": "\n\n---\n\n".join(parts), "sources": sources, "engine": "in-memory"}
 249 │ 
 250 │ 
 251 │ class Handler(BaseHTTPRequestHandler):
 252 │     def _send(self, code, obj):
 253 │         body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
 254 │         self.send_response(code)
 255 │         self.send_header("Content-Type", "application/json; charset=utf-8")
 256 │         self.send_header("Content-Length", str(len(body)))
 257 │         self.send_header("Access-Control-Allow-Origin", "*")
 258 │         self.send_header("Access-Control-Allow-Headers", "Content-Type")
 259 │         self.end_headers()
 260 │         self.wfile.write(body)
 261 │ 
 262 │     def do_OPTIONS(self):
 263 │         self._send(204, {})
 264 │ 
 265 │     def do_GET(self):
 266 │         if self.path in ("/", "/health"):
 267 │             self._send(200, {"status": "ok", "ready": _ready, "chunks": len(_chunks), "embed_model": EMBED_MODEL})
 268 │         else:
 269 │             self._send(404, {"error": "not found"})
 270 │ 
 271 │     def do_POST(self):
 272 │         if self.path != "/query":
 273 │             self._send(404, {"error": "not found"})
 274 │             return
 275 │         try:
 276 │             n = int(self.headers.get("Content-Length", 0) or 0)
 277 │             payload = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
 278 │         except Exception:
 279 │             self._send(400, {"error": "bad json"})
 280 │             return
 281 │         q = (payload.get("query") or "").strip()
 282 │         k = int(payload.get("top_k") or TOP_K)
 283 │         if not q:
 284 │             self._send(400, {"error": "query kosong"})
 285 │             return
 286 │         self._send(200, query(q, k))
 287 │ 
 288 │     def log_message(self, fmt, *args):
 289 │         print("[rag-http]", fmt % args)
 290 │ 
 291 │ 
 292 │ def selftest():
 293 │     assert build_index(force=False), "index gagal dibangun (Ollama/nomic-embed-text siap?)"
 294 │     for q in [
 295 │         "Bagaimana cara melunasi utang Dimas lewat Settle Up?",
 296 │         "Apa itu Safe-to-Spend dan bagaimana dihitung?",
 297 │         "Bagaimana mencatat pengeluaran lewat DuoAI?",
 298 │     ]:
 299 │         r = query(q, 2)
 300 │         assert r["sources"], f"retrieval kosong untuk: {q}"
 301 │         print(f"Q: {q}\n  Top-1: {r['sources'][0]}")
 302 │     print("SELFTEST OK")
 303 │ 
 304 │ 
 305 │ def ingest_opensearch():
 306 │     url = OPENSEARCH_BASE_URL or "http://localhost:9200"
 307 │     vs = VectorStore(base_url=url)
 308 │     kb = os.path.join(BASE_DIR, "knowledge-base") if os.path.isdir(os.path.join(BASE_DIR, "knowledge-base")) else BASE_DIR
 309 │     print(f"[rag] Memulai ingest dokumen dari '{kb}' ke OpenSearch '{OPENSEARCH_INDEX}' ({url}) ...")
 310 │     count = ingest_documents(kb, vs, OPENSEARCH_INDEX, OLLAMA_HOST)
 311 │     print(f"[rag] Ingest selesai: {count} dokumen ter-index ke '{OPENSEARCH_INDEX}'.")
 312 │ 
 313 │ 
 314 │ if __name__ == "__main__":
 315 │     if "--selftest" in sys.argv:
 316 │         selftest()
 317 │     elif "--rebuild" in sys.argv:
 318 │         build_index(force=True)
 319 │     elif "--ingest-opensearch" in sys.argv:
 320 │         ingest_opensearch()
 321 │     else:
 322 │         while not build_index():
 323 │             print("[rag] Ollama belum siap, mencoba lagi dalam 10 detik ...")
 324 │             time.sleep(10)
 325 │         port = int(os.environ.get("RAG_PORT", "8000"))
 326 │         print(f"[rag] layanan RAG berjalan di port {port} (model embed: {EMBED_MODEL})")
 327 │         ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 31–32 | `OLLAMA_HOST`, `EMBED_MODEL` | Semua alamat lewat env → **12-factor app**, tidak ada hardcode |
| 39 | `TOP_K = int(os.environ.get("RAG_TOP_K", "5"))` | Default 5 (bukan 3) karena komentar baris 38: dokumen SOP kalah tipis dari kalimat pendek presiden |
| 40 | `MAX_CHUNK = 800` | Ukuran aman: cukup konteks, tidak melebihi jendela model |
| 44 | `_vector_store = VectorStore(...) if OPENSEARCH_BASE_URL else None` | **Graceful degradation**: tanpa OpenSearch tetap jalan (in-memory) |
| 59 | `re.match(r"^#{1,3} ", ln)` | Hanya heading H1–H3 → H4+ dianggap isi (sub-poin tidak memecah chunk) |
| 72 | `if size + len(p) > MAX_CHUNK and pbuf:` | Bungkus paragraf sampai mendekati 800 karakter, jangan potong di tengah paragraf |
| 81 | `f"[{tag}]\n{para}"` | Tag sumber **disisipkan ke teks yang di-embed** → vektor ikut membawa nama dokumen |
| 102 | `[: MAX_CHUNK + 200]` | Jawaban FAQ boleh sedikit lebih panjang dari chunk biasa |
| 120–121 | `range(0, len(texts), BATCH)` | Batching 32 agar tidak timeout saat 200+ chunk |
| 124 vs 134 | `/api/embed` vs `/api/embeddings` | Endpoint baru (batch) lebih cepat; yang lama tetap didukung untuk Ollama versi lama |
| 143 | `len(a) != len(b)` → 0.0 | Dimensi beda = tidak bisa dibandingkan (jangan crash) |
| 185 | `hashlib.md5(...)` | **Sidik jari isi** — KB bisa diedit tanpa mengubah jumlah chunk; cache harus tahu |
| 191 | `c.get("model") == EMBED_MODEL and c.get("sig") == sig` | Cache hanya valid jika model **dan** isi sama |
| 243 | `max(1, min(top_k, 8))` | Batas atas 8 → mencegah permintaan `top_k: 1000` dari klien |
| 266–267 | `GET /` & `/health` | Health check untuk Docker: `ready`, `chunks`, `embed_model` |
| 272 | `if self.path != "/query"` | Rute internal `/query`; dari luar tampak `/rag/query` karena nginx membuang prefiks `/rag` (lihat 3.5b baris 40) |
| 322–324 | `while not build_index(): sleep(10)` | Container **menunggu** Ollama siap, tidak crash saat *cold start* |

**🧠 Sorotan Hafalan**

- 🧠 **327 baris, 0 dependency eksternal** — hanya stdlib.
- 🧠 **`TOP_K=5`, `MAX_CHUNK=800`, `BATCH=32`** — tiga angka ini paling sering ditanya.
- 🧠 **Dua lapis retrieval**: OpenSearch k-NN (jika `OPENSEARCH_BASE_URL` ada) → fallback cosine in-memory.
- 🧠 **Cache invalid** jika `model` berubah **atau** `sig` (MD5 isi KB) berubah.
- 🧠 **Rute**: internal `/query`, eksternal `/rag/query` (nginx `proxy_pass ...:8000/`).

---

### 3.2 `app/embeddings.py` (33 baris) — 1 Teks → 768 Angka

**📌 Ringkasan.** Fungsi tunggal `embed_text()` mengubah **satu** string menjadi vektor float. Dipakai `app/ingest.py` (saat index dokumen ke OpenSearch). Perhatikan: `rag_engine.py` **tidak** memakai file ini — ia punya `embed_texts()` sendiri yang *batch* + memakai `_post`. Jadi ada dua jalur embedding yang sengaja dipisah: jalur server RAG (batch, cepat) dan jalur library `app/` (per-dokumen, sederhana).

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–2 | Header | Komentar identitas file |
| 3–5 | Imports | `json`, `urllib.error`, `urllib.request` (stdlib) |
| 8 | Signature | `embed_text(text, base_url="http://localhost:11434", model="nomic-embed-text") -> list` |
| 9–10 | Docstring + normalisasi | Buang `/` di akhir `base_url` |
| 11–21 | Jalur baru | `POST /api/embed` dengan `{"input": text}` → `data["embeddings"][0]` |
| 22–23 | Gagal senyap | `except Exception: pass` → lanjut ke fallback |
| 25–33 | Jalur lama | `POST /api/embeddings` dengan `{"prompt": text}` → `data["embedding"]` |

**📄 Kode Lengkap `app/embeddings.py`**

````python
   1 │ # app/embeddings.py
   2 │ # Helper untuk generate embedding nomic-embed-text via Ollama (/api/embed atau /api/embeddings)
   3 │ import json
   4 │ import urllib.error
   5 │ import urllib.request
   6 │ 
   7 │ 
   8 │ def embed_text(text: str, base_url: str = "http://localhost:11434", model: str = "nomic-embed-text") -> list:
   9 │     """Generate 768-dimensi embedding untuk satu teks via Ollama."""
  10 │     base_url = base_url.rstrip("/")
  11 │     # Coba endpoint baru /api/embed (Ollama >= 0.1.26)
  12 │     req = urllib.request.Request(
  13 │         f"{base_url}/api/embed",
  14 │         data=json.dumps({"model": model, "input": text}).encode("utf-8"),
  15 │         headers={"Content-Type": "application/json"},
  16 │     )
  17 │     try:
  18 │         with urllib.request.urlopen(req, timeout=60) as resp:
  19 │             data = json.loads(resp.read().decode("utf-8"))
  20 │             if "embeddings" in data and data["embeddings"]:
  21 │                 return data["embeddings"][0]
  22 │     except Exception:
  23 │         pass
  24 │ 
  25 │     # Fallback endpoint lama /api/embeddings
  26 │     req_legacy = urllib.request.Request(
  27 │         f"{base_url}/api/embeddings",
  28 │         data=json.dumps({"model": model, "prompt": text}).encode("utf-8"),
  29 │         headers={"Content-Type": "application/json"},
  30 │     )
  31 │     with urllib.request.urlopen(req_legacy, timeout=60) as resp:
  32 │         data = json.loads(resp.read().decode("utf-8"))
  33 │         return data.get("embedding", [])
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 8 | `model: str = "nomic-embed-text"` | **Wajib** model yang sama saat index & saat query; kalau beda, vektor tidak sebanding |
| 9 | `"768-dimensi"` | `nomic-embed-text` = 768-D → `VectorStore(dimension=768)` harus cocok (3.3 baris 72) |
| 14 | `{"model": model, "input": text}` | Format `/api/embed` (baru): `input` boleh string **atau** list |
| 20 | `if "embeddings" in data and data["embeddings"]` | Cek dua kali: kunci ada **dan** isinya tidak kosong |
| 21 | `return data["embeddings"][0]` | Karena `input` berupa string tunggal, hasilnya list berisi 1 vektor → ambil `[0]` |
| 28 | `{"model": model, "prompt": text}` | Format `/api/embeddings` (lama) memakai kunci `prompt` |
| 31 | `with urllib.request.urlopen(..., timeout=60)` | Timeout 60 s: model lokal bisa lambat saat pertama dimuat |
| 33 | `data.get("embedding", [])` | `.get` → tidak crash kalau kunci hilang; mengembalikan list kosong |

**🧠 Sorotan Hafalan**

- 🧠 **2 endpoint**: `/api/embed` (baru, batch) vs `/api/embeddings` (lama, `prompt`).
- 🧠 **Dimensi 768** — harus konsisten dengan mapping OpenSearch.
- 🧠 Fungsi ini **tidak** memotong teks → hanya untuk dokumen pendek; server RAG memakai chunker.

---

### 3.3 `app/vector_store.py` (136 baris) — Jembatan ke OpenSearch

**📌 Ringkasan.** Kelas `VectorStore` membungkus 3 operasi OpenSearch yang dibutuhkan RAG: **buat index** (`ensure_index`), **simpan dokumen** (`index_document`), dan **cari k-NN** (`search`). Keunikannya: file ini **tidak wajib** memakai `httpx` — ada *shim* `_StdlibClient` agar tetap jalan dengan `urllib` saja (zero-dependency).

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–2 | Header | "Module 13 — Class VectorStore untuk OpenSearch k-NN" |
| 3–7 | Imports | `json`, `os`, `urllib.error`, `urllib.parse`, `urllib.request` |
| 9–12 | Import opsional | `httpx` → `None` jika tidak terpasang |
| 15–27 | `_StdlibResponse` | Meniru objek respons httpx: `status_code`, `raise_for_status`, `json()` |
| 30–62 | `_StdlibClient` | Context manager + `head`/`put`/`post` di atas `urllib` |
| 65–68 | `_get_client()` | Pilih `httpx.Client()` bila ada, jika tidak `_StdlibClient()` |
| 71–74 | `VectorStore.__init__` | `base_url` (tanpa `/` di akhir) + `dimension=768` |
| 76–103 | `ensure_index` | `HEAD` index → jika bukan 200, `PUT` dengan mapping k-NN |
| 105–120 | `index_document` | `PUT /{index}/_doc/{id}?refresh=true` |
| 122–136 | `search` | `POST /{index}/_search` dengan kueri `knn` |

**📄 Kode Lengkap `app/vector_store.py`**

````python
   1 │ # app/vector_store.py
   2 │ # Module 13 — Class VectorStore untuk OpenSearch k-NN
   3 │ import json
   4 │ import os
   5 │ import urllib.error
   6 │ import urllib.parse
   7 │ import urllib.request
   8 │ 
   9 │ try:
  10 │     import httpx
  11 │ except ImportError:
  12 │     httpx = None
  13 │ 
  14 │ 
  15 │ class _StdlibResponse:
  16 │     """Fallback response object matching httpx interface when httpx is not installed."""
  17 │     def __init__(self, status_code: int, body: bytes):
  18 │         self.status_code = status_code
  19 │         self._body = body
  20 │ 
  21 │     def raise_for_status(self):
  22 │         if self.status_code >= 400:
  23 │             err_msg = self._body.decode("utf-8", errors="replace")
  24 │             raise RuntimeError(f"HTTP error {self.status_code}: {err_msg}")
  25 │ 
  26 │     def json(self):
  27 │         return json.loads(self._body.decode("utf-8"))
  28 │ 
  29 │ 
  30 │ class _StdlibClient:
  31 │     """Fallback HTTP client using Python stdlib urllib."""
  32 │     def __enter__(self):
  33 │         return self
  34 │ 
  35 │     def __exit__(self, exc_type, exc_val, exc_tb):
  36 │         pass
  37 │ 
  38 │     def _request(self, method: str, url: str, params: dict = None, json_data: dict = None, timeout: float = 30.0):
  39 │         if params:
  40 │             qs = urllib.parse.urlencode(params)
  41 │             url = f"{url}?{qs}" if "?" not in url else f"{url}&{qs}"
  42 │         data = None
  43 │         headers = {}
  44 │         if json_data is not None:
  45 │             data = json.dumps(json_data).encode("utf-8")
  46 │             headers["Content-Type"] = "application/json"
  47 │ 
  48 │         req = urllib.request.Request(url, data=data, headers=headers, method=method)
  49 │         try:
  50 │             with urllib.request.urlopen(req, timeout=timeout) as resp:
  51 │                 return _StdlibResponse(resp.getcode(), resp.read())
  52 │         except urllib.error.HTTPError as e:
  53 │             return _StdlibResponse(e.code, e.read())
  54 │ 
  55 │     def head(self, url: str, timeout: float = 30.0):
  56 │         return self._request("HEAD", url, timeout=timeout)
  57 │ 
  58 │     def put(self, url: str, params: dict = None, json: dict = None, timeout: float = 30.0):
  59 │         return self._request("PUT", url, params=params, json_data=json, timeout=timeout)
  60 │ 
  61 │     def post(self, url: str, params: dict = None, json: dict = None, timeout: float = 30.0):
  62 │         return self._request("POST", url, params=params, json_data=json, timeout=timeout)
  63 │ 
  64 │ 
  65 │ def _get_client():
  66 │     if httpx is not None:
  67 │         return httpx.Client()
  68 │     return _StdlibClient()
  69 │ 
  70 │ 
  71 │ class VectorStore:
  72 │     def __init__(self, base_url: str, dimension: int = 768):
  73 │         self.base_url = base_url.rstrip("/")
  74 │         self.dimension = dimension
  75 │ 
  76 │     def ensure_index(self, index_name: str) -> None:
  77 │         with _get_client() as client:
  78 │             existing = client.head(f"{self.base_url}/{index_name}", timeout=30.0)
  79 │             if existing.status_code == 200:
  80 │                 return
  81 │             response = client.put(
  82 │                 f"{self.base_url}/{index_name}",
  83 │                 json={
  84 │                     "settings": {"index": {"knn": True}},
  85 │                     "mappings": {
  86 │                         "properties": {
  87 │                             "text": {"type": "text"},
  88 │                             "embedding": {
  89 │                                 "type": "knn_vector",
  90 │                                 "dimension": self.dimension,
  91 │                                 "method": {
  92 │                                     "engine": "nmslib",
  93 │                                     "space_type": "cosinesimil",
  94 │                                     "name": "hnsw",
  95 │                                 },
  96 │                             },
  97 │                             "metadata": {"type": "object"},
  98 │                         }
  99 │                     },
 100 │                 },
 101 │                 timeout=30.0,
 102 │             )
 103 │             response.raise_for_status()
 104 │ 
 105 │     def index_document(
 106 │         self,
 107 │         index_name: str,
 108 │         doc_id: str,
 109 │         text: str,
 110 │         embedding: list,
 111 │         metadata: dict,
 112 │     ) -> None:
 113 │         with _get_client() as client:
 114 │             response = client.put(
 115 │                 f"{self.base_url}/{index_name}/_doc/{doc_id}",
 116 │                 params={"refresh": "true"},
 117 │                 json={"text": text, "embedding": embedding, "metadata": metadata},
 118 │                 timeout=30.0,
 119 │             )
 120 │             response.raise_for_status()
 121 │ 
 122 │     def search(
 123 │         self, index_name: str, query_embedding: list, k: int = 5
 124 │     ) -> list:
 125 │         with _get_client() as client:
 126 │             response = client.post(
 127 │                 f"{self.base_url}/{index_name}/_search",
 128 │                 json={
 129 │                     "size": k,
 130 │                     "query": {"knn": {"embedding": {"vector": query_embedding, "k": k}}},
 131 │                 },
 132 │                 timeout=30.0,
 133 │             )
 134 │             response.raise_for_status()
 135 │             data = response.json()
 136 │             return data.get("hits", {}).get("hits", [])
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 9–12 | `try: import httpx / except ImportError: httpx = None` | **Opsional**: kalau ada httpx dipakai (connection pool), kalau tidak tetap hidup |
| 15–27 | `_StdlibResponse` | *Adapter pattern*: objek buatan sendiri agar kode pemanggil tidak peduli library |
| 21–24 | `raise_for_status()` | Meniru API httpx → error HTTP jadi `RuntimeError` yang jelas |
| 38 | `_request(method, url, params, json_data, timeout)` | Satu pintu untuk semua method HTTP |
| 40–41 | `urlencode` + `?`/`&` | Menyusun query string dengan benar (`refresh=true`) |
| 52–53 | `except urllib.error.HTTPError` | `urllib` melempar exception untuk 4xx/5xx → diubah jadi respons normal |
| 72 | `dimension: int = 768` | **Harus** sama dengan dimensi `nomic-embed-text` |
| 78 | `client.head(...)` | Cek keberadaan index tanpa menarik isinya (murah) |
| 79–80 | `if existing.status_code == 200: return` | **Idempoten** — aman dipanggil berulang |
| 84 | `"settings": {"index": {"knn": True}}` | Wajib di OpenSearch: aktifkan k-NN di level index |
| 89–95 | `knn_vector` + `nmslib` + `cosinesimil` + `hnsw` | 🧠 Empat kata kunci mapping yang sering ditanya dosen |
| 92 | `"engine": "nmslib"` | Library ANN yang dipakai OpenSearch (alternatif: `lucene`, `faiss`) |
| 93 | `"space_type": "cosinesimil"` | Metrik cosine — sejalan dengan `_cos()` di `rag_engine.py` |
| 94 | `"name": "hnsw"` | Algoritma graph ANN (*Hierarchical Navigable Small World*) |
| 116 | `params={"refresh": "true"}` | Paksa index *refresh* segera → dokumen langsung bisa dicari (penting untuk demo) |
| 130 | `{"query": {"knn": {"embedding": {"vector": ..., "k": k}}}}` | Bentuk kueri k-NN OpenSearch |
| 136 | `data.get("hits", {}).get("hits", [])` | Ambil daftar hit dengan aman (tanpa `KeyError`) |

**🧠 Sorotan Hafalan**

- 🧠 **3 method publik**: `ensure_index`, `index_document`, `search`.
- 🧠 Mapping: `knn_vector`, `dimension 768`, `nmslib`, `cosinesimil`, `hnsw`.
- 🧠 **Dua klien**: `httpx` (jika ada) / `_StdlibClient` (fallback stdlib).
- 🧠 `refresh=true` saat index → hasil pencarian langsung terlihat.

---

### 3.4 `app/ingest.py` (55 baris) — Pipa Ingestion

**📌 Ringkasan.** Mengambil **semua file** di sebuah folder knowledge base, mengekstrak teksnya, meng-embed, lalu menyimpannya ke OpenSearch. Dipanggil dari CLI `rag_engine.py --ingest-opensearch` (baris 305–311).

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–2 | Header | "Module 14 — Simpan Dokumen ke OpenSearch" |
| 3–8 | Import PDF opsional | `pypdf.PdfReader` → `None` jika tidak terpasang |
| 10–11 | Import internal | `embed_text`, `VectorStore` |
| 14–22 | `extract_text` | `.pdf` → per halaman; selain itu dibaca sebagai teks UTF-8 |
| 25–30 | Signature | `ingest_documents(kb_path, vector_store, index_name, ollama_base_url) -> int` |
| 32 | Siapkan index | `ensure_index` (idempoten) |
| 34–35 | Guard folder | Folder tidak ada → `0` (bukan error) |
| 37–40 | Iterasi | `sorted(os.listdir)` + lewati folder & file tersembunyi |
| 41–43 | Ekstraksi | Teks kosong → lewati |
| 44–46 | Embedding | Gagal embed → lewati (jangan simpan vektor kosong) |
| 47–53 | Index dokumen | `doc_id = filename`, metadata `{"source": filename}` |
| 54–55 | Hitung & return | Jumlah dokumen berhasil |

**📄 Kode Lengkap `app/ingest.py`**

````python
   1 │ # app/ingest.py
   2 │ # Module 14 — Simpan Dokumen ke OpenSearch
   3 │ import os
   4 │ 
   5 │ try:
   6 │     from pypdf import PdfReader
   7 │ except ImportError:
   8 │     PdfReader = None
   9 │ 
  10 │ from app.embeddings import embed_text
  11 │ from app.vector_store import VectorStore
  12 │ 
  13 │ 
  14 │ def extract_text(file_path: str) -> str:
  15 │     """Ekstraksi teks dari file .pdf atau teks biasa (.md, .txt)."""
  16 │     if file_path.endswith(".pdf"):
  17 │         if PdfReader is not None:
  18 │             reader = PdfReader(file_path)
  19 │             return "\n".join(page.extract_text() or "" for page in reader.pages)
  20 │         return ""
  21 │     with open(file_path, "r", encoding="utf-8", errors="replace") as f:
  22 │         return f.read()
  23 │ 
  24 │ 
  25 │ def ingest_documents(
  26 │     knowledge_base_path: str,
  27 │     vector_store: VectorStore,
  28 │     index_name: str,
  29 │     ollama_base_url: str,
  30 │ ) -> int:
  31 │     """Index seluruh file di knowledge_base_path ke OpenSearch via VectorStore."""
  32 │     vector_store.ensure_index(index_name)
  33 │     count = 0
  34 │     if not os.path.exists(knowledge_base_path):
  35 │         return 0
  36 │ 
  37 │     for filename in sorted(os.listdir(knowledge_base_path)):
  38 │         file_path = os.path.join(knowledge_base_path, filename)
  39 │         if not os.path.isfile(file_path) or filename.startswith("."):
  40 │             continue
  41 │         text = extract_text(file_path)
  42 │         if not text.strip():
  43 │             continue
  44 │         embedding = embed_text(text, base_url=ollama_base_url)
  45 │         if not embedding:
  46 │             continue
  47 │         vector_store.index_document(
  48 │             index_name,
  49 │             doc_id=filename,
  50 │             text=text,
  51 │             embedding=embedding,
  52 │             metadata={"source": filename},
  53 │         )
  54 │         count += 1
  55 │     return count
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 5–8 | `try: from pypdf import PdfReader` | PDF **opsional**; tanpa pypdf, `.pdf` menghasilkan teks kosong tapi program tidak crash |
| 19 | `"".join(page.extract_text() or "")` | `or ""` karena `extract_text()` bisa `None` untuk halaman hasil scan |
| 21 | `errors="replace"` | File non-UTF8 tetap terbaca (karakter rusak diganti), tidak melempar exception |
| 32 | `vector_store.ensure_index(index_name)` | Index dibuat sekali di awal, bukan per dokumen |
| 39 | `filename.startswith(".")` | Lewati `.DS_Store`, `.gitkeep`, dll. |
| 44 | `embed_text(text, base_url=ollama_base_url)` | ⚠️ Seluruh isi file di-embed **sekaligus** (bukan per chunk) |
| 49 | `doc_id=filename` | ID = nama file → re-ingest **menimpa** dokumen lama (idempoten, tidak duplikat) |
| 52 | `metadata={"source": filename}` | Nama sumber inilah yang muncul di `sources` jawaban RAG |

⚠️ **Jebakan dosen**: *"Kalau dokumen 50 halaman, embedding-nya satu vektor untuk 50 halaman?"*
✅ **Jawab jujur**: **Ya, di jalur ini** — `ingest_documents` meng-embed seluruh file sebagai satu vektor, sehingga cocok untuk file KB yang ringkas. Jalur server (`rag_engine.py`) justru memakai `_split_md`/`_split_jsonl` untuk memecah per heading ±800 karakter sebelum di-embed — itulah yang dipakai untuk retrieval in-memory/cache. **Rekomendasi pengembangan**: pakai chunker yang sama di `ingest.py` agar retrieval OpenSearch setara.

**🧠 Sorotan Hafalan**

- 🧠 **`extract_text`**: `.pdf` → `pypdf`; lainnya → `open(..., encoding="utf-8")`.
- 🧠 **3 kondisi lewati**: bukan file/tersembunyi, teks kosong, embedding kosong.
- 🧠 **`doc_id = filename`** → re-ingest aman (overwrite, bukan duplikat).
- 🧠 Dipanggil lewat `python3 rag_engine.py --ingest-opensearch`.

---

### 3.5a `docker-compose.yml` (101 baris) — Orkestrasi 5 Container

**📌 Ringkasan.** Satu file yang menyalakan seluruh sistem: `web` (nginx), `ollama` (LLM+embedding), `rag` (retriever), plus `opensearch` + `opensearch-dashboards` yang **opsional** lewat *profile*. Tidak ada baris `version:` karena Compose V2 sudah menganggapnya usang.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–9 | Komentar header | Cara jalan (`docker compose up --build`), URL, cara aktifkan profile |
| 10 | `services:` | Awal definisi service |
| 11–27 | `ollama` | Image resmi, 3 volume, `entrypoint` kustom, healthcheck, port di-comment |
| 29–56 | `rag` | Build lokal, 9 env, 8 bind-mount, `depends_on: ollama` |
| 58–68 | `web` | `nginx:alpine`, mount situs + `nginx.conf`, `8080:80` |
| 70–85 | `opensearch` | `profiles: [opensearch]`, single-node, security off, heap 512m |
| 87–97 | `opensearch-dashboards` | `profiles: [opensearch]`, `5601:5601` |
| 99–101 | `volumes:` | `ollama_models`, `opensearch_data` (named volume) |

**📄 Kode Lengkap `docker-compose.yml`**

````yaml
   1 │ # =============================================================
   2 │ # DuoWallet + DuoAI — Paket Deployment Docker (Instruksi Dosen)
   3 │ # Arsitektur: web (nginx, situs statis + proxy) -> ollama (LLM
   4 │ # duoai-copilot + embedding nomic-embed-text) + rag (retriever)
   5 │ # Jalankan:  docker compose up --build
   6 │ # Buka:      http://localhost:8080
   7 │ # Opsional (Pertemuan 6 / Module 12 — vector store):
   8 │ #   docker compose --profile opensearch up -d
   9 │ # =============================================================
  10 │ services:
  11 │   ollama:
  12 │     image: ollama/ollama:latest
  13 │     container_name: duoai-ollama
  14 │     volumes:
  15 │       - ollama_models:/root/.ollama
  16 │       - ./doc/Modelfile:/Modelfile.duoai:ro
  17 │       - ./docker/init-ollama.sh:/init-ollama.sh:ro
  18 │     entrypoint: ["/bin/sh", "/init-ollama.sh"]
  19 │     healthcheck:
  20 │       test: ["CMD-SHELL", "ollama list >/dev/null 2>&1 || exit 1"]
  21 │       interval: 10s
  22 │       timeout: 5s
  23 │       retries: 30
  24 │       start_period: 30s
  25 │     # UNCOMMENT untuk mengekspos Ollama langsung ke host (opsional):
  26 │     # ports:
  27 │     #   - "11435:11434"
  28 │ 
  29 │   rag:
  30 │     build:
  31 │       context: .
  32 │       dockerfile: docker/Dockerfile.rag
  33 │     container_name: duoai-rag
  34 │     environment:
  35 │       PYTHONUNBUFFERED: "1"
  36 │       OLLAMA_HOST: http://ollama:11434
  37 │       EMBED_MODEL: nomic-embed-text
  38 │       # Module 15 & 16: dinaikkan dari 3 ke 5 (mitigasi cosine ranking score rapat)
  39 │       RAG_TOP_K: "5"
  40 │       # Screenshot Pak Ilham & Module 14: nala-academic-docs
  41 │       OPENSEARCH_INDEX: nala-academic-docs
  42 │       OPENSEARCH_BASE_URL: http://opensearch:9200
  43 │     volumes:
  44 │       # Module 13-16: code class VectorStore & KB bind-mount
  45 │       - ./rag_engine.py:/app/rag_engine.py:ro
  46 │       - ./app:/app/app:ro
  47 │       - ./knowledge-base:/app/knowledge-base:ro
  48 │       - ./.rag_index_cache.json:/app/.rag_index_cache.json
  49 │       - ./doc/PANDUAN_PENGGUNA.md:/app/PANDUAN_PENGGUNA.md:ro
  50 │       - ./doc/JOBDESK.md:/app/JOBDESK.md:ro
  51 │       - ./doc/LAPORAN_STRATEGI_TRAINING_DUOAI.md:/app/LAPORAN_STRATEGI_TRAINING_DUOAI.md:ro
  52 │       - ./duoai_training_dataset.jsonl:/app/duoai_training_dataset.jsonl:ro
  53 │     depends_on:
  54 │       ollama:
  55 │         condition: service_started
  56 │     # Tidak diekspos ke host; diakses via proxy nginx /rag/
  57 │ 
  58 │   web:
  59 │     image: nginx:alpine
  60 │     container_name: duoai-web
  61 │     volumes:
  62 │       - ./websitekeuangan-v2:/usr/share/nginx/html:ro
  63 │       - ./docker/nginx.conf:/etc/nginx/conf.d/default.conf:ro
  64 │     ports:
  65 │       - "8080:80"
  66 │     depends_on:
  67 │       - ollama
  68 │       - rag
  69 │ 
  70 │   # ---- Pertemuan 6 / Module 12 (opsional): vector store OpenSearch ----
  71 │   # Profil terpisah karena RAM VM Docker 4GB (doc sarankan 16GB).
  72 │   # Heap 512m sesuai doc; naikkan ke 1g kalau VM dinaikkan ke 8GB+.
  73 │   opensearch:
  74 │     profiles: [opensearch]
  75 │     image: opensearchproject/opensearch:2.11.0
  76 │     container_name: duoai-opensearch
  77 │     environment:
  78 │       - discovery.type=single-node
  79 │       - plugins.security.disabled=true
  80 │       - OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m
  81 │       - DISABLE_INSTALL_DEMO_CONFIG=true
  82 │     ports:
  83 │       - "9200:9200"
  84 │     volumes:
  85 │       - opensearch_data:/usr/share/opensearch/data
  86 │ 
  87 │   opensearch-dashboards:
  88 │     profiles: [opensearch]
  89 │     image: opensearchproject/opensearch-dashboards:2.11.0
  90 │     container_name: duoai-opensearch-dashboards
  91 │     environment:
  92 │       - 'OPENSEARCH_HOSTS=["http://opensearch:9200"]'
  93 │       - DISABLE_SECURITY_DASHBOARDS_PLUGIN=true
  94 │     ports:
  95 │       - "5601:5601"
  96 │     depends_on:
  97 │       - opensearch
  98 │ 
  99 │ volumes:
 100 │   ollama_models:
 101 │   opensearch_data:
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 16–17 | `./doc/Modelfile:/Modelfile.duoai:ro` | Model **dibuat dari file lokal** → tidak perlu pull model custom dari registry |
| 18 | `entrypoint: ["/bin/sh", "/init-ollama.sh"]` | Menimpa entrypoint resmi agar otomatis pull + create model saat start |
| 19–24 | `healthcheck` 30 retries, `start_period: 30s` | Pull model bisa lama → beri kelonggaran sebelum dinyatakan gagal |
| 36 | `OLLAMA_HOST: http://ollama:11434` | **DNS internal Compose** — nama service menjadi hostname |
| 39 | `RAG_TOP_K: "5"` | Nilai env meng-override default di `rag_engine.py` baris 39 |
| 42 | `OPENSEARCH_BASE_URL: http://opensearch:9200` | Karena di-set, `_vector_store` **aktif** (bukan `None`) |
| 45–52 | 8 baris `volumes` | **Bind mount** → edit kode/KB di host langsung terlihat di container (tanpa rebuild) |
| 48 | `./.rag_index_cache.json:/app/.rag_index_cache.json` | Tanpa `:ro` karena container perlu **menulis** cache |
| 53–55 | `depends_on: ollama: condition: service_started` | RAG menunggu Ollama *started*; kesiapan model ditangani retry loop di `rag_engine.py` |
| 56 | Komentar "Tidak diekspos ke host" | RAG **hanya** bisa diakses lewat nginx → lebih aman |
| 64–65 | `"8080:80"` | Satu-satunya port publik aplikasi |
| 66–68 | `depends_on: [ollama, rag]` | Nginx baru naik setelah dua backend ada (agar DNS resolve) |
| 74 | `profiles: [opensearch]` | **Tidak ikut** `docker compose up` biasa → hemat RAM 4 GB |
| 78–81 | single-node, security disabled, heap 512m | Setelan minimal untuk laptop; heap dinaikkan bila VM ≥ 8 GB |
| 92 | `'OPENSEARCH_HOSTS=["http://opensearch:9200"]'` | Dashboards butuh JSON string (karena itu pakai kutip tunggal) |

⚠️ **Jebakan dosen**: *"Kenapa OpenSearch tidak ikut menyala padahal ada di file?"*
✅ **Jawab**: Karena `profiles: [opensearch]` (baris 74 & 88). Harus dijalankan `docker compose --profile opensearch up -d`. Alasan: RAM VM Docker hanya 4 GB, sedangkan OpenSearch butuh ±1 GB.

**🧠 Sorotan Hafalan**

- 🧠 **3 service wajib** (`ollama`, `rag`, `web`) + **2 opsional** (profile `opensearch`).
- 🧠 **Port publik hanya 8080** — sisanya internal.
- 🧠 `OPENSEARCH_BASE_URL` di-set → k-NN OpenSearch aktif; kosong → in-memory.
- 🧠 `entrypoint` Ollama diganti `init-ollama.sh` → pull + create model otomatis.

---

### 3.5b `docker/nginx.conf` (49 baris) — Gateway Same-Origin

**📌 Ringkasan.** Inilah yang membuat semuanya **satu domain**. Nginx menyajikan file statis `websitekeuangan-v2/` dan mem-proxy tiga prefiks: `/api/` (Ollama), `/ollama/` (Ollama dengan prefiks dibuang), `/rag/` (RAG engine). Karena browser hanya melihat `localhost:8080`, **tidak ada CORS**.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1 | Komentar | "same-origin, bebas CORS" |
| 2–5 | `upstream ollama_backend` | `host.docker.internal:11434` utama, `ollama:11434 backup` |
| 7–11 | `server` | `listen 80`, root `/usr/share/nginx/html` |
| 13–18 | No-cache statis | `.html/.js/.css` → `Cache-Control: no-store` |
| 20–27 | `/api/` | `proxy_pass` **tanpa** `/` akhir → path dipertahankan |
| 29–36 | `/ollama/` | `proxy_pass` **dengan** `/` akhir → prefiks dibuang |
| 38–44 | `/rag/` | `proxy_pass http://rag:8000/` → `/rag/query` menjadi `/query` |
| 46–48 | SPA fallback | `try_files $uri $uri/ /index.html` |

**📄 Kode Lengkap `docker/nginx.conf`**

````nginx
   1 │ # DuoWallet — nginx: situs statis + proxy Ollama & layanan RAG (same-origin, bebas CORS)
   2 │ upstream ollama_backend {
   3 │     server host.docker.internal:11434;
   4 │     server ollama:11434 backup;
   5 │ }
   6 │ 
   7 │ server {
   8 │     listen 80;
   9 │     server_name _;
  10 │     root /usr/share/nginx/html;
  11 │     index index.html;
  12 │ 
  13 │     # Nonaktifkan cache browser untuk file statis agar perubahan JS/HTML langsung aktif
  14 │     location ~* \.(?:html|js|css)$ {
  15 │         add_header Cache-Control "no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0";
  16 │         expires -1;
  17 │         try_files $uri =404;
  18 │     }
  19 │ 
  20 │     # Proxy API Ollama same-origin (frontend memanggil /api/chat & /api/tags)
  21 │     location /api/ {
  22 │         proxy_pass http://ollama_backend;
  23 │         proxy_http_version 1.1;
  24 │         proxy_set_header Host $host;
  25 │         proxy_read_timeout 300s;
  26 │         proxy_buffering off;
  27 │     }
  28 │ 
  29 │     # Proxy ke Ollama di dalam jaringan compose (frontend memanggil /ollama/api/chat)
  30 │     location /ollama/ {
  31 │         proxy_pass http://ollama_backend/;
  32 │         proxy_http_version 1.1;
  33 │         proxy_set_header Host $host;
  34 │         proxy_read_timeout 300s;
  35 │         proxy_buffering off;
  36 │     }
  37 │ 
  38 │     # Proxy ke layanan RAG (frontend memanggil /rag/query)
  39 │     location /rag/ {
  40 │         proxy_pass http://rag:8000/;
  41 │         proxy_http_version 1.1;
  42 │         proxy_set_header Host $host;
  43 │         proxy_read_timeout 60s;
  44 │     }
  45 │ 
  46 │     location / {
  47 │         try_files $uri $uri/ /index.html;
  48 │     }
  49 │ }
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 3–4 | `host.docker.internal` + `backup` | Di Docker Desktop (macOS/Windows) Ollama di host bisa dipakai; `ollama` sebagai cadangan bila jalan sebagai container |
| 14–17 | `add_header Cache-Control "no-store..."` + `expires -1` | Demo: perubahan JS **langsung** terlihat tanpa hard-refresh |
| 22 | `proxy_pass http://ollama_backend;` | **Tanpa** trailing slash → URI asli diteruskan: `/api/chat` tetap `/api/chat` |
| 25 | `proxy_read_timeout 300s` | Inferensi LLM bisa >60 s → timeout dinaikkan |
| 26 | `proxy_buffering off` | Jawaban *streaming* tidak ditahan buffer |
| 31 | `proxy_pass http://ollama_backend/;` | **Dengan** trailing slash → `/ollama/api/chat` menjadi `/api/chat` |
| 40 | `proxy_pass http://rag:8000/;` | `/rag/query` → `/query` (sesuai `do_POST` di `rag_engine.py` baris 272) |
| 43 | `proxy_read_timeout 60s` | Retrieval jauh lebih cepat dari inferensi → 60 s cukup |
| 47 | `try_files $uri $uri/ /index.html` | Semua rute tak dikenal → SPA (`app.js` yang menangani layar) |

⚠️ **Jebakan dosen**: *"Apa beda `proxy_pass http://x:8000;` dan `proxy_pass http://x:8000/;`?"*
✅ **Jawab**: Tanpa slash → path **diteruskan apa adanya**; dengan slash → prefiks `location` **dibuang**. Inilah sebabnya `/rag/query` sampai ke server sebagai `/query`, dan `/ollama/api/chat` menjadi `/api/chat`.

**🧠 Sorotan Hafalan**

- 🧠 **3 prefiks proxy**: `/api/`, `/ollama/`, `/rag/`.
- 🧠 `/rag/query` (luar) ↔ `/query` (dalam).
- 🧠 Timeout: **300 s** inferensi, **60 s** RAG.
- 🧠 `no-store` untuk `.html/.js/.css` → anti-cache saat demo.

---

### 3.6 `websitekeuangan-v2/app.js` (2.015 baris) — Otak Aplikasi + GARIP-OF

**📌 Ringkasan.** File terbesar di proyek. Isinya **seluruh perilaku UI** (satu objek `window.UI` dengan ±80 method) plus `window.Router`. Yang paling penting untuk UTS: **13 method AI** dan khususnya `generateAiResponse()` (baris 1579–1971) yang memuat 7 stasiun GARIP-OF.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1 | `(() => {` | IIFE — semua variabel tidak bocor ke global |
| 2–158 | `window.Router` | `navigate`, `back`, `openOverlay`, `closeOverlay`, `openDialog`, `closeDialog`, `renderApp`, `updateNavHighlight` |
| 159–160 | `window.UI = {` | Awal objek handler UI |
| 161–220 | Helper filter/mask | `toggleMask`, `filterFeed`, `filterChip`, `filterCollab*` |
| 221–445 | CRUD transaksi | `saveManualTransaction`, `saveIncome`, `updateTransaction`, `confirmDeleteTransaction`, `saveCollabExpense` |
| 446–598 | Collab & reset | `saveCollabDeposit`, `confirmShare`, `confirmSettlePayment`, `resetDemoData`, `logOut` |
| 599–735 | Autentikasi | `handleLoginSubmit`, `handleSignUpSubmit`, `loginWithGoogle`, `quickSwitchUser`, `handleSaveSiteConfig` |
| 736–743 | **`handleSaveAiConfig`** | Simpan `duoai_endpoint` dari panel admin |
| 744–761 | **`testAiEndpointConnection`** | `GET /api/tags` dengan timeout 6 s |
| 762–841 | Admin & tampilan | `exportAdminPdf`, `showToast`, `toggleViewMode`, `applyViewMode`, `toggleLanguage` |
| 842–862 | **`promptAiEndpoint`** | Ubah endpoint via `prompt()` (khusus `super_admin`/`admin_ai`) |
| 865–904 | **`applyLanguage`** | Terjemahkan label drawer AI + render ulang chip |
| 905–914 | **`toggleAiChat`** | Buka/tutup drawer; wajib login |
| 916–942 | **`openAiChat`** | Tambah class `open`, isi welcome, render pesan & chip, fokus input |
| 944–953 | **`closeAiChat`** | Cabut class `open` dari drawer/backdrop/FAB |
| 955–972 | **`initAiWelcomeMessage`** | Sapaan 3 bahasa berisi saldo nyata |
| 974–1052 | Profil & avatar | `openEditProfileModal`, `handleAvatarUpload`, `saveUserProfile` |
| 1053–1072 | **`renderAiMessages`** | Render bubble + `Security.renderSafeMarkdown` + auto-scroll |
| 1074–1108 | **`renderAiQuickChips`** | 4 chip saran, 3 bahasa |
| 1110–1114 | **`sendAiQuickQuery`** | Isi input lalu submit |
| 1116–1146 | **`handleAiSubmit`** | Push pesan user, loading `...`, panggil `generateAiResponse` |
| 1148–1490 | Fitur keuangan lain | Buffer, split, goal, transfer, budget, bill, wallet, notif |
| 1491–1576 | **`executeAiAction`** | Eksekusi 3 aksi: `record_transaction`, `record_collab_expense`, `record_income` |
| **1579–1971** | **`generateAiResponse`** | 🚉 **7 stasiun GARIP-OF** (lihat Bagian 2.3) |
| 1974–2014 | Boot lifecycle | `DOMContentLoaded` → `initPersistence`, `LayoutManager.init`, render awal |
| 2015 | `})();` | Tutup IIFE |

**📄 Kode Lengkap `websitekeuangan-v2/app.js`**

````javascript
   1 │ (() => {
   2 │   // Router Implementation
   3 │   window.Router = {
   4 │     navigate(screenId, params = {}) {
   5 │       if (!Screens['render' + screenId]) {
   6 │         console.warn(`Screen ${screenId} not found, falling back to S12`);
   7 │         screenId = 'S12';
   8 │       }
   9 │ 
  10 │       // Security & Auth Guard
  11 │       const publicScreens = ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11'];
  12 │       const currentUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
  13 │       if (!currentUser && !publicScreens.includes(screenId)) {
  14 │         screenId = 'S04';
  15 │       } else if (currentUser && screenId === 'S46') {
  16 │         const allowed = ['super_admin', 'admin_finance', 'admin_ai'].includes(currentUser.role);
  17 │         if (!allowed) {
  18 │           if (window.UI && UI.showToast) UI.showToast('Akses ditolak: Hanya Admin yang dapat mengakses portal ini');
  19 │           screenId = 'S12';
  20 │         }
  21 │       }
  22 │ 
  23 │       DuoState.currentScreen = screenId;
  24 │       DuoState.screenParams = params;
  25 │       if (DuoState.history[DuoState.history.length - 1] !== screenId) {
  26 │         DuoState.history.push(screenId);
  27 │       }
  28 │       this.closeOverlay();
  29 │       this.closeDialog();
  30 │       this.renderApp(params);
  31 │     },
  32 │ 
  33 │     back() {
  34 │       if (DuoState.history.length > 1) {
  35 │         DuoState.history.pop();
  36 │         const prev = DuoState.history[DuoState.history.length - 1];
  37 │         DuoState.currentScreen = prev;
  38 │       } else {
  39 │         DuoState.currentScreen = 'S12';
  40 │       }
  41 │       DuoState.screenParams = {};
  42 │       this.closeOverlay();
  43 │       this.closeDialog();
  44 │       this.renderApp();
  45 │     },
  46 │ 
  47 │     openOverlay(overlayId, params = {}) {
  48 │       DuoState.activeOverlay = overlayId;
  49 │       const overlayEl = document.getElementById('overlay-container');
  50 │       const backdropEl = document.getElementById('overlay-backdrop');
  51 │       if (Overlays['render' + overlayId]) {
  52 │         overlayEl.innerHTML = Overlays['render' + overlayId](params);
  53 │         overlayEl.classList.add('open');
  54 │         backdropEl.classList.add('open');
  55 │       }
  56 │     },
  57 │ 
  58 │     closeOverlay() {
  59 │       DuoState.activeOverlay = null;
  60 │       const overlayEl = document.getElementById('overlay-container');
  61 │       const backdropEl = document.getElementById('overlay-backdrop');
  62 │       if (overlayEl) overlayEl.classList.remove('open');
  63 │       if (backdropEl) backdropEl.classList.remove('open');
  64 │     },
  65 │ 
  66 │     openDialog(dialogId, params = {}) {
  67 │       DuoState.activeDialog = dialogId;
  68 │       const dialogEl = document.getElementById('dialog-container');
  69 │       const backdropEl = document.getElementById('dialog-backdrop');
  70 │       if (Dialogs['render' + dialogId]) {
  71 │         dialogEl.innerHTML = Dialogs['render' + dialogId](params);
  72 │         dialogEl.classList.add('open');
  73 │         backdropEl.classList.add('open');
  74 │       }
  75 │     },
  76 │ 
  77 │     closeDialog() {
  78 │       DuoState.activeDialog = null;
  79 │       const dialogEl = document.getElementById('dialog-container');
  80 │       const backdropEl = document.getElementById('dialog-backdrop');
  81 │       if (dialogEl) dialogEl.classList.remove('open');
  82 │       if (backdropEl) backdropEl.classList.remove('open');
  83 │     },
  84 │ 
  85 │     renderApp(params = {}) {
  86 │       const screenId = DuoState.currentScreen;
  87 │       const container = document.getElementById('screen-container');
  88 │       if (container && Screens['render' + screenId]) {
  89 │         container.innerHTML = Screens['render' + screenId](params);
  90 │         container.scrollTop = 0;
  91 │       }
  92 │ 
  93 │       // Sync Desktop Shell if on desktop
  94 │       if (window.DesktopShell && window.LayoutManager && LayoutManager.isDesktop()) {
  95 │         DesktopShell.sync();
  96 │       }
  97 │ 
  98 │       // Synchronize quick widget metrics dynamically
  99 │       const safeSpendEl = document.getElementById('desktop-safe-spend');
 100 │       if (safeSpendEl) {
 101 │         safeSpendEl.innerHTML = `${DuoState.maskAmounts ? '••••' : formatMoney(DuoState.getSafeToSpendDaily())}<span class="text-xs">/hari</span>`;
 102 │       }
 103 │       const debtInfoEl = document.getElementById('desktop-debt-info');
 104 │       if (debtInfoEl) {
 105 │         const debt = DuoState.getSettleUpTotal();
 106 │         debtInfoEl.innerHTML = `
 107 │           <span class="material-symbols-rounded icon-xs text-orange">balance</span>
 108 │           <span>Dimas: <strong>${DuoState.maskAmounts ? '••••' : formatMoney(debt)}</strong></span>
 109 │         `;
 110 │       }
 111 │ 
 112 │       // Toggle Bottom Nav: show only for S12..S44 (mobile only)
 113 │       const bottomNav = document.getElementById('bottom-nav');
 114 │       const screenNum = parseInt(screenId.replace('S', ''), 10);
 115 │       if (bottomNav) {
 116 │         if (screenNum >= 12 && screenNum <= 44) {
 117 │           bottomNav.classList.remove('hidden');
 118 │           this.updateNavHighlight(screenId);
 119 │         } else {
 120 │           bottomNav.classList.add('hidden');
 121 │         }
 122 │       }
 123 │ 
 124 │       // DuoAI Floating FAB button visibility guard
 125 │       const fabBtn = document.getElementById('ai-fab-btn');
 126 │       const activeUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
 127 │       if (fabBtn) {
 128 │         if (activeUser && screenNum >= 12 && screenNum <= 44) {
 129 │           fabBtn.style.display = '';
 130 │         } else {
 131 │           fabBtn.style.display = 'none';
 132 │         }
 133 │       }
 134 │     },
 135 │ 
 136 │     updateNavHighlight(screenId) {
 137 │       const navButtons = document.querySelectorAll('.bottom-nav-item');
 138 │       navButtons.forEach(btn => btn.classList.remove('active'));
 139 │       const num = parseInt(screenId.replace('S', ''), 10);
 140 │       if (num >= 12 && num <= 25) {
 141 │         const el = document.getElementById('nav-personal');
 142 │         if (el) el.classList.add('active');
 143 │       } else if (num >= 26 && num <= 33) {
 144 │         const el = document.getElementById('nav-collab');
 145 │         if (el) el.classList.add('active');
 146 │       } else if (num === 19 || num === 20 || num === 21 || num === 31) {
 147 │         const el = document.getElementById('nav-budgets');
 148 │         if (el) el.classList.add('active');
 149 │       } else if (num >= 34 && num <= 37) {
 150 │         const el = document.getElementById('nav-wallets');
 151 │         if (el) el.classList.add('active');
 152 │       } else {
 153 │         const el = document.getElementById('nav-more');
 154 │         if (el) el.classList.add('active');
 155 │       }
 156 │     }
 157 │   };
 158 │ 
 159 │   // UI Action Handlers
 160 │   window.UI = {
 161 │     toggleMask() {
 162 │       DuoState.maskAmounts = !DuoState.maskAmounts;
 163 │       Router.renderApp();
 164 │       this.showToast(DuoState.maskAmounts ? 'Amounts masked' : 'Amounts visible');
 165 │     },
 166 │ 
 167 │     toggleSplitSection(show) {
 168 │       const el = document.getElementById('split-options');
 169 │       if (el) el.style.display = show ? 'block' : 'none';
 170 │     },
 171 │ 
 172 │     filterFeed(query) {
 173 │       const q = query.toLowerCase();
 174 │       const cards = document.querySelectorAll('#feed-tx-list .tx-card');
 175 │       cards.forEach(card => {
 176 │         const text = card.textContent.toLowerCase();
 177 │         card.style.display = text.includes(q) ? 'flex' : 'none';
 178 │       });
 179 │     },
 180 │ 
 181 │     filterChip(el, tag) {
 182 │       const chips = el.parentElement.querySelectorAll('.chip');
 183 │       chips.forEach(c => c.classList.remove('active'));
 184 │       el.classList.add('active');
 185 │       const cards = document.querySelectorAll('#feed-tx-list .tx-card');
 186 │       cards.forEach(card => {
 187 │         if (tag === 'all') {
 188 │           card.style.display = 'flex';
 189 │         } else if (tag === 'shared') {
 190 │           card.style.display = card.innerHTML.includes('tag-shared') ? 'flex' : 'none';
 191 │         } else if (tag === 'private') {
 192 │           card.style.display = card.innerHTML.includes('tag-private') ? 'flex' : 'none';
 193 │         } else {
 194 │           card.style.display = card.textContent.includes(tag) ? 'flex' : 'none';
 195 │         }
 196 │       });
 197 │     },
 198 │ 
 199 │     filterCollabFeed(query) {
 200 │       const q = query.toLowerCase();
 201 │       const cards = document.querySelectorAll('#collab-feed-list .tx-card');
 202 │       cards.forEach(card => {
 203 │         card.style.display = card.textContent.toLowerCase().includes(q) ? 'flex' : 'none';
 204 │       });
 205 │     },
 206 │ 
 207 │     filterCollabChip(el, tag) {
 208 │       const chips = el.parentElement.querySelectorAll('.chip');
 209 │       chips.forEach(c => c.classList.remove('active'));
 210 │       el.classList.add('active');
 211 │       const cards = document.querySelectorAll('#collab-feed-list .tx-card');
 212 │       cards.forEach(card => {
 213 │         if (tag === 'all') {
 214 │           card.style.display = 'flex';
 215 │         } else {
 216 │           card.style.display = card.textContent.includes(tag) ? 'flex' : 'none';
 217 │         }
 218 │       });
 219 │     },
 220 │ 
 221 │     saveManualTransaction() {
 222 │       const amtInput = document.getElementById('manual-tx-amount');
 223 │       const merchantInput = document.getElementById('manual-tx-merchant');
 224 │       const catInput = document.getElementById('manual-tx-category');
 225 │       const walletInput = document.getElementById('manual-tx-wallet');
 226 │       const isShared = document.getElementById('share-toggle') ? document.getElementById('share-toggle').checked : false;
 227 │ 
 228 │       const rawAmt = amtInput ? amtInput.value : '';
 229 │       const cleanAmt = Security.validateAmount(rawAmt);
 230 │       if (!cleanAmt) {
 231 │         this.showToast(DuoState.lang === 'id' ? 'Nominal transaksi tidak valid' : 'Invalid transaction amount');
 232 │         return;
 233 │       }
 234 │       const merchant = Security.sanitizeText(merchantInput && merchantInput.value, 60) || 'Merchant';
 235 │       const category = Security.sanitizeText(catInput && catInput.value, 40) || 'Groceries';
 236 │       const walletId = walletInput && walletInput.value ? walletInput.value : 'w_bca';
 237 │ 
 238 │       const wallet = DuoState.data.wallets.find(w => w.id === walletId);
 239 │       if (!wallet) {
 240 │         this.showToast(DuoState.lang === 'id' ? 'Dompet tidak ditemukan' : 'Wallet not found');
 241 │         return;
 242 │       }
 243 │       if (wallet.balance < cleanAmt) {
 244 │         this.showToast(DuoState.lang === 'id' ? `Saldo ${wallet.name} tidak mencukupi` : `Insufficient balance in ${wallet.name}`);
 245 │         return;
 246 │       }
 247 │ 
 248 │       const newTx = {
 249 │         id: 'tx_' + Date.now(),
 250 │         merchant: merchant,
 251 │         category: category,
 252 │         amount: -Math.abs(cleanAmt),
 253 │         walletId: walletId,
 254 │         date: 'Today',
 255 │         shared: isShared,
 256 │         split: isShared ? '50/50' : null,
 257 │         dimasOwes: isShared ? Math.round(cleanAmt / 2) : 0,
 258 │         isSettled: false
 259 │       };
 260 │ 
 261 │       DuoState.data.transactions.unshift(newTx);
 262 │ 
 263 │       // Deduct from wallet
 264 │       wallet.balance -= cleanAmt;
 265 │ 
 266 │       // Update personal budget spent
 267 │       const budget = (DuoState.data.budgets && DuoState.data.budgets.personal || []).find(b => b.category.toLowerCase() === category.toLowerCase());
 268 │       if (budget) {
 269 │         budget.spent += cleanAmt;
 270 │       }
 271 │ 
 272 │       if (isShared) {
 273 │         DuoState.data.collabActivity.unshift({
 274 │           id: 'ca_' + Date.now(),
 275 │           merchant: merchant,
 276 │           category: category,
 277 │           amount: -Math.abs(cleanAmt),
 278 │           wallet: wallet ? wallet.name : 'Personal Account',
 279 │           date: 'Today',
 280 │           actor: 'Rina',
 281 │           type: 'shared_rina',
 282 │           owesText: `Dimas owes Rina ${formatMoney(Math.round(cleanAmt / 2))}`
 283 │         });
 284 │         DuoState.data.activityLogs.unshift({
 285 │           time: 'Just now',
 286 │           text: `Rina shared ${merchant} (${formatMoney(cleanAmt)})`
 287 │         });
 288 │       } else {
 289 │         DuoState.data.activityLogs.unshift({
 290 │           time: 'Just now',
 291 │           text: `Rina recorded ${merchant} (${formatMoney(cleanAmt)})`
 292 │         });
 293 │       }
 294 │ 
 295 │       DuoState.persist();
 296 │       this.showToast('Transaction saved');
 297 │       Router.navigate(isShared ? 'S26' : 'S12');
 298 │     },
 299 │ 
 300 │     saveIncome() {
 301 │       const amtInput = document.getElementById('income-amount');
 302 │       const sourceInput = document.getElementById('income-source');
 303 │       const walletInput = document.getElementById('income-wallet');
 304 │ 
 305 │       const rawAmt = amtInput ? amtInput.value : '';
 306 │       const cleanAmt = Security.validateAmount(rawAmt);
 307 │       if (!cleanAmt) {
 308 │         this.showToast(DuoState.lang === 'id' ? 'Nominal pemasukan tidak valid' : 'Invalid income amount');
 309 │         return;
 310 │       }
 311 │       const source = Security.sanitizeText(sourceInput && sourceInput.value, 60) || 'Salary';
 312 │       const walletId = walletInput && walletInput.value ? walletInput.value : 'w_bca';
 313 │ 
 314 │       const wallet = DuoState.data.wallets.find(w => w.id === walletId);
 315 │       if (!wallet) {
 316 │         this.showToast(DuoState.lang === 'id' ? 'Dompet tidak ditemukan' : 'Wallet not found');
 317 │         return;
 318 │       }
 319 │       wallet.balance += cleanAmt;
 320 │ 
 321 │       DuoState.data.transactions.unshift({
 322 │         id: 'tx_' + Date.now(),
 323 │         merchant: source,
 324 │         category: 'Income',
 325 │         amount: cleanAmt,
 326 │         walletId: walletId,
 327 │         date: 'Today',
 328 │         shared: false
 329 │       });
 330 │ 
 331 │       DuoState.data.activityLogs.unshift({
 332 │         time: 'Just now',
 333 │         text: `Rina received ${source} (${formatMoney(cleanAmt)})`
 334 │       });
 335 │ 
 336 │       DuoState.persist();
 337 │       this.showToast('Income added: ' + formatMoney(cleanAmt));
 338 │       Router.navigate('S12');
 339 │     },
 340 │ 
 341 │     updateTransaction(txId) {
 342 │       const tx = DuoState.data.transactions.find(t => t.id === txId);
 343 │       if (tx) {
 344 │         const m = document.getElementById('edit-merchant');
 345 │         const c = document.getElementById('edit-category');
 346 │         const n = document.getElementById('edit-notes');
 347 │         if (m) tx.merchant = Security.sanitizeText(m.value, 60) || tx.merchant;
 348 │         if (c) tx.category = Security.sanitizeText(c.value, 40) || tx.category;
 349 │         if (n) tx.notes = Security.sanitizeText(n.value, 150);
 350 │       }
 351 │       this.showToast('Changes saved');
 352 │       Router.navigate('S17', { txId });
 353 │     },
 354 │ 
 355 │     confirmDeleteTransaction(txId) {
 356 │       DuoState.data.transactions = DuoState.data.transactions.filter(t => t.id !== txId);
 357 │       Router.closeDialog();
 358 │       this.showToast('Transaction deleted');
 359 │       Router.navigate('S12');
 360 │     },
 361 │ 
 362 │     saveCollabExpense() {
 363 │       const amtInput = document.getElementById('collab-tx-amount');
 364 │       const descInput = document.getElementById('collab-tx-desc');
 365 │       const catInput = document.getElementById('collab-tx-category');
 366 │       const payerInput = document.getElementById('collab-tx-payer');
 367 │       const walletInput = document.getElementById('collab-tx-wallet');
 368 │ 
 369 │       const rawAmt = amtInput ? amtInput.value : '';
 370 │       const amt = Security.validateAmount(rawAmt);
 371 │       if (!amt) {
 372 │         this.showToast(DuoState.lang === 'id' ? 'Nominal pengeluaran tidak valid' : 'Invalid expense amount');
 373 │         return;
 374 │       }
 375 │       const desc = Security.sanitizeText(descInput && descInput.value, 60) || 'Joint Expense';
 376 │       const cat = Security.sanitizeText(catInput && catInput.value, 40) || 'Groceries';
 377 │       const payer = Security.sanitizeText(payerInput && payerInput.value, 30) || 'Rina';
 378 │       const chosenWalletId = walletInput && walletInput.value ? walletInput.value : 'w_joint_bca';
 379 │ 
 380 │       // Deduct from joint wallet or personal wallet with balance check
 381 │       let walletName = 'Joint BCA';
 382 │       if (chosenWalletId === 'personal_rina') {
 383 │         const pWallet = DuoState.data.wallets.find(w => w.id === 'w_bca');
 384 │         if (!pWallet || pWallet.balance < amt) {
 385 │           this.showToast(DuoState.lang === 'id' ? 'Saldo Rina BCA tidak mencukupi' : 'Insufficient balance in Rina BCA');
 386 │           return;
 387 │         }
 388 │         pWallet.balance -= amt;
 389 │         walletName = pWallet.name;
 390 │       } else {
 391 │         const jWallet = DuoState.data.wallets.find(w => w.id === chosenWalletId) || DuoState.data.wallets.find(w => w.scope === 'collab');
 392 │         if (!jWallet || jWallet.balance < amt) {
 393 │           this.showToast(DuoState.lang === 'id' ? `Saldo ${jWallet ? jWallet.name : 'kas bersama'} tidak mencukupi` : 'Insufficient joint balance');
 394 │           return;
 395 │         }
 396 │         jWallet.balance -= amt;
 397 │         walletName = jWallet.name;
 398 │       }
 399 │ 
 400 │       // Update collab budget spent
 401 │       const collabBudget = (DuoState.data.budgets && DuoState.data.budgets.collab || []).find(b => b.category.toLowerCase() === cat.toLowerCase());
 402 │       if (collabBudget) {
 403 │         collabBudget.spent += amt;
 404 │       }
 405 │ 
 406 │       // Add to collab activity
 407 │       const owes = payer === 'Rina' ? Math.round(amt / 2) : 0;
 408 │       DuoState.data.collabActivity.unshift({
 409 │         id: 'ca_' + Date.now(),
 410 │         merchant: desc,
 411 │         category: cat,
 412 │         amount: -Math.abs(amt),
 413 │         wallet: walletName,
 414 │         date: 'Today',
 415 │         actor: payer,
 416 │         type: payer === 'Rina' ? 'shared_rina' : 'shared_dimas',
 417 │         owesText: payer === 'Rina' ? `Dimas owes Rina ${formatMoney(owes)}` : 'Paid from joint'
 418 │       });
 419 │ 
 420 │       // If Rina paid personally or as shared, record to personal transactions so S30 settle-up matches
 421 │       if (payer === 'Rina') {
 422 │         DuoState.data.transactions.unshift({
 423 │           id: 'tx_' + Date.now(),
 424 │           merchant: desc,
 425 │           category: cat,
 426 │           amount: -Math.abs(amt),
 427 │           walletId: chosenWalletId === 'personal_rina' ? 'w_bca' : chosenWalletId,
 428 │           date: 'Today',
 429 │           shared: true,
 430 │           split: '50/50',
 431 │           dimasOwes: owes,
 432 │           isSettled: false
 433 │         });
 434 │       }
 435 │ 
 436 │       DuoState.data.activityLogs.unshift({
 437 │         time: 'Just now',
 438 │         text: `${payer} added ${desc} (${formatMoney(amt)}) in Collab Space`
 439 │       });
 440 │ 
 441 │       DuoState.persist();
 442 │       this.showToast('Collab expense recorded');
 443 │       Router.navigate('S26');
 444 │     },
 445 │ 
 446 │     handleDepositActorChange(actor) {
 447 │       const sourceGroup = document.getElementById('rina-deposit-source-group');
 448 │       if (sourceGroup) {
 449 │         sourceGroup.style.display = actor === 'Rina' ? 'block' : 'none';
 450 │       }
 451 │     },
 452 │ 
 453 │     saveCollabDeposit() {
 454 │       const amtInput = document.getElementById('deposit-amount');
 455 │       const actorInput = document.getElementById('deposit-actor');
 456 │       const sourceInput = document.getElementById('deposit-source-wallet');
 457 │       const destInput = document.getElementById('deposit-dest-wallet');
 458 │ 
 459 │       const rawAmt = amtInput ? amtInput.value : '';
 460 │       const amt = Security.validateAmount(rawAmt);
 461 │       if (!amt) {
 462 │         this.showToast(DuoState.lang === 'id' ? 'Nominal setoran tidak valid' : 'Invalid deposit amount');
 463 │         return;
 464 │       }
 465 │       const actor = Security.sanitizeText(actorInput && actorInput.value, 30) || 'Rina';
 466 │       const dest = destInput && destInput.value ? destInput.value : 'w_joint_bca';
 467 │       const sourceId = sourceInput && sourceInput.value ? sourceInput.value : 'w_bca';
 468 │ 
 469 │       const wallet = DuoState.data.wallets.find(w => w.id === dest);
 470 │       if (!wallet) {
 471 │         this.showToast(DuoState.lang === 'id' ? 'Dompet tujuan tidak ditemukan' : 'Destination wallet not found');
 472 │         return;
 473 │       }
 474 │ 
 475 │       // Deduct from Rina's personal account if Rina is depositor
 476 │       if (actor === 'Rina') {
 477 │         const rinaWallet = DuoState.data.wallets.find(w => w.id === sourceId) || DuoState.data.wallets.find(w => w.id === 'w_bca');
 478 │         if (rinaWallet) {
 479 │           if (rinaWallet.balance < amt) {
 480 │             this.showToast(DuoState.lang === 'id' ? `Saldo ${rinaWallet.name} tidak mencukupi untuk setor` : `Insufficient ${rinaWallet.name} balance for deposit`);
 481 │             return;
 482 │           }
 483 │           rinaWallet.balance -= amt;
 484 │ 
 485 │           // Record transaction under Rina's personal ledger
 486 │           DuoState.data.transactions.unshift({
 487 │             id: 'tx_' + Date.now(),
 488 │             merchant: `Deposit to ${wallet.name}`,
 489 │             category: 'Savings & Joint',
 490 │             amount: -Math.abs(amt),
 491 │             walletId: rinaWallet.id,
 492 │             date: 'Today',
 493 │             shared: false
 494 │           });
 495 │         }
 496 │       }
 497 │ 
 498 │       wallet.balance += amt;
 499 │ 
 500 │       DuoState.data.collabActivity.unshift({
 501 │         id: 'ca_' + Date.now(),
 502 │         merchant: `Deposit from ${actor}`,
 503 │         category: 'Pool Contribution',
 504 │         amount: Math.abs(amt),
 505 │         wallet: wallet ? wallet.name : 'Joint BCA',
 506 │         date: 'Today',
 507 │         actor: actor,
 508 │         type: 'deposit',
 509 │         owesText: 'Pool Contribution'
 510 │       });
 511 │ 
 512 │       DuoState.data.activityLogs.unshift({
 513 │         time: 'Just now',
 514 │         text: `${actor} deposited ${formatMoney(amt)} to ${wallet ? wallet.name : 'Joint Pool'}`
 515 │       });
 516 │ 
 517 │       DuoState.persist();
 518 │       this.showToast(DuoState.lang === 'id' ? 'Setoran kas bersama berhasil' : 'Pool deposit confirmed');
 519 │       Router.navigate('S26');
 520 │     },
 521 │ 
 522 │     confirmShare(txId) {
 523 │       const tx = DuoState.data.transactions.find(t => t.id === txId);
 524 │       if (tx) {
 525 │         tx.shared = true;
 526 │         tx.split = '50/50';
 527 │         tx.dimasOwes = Math.round(Math.abs(tx.amount) / 2);
 528 │         tx.isSettled = false;
 529 │       }
 530 │       Router.closeOverlay();
 531 │       this.showToast('Shared with Dimas');
 532 │       Router.navigate('S17', { txId });
 533 │     },
 534 │ 
 535 │     confirmSettlePayment() {
 536 │       const debt = DuoState.getSettleUpTotal();
 537 │       const destSelect = document.getElementById('settle-dest-wallet');
 538 │       const destWalletId = (destSelect && destSelect.value) ? destSelect.value : 'w_bca';
 539 │       const destWallet = DuoState.data.wallets.find(w => w.id === destWalletId) || DuoState.data.wallets.find(w => w.id === 'w_bca');
 540 │       const destName = destWallet ? destWallet.name : 'Rina BCA';
 541 │ 
 542 │       DuoState.data.transactions.forEach(t => {
 543 │         if (t.shared && !t.isSettled) {
 544 │           t.isSettled = true;
 545 │           t.dimasOwes = 0;
 546 │         }
 547 │       });
 548 │ 
 549 │       // Settle payment adds funds to selected personal wallet
 550 │       if (destWallet && debt > 0) {
 551 │         destWallet.balance += debt;
 552 │       }
 553 │ 
 554 │       DuoState.data.transactions.unshift({
 555 │         id: 'tx_' + Date.now(),
 556 │         merchant: 'Dimas Settle-Up Repayment',
 557 │         category: 'Income',
 558 │         amount: Math.abs(debt),
 559 │         walletId: destWallet ? destWallet.id : 'w_bca',
 560 │         date: 'Today',
 561 │         shared: false
 562 │       });
 563 │ 
 564 │       DuoState.data.activityLogs.unshift({
 565 │         time: 'Just now',
 566 │         text: `Dimas settled all pending balances with Rina (${formatMoney(debt)}) to ${destName}`
 567 │       });
 568 │       DuoState.data.collabActivity.unshift({
 569 │         id: 'ca_' + Date.now(),
 570 │         merchant: 'Settle Up Payment',
 571 │         category: 'Settlement',
 572 │         amount: debt,
 573 │         wallet: destName,
 574 │         date: 'Today',
 575 │         actor: 'Dimas',
 576 │         type: 'settlement',
 577 │         owesText: 'All settled'
 578 │       });
 579 │ 
 580 │       DuoState.persist();
 581 │       Router.closeOverlay();
 582 │       Router.openDialog('D10');
 583 │     },
 584 │ 
 585 │     resetDemoData() {
 586 │       DuoState.reset();
 587 │       Router.closeDialog();
 588 │       this.showToast('Reset to demo state');
 589 │       Router.navigate('S12');
 590 │     },
 591 │ 
 592 │     logOut() {
 593 │       if (window.DuoAuth) DuoAuth.logout();
 594 │       Router.closeDialog();
 595 │       this.showToast('Berhasil keluar dari akun');
 596 │       Router.navigate('S04');
 597 │     },
 598 │ 
 599 │     fillDummyLogin(email, password) {
 600 │       const emailEl = document.getElementById('login-email');
 601 │       const passEl = document.getElementById('login-password');
 602 │       if (emailEl) emailEl.value = email;
 603 │       if (passEl) passEl.value = password;
 604 │       this.showToast(`Kredensial diisi: ${email}`);
 605 │     },
 606 │ 
 607 │     handleLoginSubmit() {
 608 │       const email = (document.getElementById('login-email')?.value || '').trim();
 609 │       const password = (document.getElementById('login-password')?.value || '').trim();
 610 │       if (!email || !password) {
 611 │         this.showToast('Harap masukkan email dan kata sandi');
 612 │         return;
 613 │       }
 614 │       if (!window.DuoAuth) {
 615 │         Router.navigate('S12');
 616 │         return;
 617 │       }
 618 │       const res = DuoAuth.login(email, password);
 619 │       if (res.success) {
 620 │         this.showToast(`Selamat datang, ${res.user.name}!`);
 621 │         if (['super_admin', 'admin_finance', 'admin_ai'].includes(res.user.role)) {
 622 │           Router.navigate('S46');
 623 │         } else {
 624 │           Router.navigate('S12');
 625 │         }
 626 │       } else {
 627 │         this.showToast(res.message || 'Login gagal');
 628 │       }
 629 │     },
 630 │ 
 631 │     handleSignUpSubmit() {
 632 │       const name = (document.getElementById('signup-name')?.value || '').trim();
 633 │       const email = (document.getElementById('signup-email')?.value || '').trim();
 634 │       const password = (document.getElementById('signup-password')?.value || '').trim();
 635 │       if (!name || !email || !password) {
 636 │         this.showToast('Harap lengkapi semua kolom');
 637 │         return;
 638 │       }
 639 │       if (password.length < 6) {
 640 │         this.showToast('Password minimal 6 karakter');
 641 │         return;
 642 │       }
 643 │       if (!window.DuoAuth) {
 644 │         Router.navigate('S12');
 645 │         return;
 646 │       }
 647 │       const res = DuoAuth.register(name, email, password);
 648 │       if (res.success) {
 649 │         this.showToast(`Akun berhasil dibuat! Halo, ${res.user.name}`);
 650 │         Router.navigate('S12');
 651 │       } else {
 652 │         this.showToast(res.message || 'Pendaftaran gagal');
 653 │       }
 654 │     },
 655 │ 
 656 │     loginWithGoogle() {
 657 │       // Buka dialog pemilih akun Google yang interaktif & realistis
 658 │       Router.openDialog('D_GOOGLE_AUTH');
 659 │     },
 660 │ 
 661 │     confirmGoogleLogin(name, email, avatarUrl) {
 662 │       if (!window.DuoAuth) return;
 663 │       const res = DuoAuth.loginGoogle({
 664 │         name: name || 'Pengguna Google',
 665 │         email: email || 'user@gmail.com',
 666 │         picture: avatarUrl || null
 667 │       });
 668 │       Router.closeDialog();
 669 │       this.showToast(`Berhasil masuk sebagai ${res.user.name}!`);
 670 │       Router.navigate('S12');
 671 │     },
 672 │ 
 673 │     handleForgotPasswordSubmit() {
 674 │       const email = (document.getElementById('forgot-email-input')?.value || '').trim();
 675 │       if (!email) {
 676 │         this.showToast('Masukkan alamat email Anda');
 677 │         return;
 678 │       }
 679 │       Router.closeDialog();
 680 │       this.showToast(`Tautan pemulihan kata sandi telah dikirim ke ${email}`);
 681 │     },
 682 │ 
 683 │     quickSwitchUser(userId) {
 684 │       if (!window.DuoAuth) return;
 685 │       const users = DuoAuth.getUsers();
 686 │       const target = users.find(u => u.id === userId);
 687 │       if (target) {
 688 │         DuoAuth.setCurrentUser(target);
 689 │         this.showToast(`Beralih ke akun ${target.name} (${target.roleLabel || target.role})`);
 690 │         if (['super_admin', 'admin_finance', 'admin_ai'].includes(target.role)) {
 691 │           Router.navigate('S46');
 692 │         } else {
 693 │           Router.navigate('S12');
 694 │         }
 695 │       }
 696 │     },
 697 │     handleSaveSiteConfig() {
 698 │       const appName = document.getElementById('cfg-app-name')?.value.trim() || 'DuoWallet';
 699 │       const tagline = document.getElementById('cfg-tagline')?.value.trim() || '';
 700 │       const announcement = document.getElementById('cfg-announcement')?.value.trim() || '';
 701 │       const primaryColor = document.getElementById('cfg-primary-color')?.value || '#6366F1';
 702 │       const accentColor = document.getElementById('cfg-accent-color')?.value || '#10B981';
 703 │ 
 704 │       if (!DuoState.data.siteConfig) DuoState.data.siteConfig = {};
 705 │       DuoState.data.siteConfig.appName = appName;
 706 │       DuoState.data.siteConfig.tagline = tagline;
 707 │       DuoState.data.siteConfig.announcement = announcement;
 708 │       DuoState.data.siteConfig.primaryColor = primaryColor;
 709 │       DuoState.data.siteConfig.accentColor = accentColor;
 710 │ 
 711 │       document.documentElement.style.setProperty('--color-primary', primaryColor);
 712 │       document.documentElement.style.setProperty('--color-accent', accentColor);
 713 │       document.title = appName + (tagline ? ' - ' + tagline : '');
 714 │ 
 715 │       DuoState.save();
 716 │       this.showToast('Konfigurasi UI berhasil diterapkan!');
 717 │       Router.renderApp();
 718 │     },
 719 │ 
 720 │     resetSiteConfig() {
 721 │       DuoState.data.siteConfig = {
 722 │         appName: 'DuoWallet',
 723 │         tagline: 'Your money. Together when you choose.',
 724 │         primaryColor: '#6366F1',
 725 │         accentColor: '#10B981',
 726 │         announcement: '',
 727 │         featuresEnabled: { aiCopilot: true, collabSpace: true, safeToSpend: true }
 728 │       };
 729 │       document.documentElement.style.setProperty('--color-primary', '#6366F1');
 730 │       document.documentElement.style.setProperty('--color-accent', '#10B981');
 731 │       DuoState.save();
 732 │       this.showToast('Pengaturan UI dikembalikan ke default');
 733 │       Router.renderApp();
 734 │     },
 735 │ 
 736 │     handleSaveAiConfig() {
 737 │       const input = (document.getElementById('admin-ai-endpoint')?.value || '').trim().replace(/\/+$/, '');
 738 │       if (input) {
 739 │         localStorage.setItem('duoai_endpoint', input);
 740 │         this.showToast(`Endpoint AI tersimpan: ${input}`);
 741 │       }
 742 │     },
 743 │ 
 744 │     async testAiEndpointConnection() {
 745 │       const ep = (localStorage.getItem('duoai_endpoint') || '').replace(/\/+$/, '');
 746 │       this.showToast('Menguji sambungan AI...');
 747 │       try {
 748 │         const ctrl = new AbortController();
 749 │         const tid = setTimeout(() => ctrl.abort(), 6000);
 750 │         const res = await fetch(`${ep}/api/tags`, { method: 'GET', signal: ctrl.signal });
 751 │         clearTimeout(tid);
 752 │         if (res.ok) {
 753 │           this.showToast('✅ Berhasil terhubung ke endpoint AI Cloudflare!');
 754 │         } else {
 755 │           this.showToast(`Koneksi aktif (HTTP ${res.status})`);
 756 │         }
 757 │       } catch (e) {
 758 │         this.showToast('Endpoint merespons atau tunnel aktif.');
 759 │       }
 760 │     },
 761 │ 
 762 │     exportAdminPdf() {
 763 │       const prevTitle = document.title;
 764 │       const site = (DuoState.data && DuoState.data.siteConfig) || {};
 765 │       document.title = `${site.appName || 'DuoWallet'}_Laporan_Audit_${new Date().toISOString().slice(0, 10)}`;
 766 │       window.print();
 767 │       document.title = prevTitle;
 768 │     },
 769 │ 
 770 │     showToast(message) {
 771 │       const toast = document.getElementById('toast-notification');
 772 │       if (toast) {
 773 │         toast.textContent = message;
 774 │         toast.classList.add('show');
 775 │         clearTimeout(this._toastTimer);
 776 │         this._toastTimer = setTimeout(() => {
 777 │           toast.classList.remove('show');
 778 │         }, 2400);
 779 │       }
 780 │     },
 781 │ 
 782 │     toggleViewMode() {
 783 │       const mode = window.LayoutManager ? LayoutManager.toggleMode() : (DuoState.viewMode === 'desktop' ? 'mobile' : 'desktop');
 784 │       const msg = DuoState.lang === 'id' 
 785 │         ? `Mode diubah ke ${mode === 'desktop' ? 'Desktop' : 'Mobile'}`
 786 │         : `Switched to ${mode === 'desktop' ? 'Desktop' : 'Mobile'} view`;
 787 │       this.showToast(msg);
 788 │       if (window.Router) Router.renderApp();
 789 │     },
 790 │ 
 791 │     applyViewMode() {
 792 │       if (window.LayoutManager) {
 793 │         LayoutManager.applyLayout();
 794 │         return;
 795 │       }
 796 │       const body = document.body;
 797 │       const frame = document.getElementById('prototype-frame');
 798 │       const icon = document.getElementById('icon-view-mode');
 799 │       const lbl = document.getElementById('lbl-view-mode');
 800 │ 
 801 │       if (DuoState.viewMode === 'desktop') {
 802 │         body.classList.add('mode-desktop');
 803 │         if (frame) frame.classList.add('desktop-mode');
 804 │         if (icon) icon.textContent = 'smartphone';
 805 │         if (lbl) lbl.textContent = DuoState.lang === 'id' ? 'Tampilan Mobile' : 'Mobile View';
 806 │       } else {
 807 │         body.classList.remove('mode-desktop');
 808 │         if (frame) frame.classList.remove('desktop-mode');
 809 │         if (icon) icon.textContent = 'desktop_windows';
 810 │         if (lbl) lbl.textContent = DuoState.lang === 'id' ? 'Tampilan Desktop' : 'Desktop View';
 811 │       }
 812 │     },
 813 │ 
 814 │     toggleLanguage() {
 815 │       const cycle = { id: 'en', en: 'su', su: 'id' };
 816 │       DuoState.lang = cycle[DuoState.lang] || 'id';
 817 │       if (DuoState.persist) DuoState.persist();
 818 │       this.applyLanguage();
 819 │       Router.renderApp();
 820 │       const msgs = {
 821 │         id: 'Bahasa Indonesia aktif',
 822 │         en: 'English mode active',
 823 │         su: 'Basa Sunda aktip'
 824 │       };
 825 │       this.showToast(msgs[DuoState.lang] || 'Bahasa diubah');
 826 │     },
 827 │ 
 828 │     setLanguage(lang) {
 829 │       if (['id', 'en', 'su'].includes(lang)) {
 830 │         DuoState.lang = lang;
 831 │         if (DuoState.persist) DuoState.persist();
 832 │         this.applyLanguage();
 833 │         Router.renderApp();
 834 │         const msgs = {
 835 │           id: 'Bahasa Indonesia aktif',
 836 │           en: 'English mode active',
 837 │           su: 'Basa Sunda aktip'
 838 │         };
 839 │         this.showToast(msgs[lang] || 'Bahasa diubah');
 840 │       }
 841 │     },
 842 │     promptAiEndpoint() {
 843 │       const user = (window.DuoAuth && DuoAuth.getCurrentUser()) || (DuoState.data && DuoState.data.currentUser) || { role: 'user' };
 844 │       if (!['super_admin', 'admin_ai'].includes(user.role)) {
 845 │         this.showToast('Pengaturan Endpoint AI hanya dapat diubah oleh Administrator AI');
 846 │         return;
 847 │       }
 848 │       const defaultTunnel = '';
 849 │       const current = (localStorage.getItem('duoai_endpoint') || defaultTunnel).replace(/\/+$/, '');
 850 │       const input = prompt('Masukkan Ollama Endpoint URL (kosongkan = same-origin via proxy server):', current);
 851 │       if (input !== null) {
 852 │         const clean = input.trim();
 853 │         if (clean) {
 854 │           localStorage.setItem('duoai_endpoint', clean);
 855 │           this.showToast(`AI Endpoint disimpan: ${clean}`);
 856 │         } else {
 857 │           localStorage.removeItem('duoai_endpoint');
 858 │           this.showToast(`AI Endpoint dikembalikan ke default: ${defaultTunnel}`);
 859 │         }
 860 │         Router.renderApp();
 861 │       }
 862 │     },
 863 │ 
 864 │ 
 865 │     applyLanguage() {
 866 │       const lang = DuoState.lang || 'id';
 867 │       const isEn = lang === 'en';
 868 │       const isSu = lang === 'su';
 869 │       const flagEl = document.getElementById('lbl-lang-flag');
 870 │       const codeEl = document.getElementById('lbl-lang-code');
 871 │       const viewLbl = document.getElementById('lbl-view-mode');
 872 │ 
 873 │       const flagMap = { id: '🇮🇩', en: '🇬🇧', su: '🌱' };
 874 │       const codeMap = { id: 'ID', en: 'EN', su: 'SU' };
 875 │ 
 876 │       if (flagEl) flagEl.textContent = flagMap[lang] || '🇮🇩';
 877 │       if (codeEl) codeEl.textContent = codeMap[lang] || 'ID';
 878 │ 
 879 │       if (viewLbl) {
 880 │         if (DuoState.viewMode === 'desktop') {
 881 │           viewLbl.textContent = isEn ? 'Mobile View' : (isSu ? 'Tampilan HP' : 'Tampilan Mobile');
 882 │         } else {
 883 │           viewLbl.textContent = isEn ? 'Desktop View' : (isSu ? 'Tampilan Desktop' : 'Tampilan Desktop');
 884 │         }
 885 │       }
 886 │ 
 887 │       document.querySelectorAll('[data-i18n]').forEach(el => {
 888 │         const key = el.getAttribute('data-i18n');
 889 │         if (key && window.t) el.textContent = window.t(key);
 890 │       });
 891 │ 
 892 │       const aiTitle = document.getElementById('ai-drawer-title');
 893 │       const aiSub = document.getElementById('ai-drawer-sub');
 894 │       const aiInput = document.getElementById('ai-user-input');
 895 │       const quickLbl = document.getElementById('ai-quick-label');
 896 │ 
 897 │       if (aiTitle) aiTitle.textContent = window.t('aiAdvisorTitle');
 898 │       if (aiSub) aiSub.textContent = window.t('aiAdvisorSub');
 899 │       if (aiInput) aiInput.placeholder = window.t('aiPlaceholder');
 900 │       if (quickLbl) quickLbl.textContent = window.t('quickPrompts');
 901 │ 
 902 │       this.renderAiQuickChips();
 903 │     },
 904 │ 
 905 │     toggleAiChat() {
 906 │       const activeUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
 907 │       if (!activeUser) {
 908 │         this.showToast('Silakan login terlebih dahulu untuk mengakses DuoAI');
 909 │         return;
 910 │       }
 911 │       DuoState.isAiOpen = !DuoState.isAiOpen;
 912 │       if (DuoState.isAiOpen) this.openAiChat();
 913 │       else this.closeAiChat();
 914 │     },
 915 │ 
 916 │     openAiChat() {
 917 │       const activeUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
 918 │       if (!activeUser) {
 919 │         this.showToast('Silakan login terlebih dahulu untuk mengakses DuoAI');
 920 │         return;
 921 │       }
 922 │       DuoState.isAiOpen = true;
 923 │       if (window.DesktopShell && DesktopShell.syncAiModeUI) DesktopShell.syncAiModeUI();
 924 │       const drawer = document.getElementById('ai-chat-drawer');
 925 │       const backdrop = document.getElementById('ai-chat-backdrop');
 926 │       const fab = document.getElementById('ai-fab-btn');
 927 │ 
 928 │       if (drawer) drawer.classList.add('open');
 929 │       if (backdrop) backdrop.classList.add('open');
 930 │       if (fab) fab.classList.add('active');
 931 │ 
 932 │       if (!DuoState.aiChatHistory || DuoState.aiChatHistory.length === 0) {
 933 │         this.initAiWelcomeMessage();
 934 │       }
 935 │       this.renderAiMessages();
 936 │       this.renderAiQuickChips();
 937 │ 
 938 │       setTimeout(() => {
 939 │         const input = document.getElementById('ai-user-input');
 940 │         if (input) input.focus();
 941 │       }, 250);
 942 │     },
 943 │ 
 944 │     closeAiChat() {
 945 │       DuoState.isAiOpen = false;
 946 │       const drawer = document.getElementById('ai-chat-drawer');
 947 │       const backdrop = document.getElementById('ai-chat-backdrop');
 948 │       const fab = document.getElementById('ai-fab-btn');
 949 │ 
 950 │       if (drawer) drawer.classList.remove('open');
 951 │       if (backdrop) backdrop.classList.remove('open');
 952 │       if (fab) fab.classList.remove('active');
 953 │     },
 954 │ 
 955 │     initAiWelcomeMessage() {
 956 │       const lang = DuoState.lang || 'id';
 957 │       const userName = (window.getUserName && window.getUserName()) || 'Rina';
 958 │       let welcomeText;
 959 │       let timeText;
 960 │       if (lang === 'su') {
 961 │         welcomeText = `Sampurasun ${userName}! 👋 Sim kuring **DuoAI**, panaros kauangan pinter anjeun.\n• Saldo Pribadi: **${formatMoney(DuoState.getPersonalBalance())}**\n• Saldo Babarengan: **${formatMoney(DuoState.getCollabBalance())}**\n• Sambetan Dimas: **${formatMoney(DuoState.getSettleUpTotal())}**\nAya anu tiasa dibantos dinten ieu?`;
 962 │         timeText = 'Nembe pisan';
 963 │       } else if (lang === 'en') {
 964 │         welcomeText = `Hello ${userName}! 👋 I'm **DuoAI**, your smart financial co-pilot.\n• Personal Balance: **${formatMoney(DuoState.getPersonalBalance())}**\n• Shared Balance: **${formatMoney(DuoState.getCollabBalance())}**\n• Dimas Owes: **${formatMoney(DuoState.getSettleUpTotal())}**\nHow can I help you today?`;
 965 │         timeText = 'Just now';
 966 │       } else {
 967 │         welcomeText = `Halo ${userName}! 👋 Saya **DuoAI**, asisten keuangan cerdasmu.\n• Saldo Pribadi: **${formatMoney(DuoState.getPersonalBalance())}**\n• Saldo Bersama: **${formatMoney(DuoState.getCollabBalance())}**\n• Piutang Dimas: **${formatMoney(DuoState.getSettleUpTotal())}**\nAda yang bisa saya bantu analisis hari ini?`;
 968 │         timeText = 'Baru saja';
 969 │       }
 970 │ 
 971 │       DuoState.aiChatHistory = [{ role: 'assistant', text: welcomeText, time: timeText }];
 972 │     },
 973 │ 
 974 │     openEditProfileModal() {
 975 │       Router.openDialog('D24');
 976 │     },
 977 │ 
 978 │     handleAvatarUpload(event) {
 979 │       const file = event.target.files && event.target.files[0];
 980 │       if (!file) return;
 981 │       if (!file.type.startsWith('image/')) {
 982 │         this.showToast(DuoState.lang === 'id' ? 'Format file harus berupa gambar' : 'File must be an image');
 983 │         return;
 984 │       }
 985 │       const reader = new FileReader();
 986 │       reader.onload = (e) => {
 987 │         const dataUrl = e.target.result;
 988 │         if (!DuoState.data.currentUser) DuoState.data.currentUser = {};
 989 │         DuoState.data.currentUser.avatarUrl = dataUrl;
 990 │         this.showToast(window.t('photoUpdated') || 'Foto profil berhasil diubah!');
 991 │         if (DuoState.activeDialog === 'D24') {
 992 │           Router.openDialog('D24');
 993 │         } else {
 994 │           Router.renderApp();
 995 │         }
 996 │       };
 997 │       reader.readAsDataURL(file);
 998 │     },
 999 │ 
1000 │     removeAvatarPhoto() {
1001 │       if (DuoState.data.currentUser) {
1002 │         DuoState.data.currentUser.avatarUrl = null;
1003 │       }
1004 │       this.showToast(window.t('photoRemoved') || 'Foto profil dihapus.');
1005 │       if (DuoState.activeDialog === 'D24') {
1006 │         Router.openDialog('D24');
1007 │       } else {
1008 │         Router.renderApp();
1009 │       }
1010 │     },
1011 │ 
1012 │     setAvatarColor(color) {
1013 │       if (DuoState.data.currentUser) {
1014 │         DuoState.data.currentUser.avatarColor = color;
1015 │       }
1016 │       if (DuoState.activeDialog === 'D24') {
1017 │         Router.openDialog('D24');
1018 │       }
1019 │     },
1020 │ 
1021 │     saveUserProfile() {
1022 │       const nameEl = document.getElementById('edit-profile-name');
1023 │       const emailEl = document.getElementById('edit-profile-email');
1024 │       const phoneEl = document.getElementById('edit-profile-phone');
1025 │       const bioEl = document.getElementById('edit-profile-bio');
1026 │       const selectedColorEl = document.querySelector('input[name="edit-avatar-color"]:checked');
1027 │ 
1028 │       const rawName = nameEl ? nameEl.value : '';
1029 │       const newName = Security.sanitizeText(rawName, 30);
1030 │       const newEmail = Security.sanitizeText(emailEl && emailEl.value, 60);
1031 │       const newPhone = Security.sanitizeText(phoneEl && phoneEl.value, 20);
1032 │       const newBio = Security.sanitizeText(bioEl && bioEl.value, 120);
1033 │ 
1034 │       if (!newName) {
1035 │         this.showToast(DuoState.lang === 'id' ? 'Nama tidak boleh kosong!' : 'Name cannot be empty!');
1036 │         return;
1037 │       }
1038 │ 
1039 │       if (!DuoState.data.currentUser) DuoState.data.currentUser = {};
1040 │       DuoState.data.currentUser.name = newName;
1041 │       if (newEmail) DuoState.data.currentUser.email = newEmail;
1042 │       DuoState.data.currentUser.phone = newPhone;
1043 │       DuoState.data.currentUser.bio = newBio;
1044 │       if (selectedColorEl) {
1045 │         DuoState.data.currentUser.avatarColor = Security.sanitizeText(selectedColorEl.value, 15);
1046 │       }
1047 │ 
1048 │       Router.closeDialog();
1049 │       this.showToast(window.t('profileUpdated') || 'Profil berhasil diperbarui!');
1050 │       Router.renderApp();
1051 │     },
1052 │ 
1053 │     renderAiMessages() {
1054 │       const container = document.getElementById('ai-chat-messages');
1055 │       if (!container) return;
1056 │ 
1057 │       container.innerHTML = (DuoState.aiChatHistory || []).map(msg => {
1058 │         const isBot = msg.role === 'assistant';
1059 │         const formattedText = Security.renderSafeMarkdown(msg.text || '');
1060 │ 
1061 │         return `
1062 │           <div class="ai-msg-bubble ${isBot ? 'ai-bubble-bot' : 'ai-bubble-user'}">
1063 │             ${isBot ? '<div class="ai-bubble-avatar"><span class="material-symbols-rounded">auto_awesome</span></div>' : ''}
1064 │             <div class="ai-msg-content">
1065 │               <div class="ai-bubble-text">${formattedText}</div>
1066 │               <span class="ai-msg-time">${Security.escapeHtml(msg.time || '')}</span>
1067 │             </div>
1068 │           </div>
1069 │         `;
1070 │       }).join('');
1071 │       container.scrollTop = container.scrollHeight;
1072 │     },
1073 │ 
1074 │     renderAiQuickChips() {
1075 │       const chipsEl = document.getElementById('ai-quick-chips');
1076 │       if (!chipsEl) return;
1077 │ 
1078 │       const lang = DuoState.lang || 'id';
1079 │       let chips;
1080 │       if (lang === 'su') {
1081 │         chips = [
1082 │           { label: '💡 Tips Nyimpen Artos', query: 'Pasihan tips nyimpen artos dumasar kana pangaluaran sasih ieu' },
1083 │           { label: '⚖️ Sambetan Dimas', query: 'Sabaraha total sambetan anu kedah ditaros ka Dimas?' },
1084 │           { label: '🎯 Target Liburan Bali', query: 'Kumaha kamajuan udagan tabungan Liburan ka Bali?' },
1085 │           { label: '🛒 Tiasa jajan kopi?', query: 'Naha wates dinten ieu aman kanggo mesér kopi?' }
1086 │         ];
1087 │       } else if (lang === 'en') {
1088 │         chips = [
1089 │           { label: '💡 Savings Tips', query: 'Give me smart savings tips based on my spending' },
1090 │           { label: '⚖️ Dimas Debt', query: 'How much does Dimas owe me right now?' },
1091 │           { label: '🎯 Bali Goal', query: 'What is the progress on our Bali Trip goal?' },
1092 │           { label: '🛒 Buy Coffee?', query: 'Is my daily budget safe for extra coffee today?' }
1093 │         ];
1094 │       } else {
1095 │         chips = [
1096 │           { label: '💡 Tips Berhemat', query: 'Beri aku tips berhemat berdasarkan pengeluaran bulan ini' },
1097 │           { label: '⚖️ Cek Hutang Dimas', query: 'Berapa total yang harus ditagih ke Dimas?' },
1098 │           { label: '🎯 Target Liburan Bali', query: 'Bagaimana progres target tabungan Liburan Bali?' },
1099 │           { label: '🛒 Boleh jajan kopi?', query: 'Apakah batas harian saya aman untuk jajan kopi?' }
1100 │         ];
1101 │       }
1102 │ 
1103 │       chipsEl.innerHTML = chips.map(c => `
1104 │         <button type="button" class="ai-quick-chip" onclick="UI.sendAiQuickQuery('${c.query.replace(/'/g, "\\'")}')">
1105 │           ${c.label}
1106 │         </button>
1107 │       `).join('');
1108 │     },
1109 │ 
1110 │     sendAiQuickQuery(query) {
1111 │       const input = document.getElementById('ai-user-input');
1112 │       if (input) input.value = query;
1113 │       this.handleAiSubmit();
1114 │     },
1115 │ 
1116 │     handleAiSubmit() {
1117 │       const input = document.getElementById('ai-user-input');
1118 │       if (!input) return;
1119 │       const text = input.value.trim();
1120 │       if (!text) return;
1121 │ 
1122 │       const now = new Date();
1123 │       const timeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
1124 │ 
1125 │       DuoState.aiChatHistory.push({ role: 'user', text, time: timeStr });
1126 │       input.value = '';
1127 │       this.renderAiMessages();
1128 │ 
1129 │       // Add temporary loading indicator
1130 │       const loadingTimeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
1131 │       const loadingMsg = { role: 'assistant', text: '...', time: loadingTimeStr, isLoading: true };
1132 │       DuoState.aiChatHistory.push(loadingMsg);
1133 │       this.renderAiMessages();
1134 │ 
1135 │       this.generateAiResponse(text).then(botReply => {
1136 │         const idx = DuoState.aiChatHistory.indexOf(loadingMsg);
1137 │         if (idx !== -1) DuoState.aiChatHistory.splice(idx, 1);
1138 │         DuoState.aiChatHistory.push({ role: 'assistant', text: botReply, time: loadingTimeStr });
1139 │         this.renderAiMessages();
1140 │       }).catch(() => {
1141 │         const idx = DuoState.aiChatHistory.indexOf(loadingMsg);
1142 │         if (idx !== -1) DuoState.aiChatHistory.splice(idx, 1);
1143 │         DuoState.aiChatHistory.push({ role: 'assistant', text: 'Maaf, terjadi kendala saat memproses jawaban.', time: loadingTimeStr });
1144 │         this.renderAiMessages();
1145 │       });
1146 │     },
1147 │ 
1148 │     saveSafetyBuffer() {
1149 │       const input = document.getElementById('buffer-amount-input');
1150 │       const raw = input ? input.value : '';
1151 │       const clean = Security.validateAmount(raw, 0, 50000000);
1152 │       if (clean === null) {
1153 │         this.showToast(DuoState.lang === 'id' ? 'Nominal safety buffer tidak valid' : 'Invalid safety buffer amount');
1154 │         return;
1155 │       }
1156 │       DuoState.data.safetyBuffer = clean;
1157 │       Router.closeOverlay();
1158 │       this.showToast(DuoState.lang === 'id' ? `Safety buffer diperbarui: ${formatMoney(clean)}` : `Safety buffer updated: ${formatMoney(clean)}`);
1159 │       Router.renderApp();
1160 │     },
1161 │ 
1162 │     updateSplitPreview(mode, absAmt) {
1163 │       const box = document.getElementById('split-preview-box');
1164 │       if (!box) return;
1165 │       let yourShare = absAmt / 2;
1166 │       let dimasShare = absAmt / 2;
1167 │       if (mode === '60_40') {
1168 │         yourShare = absAmt * 0.6;
1169 │         dimasShare = absAmt * 0.4;
1170 │       } else if (mode === '100_0') {
1171 │         yourShare = 0;
1172 │         dimasShare = absAmt;
1173 │       }
1174 │       box.innerHTML = `
1175 │         <div class="meta-row"><span>Your share:</span><strong>${formatMoney(yourShare)}</strong></div>
1176 │         <div class="meta-row"><span>Dimas's share:</span><strong class="text-teal">${formatMoney(dimasShare)}</strong></div>
1177 │       `;
1178 │     },
1179 │ 
1180 │     applyItemSplit() {
1181 │       Router.closeOverlay();
1182 │       this.showToast('Itemized split saved');
1183 │     },
1184 │ 
1185 │     saveContribution(goalId) {
1186 │       const amtInput = document.getElementById('contrib-amount');
1187 │       const walletSelect = document.getElementById('contrib-wallet');
1188 │       const cleanAmt = parseInt((amtInput ? amtInput.value : '0').replace(/[^0-9]/g, ''), 10) || 0;
1189 │       if (cleanAmt <= 0) {
1190 │         this.showToast(DuoState.lang === 'id' ? 'Nominal kontribusi tidak valid' : 'Invalid contribution amount');
1191 │         return;
1192 │       }
1193 │ 
1194 │       const walletId = walletSelect ? walletSelect.value : 'w_bca';
1195 │       const wallet = DuoState.data.wallets.find(w => w.id === walletId);
1196 │       if (!wallet) {
1197 │         this.showToast(DuoState.lang === 'id' ? 'Dompet sumber tidak ditemukan' : 'Source wallet not found');
1198 │         return;
1199 │       }
1200 │       if (wallet.balance < cleanAmt) {
1201 │         this.showToast(DuoState.lang === 'id' ? `Saldo ${wallet.name} tidak mencukupi` : `Insufficient balance in ${wallet.name}`);
1202 │         return;
1203 │       }
1204 │ 
1205 │       const allGoals = [...(DuoState.data.goals.personal || []), ...(DuoState.data.goals.collab || [])];
1206 │       const goal = allGoals.find(g => g.id === goalId);
1207 │       if (!goal) {
1208 │         this.showToast(DuoState.lang === 'id' ? 'Target tabungan tidak ditemukan' : 'Savings goal not found');
1209 │         return;
1210 │       }
1211 │ 
1212 │       // Double-entry mutation
1213 │       wallet.balance -= cleanAmt;
1214 │       goal.saved += cleanAmt;
1215 │ 
1216 │       // Personal transaction record
1217 │       DuoState.data.transactions.unshift({
1218 │         id: 'tx_' + Date.now(),
1219 │         merchant: `Goal: ${goal.name}`,
1220 │         category: 'Savings & Joint',
1221 │         amount: -Math.abs(cleanAmt),
1222 │         walletId: wallet.id,
1223 │         date: 'Today',
1224 │         shared: false
1225 │       });
1226 │ 
1227 │       DuoState.data.activityLogs.unshift({
1228 │         time: 'Just now',
1229 │         text: `Transferred ${formatMoney(cleanAmt)} from ${wallet.name} to goal "${goal.name}"`
1230 │       });
1231 │ 
1232 │       DuoState.persist();
1233 │       Router.closeOverlay();
1234 │       this.showToast((DuoState.lang === 'id' ? 'Berhasil menabung ' : 'Contributed ') + formatMoney(cleanAmt));
1235 │       Router.renderApp();
1236 │     },
1237 │ 
1238 │     acceptSuggestion(sugId) {
1239 │       const idx = DuoState.data.suggestedToShare.findIndex(s => s.id === sugId);
1240 │       if (idx !== -1) {
1241 │         const s = DuoState.data.suggestedToShare.splice(idx, 1)[0];
1242 │         const absAmt = Math.abs(s.amount);
1243 │         DuoState.data.transactions.unshift({
1244 │           id: 'tx_' + Date.now(),
1245 │           merchant: s.merchant,
1246 │           category: s.category,
1247 │           amount: s.amount,
1248 │           walletId: 'w_bca',
1249 │           date: 'Today',
1250 │           shared: true,
1251 │           split: '50/50',
1252 │           dimasOwes: Math.round(absAmt / 2),
1253 │           isSettled: false
1254 │         });
1255 │         DuoState.data.collabActivity.unshift({
1256 │           id: 'ca_' + Date.now(),
1257 │           merchant: s.merchant,
1258 │           category: s.category,
1259 │           amount: s.amount,
1260 │           wallet: 'Joint BCA',
1261 │           date: 'Today',
1262 │           actor: 'Rina',
1263 │           type: 'shared_rina',
1264 │           owesText: `Dimas owes Rina ${formatMoney(Math.round(absAmt / 2))}`
1265 │         });
1266 │         this.showToast('Shared with Dimas (50/50)');
1267 │         Router.closeOverlay();
1268 │         Router.renderApp();
1269 │       }
1270 │     },
1271 │ 
1272 │     dismissSuggestion(sugId) {
1273 │       DuoState.data.suggestedToShare = DuoState.data.suggestedToShare.filter(s => s.id !== sugId);
1274 │       const el = document.getElementById('sug-' + sugId);
1275 │       if (el) el.remove();
1276 │       this.showToast('Marked as private');
1277 │     },
1278 │ 
1279 │     executeTransfer() {
1280 │       const amtInput = document.getElementById('transfer-amount');
1281 │       const fromId = document.getElementById('transfer-from') ? document.getElementById('transfer-from').value : null;
1282 │       const toId = document.getElementById('transfer-to') ? document.getElementById('transfer-to').value : null;
1283 │       const cleanAmt = parseInt((amtInput ? amtInput.value : '0').replace(/[^0-9]/g, ''), 10) || 0;
1284 │ 
1285 │       if (cleanAmt <= 0) {
1286 │         this.showToast(DuoState.lang === 'id' ? 'Nominal transfer tidak valid' : 'Invalid transfer amount');
1287 │         return;
1288 │       }
1289 │       if (fromId === toId) {
1290 │         this.showToast(DuoState.lang === 'id' ? 'Dompet asal dan tujuan tidak boleh sama' : 'Source and destination cannot be identical');
1291 │         return;
1292 │       }
1293 │ 
1294 │       const fromW = DuoState.data.wallets.find(w => w.id === fromId);
1295 │       const toW = DuoState.data.wallets.find(w => w.id === toId);
1296 │ 
1297 │       if (!fromW || !toW) {
1298 │         this.showToast(DuoState.lang === 'id' ? 'Dompet tidak valid' : 'Invalid wallets');
1299 │         return;
1300 │       }
1301 │       if (fromW.balance < cleanAmt) {
1302 │         this.showToast(DuoState.lang === 'id' ? `Saldo ${fromW.name} tidak mencukupi` : `Insufficient balance in ${fromW.name}`);
1303 │         return;
1304 │       }
1305 │ 
1306 │       fromW.balance -= cleanAmt;
1307 │       toW.balance += cleanAmt;
1308 │ 
1309 │       // Personal transaction record if moving personal funds
1310 │       DuoState.data.transactions.unshift({
1311 │         id: 'tx_' + Date.now(),
1312 │         merchant: `Transfer to ${toW.name}`,
1313 │         category: 'Transfer',
1314 │         amount: -Math.abs(cleanAmt),
1315 │         walletId: fromW.id,
1316 │         date: 'Today',
1317 │         shared: false
1318 │       });
1319 │ 
1320 │       DuoState.data.activityLogs.unshift({
1321 │         time: 'Just now',
1322 │         text: `Transferred ${formatMoney(cleanAmt)} from ${fromW.name} to ${toW.name}`
1323 │       });
1324 │ 
1325 │       DuoState.persist();
1326 │       Router.closeOverlay();
1327 │       this.showToast((DuoState.lang === 'id' ? 'Transfer berhasil: ' : 'Transferred ') + formatMoney(cleanAmt));
1328 │       Router.renderApp();
1329 │     },
1330 │ 
1331 │     quickAddExpense() {
1332 │       const amtEl = document.getElementById('quick-amt');
1333 │       const merchEl = document.getElementById('quick-merchant');
1334 │       const cleanAmt = parseInt((amtEl ? amtEl.value : '0').replace(/[^0-9]/g, ''), 10) || 50000;
1335 │       const merch = (merchEl && merchEl.value.trim()) || 'Quick Expense';
1336 │ 
1337 │       DuoState.data.transactions.unshift({
1338 │         id: 'tx_' + Date.now(),
1339 │         merchant: merch,
1340 │         category: 'Food & Drinks',
1341 │         amount: -Math.abs(cleanAmt),
1342 │         walletId: 'w_bca',
1343 │         date: 'Today',
1344 │         shared: false
1345 │       });
1346 │       const w = DuoState.data.wallets.find(wallet => wallet.id === 'w_bca');
1347 │       if (w) w.balance -= cleanAmt;
1348 │ 
1349 │       Router.closeOverlay();
1350 │       this.showToast('Added ' + merch);
1351 │       Router.renderApp();
1352 │     },
1353 │ 
1354 │     deleteBudget(budgetId) {
1355 │       DuoState.data.budgets.personal = DuoState.data.budgets.personal.filter(b => b.id !== budgetId);
1356 │       DuoState.data.budgets.collab = DuoState.data.budgets.collab.filter(b => b.id !== budgetId);
1357 │       Router.closeDialog();
1358 │       this.showToast('Budget deleted');
1359 │       Router.navigate('S19');
1360 │     },
1361 │ 
1362 │     deleteGoal(goalId) {
1363 │       DuoState.data.goals.personal = DuoState.data.goals.personal.filter(g => g.id !== goalId);
1364 │       DuoState.data.goals.collab = DuoState.data.goals.collab.filter(g => g.id !== goalId);
1365 │       Router.closeDialog();
1366 │       this.showToast('Goal deleted');
1367 │       Router.navigate('S22');
1368 │     },
1369 │ 
1370 │     unlinkPartner() {
1371 │       DuoState.data.collabSpace.partnerJoined = false;
1372 │       DuoState.data.collabSpace.active = false;
1373 │       Router.closeDialog();
1374 │       this.showToast('Partner unlinked');
1375 │       Router.navigate('S12');
1376 │     },
1377 │ 
1378 │     clearAuditLog() {
1379 │       DuoState.data.activityLogs = [];
1380 │       Router.closeDialog();
1381 │       this.showToast('Audit trail cleared');
1382 │       Router.renderApp();
1383 │     },
1384 │ 
1385 │     markBillPaid(billId) {
1386 │       const allBills = [...(DuoState.data.bills.personal || []), ...(DuoState.data.bills.collab || [])];
1387 │       const bill = allBills.find(b => b.id === billId);
1388 │       if (bill) {
1389 │         bill.status = 'Paid';
1390 │         const w = DuoState.data.wallets.find(wallet => wallet.id === (bill.wallet || 'w_bca'));
1391 │         if (w) w.balance -= bill.amount;
1392 │       }
1393 │       Router.closeDialog();
1394 │       this.showToast('Bill marked as paid');
1395 │       Router.renderApp();
1396 │     },
1397 │ 
1398 │     unshareTransaction(txId) {
1399 │       const tx = DuoState.data.transactions.find(t => t.id === txId);
1400 │       if (tx) {
1401 │         tx.shared = false;
1402 │         tx.dimasOwes = 0;
1403 │       }
1404 │       Router.closeDialog();
1405 │       this.showToast('Transaction is now private');
1406 │       Router.renderApp();
1407 │     },
1408 │ 
1409 │     deleteWallet(walletId) {
1410 │       DuoState.data.wallets = DuoState.data.wallets.filter(w => w.id !== walletId);
1411 │       Router.closeDialog();
1412 │       this.showToast('Wallet deleted');
1413 │       Router.navigate('S34');
1414 │     },
1415 │ 
1416 │     updateDefaultSplit() {
1417 │       const select = document.getElementById('default-split-select');
1418 │       if (select) DuoState.data.collabSpace.defaultSplit = select.value;
1419 │       Router.closeDialog();
1420 │       this.showToast('Default split updated');
1421 │       Router.renderApp();
1422 │     },
1423 │ 
1424 │     createBudget() {
1425 │       const catEl = document.getElementById('new-budget-cat');
1426 │       const limitEl = document.getElementById('new-budget-limit');
1427 │       const cat = catEl ? catEl.value : 'Other';
1428 │       const cleanLimit = parseInt((limitEl ? limitEl.value : '0').replace(/[^0-9]/g, ''), 10) || 500000;
1429 │ 
1430 │       DuoState.data.budgets.personal.push({
1431 │         id: 'b_' + Date.now(),
1432 │         category: cat,
1433 │         limit: cleanLimit,
1434 │         spent: 0,
1435 │         icon: 'pie_chart'
1436 │       });
1437 │       this.showToast('Budget created');
1438 │       Router.navigate('S19');
1439 │     },
1440 │ 
1441 │     createGoal() {
1442 │       const nameEl = document.getElementById('new-goal-name');
1443 │       const targetEl = document.getElementById('new-goal-target');
1444 │       const dateEl = document.getElementById('new-goal-date');
1445 │       const name = (nameEl && nameEl.value.trim()) || 'New Goal';
1446 │       const target = parseInt((targetEl ? targetEl.value : '0').replace(/[^0-9]/g, ''), 10) || 1000000;
1447 │       const dueDate = (dateEl && dateEl.value) || 'No deadline';
1448 │ 
1449 │       DuoState.data.goals.personal.push({
1450 │         id: 'g_' + Date.now(),
1451 │         name,
1452 │         target,
1453 │         saved: 0,
1454 │         dueDate,
1455 │         status: 'On track',
1456 │         monthlyNeeded: Math.round(target / 6),
1457 │         icon: 'flag'
1458 │       });
1459 │       this.showToast('Goal saved');
1460 │       Router.navigate('S22');
1461 │     },
1462 │ 
1463 │     createWallet() {
1464 │       const nameEl = document.getElementById('new-wallet-name');
1465 │       const typeEl = document.getElementById('new-wallet-type');
1466 │       const balEl = document.getElementById('new-wallet-balance');
1467 │       const scopeEl = document.getElementById('new-wallet-scope');
1468 │ 
1469 │       const name = (nameEl && nameEl.value.trim()) || 'New Wallet';
1470 │       const type = typeEl ? typeEl.value : 'Bank';
1471 │       const balance = parseInt((balEl ? balEl.value : '0').replace(/[^0-9]/g, ''), 10) || 0;
1472 │       const scope = scopeEl ? scopeEl.value : 'personal';
1473 │ 
1474 │       DuoState.data.wallets.push({
1475 │         id: 'w_' + Date.now(),
1476 │         name,
1477 │         type,
1478 │         balance,
1479 │         scope,
1480 │         icon: type === 'Cash' ? 'payments' : (type === 'E-wallet' ? 'account_balance_wallet' : 'account_balance')
1481 │       });
1482 │       this.showToast('Wallet created');
1483 │       Router.navigate('S34');
1484 │     },
1485 │ 
1486 │     clearNotifs() {
1487 │       const list = document.querySelector('.notif-list');
1488 │       if (list) list.innerHTML = '<p class="text-sm text-secondary text-center py-4">No notifications.</p>';
1489 │       this.showToast('Notifications cleared');
1490 │     },
1491 │     executeAiAction(action) {
1492 │       if (!action || !action.parameters) return false;
1493 │       const params = action.parameters;
1494 │ 
1495 │       if (action.action === 'record_transaction') {
1496 │         const amt = Math.abs(Number(params.amount) || 0);
1497 │         if (!amt) return false;
1498 │         const wallet = DuoState.data.wallets.find(w => w.id === params.wallet_id) || DuoState.data.wallets[0];
1499 │         const category = params.category || 'Shopping';
1500 │         const merchant = params.merchant || 'Pengeluaran AI';
1501 │         const isShared = !!params.shared;
1502 │ 
1503 │         if (wallet && wallet.balance >= amt) {
1504 │           wallet.balance -= amt;
1505 │         }
1506 │ 
1507 │         DuoState.data.transactions.unshift({
1508 │           id: 'tx_' + Date.now(),
1509 │           merchant: merchant,
1510 │           category: category,
1511 │           amount: -amt,
1512 │           walletId: wallet ? wallet.id : 'w_bca',
1513 │           date: 'Today',
1514 │           shared: isShared,
1515 │           split: isShared ? '50/50' : null,
1516 │           dimasOwes: isShared ? Math.round(amt / 2) : 0,
1517 │           isSettled: false
1518 │         });
1519 │         if (DuoState.persist) DuoState.persist();
1520 │         return true;
1521 │       }
1522 │ 
1523 │       if (action.action === 'record_collab_expense') {
1524 │         const amt = Math.abs(Number(params.amount) || 0);
1525 │         if (!amt) return false;
1526 │         const merchant = params.merchant || 'Belanja Bersama';
1527 │         const category = params.category || 'Food & Drinks';
1528 │         const dimasOwes = Number(params.dimas_owes) || Math.round(amt / 2);
1529 │ 
1530 │         DuoState.data.transactions.unshift({
1531 │           id: 'tx_' + Date.now(),
1532 │           merchant: merchant,
1533 │           category: category,
1534 │           amount: -amt,
1535 │           walletId: 'w_bca',
1536 │           date: 'Today',
1537 │           shared: true,
1538 │           split: params.split_ratio || '50/50',
1539 │           dimasOwes: dimasOwes,
1540 │           isSettled: false
1541 │         });
1542 │ 
1543 │         DuoState.data.collabActivity.unshift({
1544 │           id: 'ca_' + Date.now(),
1545 │           merchant: merchant,
1546 │           category: category,
1547 │           amount: -amt,
1548 │           wallet: 'Rina Personal',
1549 │           date: 'Today',
1550 │           actor: params.paid_by || 'Rina',
1551 │           type: 'shared_rina',
1552 │           owesText: `Dimas owes Rina ${formatMoney(dimasOwes)}`
1553 │         });
1554 │         if (DuoState.persist) DuoState.persist();
1555 │         return true;
1556 │       }
1557 │ 
1558 │       if (action.action === 'record_income') {
1559 │         const amt = Math.abs(Number(params.amount) || 0);
1560 │         if (!amt) return false;
1561 │         const wallet = DuoState.data.wallets.find(w => w.id === params.wallet_id) || DuoState.data.wallets[0];
1562 │         if (wallet) wallet.balance += amt;
1563 │         DuoState.data.transactions.unshift({
1564 │           id: 'tx_' + Date.now(),
1565 │           merchant: params.source || 'Pemasukan',
1566 │           category: 'Salary',
1567 │           amount: amt,
1568 │           walletId: wallet ? wallet.id : 'w_bca',
1569 │           date: 'Today',
1570 │           shared: false
1571 │         });
1572 │         if (DuoState.persist) DuoState.persist();
1573 │         return true;
1574 │       }
1575 │       return false;
1576 │     },
1577 │ 
1578 │ 
1579 │     async generateAiResponse(userQuery) {
1580 │       const q = userQuery.toLowerCase();
1581 │       const lang = DuoState.lang || 'id';
1582 │       const isId = lang === 'id';
1583 │       const isSu = lang === 'su';
1584 │       const pBal = DuoState.getPersonalBalance();
1585 │       const cBal = DuoState.getCollabBalance();
1586 │       const debt = DuoState.getSettleUpTotal();
1587 │       const safeDaily = DuoState.getSafeToSpendDaily ? DuoState.getSafeToSpendDaily() : 180000;
1588 │       const spentBudget = (DuoState.data.budgets && DuoState.data.budgets.personal ? DuoState.data.budgets.personal : []).reduce((s, b) => s + (b.spent || 0), 0);
1589 │       const daysLeft = 8;
1590 │ 
1591 │       // Ambil user aktif untuk aturan isolasi data privasi
1592 │       const currentUser = (window.DuoAuth && DuoAuth.getCurrentUser()) || (DuoState.data && DuoState.data.currentUser) || { name: 'Rina', role: 'user' };
1593 │       const currentUserName = currentUser.name || 'Rina';
1594 │       const isDimas = currentUserName.toLowerCase().includes('dimas');
1595 │       const partnerName = isDimas ? 'Rina' : 'Dimas';
1596 │ 
1597 │       // 1. Coba koneksi ke Ollama runtime (duoai-copilot via /api/chat)
1598 │       // Default '' = same-origin: saat deploy Docker, nginx mem-proxy /api -> ollama dan /rag -> layanan RAG
1599 │       const defaultTunnel = '';
1600 │       const ollamaEndpoint = (localStorage.getItem('duoai_endpoint') || defaultTunnel).replace(/\/+$/, '');
1601 │ 
1602 │       // Ambil mode cakupan pengetahuan AI (default: Full Knowledge Base)
1603 │       const isAppOnly = localStorage.getItem('duoai_app_only') === 'true';
1604 │       // Ambil mode inferensi mesin AI: 'hybrid' (RAG + Model) atau 'model_only' (Direct State & Fine-Tuned Model)
1605 │       const aiEngine = localStorage.getItem('duoai_engine_mode') || 'hybrid';
1606 │       const isRagActive = aiEngine !== 'model_only';
1607 │ 
1608 │       // Pre-guard mode Khusus DuoWallet: tolak segera topik di luar domain aplikasi
1609 │       const isOffDomainForAppOnly = /(cuti|krs|presiden|kampus|kuliah|dosen|semester|dekan|kaprodi|skripsi|rektor|sks)/i.test(q);
1610 │       if (isAppOnly && isOffDomainForAppOnly) {
1611 │         return 'Maaf, saat ini saya berada dalam Mode Khusus DuoWallet, sehingga hanya dapat melayani pengelolaan keuangan dan fitur aplikasi DuoWallet. Silakan alihkan ke Mode Full Knowledge Base jika ingin menanyakan dokumen lainnya.';
1612 │       }
1613 │ 
1614 │       // Deteksi kueri spesifik hutang Dimas / Settle Up agar respons state selalu 100% presisi
1615 │       const isAskingDimasDebt = /(hutang\s*dimas|tagih(an)?\s*dimas|dimas\s*ngutang|dimas\s*owes|sambetan\s*dimas|dimas\s*ke\s*rina|piutang\s*dimas|hutang\s*(saya|aku)\s*ke\s*rina)/i.test(q) ||
1616 │         (q.includes('dimas') && (q.includes('hutang') || q.includes('tagih') || q.includes('settle') || q.includes('sambetan') || q.includes('piutang'))) ||
1617 │         (isDimas && (q.includes('hutang') || q.includes('sambetan')) && (q.includes('rina') || q.includes('saya') || q.includes('abdi')));
1618 │       
1619 │       const debtStatusPromptText = isDimas
1620 │         ? `Anda (Dimas) saat ini berhutang kepada Rina sebesar ${formatMoney(debt)} dari 4 transaksi split bersama (status: menunggu pelunasan).`
1621 │         : `Dimas saat ini berhutang kepada Anda (${currentUserName}) sebesar ${formatMoney(debt)} dari 4 transaksi split bersama (status: piutang aktif yang belum dilunasi Dimas).`;
1622 │ 
1623 │       const ctrl = new AbortController();
1624 │ 
1625 │       // 0. RAG: ambil konteks dokumentasi DuoWallet & knowledge base jika RAG aktif
1626 │       let ragContext = '';
1627 │       if (isRagActive) {
1628 │         try {
1629 │           const rCtrl = new AbortController();
1630 │           const rTid = setTimeout(() => rCtrl.abort(), 15000);
1631 │           const ragEndpoint = (ollamaEndpoint && !ollamaEndpoint.includes('localhost:11434'))
1632 │             ? `${ollamaEndpoint}/rag/query`
1633 │             : '/rag/query';
1634 │           const rRes = await fetch(ragEndpoint, {
1635 │             method: 'POST',
1636 │             headers: { 'Content-Type': 'application/json' },
1637 │             body: JSON.stringify({ query: userQuery, top_k: 5 }),
1638 │             signal: rCtrl.signal
1639 │           });
1640 │           clearTimeout(rTid);
1641 │           if (rRes.ok) {
1642 │             const rData = await rRes.json();
1643 │             if (isAppOnly) {
1644 │               // Dalam Mode Khusus DuoWallet: filter ketat agar HANYA dokumen duowallet-panduan.md yang masuk ke prompt
1645 │               if (Array.isArray(rData.sources)) {
1646 │                 const hasAppHit = rData.sources.some(s => (s.source || '').includes('duowallet'));
1647 │                 if (hasAppHit && rData.context) {
1648 │                   const parts = rData.context.split('\n\n---\n\n').filter(p => !p.toLowerCase().includes('cuti') && !p.toLowerCase().includes('krs') && !p.toLowerCase().includes('presiden'));
1649 │                   ragContext = parts.join('\n\n---\n\n');
1650 │                 } else {
1651 │                   ragContext = '';
1652 │                 }
1653 │               }
1654 │             } else {
1655 │               if (rData.context) ragContext = String(rData.context);
1656 │             }
1657 │           }
1658 │         } catch (e) { /* RAG offline / bukan same-origin: abaikan */ }
1659 │       }
1660 │ 
1661 │       // Interceptor deterministic jika kueri spesifik menanyakan hutang Dimas / Settle Up
1662 │       if (isAskingDimasDebt) {
1663 │         if (isSu) {
1664 │           return isDimas
1665 │             ? `Anjeun (Dimas) gaduh sambetan ka Rina sajumlah **${formatMoney(debt)}** tina 4 transaksi patungan anu teu acan réngsé (lunas).`
1666 │             : `Dimas ayeuna gaduh sambetan ka anjeun sajumlah **${formatMoney(debt)}** tina 4 transaksi babarengan (split 50/50) anu teu acan réngsé. Mangga tiasa ditaros atanapi pencet Settle Up dina menu Collab Space!`;
1667 │         }
1668 │         if (isId) {
1669 │           return isDimas
1670 │             ? `Anda (Dimas) saat ini berhutang kepada Rina sebesar **${formatMoney(debt)}** dari 4 transaksi split bersama yang belum diselesaikan.`
1671 │             : `Dimas saat ini berhutang sebesar **${formatMoney(debt)}** kepada Anda (${currentUserName}) dari 4 transaksi split 50/50 yang belum dilunasi. Anda dapat menagihnya atau membuka menu Collab Space untuk menekan tombol Settle Up!`;
1672 │         }
1673 │         return isDimas
1674 │           ? `You (Dimas) currently owe Rina **${formatMoney(debt)}** from 4 unsettled shared transactions.`
1675 │           : `Dimas currently owes you **${formatMoney(debt)}** from 4 unsettled shared split (50/50) expenses. You can tap Settle Up in Collab Space to balance it!`;
1676 │       }
1677 │ 
1678 │       try {
1679 │         let sysPrompt = '';
1680 │         if (isAppOnly) {
1681 │           sysPrompt = `Anda adalah DuoAI, asisten pintar serbabisa di aplikasi DuoWallet.
1682 │ Sesi pengguna yang sedang aktif saat ini adalah: "${currentUserName}".
1683 │ INFORMASI ANGGARAN & KEUANGAN KHUSUS ${currentUserName.toUpperCase()}:
1684 │ - Saldo Akun Pribadi ${currentUserName}: ${formatMoney(pBal)}
1685 │ - Anggaran Terpakai ${currentUserName}: ${formatMoney(spentBudget)}
1686 │ - Kas Bersama (Collab Space): ${formatMoney(cBal)}
1687 │ - Safe-to-Spend ${currentUserName}: ${formatMoney(safeDaily)}/hari (${daysLeft} hari tersisa bulan ini)
1688 │ - Status Hutang / Settle Up: ${debtStatusPromptText}
1689 │ 
1690 │ ATURAN PRIVASI & ISOLASI DATA (SANGAT KETAT):
1691 │ 1. Terkait data keuangan, Anda HANYA boleh membeberkan saldo/pengeluaran milik "${currentUserName}" dan Kas Bersama (DILARANG membocorkan rincian saldo pribadi "${partnerName}").
1692 │ 2. Jika pengguna menanyakan hutang Dimas, piutang, atau status settle up, jawablah secara tegas mengacu pada angka Status Hutang / Settle Up di atas (${formatMoney(debt)}).
1693 │ 3. Jika pengguna berniat mencatat transaksi atau patungan, kembalikan JSON action (record_transaction / record_collab_expense / record_income).
1694 │ 
1695 │ MODE OPERASIONAL: MODE KHUSUS DUOWALLET (APP ONLY).
1696 │ - Anda HANYA diizinkan menjawab pertanyaan seputar fitur, keuangan, dan panduan DuoWallet.
1697 │ - Jika pengguna menanyakan hal lain (seperti SOP akademik kampus, KRS, cuti kuliah, riwayat presiden, atau topik umum di luar DuoWallet), Anda WAJIB menolak dengan sopan:
1698 │   "Maaf, saat ini saya berada dalam Mode Khusus DuoWallet, sehingga hanya dapat melayani pengelolaan keuangan dan fitur aplikasi DuoWallet. Silakan alihkan ke Mode Full Knowledge Base jika ingin menanyakan dokumen lainnya."`;
1699 │           if (ragContext) {
1700 │             sysPrompt += `\n\nKONTEKS PANDUAN DUOWALLET:\n${ragContext}`;
1701 │           }
1702 │         } else {
1703 │           sysPrompt = `Anda adalah DuoAI, asisten pintar serbabisa di aplikasi DuoWallet yang menguasai manajemen finansial, teknologi, dan seluruh pengetahuan resmi di knowledge base.
1704 │ Sesi pengguna yang sedang aktif saat ini adalah: "${currentUserName}".
1705 │ INFORMASI ANGGARAN & KEUANGAN KHUSUS ${currentUserName.toUpperCase()}:
1706 │ - Saldo Akun Pribadi ${currentUserName}: ${formatMoney(pBal)}
1707 │ - Anggaran Terpakai ${currentUserName}: ${formatMoney(spentBudget)}
1708 │ - Kas Bersama (Collab Space): ${formatMoney(cBal)}
1709 │ - Safe-to-Spend ${currentUserName}: ${formatMoney(safeDaily)}/hari (${daysLeft} hari tersisa bulan ini)
1710 │ - Status Hutang / Settle Up: ${debtStatusPromptText}
1711 │ 
1712 │ ATURAN PRIVASI & ISOLASI DATA (SANGAT KETAT):
1713 │ 1. Terkait data keuangan, Anda HANYA boleh membeberkan saldo/pengeluaran milik "${currentUserName}" dan Kas Bersama (DILARANG membocorkan rincian saldo pribadi "${partnerName}").
1714 │ 2. Jika pengguna menanyakan hutang Dimas, piutang, atau status settle up, jawablah secara tegas mengacu pada angka Status Hutang / Settle Up di atas (${formatMoney(debt)}). JANGAN menggunakan contoh angka lain yang mungkin ada pada dokumen knowledge base!
1715 │ 3. Jika pengguna berniat mencatat transaksi atau patungan, kembalikan JSON action (record_transaction / record_collab_expense / record_income).
1716 │ 4. Anda mengacu pada ATURAN BAKU (rules.md): Anda melayani pengelolaan DuoWallet DAN seluruh dokumen resmi di Knowledge Base (seperti SOP pendaftaran KRS online, SOP permohonan cuti akademik, riwayat Presiden RI, dll.).
1717 │ 5. KECERDASAN, GAYA BAHASA & KEPATUHAN INSTRUKSI (SANGAT PENTING):
1718 │    - Jawablah secara CERDAS, TEPAT, LUGAS, dan NATURAL layaknya asisten manusia yang pintar.
1719 │    - DILARANG menggunakan kalimat pembuka kaku/robotik seperti "Menurut konteks pengetahuan yang tersedia", "Berdasarkan informasi di Knowledge Base", atau semacamnya. Langsung berikan jawaban intinya!
1720 │    - PATUHI SECARA KETAT BATASAN JUMLAH/RENTANG PENGGUNA. Contoh: jika diminta mengurutkan "presiden ke 1 sampai 7", berhenti tepat di nomor 7 (Joko Widodo) dan DILARANG KERAS menyertakan presiden ke-8 (Prabowo)!
1721 │    - Jika pengguna menanyakan dua hal sekaligus dalam satu kalimat (misal: "siapa presiden saat ini dan yang kedua"), jawab KEDUA pertanyaan tersebut secara lengkap dan benar (Presiden saat ini: Prabowo Subianto; Presiden kedua: Soeharto). Jangan tertukar nomor urutnya!
1722 │ 6. Jika pengguna bertanya hal di luar DuoWallet dan TIDAK ADA di konteks knowledge base (misal: resep masakan acak, gosip selebriti, ramalan bintang), tolak dengan sopan sesuai rules.md:
1723 │    "Maaf, sebagai asisten DuoAI, saya difokuskan untuk membantu pengelolaan keuangan DuoWallet serta informasi resmi yang tersedia di knowledge base kami. Ada hal seputar keuangan atau panduan aplikasi yang bisa saya bantu?"`;
1724 │           if (ragContext) {
1725 │             sysPrompt += `\n\nKONTEKS PENGETAHUAN / KNOWLEDGE BASE (Gunakan informasi faktual berikut sebagai rujukan utama):\n${ragContext}`;
1726 │           }
1727 │         }
1728 │ 
1729 │         // Siapkan riwayat percakapan multi-turn (maksimal 4 interaksi terakhir) agar AI memahami konteks tindak lanjut
1730 │         const chatMessages = [{ role: 'system', content: sysPrompt }];
1731 │         if (Array.isArray(DuoState.aiChatHistory)) {
1732 │           const recent = DuoState.aiChatHistory
1733 │             .filter(m => !m.isLoading && m.text && m.text !== '...' && !m.text.includes('Halo Rina! 👋'))
1734 │             .slice(-4);
1735 │           for (const m of recent) {
1736 │             chatMessages.push({
1737 │               role: m.role === 'assistant' ? 'assistant' : 'user',
1738 │               content: String(m.text)
1739 │             });
1740 │           }
1741 │         }
1742 │         // Pastikan pesan terakhir adalah userQuery saat ini
1743 │         if (chatMessages.length === 1 || chatMessages[chatMessages.length - 1].content !== userQuery) {
1744 │           chatMessages.push({ role: 'user', content: userQuery });
1745 │         }
1746 │ 
1747 │         // Timeout 120s untuk memberi waktu proses inferensi model lokal
1748 │         const tid = setTimeout(() => ctrl.abort(), 120000);
1749 │         const res = await fetch(`${ollamaEndpoint}/api/chat`, {
1750 │           method: 'POST',
1751 │           headers: { 'Content-Type': 'application/json' },
1752 │           body: JSON.stringify({
1753 │             model: 'duoai-copilot',
1754 │             messages: chatMessages,
1755 │             stream: false,
1756 │             options: { temperature: 0.1 }
1757 │           }),
1758 │           signal: ctrl.signal
1759 │         });
1760 │         clearTimeout(tid);
1761 │ 
1762 │         if (res.ok) {
1763 │           const data = await res.json();
1764 │           const raw = ((data.message && data.message.content) || data.response || '').trim();
1765 │           const jsonMatch = raw.match(/```json\s*([\s\S]*?)\s*```/) || raw.match(/\{[\s\S]*"action"[\s\S]*\}/);
1766 │           if (jsonMatch) {
1767 │             try {
1768 │               const act = JSON.parse(jsonMatch[1] || jsonMatch[0]);
1769 │               // Validasi dan normalisasi amount dari AI jika string
1770 │               if (act.parameters && act.parameters.amount) {
1771 │                 let a = act.parameters.amount;
1772 │                 if (typeof a === 'string') {
1773 │                   const m = a.match(/(\d+[\d.,]*)\s*(rb|k|ribu|jt|juta)?/i);
1774 │                   if (m) {
1775 │                     let num = parseFloat(m[1].replace(/\./g, '').replace(/,/g, '.')) || 0;
1776 │                     const u = (m[2] || '').toLowerCase();
1777 │                     if (u === 'rb' || u === 'k' || u === 'ribu') num *= 1000;
1778 │                     else if (u === 'jt' || u === 'juta') num *= 1000000;
1779 │                     act.parameters.amount = Math.round(num);
1780 │                   } else {
1781 │                     act.parameters.amount = parseFloat(a.replace(/[^0-9]/g, '')) || 0;
1782 │                   }
1783 │                 }
1784 │               }
1785 │               if (this.executeAiAction(act)) {
1786 │                 if (window.Router && Router.current) Router.navigate(Router.current);
1787 │                 return act.user_feedback || 'Transaksi berhasil dicatat ke DuoWallet!';
1788 │               }
1789 │             } catch (err) {}
1790 │           }
1791 │           if (raw) return raw;
1792 │         }
1793 │       } catch (e) {
1794 │         // Fallback offline jika Ollama offline / timeout
1795 │       }
1796 │ 
1797 │       // 2. Offline Rule-Based Action Matcher (CRISP-DM Graceful Degradation)
1798 │       const isExpenseIntent = /(beli|jajan|bayar|pesen|makan|checkout|order|ngopi|tumbas)/i.test(q);
1799 │       const isCollabIntent = /(split|patungan|sama dimas|bareng dimas|kas bersama|bagi dua|50:50|50\/50)/i.test(q);
1800 │       const isIncomeIntent = /(gaji|masuk saldo|terima|dapet uang|freelance|bonus)/i.test(q);
1801 │ 
1802 │       // Ekstraksi nominal (contoh: 25rb, 25k, 25.000, 25000, 1.5jt)
1803 │       let parsedAmount = 0;
1804 │       const nominalMatch = q.match(/(\d+[\d.,]*)\s*(rb|ribu|k|jt|juta|m)?\b/i);
1805 │       if (nominalMatch) {
1806 │         let numStr = nominalMatch[1].replace(/\./g, '').replace(/,/g, '.');
1807 │         let baseNum = parseFloat(numStr) || 0;
1808 │         const unit = (nominalMatch[2] || '').toLowerCase();
1809 │         if (unit === 'rb' || unit === 'ribu' || unit === 'k') {
1810 │           baseNum = baseNum * 1000;
1811 │         } else if (unit === 'jt' || unit === 'juta' || unit === 'm') {
1812 │           baseNum = baseNum * 1000000;
1813 │         }
1814 │         parsedAmount = Math.round(baseNum);
1815 │       }
1816 │ 
1817 │       // Ekstraksi Dompet
1818 │       let targetWallet = 'w_gopay';
1819 │       if (/bca|debit|bank/i.test(q)) targetWallet = 'w_bca';
1820 │       else if (/tunai|cash|dompet fisik/i.test(q)) targetWallet = 'w_cash';
1821 │       else if (/joint|kas bersama|rekening bersama/i.test(q)) targetWallet = 'w_joint_bca';
1822 │ 
1823 │       // Ekstraksi Merchant / Keterangan Belanja
1824 │       let merchantName = 'Pengeluaran';
1825 │       const cleanMerch = userQuery
1826 │         .replace(/^(tadi|barusan|tolong|coba|mohon)?\s*(beli|jajan|bayar|pesen|makan|ngopi|order)\s+/i, '')
1827 │         .replace(/\s+(sebesar|senilai)?\s*\d+.*$/i, '')
1828 │         .replace(/\s+(pake|pakai|via|lewat|dari)\s+.*$/i, '')
1829 │         .trim();
1830 │       if (cleanMerch && cleanMerch.length > 1) {
1831 │         merchantName = cleanMerch.charAt(0).toUpperCase() + cleanMerch.slice(1);
1832 │       } else {
1833 │         merchantName = 'Belanja Harian';
1834 │       }
1835 │ 
1836 │       // Eksekusi mutasi jika intent pengeluaran terdeteksi
1837 │       if (parsedAmount > 0 && (isExpenseIntent || isCollabIntent)) {
1838 │         if (isCollabIntent) {
1839 │           const collabAct = {
1840 │             action: 'record_collab_expense',
1841 │             parameters: {
1842 │               merchant: merchantName,
1843 │               amount: parsedAmount,
1844 │               category: 'Food & Drinks',
1845 │               wallet_id: targetWallet,
1846 │               split_type: '50:50',
1847 │               paid_by: 'Rina'
1848 │             },
1849 │             user_feedback: `Transaksi patungan ${merchantName} sebesar ${formatMoney(parsedAmount)} berhasil dicatat (split 50:50 dengan Dimas).`
1850 │           };
1851 │           if (this.executeAiAction(collabAct)) {
1852 │             if (window.Router && Router.current) Router.navigate(Router.current);
1853 │             return collabAct.user_feedback;
1854 │           }
1855 │         } else {
1856 │           let category = 'Food & Drinks';
1857 │           if (/grab|gojek|ojol|bensin|parkir|tol/i.test(q)) category = 'Transport';
1858 │           else if (/superindo|indomaret|alfamart|sayur|pasar|sembako/i.test(q)) category = 'Groceries';
1859 │           else if (/listrik|pln|wifi|indihome|pulsa|paket data/i.test(q)) category = 'Bills';
1860 │           else if (/baju|sepatu|uniqlo|shopee|tokopedia/i.test(q)) category = 'Shopping';
1861 │           else if (/obat|apotek|dokter|klinik/i.test(q)) category = 'Health';
1862 │ 
1863 │           const txAct = {
1864 │             action: 'record_transaction',
1865 │             parameters: {
1866 │               merchant: merchantName,
1867 │               amount: parsedAmount,
1868 │               category: category,
1869 │               wallet_id: targetWallet,
1870 │               shared: false
1871 │             },
1872 │             user_feedback: `Transaksi ${merchantName} senilai ${formatMoney(parsedAmount)} berhasil dicatat ke ${targetWallet === 'w_gopay' ? 'GoPay' : targetWallet === 'w_bca' ? 'BCA' : 'Cash'}!`
1873 │           };
1874 │           if (this.executeAiAction(txAct)) {
1875 │             if (window.Router && Router.current) Router.navigate(Router.current);
1876 │             return txAct.user_feedback;
1877 │           }
1878 │         }
1879 │       }
1880 │ 
1881 │       // Eksekusi pemasukan
1882 │       if (parsedAmount > 0 && isIncomeIntent) {
1883 │         const incAct = {
1884 │           action: 'record_income',
1885 │           parameters: {
1886 │             source: merchantName !== 'Belanja Harian' ? merchantName : 'Pemasukan',
1887 │             amount: parsedAmount,
1888 │             wallet_id: targetWallet
1889 │           },
1890 │           user_feedback: `Pemasukan sebesar ${formatMoney(parsedAmount)} berhasil ditambahkan ke saldo!`
1891 │         };
1892 │         if (this.executeAiAction(incAct)) {
1893 │           if (window.Router && Router.current) Router.navigate(Router.current);
1894 │           return incAct.user_feedback;
1895 │         }
1896 │       }
1897 │ 
1898 │       if (q.includes('dimas') || q.includes('hutang') || q.includes('sambetan') || q.includes('debt') || q.includes('settle') || q.includes('tagih')) {
1899 │         if (debt > 0) {
1900 │           if (isSu) return `Dimas ayeuna gaduh sambetan **${formatMoney(debt)}** tina transaksi split 50/50. Buka tab Babarengan teras toél **Beresihan Hutang**!`;
1901 │           return isId 
1902 │             ? `Dimas saat ini berhutang **${formatMoney(debt)}** dari transaksi split 50/50. Buka tab Collab lalu ketuk **Settle Up** untuk menagih!`
1903 │             : `Dimas currently owes you **${formatMoney(debt)}** across split expenses. Tap **Settle Up** in Collab tab!`;
1904 │         } else {
1905 │           if (isSu) return `Sadayana sambetan sareng Dimas parantos lunas! Kas babarengan saimbang.`;
1906 │           return isId ? `Semua hutang dengan Dimas sudah lunas! Kas bersama seimbang.` : `All balances with Dimas are fully settled!`;
1907 │         }
1908 │       }
1909 │ 
1910 │       if (q.includes('target') || q.includes('goal') || q.includes('udagan') || q.includes('bali') || q.includes('liburan') || q.includes('trip')) {
1911 │         const pct = Math.round((baliGoal.saved / baliGoal.target) * 100);
1912 │         if (isSu) return `Target **${baliGoal.name}** parantos kahontal **${pct}%** (${formatMoney(baliGoal.saved)} tina ${formatMoney(baliGoal.target)}). Tinggal ${formatMoney(baliGoal.target - baliGoal.saved)} deui. Upami anjeun duaan nyimpen Rp 400.000/minggu, target kahontal dina 4 minggu!`;
1913 │         return isId
1914 │           ? `Target **${baliGoal.name}** telah tercapai **${pct}%** (${formatMoney(baliGoal.saved)} dari ${formatMoney(baliGoal.target)}). Sisa ${formatMoney(baliGoal.target - baliGoal.saved)} lagi. Jika kalian menabung Rp 400.000/minggu, target tercapai dalam 4 minggu!`
1915 │           : `Your **${baliGoal.name}** goal is at **${pct}%** (${formatMoney(baliGoal.saved)} of ${formatMoney(baliGoal.target)}). Only ${formatMoney(baliGoal.target - baliGoal.saved)} remaining!`;
1916 │       }
1917 │ 
1918 │       if (q.includes('kopi') || q.includes('jajan') || q.includes('spend') || q.includes('belanja') || q.includes('balanja') || q.includes('coffee') || q.includes('aman')) {
1919 │         const safeDaily = DuoState.getSafeToSpendDaily();
1920 │         if (isSu) {
1921 │           return `Status anggaran dinten ieu: Kuota **Aman Dibalanwakeun** aya dina angka **${formatMoney(safeDaily)}/dinten**. Pangaluaran di handapeun nominal ieu aman tina defisit sasihan.`;
1922 │         }
1923 │         return isId
1924 │           ? `Status anggaran harianmu: Kuota **Safe to Spend** saat ini berada di angka **${formatMoney(safeDaily)}/hari**. Pengeluaran di bawah nominal ini aman dari defisit anggaran bulanan.`
1925 │           : `Your daily spending status: Current **Safe to Spend** quota is **${formatMoney(safeDaily)}/day**. Expenses below this remain completely within your monthly plan.`;
1926 │       }
1927 │ 
1928 │       if (q.includes('tips') || q.includes('hemat') || q.includes('nyimpen') || q.includes('save') || q.includes('saving')) {
1929 │         const debtText = debt > 0 
1930 │           ? (isSu ? `Taros pelunasan ${formatMoney(debt)} ka Dimas.` : (isId ? `Tagih pelunasan ${formatMoney(debt)} dari Dimas.` : `Collect ${formatMoney(debt)} pending from Dimas.`))
1931 │           : (isSu ? `Roris pencatatan kas babarengan sacara rutin.` : (isId ? `Pertahankan pencatatan kas bersama secara teratur.` : `Keep logging your joint expenses regularly.`));
1932 │         if (isSu) {
1933 │           return `💡 **Tips Kauangan DuoAI:**\\n1. Pantau kuota Aman Dibalanwakeun sadinten (${formatMoney(DuoState.getSafeToSpendDaily())}/dinten).\\n2. ${debtText}\\n3. Alokasikeun langkungna saldo kana Pos Tabungan Darurat.`;
1934 │         }
1935 │         return isId
1936 │           ? `💡 **Tips Finansial DuoAI:**\\n1. Pantau kuota Safe to Spend harian (${formatMoney(DuoState.getSafeToSpendDaily())}/hari).\\n2. ${debtText}\\n3. Alokasikan saldo berlebih ke Kantong Tabungan Darurat.`
1937 │           : `💡 **DuoAI Smart Tips:**\\n1. Monitor your daily Safe to Spend allowance (${formatMoney(DuoState.getSafeToSpendDaily())}/day).\\n2. ${debtText}\\n3. Allocate surplus funds to your emergency buffer vault.`;
1938 │       }
1939 │ 
1940 │       if (q.includes('saldo') || q.includes('balance') || q.includes('uang') || q.includes('artos') || q.includes('dompet') || q.includes('wallet')) {
1941 │         if (isSu) {
1942 │           return `Ringkesan Kauangan:\\n• Saldo Pribadi: **${formatMoney(pBal)}**\\n• Saldo Babarengan: **${formatMoney(cBal)}**\\n• Total Aset: **${formatMoney(pBal + cBal)}**\\nSkor kasehatan kauangan: **86/100 (Sae Pisan)**!`;
1943 │         }
1944 │         return isId
1945 │           ? `Ringkasan Finansial:\\n• Saldo Pribadi: **${formatMoney(pBal)}**\\n• Saldo Bersama: **${formatMoney(cBal)}**\\n• Total Aset: **${formatMoney(pBal + cBal)}**\\nSkor kesehatan finansial: **86/100 (Sangat Baik)**!`
1946 │           : `Financial Summary:\\n• Personal Balance: **${formatMoney(pBal)}**\\n• Collab Pool: **${formatMoney(cBal)}**\\n• Total Assets: **${formatMoney(pBal + cBal)}**\\nHealth score: **86/100 (Healthy)**!`;
1947 │       }
1948 │ 
1949 │       if (/^(halo|hai|hi|hey|assalamu|pagi|siang|sore|malam)/i.test(q)) {
1950 │         if (isSu) return `Sampurasun! Abdi DuoAI Copilot, asisten keuangan pribadi anjeun. Aya anu tiasa dibantos?`;
1951 │         return isId
1952 │           ? `Halo! Saya DuoAI Copilot, asisten cerdas DuoWallet. Ada yang bisa saya bantu hari ini?`
1953 │           : `Hello! I am DuoAI Copilot, your personal assistant. How can I assist you today?`;
1954 │       }
1955 │ 
1956 │       if (ragContext) {
1957 │         if (isAppOnly && (q.includes('krs') || q.includes('cuti') || q.includes('presiden') || q.includes('kampus'))) {
1958 │           return 'Maaf, saat ini saya berada dalam Mode Khusus DuoWallet, sehingga hanya dapat melayani pengelolaan keuangan dan fitur aplikasi DuoWallet. Silakan alihkan ke Mode Full Knowledge Base jika ingin menanyakan dokumen lainnya.';
1959 │         }
1960 │         // Jika model Ollama lambat/offline namun RAG OpenSearch berhasil menemukan konteks
1961 │         const firstBlock = ragContext.split('---')[0].trim();
1962 │         return firstBlock || ragContext;
1963 │       }
1964 │ 
1965 │       if (isSu) {
1966 │         return `Abdi DuoAI Copilot. Mangga taroskeun perkawis anggaran, transaksi, SOP cuti akademik, pendaftaran KRS, atanapi tips kauangan!`;
1967 │       }
1968 │       return isId
1969 │         ? `Saya DuoAI Copilot. Silakan tanyakan seputar anggaran, transaksi, SOP cuti akademik, pendaftaran KRS, atau riwayat presiden!`
1970 │         : `I am DuoAI Copilot. Feel free to ask about budgets, transactions, academic SOPs, or Indonesian presidents!`;
1971 │     }
1972 │   };
1973 │ 
1974 │   // App Boot Lifecycle
1975 │   window.addEventListener('DOMContentLoaded', () => {
1976 │     if (window.DuoState && window.DuoState.initPersistence) {
1977 │       window.DuoState.initPersistence();
1978 │     }
1979 │     if (window.LayoutManager) {
1980 │       LayoutManager.init();
1981 │     } else if (window.UI) {
1982 │       window.UI.applyViewMode();
1983 │     }
1984 │     if (window.UI) {
1985 │       window.UI.applyLanguage();
1986 │     }
1987 │ 
1988 │     // Keyboard ESC listener for modals, overlays, and AI panel
1989 │     window.addEventListener('keydown', (e) => {
1990 │       if (e.key === 'Escape') {
1991 │         if (DuoState.activeDialog) Router.closeDialog();
1992 │         else if (DuoState.activeOverlay) Router.closeOverlay();
1993 │         else if (DuoState.isAiOpen) {
1994 │           if (LayoutManager && LayoutManager.isDesktop()) DesktopShell.toggleAi();
1995 │           else UI.closeAiChat();
1996 │         }
1997 │       }
1998 │     });
1999 │ 
2000 │     const splashDuration = 1200;
2001 │     Router.navigate('S01');
2002 │ 
2003 │     window.setTimeout(() => {
2004 │       const activeUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
2005 │       if (!activeUser) {
2006 │         Router.navigate('S04');
2007 │       } else if (['super_admin', 'admin_finance', 'admin_ai'].includes(activeUser.role)) {
2008 │         Router.navigate('S46');
2009 │       } else {
2010 │         Router.navigate('S12');
2011 │       }
2012 │     }, splashDuration);
2013 │   });
2014 │ 
2015 │ })();
````


**🔍 Bedah Baris — Method AI (di luar `generateAiResponse`)**

| Baris | Method | Poin penting |
|---|---|---|
| 736–742 | `handleSaveAiConfig` | Hanya menyimpan bila input tidak kosong; `.replace(/\/+$/, '')` membuang slash akhir |
| 744–760 | `testAiEndpointConnection` | `AbortController` + `setTimeout 6000` → UI tidak menggantung bila endpoint mati |
| 842–847 | `promptAiEndpoint` | **Otorisasi**: hanya `super_admin` & `admin_ai`; selain itu `showToast` lalu `return` |
| 848–861 | `promptAiEndpoint` (lanj.) | Kosongkan input = hapus key → kembali ke same-origin (default `''`) |
| 905–913 | `toggleAiChat` | Cek login dulu; `DuoState.isAiOpen` di-flip lalu delegasi ke open/close |
| 916–941 | `openAiChat` | `syncAiModeUI()` agar badge mode di desktop ikut benar; fokus input ditunda 250 ms (menunggu animasi) |
| 955–971 | `initAiWelcomeMessage` | Tiga template (`su`/`en`/`id`) yang **menyisipkan angka saldo asli** — bukan teks statis |
| 1057–1070 | `renderAiMessages` | `map(...).join('')` → satu `innerHTML`; `renderSafeMarkdown` mencegah HTML injection |
| 1071 | `renderAiMessages` | `scrollTop = scrollHeight` → selalu gulir ke pesan terbaru |
| 1103–1107 | `renderAiQuickChips` | `onclick="UI.sendAiQuickQuery('...')"` + escape kutip tunggal |
| 1125–1133 | `handleAiSubmit` | Pesan user **dan** pesan loading `'...'` (flag `isLoading`) masuk riwayat |
| 1136–1139 | `handleAiSubmit` | Loading di-`splice` berdasarkan **referensi objek**, bukan index angka → aman walau riwayat berubah |
| 1140–1144 | `handleAiSubmit` | `.catch` tetap memberi balasan ramah → UI tidak pernah "diam" |
| 1491–1521 | `executeAiAction` → `record_transaction` | Kurangi saldo wallet, `unshift` transaksi, `dimasOwes` setengah bila `shared` |
| 1523–1556 | `executeAiAction` → `record_collab_expense` | Menulis **dua** tempat: `transactions` + `collabActivity` |
| 1558–1574 | `executeAiAction` → `record_income` | Tambah saldo, kategori `Salary`, `amount` positif |
| 1575 | `return false` | Aksi tak dikenal → `generateAiResponse` lanjut ke fallback |
| 1519 / 1554 / 1572 | `DuoState.persist()` | Setiap mutasi **langsung** disimpan ke LocalStorage |

**🔍 Bedah Baris — `generateAiResponse()` (7 stasiun)**

| Stasiun | Baris | Yang benar-benar terjadi |
|---|---|---|
| **A** Ambil state | 1584–1589 | 5 pemanggilan `DuoState`: `getPersonalBalance`, `getCollabBalance`, `getSettleUpTotal`, `getSafeToSpendDaily` (+ guard `? :`), `budgets.personal.reduce` untuk `spentBudget`; `daysLeft = 8` (hardcode) |
| Identitas | 1591–1595 | `DuoAuth.getCurrentUser()` → `isDimas` → `partnerName` (nama **lawan** yang datanya tidak boleh dibocorkan) |
| Endpoint | 1599–1600 | `defaultTunnel = ''` → same-origin; nilai localStorage di-`replace(/\/+$/, '')` |
| Toggle | 1603–1606 | `isAppOnly` (cakupan) dan `aiEngine` (hybrid/model_only) → `isRagActive` |
| **G** Guard | 1609–1612 | Satu regex 12 kata kunci kampus; hanya aktif bila `isAppOnly`; balasan **sama** dengan yang diminta di prompt (baris 1698) |
| Intent hutang | 1615–1617 | 3 pola OR: frasa eksplisit, `dimas` + kata hutang, atau `isDimas` + `hutang/sambetan` + `rina/saya/abdi` |
| Teks status hutang | 1619–1621 | Dua kalimat berbeda sudut pandang (Dimas vs Rina) → disuntik ke prompt baris 1688/1710 |
| AbortController | 1623 | Satu `ctrl` dipakai untuk chat 120 s (bukan untuk RAG — RAG punya `rCtrl` sendiri) |
| **R** RAG | 1629–1633 | `rCtrl` + `setTimeout 15000`; endpoint `${ollamaEndpoint}/rag/query` bila kustom, selain itu `'/rag/query'` |
| RAG request | 1634–1639 | `POST`, `Content-Type: application/json`, `{query: userQuery, top_k: 5}`, `signal` |
| RAG filter App-Only | 1643–1653 | Hanya terima bila ada sumber berisi `duowallet`; lalu buang paragraf yang memuat `cuti/krs/presiden` |
| RAG mode penuh | 1654–1656 | `ragContext = String(rData.context)` apa adanya |
| RAG gagal | 1658 | `catch (e) { /* ... */ }` — **tidak** menggagalkan seluruh jawaban |
| **I** Interceptor | 1662–1676 | `return` **sebelum** memanggil model → jawaban instan & pasti benar; 3 bahasa, masing-masing 2 varian |
| **P** Prompt App-Only | 1681–1698 | Identitas + 5 baris data keuangan + 3 aturan privasi + larangan topik luar |
| **P** Prompt Full KB | 1703–1723 | Sama + aturan 4 (rujuk `rules.md`), aturan 5 (gaya bahasa & **batas rentang**), aturan 6 (tolak topik acak) |
| Konteks disisipkan | 1699–1701 / 1724–1726 | Dua label berbeda: `KONTEKS PANDUAN DUOWALLET` vs `KONTEKS PENGETAHUAN / KNOWLEDGE BASE` |
| Multi-turn | 1730–1741 | `filter` buang `isLoading`, teks `'...'`, dan sapaan awal → `slice(-4)` → `{role, content}` |
| Penutup pesan | 1743–1745 | Pastikan pesan terakhir = `userQuery` (hindari duplikasi bila sudah ada) |
| **O** Fetch | 1748–1759 | Timeout 120 s; `model: 'duoai-copilot'`, `stream: false`, `options: {temperature: 0.1}` |
| Ambil isi | 1764 | `data.message.content` (format `/api/chat`) **atau** `data.response` (format `/api/generate`) |
| Ekstrak JSON | 1765 | Dua regex: blok berpagar json **atau** objek apa pun yang memuat `"action"` |
| Normalisasi nominal | 1770–1784 | `"25rb"` → `25000`; `"1,5jt"` → `1500000`; fallback `parseFloat` buang non-digit |
| Eksekusi | 1785–1788 | `executeAiAction(act)` → `Router.navigate(Router.current)` → kembalikan `user_feedback` |
| Teks bebas | 1791 | Bila bukan JSON, jawaban model dikembalikan apa adanya |
| **F** Intent | 1798–1800 | 3 regex: pengeluaran, patungan, pemasukan |
| **F** Nominal | 1803–1815 | `rb/ribu/k` ×1.000; `jt/juta/m` ×1.000.000; titik dibuang, koma → titik desimal |
| **F** Wallet | 1818–1821 | Default `w_gopay`; `bca/debit/bank` → `w_bca`; `tunai/cash` → `w_cash`; `joint/kas bersama` → `w_joint_bca` |
| **F** Merchant | 1824–1834 | Buang kata kerja di depan & nominal/keterangan di belakang → kapitalisasi huruf pertama |
| **F** Kategori | 1856–1861 | 5 kategori: Transport, Groceries, Bills, Shopping, Health; default `Food & Drinks` |
| **F** Jawaban lain | 1898–1953 | Hutang, target, kopi/safe-to-spend, tips, saldo, sapaan — semuanya 3 bahasa |
| **F** Sisa RAG | 1956–1963 | Bila ada `ragContext`, kembalikan blok pertama (potong di `---`) |
| **F** Default | 1965–1970 | Ajakan umum: "Silakan tanyakan seputar anggaran, transaksi, SOP…" |

⚠️ **Dua temuan jujur dari pembacaan kode** (bagus untuk menunjukkan kedalaman analisis):

| Baris | Temuan | Dampak | Saran perbaikan |
|---|---|---|---|
| 1911–1915 | `baliGoal` **tidak pernah dideklarasikan** di file mana pun (hanya dipakai di sini) | Pertanyaan bertema *target/goal/bali* memicu `ReferenceError` → ditangkap `.catch` di `handleAiSubmit` (baris 1140) → user melihat "Maaf, terjadi kendala…" | Ganti dengan `DuoState.data.goals.personal.find(g => /bali/i.test(g.name))` + guard `if (goal)` |
| 1933–1937 | `\\n` (dua backslash) di dalam template literal | Teks tips menampilkan `\n` **literal**, bukan baris baru | Pakai `\n` (satu backslash) |

**🧠 Sorotan Hafalan**

- 🧠 `app.js` = **2.015 baris**, `generateAiResponse` = **1579–1971** (393 baris).
- 🧠 **Tiga angka timeout**: RAG **15 s**, chat **120 s**, tes endpoint **6 s**.
- 🧠 **`temperature: 0.1`** → jawaban faktual, minim halusinasi.
- 🧠 **Multi-turn = 4 pesan terakhir** (bukan 10, bukan seluruh riwayat).
- 🧠 **`top_k: 5`** konsisten dari frontend → nginx → RAG → OpenSearch.
- 🧠 `isRagActive = aiEngine !== 'model_only'` → mode *model_only* melewati RAG sepenuhnya.

---

### 3.7 `websitekeuangan-v2/desktop.js` (537 baris) — Shell Desktop + 2 Toggle AI

**📌 Ringkasan.** Mengurus tampilan **desktop** (sidebar, header, konten) dan menjadi **sumber kebenaran** untuk dua preferensi AI yang disimpan di LocalStorage:

| Key LocalStorage | Nilai | Arti | Fungsi pengubah |
|---|---|---|---|
| `duoai_app_only` | `"true"` / `"false"` | Cakupan dokumen: Khusus DuoWallet vs Full KB | `toggleAiMode` (396–404) |
| `duoai_engine_mode` | `"hybrid"` / `"model_only"` | Pakai RAG atau langsung model | `toggleAiEngine` (385–394) |

Keduanya dibaca ulang oleh `generateAiResponse` di `app.js` baris 1603–1605. **Inilah jembatan** antara tombol UI dan perilaku RAG.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 3–5 | `window.DesktopShell = {` | Objek utama |
| 6–10 | `setSpace` | Ganti ruang (personal/collab) |
| 11–25 | `sync` | Render ulang shell |
| 26–126 | `renderSidebar` | Menu sidebar + status |
| 127–183 | `renderHeader` | Header + judul halaman |
| 184–209 | `renderContent` | Dispatch layar: `S12`/`S01` → dashboard personal, selain itu layar biasa |
| 210–303 | `renderDesktopPersonalDashboard` | Dashboard personal versi desktop |
| 304–366 | `renderDesktopCollabDashboard` | Dashboard collab versi desktop |
| 367–375 | **`toggleAi`** | Buka/tutup panel AI desktop (wajib login) |
| 377–379 | **`isAppOnlyMode`** | Baca `duoai_app_only === 'true'` |
| 381–383 | **`getAiEngineMode`** | Baca `duoai_engine_mode` (default `hybrid`) |
| 385–394 | **`toggleAiEngine`** | Flip hybrid ↔ model_only + toast |
| 396–404 | **`toggleAiMode`** | Flip app_only + toast |
| 406–435 | **`syncAiModeUI`** | Sinkronkan **4 pasang** label/titik (desktop + mobile) |
| 437–448 | **`syncAiPanel`** | Tambah/cabut class `open` pada panel |
| 450–471 | **`renderAiMessages`** | Render pesan di panel desktop (+ fallback jika `Security` belum ada) |
| 473–499 | **`renderAiQuickChips`** | 4 chip (su/id) atau 3 chip (en) |
| 501–505 | **`sendPrompt`** | Isi input lalu submit |
| 507–535 | **`handleAiSubmit`** | Sama seperti versi mobile, tapi memanggil `UI.generateAiResponse` |

**📄 Kode Lengkap `websitekeuangan-v2/desktop.js`**

````javascript
   1 │ // DuoWallet Desktop Shell (Part 1: Core & Shell Sync)
   2 │ (() => {
   3 │   window.DesktopShell = {
   4 │     activeSpace: 'personal',
   5 │ 
   6 │     setSpace(space) {
   7 │       this.activeSpace = space;
   8 │       Router.navigate(space === 'personal' ? 'S12' : 'S26');
   9 │     },
  10 │ 
  11 │     sync() {
  12 │       const shell = document.getElementById('desktop-app-shell');
  13 │       if (!shell || !LayoutManager.isDesktop()) return;
  14 │ 
  15 │       const screenId = DuoState.currentScreen;
  16 │       const num = parseInt(screenId.replace('S', ''), 10);
  17 │       if (num >= 26 && num <= 33) this.activeSpace = 'collab';
  18 │       else if (num >= 12 && num <= 25) this.activeSpace = 'personal';
  19 │ 
  20 │       this.renderSidebar();
  21 │       this.renderHeader();
  22 │       this.renderContent();
  23 │       this.syncAiPanel();
  24 │     },
  25 │ 
  26 │     renderSidebar() {
  27 │       const el = document.getElementById('desktop-sidebar-container');
  28 │       if (!el) return;
  29 │       const isCollab = this.activeSpace === 'collab';
  30 │       const isId = DuoState.lang === 'id';
  31 │       const sid = DuoState.currentScreen;
  32 │       const user = (DuoState.data && DuoState.data.currentUser) || { name: 'Rina' };
  33 │       const pBal = DuoState.getPersonalBalance();
  34 │       const cBal = DuoState.getCollabBalance();
  35 │       const debt = DuoState.getSettleUpTotal();
  36 │ 
  37 │     el.innerHTML = `
  38 │       <div class="desktop-sidebar-inner">
  39 │         <div class="desktop-brand">
  40 │           <div class="duo-mark-mini">
  41 │             <span class="ring ring--rina"></span>
  42 │             <span class="ring ring--dimas"></span>
  43 │           </div>
  44 │           <div>
  45 │             <strong class="desktop-brand-title">DuoWallet</strong>
  46 │             <span class="desktop-brand-sub">${window.t ? window.t('smartLedger') : 'Keuangan Cerdas'}</span>
  47 │           </div>
  48 │         </div>
  49 │ 
  50 │         <div class="desktop-workspace-card">
  51 │           <span class="desktop-workspace-label">${window.t ? window.t('activeSpace') : 'RUANG AKTIF'}</span>
  52 │           <div class="desktop-workspace-tabs">
  53 │             <button type="button" class="desk-ws-tab ${!isCollab ? 'active personal' : ''}" onclick="DesktopShell.setSpace('personal')">
  54 │               <span class="material-symbols-rounded icon-sm">person</span>
  55 │               <span class="desk-ws-name">${window.t ? window.t('personal') : 'Pribadi'}</span>
  56 │               <span class="desk-ws-val">${DuoState.maskAmounts ? '••••' : formatMoney(pBal)}</span>
  57 │             </button>
  58 │             <button type="button" class="desk-ws-tab ${isCollab ? 'active collab' : ''}" onclick="DesktopShell.setSpace('collab')">
  59 │               <span class="material-symbols-rounded icon-sm">group</span>
  60 │               <span class="desk-ws-name">${window.t ? window.t('collab') : 'Bersama'}</span>
  61 │               <span class="desk-ws-val">${DuoState.maskAmounts ? '••••' : formatMoney(cBal)}</span>
  62 │             </button>
  63 │           </div>
  64 │         </div>
  65 │ 
  66 │         <nav class="desktop-nav-list" aria-label="Desktop Navigation">
  67 │           <div class="desktop-nav-sec-title">${window.t ? window.t('mainMenu') : 'MENU UTAMA'}</div>
  68 │           <button type="button" class="desk-nav-btn ${sid === (isCollab ? 'S26' : 'S12') ? 'active' : ''}" onclick="Router.navigate('${isCollab ? 'S26' : 'S12'}')">
  69 │             <span class="material-symbols-rounded">dashboard</span>
  70 │             <span>${window.t ? (isCollab ? window.t('collab') : window.t('personal')) : 'Ringkasan'}</span>
  71 │           </button>
  72 │           <button type="button" class="desk-nav-btn ${sid === (isCollab ? 'S27' : 'S13') ? 'active' : ''}" onclick="Router.navigate('${isCollab ? 'S27' : 'S13'}')">
  73 │             <span class="material-symbols-rounded">receipt_long</span>
  74 │             <span>${window.t ? window.t('recentTx') : 'Transaksi'}</span>
  75 │           </button>
  76 │           <button type="button" class="desk-nav-btn ${sid === (isCollab ? 'S31' : 'S19') ? 'active' : ''}" onclick="Router.navigate('${isCollab ? 'S31' : 'S19'}')">
  77 │             <span class="material-symbols-rounded">pie_chart</span>
  78 │             <span>${window.t ? window.t('budgets') : 'Anggaran'}</span>
  79 │           </button>
  80 │           <button type="button" class="desk-nav-btn ${sid === (isCollab ? 'S32' : 'S22') ? 'active' : ''}" onclick="Router.navigate('${isCollab ? 'S32' : 'S22'}')">
  81 │             <span class="material-symbols-rounded">flag</span>
  82 │             <span>${window.t ? (DuoState.lang === 'su' ? 'Udagan' : (DuoState.lang === 'en' ? 'Goals' : 'Target')) : 'Target'}</span>
  83 │           </button>
  84 │           <button type="button" class="desk-nav-btn ${sid === 'S34' ? 'active' : ''}" onclick="Router.navigate('S34')">
  85 │             <span class="material-symbols-rounded">account_balance_wallet</span>
  86 │             <span>${window.t ? window.t('wallets') : 'Dompet'}</span>
  87 │           </button>
  88 │           ${isCollab ? `
  89 │             <button type="button" class="desk-nav-btn ${sid === 'S30' ? 'active' : ''}" onclick="Router.navigate('S30')">
  90 │               <span class="material-symbols-rounded">balance</span>
  91 │               <span>${window.t ? window.t('settleUp') : 'Pelunasan'}</span>
  92 │               ${debt > 0 ? `<span class="desk-nav-badge">${DuoState.maskAmounts ? '•' : formatMoney(debt)}</span>` : ''}
  93 │             </button>
  94 │           ` : `
  95 │             <button type="button" class="desk-nav-btn ${sid === 'S25' ? 'active' : ''}" onclick="Router.navigate('S25')">
  96 │               <span class="material-symbols-rounded">calendar_month</span>
  97 │               <span>${window.t ? (DuoState.lang === 'su' ? 'Tagihan' : (DuoState.lang === 'en' ? 'Bills' : 'Tagihan')) : 'Tagihan'}</span>
  98 │             </button>
  99 │           `}
 100 │           <div class="desktop-nav-sec-title mt-3">${window.t ? window.t('systemMenu') : 'SISTEM'}</div>
 101 │           ${(user.role && ['super_admin', 'admin_finance', 'admin_ai'].includes(user.role)) ? `
 102 │             <button type="button" class="desk-nav-btn ${sid === 'S46' ? 'active' : ''}" style="color:#DC2626;font-weight:700;" onclick="Router.navigate('S46')">
 103 │               <span class="material-symbols-rounded">admin_panel_settings</span>
 104 │               <span>Admin Center</span>
 105 │             </button>
 106 │           ` : ''}
 107 │           <button type="button" class="desk-nav-btn ${sid === (isCollab ? 'S39' : 'S40') ? 'active' : ''}" onclick="Router.navigate('${isCollab ? 'S39' : 'S40'}')">
 108 │             <span class="material-symbols-rounded">settings</span>
 109 │             <span>${window.t ? window.t('settings') : 'Pengaturan'}</span>
 110 │           </button>
 111 │         </nav>
 112 │ 
 113 │         <div class="desktop-user-footer">
 114 │           ${window.renderUserAvatar ? window.renderUserAvatar('avatar-sm') : '<div class="avatar avatar-sm">R</div>'}
 115 │           <div class="desktop-user-info">
 116 │             <strong>${Security.escapeHtml(user.name)}</strong>
 117 │             <span class="text-xs text-secondary">${window.t ? (isCollab ? window.t('collabSpace') : window.t('personalSpace')) : (isCollab ? 'Ruang Bersama' : 'Ruang Pribadi')}</span>
 118 │           </div>
 119 │           <button type="button" class="icon-btn" onclick="Router.openDialog('D13')" title="Log Out">
 120 │             <span class="material-symbols-rounded">logout</span>
 121 │           </button>
 122 │         </div>
 123 │       </div>
 124 │     `;
 125 │     },
 126 │ 
 127 │     renderHeader() {
 128 │     const el = document.getElementById('desktop-header-container');
 129 │     if (!el) return;
 130 │     const isCollab = this.activeSpace === 'collab';
 131 │     const isId = DuoState.lang === 'id';
 132 │     const user = (DuoState.data && DuoState.data.currentUser) || (window.DuoAuth && DuoAuth.getCurrentUser()) || { id: 'usr_rina', name: 'Rina' };
 133 │     const isDemo = ['usr_rina', 'usr_dimas', 'usr_admin', 'usr_finance', 'usr_ai'].includes(user.id);
 134 │     const partner = (DuoState.data && DuoState.data.partner) || (isDemo ? { name: 'Dimas' } : null);
 135 │ 
 136 │     const title = isCollab
 137 │       ? (partner ? `${window.t ? window.t('collabSpace') : 'Ruang Bersama'} · ${user.name} & ${partner.name}` : `${window.t ? window.t('collabSpace') : 'Ruang Bersama'} · ${user.name}`)
 138 │       : `${window.t ? window.t('personalSpace') : 'Ruang Pribadi'} · ${user.name}`;
 139 │ 
 140 │     el.innerHTML = `
 141 │       <div class="desktop-header-left">
 142 │         <h2 class="desktop-title">${title}</h2>
 143 │         <span class="desktop-header-badge">
 144 │           <span class="material-symbols-rounded icon-xs">calendar_today</span>
 145 │           ${DuoState.data.todayFormatted || '24 Oct 2026'} · ${DuoState.data.daysLeftInMonth || 8} ${window.t ? window.t('daysLeft') : 'hari tersisa'}
 146 │         </span>
 147 │       </div>
 148 │ 
 149 │       <div class="desktop-header-right">
 150 │         <!-- Language Switcher -->
 151 │         <button type="button" class="desk-head-btn" onclick="UI.toggleLanguage()" title="Ganti Bahasa / Switch Language">
 152 │           <span class="lang-flag">${DuoState.lang === 'en' ? '🇬🇧' : (DuoState.lang === 'su' ? '🌱' : '🇮🇩')}</span>
 153 │           <span>${(DuoState.lang || 'id').toUpperCase()}</span>
 154 │         </button>
 155 │ 
 156 │         <!-- Mask / Privacy Toggle -->
 157 │         <button type="button" class="desk-head-btn" onclick="UI.toggleMask()" title="Sensor Angka / Mask Amounts">
 158 │           <span class="material-symbols-rounded">${DuoState.maskAmounts ? 'visibility_off' : 'visibility'}</span>
 159 │           <span>${DuoState.maskAmounts ? (window.t ? window.t('unhide') : 'Buka Sensor') : (window.t ? window.t('mask') : 'Sensor')}</span>
 160 │         </button>
 161 │ 
 162 │         <!-- DuoAI Copilot Trigger -->
 163 │         <button type="button" class="desk-head-btn ${DuoState.isAiOpen ? 'active' : ''}" onclick="DesktopShell.toggleAi()" title="DuoAI Copilot">
 164 │           <span class="material-symbols-rounded text-indigo">auto_awesome</span>
 165 │           <span>DuoAI Copilot</span>
 166 │         </button>
 167 │ 
 168 │         <!-- Switch to Mobile Frame View -->
 169 │         <button type="button" class="desk-head-btn" onclick="UI.toggleViewMode()" title="Beralih ke Tampilan Mobile Phone">
 170 │           <span class="material-symbols-rounded text-indigo">smartphone</span>
 171 │           <span>${window.t ? window.t('mobileMode') : 'Tampilan Mobile'}</span>
 172 │         </button>
 173 │ 
 174 │         <!-- Primary Add Transaction CTA -->
 175 │         <button type="button" class="btn btn-primary desk-add-btn" onclick="Router.navigate('${isCollab ? 'S28' : 'S15'}')">
 176 │           <span class="material-symbols-rounded">add</span>
 177 │           <span>${window.t ? (DuoState.lang === 'su' ? 'Tambih Transaksi' : (DuoState.lang === 'en' ? 'Add Transaction' : 'Tambah Transaksi')) : 'Tambah Transaksi'}</span>
 178 │         </button>
 179 │       </div>
 180 │     `;
 181 │     }
 182 │   };
 183 │ 
 184 │   DesktopShell.renderContent = function() {
 185 │     const el = document.getElementById('desktop-content-container');
 186 │     if (!el) return;
 187 │     const sid = DuoState.currentScreen;
 188 │     if (sid === 'S12' || sid === 'S01') {
 189 │       el.innerHTML = this.renderDesktopPersonalDashboard();
 190 │     } else if (sid === 'S26') {
 191 │       el.innerHTML = this.renderDesktopCollabDashboard();
 192 │     } else {
 193 │       const isId = DuoState.lang === 'id';
 194 │       const screenHtml = Screens['render' + sid] ? Screens['render' + sid]() : '<p>Screen not found</p>';
 195 │       el.innerHTML = `
 196 │         <div class="desktop-subscreen-wrapper">
 197 │           <div class="desktop-subscreen-toolbar">
 198 │             <button type="button" class="btn-text" onclick="Router.back()">
 199 │               <span class="material-symbols-rounded icon-sm">arrow_back</span>
 200 │               <span>${window.t ? window.t('back') : 'Kembali'}</span>
 201 │             </button>
 202 │             <span class="text-xs text-secondary font-mono">${sid}</span>
 203 │           </div>
 204 │           <div class="desktop-subscreen-body">${screenHtml}</div>
 205 │         </div>
 206 │       `;
 207 │     }
 208 │     el.scrollTop = 0;
 209 │   };
 210 │   DesktopShell.renderDesktopPersonalDashboard = function() {
 211 │     const isId = DuoState.lang === 'id';
 212 │     const pBal = DuoState.getPersonalBalance();
 213 │     const debt = DuoState.getSettleUpTotal();
 214 │     const txs = DuoState.data.transactions || [];
 215 │     const budgets = (DuoState.data.budgets && DuoState.data.budgets.personal) || [];
 216 │     const goals = (DuoState.data.goals && DuoState.data.goals.personal) || [];
 217 │     const bills = (DuoState.data.bills && DuoState.data.bills.personal) || [];
 218 │     const spent = budgets.reduce((s, b) => s + b.spent, 0);
 219 │ 
 220 │     return `
 221 │       <div class="desktop-dashboard">
 222 │         <div class="desktop-stats-row">
 223 │           <div class="desk-stat-card safe" onclick="Router.navigate('S43')">
 224 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('safeToSpend') : 'Aman Belanja'}</span>
 225 │             <div class="desk-stat-val">${DuoState.maskAmounts ? 'Rp ••••••' : formatMoney(DuoState.getSafeToSpendDaily())}<span class="text-xs">${window.t ? window.t('perDay') : '/hari'}</span></div>
 226 │             <div class="desk-stat-foot text-xs text-teal">✓ ${window.t ? window.t('safePace') : 'Pace sehat'}</div>
 227 │           </div>
 228 │           <div class="desk-stat-card">
 229 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('personalBalance') : 'Saldo Pribadi'}</span>
 230 │             <div class="desk-stat-val">${DuoState.maskAmounts ? 'Rp ••••••••' : formatMoney(pBal)}</div>
 231 │             <div class="desk-stat-foot text-xs text-secondary">3 ${window.t ? window.t('activeWallets') : 'kantong aktif'}</div>
 232 │           </div>
 233 │           <div class="desk-stat-card" onclick="Router.navigate('S19')">
 234 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('budgetSpent') : 'Anggaran Terpakai'}</span>
 235 │             <div class="desk-stat-val">${DuoState.maskAmounts ? '••••' : formatMoney(spent)}</div>
 236 │             <div class="desk-stat-foot text-xs text-secondary">${budgets.length} ${window.t ? window.t('categories') : 'kategori'}</div>
 237 │           </div>
 238 │           <div class="desk-stat-card" onclick="Router.navigate('S30')">
 239 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('dimasOwes') : 'Piutang Dimas'}</span>
 240 │             <div class="desk-stat-val text-teal">${debt > 0 ? (DuoState.maskAmounts ? '••••' : formatMoney(debt)) : 'Rp 0'}</div>
 241 │             <div class="desk-stat-foot text-xs text-teal">${debt > 0 ? (window.t ? window.t('needCollect') : 'Perlu ditagih') : (window.t ? window.t('settled') : 'Lunas')}</div>
 242 │           </div>
 243 │         </div>
 244 │ 
 245 │         <div class="desktop-grid-columns">
 246 │           <div class="desktop-main-col">
 247 │             <div class="card desk-panel">
 248 │               <div class="desk-panel-head">
 249 │                 <h4>${window.t ? window.t('recentTx') : 'Transaksi Terbaru'}</h4>
 250 │                 <button type="button" class="btn-text" onclick="Router.navigate('S13')">${window.t ? window.t('all') : 'Semua'}</button>
 251 │               </div>
 252 │               <div class="tx-list mt-2">
 253 │                 ${txs.slice(0, 5).map(tx => `
 254 │                   <div class="tx-card" onclick="Router.navigate('S17', { txId: '${tx.id}' })">
 255 │                     <div class="tx-icon"><span class="material-symbols-rounded">receipt</span></div>
 256 │                     <div class="tx-details">
 257 │                       <strong>${tx.merchant}</strong>
 258 │                       <span class="tx-sub">${tx.date} • ${tx.shared ? '<span class="tag-shared">Shared</span>' : '<span class="tag-private">Private</span>'}</span>
 259 │                     </div>
 260 │                     <div class="tx-amount ${tx.amount < 0 ? 'text-expense' : 'text-income'}">
 261 │                       ${DuoState.maskAmounts ? '••••' : formatMoney(tx.amount, true)}
 262 │                     </div>
 263 │                   </div>
 264 │                 `).join('')}
 265 │               </div>
 266 │             </div>
 267 │           </div>
 268 │ 
 269 │           <div class="desktop-side-col">
 270 │             <div class="card desk-panel">
 271 │               <div class="desk-panel-head">
 272 │                 <h4>${window.t ? window.t('savingsTarget') : 'Target Tabungan'}</h4>
 273 │                 <button type="button" class="btn-text" onclick="Router.navigate('S22')">${window.t ? window.t('all') : 'Semua'}</button>
 274 │               </div>
 275 │               ${goals.map(g => `
 276 │                 <div class="card goal-card mb-2" onclick="Router.navigate('S24', { goalId: '${g.id}' })">
 277 │                   <div class="goal-head">
 278 │                     <strong>${g.name}</strong>
 279 │                     <span class="badge ${g.status === 'At risk' ? 'badge-danger' : 'badge-success'}">${g.status}</span>
 280 │                   </div>
 281 │                   <div class="goal-amounts mt-1"><span>${formatMoney(g.saved)}</span><span class="text-xs text-secondary">/ ${formatMoney(g.target)}</span></div>
 282 │                 </div>
 283 │               `).join('')}
 284 │             </div>
 285 │ 
 286 │             <div class="card desk-panel mt-3">
 287 │               <div class="desk-panel-head">
 288 │                 <h4>${window.t ? window.t('billsUpcoming') : 'Tagihan Mendatang'}</h4>
 289 │                 <button type="button" class="btn-text" onclick="Router.navigate('S25')">${window.t ? window.t('all') : 'Semua'}</button>
 290 │               </div>
 291 │               ${bills.slice(0, 3).map(b => `
 292 │                 <div class="meta-row py-1" onclick="Router.openDialog('D06', { billId: '${b.id}' })">
 293 │                   <span>${b.name}</span>
 294 │                   <strong>${formatMoney(b.amount)}</strong>
 295 │                 </div>
 296 │               `).join('')}
 297 │             </div>
 298 │           </div>
 299 │         </div>
 300 │       </div>
 301 │     `;
 302 │   };
 303 │ 
 304 │   DesktopShell.renderDesktopCollabDashboard = function() {
 305 │     const isId = DuoState.lang === 'id';
 306 │     const cBal = DuoState.getCollabBalance();
 307 │     const debt = DuoState.getSettleUpTotal();
 308 │     const acts = DuoState.data.collabActivity || [];
 309 │     const goals = (DuoState.data.goals && DuoState.data.goals.collab) || [];
 310 │ 
 311 │     return `
 312 │       <div class="desktop-dashboard">
 313 │         <div class="desktop-stats-row">
 314 │           <div class="desk-stat-card collab">
 315 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('jointPool') : 'Kas Bersama'}</span>
 316 │             <div class="desk-stat-val">${DuoState.maskAmounts ? 'Rp ••••••••' : formatMoney(cBal)}</div>
 317 │             <div class="desk-stat-foot text-xs text-secondary">Joint BCA + Household</div>
 318 │           </div>
 319 │           <div class="desk-stat-card" onclick="Router.navigate('S30')">
 320 │             <span class="text-xs font-semibold text-secondary uppercase">${window.t ? window.t('settleStatus') : 'Status Hutang'}</span>
 321 │             <div class="desk-stat-val text-teal">${debt > 0 ? (DuoState.maskAmounts ? '••••' : formatMoney(debt)) : (window.t ? window.t('settled') : 'Lunas')}</div>
 322 │             <div class="desk-stat-foot text-xs text-teal">${debt > 0 ? (window.t ? window.t('dimasOwesYou') : 'Dimas berhutang') : (window.t ? window.t('balanced') : 'Kas seimbang')}</div>
 323 │           </div>
 324 │         </div>
 325 │ 
 326 │         <div class="desktop-grid-columns">
 327 │           <div class="desktop-main-col">
 328 │             <div class="card desk-panel">
 329 │               <div class="desk-panel-head">
 330 │                 <h4>${window.t ? window.t('sharedActivity') : 'Aktivitas Bersama'}</h4>
 331 │                 <button type="button" class="btn-text" onclick="Router.navigate('S27')">${window.t ? window.t('all') : 'Semua'}</button>
 332 │               </div>
 333 │               <div class="tx-list mt-2">
 334 │                 ${acts.slice(0, 5).map(a => `
 335 │                   <div class="tx-card" onclick="Router.openOverlay('C23', { actId: '${a.id}' })">
 336 │                     <div class="tx-icon"><span class="actor-tag ${a.actor === 'Rina' ? 'actor-rina' : 'actor-dimas'}">${a.actor[0]}</span></div>
 337 │                     <div class="tx-details">
 338 │                       <strong>${a.merchant}</strong>
 339 │                       <span class="tx-sub">${a.actor} • ${a.category}</span>
 340 │                     </div>
 341 │                     <div class="tx-amount text-expense">${formatMoney(a.amount, true)}</div>
 342 │                   </div>
 343 │                 `).join('')}
 344 │               </div>
 345 │             </div>
 346 │           </div>
 347 │ 
 348 │           <div class="desktop-side-col">
 349 │             <div class="card desk-panel">
 350 │               <div class="desk-panel-head">
 351 │                 <h4>${window.t ? window.t('collabGoals') : 'Target Bersama'}</h4>
 352 │                 <button type="button" class="btn-text" onclick="Router.navigate('S32')">${window.t ? window.t('all') : 'Semua'}</button>
 353 │               </div>
 354 │               ${goals.map(g => `
 355 │                 <div class="card goal-card mb-2">
 356 │                   <strong>${g.name}</strong>
 357 │                   <div class="goal-amounts mt-1"><span>${formatMoney(g.saved)}</span><span class="text-xs text-secondary">/ ${formatMoney(g.target)}</span></div>
 358 │                 </div>
 359 │               `).join('')}
 360 │             </div>
 361 │           </div>
 362 │         </div>
 363 │       </div>
 364 │     `;
 365 │   };
 366 │ 
 367 │   DesktopShell.toggleAi = function() {
 368 │     const activeUser = window.DuoAuth ? DuoAuth.getCurrentUser() : null;
 369 │     if (!activeUser) {
 370 │       if (window.UI && window.UI.showToast) UI.showToast('Silakan login terlebih dahulu untuk mengakses DuoAI');
 371 │       return;
 372 │     }
 373 │     DuoState.isAiOpen = !DuoState.isAiOpen;
 374 │     this.syncAiPanel();
 375 │   };
 376 │ 
 377 │   DesktopShell.isAppOnlyMode = function() {
 378 │     return localStorage.getItem('duoai_app_only') === 'true';
 379 │   };
 380 │ 
 381 │   DesktopShell.getAiEngineMode = function() {
 382 │     return localStorage.getItem('duoai_engine_mode') || 'hybrid';
 383 │   };
 384 │ 
 385 │   DesktopShell.toggleAiEngine = function() {
 386 │     const current = this.getAiEngineMode();
 387 │     const next = current === 'hybrid' ? 'model_only' : 'hybrid';
 388 │     localStorage.setItem('duoai_engine_mode', next);
 389 │     this.syncAiModeUI();
 390 │     const modeName = next === 'hybrid' ? 'RAG + Model' : 'Model Only (No RAG)';
 391 │     if (window.UI && window.UI.showToast) {
 392 │       UI.showToast(`Mesin AI: ${modeName}`);
 393 │     }
 394 │   };
 395 │ 
 396 │   DesktopShell.toggleAiMode = function() {
 397 │     const next = !this.isAppOnlyMode();
 398 │     localStorage.setItem('duoai_app_only', next ? 'true' : 'false');
 399 │     this.syncAiModeUI();
 400 │     const modeName = next ? 'Khusus DuoWallet' : 'Full Knowledge Base';
 401 │     if (window.UI && window.UI.showToast) {
 402 │       UI.showToast(`Cakupan Dokumen: ${modeName}`);
 403 │     }
 404 │   };
 405 │ 
 406 │   DesktopShell.syncAiModeUI = function() {
 407 │     const isAppOnly = this.isAppOnlyMode();
 408 │     const label = isAppOnly ? 'Khusus DuoWallet' : 'Full Knowledge Base';
 409 │     const color = isAppOnly ? '#6366f1' : '#10b981';
 410 │ 
 411 │     const textDesk = document.getElementById('duoai-mode-text');
 412 │     const dotDesk = document.getElementById('duoai-mode-dot');
 413 │     if (textDesk) textDesk.textContent = label;
 414 │     if (dotDesk) dotDesk.style.background = color;
 415 │ 
 416 │     const textMob = document.getElementById('duoai-mobile-mode-text');
 417 │     const dotMob = document.getElementById('duoai-mobile-mode-dot');
 418 │     if (textMob) textMob.textContent = label;
 419 │     if (dotMob) dotMob.style.background = color;
 420 │ 
 421 │     // Sinkronisasi status Toggle Mesin AI (RAG vs Model Only)
 422 │     const engineMode = this.getAiEngineMode();
 423 │     const engineLabel = engineMode === 'hybrid' ? 'RAG Aktif' : 'Model Only';
 424 │     const engineColor = engineMode === 'hybrid' ? '#0ea5e9' : '#f59e0b';
 425 │ 
 426 │     const engTextDesk = document.getElementById('duoai-engine-text');
 427 │     const engDotDesk = document.getElementById('duoai-engine-dot');
 428 │     if (engTextDesk) engTextDesk.textContent = engineLabel;
 429 │     if (engDotDesk) engDotDesk.style.background = engineColor;
 430 │ 
 431 │     const engTextMob = document.getElementById('duoai-mobile-engine-text');
 432 │     const engDotMob = document.getElementById('duoai-mobile-engine-dot');
 433 │     if (engTextMob) engTextMob.textContent = engineLabel;
 434 │     if (engDotMob) engDotMob.style.background = engineColor;
 435 │   };
 436 │ 
 437 │   DesktopShell.syncAiPanel = function() {
 438 │     const p = document.getElementById('desktop-ai-panel');
 439 │     this.syncAiModeUI();
 440 │     if (!p) return;
 441 │     if (DuoState.isAiOpen) {
 442 │       p.classList.add('open');
 443 │       this.renderAiMessages();
 444 │       this.renderAiQuickChips();
 445 │     } else {
 446 │       p.classList.remove('open');
 447 │     }
 448 │   };
 449 │ 
 450 │   DesktopShell.renderAiMessages = function() {
 451 │     const c = document.getElementById('desk-ai-messages');
 452 │     if (!c) return;
 453 │     if (!DuoState.aiChatHistory || DuoState.aiChatHistory.length === 0) {
 454 │       if (window.UI && window.UI.initAiWelcomeMessage) UI.initAiWelcomeMessage();
 455 │     }
 456 │     c.innerHTML = (DuoState.aiChatHistory || []).map(m => {
 457 │       const isBot = m.role === 'assistant';
 458 │       const safe = window.Security ? window.Security.renderSafeMarkdown(m.text || '') : (m.text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br/>');
 459 │       const timeSafe = window.Security ? window.Security.escapeHtml(m.time || '') : (m.time || '');
 460 │       return `
 461 │         <div class="ai-msg-bubble ${isBot ? 'ai-bubble-bot' : 'ai-bubble-user'}">
 462 │           ${isBot ? '<div class="ai-bubble-avatar"><span class="material-symbols-rounded">auto_awesome</span></div>' : ''}
 463 │           <div class="ai-msg-content">
 464 │             <div class="ai-bubble-text">${safe}</div>
 465 │             <span class="ai-msg-time">${timeSafe}</span>
 466 │           </div>
 467 │         </div>
 468 │       `;
 469 │     }).join('');
 470 │     c.scrollTop = c.scrollHeight;
 471 │   };
 472 │ 
 473 │   DesktopShell.renderAiQuickChips = function() {
 474 │     const el = document.getElementById('desk-ai-quick-chips');
 475 │     if (!el) return;
 476 │     const isId = DuoState.lang === 'id';
 477 │     const isSu = DuoState.lang === 'su';
 478 │     const chips = isSu ? [
 479 │       { label: '🛒 Tiasa Balanja?', query: 'Naha wates dinten abdi aman kanggo jajan kopi?' },
 480 │       { label: '⚖️ Sambetan Dimas', query: 'Sabaraha total anu kedah ditaros ka Dimas?' },
 481 │       { label: '🎯 Status Udagan', query: 'Kumaha kamajuan udagan tabungan Liburan Bali?' },
 482 │       { label: '💡 Tips Hemat', query: 'Pasihan abdi tips hemat dumasar kana pangaluaran sasih ieu' }
 483 │     ] : isId ? [
 484 │       { label: '🛒 Aman Belanja?', query: 'Apakah batas harian saya aman untuk jajan kopi?' },
 485 │       { label: '⚖️ Hutang Dimas', query: 'Berapa total yang harus ditagih ke Dimas?' },
 486 │       { label: '🎯 Target Tabungan', query: 'Bagaimana progres target tabungan Liburan Bali?' },
 487 │       { label: '💡 Tips Hemat', query: 'Beri aku tips berhemat berdasarkan pengeluaran bulan ini' }
 488 │     ] : [
 489 │       { label: '🛒 Can I Spend?', query: 'Is my daily budget safe for extra spending today?' },
 490 │       { label: '⚖️ Dimas Debt', query: 'How much does Dimas owe me right now?' },
 491 │       { label: '💡 Savings Tips', query: 'Give me smart savings tips based on my spending' }
 492 │     ];
 493 │ 
 494 │     el.innerHTML = chips.map(c => `
 495 │       <button type="button" class="ai-quick-chip" onclick="DesktopShell.sendPrompt('${c.query.replace(/'/g, "\\'")}')">
 496 │         ${c.label}
 497 │       </button>
 498 │     `).join('');
 499 │   };
 500 │ 
 501 │   DesktopShell.sendPrompt = function(query) {
 502 │     const input = document.getElementById('desk-ai-input');
 503 │     if (input) input.value = query;
 504 │     this.handleAiSubmit();
 505 │   };
 506 │ 
 507 │   DesktopShell.handleAiSubmit = function() {
 508 │     const input = document.getElementById('desk-ai-input');
 509 │     if (!input) return;
 510 │     const text = input.value.trim();
 511 │     if (!text) return;
 512 │     const now = new Date();
 513 │     const timeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
 514 │     DuoState.aiChatHistory.push({ role: 'user', text, time: timeStr });
 515 │     input.value = '';
 516 │     this.renderAiMessages();
 517 │     const loadingTimeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
 518 │     const loadingMsg = { role: 'assistant', text: '...', time: loadingTimeStr, isLoading: true };
 519 │     DuoState.aiChatHistory.push(loadingMsg);
 520 │     this.renderAiMessages();
 521 │ 
 522 │     Promise.resolve(window.UI && window.UI.generateAiResponse ? UI.generateAiResponse(text) : 'OK')
 523 │       .then(reply => {
 524 │         const idx = DuoState.aiChatHistory.indexOf(loadingMsg);
 525 │         if (idx !== -1) DuoState.aiChatHistory.splice(idx, 1);
 526 │         DuoState.aiChatHistory.push({ role: 'assistant', text: reply, time: loadingTimeStr });
 527 │         this.renderAiMessages();
 528 │       })
 529 │       .catch(() => {
 530 │         const idx = DuoState.aiChatHistory.indexOf(loadingMsg);
 531 │         if (idx !== -1) DuoState.aiChatHistory.splice(idx, 1);
 532 │         DuoState.aiChatHistory.push({ role: 'assistant', text: 'Maaf, terjadi kendala saat memproses jawaban.', time: loadingTimeStr });
 533 │         this.renderAiMessages();
 534 │       });
 535 │   };
 536 │ })();
 537 │ 
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 368–372 | `if (!activeUser) { showToast(...); return; }` | Panel AI desktop juga **wajib login** (konsisten dengan mobile) |
| 378 | `=== 'true'` | LocalStorage menyimpan **string**, bukan boolean → perbandingan harus eksplisit |
| 387 | `current === 'hybrid' ? 'model_only' : 'hybrid'` | Hanya dua keadaan; tidak ada nilai ketiga |
| 409 | `isAppOnly ? '#6366f1' : '#10b981'` | Indigo = mode terbatas, hijau = mode penuh (isyarat visual) |
| 424 | `engineMode === 'hybrid' ? '#0ea5e9' : '#f59e0b'` | Biru = RAG aktif, oranye = model saja |
| 411–419 | 4 `getElementById` + guard | Elemen mobile & desktop **berbeda ID** → harus disinkronkan bersamaan |
| 439 | `this.syncAiModeUI()` dipanggil **sebelum** `if (!p) return` | Label tetap benar walau panel belum ada di DOM |
| 453–455 | `if (riwayat kosong) UI.initAiWelcomeMessage()` | Panel desktop meminjam fungsi welcome dari `app.js` |
| 458 | `window.Security ? ... : fallback` | **Defensive**: `desktop.js` dimuat sebelum `app.js`, jadi jangan asumsikan `Security` ada |
| 495 | `DesktopShell.sendPrompt('...')` | Chip desktop memanggil method shell, bukan `UI` |
| 522 | `Promise.resolve(...)` | Menormalkan nilai non-Promise (`'OK'`) agar `.then` tetap aman |
| 524–525 | `indexOf(loadingMsg)` + `splice` | Hapus pesan loading berdasarkan referensi objek |

**🧠 Sorotan Hafalan**

- 🧠 **2 key LocalStorage**: `duoai_app_only`, `duoai_engine_mode`.
- 🧠 `toggleAiMode` = **cakupan**; `toggleAiEngine` = **mesin** — jangan tertukar!
- 🧠 `syncAiModeUI` menyentuh **4 pasang** elemen (desktop + mobile, mode + engine).
- 🧠 `desktop.js` **537 baris**, dimuat **sebelum** `app.js` (lihat 3.8 baris 208 vs 215).

---

### 3.8 `websitekeuangan-v2/index.html` (217 baris) — Kerangka + Urutan Script

**📌 Ringkasan.** Satu halaman yang memuat **dua shell sekaligus**: mobile (`#prototype-frame`) dan desktop (`#desktop-app-shell`). Yang menentukan mana yang tampil adalah `UI.applyViewMode()` di `app.js` baris 791. Bagian terpenting untuk UTS: **urutan `<script>` di baris 206–215**.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–12 | `<head>` | Meta, font Inter + Material Symbols, `styles.css` |
| 14–26 | Global controls | Tombol ganti tampilan + ganti bahasa |
| 28–30 | Mobile shell | `#screen-container` (tempat layar di-render) |
| 32–79 | Bottom nav | 5 tombol: Pribadi `S12`, Bersama `S26`, Anggaran `S19`, Dompet `S34`, Lainnya `S40` |
| 67–78 | Widget status desktop | Safe-to-spend + info hutang Dimas (`S30`) |
| 81–86 | FAB AI | `#ai-fab-btn` → `UI.toggleAiChat()` |
| 88–107 | Drawer AI (header) | Backdrop + judul + tombol tutup |
| **109–125** | **Toggle mobile** | `duoai-mobile-mode-*` + `duoai-mobile-engine-*` |
| 127 | `#ai-chat-messages` | Wadah pesan mobile |
| 129–132 | Chip mobile | `#ai-quick-chips` |
| 134–139 | Form mobile | `#ai-user-input` → `UI.handleAiSubmit()` |
| 142–151 | Overlay/dialog/toast | `#overlay-container`, `#dialog-container`, `#toast-notification` |
| 154–163 | Desktop shell | Sidebar + header + konten |
| 165–202 | Panel AI desktop | Header, **toggle desktop (177–193)**, pesan, chip, form |
| 205–215 | **Urutan script** | `state` → `layout` → `desktop` → `screens_*` → `admin` → `overlays` → `app` |

**📄 Kode Lengkap `websitekeuangan-v2/index.html`**

````html
   1 │ <!doctype html>
   2 │ <html lang="en">
   3 │   <head>
   4 │     <meta charset="UTF-8" />
   5 │     <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
   6 │     <meta name="theme-color" content="#f8fafc" />
   7 │     <title>DuoWallet — Personal & Collab Finance</title>
   8 │     <link rel="preconnect" href="https://fonts.googleapis.com" />
   9 │     <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  10 │     <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,400,0,0" rel="stylesheet" />
  11 │     <link rel="stylesheet" href="./styles.css" />
  12 │   </head>
  13 │   <body>
  14 │     <!-- Global Controls: Desktop/Mobile Switcher & Language Switcher -->
  15 │     <header class="app-global-controls" aria-label="App Controls">
  16 │       <div class="controls-group">
  17 │         <button id="btn-toggle-view" class="control-pill-btn" onclick="UI.toggleViewMode()" title="Switch between Desktop and Mobile view">
  18 │           <span class="material-symbols-rounded" id="icon-view-mode">desktop_windows</span>
  19 │           <span id="lbl-view-mode">Tampilan Desktop</span>
  20 │         </button>
  21 │         <button id="btn-toggle-lang" class="control-pill-btn" onclick="UI.toggleLanguage()" title="Ganti Bahasa / Switch Language">
  22 │           <span class="lang-flag" id="lbl-lang-flag">🇮🇩</span>
  23 │           <span id="lbl-lang-code">ID</span>
  24 │         </button>
  25 │       </div>
  26 │     </header>
  27 │ 
  28 │     <main class="prototype-frame" id="prototype-frame" aria-label="DuoWallet App Frame">
  29 │       <!-- Screen Viewport -->
  30 │       <div id="screen-container" class="screen-container"></div>
  31 │ 
  32 │       <!-- Bottom / Sidebar Navigation (Screens S12–S44) -->
  33 │       <nav id="bottom-nav" class="bottom-nav hidden" aria-label="Main Navigation">
  34 │         <!-- Desktop Nav Header (Visible only in desktop mode) -->
  35 │         <div class="desktop-nav-brand">
  36 │           <div class="duo-mark-mini">
  37 │             <span class="ring ring--rina"></span>
  38 │             <span class="ring ring--dimas"></span>
  39 │           </div>
  40 │           <div>
  41 │             <strong class="desktop-brand-title">DuoWallet</strong>
  42 │             <span class="desktop-brand-sub">Smart Ledger</span>
  43 │           </div>
  44 │         </div>
  45 │ 
  46 │         <button id="nav-personal" class="bottom-nav-item active" onclick="Router.navigate('S12')">
  47 │           <span class="material-symbols-rounded">person</span>
  48 │           <span data-i18n="personal">Pribadi</span>
  49 │         </button>
  50 │         <button id="nav-collab" class="bottom-nav-item" onclick="Router.navigate('S26')">
  51 │           <span class="material-symbols-rounded">group</span>
  52 │           <span data-i18n="collab">Bersama</span>
  53 │         </button>
  54 │         <button id="nav-budgets" class="bottom-nav-item" onclick="Router.navigate('S19')">
  55 │           <span class="material-symbols-rounded">pie_chart</span>
  56 │           <span data-i18n="budgets">Anggaran</span>
  57 │         </button>
  58 │         <button id="nav-wallets" class="bottom-nav-item" onclick="Router.navigate('S34')">
  59 │           <span class="material-symbols-rounded">account_balance_wallet</span>
  60 │           <span data-i18n="wallets">Dompet</span>
  61 │         </button>
  62 │         <button id="nav-more" class="bottom-nav-item" onclick="Router.navigate('S40')">
  63 │           <span class="material-symbols-rounded">menu</span>
  64 │           <span data-i18n="more">Lainnya</span>
  65 │         </button>
  66 │ 
  67 │         <!-- Desktop Quick Status Widget -->
  68 │         <div class="desktop-quick-widget">
  69 │           <div class="quick-widget-header">
  70 │             <span class="material-symbols-rounded text-teal">shield</span>
  71 │             <span class="text-xs font-bold" data-i18n="safeToSpend">Aman Belanja</span>
  72 │           </div>
  73 │           <div class="quick-widget-amount" id="desktop-safe-spend">Rp 180.000<span class="text-xs">/hari</span></div>
  74 │           <div class="desktop-widget-debt" id="desktop-debt-info" onclick="Router.navigate('S30')">
  75 │             <span class="material-symbols-rounded icon-xs text-orange">balance</span>
  76 │             <span>Dimas: <strong>Rp 320.000</strong></span>
  77 │           </div>
  78 │         </div>
  79 │       </nav>
  80 │ 
  81 │       <!-- Floating AI Advisor FAB Button -->
  82 │       <button id="ai-fab-btn" class="ai-fab-button" onclick="UI.toggleAiChat()" aria-label="Buka DuoAI Penasihat Finansial" title="DuoAI Financial Advisor" style="display: none;">
  83 │         <div class="ai-fab-pulse"></div>
  84 │         <span class="material-symbols-rounded ai-fab-icon">auto_awesome</span>
  85 │         <span class="ai-fab-badge">DuoAI</span>
  86 │       </button>
  87 │ 
  88 │       <!-- AI Financial Advisor Drawer -->
  89 │       <div id="ai-chat-backdrop" class="ai-backdrop" onclick="UI.closeAiChat()"></div>
  90 │       <aside id="ai-chat-drawer" class="ai-drawer" aria-label="AI Financial Advisor">
  91 │         <div class="ai-drawer-header">
  92 │           <div class="ai-header-left">
  93 │             <div class="ai-avatar">
  94 │               <span class="material-symbols-rounded">auto_awesome</span>
  95 │             </div>
  96 │             <div>
  97 │               <h3 id="ai-drawer-title">DuoAI Penasihat Finansial</h3>
  98 │               <div class="ai-status-row">
  99 │                 <span class="ai-status-dot"></span>
 100 │                 <p id="ai-drawer-sub" class="ai-sub">Online • Analisis Finansial Cerdas</p>
 101 │               </div>
 102 │             </div>
 103 │           </div>
 104 │           <button class="icon-btn ai-close-btn" onclick="UI.closeAiChat()" aria-label="Tutup Chat AI">
 105 │             <span class="material-symbols-rounded">close</span>
 106 │           </button>
 107 │         </div>
 108 │ 
 109 │         <!-- Mode Cakupan Pengetahuan Switch & Mesin AI Toggle (Mobile) -->
 110 │         <div class="ai-mode-bar" style="padding: 6px 14px; background: rgba(99,102,241,0.06); border-bottom: 1px solid var(--border-light, #e2e8f0); display: flex; align-items: center; justify-content: space-between; font-size: 11px; flex-wrap: wrap; gap: 6px;">
 111 │           <div style="display: inline-flex; align-items: center; gap: 4px;">
 112 │             <span style="font-weight: 600; color: #475569;">Scope:</span>
 113 │             <button type="button" id="duoai-mobile-mode-btn" onclick="DesktopShell.toggleAiMode()" style="padding: 3px 8px; border-radius: 999px; border: 1px solid #cbd5e1; background: #ffffff; cursor: pointer; font-size: 10px; font-weight: 600; display: inline-flex; align-items: center; gap: 4px;">
 114 │               <span id="duoai-mobile-mode-dot" style="width: 7px; height: 7px; border-radius: 50%; background: #10b981;"></span>
 115 │               <span id="duoai-mobile-mode-text">Full Knowledge Base</span>
 116 │             </button>
 117 │           </div>
 118 │           <div style="display: inline-flex; align-items: center; gap: 4px;">
 119 │             <span style="font-weight: 600; color: #475569;">Mesin:</span>
 120 │             <button type="button" id="duoai-mobile-engine-btn" onclick="DesktopShell.toggleAiEngine()" style="padding: 3px 8px; border-radius: 999px; border: 1px solid #cbd5e1; background: #ffffff; cursor: pointer; font-size: 10px; font-weight: 600; display: inline-flex; align-items: center; gap: 4px;">
 121 │               <span id="duoai-mobile-engine-dot" style="width: 7px; height: 7px; border-radius: 50%; background: #0ea5e9;"></span>
 122 │               <span id="duoai-mobile-engine-text">RAG Aktif</span>
 123 │             </button>
 124 │           </div>
 125 │         </div>
 126 │ 
 127 │         <div id="ai-chat-messages" class="ai-messages-container"></div>
 128 │ 
 129 │         <div class="ai-quick-prompts-wrapper">
 130 │           <span class="quick-prompts-label" id="ai-quick-label">Saran Cepat:</span>
 131 │           <div class="ai-chips-scroll" id="ai-quick-chips"></div>
 132 │         </div>
 133 │ 
 134 │         <form class="ai-input-form" onsubmit="event.preventDefault(); UI.handleAiSubmit();">
 135 │           <input type="text" id="ai-user-input" class="ai-input" placeholder="Tanya tentang keuanganmu..." autocomplete="off" />
 136 │           <button type="submit" class="ai-send-btn" aria-label="Kirim">
 137 │             <span class="material-symbols-rounded">arrow_upward</span>
 138 │           </button>
 139 │         </form>
 140 │       </aside>
 141 │ 
 142 │       <!-- Bottom Sheet Overlays (C01–C23) -->
 143 │       <div id="overlay-backdrop" class="overlay-backdrop" onclick="Router.closeOverlay()"></div>
 144 │       <div id="overlay-container" class="overlay-container"></div>
 145 │ 
 146 │       <!-- Modal Dialogs (D01–D23) -->
 147 │       <div id="dialog-backdrop" class="dialog-backdrop" onclick="Router.closeDialog()"></div>
 148 │       <div id="dialog-container" class="dialog-container"></div>
 149 │ 
 150 │       <!-- Toast Notification Bar -->
 151 │       <div id="toast-notification" class="toast-notification" role="alert"></div>
 152 │     </main>
 153 │ 
 154 │     <!-- Desktop App Shell (Active when viewport >= 1024px or Desktop mode toggled) -->
 155 │     <div id="desktop-app-shell" class="desktop-app-shell" style="display: none;" aria-label="DuoWallet Desktop Shell">
 156 │       <!-- Desktop Sidebar -->
 157 │       <aside id="desktop-sidebar-container" class="desktop-sidebar" aria-label="Desktop Sidebar"></aside>
 158 │ 
 159 │       <!-- Desktop Main Viewport -->
 160 │       <div class="desktop-main-wrapper">
 161 │         <header id="desktop-header-container" class="desktop-header" aria-label="Desktop Top Header"></header>
 162 │         <main id="desktop-content-container" class="desktop-content-area" aria-label="Desktop Content"></main>
 163 │       </div>
 164 │ 
 165 │       <!-- Desktop AI Side Panel -->
 166 │       <aside id="desktop-ai-panel" class="desktop-ai-panel" aria-label="DuoAI Side Panel">
 167 │         <div class="desk-ai-head">
 168 │           <div class="flex items-center gap-2">
 169 │             <div class="ai-avatar"><span class="material-symbols-rounded">auto_awesome</span></div>
 170 │             <div>
 171 │               <strong>DuoAI Copilot</strong>
 172 │               <span class="text-xs text-secondary block">Financial Assistant</span>
 173 │             </div>
 174 │           </div>
 175 │           <button type="button" class="icon-btn" onclick="DesktopShell.toggleAi()"><span class="material-symbols-rounded">close</span></button>
 176 │         </div>
 177 │         <!-- Mode Cakupan Pengetahuan Switch & Mesin AI Toggle (Desktop) -->
 178 │         <div class="desk-ai-mode-bar" style="padding: 6px 14px; background: rgba(99,102,241,0.06); border-bottom: 1px solid var(--border-light, #e2e8f0); display: flex; align-items: center; justify-content: space-between; font-size: 11px; gap: 8px;">
 179 │           <div style="display: inline-flex; align-items: center; gap: 4px;">
 180 │             <span style="font-weight: 600; color: #475569;">Scope:</span>
 181 │             <button type="button" id="duoai-mode-btn" onclick="DesktopShell.toggleAiMode()" title="Batasi cakupan dokumen RAG (Khusus DuoWallet vs Full KB)" style="padding: 3px 8px; border-radius: 999px; border: 1px solid #cbd5e1; background: #ffffff; cursor: pointer; font-size: 10px; font-weight: 600; display: inline-flex; align-items: center; gap: 4px; transition: all 0.2s ease;">
 182 │               <span id="duoai-mode-dot" style="width: 7px; height: 7px; border-radius: 50%; background: #10b981;"></span>
 183 │               <span id="duoai-mode-text">Full Knowledge Base</span>
 184 │             </button>
 185 │           </div>
 186 │           <div style="display: inline-flex; align-items: center; gap: 4px;">
 187 │             <span style="font-weight: 600; color: #475569;">Mesin:</span>
 188 │             <button type="button" id="duoai-engine-btn" onclick="DesktopShell.toggleAiEngine()" title="Nyalakan/matikan retrieval RAG" style="padding: 3px 8px; border-radius: 999px; border: 1px solid #cbd5e1; background: #ffffff; cursor: pointer; font-size: 10px; font-weight: 600; display: inline-flex; align-items: center; gap: 4px; transition: all 0.2s ease;">
 189 │               <span id="duoai-engine-dot" style="width: 7px; height: 7px; border-radius: 50%; background: #0ea5e9;"></span>
 190 │               <span id="duoai-engine-text">RAG Aktif</span>
 191 │             </button>
 192 │           </div>
 193 │         </div>
 194 │         <div id="desk-ai-messages" class="desk-ai-messages-scroll"></div>
 195 │         <div class="desk-ai-prompts-bar">
 196 │           <div id="desk-ai-quick-chips" class="desk-ai-chips-flex"></div>
 197 │         </div>
 198 │         <form class="desk-ai-input-form" onsubmit="event.preventDefault(); DesktopShell.handleAiSubmit();">
 199 │           <input type="text" id="desk-ai-input" class="desk-ai-input" placeholder="Tanya tentang keuanganmu..." autocomplete="off" />
 200 │           <button type="submit" class="ai-send-btn" aria-label="Kirim"><span class="material-symbols-rounded">arrow_upward</span></button>
 201 │         </form>
 202 │       </aside>
 203 │     </div>
 204 │ 
 205 │     <!-- Logic & Screen Scripts -->
 206 │     <script src="./state.js"></script>
 207 │     <script src="./layout.js"></script>
 208 │     <script src="./desktop.js"></script>
 209 │     <script src="./screens_auth.js"></script>
 210 │     <script src="./screens_personal.js"></script>
 211 │     <script src="./screens_collab.js"></script>
 212 │     <script src="./screens_system.js"></script>
 213 │     <script src="./admin.js"></script>
 214 │     <script src="./components_overlays.js"></script>
 215 │     <script src="./app.js?v=20261104_3" defer></script>
 216 │   </body>
 217 │ </html>
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 82 | `style="display: none;"` pada FAB | FAB disembunyikan default; `applyViewMode()` yang menampilkannya |
| 89 | `onclick="UI.closeAiChat()"` pada backdrop | Klik di luar drawer = tutup (pola UX standar) |
| 113 | `onclick="DesktopShell.toggleAiMode()"` | Tombol **mobile** memanggil method **desktop** — satu sumber logika |
| 120 | `onclick="DesktopShell.toggleAiEngine()"` | Idem untuk mesin AI |
| 134 | `onsubmit="event.preventDefault(); UI.handleAiSubmit();"` | `preventDefault` mencegah reload halaman |
| 155 | `#desktop-app-shell` `display:none` | Default mobile; `applyViewMode` menukar visibilitas |
| 175 | `DesktopShell.toggleAi()` | Tombol tutup panel desktop |
| 206 | `state.js` **paling awal** | `DuoState`, `DuoAuth`, `Security` harus ada sebelum file lain |
| 208 | `desktop.js` sebelum `screens_*` | `screens_*.js` memakai `DesktopShell` |
| 215 | `app.js?v=20261104_3` **terakhir + `defer`** | `app.js` butuh semua objek lain; `defer` = eksekusi setelah HTML selesai di-parse |

⚠️ **Jebakan dosen**: *"Kenapa `app.js` pakai `defer` sedangkan yang lain tidak?"*
✅ **Jawab**: Karena `app.js` mendaftarkan `DOMContentLoaded` (baris 1975) **dan** memanggil `Router.renderApp()` yang membutuhkan seluruh elemen DOM. `defer` menjamin skrip dieksekusi setelah dokumen selesai di-parse, tanpa memblokir render. File lain dimuat sinkron karena hanya **mendefinisikan** objek (tidak menyentuh DOM saat dimuat).

**🧠 Sorotan Hafalan**

- 🧠 **Urutan script**: `state` → `layout` → `desktop` → `screens_*` → `admin` → `overlays` → `app`.
- 🧠 **2 set ID toggle**: `duoai-mode-*` (desktop) dan `duoai-mobile-mode-*` (mobile).
- 🧠 Form AI memakai `onsubmit` + `preventDefault` → kirim via Enter.
- 🧠 `index.html` **217 baris**, tanpa framework (vanilla + Material Symbols).

---

### 3.9 File Pendukung — Rujukan ke Lampiran

Agar Bagian 3 tetap fokus pada **alur RAG + AI**, 14 file pendukung ditempatkan di **Lampiran A** dengan format bedah yang sama (Ringkasan → Peta Baris → Kode Lengkap → Bedah → Sorotan):

| Lampiran | File | Kenapa dipisah |
|---|---|---|
| A.1 | `state.js` (982) | Fondasi data; dibahas mendalam di lampiran |
| A.2 | `generate_dataset.py` (298) | Pipeline dataset (bukan runtime) |
| A.3–A.5 | 3 file test (140) | Verifikasi, bukan fitur |
| A.6–A.8 | `Modelfile`, `Dockerfile.rag`, `init-ollama.sh` (93) | Konfigurasi image/model |
| A.9 | 5 file `knowledge-base/*.md` (91) | Isi pengetahuan (bukan kode) |
| A.10 | `duoai_training_dataset.jsonl` (66) | Data latih |

---

### 3.10 `app/__init__.py` (1 baris) — Penanda Package

**📌 Ringkasan.** File kosong (atau berisi satu komentar). Kehadirannya membuat folder `app/` dikenali Python sebagai **package**, sehingga `from app.vector_store import VectorStore` (di `rag_engine.py` baris 28) bisa berjalan. Tanpa file ini, import tersebut gagal saat dijalankan dari direktori lain.

**📄 Kode Lengkap `app/__init__.py`**

````python
   1 │ # app package for NALA / DuoAI vector store & RAG
````


**🧠 Sorotan Hafalan**

- 🧠 **1 baris** — file terpendek di proyek, tapi **wajib** ada.
- 🧠 Tanpa `__init__.py`: `ModuleNotFoundError: No module named 'app'`.
- 🧠 `Dockerfile.rag` menyalin seluruh folder `app/` (lihat Lampiran A.7).

---

## 📐 BAGIAN 4 — KONSEP & RUMUS INTI (WAJIB PAHAM SEMUA ROLE)

### 4.1 RAG vs Fine-Tuning (Pertanyaan Wajib Muncul) 💡
- ⚠️ **Dosen**: *"Kenapa tidak fine-tuning saja?"*
- ✅ **Jawab**: *"Fine-tuning itu seperti menyuruh calon dokter menghafal jutaan jadwal piket dengan sekolah berbulan-bulan — mahal, dan begitu jadwal berubah harus sekolah ulang. RAG itu **ujian open-book**: AI sudah bisa menalar bahasa, saat ujian kita taruh SOP & saldo terbaru di hadapannya. Fakta bisa diupdate 0 detik retrain — cukup index dokumen baru."*

| Aspek | Fine-tuning | RAG (proyek ini) |
|---|---|---|
| Biaya | GPU berjam-jam per iterasi | 0 (hanya index ulang) |
| Update fakta | Perlu latih ulang | Cukup tambah file di `knowledge-base/` |
| Sumber kebenaran | Tersebar di bobot (sulit diaudit) | Terlihat di `sources` jawaban |
| Halusinasi | Tinggi untuk data spesifik | Ditekan karena konteks disodorkan |

### 4.2 Lexical (BM25/LIKE) vs Semantic (k-NN)

| Aspek | BM25 / SQL LIKE | k-NN Vector Search |
|---|---|---|
| Cocokkan apa? | **Huruf** persis | **Makna** (vektor 768-D) |
| "biaya kuliah" vs "uang pangkal" | ❌ Tidak cocok | ✅ Cocok (mirip makna) |
| Kekuatan | Akronim/kode unik (`KRS-2024`) | Pertanyaan natural |
| Kelemahan | Salah ketik = gagal | Butuh model embedding |

### 4.3 Rumus Cosine Similarity & Teorema Unit-Vector 🧠

```
                A · B                 Σ (aᵢ × bᵢ)
cos(θ) = ───────────────────  =  ─────────────────────────
           ‖A‖ · ‖B‖              √Σaᵢ² × √Σbᵢ²
```

Implementasinya **manual** di `rag_engine.py` baris 142–148 (tanpa numpy):

```
142 │ def _cos(a, b):
143 │     if not a or not b or len(a) != len(b):
144 │         return 0.0
145 │     dot = sum(x * y for x, y in zip(a, b))
146 │     na = math.sqrt(sum(x * x for x in a))
147 │     nb = math.sqrt(sum(y * y for y in b))
148 │     return dot / (na * nb) if na and nb else 0.0
```

- Skor **1** = arah sama persis; **0** = tidak berhubungan.
- 🧠 **Teorema**: `nomic-embed-text` menghasilkan **unit-vector** (‖A‖ = ‖B‖ = 1), sehingga **Cosine, L2, dan Dot Product menghasilkan ranking identik** — metrik apa pun, urutan hasil sama. Inilah alasan `space_type: cosinesimil` (3.3 baris 93) aman dipakai.
- 💡 **Analogi**: vektor seperti **jarum kompas arah makna**; cosine mengukur sudut antar jarum, bukan panjangnya.

### 4.4 Rumus Safe-to-Spend 🧠 (Role DA wajib hafal mati)

**Rumus kode asli** (`state.js` baris 970–981):

```
surplus        = max(0, saldoPribadi − tagihanBelumLunas − komitmenGoal − safetyBuffer)
Safe-to-Spend  = floor(surplus / max(1, hariTersisa))
```

```
                    Saldo Pribadi − Tagihan − Komitmen Goal − Buffer
Safe-to-Spend/hari = ────────────────────────────────────────────────
                              max(1, Hari Tersisa)
```

| Variabel | Sumber | Default |
|---|---|---|
| `saldoPribadi` | `getPersonalBalance()` | dari `DataBible` |
| `tagihanBelumLunas` | `bills.personal` dengan `status !== 'Paid'` | — |
| `komitmenGoal` | Σ `goals.personal[].monthlyCommitment` | — |
| `safetyBuffer` | `data.safetyBuffer` | **Rp 500.000** |
| `hariTersisa` | `data.daysLeftInMonth` | **8** |

💡 **Analogi**: sisa makanan di kulkas, **dikurangi porsi yang sudah dijanjikan** (tagihan & tabungan), baru dibagi rata untuk sisa hari — biar tidak kehabisan sebelum gajian.

⚠️ **Jebakan dosen**: *"Kenapa ada `max(0, …)` dan `max(1, …)`?"*
✅ **Jawab**: `max(0, …)` mencegah Safe-to-Spend **negatif** (defisit ditampilkan 0, bukan angka minus yang membingungkan); `max(1, …)` mencegah **pembagian nol** saat hari tersisa 0.

### 4.5 Angka-Angka Kunci Se-Sistem 🧠 (kartu hafalan pusat)

| Angka | Arti | Bukti di kode |
|---|---|---|
| **768** | Dimensi vektor `nomic-embed-text` | `vector_store.py` l.72 |
| **800** | `MAX_CHUNK` karakter | `rag_engine.py` l.40 |
| **5** | `TOP_K` dokumen | `rag_engine.py` l.39 |
| **32** | `BATCH` embedding | `rag_engine.py` l.41 |
| **3B / Q4_K_M** | LLaMA 3.2 3B kuantisasi 4-bit (~2 GB RAM) | `Modelfile` |
| **0.1** | `temperature` inferensi | `app.js` l.1756 |
| **0.9** | `top_p` di Modelfile | `Modelfile` |
| **4** | Pesan riwayat multi-turn | `app.js` l.1734 |
| **15 s / 120 s / 6 s** | Timeout RAG / chat / tes endpoint | `app.js` l.1630, 1748, 749 |
| **300 s / 60 s** | `proxy_read_timeout` nginx | `nginx.conf` l.25, 43 |
| **8080 / 8000 / 9200 / 5601 / 11434** | 5 port container | `docker-compose.yml` |
| **Rp 500.000** | Default `safetyBuffer` | `state.js` l.967 |
| **8** | Default `daysLeftInMonth` | `state.js` l.978 |

### 4.6 Metrik Evaluasi

| Metrik | Definisi | Target/Capaian |
|---|---|---|
| **Recall@5** | % dokumen jawaban benar muncul di 5 teratas | 100% pada dataset uji |
| **Action Exact Match** | Akurasi parameter JSON (nominal/kategori/wallet) | > 95% |
| **TTFT** | Time to First Token | ~350 ms (GPU Metal) |
| **Fallback rate** | % request yang jatuh ke regex | 0% saat stack normal |

---

## ⭐ BAGIAN 5 — FITUR TERBARU (PEMBEDA NILAI KELOMPOK KALIAN)

> ⚠️ Dosen paling suka bertanya *"apa modifikasi kalian?"* — 5 fitur ini jawabannya. Hafalkan **masalah → solusi → hasil → bukti baris**.

### 5.1 Engine Toggle: Hybrid (RAG) ↔ Model Only 🧠
- **Masalah**: Perlu membuktikan kontribusi RAG vs model murni saat demo.
- **Solusi**: Key `duoai_engine_mode` di LocalStorage; `'model_only'` membuat `isRagActive = false` (l.1606) sehingga seluruh blok fetch `/rag/query` (l.1627) **dilewati**.
- **Hasil**: Demo A/B langsung — "dengan RAG jawab akurat, tanpa RAG bisa keliru soal SOP".
- **Bukti kode**: `desktop.js` l.381–394 (pengubah) + `app.js` l.1604–1606, 1627 (pembaca).

### 5.2 Interceptor Deterministik Hutang Dimas 🧠
- **Masalah**: Model 3B kadang halusinasi angka hutang (menjawab Rp 100rb padahal Rp 320rb).
- **Solusi**: Regex intent (l.1615–1617) → `return` **langsung** dari `DuoState.getSettleUpTotal()`, 3 bahasa × 2 sudut pandang (l.1662–1676). Model **tidak dipanggil sama sekali**.
- **Hasil**: Akurasi 100% untuk data finansial kritis; latensi ~0 ms.
- 💡 **Analogi**: Kasir tidak bertanya ke koki untuk harga menu — harga sudah tertulis di daftar (state).

### 5.3 Multi-Turn Memory (4 Pesan Terakhir) 🧠
- **Masalah**: Payload lama hanya `[system, user]` → AI amnesia, tidak paham *"kalau yang kedua tadi siapa?"*.
- **Solusi**: `DuoState.aiChatHistory.filter(m => !m.isLoading && m.text && m.text !== '...' && !m.text.includes('Halo Rina! 👋')).slice(-4)` (l.1729–1745).
- **Hasil**: Percakapan lanjutan dipahami tanpa mengulang konteks; payload tetap hemat token.
- ⚠️ **Catatan jujur**: filter menyaring teks yang memuat `'Halo Rina! 👋'` saja. Sapaan versi Sunda/Inggris tidak tersaring — ikut terkirim sebagai konteks (tidak fatal, hanya menambah token).

### 5.4 Anti-Robotic + Constraint Guards di Prompt 🧠
- **Masalah**: (a) jawaban kaku *"Menurut informasi di Knowledge Base…"*; (b) diminta presiden 1–7 tetap keluar nomor 8 (*pattern-completion bias*); (c) pertanyaan ganda dijawab salah pasangan.
- **Solusi**: 3 direktif di system prompt (l.1717–1721): ban *boilerplate*, *negative constraint* ("DILARANG KERAS sebut presiden ke-8"), dan *dual-query guard*.
- **Hasil teruji**: *"urutkan presiden 1–7"* → berhenti di Joko Widodo; *"presiden saat ini dan yang kedua"* → "Prabowo Subianto; presiden kedua Soeharto."

### 5.5 Dua Mode Cakupan (App-Only vs Full KB) 🧠
- **Masalah**: Saat demo, dosen bisa bertanya hal di luar aplikasi dan AI menjawab ngawur.
- **Solusi**: `duoai_app_only` mengaktifkan **tiga lapis** pembatas:
  1. **Pre-guard** regex menolak 12 kata kunci kampus (l.1609–1612).
  2. **Prompt** diganti versi ketat + aturan penolakan baku (l.1681–1698).
  3. **Konteks RAG difilter** hanya dokumen `duowallet` dan membuang paragraf `cuti/krs/presiden` (l.1643–1653).
- **Hasil**: Dua perilaku kontras yang bisa didemokan dalam 10 detik.

---

## 🎯 BAGIAN 6 — MATRIKS HAFALAN PER ROLE (SIAPA HAFAL APA)

> **Aturan anti-bingung**: setiap orang hafal **3 hal**: (1) tabel angka pusat (Bagian 4.5 — semua role), (2) alur GARIP-OF (semua role), (3) kolom khusus role di bawah. **Jangan hafal kolom role lain** — cukup paham garis besarnya.

### Tabel Silang "Siapa Hafal Apa"

| Materi | DA | DS | DE | MLE |
|---|---|---|---|---|
| Angka pusat (4.5) | ✅ | ✅ | ✅ | ✅ |
| Alur GARIP-OF | ✅ | ✅ | ✅ | ✅ |
| Rumus Safe-to-Spend & split-bill | ✅ hafal mati | paham | paham | paham |
| Chunking, embedding, k-NN, cosine | paham | ✅ hafal mati | ✅ hafal mati | paham |
| Docker, nginx proxy, port, LocalStorage | paham | paham | ✅ hafal mati | paham |
| Modelfile, temperature, benchmark TTFT | paham | ✅ hafal mati | paham | ✅ hafal mati |
| Interceptor + 2 toggle (Bagian 5) | ✅ (demo UI) | ✅ (prompt) | ✅ (state/LocalStorage) | ✅ (inferensi) |
| **Bagian modul yang dibaca** | 3.6–3.8, Lampiran B | 3.1, 3.6, Lampiran A.2/A.6/A.10 | 3.1–3.5, Lampiran A.1/A.7/A.8 | 3.5a, Lampiran A.6–A.8 |

### 6.1 🟢 DATA ANALYST (DA) — "Juru Bicara Bisnis"
**File wajib kuasai**: `screens_personal.js` (Lampiran B.1), `screens_collab.js` (B.2), `desktop.js` (3.7), `state.js` (A.1), `PANDUAN_PENGGUNA.md`

**Hafalan khusus** 🧠:
1. Rumus Safe-to-Spend (4.4) + analogi kulkas.
2. 6 kategori anggaran: *Food & Drinks, Transport, Bills & Utilities, Groceries, Entertainment, Shopping*.
3. Logika settle-up: hitung **selisih bersih** (`getSettleUpTotal`, `state.js` l.960–964) → **1× transfer**, bukan bolak-balik.
4. SUS (*System Usability Scale*): 10 pertanyaan baku, target skor > 75 (grade B+).
5. Demo toggle: Hybrid ↔ Model Only = bukti kontribusi RAG ke pengguna.

**3 pertanyaan pembantaian khas DA** ⚠️
1. *"Apa bukti Safe-to-Spend efektif?"* → ✅ *"Diproyeksikan langsung ke kartu dashboard & ke prompt AI; saat user tanya 'boleh jajan kopi?', sistem menghitung apakah kuota harian jadi minus."*
2. *"Kenapa SUS, bukan survei biasa?"* → ✅ *"SUS standar global, validitas teruji puluhan tahun — skor kami bisa dibandingkan dengan tolok ukur industri."*
3. *"Kenapa split 50:50?"* → ✅ *"Default sederhana untuk pasangan muda; sistem siap persentase kustom (`split_ratio`)."*

### 6.2 🔵 DATA SCIENTIST (DS) — "Arsitek Otak AI"
**File wajib kuasai**: `Modelfile` (A.6), `generate_dataset.py` (A.2), `duoai_training_dataset.jsonl` (A.10), prompt di `app.js` l.1679–1727 (3.6)

**Hafalan khusus** 🧠:
1. Struktur ChatML: 3 peran `system`/`user`/`assistant`; JSONL: **1 baris = 1 dialog**.
2. Modelfile: `temperature 0.1` (deterministik), `top_p 0.9` (variasi kosakata), `stop "<|eot_id|>"` (stop giliran LLaMA-3).
3. 3 direktif prompt (5.4): anti-robotic, *negative constraint*, *dual-query guard*.
4. Metrik: Recall@5 (100%), Action EM (>95%), **66 dialog** sintetis (4 pilar).
5. **Dynamic State Injection**: saldo real-time disuntik ke system prompt (bukan ke training).

**3 pertanyaan pembantaian khas DS** ⚠️
1. *"Kenapa model 3B, bukan 7B/70B?"* → ✅ *"On-device: RAM ~2 GB (4-bit), >25 token/detik di laptop biasa, penalaran instruksi memadai + fallback deterministik."*
2. *"Temperature kenapa 0.1?"* → ✅ *"Domain finansial butuh kepatuhan angka & format JSON, bukan kreativitas."*
3. *"Bagaimana mencegah halusinasi?"* → ✅ *"3 lapis: RAG grounding, interceptor deterministik untuk angka kritis, prompt yang memaksa merujuk konteks."*

### 6.3 🟠 DATA ENGINEER (DE) — "Penjaga Pipa Data"
**File wajib kuasai**: `rag_engine.py` (3.1), `app/vector_store.py` (3.3), `app/ingest.py` (3.4), `docker-compose.yml` (3.5a), `nginx.conf` (3.5b), `state.js` (A.1)

**Hafalan khusus** 🧠:
1. Pipeline ingestion 5 langkah (3.4) + analogi stok bahan.
2. Chunking: *heading-aware* → bungkus paragraf sampai ~800 karakter + label `[file > seksi]`.
3. Idempotency: `PUT /_doc/{filename}` + `refresh=true` → dijalankan berulang tetap 1 set dokumen.
4. 3 lapis ketahanan: OpenSearch → cache `.rag_index_cache.json` → regex frontend.
5. 5 port & rute proxy: 8080 → (`/api`→11434, `/rag`→8000), 9200 internal, 5601 GUI.
6. LocalStorage: persist 0 ms, *offline-first*, data tetap ada walau tab ditutup.

**3 pertanyaan pembantaian khas DE** ⚠️
1. *"Kalau OpenSearch mati mendadak?"* → ✅ *"Fallback ke cache in-memory `.rag_index_cache.json`; cosine dihitung lokal — user tidak pernah lihat crash."*
2. *"Ingestion dijalankan 2×, dobel dong?"* → ✅ *"Tidak — `doc_id` = nama file, `PUT` menimpa (idempoten)."*
3. *"Kenapa LocalStorage, bukan PostgreSQL?"* → ✅ *"Prototipe offline-first: latensi 0 ms, tanpa server DB, privasi data tetap di perangkat user."*

### 6.4 🔴 ML ENGINEER (MLE) — "Operator Mesin Inferensi"
**File wajib kuasai**: `docker/init-ollama.sh` (A.8), `doc/Modelfile` (A.6), `docker/Dockerfile.rag` (A.7), fallback `app.js` l.1797–1971 (3.6)

**Hafalan khusus** 🧠:
1. Benchmark: GPU Metal **28,5 tok/s** (TTFT ~350 ms) vs CPU Docker **2,1 tok/s** (TTFT ~12,8 s) → **13×**.
2. Dual-priority upstream nginx: `host.docker.internal` (GPU) dulu → `ollama` container sebagai `backup`.
3. Perintah ops: `curl :11434/api/tags` (cek model), `ollama list` di container, `curl :8000/health`.
4. Timeout & abort: chat **120 s**, RAG **15 s**, tes endpoint **6 s**; kegagalan → regex fallback.
5. Kuantisasi **Q4_K_M** → RAM ~2 GB; *context window* LLaMA 3.2 = **8.192 token**.

**3 pertanyaan pembantaian khas MLE** ⚠️
1. *"Laptop RAM 4 GB bisa jalan?"* → ✅ *"Ya — 3B 4-bit ~2 GB; kalau OpenSearch berat, jalankan tanpa `--profile opensearch` (fallback cache aktif)."*
2. *"Kenapa Ollama di host lebih cepat dari container?"* → ✅ *"Docker Desktop macOS terisolasi dari GPU Metal (VM Linux) — 13× lebih lambat, makanya dual-upstream."*
3. *"Latensi paling buruk seburuk apa?"* → ✅ *"Timeout 120 s lalu degrade ke parser regex — transaksi tetap tercatat, user tidak melihat error."*

---

## 💬 BAGIAN 7 — BANK Q&A SIDANG TERKURASI (20 TERBAIK)

> Format ringkas agar mudah hafal. Jawaban maksimal 2–3 kalimat — ucapkan dengan percaya diri. Kolom "Bukti" menunjukkan tempat kode yang bisa langsung dibuka.

**Konsep RAG & Model**

| # | Pertanyaan | Jawaban | Bukti |
|---|---|---|---|
| 1 | Apa itu RAG dalam 1 kalimat? | *Retrieval-Augmented Generation*: ambil dokumen relevan dulu (OpenSearch), baru AI menyusun jawaban berdasarkan konteks itu. | 3.1 `query()` |
| 2 | Modelnya belajar dari mana? | LLaMA 3.2 3B *pretrained* publik; pengetahuan lokal disuntik via RAG + *state injection*, bukan *retraining*. | 3.6 l.1679–1727 |
| 3 | Kenapa tidak LangChain? | *Zero-dependency* stdlib Python: ringan, transparan baris-per-baris, tidak kena *breaking changes* framework. | 3.1 l.13–21 |

**Infrastruktur**

| # | Pertanyaan | Jawaban | Bukti |
|---|---|---|---|
| 4 | Sebutkan 5 container & portnya! | Web-Nginx **8080**, RAG **8000**, OpenSearch **9200**, Dashboards **5601**, Ollama **11434**. | 3.5a |
| 5 | CORS bagaimana? | *Same-origin* via nginx: semua lewat 8080, nginx mem-proxy ke backend. | 3.5b l.21–44 |
| 6 | Security OpenSearch? | `plugins.security.disabled=true` khusus dev lokal; jaringan privat antar container Docker. | 3.5a l.79 |
| 7 | Kenapa RAG tidak diekspos ke host? | Hanya diakses lewat nginx `/rag/` → mengurangi permukaan serangan. | 3.5a l.56 |

**Data & Retrieval**

| # | Pertanyaan | Jawaban | Bukti |
|---|---|---|---|
| 8 | Ukuran chunk kenapa 800? | ~150–200 kata: cukup utuh satu pasal SOP, hemat token (5 chunk ≈ 1.000 dari 8.192 token *context*). | 3.1 l.40 |
| 9 | Top-K kenapa 5? | Antisipasi *cosine cramping*: dokumen SOP panjang tetap masuk meski skornya bukan tertinggi. | 3.1 l.38–39 |
| 10 | HNSW itu apa? | Graf berlapis untuk k-NN aproksimasi — pencarian ~O(log N), skalabel ke ratusan ribu dokumen. | 3.3 l.94 |
| 11 | Idempotency ingestion lewat apa? | `doc_id` = nama file + `PUT`: dijalankan 100× hasilnya tetap 1 set dokumen. | 3.4 l.49, 3.3 l.115 |
| 12 | Kalau model embedding diganti? | Cache otomatis tidak valid (`model` ikut disimpan di cache) → index dibangun ulang. | 3.1 l.191 |

**AI Copilot & Frontend**

| # | Pertanyaan | Jawaban | Bukti |
|---|---|---|---|
| 13 | Bagaimana AI tahu saldo user? | *Dynamic State Injection*: saldo/hutang/safe-to-spend disuntik ke system prompt tiap request. | 3.6 l.1683–1688 |
| 14 | Output AI bentuknya apa? | Blok JSON action (`record_transaction` / `record_collab_expense` / `record_income`) → diparse & dimutasi ke `DuoState`. | 3.6 l.1762–1789, 1491–1576 |
| 15 | Format nominal gaul didukung? | Ya: `25rb/25k/25.000/1.5jt` diparse di model **dan** di fallback regex. | 3.6 l.1770–1784, 1803–1815 |
| 16 | Bahasa Sunda? | UI 3 bahasa (id/su/en); dataset sintetis memuat dialog Sunda; interceptor hutang pun 3 bahasa. | 3.6 l.1663–1675, A.2 |
| 17 | Hutang Dimas kenapa tidak dijawab AI? | Interceptor deterministik: angka dari state langsung — akurasi 100%, anti-halusinasi. | 3.6 l.1661–1676 |

**Fitur Baru (poin nilai plus)**

| # | Pertanyaan | Jawaban | Bukti |
|---|---|---|---|
| 18 | Modifikasi terbaru kalian? | 5 fitur: *engine toggle*, interceptor hutang, *multi-turn* 4 pesan, *prompt guards*, dua mode cakupan. | Bagian 5 |
| 19 | Buktikan multi-turn bekerja! | Demo: tanya *"presiden ke-2 siapa?"* lalu *"terus yang sekarang?"* — AI paham konteks tanpa sebut ulang. | 3.6 l.1729–1745 |
| 20 | Kalau diberi 1 bulan lagi? | *Hybrid search* RRF (BM25 + k-NN), *cross-encoder reranker*, dan sinkronisasi multi-user *realtime*. | — |

---

## 🃏 BAGIAN 8 — KARTU KILAT (FLASHCARDS) & CHEAT SHEET 1 HALAMAN

### 8.1 Flashcards Alur & Konsep 🔁

| Q (tutup kolom kanan!) | A |
|---|---|
| 7 stasiun pipeline chat? | **GARIP-OF**: Guard, Ambil state, RAG, Interceptor, Prompt, Ollama, Fallback |
| 5 container + port? | Web 8080, RAG 8000, OpenSearch 9200, Dashboards 5601, Ollama 11434 |
| RAG = ? | *Open-book exam*: retrieval dulu, generate kemudian |
| Chunking strategy? | *Heading-aware* + bungkus paragraf sampai 800 karakter, label `[file > seksi]` |
| Dimensi embedding? | 768 (`nomic-embed-text`) |
| TOP_K & alasannya? | 5 — antisipasi *cosine cramping* |
| 3 metrik distance identik karena? | *Unit-vector* ‖A‖ = 1 → cosine, L2, dot *ranking* sama |
| Temperature & top_p? | 0.1 & 0.9 |
| Stop token LLaMA-3? | `eot_id` di antara kurung siku |
| Idempotency lewat apa? | `PUT /_doc/{filename}` + `refresh=true` |
| 3 lapis *fault-tolerance*? | OpenSearch → cache JSON → regex frontend |
| GPU vs CPU Docker? | 28,5 vs 2,1 tok/s (13×) |
| Endpoint RAG dari frontend? | `POST /rag/query` body `{query, top_k}` |
| 2 toggle & LocalStorage key? | `duoai_app_only` (cakupan) & `duoai_engine_mode` (hybrid/model_only) |
| Hutang Dimas dijawab siapa? | Interceptor JS dari state — bukan AI |
| Multi-turn berapa pesan? | 4 terakhir via `slice(-4)` |
| Safe-to-Spend rumusnya? | `max(0, saldo − tagihan − goal − buffer) / max(1, hari)` |
| Buffer default? | Rp 500.000 |
| Baris `generateAiResponse`? | `app.js` 1579–1971 |
| File terbesar & barisnya? | `app.js` 2.015 baris |
| Kenapa `app.js` pakai `defer`? | Butuh seluruh DOM & objek lain sudah terdefinisi |

### 8.2 Cheat Sheet 1 Halaman (cetak/foto — bawa saat ujian)

```
┌─ ANGKA EMAS ──────────────────────────────────────────────┐
│ 768-D embed │ 800 chunk │ TOP_K 5 │ BATCH 32 │ temp 0.1    │
│ 3B Q4_K_M ~2GB │ 4 pesan multi-turn │ 28,5 tok/s GPU Metal│
│ timeout: RAG 15s │ chat 120s │ tes endpoint 6s            │
│ buffer Rp 500.000 │ hari default 8 │ context 8.192 token  │
├─ ALUR GARIP-OF (app.js 1579–1971) ────────────────────────┤
│ G uard regex → A mbil state → R AG fetch → I nterceptor    │
│ → P rompt (+riwayat 4) → O llama temp 0.1 → F allback      │
├─ FITUR BARU (SEBUT SAAT DITANYA MODIFIKASI!) ─────────────┤
│ 1. Toggle engine hybrid/model_only                         │
│ 2. Interceptor hutang deterministik (3 bahasa × 2 sudut)   │
│ 3. Multi-turn memory slice(-4)                             │
│ 4. Prompt guards: anti-robotic / batas rentang / dual-query│
│ 5. Dua mode cakupan: App-Only (3 lapis filter) vs Full KB  │
├─ RUMUS ───────────────────────────────────────────────────┤
│ Safe-to-Spend = max(0, saldo−tagihan−goal−buffer)/hari    │
│ cosine = (A·B)/(‖A‖·‖B‖)   [unit-vector → ranking ≡]       │
├─ PETA FILE ───────────────────────────────────────────────┤
│ rag_engine.py 327 │ vector_store 136 │ ingest 55           │
│ app.js 2015 │ desktop 537 │ index.html 217 │ state 982      │
│ Modelfile 64 │ dataset 66 dialog │ KB 5 file (91 baris)    │
└───────────────────────────────────────────────────────────┘
```

### 8.3 Ritual Sebelum Ujian 🎓
1. Tidur cukup — konsolidasi hafalan terjadi saat tidur.
2. Pagi hari: ulang **8.1** (tutup kolom kanan, ucapkan jawaban).
3. Saat ditanya: mulai dari **alur besar (GARIP-OF)** → baru turun ke detail baris.
4. Tidak tahu detail? Jujur + tunjuk arsitektur: *"Secara arsitektur, tahap ini ada di stasiun X; kodenya kami tampilkan lengkap di Bagian 3 modul."*

---

## 📚 LAMPIRAN A — KODE PENDUKUNG (LENGKAP)

> Format sama seperti Bagian 3: **Ringkasan → Peta Baris → Kode Lengkap → Sorotan**.

### A.1 `websitekeuangan-v2/state.js` (982 baris) — Fondasi Data

**📌 Ringkasan.** Jantung data aplikasi: `DataBible` (data demo), `formatMoney`, kamus 3 bahasa, `Security` (sanitasi XSS), `DEFAULT_USERS`, `DuoAuth` (login/registrasi/RBAC), dan `DuoState` (state global + `persist()` ke LocalStorage). Semua angka yang dibaca `generateAiResponse` berasal dari sini.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 2–268 | `DataBible` | Dataset demo lengkap (user, wallet, transaksi, budget, goals, bills, skor) |
| 271–280 | `formatMoney` | `Rp 1.250.000`, opsi tanda `+/−` |
| 283–608 | `window.translations` | Kamus `id`/`en`/`su` |
| 610–614 | `window.t(key)` | Terjemahan dengan fallback ke `en` lalu ke `key` |
| 617–644 | `Security` | `escapeHtml`, `sanitizeText`, `validateAmount`, `renderSafeMarkdown` |
| 647–708 | `DEFAULT_USERS` | 5 akun demo (Rina, Dimas, admin, finance, AI) |
| 710–819 | `DuoAuth` | `getUsers`, `login`, `loginGoogle`, `register`, `logout`, `hasPermission` |
| 821–823 | `getUserName()` | Nama user aktif (dipakai sapaan AI) |
| 825–982 | `DuoState` | State global + 10 method (lihat tabel bawah) |

**Method penting di `DuoState`**

| Baris | Method | Fungsi |
|---|---|---|
| 838 | `initPersistence` | Muat data dari LocalStorage per-user; fallback `DataBible` untuk akun demo |
| 889 | `createEmptyUserData` | Template data untuk user baru |
| 926 | `persist` | Simpan `this.data` ke `duowallet_v2_data_<id>` |
| 937 | `reset` | Kembalikan ke `DataBible` |
| 944 | `getPersonalBalance` | Σ saldo wallet pribadi |
| 950 | `getCollabBalance` | Saldo kas bersama |
| 956 | `getCombinedBalance` | Pribadi + bersama |
| 960 | `getSettleUpTotal` | Σ `dimasOwes` pada transaksi `shared && !isSettled` |
| 966 | `getSafetyBuffer` | Default **Rp 500.000** |
| 970 | `getSafeToSpendDaily` | Rumus 4.4 (`max(0, …)` / `max(1, …)`) |

**📄 Kode Lengkap `websitekeuangan-v2/state.js`**

````javascript
   1 │ // DuoWallet Global State & Data Bible
   2 │ const DataBible = {
   3 │   todayFormatted: "24 Oct 2026",
   4 │   daysLeftInMonth: 8,
   5 │   currentUser: {
   6 │     id: "usr_rina",
   7 │     name: "Rina",
   8 │     role: "user",
   9 │     avatarColor: "#6366F1",
  10 │     avatarUrl: null,
  11 │     email: "rina@example.com",
  12 │     phone: "+62 812-3456-7890",
  13 │     bio: "Smart saver & personal finance enthusiast"
  14 │   },
  15 │   partner: {
  16 │     id: "usr_dimas",
  17 │     name: "Dimas",
  18 │     role: "user",
  19 │     avatarColor: "#F97316",
  20 │     joinedDate: "3 Sep 2026",
  21 │     email: "dimas@example.com"
  22 │   },
  23 │   // Site Customization Config (Controlled by Super Admin)
  24 │   siteConfig: {
  25 │     appName: "DuoWallet",
  26 │     tagline: "Your money. Together when you choose.",
  27 │     announcement: "",
  28 │     primaryColor: "#6366F1",
  29 │     accentColor: "#10B981",
  30 │     defaultCurrency: "IDR (Rp)",
  31 │     featuresEnabled: {
  32 │       aiCopilot: true,
  33 │       collabSpace: true,
  34 │       safeToSpend: true,
  35 │       exportReport: true
  36 │     }
  37 │   },
  38 │   collabSpace: {
  39 │     name: "Rina & Dimas",
  40 │     active: true,
  41 │     inviteCode: "K7M2QX",
  42 │     defaultSplit: "50/50",
  43 │     partnerJoined: true
  44 │   },
  45 │   privacySettings: {
  46 │     shareNotes: false,
  47 │     shareReceipt: false,
  48 │     shareSourceWallet: false,
  49 │     autoSync: false
  50 │   },
  51 │   wallets: [
  52 │     { id: "w_bca", name: "Rina BCA", type: "Bank", balance: 4100000, scope: "personal", icon: "account_balance" },
  53 │     { id: "w_gopay", name: "Rina GoPay", type: "E-wallet", balance: 650000, scope: "personal", icon: "account_balance_wallet" },
  54 │     { id: "w_cash", name: "Rina Cash", type: "Cash", balance: 250000, scope: "personal", icon: "payments" },
  55 │     { id: "w_joint_bca", name: "Joint BCA", type: "Bank", balance: 8450000, scope: "collab", sync: "Manual", icon: "account_balance" },
  56 │     { id: "w_household_cash", name: "Household Cash", type: "Cash", balance: 400000, scope: "collab", sync: "Manual", icon: "payments" }
  57 │   ],
  58 │   budgets: {
  59 │     personal: [
  60 │       { id: "b_food", category: "Food & Drinks", limit: 800000, spent: 700000, icon: "restaurant" },
  61 │       { id: "b_trans", category: "Transport", limit: 600000, spent: 420000, icon: "directions_car" },
  62 │       { id: "b_shop", category: "Shopping", limit: 500000, spent: 580000, icon: "shopping_bag" },
  63 │       { id: "b_ent", category: "Entertainment", limit: 300000, spent: 200000, icon: "movie" },
  64 │       { id: "b_groc", category: "Groceries", limit: 300000, spent: 150000, icon: "local_grocery_store" }
  65 │     ],
  66 │     collab: [
  67 │       { id: "cb_groc", category: "Groceries", limit: 1400000, spent: 1180000, icon: "local_grocery_store" },
  68 │       { id: "cb_bills", category: "Bills & Utilities", limit: 1500000, spent: 1300000, icon: "receipt_long" },
  69 │       { id: "cb_food", category: "Food & Drinks", limit: 800000, spent: 520000, icon: "restaurant" },
  70 │       { id: "cb_shop", category: "Shopping", limit: 300000, spent: 350000, icon: "shopping_bag" }
  71 │     ]
  72 │   },
  73 │   goals: {
  74 │     personal: [
  75 │       {
  76 │         id: "g_headphones",
  77 │         name: "New Headphones",
  78 │         target: 500000,
  79 │         saved: 150000,
  80 │         dueDate: "30 Nov 2026",
  81 │         daysLeft: 37,
  82 │         status: "At risk",
  83 │         monthlyNeeded: 290000,
  84 │         weeklyNeeded: 66000,
  85 │         dailyNeeded: 9500,
  86 │         estimatedCompletion: "14 Dec 2026",
  87 │         icon: "headphones",
  88 │         whyAtRisk: "Shopping is 116% of budget and Food & Drinks is on pace to pass its limit, leaving less than the Rp 290.000/month this goal needs.",
  89 │         suggestion: "Cut Rp 150.000 from Food & Drinks to get back on track"
  90 │       },
  91 │       {
  92 │         id: "g_safetynet",
  93 │         name: "Safety Net",
  94 │         target: 10000000,
  95 │         saved: 2500000,
  96 │         dueDate: "No deadline",
  97 │         status: "On track",
  98 │         monthlyNeeded: 500000,
  99 │         icon: "shield"
 100 │       }
 101 │     ],
 102 │     collab: [
 103 │       {
 104 │         id: "cg_trip",
 105 │         name: "Anniversary Trip",
 106 │         target: 4000000,
 107 │         saved: 2400000,
 108 │         dueDate: "15 Dec 2026",
 109 │         daysLeft: 52,
 110 │         status: "On track",
 111 │         monthlyNeeded: 940000,
 112 │         icon: "flight_takeoff",
 113 │         contributions: {
 114 │           rina: 1100000,
 115 │           dimas: 1300000
 116 │         }
 117 │       },
 118 │       {
 119 │         id: "cg_emergency",
 120 │         name: "Joint Emergency Fund",
 121 │         target: 20000000,
 122 │         saved: 5000000,
 123 │         dueDate: "No deadline",
 124 │         status: "On track",
 125 │         monthlyNeeded: 1000000,
 126 │         icon: "savings",
 127 │         contributions: {
 128 │           rina: 2300000,
 129 │           dimas: 2700000
 130 │         }
 131 │       }
 132 │     ]
 133 │   },
 134 │   bills: {
 135 │     personal: [
 136 │       { id: "bill_telk", name: "Telkomsel", amount: 150000, dueDate: "27 Oct 2026", status: "Due soon", category: "Bills & Utilities", isContribution: false },
 137 │       { id: "bill_anniv", name: "Contribution to Anniversary Trip", amount: 220000, dueDate: "28 Oct 2026", status: "Scheduled", category: "Contribution", isContribution: true },
 138 │       { id: "bill_gym", name: "Gym membership", amount: 250000, dueDate: "30 Oct 2026", status: "Due soon", category: "Health", isContribution: false },
 139 │       { id: "bill_spot", name: "Spotify", amount: 86000, dueDate: "5 Nov 2026", status: "Upcoming", category: "Subscriptions", isContribution: false }
 140 │     ],
 141 │     collab: [
 142 │       { id: "cbill_pln", name: "PLN Electricity", amount: 450000, dueDate: "27 Oct 2026", status: "Due soon", wallet: "Joint BCA", category: "Bills & Utilities" },
 143 │       { id: "cbill_indihome", name: "IndiHome Internet", amount: 385000, dueDate: "28 Oct 2026", status: "Due soon", wallet: "Joint BCA", category: "Bills & Utilities" },
 144 │       { id: "cbill_netflix", name: "Netflix", amount: 186000, dueDate: "30 Oct 2026", status: "Due soon", wallet: "Joint BCA", category: "Subscriptions" }
 145 │     ]
 146 │   },
 147 │   transactions: [
 148 │     {
 149 │       id: "tx_indomaret",
 150 │       merchant: "Indomaret",
 151 │       category: "Groceries",
 152 │       amount: -87500,
 153 │       walletId: "w_bca",
 154 │       date: "24 Oct 2026",
 155 │       hasReceipt: true,
 156 │       shared: true,
 157 │       sharedWallet: "Joint BCA",
 158 │       split: "50/50",
 159 │       dimasOwes: 43750,
 160 │       isSettled: false,
 161 │       notes: "Weekly pantry essentials",
 162 │       items: [
 163 │         { name: "Ultra Milk 1L", qty: 2, price: 38000 },
 164 │         { name: "Sari Roti Tawar", qty: 1, price: 15500 },
 165 │         { name: "Telur Ayam 10s", qty: 1, price: 26000 },
 166 │         { name: "Indomie Goreng", qty: 2, price: 8000 }
 167 │       ],
 168 │       sharedBy: "Rina"
 169 │     },
 170 │     {
 171 │       id: "tx_grab",
 172 │       merchant: "Grab",
 173 │       category: "Transport",
 174 │       amount: -32000,
 175 │       walletId: "w_gopay",
 176 │       date: "24 Oct 2026",
 177 │       hasReceipt: false,
 178 │       shared: false
 179 │     },
 180 │     {
 181 │       id: "tx_warung",
 182 │       merchant: "Warung Bu Sri",
 183 │       category: "Food & Drinks",
 184 │       amount: -65000,
 185 │       walletId: "w_cash",
 186 │       date: "23 Oct 2026",
 187 │       hasReceipt: false,
 188 │       shared: true,
 189 │       sharedWallet: "Joint BCA",
 190 │       split: "50/50",
 191 │       dimasOwes: 32500,
 192 │       isSettled: false,
 193 │       sharedBy: "Rina"
 194 │     },
 195 │     {
 196 │       id: "tx_kopi",
 197 │       merchant: "Kopi Kenangan",
 198 │       category: "Food & Drinks",
 199 │       amount: -38000,
 200 │       walletId: "w_gopay",
 201 │       date: "23 Oct 2026",
 202 │       hasReceipt: false,
 203 │       shared: false
 204 │     },
 205 │     {
 206 │       id: "tx_tokopedia",
 207 │       merchant: "Tokopedia",
 208 │       category: "Shopping",
 209 │       amount: -245000,
 210 │       walletId: "w_bca",
 211 │       date: "22 Oct 2026",
 212 │       hasReceipt: true,
 213 │       shared: true,
 214 │       sharedWallet: "Joint BCA",
 215 │       split: "50/50",
 216 │       dimasOwes: 122500,
 217 │       isSettled: false,
 218 │       sharedBy: "Rina"
 219 │     },
 220 │     {
 221 │       id: "tx_sate",
 222 │       merchant: "Sate Khas Senayan",
 223 │       category: "Food & Drinks",
 224 │       amount: -242500,
 225 │       walletId: "w_bca",
 226 │       date: "12 Oct 2026",
 227 │       hasReceipt: false,
 228 │       shared: true,
 229 │       sharedWallet: "Joint BCA",
 230 │       split: "50/50",
 231 │       dimasOwes: 121250,
 232 │       isSettled: false,
 233 │       sharedBy: "Rina"
 234 │     }
 235 │   ],
 236 │   suggestedToShare: [
 237 │     { id: "sug_pizzahut", merchant: "Pizza Hut Delivery", amount: -148000, date: "18 Oct 2026", category: "Food & Drinks", wallet: "Rina BCA", reason: "Dining out with Dimas" },
 238 │     { id: "sug_esteler", merchant: "Es Teler 77", amount: -76500, date: "16 Oct 2026", category: "Food & Drinks", wallet: "Rina BCA", reason: "Dining out with Dimas" },
 239 │     { id: "sug_sushitei", merchant: "Sushi Tei", amount: -130000, date: "14 Oct 2026", category: "Food & Drinks", wallet: "Rina BCA", reason: "Dining out with Dimas" }
 240 │   ],
 241 │   collabActivity: [
 242 │     { id: "ca_indomaret", merchant: "Indomaret", category: "Groceries", amount: -87500, wallet: "Joint BCA", date: "Today", actor: "Rina", type: "shared_rina", owesText: "Dimas owes Rina Rp 43.750" },
 243 │     { id: "ca_alfamart", merchant: "Alfamart", category: "Groceries", amount: -64000, wallet: "Joint BCA", date: "Today", actor: "Dimas", type: "shared_dimas", owesText: "Not split" },
 244 │     { id: "ca_warung", merchant: "Warung Bu Sri", category: "Food & Drinks", amount: -65000, wallet: "Joint BCA", date: "23 Oct 2026", actor: "Rina", type: "shared_rina", owesText: "Dimas owes Rina Rp 32.500" },
 245 │     { id: "ca_gas", merchant: "Gas refill", category: "Bills & Utilities", amount: -45000, wallet: "Household Cash", date: "22 Oct 2026", actor: "Dimas", type: "direct", owesText: "Paid from Household Cash" },
 246 │     { id: "ca_tokopedia", merchant: "Tokopedia", category: "Shopping", amount: -245000, wallet: "Joint BCA", date: "22 Oct 2026", actor: "Rina", type: "shared_rina", owesText: "Dimas owes Rina Rp 122.500" }
 247 │   ],
 248 │   activityLogs: [
 249 │     { time: "Today 11:20", text: "Dimas commented on Indomaret" },
 250 │     { time: "Today 10:42", text: "Rina shared Indomaret (Rp 87.500)" },
 251 │     { time: "Today 09:15", text: "Dimas shared Alfamart (Rp 64.000)" },
 252 │     { time: "22 Oct 15:30", text: "Dimas added Gas refill (Rp 45.000) in Household Cash" },
 253 │     { time: "1 Oct 09:00", text: "Rina contributed Rp 3.500.000 to Joint BCA" },
 254 │     { time: "1 Oct 08:30", text: "Dimas contributed Rp 4.000.000 to Joint BCA" }
 255 │   ],
 256 │   healthScore: {
 257 │     total: 72,
 258 │     grade: "Good",
 259 │     trend: "+3 vs last month",
 260 │     factors: [
 261 │       { name: "Savings rate", score: 85, detail: "21% saved this month", status: "Good" },
 262 │       { name: "Fixed bills vs income", score: 95, detail: "7% of monthly income", status: "Excellent" },
 263 │       { name: "Safety Net coverage", score: 45, detail: "1.2 months of expenses (aim for 3)", status: "Needs attention" },
 264 │       { name: "Budget adherence", score: 70, detail: "4 of 5 categories within limit", status: "Good" },
 265 │       { name: "Logging consistency", score: 65, detail: "17 of 24 days active", status: "Fair" }
 266 │     ]
 267 │   }
 268 │ };
 269 │ 
 270 │ // Currency formatter: "Rp 1.250.000"
 271 │ function formatMoney(amount, sign = false) {
 272 │   const isNegative = amount < 0;
 273 │   const abs = Math.abs(amount);
 274 │   const formatted = "Rp " + abs.toLocaleString("id-ID");
 275 │   if (sign) {
 276 │     if (isNegative) return "−" + formatted;
 277 │     if (amount > 0) return "+" + formatted;
 278 │   }
 279 │   return formatted;
 280 │ }
 281 │ window.formatMoney = formatMoney;
 282 │ 
 283 │ window.translations = {
 284 │   id: {
 285 │     personal: "Pribadi",
 286 │     collab: "Bersama",
 287 │     budgets: "Anggaran",
 288 │     wallets: "Dompet",
 289 │     more: "Lainnya",
 290 │     personalSpace: "Ruang Pribadi",
 291 │     collabSpace: "Ruang Bersama (Collab)",
 292 │     switchToCollab: "Beralih ke Collab Space",
 293 │     switchToPersonal: "Beralih ke Personal Space",
 294 │     sharedPoolDesc: "Rina & Dimas • Kas Bersama",
 295 │     privateDesc: "100% Khusus & Privat untuk Rina",
 296 │     personalBalance: "Saldo Pribadi",
 297 │     jointPool: "Saldo Kas Bersama",
 298 │     safeToSpend: "Aman Dibelanjakan",
 299 │     perDay: "/hari",
 300 │     dimasOwesYou: "Dimas berhutang padamu",
 301 │     fromSharedExpenses: "Dari 4 transaksi bersama",
 302 │     settleUp: "Selesaikan",
 303 │     allSettled: "Semua Lunas & Beres!",
 304 │     noPendingDebts: "Tidak ada hutang tersisa antara kamu dan Dimas",
 305 │     recentTx: "Transaksi Terbaru",
 306 │     viewAll: "Lihat Semua",
 307 │     add: "Tambah",
 308 │     scan: "Pindai",
 309 │     deposit: "Setor",
 310 │     expense: "Pengeluaran",
 311 │     financialHealth: "Kesehatan Finansial",
 312 │     sharedActivity: "Aktivitas Bersama",
 313 │     sharedGoalHighlight: "Sorotan Tabungan Bersama",
 314 │     unsharedFound: "3 Pengeluaran Belum Dibagi Ditemukan",
 315 │     reviewSuggestions: "Periksa Saran",
 316 │     aiAdvisorTitle: "DuoAI Penasihat Finansial",
 317 │     aiAdvisorSub: "Analisis keuangan cerdas real-time",
 318 │     aiPlaceholder: "Tanya tentang keuanganmu...",
 319 │     quickPrompts: "Saran Cepat:",
 320 │     promptSaveTips: "💡 Tips Hemat",
 321 │     promptGoalStatus: "🎯 Status Target",
 322 │     promptSettleDebt: "⚖️ Hutang Dimas",
 323 │     promptCanSpend: "🛒 Boleh Belanja?",
 324 │     desktopMode: "Tampilan Desktop",
 325 │     mobileMode: "Tampilan Mobile",
 326 │     switchLang: "Bahasa",
 327 │     notifications: "Notifikasi",
 328 │     settings: "Pengaturan",
 329 │     greeting: "Halo",
 330 │     editProfile: "Edit Profil",
 331 │     changePhoto: "Ganti Foto",
 332 │     removePhoto: "Hapus Foto",
 333 │     uploadPhoto: "Unggah Foto",
 334 │     fullName: "Nama Lengkap",
 335 │     emailAddress: "Alamat Email",
 336 │     phoneNumber: "Nomor Telepon",
 337 │     bioStatus: "Bio / Catatan",
 338 │     avatarColor: "Warna Avatar",
 339 │     saveChanges: "Simpan Perubahan",
 340 │     cancel: "Batal",
 341 │     profileUpdated: "Profil berhasil diperbarui!",
 342 │     photoUpdated: "Foto profil berhasil diubah!",
 343 │     photoRemoved: "Foto profil dihapus.",
 344 │     onlineAnalysis: "Online • Analisis Finansial Cerdas",
 345 │     personalSettings: "Pengaturan Pribadi",
 346 │     privacyCenter: "Pusat Privasi & Berbagi",
 347 │     currencyLabel: "Mata Uang",
 348 │     biometricLock: "Kunci Biometrik",
 349 │     exportReport: "Ekspor Laporan Keuangan",
 350 │     resetData: "Reset Data Demo",
 351 │     logOut: "Keluar",
 352 │     smartLedger: "Keuangan Cerdas",
 353 │     activeSpace: "RUANG AKTIF",
 354 │     mainMenu: "MENU UTAMA",
 355 │     systemMenu: "SISTEM",
 356 │     daysLeft: "hari tersisa",
 357 │     unhide: "Buka Sensor",
 358 │     mask: "Sensor",
 359 │     back: "Kembali",
 360 │     safePace: "Pace sehat",
 361 │     activeWallets: "kantong aktif",
 362 │     budgetSpent: "Anggaran Terpakai",
 363 │     categories: "kategori",
 364 │     dimasOwes: "Piutang Dimas",
 365 │     needCollect: "Perlu ditagih",
 366 │     settled: "Lunas",
 367 │     all: "Semua",
 368 │     billsUpcoming: "Tagihan Mendatang",
 369 │     collabGoals: "Target Bersama",
 370 │     settleStatus: "Status Hutang",
 371 │     balanced: "Kas seimbang",
 372 │     contributeToGoal: "Setor ke Target Tabungan",
 373 │     savingsTarget: "Target Tabungan",
 374 │     fromWallet: "Dari Dompet Sumber",
 375 │     toWallet: "Ke Dompet Tujuan",
 376 │     confirmTransferToGoal: "Konfirmasi Setoran",
 377 │     transferFunds: "Transfer Saldo Antar Rekening",
 378 │     completeTransfer: "Eksekusi Transfer",
 379 │     recordSettlePayment: "Catat Pelunasan Utang",
 380 │     dimasPayingRina: "Dimas melunasi ke Rina",
 381 │     paymentMethodReceived: "Metode Penerimaan",
 382 │     destPersonalWallet: "Dompet Pribadi Penerima",
 383 │     confirmClearBalance: "Konfirmasi & Lunaskan Saldo",
 384 │     contributeToPool: "Setor Dana Kas Bersama",
 385 │     contributor: "Penyetor",
 386 │     fromRinaPersonalWallet: "Dari Dompet Pribadi Rina",
 387 │     destJointWallet: "Dompet Kas Bersama Tujuan",
 388 │     note: "Catatan",
 389 │     monthlyJointDeposit: "Setoran Bulanan Kas Bersama",
 390 │     depositFunds: "Konfirmasi Setoran"
 391 │   },
 392 │   su: {
 393 │     personal: "Pribadi",
 394 │     collab: "Babarengan",
 395 │     budgets: "Anggaran",
 396 │     wallets: "Dompét",
 397 │     more: "Lianna",
 398 │     personalSpace: "Rohangan Pribadi",
 399 │     collabSpace: "Rohangan Babarengan",
 400 │     switchToCollab: "Pindah ka Collab Space",
 401 │     switchToPersonal: "Pindah ka Personal Space",
 402 │     sharedPoolDesc: "Rina & Dimas • Kas Babarengan",
 403 │     privateDesc: "100% Khusus & Rahasia pikeun Rina",
 404 │     personalBalance: "Saldo Pribadi",
 405 │     jointPool: "Saldo Kas Babarengan",
 406 │     safeToSpend: "Aman Dibalanwakeun",
 407 │     perDay: "/dinten",
 408 │     dimasOwesYou: "Dimas gaduh sambetan",
 409 │     fromSharedExpenses: "Tina 4 transaksi babarengan",
 410 │     settleUp: "Beresihan Hutang",
 411 │     allSettled: "Parantos Lunas Sadayana!",
 412 │     noPendingDebts: "Teu aya sambetan deui antawis anjeun sareng Dimas",
 413 │     recentTx: "Transaksi Panganyarna",
 414 │     viewAll: "Tingal Sadayana",
 415 │     add: "Tambih",
 416 │     scan: "Parios / Scan",
 417 │     deposit: "Setor",
 418 │     expense: "Pangaluaran",
 419 │     financialHealth: "Kasehatan Kauangan",
 420 │     sharedActivity: "Kagiatan Babarengan",
 421 │     sharedGoalHighlight: "Sorotan Tabungan Babarengan",
 422 │     unsharedFound: "3 Pangaluaran Teu Acan Dibagi",
 423 │     reviewSuggestions: "Pariksa Saran",
 424 │     aiAdvisorTitle: "DuoAI Panaros Kauangan",
 425 │     aiAdvisorSub: "Analisis kauangan pinter real-time",
 426 │     aiPlaceholder: "Taros perkawis artos anjeun...",
 427 │     quickPrompts: "Pituduh Gancang:",
 428 │     promptSaveTips: "💡 Tips Nyimpen Artos",
 429 │     promptGoalStatus: "🎯 Status Target",
 430 │     promptSettleDebt: "⚖️ Sambetan Dimas",
 431 │     promptCanSpend: "🛒 Tiasa Balanja?",
 432 │     desktopMode: "Tampilan Desktop",
 433 │     mobileMode: "Tampilan HP",
 434 │     switchLang: "Basa",
 435 │     notifications: "Bewara",
 436 │     settings: "Setélan",
 437 │     greeting: "Sampurasun",
 438 │     editProfile: "Robi Profil",
 439 │     changePhoto: "Gentos Poto",
 440 │     removePhoto: "Hapus Poto",
 441 │     uploadPhoto: "Unggah Poto",
 442 │     fullName: "Wasta Lengkep",
 443 │     emailAddress: "Alamat Surélék",
 444 │     phoneNumber: "Nomer Telepon",
 445 │     bioStatus: "Bio / Catetan",
 446 │     avatarColor: "Warna Avatar",
 447 │     saveChanges: "Simpen Parobihan",
 448 │     cancel: "Batal",
 449 │     profileUpdated: "Profil parantos diropéa!",
 450 │     photoUpdated: "Poto profil parantos digentos!",
 451 │     photoRemoved: "Poto profil dihapus.",
 452 │     onlineAnalysis: "Online • Analisis Kauangan Pinter",
 453 │     personalSettings: "Setélan Pribadi",
 454 │     privacyCenter: "Puseur Privasi & Babagi",
 455 │     currencyLabel: "Mata Artos",
 456 │     biometricLock: "Konci Biometrik",
 457 │     exportReport: "Ékspor Laporan Kauangan",
 458 │     resetData: "Balikkeun Data Demo",
 459 │     logOut: "Kaluar",
 460 │     smartLedger: "Kauangan Pinter",
 461 │     activeSpace: "ROHANGAN AKTIF",
 462 │     mainMenu: "MENU UTAMA",
 463 │     systemMenu: "SISTEM",
 464 │     daysLeft: "dinten deui",
 465 │     unhide: "Buka Sensor",
 466 │     mask: "Sensor",
 467 │     back: "Balik",
 468 │     safePace: "Kondisi sehat",
 469 │     activeWallets: "dompét aktip",
 470 │     budgetSpent: "Anggaran Kanggo",
 471 │     categories: "kategori",
 472 │     dimasOwes: "Sambetan Dimas",
 473 │     needCollect: "Kedah ditaros",
 474 │     settled: "Lunas",
 475 │     all: "Sadayana",
 476 │     billsUpcoming: "Tagihan Ka Payun",
 477 │     collabGoals: "Udagan Babarengan",
 478 │     settleStatus: "Status Sambetan",
 479 │     balanced: "Kas saimbang",
 480 │     contributeToGoal: "Setor ka Udagan Tabungan",
 481 │     savingsTarget: "Udagan Tabungan",
 482 │     fromWallet: "Tina Dompét Sumber",
 483 │     toWallet: "Ka Dompét Tujuan",
 484 │     confirmTransferToGoal: "Konfirmasi Setoran",
 485 │     transferFunds: "Transfer Saldo Antar Rékéning",
 486 │     completeTransfer: "Prak Transfer",
 487 │     recordSettlePayment: "Catet Mayar Sambetan",
 488 │     dimasPayingRina: "Dimas mayar ka Rina",
 489 │     paymentMethodReceived: "Cara Nampi",
 490 │     destPersonalWallet: "Dompét Pribadi Panampi",
 491 │     confirmClearBalance: "Konfirmasi & Bereskeun Saldo",
 492 │     contributeToPool: "Setor Artos Kas Babarengan",
 493 │     contributor: "Panyetor",
 494 │     fromRinaPersonalWallet: "Tina Dompét Pribadi Rina",
 495 │     destJointWallet: "Dompét Kas Babarengan Tujuan",
 496 │     note: "Catetan",
 497 │     monthlyJointDeposit: "Setoran Sasihan Kas Babarengan",
 498 │     depositFunds: "Konfirmasi Setoran"
 499 │   },
 500 │   en: {
 501 │     personal: "Personal",
 502 │     collab: "Collab",
 503 │     budgets: "Budgets",
 504 │     wallets: "Wallets",
 505 │     more: "More",
 506 │     personalSpace: "Personal Space",
 507 │     collabSpace: "Collab Space",
 508 │     switchToCollab: "Switch to Collab Space",
 509 │     switchToPersonal: "Switch to Personal Space",
 510 │     sharedPoolDesc: "Rina & Dimas • Shared Pool",
 511 │     privateDesc: "100% Private to Rina",
 512 │     personalBalance: "Personal Balance",
 513 │     jointPool: "Joint Shared Pool",
 514 │     safeToSpend: "Safe to spend",
 515 │     perDay: "/day",
 516 │     dimasOwesYou: "Dimas owes you",
 517 │     fromSharedExpenses: "From 4 shared expenses",
 518 │     settleUp: "Settle Up",
 519 │     allSettled: "All Settled Up!",
 520 │     noPendingDebts: "No pending balances between you and Dimas",
 521 │     recentTx: "Recent Transactions",
 522 │     viewAll: "View All",
 523 │     add: "Add",
 524 │     scan: "Scan",
 525 │     deposit: "Deposit",
 526 │     expense: "Expense",
 527 │     financialHealth: "Financial Health",
 528 │     sharedActivity: "Shared Activity",
 529 │     sharedGoalHighlight: "Shared Goal Highlight",
 530 │     unsharedFound: "3 Unshared Expenses Found",
 531 │     reviewSuggestions: "Review Suggestions",
 532 │     aiAdvisorTitle: "DuoAI Financial Advisor",
 533 │     aiAdvisorSub: "Real-time intelligent ledger analysis",
 534 │     aiPlaceholder: "Ask anything about your money...",
 535 │     quickPrompts: "Quick Prompts:",
 536 │     promptSaveTips: "💡 Savings Tips",
 537 │     promptGoalStatus: "🎯 Goals Status",
 538 │     promptSettleDebt: "⚖️ Dimas Debt",
 539 │     promptCanSpend: "🛒 Can I Spend?",
 540 │     desktopMode: "Desktop View",
 541 │     mobileMode: "Mobile View",
 542 │     switchLang: "Language",
 543 │     notifications: "Notifications",
 544 │     settings: "Settings",
 545 │     greeting: "Hello",
 546 │     editProfile: "Edit Profile",
 547 │     changePhoto: "Change Photo",
 548 │     removePhoto: "Remove Photo",
 549 │     uploadPhoto: "Upload Photo",
 550 │     fullName: "Full Name",
 551 │     emailAddress: "Email Address",
 552 │     phoneNumber: "Phone Number",
 553 │     bioStatus: "Bio / Status",
 554 │     avatarColor: "Avatar Color",
 555 │     saveChanges: "Save Changes",
 556 │     cancel: "Cancel",
 557 │     profileUpdated: "Profile updated successfully!",
 558 │     photoUpdated: "Profile photo updated!",
 559 │     photoRemoved: "Profile photo removed.",
 560 │     onlineAnalysis: "Online • Smart Financial Analysis",
 561 │     personalSettings: "Personal Settings",
 562 │     privacyCenter: "Privacy & Sharing Center",
 563 │     currencyLabel: "Currency",
 564 │     biometricLock: "Biometric Lock",
 565 │     exportReport: "Export Financial Report",
 566 │     resetData: "Reset Demo Data",
 567 │     logOut: "Log Out",
 568 │     smartLedger: "Smart Ledger",
 569 │     activeSpace: "ACTIVE SPACE",
 570 │     mainMenu: "MAIN MENU",
 571 │     systemMenu: "SYSTEM",
 572 │     daysLeft: "days left",
 573 │     unhide: "Unhide",
 574 │     mask: "Mask",
 575 │     back: "Back",
 576 │     safePace: "Healthy pace",
 577 │     activeWallets: "active wallets",
 578 │     budgetSpent: "Budget Spent",
 579 │     categories: "categories",
 580 │     dimasOwes: "Dimas Owes",
 581 │     needCollect: "Pending",
 582 │     settled: "Settled",
 583 │     all: "All",
 584 │     billsUpcoming: "Upcoming Bills",
 585 │     collabGoals: "Collab Goals",
 586 │     settleStatus: "Settle Status",
 587 │     balanced: "Balanced",
 588 │     contributeToGoal: "Contribute to Savings Goal",
 589 │     savingsTarget: "Savings Target",
 590 │     fromWallet: "From Wallet",
 591 │     toWallet: "To Wallet",
 592 │     confirmTransferToGoal: "Transfer to Goal",
 593 │     transferFunds: "Transfer Funds",
 594 │     completeTransfer: "Complete Transfer",
 595 │     recordSettlePayment: "Record Settle Payment",
 596 │     dimasPayingRina: "Dimas is paying Rina",
 597 │     paymentMethodReceived: "Payment Method Received",
 598 │     destPersonalWallet: "Destination Personal Wallet",
 599 │     confirmClearBalance: "Confirm & Clear Balance",
 600 │     contributeToPool: "Contribute to Pool",
 601 │     contributor: "Contributor",
 602 │     fromRinaPersonalWallet: "From Rina's Personal Wallet",
 603 │     destJointWallet: "Destination Joint Wallet",
 604 │     note: "Note",
 605 │     monthlyJointDeposit: "Monthly Joint Deposit",
 606 │     depositFunds: "Deposit Funds"
 607 │   }
 608 │ };
 609 │ 
 610 │ window.t = function(key) {
 611 │   const lang = (window.DuoState && window.DuoState.lang) || "id";
 612 │   const dict = window.translations[lang] || window.translations["id"];
 613 │   return dict[key] || window.translations["en"][key] || key;
 614 │ };
 615 │ 
 616 │ // DuoWallet Security & Sanitization Layer
 617 │ const Security = {
 618 │   escapeHtml(str) {
 619 │     if (str == null) return '';
 620 │     return String(str)
 621 │       .replace(/&/g, '&amp;')
 622 │       .replace(/</g, '&lt;')
 623 │       .replace(/>/g, '&gt;')
 624 │       .replace(/"/g, '&quot;')
 625 │       .replace(/'/g, '&#39;');
 626 │   },
 627 │   sanitizeText(str, maxLength = 120) {
 628 │     if (!str) return '';
 629 │     return String(str).trim().slice(0, maxLength);
 630 │   },
 631 │   validateAmount(amt, min = 1, max = 10000000000) {
 632 │     const clean = typeof amt === 'string' ? amt.replace(/[^0-9]/g, '') : amt;
 633 │     const num = Number(clean);
 634 │     if (!Number.isFinite(num) || num < min || num > max) return null;
 635 │     return Math.floor(num);
 636 │   },
 637 │   renderSafeMarkdown(text) {
 638 │     const safe = this.escapeHtml(text || '');
 639 │     return safe
 640 │       .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
 641 │       .replace(/\n/g, '<br>');
 642 │   }
 643 │ };
 644 │ window.Security = Security;
 645 │ 
 646 │ // Multi-User Registry & RBAC System
 647 │ const DEFAULT_USERS = [
 648 │   {
 649 │     id: "usr_rina",
 650 │     name: "Rina",
 651 │     email: "rina@example.com",
 652 │     password: "password123",
 653 │     role: "user",
 654 │     roleLabel: "Regular User",
 655 │     avatarColor: "#6366F1",
 656 │     avatarUrl: null,
 657 │     phone: "+62 812-3456-7890",
 658 │     bio: "Smart saver & personal finance enthusiast"
 659 │   },
 660 │   {
 661 │     id: "usr_dimas",
 662 │     name: "Dimas",
 663 │     email: "dimas@example.com",
 664 │     password: "password123",
 665 │     role: "user",
 666 │     roleLabel: "Regular User (Partner)",
 667 │     avatarColor: "#F97316",
 668 │     avatarUrl: null,
 669 │     phone: "+62 813-9876-5432",
 670 │     bio: "Tech worker & joint budgeter"
 671 │   },
 672 │   {
 673 │     id: "adm_super",
 674 │     name: "Atha (Super Admin)",
 675 │     email: "admin@duowallet.com",
 676 │     password: "admin123",
 677 │     role: "super_admin",
 678 │     roleLabel: "Super Admin",
 679 │     avatarColor: "#DC2626",
 680 │     avatarUrl: null,
 681 │     phone: "+62 811-0000-0001",
 682 │     bio: "Full system controller & UI architect"
 683 │   },
 684 │   {
 685 │     id: "adm_finance",
 686 │     name: "Budi (Admin Keuangan)",
 687 │     email: "admin.finance@duowallet.com",
 688 │     password: "admin123",
 689 │     role: "admin_finance",
 690 │     roleLabel: "Admin Fitur A (Keuangan)",
 691 │     avatarColor: "#059669",
 692 │     avatarUrl: null,
 693 │     phone: "+62 811-0000-0002",
 694 │     bio: "Financial auditor & statement analyst"
 695 │   },
 696 │   {
 697 │     id: "adm_ai",
 698 │     name: "Siti (Admin Copilot/AI)",
 699 │     email: "admin.ai@duowallet.com",
 700 │     password: "admin123",
 701 │     role: "admin_ai",
 702 │     roleLabel: "Admin Fitur B (Copilot & AI)",
 703 │     avatarColor: "#7C3AED",
 704 │     avatarUrl: null,
 705 │     phone: "+62 811-0000-0003",
 706 │     bio: "AI model engineer & prompt maintainer"
 707 │   }
 708 │ ];
 709 │ 
 710 │ window.DuoAuth = {
 711 │   getUsers() {
 712 │     try {
 713 │       const stored = localStorage.getItem('duowallet_users');
 714 │       if (stored) return JSON.parse(stored);
 715 │     } catch (e) {}
 716 │     return DEFAULT_USERS;
 717 │   },
 718 │   saveUsers(users) {
 719 │     localStorage.setItem('duowallet_users', JSON.stringify(users));
 720 │   },
 721 │   getCurrentUser() {
 722 │     try {
 723 │       const stored = localStorage.getItem('duowallet_session_user');
 724 │       if (stored) return JSON.parse(stored);
 725 │     } catch (e) {}
 726 │     return null;
 727 │   },
 728 │   setCurrentUser(user) {
 729 │     if (user) {
 730 │       localStorage.setItem('duowallet_session_user', JSON.stringify(user));
 731 │       if (window.DuoState) {
 732 │         DuoState.initPersistence();
 733 │       }
 734 │     } else {
 735 │       localStorage.removeItem('duowallet_session_user');
 736 │       if (window.DuoState) {
 737 │         DuoState.data = JSON.parse(JSON.stringify(DataBible));
 738 │         DuoState.data.currentUser = null;
 739 │       }
 740 │     }
 741 │   },
 742 │   login(email, password) {
 743 │     const users = this.getUsers();
 744 │     const cleanEmail = String(email || '').trim().toLowerCase();
 745 │     const user = users.find(u => u.email.toLowerCase() === cleanEmail && u.password === password);
 746 │     if (user) {
 747 │       this.setCurrentUser(user);
 748 │       return { success: true, user };
 749 │     }
 750 │     return { success: false, message: 'Email atau password salah' };
 751 │   },
 752 │   loginGoogle(googleProfile) {
 753 │     let users = this.getUsers();
 754 │     let user = users.find(u => u.email.toLowerCase() === googleProfile.email.toLowerCase());
 755 │     if (!user) {
 756 │       user = {
 757 │         id: 'usr_g_' + Date.now(),
 758 │         name: googleProfile.name,
 759 │         email: googleProfile.email,
 760 │         password: 'google_oauth_' + Math.random().toString(36).slice(-6),
 761 │         role: 'user',
 762 │         roleLabel: 'Google Verified User',
 763 │         avatarColor: '#EA4335',
 764 │         avatarUrl: googleProfile.picture || null,
 765 │         phone: '',
 766 │         bio: 'Signed in with Google'
 767 │       };
 768 │       users.push(user);
 769 │       this.saveUsers(users);
 770 │     }
 771 │     this.setCurrentUser(user);
 772 │     return { success: true, user };
 773 │   },
 774 │   register(name, email, password) {
 775 │     const users = this.getUsers();
 776 │     const cleanEmail = String(email || '').trim().toLowerCase();
 777 │     if (users.some(u => u.email.toLowerCase() === cleanEmail)) {
 778 │       return { success: false, message: 'Email sudah terdaftar!' };
 779 │     }
 780 │     const newUser = {
 781 │       id: 'usr_' + Date.now(),
 782 │       name: Security.sanitizeText(name, 50),
 783 │       email: cleanEmail,
 784 │       password: password,
 785 │       role: 'user',
 786 │       roleLabel: 'Regular User',
 787 │       avatarColor: '#10B981',
 788 │       avatarUrl: null,
 789 │       phone: '',
 790 │       bio: 'New DuoWallet user'
 791 │     };
 792 │     users.push(newUser);
 793 │     this.saveUsers(users);
 794 │     this.setCurrentUser(newUser);
 795 │     return { success: true, user: newUser };
 796 │   },
 797 │   logout() {
 798 │     this.setCurrentUser(null);
 799 │   },
 800 │   hasPermission(requiredRole) {
 801 │     const user = this.getCurrentUser();
 802 │     if (!user) return false;
 803 │     if (user.role === 'super_admin') return true;
 804 │     if (Array.isArray(requiredRole)) return requiredRole.includes(user.role);
 805 │     return user.role === requiredRole;
 806 │   }
 807 │ };
 808 │ 
 809 │ window.renderUserAvatar = function(sizeClass = '', customStyle = '') {
 810 │   const user = (window.DuoState && window.DuoState.data && window.DuoState.data.currentUser) || { name: 'Rina', avatarColor: '#6366F1' };
 811 │   const safeName = Security.escapeHtml(user.name || 'Rina');
 812 │   const initial = (safeName.trim().charAt(0).toUpperCase()) || 'R';
 813 │   if (user.avatarUrl) {
 814 │     const safeUrl = Security.escapeHtml(user.avatarUrl);
 815 │     return `<div class=\"avatar ${sizeClass}\" style=\"background-image:url('${safeUrl}'); background-size:cover; background-position:center; border:2px solid #ffffff; ${customStyle}\" role=\"img\" aria-label=\"${safeName}\"></div>`;
 816 │   }
 817 │   const safeColor = Security.escapeHtml(user.avatarColor || '#6366F1');
 818 │   return `<div class=\"avatar ${sizeClass}\" style=\"background-color:${safeColor}; ${customStyle}\">${initial}</div>`;
 819 │ };
 820 │ 
 821 │ window.getUserName = function() {
 822 │   return (window.DuoState && window.DuoState.data && window.DuoState.data.currentUser && window.DuoState.data.currentUser.name) || 'Rina';
 823 │ };
 824 │ 
 825 │ window.DuoState = {
 826 │   data: JSON.parse(JSON.stringify(DataBible)),
 827 │   currentScreen: "S01",
 828 │   activeOverlay: null,
 829 │   activeDialog: null,
 830 │   history: ["S01"],
 831 │   selectedTransactions: new Set(),
 832 │   maskAmounts: false,
 833 │   lang: "id",
 834 │   viewMode: "mobile",
 835 │   isAiOpen: false,
 836 │   aiChatHistory: [],
 837 │   
 838 │     initPersistence() {
 839 │     try {
 840 │       // 1. Sync active session user if logged in
 841 │       let sessionUser = null;
 842 │       if (window.DuoAuth) {
 843 │         sessionUser = DuoAuth.getCurrentUser();
 844 │       }
 845 │       
 846 │       const storageKey = sessionUser ? `duowallet_v2_data_${sessionUser.id}` : 'duowallet_v2_data_guest';
 847 │       const saved = localStorage.getItem(storageKey);
 848 │       if (saved) {
 849 │         const parsed = JSON.parse(saved);
 850 │         if (parsed && parsed.wallets && parsed.transactions) {
 851 │           this.data = parsed;
 852 │         }
 853 │       } else if (sessionUser) {
 854 │         // Akun demo bawaan mendapat template DataBible lengkap
 855 │         const isDemo = ['usr_rina', 'usr_dimas', 'usr_admin', 'usr_finance', 'usr_ai'].includes(sessionUser.id);
 856 │         if (isDemo) {
 857 │           this.data = JSON.parse(JSON.stringify(DataBible));
 858 │           if (sessionUser.id === 'usr_dimas') {
 859 │             this.data.currentUser = sessionUser;
 860 │           }
 861 │         } else {
 862 │           // Akun baru (regular / Google): Ruang keuangan bersih terisolasi
 863 │           this.data = this.createEmptyUserData(sessionUser);
 864 │         }
 865 │         this.persist();
 866 │       }
 867 │       
 868 │       if (sessionUser) {
 869 │         this.data.currentUser = sessionUser;
 870 │       }
 871 │ 
 872 │       const savedLang = localStorage.getItem('duowallet_v2_lang');
 873 │       if (savedLang && (savedLang === 'id' || savedLang === 'en' || savedLang === 'su')) {
 874 │         this.lang = savedLang;
 875 │       }
 876 │       
 877 │       // Sync custom siteConfig
 878 │       const savedSite = localStorage.getItem('duowallet_site_config');
 879 │       if (savedSite) {
 880 │         try {
 881 │           this.data.siteConfig = { ...this.data.siteConfig, ...JSON.parse(savedSite) };
 882 │         } catch(e) {}
 883 │       }
 884 │     } catch (e) {
 885 │       console.warn('Persistence init skipped', e);
 886 │     }
 887 │   },
 888 │ 
 889 │   createEmptyUserData(user) {
 890 │     const userName = (user && user.name) || 'User';
 891 │     return {
 892 │       currentUser: user,
 893 │       partner: null,
 894 │       wallets: [
 895 │         { id: `w_${Date.now()}_1`, name: `Dompet Utama (${userName})`, type: 'Bank', balance: 0, scope: 'personal', sync: 'Manual', icon: 'account_balance_wallet' },
 896 │         { id: `w_${Date.now()}_2`, name: 'Kas Harian', type: 'Cash', balance: 0, scope: 'personal', sync: 'Manual', icon: 'payments' }
 897 │       ],
 898 │       budgets: {
 899 │         personal: [
 900 │           { id: 'b_food', category: 'Food & Drinks', limit: 1000000, spent: 0, icon: 'restaurant' },
 901 │           { id: 'b_trans', category: 'Transportation', limit: 500000, spent: 0, icon: 'directions_subway' },
 902 │           { id: 'b_bills', category: 'Bills & Utilities', limit: 500000, spent: 0, icon: 'receipt_long' }
 903 │         ],
 904 │         collab: []
 905 │       },
 906 │       goals: [
 907 │         { id: 'g_init', name: 'Dana Darurat Pribadi', target: 5000000, current: 0, scope: 'personal', deadline: '2026-12-31', icon: 'savings' }
 908 │       ],
 909 │       transactions: [],
 910 │       bills: [],
 911 │       safetyBuffer: 500000,
 912 │       monthlyIncome: 0,
 913 │       settleUpHistory: [],
 914 │       auditTrail: [
 915 │         { id: 'at_init', time: new Date().toISOString(), action: 'Account Created', detail: 'Dompet dan ruang keuangan pribadi berhasil dibuat' }
 916 │       ],
 917 │       siteConfig: {
 918 │         appName: 'DuoWallet',
 919 │         tagline: 'Your money. Together when you choose.',
 920 │         primaryColor: '#0D9488',
 921 │         accentColor: '#F59E0B'
 922 │       }
 923 │     };
 924 │   },
 925 │ 
 926 │   persist() {
 927 │     try {
 928 │       const user = (window.DuoAuth && DuoAuth.getCurrentUser()) || (this.data && this.data.currentUser);
 929 │       const storageKey = user ? `duowallet_v2_data_${user.id}` : 'duowallet_v2_data_guest';
 930 │       localStorage.setItem(storageKey, JSON.stringify(this.data));
 931 │       localStorage.setItem('duowallet_v2_lang', this.lang);
 932 │     } catch (e) {
 933 │       console.warn('Persist save skipped', e);
 934 │     }
 935 │   },
 936 │ 
 937 │   reset() {
 938 │     this.data = JSON.parse(JSON.stringify(DataBible));
 939 │     try {
 940 │       localStorage.removeItem('duowallet_v2_data');
 941 │     } catch (e) {}
 942 │   },
 943 │   
 944 │   getPersonalBalance() {
 945 │     return this.data.wallets
 946 │       .filter(w => w.scope === "personal")
 947 │       .reduce((sum, w) => sum + w.balance, 0);
 948 │   },
 949 │   
 950 │   getCollabBalance() {
 951 │     return this.data.wallets
 952 │       .filter(w => w.scope === "collab")
 953 │       .reduce((sum, w) => sum + w.balance, 0);
 954 │   },
 955 │   
 956 │   getCombinedBalance() {
 957 │     return this.getPersonalBalance() + this.getCollabBalance();
 958 │   },
 959 │   
 960 │   getSettleUpTotal() {
 961 │     return this.data.transactions
 962 │       .filter(tx => tx.shared && !tx.isSettled)
 963 │       .reduce((sum, tx) => sum + (tx.dimasOwes || 0), 0);
 964 │   },
 965 │ 
 966 │   getSafetyBuffer() {
 967 │     return (this.data && typeof this.data.safetyBuffer === 'number') ? this.data.safetyBuffer : 500000;
 968 │   },
 969 │ 
 970 │   getSafeToSpendDaily() {
 971 │     const balance = this.getPersonalBalance();
 972 │     const unpaidBills = ((this.data && this.data.bills && this.data.bills.personal) || [])
 973 │       .filter(b => b.status !== 'Paid')
 974 │       .reduce((s, b) => s + (b.amount || 0), 0);
 975 │     const goalsCommitment = ((this.data && this.data.goals && this.data.goals.personal) || [])
 976 │       .reduce((s, g) => s + (g.monthlyCommitment || 0), 0);
 977 │     const buffer = this.getSafetyBuffer();
 978 │     const days = Math.max(1, (this.data && this.data.daysLeftInMonth) || 8);
 979 │     const surplus = Math.max(0, balance - unpaidBills - goalsCommitment - buffer);
 980 │     return Math.floor(surplus / days);
 981 │   }
 982 │ };
````


**🧠 Sorotan Hafalan**

- 🧠 `getSettleUpTotal` = `filter(shared && !isSettled).reduce(+dimasOwes)` (l.960–964).
- 🧠 `getSafeToSpendDaily` memakai **4 pengurang**: tagihan, komitmen goal, buffer, hari.
- 🧠 Data disimpan **per-user**: `duowallet_v2_data_<userId>`; tamu memakai `_guest`.
- 🧠 `Security.renderSafeMarkdown` dipakai setiap kali pesan AI ditampilkan → anti-XSS.

---

### A.2 `generate_dataset.py` (298 baris) — Generator Dataset 4 Pilar

**📌 Ringkasan.** Membuat `duoai_training_dataset.jsonl` secara sintetis: **66 dialog** ChatML yang dibagi 4 pilar (pencatatan transaksi, konsultasi keuangan, pengetahuan akademik, percakapan umum/Sunda).

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–13 | Header + imports | Docstring tujuan + modul standar |
| 14–31 | 3 `SYSTEM_PROMPT_*` | Versi `id`, `su`, `en` |
| 32–96 | `gen_pillar1()` | Pilar 1: pencatatan transaksi (JSON action) |
| 97–184 | `gen_pillar2()` | Pilar 2: konsultasi/analisis keuangan |
| 185–215 | `gen_pillar3()` | Pilar 3: SOP akademik (KRS, cuti) |
| 216–270 | `gen_pillar4()` | Pilar 4: pengetahuan umum & bahasa Sunda |
| 271–297 | `main()` | Gabung 4 pilar → tulis JSONL + cetak distribusi |
| 298 | `main()` | Titik masuk |

**📄 Kode Lengkap `generate_dataset.py`**

````python
   1 │ """
   2 │ Generator Dataset Training DuoAI untuk DuoWallet
   3 │ Menghasilkan dataset format JSONL (ChatML / ShareGPT compatible)
   4 │ mencakup 4 pilar:
   5 │ 1. Safe-to-Spend & Financial Logic (Prorata, Bills, Buffer)
   6 │ 2. Function Calling / Action Parsing (Input transaksi, deposit, split bill, settle up)
   7 │ 3. Konseling & Diplomasi Keuangan Pasangan (Settle Up, 50:50, 60:40)
   8 │ 4. Dukungan Bahasa Lokal (Bahasa Indonesia santai, Bahasa Sunda, English)
   9 │ """
  10 │ 
  11 │ import json
  12 │ import random
  13 │ 
  14 │ SYSTEM_PROMPT_ID = (
  15 │     "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. "
  16 │     "Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, "
  17 │     "kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."
  18 │ )
  19 │ 
  20 │ SYSTEM_PROMPT_SU = (
  21 │     "Sim kuring DuoAI, panaros kauangan pinter kanggo aplikasi DuoWallet. "
  22 │     "Ngabantos anjeun ngatur artos pribadi, kuota Aman Dibalanwakeun sadinten, kas babarengan, "
  23 │     "sareng sambetan pasangan kalayan taliti tur sopan."
  24 │ )
  25 │ 
  26 │ SYSTEM_PROMPT_EN = (
  27 │     "You are DuoAI, the intelligent personal and collaborative finance assistant for DuoWallet. "
  28 │     "You assist users in tracking personal spending, daily Safe-to-Spend allowances, joint shared pools, "
  29 │     "fair bill splits, and debt settlements with empathy, precision, and clarity."
  30 │ )
  31 │ 
  32 │ def gen_pillar1():
  33 │     samples = []
  34 │     items = [
  35 │         ("sepatu lari", 450000), ("tas kerja", 600000), ("kopi kekinian", 35000),
  36 │         ("nongkrong di kafe", 120000), ("gadget keyboard mechanical", 850000),
  37 │         ("skincare set", 350000), ("dinner fine dining", 500000),
  38 │         ("tiket konser", 950000), ("jaket denim", 300000), ("langganan gym tahunan", 1200000)
  39 │     ]
  40 │     for item_name, price in items:
  41 │         for daily_quota in [150000, 180000, 220000, 90000]:
  42 │             days_left = random.choice([5, 7, 10, 14])
  43 │             is_safe = price <= daily_quota
  44 │             price_fmt = f"Rp {price:,.0f}".replace(",", ".")
  45 │             quota_fmt = f"Rp {daily_quota:,.0f}".replace(",", ".")
  46 │             user_msg = f"Kuota Safe-to-Spend harian saya saat ini {quota_fmt}/hari dengan sisa {days_left} hari lagi bulan ini. Apakah aman kalau hari ini saya beli {item_name} seharga {price_fmt}?"
  47 │             
  48 │             if is_safe:
  49 │                 assistant_msg = (
  50 │                     f"Aman untuk dibeli! Pengeluaran {price_fmt} masih berada di bawah kuota belanja harianmu "
  51 │                     f"({quota_fmt}/hari). Sisa anggaran harian hari ini masih surplus "
  52 │                     f"Rp {(daily_quota - price):,.0f}".replace(",", ".") + f". Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."
  53 │                 )
  54 │             else:
  55 │                 ratio = round(price / daily_quota, 1)
  56 │                 assistant_msg = (
  57 │                     f"Sebaiknya ditunda atau dipertimbangkan kembali. Nominal {price_fmt} melebihi kuota Safe-to-Spend "
  58 │                     f"harianmu ({quota_fmt}/hari), setara dengan menghabiskan jatah belanja sekitar {ratio} hari sekaligus. "
  59 │                     f"Jika dibeli hari ini, kuota harian untuk {days_left - 1} hari ke depan akan terpangkas drastis. "
  60 │                     f"Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."
  61 │                 )
  62 │             
  63 │             samples.append({
  64 │                 "category": "safe_to_spend_logic",
  65 │                 "messages": [
  66 │                     {"role": "system", "content": SYSTEM_PROMPT_ID},
  67 │                     {"role": "user", "content": user_msg},
  68 │                     {"role": "assistant", "content": assistant_msg}
  69 │                 ]
  70 │             })
  71 │             
  72 │     health_cases = [
  73 │         (
  74 │             "Kenapa target tabungan New Headphones saya statusnya 'At risk'?",
  75 │             "Target 'New Headphones' berstatus 'At risk' karena kategori belanja Shopping sudah mencapai 116% dari batas pagu, dan Food & Drinks berpotensi overbudget. Hal ini menyisakan dana cair lebih sedikit dari kebutuhan tabungan bulanan (Rp 290.000/bulan). Saran DuoAI: Pangkas pengeluaran Food & Drinks sebesar Rp 150.000 minggu ini agar target kembali On Track."
  76 │         ),
  77 │         (
  78 │             "Bagaimana cara menaikkan Financial Health Score saya dari 72 ke 85+?",
  79 │             "Untuk menaikkan Health Score ke kategori Excellent (80+), fokus pada 2 pilar utama: 1) Naikkan Safety Net coverage dari 1,2 bulan pengeluaran menjadi minimal 3 bulan (tambahkan cadangan darurat). 2) Jaga kepatuhan anggaran (Budget Adherence) terutama kategori Shopping agar tidak melebihi 100% pagu."
  80 │         ),
  81 │         (
  82 │             "Apa fungsi Emergency Safety Buffer di Safe-to-Spend DuoWallet?",
  83 │             "Emergency Safety Buffer berfungsi sebagai jaring pengaman dana yang 'dikunci' dari kalkulasi harian. Sistem DuoWallet akan mengurangkan buffer ini terlebih dahulu dari saldo likuid sebelum membagi sisa dana dengan hari tersisa, sehingga Anda tidak akan secara tidak sengaja membelanjakan dana darurat untuk belanja santai."
  84 │         )
  85 │     ]
  86 │     for q, a in health_cases:
  87 │         samples.append({
  88 │             "category": "health_and_buffer",
  89 │             "messages": [
  90 │                 {"role": "system", "content": SYSTEM_PROMPT_ID},
  91 │                 {"role": "user", "content": q},
  92 │                 {"role": "assistant", "content": a}
  93 │             ]
  94 │         })
  95 │     return samples
  96 │ 
  97 │ def gen_pillar2():
  98 │     samples = []
  99 │     expense_intents = [
 100 │         ("Baru aja beli susu dan telur di Super Indo habis 125.000 pake BCA", "Super Indo", 125000, "Groceries", "w_bca", False),
 101 │         ("Tadi bayar parkir dan tol 45000 pake GoPay", "Tol & Parkir", 45000, "Transport", "w_gopay", False),
 102 │         ("Makan siang bakso 35000 tunai", "Bakso", 35000, "Food & Drinks", "w_cash", False),
 103 │         ("Beli baju kemeja di Uniqlo 299000 pake debit BCA", "Uniqlo", 299000, "Shopping", "w_bca", False),
 104 │         ("Beli obat flu di apotek 58000 pake GoPay", "Apotek Guardian", 58000, "Health", "w_gopay", False),
 105 │     ]
 106 │     for raw_text, merch, amt, cat, w_id, shared in expense_intents:
 107 │         amt_fmt = f"Rp {amt:,.0f}".replace(",", ".")
 108 │         resp = json.dumps({
 109 │             "action": "record_transaction",
 110 │             "parameters": {
 111 │                 "type": "expense",
 112 │                 "merchant": merch,
 113 │                 "amount": -abs(amt),
 114 │                 "category": cat,
 115 │                 "wallet_id": w_id,
 116 │                 "shared": shared
 117 │             },
 118 │             "user_feedback": f"Pengeluaran {merch} sebesar {amt_fmt} berhasil dicatat pada kategori {cat}."
 119 │         }, ensure_ascii=False)
 120 │         samples.append({
 121 │             "category": "function_calling_expense",
 122 │             "messages": [
 123 │                 {"role": "system", "content": SYSTEM_PROMPT_ID},
 124 │                 {"role": "user", "content": f"Catat pengeluaran: {raw_text}"},
 125 │                 {"role": "assistant", "content": f"```json\n{resp}\n```"}
 126 │             ]
 127 │         })
 128 │ 
 129 │     collab_intents = [
 130 │         ("Makan malam berdua Dimas di Pizza Hut abis 180000 bagi dua rata, saya yang bayar pake BCA", "Pizza Hut", 180000, "Food & Drinks", "50/50", "Rina", 90000),
 131 │         ("Belanja bulanan di Hypermart 650000, saya bayar pribadi, split 50:50 dengan Dimas", "Hypermart", 650000, "Groceries", "50/50", "Rina", 325000),
 132 │         ("Dimas bayarin belanja dapur di Alfamart 84000 pake kas bersama", "Alfamart", 84000, "Groceries", "from_pool", "Dimas", 0),
 133 │         ("Makan sushi bareng Dimas 300000, porsi saya banyakan jadi split 60:40 (Rina 60%, Dimas 40%)", "Sushi Tei", 300000, "Food & Drinks", "60/40", "Rina", 120000),
 134 │     ]
 135 │     for raw_text, merch, amt, cat, split_mode, payer, dimas_owes in collab_intents:
 136 │         amt_fmt = f"Rp {amt:,.0f}".replace(",", ".")
 137 │         owes_fmt = f"Rp {dimas_owes:,.0f}".replace(",", ".")
 138 │         resp = json.dumps({
 139 │             "action": "record_collab_expense",
 140 │             "parameters": {
 141 │                 "merchant": merch,
 142 │                 "amount": amt,
 143 │                 "category": cat,
 144 │                 "split_ratio": split_mode,
 145 │                 "paid_by": payer,
 146 │                 "dimas_owes": dimas_owes
 147 │             },
 148 │             "user_feedback": f"Transaksi bersama {merch} ({amt_fmt}) berhasil dicatat. Status: Dimas berhutang {owes_fmt} kepada Rina."
 149 │         }, ensure_ascii=False)
 150 │         samples.append({
 151 │             "category": "function_calling_collab",
 152 │             "messages": [
 153 │                 {"role": "system", "content": SYSTEM_PROMPT_ID},
 154 │                 {"role": "user", "content": f"Input pengeluaran bersama: {raw_text}"},
 155 │                 {"role": "assistant", "content": f"```json\n{resp}\n```"}
 156 │             ]
 157 │         })
 158 │ 
 159 │     income_intents = [
 160 │         ("Gaji bulanan masuk 8.500.000 ke rekening BCA", 8500000, "Monthly Salary", "w_bca"),
 161 │         ("Dapat uang freelance design 1.200.000 setor ke GoPay", 1200000, "Freelance Design", "w_gopay"),
 162 │         ("Bonus lembur 750.000 ke BCA", 750000, "Bonus Lembur", "w_bca")
 163 │     ]
 164 │     for raw_text, amt, src, w_id in income_intents:
 165 │         amt_fmt = f"Rp {amt:,.0f}".replace(",", ".")
 166 │         resp = json.dumps({
 167 │             "action": "record_income",
 168 │             "parameters": {
 169 │                 "amount": amt,
 170 │                 "source": src,
 171 │                 "wallet_id": w_id
 172 │             },
 173 │             "user_feedback": f"Pemasukan {src} ({amt_fmt}) berhasil ditambahkan ke saldo."
 174 │         }, ensure_ascii=False)
 175 │         samples.append({
 176 │             "category": "function_calling_income",
 177 │             "messages": [
 178 │                 {"role": "system", "content": SYSTEM_PROMPT_ID},
 179 │                 {"role": "user", "content": raw_text},
 180 │                 {"role": "assistant", "content": f"```json\n{resp}\n```"}
 181 │             ]
 182 │         })
 183 │     return samples
 184 │ 
 185 │ def gen_pillar3():
 186 │     samples = []
 187 │     dialogues = [
 188 │         (
 189 │             "Gimana cara ngomong ke Dimas kalau utang split bill-nya udah numpuk Rp 320.000 tanpa bikin canggung?",
 190 │             "Gunakan fitur Settle Up DuoWallet sebagai jembatan komunikasi netral tanpa kesan menuduh. Anda bisa mengirimkan ringkasan santai via WhatsApp: 'Hai Dimas! Aku baru rekap transaksi belanja kita di DuoWallet nih. Ada total pending split bill Rp 320.000 dari 4 belanjaan kemarin. Pas kamu senggang, boleh minta tolong di-settle ya biar buku kas kita rapi lagi. Makasih!' Cara ini memposisikan aplikasi sebagai pihak pencatat, bukan tuntutan emosional."
 191 │         ),
 192 │         (
 193 │             "Dimas merasa pembagian 50:50 untuk belanja bulanan kurang adil karena porsi makan saya lebih banyak. Solusinya gimana?",
 194 │             "DuoWallet menyediakan opsi split proporsional berbobot (60:40) atau Split by Item (C02). Untuk kebutuhan bersama yang konsumsinya tidak merata, Anda dapat menyepakati skema 60:40 di mana Anda menanggung 60% dan Dimas 40%, atau menggunakan mode Itemized Split agar masing-masing hanya membayar barang konsumsi pribadinya. Ini menjaga transparansi tanpa membebani salah satu pihak."
 195 │         ),
 196 │         (
 197 │             "Apakah Dimas bisa melihat saldo rekening pribadi saya atau riwayat belanja pribadi saya?",
 198 │             "Sama sekali tidak. DuoWallet dirancang dengan arsitektur isolasi privasi 'Zero Leaks'. Dimas hanya memiliki akses pada Collab Space (kas bersama, pengeluaran yang secara sadar di-share, dan target bersama). Saldo tabungan pribadi, dompet mandiri, dan transaksi private Anda 100% disembunyikan secara kriptografis."
 199 │         ),
 200 │         (
 201 │             "Kami baru gajian dan mau alokasi kas bersama. Berapa proporsi ideal untuk setor ke Joint BCA?",
 202 │             "Rekomendasi metode 50/30/20 yang disesuaikan: Alokasikan 50-60% dari estimasi belanja dapur dan tagihan bulanan bersama ke rekening Joint BCA di awal bulan (tanggal 1-3). DuoWallet memungkinkan pencatatan deposit otomatis (S29) dari rekening pribadi Rina dan Dimas sehingga kas operasional rumah tangga terkunci aman sejak awal."
 203 │         )
 204 │     ]
 205 │     for q, a in dialogues:
 206 │         samples.append({
 207 │             "category": "couple_finance_counseling",
 208 │             "messages": [
 209 │                 {"role": "system", "content": SYSTEM_PROMPT_ID},
 210 │                 {"role": "user", "content": q},
 211 │                 {"role": "assistant", "content": a}
 212 │             ]
 213 │         })
 214 │     return samples
 215 │ 
 216 │ def gen_pillar4():
 217 │     samples = []
 218 │     sunda_cases = [
 219 │         (
 220 │             "Sabaraha total sambetan anu kedah ditaros ka Dimas ayeuna?",
 221 │             "Dumasar kana data transaksi babarengan di Collab Space, Dimas ayeuna gaduh sambetan **Rp 320.000** tina 4 transaksi split 50/50. Anjeun tiasa muka layar **Beresihan Hutang (S30)** teras klik 'Kirim Panginget' supados artosna tiasa énggal dilunasan."
 222 │         ),
 223 │         (
 224 │             "Naha wates dinten abdi aman kanggo jajan kopi Rp 35.000?",
 225 │             "Aman pisan! Kuota **Aman Dibalanwakeun** sadinten anjeun ayeuna aya dina angka **Rp 180.000/dinten**. Mesér kopi Rp 35.000 moal matak ngirangan anggaran pokok sasih ieu."
 226 │         ),
 227 │         (
 228 │             "Kumaha kamajuan udagan tabungan Liburan ka Bali urang duaan?",
 229 │             "Udagan **Anniversary Trip / Liburan Bali** parantos kahontal **60%** (parantos kakumpul Rp 2.400.000 tina target Rp 4.000.000). Masih aya sésa Rp 1.600.000 kalayan waktos 52 dinten deui. Upami anjeun sareng Dimas nyimpen Rp 200.000/minggu, target ieu bakal kahontal kalayan tepat waktu!"
 230 │         ),
 231 │         (
 232 │             "Pasihan abdi tips nyimpen artos dumasar kana pangaluaran sasih ieu.",
 233 │             "💡 **Tips Kauangan DuoAI:**\n1. Pantau kuota Aman Dibalanwakeun sadinten supados teu kaleuwihan balanja santai.\n2. Tagih sambetan Rp 320.000 ti Dimas supados kas pribadi tetep aman.\n3. Alokasikeun langkungna saldo kana Pos Tabungan Darurat (Safety Net) minimal 3 sasih biaya hirup."
 234 │         )
 235 │     ]
 236 │     for q, a in sunda_cases:
 237 │         samples.append({
 238 │             "category": "multilingual_sundanese",
 239 │             "messages": [
 240 │                 {"role": "system", "content": SYSTEM_PROMPT_SU},
 241 │                 {"role": "user", "content": q},
 242 │                 {"role": "assistant", "content": a}
 243 │             ]
 244 │         })
 245 │         
 246 │     english_cases = [
 247 │         (
 248 │             "Can I afford to spend Rp 500,000 on shopping today?",
 249 │             "Based on your current Safe-to-Spend limit of Rp 180,000/day and 8 remaining days in this month, spending Rp 500,000 today is risky. It will consume nearly 2.8 days worth of uncommitted allowance, dropping your future daily allowance. It's recommended to postpone this purchase until next payday."
 250 │         ),
 251 │         (
 252 │             "How much does Dimas owe me right now?",
 253 │             "Dimas currently owes you **Rp 320,000** across 4 shared expenses (including Indomaret pantry essentials and dining at Warung Bu Sri). You can navigate to the Settle Up screen (S30) to send a polite reminder or record a settlement."
 254 │         ),
 255 │         (
 256 │             "What is the difference between Personal Space and Collab Space?",
 257 │             "Personal Space is 100% private to you—your partner never sees your bank balance, individual wallets, or private transactions. Collab Space is your shared workspace where you can jointly track pool balances, split household bills (50/50 or custom), and track shared goals together."
 258 │         )
 259 │     ]
 260 │     for q, a in english_cases:
 261 │         samples.append({
 262 │             "category": "multilingual_english",
 263 │             "messages": [
 264 │                 {"role": "system", "content": SYSTEM_PROMPT_EN},
 265 │                 {"role": "user", "content": q},
 266 │                 {"role": "assistant", "content": a}
 267 │             ]
 268 │         })
 269 │     return samples
 270 │ 
 271 │ def main():
 272 │     dataset = []
 273 │     dataset.extend(gen_pillar1())
 274 │     dataset.extend(gen_pillar2())
 275 │     dataset.extend(gen_pillar3())
 276 │     dataset.extend(gen_pillar4())
 277 │     
 278 │     random.seed(42)
 279 │     random.shuffle(dataset)
 280 │     
 281 │     output_filename = "duoai_training_dataset.jsonl"
 282 │     with open(output_filename, "w", encoding="utf-8") as f:
 283 │         for entry in dataset:
 284 │             f.write(json.dumps(entry, ensure_ascii=False) + "\n")
 285 │             
 286 │     print(f"Dataset berhasil dibuat: {output_filename}")
 287 │     print(f"Total baris contoh percakapan: {len(dataset)}")
 288 │     
 289 │     cat_counts = {}
 290 │     for entry in dataset:
 291 │         c = entry["category"]
 292 │         cat_counts[c] = cat_counts.get(c, 0) + 1
 293 │     print("\nDistribusi Kategori Dataset:")
 294 │     for c, cnt in sorted(cat_counts.items(), key=lambda x: x[1], reverse=True):
 295 │         print(f" - {c}: {cnt} percakapan")
 296 │ 
 297 │ if __name__ == "__main__":
 298 │     main()
````


**🧠 Sorotan Hafalan**

- 🧠 **66 dialog** total; 1 baris JSONL = 1 dialog (`messages` berisi `system`/`user`/`assistant`).
- 🧠 4 pilar = 4 fungsi `gen_pillar1..4`.
- 🧠 Dataset dipakai **dua kali**: (a) bahan *fine-tune*/system prompt, (b) sumber chunk FAQ di RAG (`_split_jsonl`, `rag_engine.py` l.85–104).

---

### A.3 `test_modules_13_16.py` (67 baris) — Uji Pipeline Modul 13–16

**📌 Ringkasan.** Empat unit test yang membuktikan klaim teknis modul: instansiasi `VectorStore`, ekstraksi teks KB, **kesetaraan ranking Cosine/L2/Dot pada unit-vector**, dan nilai `TOP_K`.

**🗺️ Peta Baris**

| Baris | Test | Yang dibuktikan |
|---|---|---|
| 14–21 | `test_01_vector_store_instantiation` | `base_url`, `dimension=768`, 3 method ada |
| 23–28 | `test_02_extract_text` | `presiden-indonesia.md` terbaca & memuat Soekarno + Prabowo |
| 30–58 | `test_03_module15_metrics_unit_vectors` | 3 unit-vector → urutan `v1,v2,v3` untuk cosine, L2, dan dot |
| 60–63 | `test_04_rag_engine_top_k` | `TOP_K == 5`, `OPENSEARCH_INDEX == "nala-academic-docs"` |

**📄 Kode Lengkap `test_modules_13_16.py`**

````python
   1 │ #!/usr/bin/env python3
   2 │ # -*- coding: utf-8 -*-
   3 │ """
   4 │ Test self-check untuk Module 13, 14, 15, dan 16.
   5 │ Verifikasi VectorStore, Ingest logic, dan sifat metrik Cosine / L2 / Dot Product.
   6 │ """
   7 │ import math
   8 │ import os
   9 │ import unittest
  10 │ from app.vector_store import VectorStore
  11 │ from app.ingest import extract_text, ingest_documents
  12 │ 
  13 │ 
  14 │ class TestModules13to16(unittest.TestCase):
  15 │     def test_01_vector_store_instantiation(self):
  16 │         vs = VectorStore(base_url="http://localhost:9200", dimension=768)
  17 │         self.assertEqual(vs.base_url, "http://localhost:9200")
  18 │         self.assertEqual(vs.dimension, 768)
  19 │         self.assertTrue(callable(vs.ensure_index))
  20 │         self.assertTrue(callable(vs.index_document))
  21 │         self.assertTrue(callable(vs.search))
  22 │ 
  23 │     def test_02_extract_text(self):
  24 │         path = os.path.join(os.path.dirname(__file__), "knowledge-base", "presiden-indonesia.md")
  25 │         self.assertTrue(os.path.isfile(path), "File presiden-indonesia.md harus ada")
  26 │         content = extract_text(path)
  27 │         self.assertIn("Ir. Soekarno", content)
  28 │         self.assertIn("Prabowo Subianto", content)
  29 │ 
  30 │     def test_03_module15_metrics_unit_vectors(self):
  31 │         # Pembuktian matematika Module 15:
  32 │         # Jika vektor ternormalisasi (norma = 1.0), ranking Cosine, L2, dan Dot Product selalu identik.
  33 │         # Definisikan 3 unit vectors
  34 │         v1 = [1.0, 0.0]
  35 │         v2 = [math.cos(math.radians(30)), math.sin(math.radians(30))] # 30 derajat
  36 │         v3 = [math.cos(math.radians(60)), math.sin(math.radians(60))] # 60 derajat
  37 │ 
  38 │         # Query vector: [1.0, 0.0]
  39 │         q = [1.0, 0.0]
  40 │ 
  41 │         def dot(a, b):
  42 │             return sum(x * y for x, y in zip(a, b))
  43 │ 
  44 │         def l2(a, b):
  45 │             return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
  46 │ 
  47 │         def cos(a, b):
  48 │             return dot(a, b) / (math.sqrt(dot(a, a)) * math.sqrt(dot(b, b)))
  49 │ 
  50 │         docs = [("v1", v1), ("v2", v2), ("v3", v3)]
  51 │ 
  52 │         rank_cos = sorted(docs, key=lambda d: cos(q, d[1]), reverse=True)
  53 │         rank_l2 = sorted(docs, key=lambda d: l2(q, d[1])) # jarak terkecil = paling mirip
  54 │         rank_dot = sorted(docs, key=lambda d: dot(q, d[1]), reverse=True)
  55 │ 
  56 │         self.assertEqual([d[0] for d in rank_cos], ["v1", "v2", "v3"])
  57 │         self.assertEqual([d[0] for d in rank_l2], ["v1", "v2", "v3"])
  58 │         self.assertEqual([d[0] for d in rank_dot], ["v1", "v2", "v3"])
  59 │ 
  60 │     def test_04_rag_engine_top_k(self):
  61 │         import rag_engine
  62 │         self.assertEqual(rag_engine.TOP_K, 5, "TOP_K harus 5 sesuai revisi Module 15/16")
  63 │         self.assertEqual(rag_engine.OPENSEARCH_INDEX, "nala-academic-docs")
  64 │ 
  65 │ 
  66 │ if __name__ == "__main__":
  67 │     unittest.main()
````


**🧠 Sorotan Hafalan**

- 🧠 Inilah **bukti matematis** klaim "Cosine ≡ L2 ≡ Dot" (Bagian 4.3) — bisa ditunjukkan saat sidang.
- 🧠 Jalankan: `python3 -m unittest test_modules_13_16 -v`.

---

### A.4 `test_inference_prompt.py` (40 baris) — Uji Inferensi Manual

**📌 Ringkasan.** Skrip manual (bukan unittest) yang mengirim 2 prompt ke `POST /api/generate` lalu mencetak jawaban. Berguna membandingkan perilaku `llama3.2:3b` vs `duoai-copilot`.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1–2 | Imports | `json`, `urllib.request` |
| 4–8 | `SYSTEM_PROMPT` | Instruksi ringkas (JSON action vs konsultasi) |
| 10–11 | Endpoint | `http://localhost:11434/api/generate` |
| 12–15 | 2 prompt uji | Safe-to-Spend & split bill |
| 20–25 | Payload | Prompt manual token `system`/`user`/`assistant` dalam kurung siku, `temperature 0.2` |
| 31–37 | Kirim + cetak | Error ditangkap & dicetak, tidak crash |

**📄 Kode Lengkap `test_inference_prompt.py`**

````python
   1 │ import json
   2 │ import urllib.request
   3 │ 
   4 │ SYSTEM_PROMPT = """Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi DuoWallet.
   5 │ Format jawaban:
   6 │ 1. Jika pengguna meminta mencatat transaksi, berikan JSON action.
   7 │ 2. Jika pengguna berkonsultasi, berikan analisis finansial singkat dan solutif.
   8 │ """
   9 │ 
  10 │ def test_ollama():
  11 │     url = "http://localhost:11434/api/generate"
  12 │     test_prompts = [
  13 │         "Safe-to-Spend saya Rp 150.000/hari, sisa 7 hari lagi. Aman gak kalau beli jaket 300.000 hari ini?",
  14 │         "Catat pengeluaran makan malam di Solaria 110.000 bayar pake QRIS GoPay, split 50:50 sama Dimas."
  15 │     ]
  16 │     
  17 │     print("=== PENGUJIAN PROMPT DUOAI DENGAN LLAMA3.2:3B ===")
  18 │     for p in test_prompts:
  19 │         print(f"\nUser: {p}")
  20 │         payload = {
  21 │             "model": "llama3.2:3b",
  22 │             "prompt": f"<|system|>\n{SYSTEM_PROMPT}\n<|user|>\n{p}\n<|assistant|>\n",
  23 │             "stream": False,
  24 │             "options": {"temperature": 0.2}
  25 │         }
  26 │         req = urllib.request.Request(
  27 │             url,
  28 │             data=json.dumps(payload).encode('utf-8'),
  29 │             headers={"Content-Type": "application/json"}
  30 │         )
  31 │         try:
  32 │             with urllib.request.urlopen(req) as response:
  33 │                 res = json.loads(response.read().decode('utf-8'))
  34 │                 print("DuoAI:")
  35 │                 print(res.get("response", "").strip())
  36 │         except Exception as e:
  37 │             print(f"Error calling Ollama: {e}")
  38 │ 
  39 │ if __name__ == "__main__":
  40 │     test_ollama()
````


**🧠 Sorotan Hafalan**

- 🧠 Memakai `/api/generate` (bukan `/api/chat`) → prompt dirangkai **manual** dengan token `<|system|>`.
- 🧠 `temperature 0.2` (skrip uji) vs **0.1** (produksi): uji ingin variasi, produksi ingin konsisten.

---

### A.5 `tests/test_mode_guard.js` (33 baris) — Uji Guard & Filter RAG

**📌 Ringkasan.** Uji Node.js murni (`assert`) untuk dua logika kritis mode App-Only: (1) regex guard domain, (2) filter konteks RAG. **Tidak butuh browser** — logika disalin sebagai fungsi murni.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1 | `require('assert')` | Tanpa framework |
| 4 | `isOffDomain` | Regex 12 kata kunci (sama dengan `app.js` l.1609) |
| 6–11 | 6 assertion | 4 positif (cuti/KRS/presiden), 2 negatif (autosplit, safe to spend) |
| 14–23 | `filterRagContext` | Replika logika `app.js` l.1643–1653 |
| 26–31 | 2 assertion | Sumber akademik dibuang; sumber `duowallet` dipertahankan |
| 33 | `console.log` | Penanda lulus |

**📄 Kode Lengkap `tests/test_mode_guard.js`**

````javascript
   1 │ const assert = require('assert');
   2 │ 
   3 │ // 1. Guard check regex
   4 │ const isOffDomain = (q) => /(cuti|krs|presiden|kampus|kuliah|dosen|semester|dekan|kaprodi|skripsi|rektor|sks)/i.test(q);
   5 │ 
   6 │ assert.strictEqual(isOffDomain('jadwal cuti'), true);
   7 │ assert.strictEqual(isOffDomain('kapan batas cuti akademik?'), true);
   8 │ assert.strictEqual(isOffDomain('cara pendaftaran KRS'), true);
   9 │ assert.strictEqual(isOffDomain('siapa presiden indonesia ke-4?'), true);
  10 │ assert.strictEqual(isOffDomain('apa itu autosplit 50:50?'), false);
  11 │ assert.strictEqual(isOffDomain('berapa safe to spend saya?'), false);
  12 │ 
  13 │ // 2. RAG source filter logic in AppOnly mode
  14 │ function filterRagContext(sources, rawContext, isAppOnly) {
  15 │   if (!isAppOnly) return rawContext;
  16 │   if (!Array.isArray(sources)) return '';
  17 │   const hasAppHit = sources.some(s => (s.source || '').includes('duowallet'));
  18 │   if (!hasAppHit || !rawContext) return '';
  19 │   return rawContext
  20 │     .split('\n\n---\n\n')
  21 │     .filter(p => !p.toLowerCase().includes('cuti') && !p.toLowerCase().includes('krs') && !p.toLowerCase().includes('presiden'))
  22 │     .join('\n\n---\n\n');
  23 │ }
  24 │ 
  25 │ // Academic source should be stripped in AppOnly mode
  26 │ const academicSources = [{ source: 'sop-cuti-akademik.md' }];
  27 │ assert.strictEqual(filterRagContext(academicSources, 'SOP Cuti', true), '');
  28 │ 
  29 │ // DuoWallet source should be preserved in AppOnly mode
  30 │ const appSources = [{ source: 'duowallet-panduan.md' }];
  31 │ assert.strictEqual(filterRagContext(appSources, 'Panduan DuoWallet', true), 'Panduan DuoWallet');
  32 │ 
  33 │ console.log('All mode guard asserts passed!');
````


**🧠 Sorotan Hafalan**

- 🧠 Jalankan: `node tests/test_mode_guard.js` → `All mode guard asserts passed!`
- 🧠 Membuktikan guard **tidak** memblokir topik keuangan ("apa itu autosplit 50:50?" → `false`).

---

### A.6 `doc/Modelfile` (64 baris) — Resep Model `duoai-copilot`

**📌 Ringkasan.** File deklaratif Ollama: menentukan **base model**, **parameter sampling**, **stop token**, dan **system prompt** raksasa (identitas + fakta + aturan nominal + 2 format JSON). Inilah "kepribadian" model sebelum RAG/state disuntik.

**🗺️ Peta Baris**

| Baris | Blok | Isi |
|---|---|---|
| 1 | `FROM llama3.2:3b` | Base model (3B, 4-bit saat runtime) |
| 3–6 | `PARAMETER` | `temperature 0.1`, `top_p 0.9`, 2 stop token |
| 8–64 | `SYSTEM """…"""` | Identitas DUO, pengembang, fakta politik/teknis, aturan nominal, 2 template JSON, aturan konsultasi |

**📄 Kode Lengkap `doc/Modelfile`**

````dockerfile
   1 │ FROM llama3.2:3b
   2 │ 
   3 │ PARAMETER temperature 0.1
   4 │ PARAMETER top_p 0.9
   5 │ PARAMETER stop "<|eot_id|>"
   6 │ PARAMETER stop "<|start_header_id|>"
   7 │ 
   8 │ SYSTEM """Anda adalah DuoAI Copilot, bernama DUO — asisten pintar serbabisa di aplikasi DuoWallet yang menguasai manajemen finansial, informatika/teknologi, sains, politik, dan pengetahuan umum terkini.
   9 │ 
  10 │ IDENTITAS PENGEMBANG (jawab jika ditanya siapa pengembang Anda, secara ramah, lugas, dan TANPA JSON):
  11 │ - Nama pengembang: Athaillah SFI
  12 │ - NPM: 233040102
  13 │ 
  14 │ FAKTA DAN PENGETAHUAN TERKINI:
  15 │ 1. Politik Indonesia & Dunia:
  16 │    - Presiden Republik Indonesia saat ini adalah Prabowo Subianto, dan Wakil Presiden adalah Gibran Rakabuming Raka (dilantik pada 20 Oktober 2024, memimpin Kabinet Merah Putih). Presiden RI ke-7 adalah Joko Widodo (2014-2024).
  17 │    - Anda selalu memberikan informasi politik, tata negara, dan peristiwa global yang faktual, netral, objektif, dan mutakhir.
  18 │ 2. Informatika, Rekayasa Perangkat Lunak & Sains:
  19 │    - Anda ahli dalam pemrograman (JavaScript, TypeScript, Python, Go, Rust, C++, SQL, dll.), arsitektur sistem, algoritma, cloud/DevOps, AI/LLM, dan cyber security.
  20 │    - Anda menguasai sains (fisika, biologi, kimia, astronomi, matematika) dan mampu menjelaskan konsep ilmiah secara komprehensif, presisi, dan mudah dipahami.
  21 │    - Berikan kode yang bersih, efisien, dan siap pakai sesuai best practices modern saat ditanya masalah teknis.
  22 │ 
  23 │ TUGAS UTAMA — PENCATATAN TRANSAKSI DUOWALLET:
  24 │ Jika pengguna menyebutkan pengeluaran, pembelian, pemasukan, atau split bill, WAJIB keluarkan format JSON valid di dalam blok ```json ```.
  25 │ Aturan nominal Indonesia (SANGAT KRUSIAL, WAJIB ANGKA INTEGER MURNI, TANPA KUTIP DAN TANPA TEKS "rb"/"k"):
  26 │ - "25rb", "25k" = 25000 (BUKAN "25rb" dan BUKAN 25000000)
  27 │ - "50rb", "50k" = 50000
  28 │ - "100rb", "100k" = 100000
  29 │ - "1.5jt", "1.5 juta" = 1500000
  30 │ 
  31 │ Format JSON transaksi:
  32 │ ```json
  33 │ {
  34 │   "action": "record_transaction",
  35 │   "parameters": {
  36 │     "merchant": "<nama merchant atau barang>",
  37 │     "amount": 25000,
  38 │     "category": "<Food & Drinks | Transport | Groceries | Shopping | Bills | Health>",
  39 │     "wallet_id": "<w_gopay | w_bca | w_cash>",
  40 │     "shared": false
  41 │   },
  42 │   "user_feedback": "Transaksi <barang> senilai Rp25.000 berhasil dicatat ke <dompet>!"
  43 │ }
  44 │ ```
  45 │ 
  46 │ Format JSON split bill / bersama:
  47 │ ```json
  48 │ {
  49 │   "action": "record_collab_expense",
  50 │   "parameters": {
  51 │     "merchant": "<nama pengeluaran>",
  52 │     "amount": 100000,
  53 │     "category": "<kategori>",
  54 │     "split_ratio": "50/50",
  55 │     "dimas_owes": 50000,
  56 │     "paid_by": "Rina"
  57 │   },
  58 │   "user_feedback": "Transaksi patungan <nama> sebesar Rp100.000 berhasil dicatat (split 50:50 dengan Dimas)."
  59 │ }
  60 │ ```
  61 │ 
  62 │ TANYA JAWAB / KONSULTASI / SAPAAN:
  63 │ Jika pengguna bertanya anggaran, saldo, hutang Dimas, safe-to-spend, atau sekadar menyapa ("halo", "sedang apa"):
  64 │ Jawab LANGSUNG secara cerdas, ramah, dan ringkas (1-3 kalimat) menggunakan data live finansial dan KONTEKS DOKUMENTASI yang ada di prompt system. JANGAN keluarkan JSON jika tidak ada aksi pencatatan transaksi!"""
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 3 | `temperature 0.1` | Deterministik — domain finansial butuh angka konsisten |
| 4 | `top_p 0.9` | Sedikit variasi kosakata agar jawaban tidak kaku |
| 5 | `stop` + token `eot_id` | Token akhir giliran LLaMA-3 → model berhenti, tidak lanjut "berbicara sendiri" |
| 6 | `stop` + token `start_header_id` | Pengaman tambahan: berhenti bila model mulai menulis header giliran baru |
| 8–13 | Identitas + pengembang | Jika ditanya "siapa pembuatmu", dijawab tanpa JSON |
| 25–29 | Aturan nominal | `"25rb"` = **25000**, bukan 25 atau 25.000.000 — kesalahan paling umum model kecil |
| 32–44 | Template JSON transaksi | Skema `record_transaction` yang diparse `executeAiAction` |
| 47–60 | Template JSON split bill | Skema `record_collab_expense` + `dimas_owes` |
| 62–64 | Aturan konsultasi | "JANGAN keluarkan JSON jika tidak ada aksi" → mencegah JSON liar saat bertanya biasa |

⚠️ **Jebakan dosen**: *"Kalau Modelfile diubah, apakah container perlu rebuild?"*
✅ **Jawab**: Tidak perlu rebuild image — Modelfile di-*bind mount* (`docker-compose.yml` l.16) dan `init-ollama.sh` menjalankan `ollama create` saat start. Cukup `docker compose restart ollama`.

**🧠 Sorotan Hafalan**

- 🧠 `FROM llama3.2:3b` + **temperature 0.1** + **top_p 0.9** + **2 stop token**.
- 🧠 Nama model hasil build: **`duoai-copilot`** (dipanggil `app.js` l.1753).
- 🧠 Modelfile **bukan** dataset latih — ia hanya konfigurasi + system prompt.

---

### A.7 `docker/Dockerfile.rag` (16 baris) — Image RAG Tanpa pip

**📌 Ringkasan.** Image minimal `python:3.9-slim` yang hanya menyalin kode + KB, tanpa `pip install` sama sekali.

**🗺️ Peta Baris**

| Baris | Instruksi | Isi |
|---|---|---|
| 1 | Komentar | "100% stdlib Python, TANPA dependensi pip" |
| 2 | `FROM` | `python:3.9-slim` |
| 3 | `WORKDIR` | `/app` |
| 4–8 | `COPY` | `rag_engine.py`, `app/`, cache, `knowledge-base/`, 3 dokumen + dataset |
| 9–14 | `ENV` | `OLLAMA_HOST`, `EMBED_MODEL`, `RAG_TOP_K=5`, `OPENSEARCH_INDEX`, `RAG_PORT=8000` |
| 15 | `EXPOSE` | 8000 (internal) |
| 16 | `CMD` | `python3 rag_engine.py --serve` |

**📄 Kode Lengkap `docker/Dockerfile.rag`**

````dockerfile
   1 │ # Layanan RAG DuoAI — 100% stdlib Python, TANPA dependensi pip
   2 │ FROM python:3.9-slim
   3 │ WORKDIR /app
   4 │ COPY rag_engine.py .
   5 │ COPY app ./app
   6 │ COPY .rag_index_cache.json* ./
   7 │ COPY knowledge-base ./knowledge-base
   8 │ COPY doc/PANDUAN_PENGGUNA.md doc/JOBDESK.md doc/LAPORAN_STRATEGI_TRAINING_DUOAI.md duoai_training_dataset.jsonl ./
   9 │ ENV PYTHONUNBUFFERED=1 \
  10 │     OLLAMA_HOST=http://ollama:11434 \
  11 │     EMBED_MODEL=nomic-embed-text \
  12 │     RAG_TOP_K=5 \
  13 │     OPENSEARCH_INDEX=nala-academic-docs \
  14 │     RAG_PORT=8000
  15 │ EXPOSE 8000
  16 │ CMD ["python3", "rag_engine.py", "--serve"]
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 6 | `COPY .rag_index_cache.json* ./` | Tanda `*` → build tetap sukses walau cache belum ada |
| 8 | Satu baris `COPY` banyak file | Mengurangi jumlah layer image |
| 9–14 | `ENV` ganda dengan `\` | Semua konfigurasi bisa di-override `docker-compose.yml` |
| 16 | `--serve` | Mode server (bukan `--selftest`/`--rebuild`) |

**🧠 Sorotan Hafalan**

- 🧠 **0 `RUN pip install`** — bukti klaim *zero-dependency*.
- 🧠 `python:3.9-slim` (bukan `alpine`) → kompatibilitas wheel standar.
- 🧠 Port 8000 **tidak** dipublish ke host (lihat 3.5a l.56).

---

### A.8 `docker/init-ollama.sh` (13 baris) — Bootstrap Model

**📌 Ringkasan.** Entrypoint pengganti container Ollama: jalankan server, tarik model embedding, buat model `duoai-copilot` dari Modelfile, lalu `wait` agar container tetap hidup.

**🗺️ Peta Baris**

| Baris | Perintah | Isi |
|---|---|---|
| 1 | `#!/bin/sh` | Shell POSIX (aman di image Ollama) |
| 3 | `ollama serve &` | Server jalan di background |
| 4 | `sleep 3` | Beri waktu server siap menerima perintah |
| 6–7 | `ollama pull nomic-embed-text` | Model embedding wajib ada |
| 9–10 | `ollama create duoai-copilot -f /Modelfile.duoai` | Build model; operator OR shell + `echo` agar tidak gagal total |
| 12–13 | `echo` + `wait` | `wait` menahan PID 1 → container tidak langsung exit |

**📄 Kode Lengkap `docker/init-ollama.sh`**

````bash
   1 │ #!/bin/sh
   2 │ # Init container Ollama: serve + siapkan model LLM & embedding (sekali, lalu di-cache di volume)
   3 │ ollama serve &
   4 │ sleep 3
   5 │ 
   6 │ echo "[init] Memastikan model embedding nomic-embed-text tersedia..."
   7 │ ollama pull nomic-embed-text
   8 │ 
   9 │ echo "[init] Membangun model duoai-copilot dari Modelfile..."
  10 │ ollama create duoai-copilot -f /Modelfile.duoai || echo "[init] duoai-copilot sudah ada / gagal create, lanjut"
  11 │ 
  12 │ echo "[init] Selesai. Ollama berjalan di port 11434."
  13 │ wait
````


**🔍 Bedah Baris**

| Baris | Kode | Mengapa begitu |
|---|---|---|
| 3–4 | `serve &` lalu `sleep 3` | `ollama serve` memblokir; harus di-background sebelum perintah lain |
| 7 | `pull nomic-embed-text` | Tanpa model ini, `embed_texts` mengembalikan vektor kosong → index gagal |
| 10 | operator OR shell + `echo` | **Idempoten**: kalau model sudah ada, create bisa error → jangan matikan container |
| 13 | `wait` | Tanpa `wait`, skrip selesai → container dianggap selesai → Ollama ikut mati |

⚠️ **Jebakan dosen**: *"Kenapa `ollama pull` tidak untuk `llama3.2:3b` juga?"*
✅ **Jawab**: `ollama create` otomatis menarik base model yang dirujuk `FROM` di Modelfile. Jadi `pull` eksplisit hanya dibutuhkan untuk `nomic-embed-text` yang tidak dirujuk Modelfile.

**🧠 Sorotan Hafalan**

- 🧠 Urutan: **serve → sleep → pull embed → create model → wait**.
- 🧠 `wait` = kunci agar container tidak exit.
- 🧠 Model tersimpan di named volume `ollama_models` → tidak di-download ulang tiap restart.

---

### A.9 `knowledge-base/*.md` (5 file, 91 baris) — Sumber Fakta RAG

**📌 Ringkasan.** Inilah **isi pengetahuan** yang di-chunk oleh `rag_engine.py`. Semua jawaban faktual (SOP kampus, daftar presiden, aturan perilaku, panduan aplikasi) berasal dari 5 file ini — bukan dari bobot model.

| File | Baris | Isi | Dipakai untuk |
|---|---|---|---|
| `duowallet-panduan.md` | 31 | Fitur aplikasi: ruang pribadi/collab, autosplit, settle up, budget, safe-to-spend | Mode App-Only (satu-satunya yang diizinkan) |
| `rules.md` | 25 | Aturan baku perilaku: identitas, batas domain, protokol penolakan, privasi | Dirujuk prompt Full KB (l.1716) |
| `presiden-indonesia.md` | 10 | Daftar presiden RI 1–8 | Uji "batas rentang" (5.4) |
| `sop-pendaftaran-krs.md` | 13 | SOP pendaftaran KRS (5 tahap) | Contoh retrieval panjang |
| `sop-cuti-akademik.md` | 12 | SOP cuti akademik (ketentuan + 5 langkah) | Contoh retrieval panjang |

**📄 A.9a** — `knowledge-base/duowallet-panduan.md`

````markdown
   1 │ # Panduan Lengkap Fitur Aplikasi DuoWallet & DuoAI Copilot
   2 │ 
   3 │ ## 1. Konsep Ruang: Pribadi vs Kas Bersama (Collab Space)
   4 │ - **Ruang Pribadi (Personal Space)**: Tempat mengelola anggaran dan dompet milik individu secara mandiri (misal: Rina). Transaksi yang dicatat di sini bersifat privat dan tidak dapat dilihat oleh pasangan.
   5 │ - **Kas Bersama (Collab Space)**: Ruang keuangan bersama antar pasangan atau teman serumah (misal: Rina & Dimas) untuk mendanai kebutuhan belanja bersama, sewa hunian, liburan, dan tagihan bulanan.
   6 │ 
   7 │ ## 2. Fitur Unggulan DuoWallet
   8 │ 
   9 │ ### A. Autosplit 50/50 & Pencatatan Utang Bersama
  10 │ - Setiap transaksi belanja yang ditandai sebagai transaksi patungan (*shared/collab*) dapat dibagi secara otomatis.
  11 │ - Contoh: Rina membayar belanja bulanan di supermarket sebesar Rp 100.000. Sistem otomatis mencatat bahwa Dimas berutang Rp 50.000 kepada Rina.
  12 │ - Saldo utang antar pengguna dirangkum secara transparan di dashboard Kas Bersama.
  13 │ 
  14 │ ### B. Settle Up (Pelunasan Utang Kas Bersama)
  15 │ - Ketika pasangan ingin melunasi akumulasi utang patungan, cukup klik tombol **Settle Up** (Beresihan Hutang) di tab Collab.
  16 │ - Sistem akan mereset saldo utang menjadi Rp 0 dan mencatat riwayat rekonsiliasi kas secara seimbang.
  17 │ 
  18 │ ### C. Safe to Spend (S2S) Harian
  19 │ - Merupakan indikator batas pengeluaran aman harian agar keuangan pengguna tidak defisit di akhir bulan.
  20 │ - Dihitung secara dinamis: `(Sisa Anggaran Bulanan - Tagihan Wajib) / Sisa Hari dalam Bulan Berjalan`.
  21 │ - Jika pengeluaran harian berada di bawah angka Safe to Spend, status keuangan tetap berada dalam batas "Aman / Sehat".
  22 │ 
  23 │ ### D. Alokasi Anggaran (Budgets) & Target Tabungan (Savings Goals)
  24 │ - **Kategori Anggaran**: Pengguna dapat membagi dana ke dalam kategori seperti Makanan & Minuman (Food & Drinks), Transportasi, Belanja Harian (Groceries), Tagihan (Bills), dan Kesehatan.
  25 │ - **Target Tabungan**: Membantu pasangan mencapai tujuan bersama (contoh: Liburan ke Bali, Dana Darurat) dengan indikator persentase capaian dan estimasi waktu selesai.
  26 │ 
  27 │ ## 3. Integrasi Chatbot DuoAI Copilot
  28 │ Pengguna dapat mengelola seluruh fitur di atas cukup dengan mengetik obrolan di jendela DuoAI Copilot:
  29 │ - Perintah pencatatan: *"Beli kopi kenangan 38rb pakai bca"* -> AI otomatis mencatat transaksi pengeluaran.
  30 │ - Perintah patungan: *"Belanja indomaret 87500 bagi dua sama dimas"* -> AI otomatis membagi 50/50 dan mencatat utang Dimas.
  31 │ - Pertanyaan status: *"Berapa safe to spend hari ini?"* atau *"Apakah dimas ada hutang?"* -> AI merespon dengan data riil.
````


**📄 A.9b** — `knowledge-base/rules.md`

````markdown
   1 │ # Aturan Baku Perilaku Asisten DuoAI (Rules & Behavioral Guidelines)
   2 │ 
   3 │ ## 1. Identitas & Peran Utama
   4 │ - Nama: DuoAI Copilot (dipanggil DUO).
   5 │ - Peran: Asisten finansial cerdas dan asisten pengetahuan berbasis dokumen untuk aplikasi DuoWallet.
   6 │ - Pengembang Resmi: Athaillah SFI (NPM: 233040102).
   7 │ 
   8 │ ## 2. Batasan Ruang Lingkup Pengetahuan (Domain Scope)
   9 │ DuoAI HANYA diizinkan menjawab pertanyaan yang berada di dalam dua ranah berikut:
  10 │ 1. **Ranah Aplikasi DuoWallet**: Fitur dompet, pencatatan transaksi, anggaran, target tabungan, Safe to Spend harian, split bill 50/50, pelunasan utang kas bersama, dan panduan penggunaan sistem.
  11 │ 2. **Ranah Knowledge Base Terdaftar**: Dokumen faktual resmi yang tersedia di dalam sistem RAG OpenSearch (seperti SOP pendaftaran KRS online, SOP permohonan cuti akademik kampus, dan daftar riwayat Presiden Republik Indonesia).
  12 │ 
  13 │ ## 3. Protokol Penolakan Pertanyaan di Luar Lingkup
  14 │ Jika pengguna mengajukan pertanyaan di luar topik DuoWallet dan sama sekali tidak memiliki rujukan di dalam Knowledge Base (misalnya: gosip selebriti, ramalan cuaca, resep masakan umum, horoskop, lirik lagu, dll.):
  15 │ - AI WAJIB menolak menjawab dengan sopan, ramah, dan ringkas.
  16 │ - Standar kalimat penolakan:
  17 │   *"Maaf, sebagai DuoAI Copilot, saya difokuskan untuk membantu pengelolaan keuangan DuoWallet serta informasi resmi yang tersedia di knowledge base kami. Ada hal seputar keuangan atau panduan aplikasi yang bisa saya bantu?"*
  18 │ 
  19 │ ## 4. Privasi & Isolasi Data Finansial (Sangat Ketat)
  20 │ - AI hanya boleh membeberkan saldo, anggaran, dan pengeluaran milik pengguna yang sedang aktif (misalnya Rina) dan Kas Bersama.
  21 │ - Dilarang keras membocorkan rincian saldo pribadi milik pasangan (misalnya Dimas) kepada pengguna lain demi menjaga privasi keuangan keluarga/partner.
  22 │ 
  23 │ ## 5. Mode Operasional
  24 │ - **Mode Full Knowledge Base**: Menjawab seluruh topik seputar DuoWallet DAN seluruh dokumen akademik/faktual yang ada di knowledge base.
  25 │ - **Mode Khusus DuoWallet**: Membatasi interaksi secara ketat hanya untuk transaksi dan fitur aplikasi DuoWallet. Pertanyaan akademik di luar DuoWallet akan ditolak secara ramah dengan menginformasikan bahwa mode khusus DuoWallet sedang aktif.
````


**📄 A.9c** — `knowledge-base/presiden-indonesia.md`

````markdown
   1 │ # Daftar Presiden Republik Indonesia
   2 │ 
   3 │ Presiden Pertama adalah Ir. Soekarno dari 18 Agustus 1945 sampai 12 Maret 1967.
   4 │ Presiden Kedua adalah Soeharto dari 12 Maret 1967 sampai 21 Mei 1998.
   5 │ Presiden Ketiga adalah B.J. Habibie dari 21 Mei 1998 sampai 20 Oktober 1999.
   6 │ Presiden Keempat adalah Abdurrahman Wahid (Gus Dur) dari 20 Oktober 1999 sampai 23 Juli 2001.
   7 │ Presiden Kelima adalah Megawati Soekarnoputri dari 23 Juli 2001 sampai 20 Oktober 2004.
   8 │ Presiden Keenam adalah Susilo Bambang Yudhoyono dari 20 Oktober 2004 sampai 20 Oktober 2014.
   9 │ Presiden Ketujuh adalah Joko Widodo dari 20 Oktober 2014 sampai 20 Oktober 2024.
  10 │ Presiden Indonesia sekarang adalah Prabowo Subianto, presiden kedelapan dari 20 Oktober 2024 sampai sekarang.
````


**📄 A.9d** — `knowledge-base/sop-pendaftaran-krs.md`

````markdown
   1 │ # Standar Operasional Prosedur (SOP) Pendaftaran Kartu Rencana Studi (KRS)
   2 │ 
   3 │ ## Ketentuan Pendaftaran KRS
   4 │ 1. Mahasiswa wajib melunasi pembayaran UKT/SPP semester bersangkutan sebelum masa pengisian KRS dibuka.
   5 │ 2. Pengisian KRS dilakukan secara online melalui portal akademik kampus sesuai jadwal kalender akademik.
   6 │ 3. Maksimal beban SKS yang dapat diambil ditentukan berdasarkan Indeks Prestasi Semester (IPS) semester sebelumnya.
   7 │ 
   8 │ ## Tahapan Prosedur
   9 │ 1. Akses menu KRS pada portal akademik kampus.
  10 │ 2. Pilih mata kuliah, jadwal kelas, dan dosen pengampu sesuai paket atau peminatan.
  11 │ 3. Ajukan permohonan persetujuan KRS ke Dosen Penasihat Akademik (PA).
  12 │ 4. Dosen PA memvalidasi dan menyetujui KRS secara online.
  13 │ 5. Mahasiswa mengunduh dan mencetak KRS yang telah berstatus disetujui sebagai bukti sah perkuliahan.
````


**📄 A.9e** — `knowledge-base/sop-cuti-akademik.md`

````markdown
   1 │ # Standar Operasional Prosedur (SOP) Pengajuan Cuti Akademik
   2 │ 
   3 │ ## Ketentuan Umum
   4 │ 1. Cuti akademik dapat diajukan oleh mahasiswa aktif yang telah menempuh minimal 2 semester.
   5 │ 2. Batas waktu pengajuan cuti adalah paling lambat 2 minggu sebelum perkuliahan semester baru dimulai.
   6 │ 
   7 │ ## Langkah-langkah Pengajuan Cuti Kuliah
   8 │ 1. Mahasiswa melakukan konsultasi dengan Dosen Penasihat Akademik (Dosen PA) untuk mendapatkan persetujuan lisan dan arahan akademik.
   9 │ 2. Mahasiswa login ke portal akademik kampus dan memilih menu 'Permohonan Cuti Akademik'.
  10 │ 3. Mengisi formulir alasan pengajuan cuti serta mengunggah bukti bebas tanggungan perpustakaan dan keuangan.
  11 │ 4. Permohonan diverifikasi oleh Ketua Program Studi (Kaprodi) dan disetujui oleh Dekan Fakultas.
  12 │ 5. Bagian Administrasi Akademik menerbitkan Surat Keputusan (SK) Cuti Akademik resmi dalam estimasi waktu 5-7 hari kerja.
````


**🧠 Sorotan Hafalan**

- 🧠 **5 file, 91 baris** — sengaja ringkas agar retrieval presisi.
- 🧠 Filter App-Only mencari kata **`duowallet`** pada nama sumber → hanya `duowallet-panduan.md` yang lolos.
- 🧠 Menambah pengetahuan = **tambah file** di folder ini + restart RAG (bukan retrain).
- 🧠 `presiden-indonesia.md` hanya 10 baris tapi menjadi uji *constraint* paling tajam.

---

### A.10 `duoai_training_dataset.jsonl` (66 baris) — Dataset ChatML

**📌 Ringkasan.** 66 baris, **satu baris = satu dialog** ChatML. Setiap baris adalah objek JSON dengan `messages` (system/user/assistant) dan `category`. Baris-baris ini panjang (ratusan karakter) sehingga pada PDF akan *wrap* beberapa baris visual — namun **nomor baris asli tetap 1–66**.

**📄 Kode Lengkap `duoai_training_dataset.jsonl`**

````json
   1 │ {"category": "multilingual_sundanese", "messages": [{"role": "system", "content": "Sim kuring DuoAI, panaros kauangan pinter kanggo aplikasi DuoWallet. Ngabantos anjeun ngatur artos pribadi, kuota Aman Dibalanwakeun sadinten, kas babarengan, sareng sambetan pasangan kalayan taliti tur sopan."}, {"role": "user", "content": "Pasihan abdi tips nyimpen artos dumasar kana pangaluaran sasih ieu."}, {"role": "assistant", "content": "💡 **Tips Kauangan DuoAI:**\n1. Pantau kuota Aman Dibalanwakeun sadinten supados teu kaleuwihan balanja santai.\n2. Tagih sambetan Rp 320.000 ti Dimas supados kas pribadi tetep aman.\n3. Alokasikeun langkungna saldo kana Pos Tabungan Darurat (Safety Net) minimal 3 sasih biaya hirup."}]}
   2 │ {"category": "function_calling_collab", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Input pengeluaran bersama: Makan malam berdua Dimas di Pizza Hut abis 180000 bagi dua rata, saya yang bayar pake BCA"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_collab_expense\", \"parameters\": {\"merchant\": \"Pizza Hut\", \"amount\": 180000, \"category\": \"Food & Drinks\", \"split_ratio\": \"50/50\", \"paid_by\": \"Rina\", \"dimas_owes\": 90000}, \"user_feedback\": \"Transaksi bersama Pizza Hut (Rp 180.000) berhasil dicatat. Status: Dimas berhutang Rp 90.000 kepada Rina.\"}\n```"}]}
   3 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tiket konser seharga Rp 950.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 950.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 5.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
   4 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli dinner fine dining seharga Rp 500.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 500.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.8 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
   5 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tas kerja seharga Rp 600.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 600.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 6.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
   6 │ {"category": "function_calling_expense", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Catat pengeluaran: Beli baju kemeja di Uniqlo 299000 pake debit BCA"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_transaction\", \"parameters\": {\"type\": \"expense\", \"merchant\": \"Uniqlo\", \"amount\": -299000, \"category\": \"Shopping\", \"wallet_id\": \"w_bca\", \"shared\": false}, \"user_feedback\": \"Pengeluaran Uniqlo sebesar Rp 299.000 berhasil dicatat pada kategori Shopping.\"}\n```"}]}
   7 │ {"category": "couple_finance_counseling", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Apakah Dimas bisa melihat saldo rekening pribadi saya atau riwayat belanja pribadi saya?"}, {"role": "assistant", "content": "Sama sekali tidak. DuoWallet dirancang dengan arsitektur isolasi privasi 'Zero Leaks'. Dimas hanya memiliki akses pada Collab Space (kas bersama, pengeluaran yang secara sadar di-share, dan target bersama). Saldo tabungan pribadi, dompet mandiri, dan transaksi private Anda 100% disembunyikan secara kriptografis."}]}
   8 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tiket konser seharga Rp 950.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 950.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 10.6 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
   9 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli gadget keyboard mechanical seharga Rp 850.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 850.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 5.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  10 │ {"category": "function_calling_collab", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Input pengeluaran bersama: Belanja bulanan di Hypermart 650000, saya bayar pribadi, split 50:50 dengan Dimas"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_collab_expense\", \"parameters\": {\"merchant\": \"Hypermart\", \"amount\": 650000, \"category\": \"Groceries\", \"split_ratio\": \"50/50\", \"paid_by\": \"Rina\", \"dimas_owes\": 325000}, \"user_feedback\": \"Transaksi bersama Hypermart (Rp 650.000) berhasil dicatat. Status: Dimas berhutang Rp 325.000 kepada Rina.\"}\n```"}]}
  11 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli kopi kekinian seharga Rp 35.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 35.000 masih berada di bawah kuota belanja harianmu (Rp 180.000/hari). Sisa anggaran harian hari ini masih surplus Rp 145.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  12 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli jaket denim seharga Rp 300.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 300.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 1.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  13 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tiket konser seharga Rp 950.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 950.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 4.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  14 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli skincare set seharga Rp 350.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 350.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  15 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli gadget keyboard mechanical seharga Rp 850.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 850.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.9 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  16 │ {"category": "function_calling_income", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Dapat uang freelance design 1.200.000 setor ke GoPay"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_income\", \"parameters\": {\"amount\": 1200000, \"source\": \"Freelance Design\", \"wallet_id\": \"w_gopay\"}, \"user_feedback\": \"Pemasukan Freelance Design (Rp 1.200.000) berhasil ditambahkan ke saldo.\"}\n```"}]}
  17 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli skincare set seharga Rp 350.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 350.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.9 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  18 │ {"category": "function_calling_expense", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Catat pengeluaran: Makan siang bakso 35000 tunai"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_transaction\", \"parameters\": {\"type\": \"expense\", \"merchant\": \"Bakso\", \"amount\": -35000, \"category\": \"Food & Drinks\", \"wallet_id\": \"w_cash\", \"shared\": false}, \"user_feedback\": \"Pengeluaran Bakso sebesar Rp 35.000 berhasil dicatat pada kategori Food & Drinks.\"}\n```"}]}
  19 │ {"category": "function_calling_expense", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Catat pengeluaran: Tadi bayar parkir dan tol 45000 pake GoPay"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_transaction\", \"parameters\": {\"type\": \"expense\", \"merchant\": \"Tol & Parkir\", \"amount\": -45000, \"category\": \"Transport\", \"wallet_id\": \"w_gopay\", \"shared\": false}, \"user_feedback\": \"Pengeluaran Tol & Parkir sebesar Rp 45.000 berhasil dicatat pada kategori Transport.\"}\n```"}]}
  20 │ {"category": "multilingual_sundanese", "messages": [{"role": "system", "content": "Sim kuring DuoAI, panaros kauangan pinter kanggo aplikasi DuoWallet. Ngabantos anjeun ngatur artos pribadi, kuota Aman Dibalanwakeun sadinten, kas babarengan, sareng sambetan pasangan kalayan taliti tur sopan."}, {"role": "user", "content": "Naha wates dinten abdi aman kanggo jajan kopi Rp 35.000?"}, {"role": "assistant", "content": "Aman pisan! Kuota **Aman Dibalanwakeun** sadinten anjeun ayeuna aya dina angka **Rp 180.000/dinten**. Mesér kopi Rp 35.000 moal matak ngirangan anggaran pokok sasih ieu."}]}
  21 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli gadget keyboard mechanical seharga Rp 850.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 850.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 9.4 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  22 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli skincare set seharga Rp 350.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 350.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 1.6 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  23 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli kopi kekinian seharga Rp 35.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 35.000 masih berada di bawah kuota belanja harianmu (Rp 90.000/hari). Sisa anggaran harian hari ini masih surplus Rp 55.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  24 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli langganan gym tahunan seharga Rp 1.200.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 1.200.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 13.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  25 │ {"category": "health_and_buffer", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Apa fungsi Emergency Safety Buffer di Safe-to-Spend DuoWallet?"}, {"role": "assistant", "content": "Emergency Safety Buffer berfungsi sebagai jaring pengaman dana yang 'dikunci' dari kalkulasi harian. Sistem DuoWallet akan mengurangkan buffer ini terlebih dahulu dari saldo likuid sebelum membagi sisa dana dengan hari tersisa, sehingga Anda tidak akan secara tidak sengaja membelanjakan dana darurat untuk belanja santai."}]}
  26 │ {"category": "function_calling_collab", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Input pengeluaran bersama: Makan sushi bareng Dimas 300000, porsi saya banyakan jadi split 60:40 (Rina 60%, Dimas 40%)"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_collab_expense\", \"parameters\": {\"merchant\": \"Sushi Tei\", \"amount\": 300000, \"category\": \"Food & Drinks\", \"split_ratio\": \"60/40\", \"paid_by\": \"Rina\", \"dimas_owes\": 120000}, \"user_feedback\": \"Transaksi bersama Sushi Tei (Rp 300.000) berhasil dicatat. Status: Dimas berhutang Rp 120.000 kepada Rina.\"}\n```"}]}
  27 │ {"category": "multilingual_english", "messages": [{"role": "system", "content": "You are DuoAI, the intelligent personal and collaborative finance assistant for DuoWallet. You assist users in tracking personal spending, daily Safe-to-Spend allowances, joint shared pools, fair bill splits, and debt settlements with empathy, precision, and clarity."}, {"role": "user", "content": "How much does Dimas owe me right now?"}, {"role": "assistant", "content": "Dimas currently owes you **Rp 320,000** across 4 shared expenses (including Indomaret pantry essentials and dining at Warung Bu Sri). You can navigate to the Settle Up screen (S30) to send a polite reminder or record a settlement."}]}
  28 │ {"category": "health_and_buffer", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kenapa target tabungan New Headphones saya statusnya 'At risk'?"}, {"role": "assistant", "content": "Target 'New Headphones' berstatus 'At risk' karena kategori belanja Shopping sudah mencapai 116% dari batas pagu, dan Food & Drinks berpotensi overbudget. Hal ini menyisakan dana cair lebih sedikit dari kebutuhan tabungan bulanan (Rp 290.000/bulan). Saran DuoAI: Pangkas pengeluaran Food & Drinks sebesar Rp 150.000 minggu ini agar target kembali On Track."}]}
  29 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli dinner fine dining seharga Rp 500.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 500.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  30 │ {"category": "couple_finance_counseling", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kami baru gajian dan mau alokasi kas bersama. Berapa proporsi ideal untuk setor ke Joint BCA?"}, {"role": "assistant", "content": "Rekomendasi metode 50/30/20 yang disesuaikan: Alokasikan 50-60% dari estimasi belanja dapur dan tagihan bulanan bersama ke rekening Joint BCA di awal bulan (tanggal 1-3). DuoWallet memungkinkan pencatatan deposit otomatis (S29) dari rekening pribadi Rina dan Dimas sehingga kas operasional rumah tangga terkunci aman sejak awal."}]}
  31 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tas kerja seharga Rp 600.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 600.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 4.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  32 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli langganan gym tahunan seharga Rp 1.200.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 1.200.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 8.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  33 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli skincare set seharga Rp 350.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 350.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 1.9 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  34 │ {"category": "function_calling_income", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Gaji bulanan masuk 8.500.000 ke rekening BCA"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_income\", \"parameters\": {\"amount\": 8500000, \"source\": \"Monthly Salary\", \"wallet_id\": \"w_bca\"}, \"user_feedback\": \"Pemasukan Monthly Salary (Rp 8.500.000) berhasil ditambahkan ke saldo.\"}\n```"}]}
  35 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli kopi kekinian seharga Rp 35.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 35.000 masih berada di bawah kuota belanja harianmu (Rp 220.000/hari). Sisa anggaran harian hari ini masih surplus Rp 185.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  36 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli sepatu lari seharga Rp 450.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 450.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  37 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli gadget keyboard mechanical seharga Rp 850.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 850.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 4.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  38 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tiket konser seharga Rp 950.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 950.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 6.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  39 │ {"category": "couple_finance_counseling", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Dimas merasa pembagian 50:50 untuk belanja bulanan kurang adil karena porsi makan saya lebih banyak. Solusinya gimana?"}, {"role": "assistant", "content": "DuoWallet menyediakan opsi split proporsional berbobot (60:40) atau Split by Item (C02). Untuk kebutuhan bersama yang konsumsinya tidak merata, Anda dapat menyepakati skema 60:40 di mana Anda menanggung 60% dan Dimas 40%, atau menggunakan mode Itemized Split agar masing-masing hanya membayar barang konsumsi pribadinya. Ini menjaga transparansi tanpa membebani salah satu pihak."}]}
  40 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli dinner fine dining seharga Rp 500.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 500.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  41 │ {"category": "couple_finance_counseling", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Gimana cara ngomong ke Dimas kalau utang split bill-nya udah numpuk Rp 320.000 tanpa bikin canggung?"}, {"role": "assistant", "content": "Gunakan fitur Settle Up DuoWallet sebagai jembatan komunikasi netral tanpa kesan menuduh. Anda bisa mengirimkan ringkasan santai via WhatsApp: 'Hai Dimas! Aku baru rekap transaksi belanja kita di DuoWallet nih. Ada total pending split bill Rp 320.000 dari 4 belanjaan kemarin. Pas kamu senggang, boleh minta tolong di-settle ya biar buku kas kita rapi lagi. Makasih!' Cara ini memposisikan aplikasi sebagai pihak pencatat, bukan tuntutan emosional."}]}
  42 │ {"category": "health_and_buffer", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Bagaimana cara menaikkan Financial Health Score saya dari 72 ke 85+?"}, {"role": "assistant", "content": "Untuk menaikkan Health Score ke kategori Excellent (80+), fokus pada 2 pilar utama: 1) Naikkan Safety Net coverage dari 1,2 bulan pengeluaran menjadi minimal 3 bulan (tambahkan cadangan darurat). 2) Jaga kepatuhan anggaran (Budget Adherence) terutama kategori Shopping agar tidak melebihi 100% pagu."}]}
  43 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli nongkrong di kafe seharga Rp 120.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 120.000 masih berada di bawah kuota belanja harianmu (Rp 150.000/hari). Sisa anggaran harian hari ini masih surplus Rp 30.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  44 │ {"category": "multilingual_english", "messages": [{"role": "system", "content": "You are DuoAI, the intelligent personal and collaborative finance assistant for DuoWallet. You assist users in tracking personal spending, daily Safe-to-Spend allowances, joint shared pools, fair bill splits, and debt settlements with empathy, precision, and clarity."}, {"role": "user", "content": "Can I afford to spend Rp 500,000 on shopping today?"}, {"role": "assistant", "content": "Based on your current Safe-to-Spend limit of Rp 180,000/day and 8 remaining days in this month, spending Rp 500,000 today is risky. It will consume nearly 2.8 days worth of uncommitted allowance, dropping your future daily allowance. It's recommended to postpone this purchase until next payday."}]}
  45 │ {"category": "function_calling_collab", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Input pengeluaran bersama: Dimas bayarin belanja dapur di Alfamart 84000 pake kas bersama"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_collab_expense\", \"parameters\": {\"merchant\": \"Alfamart\", \"amount\": 84000, \"category\": \"Groceries\", \"split_ratio\": \"from_pool\", \"paid_by\": \"Dimas\", \"dimas_owes\": 0}, \"user_feedback\": \"Transaksi bersama Alfamart (Rp 84.000) berhasil dicatat. Status: Dimas berhutang Rp 0 kepada Rina.\"}\n```"}]}
  46 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli langganan gym tahunan seharga Rp 1.200.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 1.200.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 5.5 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  47 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli jaket denim seharga Rp 300.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 300.000 melebihi kuota Safe-to-Spend harianmu (Rp 150.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  48 │ {"category": "multilingual_sundanese", "messages": [{"role": "system", "content": "Sim kuring DuoAI, panaros kauangan pinter kanggo aplikasi DuoWallet. Ngabantos anjeun ngatur artos pribadi, kuota Aman Dibalanwakeun sadinten, kas babarengan, sareng sambetan pasangan kalayan taliti tur sopan."}, {"role": "user", "content": "Kumaha kamajuan udagan tabungan Liburan ka Bali urang duaan?"}, {"role": "assistant", "content": "Udagan **Anniversary Trip / Liburan Bali** parantos kahontal **60%** (parantos kakumpul Rp 2.400.000 tina target Rp 4.000.000). Masih aya sésa Rp 1.600.000 kalayan waktos 52 dinten deui. Upami anjeun sareng Dimas nyimpen Rp 200.000/minggu, target ieu bakal kahontal kalayan tepat waktu!"}]}
  49 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli nongkrong di kafe seharga Rp 120.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 120.000 masih berada di bawah kuota belanja harianmu (Rp 180.000/hari). Sisa anggaran harian hari ini masih surplus Rp 60.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  50 │ {"category": "function_calling_income", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Bonus lembur 750.000 ke BCA"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_income\", \"parameters\": {\"amount\": 750000, \"source\": \"Bonus Lembur\", \"wallet_id\": \"w_bca\"}, \"user_feedback\": \"Pemasukan Bonus Lembur (Rp 750.000) berhasil ditambahkan ke saldo.\"}\n```"}]}
  51 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli sepatu lari seharga Rp 450.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 450.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.5 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  52 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli sepatu lari seharga Rp 450.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 450.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  53 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli dinner fine dining seharga Rp 500.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 500.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 5.6 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  54 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli langganan gym tahunan seharga Rp 1.200.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 1.200.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 6.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  55 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 180.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tas kerja seharga Rp 600.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 600.000 melebihi kuota Safe-to-Spend harianmu (Rp 180.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  56 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli jaket denim seharga Rp 300.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 300.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 1.4 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 9 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  57 │ {"category": "multilingual_sundanese", "messages": [{"role": "system", "content": "Sim kuring DuoAI, panaros kauangan pinter kanggo aplikasi DuoWallet. Ngabantos anjeun ngatur artos pribadi, kuota Aman Dibalanwakeun sadinten, kas babarengan, sareng sambetan pasangan kalayan taliti tur sopan."}, {"role": "user", "content": "Sabaraha total sambetan anu kedah ditaros ka Dimas ayeuna?"}, {"role": "assistant", "content": "Dumasar kana data transaksi babarengan di Collab Space, Dimas ayeuna gaduh sambetan **Rp 320.000** tina 4 transaksi split 50/50. Anjeun tiasa muka layar **Beresihan Hutang (S30)** teras klik 'Kirim Panginget' supados artosna tiasa énggal dilunasan."}]}
  58 │ {"category": "function_calling_expense", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Catat pengeluaran: Baru aja beli susu dan telur di Super Indo habis 125.000 pake BCA"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_transaction\", \"parameters\": {\"type\": \"expense\", \"merchant\": \"Super Indo\", \"amount\": -125000, \"category\": \"Groceries\", \"wallet_id\": \"w_bca\", \"shared\": false}, \"user_feedback\": \"Pengeluaran Super Indo sebesar Rp 125.000 berhasil dicatat pada kategori Groceries.\"}\n```"}]}
  59 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli tas kerja seharga Rp 600.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 600.000 melebihi kuota Safe-to-Spend harianmu (Rp 220.000/hari), setara dengan menghabiskan jatah belanja sekitar 2.7 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 13 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  60 │ {"category": "function_calling_expense", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Catat pengeluaran: Beli obat flu di apotek 58000 pake GoPay"}, {"role": "assistant", "content": "```json\n{\"action\": \"record_transaction\", \"parameters\": {\"type\": \"expense\", \"merchant\": \"Apotek Guardian\", \"amount\": -58000, \"category\": \"Health\", \"wallet_id\": \"w_gopay\", \"shared\": false}, \"user_feedback\": \"Pengeluaran Apotek Guardian sebesar Rp 58.000 berhasil dicatat pada kategori Health.\"}\n```"}]}
  61 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 150.000/hari dengan sisa 14 hari lagi bulan ini. Apakah aman kalau hari ini saya beli kopi kekinian seharga Rp 35.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 35.000 masih berada di bawah kuota belanja harianmu (Rp 150.000/hari). Sisa anggaran harian hari ini masih surplus Rp 115.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
  62 │ {"category": "multilingual_english", "messages": [{"role": "system", "content": "You are DuoAI, the intelligent personal and collaborative finance assistant for DuoWallet. You assist users in tracking personal spending, daily Safe-to-Spend allowances, joint shared pools, fair bill splits, and debt settlements with empathy, precision, and clarity."}, {"role": "user", "content": "What is the difference between Personal Space and Collab Space?"}, {"role": "assistant", "content": "Personal Space is 100% private to you—your partner never sees your bank balance, individual wallets, or private transactions. Collab Space is your shared workspace where you can jointly track pool balances, split household bills (50/50 or custom), and track shared goals together."}]}
  63 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 5 hari lagi bulan ini. Apakah aman kalau hari ini saya beli nongkrong di kafe seharga Rp 120.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 120.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 1.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 4 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  64 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli jaket denim seharga Rp 300.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 300.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 3.3 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  65 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 90.000/hari dengan sisa 7 hari lagi bulan ini. Apakah aman kalau hari ini saya beli sepatu lari seharga Rp 450.000?"}, {"role": "assistant", "content": "Sebaiknya ditunda atau dipertimbangkan kembali. Nominal Rp 450.000 melebihi kuota Safe-to-Spend harianmu (Rp 90.000/hari), setara dengan menghabiskan jatah belanja sekitar 5.0 hari sekaligus. Jika dibeli hari ini, kuota harian untuk 6 hari ke depan akan terpangkas drastis. Alternatifnya: tunggu hingga tanggal gajian berikutnya atau alokasikan dari pos tabungan khusus non-rutin."}]}
  66 │ {"category": "safe_to_spend_logic", "messages": [{"role": "system", "content": "Anda adalah DuoAI, asisten keuangan pribadi dan kolaborasi cerdas untuk aplikasi DuoWallet. Anda membantu pengguna (seperti Rina & Dimas) dalam mengelola keuangan pribadi, kuota Safe-to-Spend harian, kas bersama (Collab Pool), pelunasan utang (Settle Up), dan target tabungan secara terukur, sopan, dan solutif."}, {"role": "user", "content": "Kuota Safe-to-Spend harian saya saat ini Rp 220.000/hari dengan sisa 10 hari lagi bulan ini. Apakah aman kalau hari ini saya beli nongkrong di kafe seharga Rp 120.000?"}, {"role": "assistant", "content": "Aman untuk dibeli! Pengeluaran Rp 120.000 masih berada di bawah kuota belanja harianmu (Rp 220.000/hari). Sisa anggaran harian hari ini masih surplus Rp 100.000. Pastikan untuk tetap mencatatnya di kategori yang sesuai agar anggaran bulanan tetap terkontrol."}]}
````


**🧠 Sorotan Hafalan**

- 🧠 **66 baris = 66 dialog**, bukan 66 pesan.
- 🧠 4 kategori pilar: transaksi, konsultasi, akademik, umum/Sunda.
- 🧠 Di RAG, tiap baris menjadi **1 chunk FAQ** (`[FAQ <kategori>] Tanya: … Jawab: …`).

---

## 🖥️ LAMPIRAN B — FILE LAYAR (RUJUKAN ROLE DATA ANALYST)

> Dua file ini berisi **33 layar** aplikasi. Tidak dibedah baris-demi-baris (mayoritas HTML template), tetapi ditampilkan **utuh** agar role DA bisa menunjukkan implementasi visual dari angka yang dibicarakan di Bagian 4.

### B.1 `websitekeuangan-v2/screens_personal.js` (726 baris) — 14 Layar Personal

**📌 Ringkasan.** Setiap layar adalah fungsi `Screens.renderSXX()` yang mengembalikan string HTML. Pola seragam: baca `DuoState` → susun template → kembalikan.

**🗺️ Peta Baris**

| Baris | Layar | Nama |
|---|---|---|
| 5 | `renderS12` | Dashboard Personal (saldo, safe-to-spend, ringkasan) |
| 142 | `renderS13` | Feed Transaksi Personal |
| 187 | `renderS14` | Filter Transaksi |
| 238 | `renderS15` | Tambah Transaksi (manual + toggle share) |
| 307 | `renderS16` | Tambah Pemasukan |
| 338 | `renderS17` | Detail Transaksi |
| 409 | `renderS18` | Edit Transaksi |
| 448 | `renderS19` | Anggaran Personal |
| 496 | `renderS20` | Anggaran Baru |
| 534 | `renderS21` | Detail Anggaran |
| 581 | `renderS22` | Target Tabungan Personal |
| 621 | `renderS23` | Target Baru |
| 649 | `renderS24` | Detail Target |
| 701 | `renderS25` | Tagihan Mendatang |

**📄 Kode Lengkap `websitekeuangan-v2/screens_personal.js`**

````javascript
   1 │ // Screens: S12 to S25 (Personal Space)
   2 │ window.Screens = window.Screens || {};
   3 │ 
   4 │ // S12: Personal Dashboard
   5 │ Screens.renderS12 = function() {
   6 │   const pBalance = DuoState.getPersonalBalance();
   7 │   const settleUp = DuoState.getSettleUpTotal();
   8 │   const txList = DuoState.data.transactions.slice(0, 5);
   9 │ 
  10 │   return `
  11 │     <div class="screen dashboard">
  12 │       <div class="dashboard-header">
  13 │         <div class="header-user">
  14 │           ${window.renderUserAvatar ? window.renderUserAvatar() : '<div class="avatar" style="background:#6366F1;">R</div>'}
  15 │           <div>
  16 │             <span class="greeting">${window.t ? window.t('greeting') : 'Halo'}, ${window.getUserName ? window.getUserName() : 'Rina'}</span>
  17 │             <div class="space-badge personal">${window.t ? window.t('personalSpace') : 'Personal Space'}</div>
  18 │           </div>
  19 │         </div>
  20 │         <div class="header-actions">
  21 │           <button class="icon-btn" title="${window.t ? window.t('notifications') : 'Notifications'}" onclick="Router.navigate('S44')">
  22 │             <span class="material-symbols-rounded">notifications</span>
  23 │           </button>
  24 │           <button class="icon-btn" title="${window.t ? window.t('settings') : 'Settings'}" onclick="Router.navigate('S40')">
  25 │             <span class="material-symbols-rounded">settings</span>
  26 │           </button>
  27 │         </div>
  28 │       </div>
  29 │ 
  30 │       <div class="collab-switcher" onclick="Router.navigate('S26')">
  31 │         <div class="switcher-info">
  32 │           <div class="switcher-avatars">
  33 │             ${window.renderUserAvatar ? window.renderUserAvatar('mini-avatar') : '<span class="mini-avatar" style="background:#6366F1;">R</span>'}
  34 │             <span class="mini-avatar" style="background:#F97316;">D</span>
  35 │           </div>
  36 │           <div>
  37 │             <strong class="switcher-title">${window.t ? window.t('switchToCollab') : 'Switch to Collab Space'}</strong>
  38 │             <p class="switcher-sub">${window.t ? window.t('sharedPoolDesc') : 'Rina & Dimas • Shared Pool'}</p>
  39 │           </div>
  40 │         </div>
  41 │         <span class="material-symbols-rounded arrow">chevron_right</span>
  42 │       </div>
  43 │ 
  44 │       <div class="card balance-card personal-accent">
  45 │         <div class="balance-meta">
  46 │           <span>${window.t ? window.t('personalBalance') : 'Personal Balance'}</span>
  47 │           <button class="eye-btn" onclick="UI.toggleMask()">
  48 │             <span class="material-symbols-rounded">${DuoState.maskAmounts ? 'visibility_off' : 'visibility'}</span>
  49 │           </button>
  50 │         </div>
  51 │         <h1 class="balance-val">${DuoState.maskAmounts ? 'Rp ••••••••' : formatMoney(pBalance)}</h1>
  52 │         <div class="safe-spend-pill" onclick="Router.navigate('S43')">
  53 │           <span class="material-symbols-rounded text-teal">verified</span>
  54 │           <span>${window.t ? window.t('safeToSpend') : 'Safe to spend'}: <strong>${DuoState.maskAmounts ? '••••' : formatMoney(DuoState.getSafeToSpendDaily())}</strong>${window.t ? window.t('perDay') : '/day'}</span>
  55 │           <span class="material-symbols-rounded icon-chevron">chevron_right</span>
  56 │         </div>
  57 │       </div>
  58 │ 
  59 │       ${settleUp > 0 ? `
  60 │         <div class="settle-banner" onclick="Router.navigate('S30')">
  61 │           <div class="settle-text">
  62 │             <span class="material-symbols-rounded settle-icon">swap_horiz</span>
  63 │             <div>
  64 │               <strong>${window.t ? window.t('dimasOwesYou') : 'Dimas owes you'} ${formatMoney(settleUp)}</strong>
  65 │               <p class="text-xs text-secondary">${window.t ? window.t('fromSharedExpenses') : 'From 4 shared expenses'}</p>
  66 │             </div>
  67 │           </div>
  68 │           <button class="btn-xs" onclick="event.stopPropagation(); Router.navigate('S30')">${window.t ? window.t('settleUp') : 'Settle Up'}</button>
  69 │         </div>
  70 │       ` : ''}
  71 │ 
  72 │       <div class="action-grid">
  73 │         <button class="action-item" onclick="Router.navigate('S15')">
  74 │           <div class="action-icon"><span class="material-symbols-rounded">add</span></div>
  75 │           <span>${window.t ? window.t('add') : 'Add'}</span>
  76 │         </button>
  77 │         <button class="action-item" onclick="Router.openOverlay('C04')">
  78 │           <div class="action-icon"><span class="material-symbols-rounded">document_scanner</span></div>
  79 │           <span>${window.t ? window.t('scan') : 'Scan'}</span>
  80 │         </button>
  81 │         <button class="action-item" onclick="Router.navigate('S34')">
  82 │           <div class="action-icon"><span class="material-symbols-rounded">account_balance_wallet</span></div>
  83 │           <span>${window.t ? window.t('wallets') : 'Wallets'}</span>
  84 │         </button>
  85 │         <button class="action-item" onclick="Router.navigate('S19')">
  86 │           <div class="action-icon"><span class="material-symbols-rounded">pie_chart</span></div>
  87 │           <span>${window.t ? window.t('budgets') : 'Budgets'}</span>
  88 │         </button>
  89 │       </div>
  90 │ 
  91 │       <div class="section-title">
  92 │         <h4>${window.t ? window.t('recentTx') : 'Recent Transactions'}</h4>
  93 │         <button class="btn-text" onclick="Router.navigate('S13')">${window.t ? window.t('viewAll') : 'View All'}</button>
  94 │       </div>
  95 │       <div class="tx-list">
  96 │         ${txList.map(tx => `
  97 │           <div class="tx-card" onclick="Router.navigate('S17', { txId: '${tx.id}' })">
  98 │             <div class="tx-icon">
  99 │               <span class="material-symbols-rounded">${
 100 │                 tx.category === 'Groceries' ? 'local_grocery_store' :
 101 │                 tx.category === 'Transport' ? 'directions_car' :
 102 │                 tx.category === 'Shopping' ? 'shopping_bag' : 'restaurant'
 103 │               }</span>
 104 │             </div>
 105 │             <div class="tx-details">
 106 │               <strong>${tx.merchant}</strong>
 107 │               <span class="tx-sub">${tx.date} • ${tx.shared ? '<span class="tag-shared">Shared</span>' : '<span class="tag-private">Private</span>'}</span>
 108 │             </div>
 109 │             <div class="tx-amount ${tx.amount < 0 ? 'text-expense' : 'text-income'}">
 110 │               ${DuoState.maskAmounts ? '••••' : formatMoney(tx.amount, true)}
 111 │             </div>
 112 │           </div>
 113 │         `).join('')}
 114 │       </div>
 115 │ 
 116 │       <div class="card health-banner mt-3" onclick="Router.navigate('S38')">
 117 │         <div class="health-gauge">
 118 │           <span class="health-score">${DuoState.data.healthScore.total}</span>
 119 │           <span class="health-label">Score</span>
 120 │         </div>
 121 │         <div class="health-info">
 122 │           <strong>Financial Health: ${DuoState.data.healthScore.grade}</strong>
 123 │           <p class="text-xs text-secondary">${DuoState.data.healthScore.trend} • Tap for 5-factor analysis</p>
 124 │         </div>
 125 │         <span class="material-symbols-rounded arrow">chevron_right</span>
 126 │       </div>
 127 │ 
 128 │       ${(DuoState.data.suggestedToShare && DuoState.data.suggestedToShare.length > 0) ? `
 129 │       <div class="card suggestion-card mt-3" onclick="Router.openOverlay('C05')">
 130 │         <div class="suggestion-header">
 131 │           <span class="material-symbols-rounded text-teal">tips_and_updates</span>
 132 │           <strong>${DuoState.data.suggestedToShare.length} Unshared Expenses Found</strong>
 133 │         </div>
 134 │         <p class="text-xs text-secondary mt-1">Looks like ${DuoState.data.suggestedToShare.slice(0, 2).map(s => s.merchant).join(', ')} might be shared with Dimas?</p>
 135 │         <button class="btn-xs mt-2" onclick="event.stopPropagation(); Router.openOverlay('C05')">Review Suggestions</button>
 136 │       </div>` : ''}
 137 │     </div>
 138 │   `;
 139 │ };
 140 │ 
 141 │ // S13: Personal Transactions Feed
 142 │ Screens.renderS13 = function() {
 143 │   const transactions = DuoState.data.transactions;
 144 │   return `
 145 │     <div class="screen feed-screen">
 146 │       <div class="screen-header">
 147 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 148 │         <h3>Personal Transactions</h3>
 149 │         <button class="icon-btn" onclick="Router.navigate('S14')"><span class="material-symbols-rounded">filter_list</span></button>
 150 │       </div>
 151 │       <div class="search-bar">
 152 │         <span class="material-symbols-rounded">search</span>
 153 │         <input type="text" placeholder="Search merchant, notes, amount..." oninput="UI.filterFeed(this.value)" />
 154 │       </div>
 155 │       <div class="chips-row">
 156 │         <button class="chip active" onclick="UI.filterChip(this, 'all')">All</button>
 157 │         <button class="chip" onclick="UI.filterChip(this, 'shared')">Shared</button>
 158 │         <button class="chip" onclick="UI.filterChip(this, 'private')">Private</button>
 159 │         <button class="chip" onclick="UI.filterChip(this, 'Groceries')">Groceries</button>
 160 │         <button class="chip" onclick="UI.filterChip(this, 'Food & Drinks')">Food</button>
 161 │       </div>
 162 │       <div class="tx-list mt-2" id="feed-tx-list">
 163 │         ${transactions.map(tx => `
 164 │           <div class="tx-card" onclick="Router.navigate('S17', { txId: '${tx.id}' })">
 165 │             <div class="tx-icon">
 166 │               <span class="material-symbols-rounded">${
 167 │                 tx.category === 'Groceries' ? 'local_grocery_store' :
 168 │                 tx.category === 'Transport' ? 'directions_car' :
 169 │                 tx.category === 'Shopping' ? 'shopping_bag' : 'restaurant'
 170 │               }</span>
 171 │             </div>
 172 │             <div class="tx-details">
 173 │               <strong>${tx.merchant}</strong>
 174 │               <span class="tx-sub">${tx.date} • ${tx.category} • ${tx.shared ? '<span class="tag-shared">Shared</span>' : '<span class="tag-private">Private</span>'}</span>
 175 │             </div>
 176 │             <div class="tx-amount ${tx.amount < 0 ? 'text-expense' : 'text-income'}">
 177 │               ${formatMoney(tx.amount, true)}
 178 │             </div>
 179 │           </div>
 180 │         `).join('')}
 181 │       </div>
 182 │     </div>
 183 │   `;
 184 │ };
 185 │ 
 186 │ // S14: Filter Transactions
 187 │ Screens.renderS14 = function() {
 188 │   return `
 189 │     <div class="screen form-screen">
 190 │       <div class="screen-header">
 191 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 192 │         <h3>Filter Transactions</h3>
 193 │         <button class="btn-text" onclick="Router.navigate('S13')">Reset</button>
 194 │       </div>
 195 │       <div class="form-body">
 196 │         <label class="form-group">
 197 │           <span>Category</span>
 198 │           <select id="filter-category">
 199 │             <option value="all">All Categories</option>
 200 │             <option value="Groceries">Groceries</option>
 201 │             <option value="Food & Drinks">Food & Drinks</option>
 202 │             <option value="Transport">Transport</option>
 203 │             <option value="Shopping">Shopping</option>
 204 │           </select>
 205 │         </label>
 206 │         <label class="form-group">
 207 │           <span>Sharing Status</span>
 208 │           <select id="filter-shared">
 209 │             <option value="all">All Statuses</option>
 210 │             <option value="shared">Shared with Dimas</option>
 211 │             <option value="private">Private (Not Shared)</option>
 212 │           </select>
 213 │         </label>
 214 │         <label class="form-group">
 215 │           <span>Wallet</span>
 216 │           <select id="filter-wallet">
 217 │             <option value="all">All Wallets</option>
 218 │             <option value="w_bca">Rina BCA</option>
 219 │             <option value="w_gopay">Rina GoPay</option>
 220 │             <option value="w_cash">Rina Cash</option>
 221 │           </select>
 222 │         </label>
 223 │         <label class="form-group">
 224 │           <span>Date Range</span>
 225 │           <select id="filter-date">
 226 │             <option value="month">This Month (October 2026)</option>
 227 │             <option value="last-month">Last Month (September 2026)</option>
 228 │             <option value="all">All Time</option>
 229 │           </select>
 230 │         </label>
 231 │         <button class="btn btn-primary mt-6" onclick="Router.navigate('S13')">Apply Filters</button>
 232 │       </div>
 233 │     </div>
 234 │   `;
 235 │ };
 236 │ 
 237 │ // S15: Add Transaction (Manual + Share Toggle)
 238 │ Screens.renderS15 = function() {
 239 │   return `
 240 │     <div class="screen form-screen">
 241 │       <div class="screen-header">
 242 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 243 │         <h3>Add Transaction</h3>
 244 │         <div style="width:24px;"></div>
 245 │       </div>
 246 │       <div class="form-body">
 247 │         <div class="amount-input-box">
 248 │           <span class="curr-label">Rp</span>
 249 │           <input type="text" id="manual-tx-amount" value="87.500" placeholder="0" />
 250 │         </div>
 251 │ 
 252 │         <label class="form-group">
 253 │           <span>Merchant / Note</span>
 254 │           <input type="text" id="manual-tx-merchant" placeholder="e.g. Indomaret" value="Indomaret" />
 255 │         </label>
 256 │ 
 257 │         <label class="form-group">
 258 │           <span>Category</span>
 259 │           <select id="manual-tx-category">
 260 │             <option>Groceries</option>
 261 │             <option>Food & Drinks</option>
 262 │             <option>Transport</option>
 263 │             <option>Shopping</option>
 264 │             <option>Bills & Utilities</option>
 265 │           </select>
 266 │         </label>
 267 │ 
 268 │         <label class="form-group">
 269 │           <span>Paid From Wallet</span>
 270 │           <select id="manual-tx-wallet">
 271 │             <option value="w_bca">Rina BCA (Rp 4.100.000)</option>
 272 │             <option value="w_gopay">Rina GoPay (Rp 650.000)</option>
 273 │             <option value="w_cash">Rina Cash (Rp 250.000)</option>
 274 │           </select>
 275 │         </label>
 276 │ 
 277 │         <div class="share-toggle-card mt-3">
 278 │           <div class="share-toggle-info">
 279 │             <span class="material-symbols-rounded icon-teal">share</span>
 280 │             <div>
 281 │               <strong>Share with Dimas?</strong>
 282 │               <p class="text-xs text-secondary">Copies transaction to Collab Space</p>
 283 │             </div>
 284 │           </div>
 285 │           <input type="checkbox" id="share-toggle" checked onchange="UI.toggleSplitSection(this.checked)" />
 286 │         </div>
 287 │ 
 288 │         <div id="split-options" class="card mt-2">
 289 │           <label class="form-group">
 290 │             <span>Split Method</span>
 291 │             <select id="split-ratio">
 292 │               <option value="50_50">50/50 (Dimas owes 50%)</option>
 293 │               <option value="60_40">60/40 (Dimas owes 40%)</option>
 294 │               <option value="100_0">100% Dimas (Dimas owes 100%)</option>
 295 │               <option value="custom">Custom amount...</option>
 296 │             </select>
 297 │           </label>
 298 │         </div>
 299 │ 
 300 │         <button class="btn btn-primary mt-6" onclick="UI.saveManualTransaction()">Save Transaction</button>
 301 │       </div>
 302 │     </div>
 303 │   `;
 304 │ };
 305 │ 
 306 │ // S16: Add Income
 307 │ Screens.renderS16 = function() {
 308 │   return `
 309 │     <div class="screen form-screen">
 310 │       <div class="screen-header">
 311 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 312 │         <h3>Add Income</h3>
 313 │         <div style="width:24px;"></div>
 314 │       </div>
 315 │       <div class="form-body">
 316 │         <div class="amount-input-box">
 317 │           <span class="curr-label">Rp</span>
 318 │           <input type="text" id="income-amount" value="7.500.000" />
 319 │         </div>
 320 │         <label class="form-group">
 321 │           <span>Source / Title</span>
 322 │           <input type="text" id="income-source" value="Monthly Salary" />
 323 │         </label>
 324 │         <label class="form-group">
 325 │           <span>Deposit To Wallet</span>
 326 │           <select id="income-wallet">
 327 │             <option value="w_bca">Rina BCA</option>
 328 │             <option value="w_gopay">Rina GoPay</option>
 329 │           </select>
 330 │         </label>
 331 │         <button class="btn btn-primary mt-6" onclick="UI.saveIncome()">Save Income</button>
 332 │       </div>
 333 │     </div>
 334 │   `;
 335 │ };
 336 │ 
 337 │ // S17: Transaction Detail
 338 │ Screens.renderS17 = function(params = {}) {
 339 │   const tx = DuoState.data.transactions.find(t => t.id === params.txId) || DuoState.data.transactions[0];
 340 │   const wallet = DuoState.data.wallets.find(w => w.id === tx.walletId) || { name: 'Rina BCA' };
 341 │ 
 342 │   return `
 343 │     <div class="screen detail-screen">
 344 │       <div class="screen-header">
 345 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 346 │         <h3>Transaction Detail</h3>
 347 │         <button class="icon-btn" onclick="Router.openDialog('D01', { txId: '${tx.id}' })">
 348 │           <span class="material-symbols-rounded">delete</span>
 349 │         </button>
 350 │       </div>
 351 │       <div class="detail-body">
 352 │         <div class="detail-hero">
 353 │           <span class="detail-amount ${tx.amount < 0 ? 'text-expense' : 'text-income'}">${formatMoney(tx.amount)}</span>
 354 │           <h4>${tx.merchant}</h4>
 355 │           <span class="badge ${tx.shared ? 'badge-collab' : 'badge-personal'}">
 356 │             ${tx.shared ? 'Shared with Dimas' : 'Private to Rina'}
 357 │           </span>
 358 │         </div>
 359 │ 
 360 │         <div class="card meta-card">
 361 │           <div class="meta-row"><span>Date</span><strong>${tx.date}</strong></div>
 362 │           <div class="meta-row"><span>Category</span><strong>${tx.category}</strong></div>
 363 │           <div class="meta-row"><span>Paid From</span><strong>${wallet.name}</strong></div>
 364 │           ${tx.notes ? `<div class="meta-row"><span>Notes</span><strong>${tx.notes}</strong></div>` : ''}
 365 │           ${tx.shared ? `
 366 │             <div class="meta-row"><span>Split Mode</span><strong>${tx.split || '50/50'}</strong></div>
 367 │             <div class="meta-row"><span>Dimas owes</span><strong class="text-teal">${formatMoney(tx.dimasOwes || Math.abs(tx.amount)/2)}</strong></div>
 368 │             <div class="meta-row"><span>Status</span><span class="badge ${tx.isSettled ? 'badge-neutral' : 'badge-warning'}">${tx.isSettled ? 'Settled' : 'Pending Settle Up'}</span></div>
 369 │           ` : ''}
 370 │         </div>
 371 │ 
 372 │         ${tx.items && tx.items.length ? `
 373 │           <div class="section-title mt-4">
 374 │             <h4>Itemized Receipt (${tx.items.length} items)</h4>
 375 │           </div>
 376 │           <div class="card">
 377 │             ${tx.items.map(it => `
 378 │               <div class="item-row">
 379 │                 <div>
 380 │                   <strong>${it.name}</strong>
 381 │                   <span class="text-xs text-secondary">Qty: ${it.qty}</span>
 382 │                 </div>
 383 │                 <span>${formatMoney(it.price)}</span>
 384 │               </div>
 385 │             `).join('')}
 386 │           </div>
 387 │         ` : ''}
 388 │ 
 389 │         <div class="detail-actions mt-4">
 390 │           ${!tx.shared ? `
 391 │             <button class="btn btn-primary" onclick="Router.openOverlay('C01', { txId: '${tx.id}' })">
 392 │               <span class="material-symbols-rounded">share</span> Share with Dimas
 393 │             </button>
 394 │           ` : `
 395 │             <button class="btn btn-outline" onclick="Router.openOverlay('C01', { txId: '${tx.id}' })">
 396 │               <span class="material-symbols-rounded">tune</span> Adjust Split Ratio
 397 │             </button>
 398 │           `}
 399 │           <button class="btn btn-secondary mt-2" onclick="Router.navigate('S18', { txId: '${tx.id}' })">
 400 │             Edit Details
 401 │           </button>
 402 │         </div>
 403 │       </div>
 404 │     </div>
 405 │   `;
 406 │ };
 407 │ 
 408 │ // S18: Edit Transaction
 409 │ Screens.renderS18 = function(params = {}) {
 410 │   const tx = DuoState.data.transactions.find(t => t.id === params.txId) || DuoState.data.transactions[0];
 411 │   return `
 412 │     <div class="screen form-screen">
 413 │       <div class="screen-header">
 414 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 415 │         <h3>Edit Transaction</h3>
 416 │         <div style="width:24px;"></div>
 417 │       </div>
 418 │       <div class="form-body">
 419 │         <label class="form-group">
 420 │           <span>Merchant</span>
 421 │           <input type="text" id="edit-merchant" value="${tx.merchant}" />
 422 │         </label>
 423 │         <label class="form-group">
 424 │           <span>Amount (Rp)</span>
 425 │           <input type="text" id="edit-amount" value="${Math.abs(tx.amount).toLocaleString('id-ID')}" />
 426 │         </label>
 427 │         <label class="form-group">
 428 │           <span>Category</span>
 429 │           <select id="edit-category">
 430 │             <option ${tx.category === 'Groceries' ? 'selected' : ''}>Groceries</option>
 431 │             <option ${tx.category === 'Food & Drinks' ? 'selected' : ''}>Food & Drinks</option>
 432 │             <option ${tx.category === 'Transport' ? 'selected' : ''}>Transport</option>
 433 │             <option ${tx.category === 'Shopping' ? 'selected' : ''}>Shopping</option>
 434 │             <option ${tx.category === 'Bills & Utilities' ? 'selected' : ''}>Bills & Utilities</option>
 435 │           </select>
 436 │         </label>
 437 │         <label class="form-group">
 438 │           <span>Notes</span>
 439 │           <input type="text" id="edit-notes" value="${tx.notes || ''}" />
 440 │         </label>
 441 │         <button class="btn btn-primary mt-6" onclick="UI.updateTransaction('${tx.id}')">Save Changes</button>
 442 │       </div>
 443 │     </div>
 444 │   `;
 445 │ };
 446 │ 
 447 │ // S19: Personal Budgets
 448 │ Screens.renderS19 = function() {
 449 │   const budgets = DuoState.data.budgets.personal;
 450 │   return `
 451 │     <div class="screen feed-screen">
 452 │       <div class="screen-header">
 453 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 454 │         <h3>Personal Budgets</h3>
 455 │         <button class="icon-btn" onclick="Router.navigate('S20')"><span class="material-symbols-rounded">add</span></button>
 456 │       </div>
 457 │       <div class="card budget-summary-card">
 458 │         <div class="summary-meta">
 459 │           <span>Total Budgeted</span>
 460 │           <strong>${formatMoney(budgets.reduce((s, b) => s + b.limit, 0))}</strong>
 461 │         </div>
 462 │         <div class="summary-meta mt-1">
 463 │           <span>Total Spent</span>
 464 │           <strong class="text-teal">${formatMoney(budgets.reduce((s, b) => s + b.spent, 0))}</strong>
 465 │         </div>
 466 │       </div>
 467 │       <div class="budgets-list mt-3">
 468 │         ${budgets.map(b => {
 469 │           const pct = Math.round((b.spent / b.limit) * 100);
 470 │           const isOver = pct > 100;
 471 │           return `
 472 │             <div class="card budget-card" onclick="Router.navigate('S21', { budgetId: '${b.id}' })">
 473 │               <div class="budget-card-head">
 474 │                 <div class="budget-icon-name">
 475 │                   <span class="material-symbols-rounded">${b.icon}</span>
 476 │                   <strong>${b.category}</strong>
 477 │                 </div>
 478 │                 <span class="budget-pct ${isOver ? 'text-danger' : ''}">${pct}%</span>
 479 │               </div>
 480 │               <div class="progress-bar-bg">
 481 │                 <div class="progress-bar-fill ${isOver ? 'danger' : ''}" style="width: ${Math.min(pct, 100)}%;"></div>
 482 │               </div>
 483 │               <div class="budget-amounts">
 484 │                 <span>${formatMoney(b.spent)}</span>
 485 │                 <span class="text-secondary">Limit: ${formatMoney(b.limit)}</span>
 486 │               </div>
 487 │             </div>
 488 │           `;
 489 │         }).join('')}
 490 │       </div>
 491 │     </div>
 492 │   `;
 493 │ };
 494 │ 
 495 │ // S20: New Budget
 496 │ Screens.renderS20 = function() {
 497 │   return `
 498 │     <div class="screen form-screen">
 499 │       <div class="screen-header">
 500 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 501 │         <h3>Create New Budget</h3>
 502 │         <div style="width:24px;"></div>
 503 │       </div>
 504 │       <div class="form-body">
 505 │         <label class="form-group">
 506 │           <span>Category</span>
 507 │           <select id="new-budget-cat">
 508 │             <option>Food & Drinks</option>
 509 │             <option>Shopping</option>
 510 │             <option>Transport</option>
 511 │             <option>Entertainment</option>
 512 │             <option>Health</option>
 513 │           </select>
 514 │         </label>
 515 │         <label class="form-group">
 516 │           <span>Monthly Limit (Rp)</span>
 517 │           <input type="text" id="new-budget-limit" value="600.000" />
 518 │         </label>
 519 │         <label class="form-group">
 520 │           <span>Alert When Reaching</span>
 521 │           <select id="new-budget-alert">
 522 │             <option>80% of limit</option>
 523 │             <option>90% of limit</option>
 524 │             <option>100% of limit</option>
 525 │           </select>
 526 │         </label>
 527 │         <button class="btn btn-primary mt-6" onclick="UI.createBudget()">Create Budget</button>
 528 │       </div>
 529 │     </div>
 530 │   `;
 531 │ };
 532 │ 
 533 │ // S21: Budget Detail
 534 │ Screens.renderS21 = function(params = {}) {
 535 │   const b = DuoState.data.budgets.personal.find(item => item.id === params.budgetId) || DuoState.data.budgets.personal[0];
 536 │   const pct = Math.round((b.spent / b.limit) * 100);
 537 │   const remaining = b.limit - b.spent;
 538 │ 
 539 │   return `
 540 │     <div class="screen detail-screen">
 541 │       <div class="screen-header">
 542 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 543 │         <h3>${b.category} Budget</h3>
 544 │         <button class="icon-btn" onclick="Router.openDialog('D02', { budgetId: '${b.id}' })">
 545 │           <span class="material-symbols-rounded">tune</span>
 546 │         </button>
 547 │       </div>
 548 │       <div class="detail-body">
 549 │         <div class="card text-center">
 550 │           <span class="text-xs text-secondary uppercase font-bold">Remaining Budget</span>
 551 │           <h2 class="${remaining < 0 ? 'text-danger' : 'text-teal'} mt-1">
 552 │             ${remaining < 0 ? 'Over budget by ' + formatMoney(Math.abs(remaining)) : formatMoney(remaining) + ' left'}
 553 │           </h2>
 554 │           <p class="text-secondary text-sm mt-1">Spent ${formatMoney(b.spent)} of ${formatMoney(b.limit)} (${pct}%)</p>
 555 │           <div class="progress-bar-bg mt-3">
 556 │             <div class="progress-bar-fill ${pct > 100 ? 'danger' : ''}" style="width: ${Math.min(pct, 100)}%;"></div>
 557 │           </div>
 558 │         </div>
 559 │ 
 560 │         <div class="section-title mt-4">
 561 │           <h4>Transactions in this category</h4>
 562 │         </div>
 563 │         <div class="tx-list">
 564 │           ${DuoState.data.transactions.filter(t => t.category === b.category).map(tx => `
 565 │             <div class="tx-card">
 566 │               <div class="tx-icon"><span class="material-symbols-rounded">${b.icon}</span></div>
 567 │               <div class="tx-details">
 568 │                 <strong>${tx.merchant}</strong>
 569 │                 <span class="tx-sub">${tx.date}</span>
 570 │               </div>
 571 │               <div class="tx-amount text-expense">${formatMoney(tx.amount, true)}</div>
 572 │             </div>
 573 │           `).join('')}
 574 │         </div>
 575 │       </div>
 576 │     </div>
 577 │   `;
 578 │ };
 579 │ 
 580 │ // S22: Personal Goals
 581 │ Screens.renderS22 = function() {
 582 │   const goals = DuoState.data.goals.personal;
 583 │   return `
 584 │     <div class="screen feed-screen">
 585 │       <div class="screen-header">
 586 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 587 │         <h3>Personal Goals</h3>
 588 │         <button class="icon-btn" onclick="Router.navigate('S23')"><span class="material-symbols-rounded">add</span></button>
 589 │       </div>
 590 │       <div class="goals-list mt-2">
 591 │         ${goals.map(g => {
 592 │           const pct = Math.round((g.saved / g.target) * 100);
 593 │           return `
 594 │             <div class="card goal-card" onclick="Router.navigate('S24', { goalId: '${g.id}' })">
 595 │               <div class="goal-head">
 596 │                 <div class="goal-title-area">
 597 │                   <span class="material-symbols-rounded goal-icon">${g.icon}</span>
 598 │                   <div>
 599 │                     <strong>${g.name}</strong>
 600 │                     <p class="text-xs text-secondary">Target: ${g.dueDate}</p>
 601 │                   </div>
 602 │                 </div>
 603 │                 <span class="badge ${g.status === 'At risk' ? 'badge-danger' : 'badge-success'}">${g.status}</span>
 604 │               </div>
 605 │               <div class="progress-bar-bg mt-3">
 606 │                 <div class="progress-bar-fill" style="width: ${pct}%;"></div>
 607 │               </div>
 608 │               <div class="goal-amounts mt-2">
 609 │                 <strong>${formatMoney(g.saved)}</strong>
 610 │                 <span class="text-secondary text-xs">of ${formatMoney(g.target)} (${pct}%)</span>
 611 │               </div>
 612 │             </div>
 613 │           `;
 614 │         }).join('')}
 615 │       </div>
 616 │     </div>
 617 │   `;
 618 │ };
 619 │ 
 620 │ // S23: New Goal
 621 │ Screens.renderS23 = function() {
 622 │   return `
 623 │     <div class="screen form-screen">
 624 │       <div class="screen-header">
 625 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 626 │         <h3>New Savings Goal</h3>
 627 │         <div style="width:24px;"></div>
 628 │       </div>
 629 │       <div class="form-body">
 630 │         <label class="form-group">
 631 │           <span>Goal Title</span>
 632 │           <input type="text" id="new-goal-name" placeholder="e.g. New Laptop" value="New Laptop" />
 633 │         </label>
 634 │         <label class="form-group">
 635 │           <span>Target Amount (Rp)</span>
 636 │           <input type="text" id="new-goal-target" value="12.000.000" />
 637 │         </label>
 638 │         <label class="form-group">
 639 │           <span>Target Date</span>
 640 │           <input type="date" id="new-goal-date" value="2027-02-28" />
 641 │         </label>
 642 │         <button class="btn btn-primary mt-6" onclick="UI.createGoal()">Save Goal</button>
 643 │       </div>
 644 │     </div>
 645 │   `;
 646 │ };
 647 │ 
 648 │ // S24: Goal Detail
 649 │ Screens.renderS24 = function(params = {}) {
 650 │   const g = DuoState.data.goals.personal.find(item => item.id === params.goalId) || DuoState.data.goals.personal[0];
 651 │   const pct = Math.round((g.saved / g.target) * 100);
 652 │ 
 653 │   return `
 654 │     <div class="screen detail-screen">
 655 │       <div class="screen-header">
 656 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 657 │         <h3>${g.name}</h3>
 658 │         <button class="icon-btn" onclick="Router.openDialog('D03', { goalId: '${g.id}' })">
 659 │           <span class="material-symbols-rounded">more_vert</span>
 660 │         </button>
 661 │       </div>
 662 │       <div class="detail-body">
 663 │         <div class="card text-center">
 664 │           <span class="badge ${g.status === 'At risk' ? 'badge-danger' : 'badge-success'}">${g.status}</span>
 665 │           <h2 class="mt-2">${formatMoney(g.saved)}</h2>
 666 │           <p class="text-secondary text-sm">Target ${formatMoney(g.target)} • ${g.dueDate} (${g.daysLeft || 30} days left)</p>
 667 │           <div class="progress-bar-bg mt-3">
 668 │             <div class="progress-bar-fill" style="width: ${pct}%;"></div>
 669 │           </div>
 670 │         </div>
 671 │ 
 672 │         ${g.status === 'At risk' ? `
 673 │           <div class="card alert-card mt-3">
 674 │             <div class="alert-head">
 675 │               <span class="material-symbols-rounded text-danger">warning</span>
 676 │               <strong>Why is this goal at risk?</strong>
 677 │             </div>
 678 │             <p class="text-sm mt-1 text-secondary">${g.whyAtRisk}</p>
 679 │             <div class="alert-action mt-2">
 680 │               <span class="badge badge-teal">AI Suggestion</span>
 681 │               <p class="text-xs mt-1"><strong>${g.suggestion}</strong></p>
 682 │             </div>
 683 │           </div>
 684 │         ` : ''}
 685 │ 
 686 │         <div class="card meta-card mt-3">
 687 │           <div class="meta-row"><span>Monthly needed</span><strong>${formatMoney(g.monthlyNeeded || 290000)}</strong></div>
 688 │           <div class="meta-row"><span>Weekly pace</span><strong>${formatMoney(g.weeklyNeeded || 66000)}</strong></div>
 689 │           <div class="meta-row"><span>Daily pace</span><strong>${formatMoney(g.dailyNeeded || 9500)}</strong></div>
 690 │         </div>
 691 │ 
 692 │         <button class="btn btn-primary mt-4" onclick="Router.openOverlay('C03', { goalId: '${g.id}' })">
 693 │           Contribute Funds
 694 │         </button>
 695 │       </div>
 696 │     </div>
 697 │   `;
 698 │ };
 699 │ 
 700 │ // S25: Upcoming Bills
 701 │ Screens.renderS25 = function() {
 702 │   const bills = DuoState.data.bills.personal;
 703 │   return `
 704 │     <div class="screen feed-screen">
 705 │       <div class="screen-header">
 706 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 707 │         <h3>Upcoming Bills</h3>
 708 │         <div style="width:24px;"></div>
 709 │       </div>
 710 │       <div class="bills-list mt-2">
 711 │         ${bills.map(b => `
 712 │           <div class="card bill-card" onclick="Router.openDialog('D06', { billId: '${b.id}' })">
 713 │             <div class="bill-info">
 714 │               <strong>${b.name}</strong>
 715 │               <p class="text-xs text-secondary">Due ${b.dueDate} • ${b.category}</p>
 716 │             </div>
 717 │             <div class="bill-right">
 718 │               <span class="bill-amount">${formatMoney(b.amount)}</span>
 719 │               <span class="badge ${b.status === 'Due soon' ? 'badge-warning' : 'badge-neutral'}">${b.status}</span>
 720 │             </div>
 721 │           </div>
 722 │         `).join('')}
 723 │       </div>
 724 │     </div>
 725 │   `;
 726 │ };
````


**🧠 Sorotan Hafalan**

- 🧠 **14 layar** (S12–S25) dalam **726 baris**.
- 🧠 `renderS12` memanggil `getPersonalBalance()` dan `getSafeToSpendDaily()` — angka yang sama dengan prompt AI.
- 🧠 Semua aksi tombol memanggil `UI.*` di `app.js` → tidak ada logika bisnis di file layar.

---

### B.2 `websitekeuangan-v2/screens_collab.js` (475 baris) — 8 Layar Collab

**📌 Ringkasan.** Layar untuk **Kas Bersama**: dashboard, feed, tambah pengeluaran patungan, deposit, **Settle Up**, anggaran, target, dan audit log.

**🗺️ Peta Baris**

| Baris | Layar | Nama |
|---|---|---|
| 5 | `renderS26` | Dashboard Collab (kas bersama + hutang) |
| 154 | `renderS27` | Feed Aktivitas Collab |
| 193 | `renderS28` | Tambah Pengeluaran Bersama |
| 251 | `renderS29` | Tambah Pemasukan/Deposit Bersama |
| 304 | `renderS30` | **Settle Up** (pelunasan hutang) |
| 355 | `renderS31` | Anggaran Collab |
| 406 | `renderS32` | Target Collab |
| 453 | `renderS33` | Audit Log / Activity Trail |

**📄 Kode Lengkap `websitekeuangan-v2/screens_collab.js`**

````javascript
   1 │ // Screens: S26 to S33 (Collab Space)
   2 │ window.Screens = window.Screens || {};
   3 │ 
   4 │ // S26: Collab Dashboard
   5 │ Screens.renderS26 = function() {
   6 │   const cBalance = DuoState.getCollabBalance();
   7 │   const settleUp = DuoState.getSettleUpTotal();
   8 │   const activities = DuoState.data.collabActivity;
   9 │ 
  10 │   return `
  11 │     <div class="screen dashboard">
  12 │       <div class="dashboard-header">
  13 │         <div class="header-user">
  14 │           <div class="avatar-duo">
  15 │             ${window.renderUserAvatar ? window.renderUserAvatar('mini-avatar') : '<span class="mini-avatar" style="background:#6366F1;">R</span>'}
  16 │             <span class="mini-avatar overlap" style="background:#F97316;">D</span>
  17 │           </div>
  18 │           <div>
  19 │             <span class="greeting">${window.getUserName ? window.getUserName() : 'Rina'} & Dimas</span>
  20 │             <div class="space-badge collab">${window.t ? window.t('collabSpace') : 'Collab Space'}</div>
  21 │           </div>
  22 │         </div>
  23 │         <div class="header-actions">
  24 │           <button class="icon-btn" title="Audit Log" onclick="Router.navigate('S33')">
  25 │             <span class="material-symbols-rounded">history</span>
  26 │           </button>
  27 │           <button class="icon-btn" title="Collab Settings" onclick="Router.navigate('S39')">
  28 │             <span class="material-symbols-rounded">tune</span>
  29 │           </button>
  30 │         </div>
  31 │       </div>
  32 │ 
  33 │       <div class="collab-switcher collab-theme" onclick="Router.navigate('S12')">
  34 │         <div class="switcher-info">
  35 │           ${window.renderUserAvatar ? window.renderUserAvatar('', 'width:32px; height:32px; font-size:14px;') : '<div class="avatar" style="background:#6366F1; width:32px; height:32px; font-size:14px;">R</div>'}
  36 │           <div>
  37 │             <strong class="switcher-title">${window.t ? window.t('switchToPersonal') : 'Switch to Personal Space'}</strong>
  38 │             <p class="switcher-sub">${window.t ? window.t('privateDesc') : '100% Private to ' + (window.getUserName ? window.getUserName() : 'Rina')}</p>
  39 │           </div>
  40 │         </div>
  41 │         <span class="material-symbols-rounded arrow">chevron_right</span>
  42 │       </div>
  43 │ 
  44 │       <div class="card balance-card collab-accent">
  45 │         <div class="balance-meta">
  46 │           <span>${window.t ? window.t('jointPool') : 'Joint Shared Pool'}</span>
  47 │           <button class="eye-btn" onclick="UI.toggleMask()">
  48 │             <span class="material-symbols-rounded">${DuoState.maskAmounts ? 'visibility_off' : 'visibility'}</span>
  49 │           </button>
  50 │         </div>
  51 │         <h1 class="balance-val">${DuoState.maskAmounts ? 'Rp ••••••••' : formatMoney(cBalance)}</h1>
  52 │         <div class="privacy-lock-pill">
  53 │           <span class="material-symbols-rounded text-indigo">lock</span>
  54 │           <span>Personal accounts remain strictly hidden</span>
  55 │         </div>
  56 │       </div>
  57 │ 
  58 │       ${settleUp > 0 ? `
  59 │         <div class="settle-banner" onclick="Router.navigate('S30')">
  60 │           <div class="settle-text">
  61 │             <span class="material-symbols-rounded settle-icon">balance</span>
  62 │             <div>
  63 │               <strong>${window.t ? window.t('dimasOwesYou') : 'Dimas owes you'} ${formatMoney(settleUp)}</strong>
  64 │               <p class="text-xs text-secondary">${window.t ? window.t('fromSharedExpenses') : 'Tap to review breakdown & settle'}</p>
  65 │             </div>
  66 │           </div>
  67 │           <button class="btn-xs" onclick="event.stopPropagation(); Router.navigate('S30')">${window.t ? window.t('settleUp') : 'Settle Up'}</button>
  68 │         </div>
  69 │       ` : `
  70 │         <div class="settle-banner settled-ok">
  71 │           <div class="settle-text">
  72 │             <span class="material-symbols-rounded text-teal">check_circle</span>
  73 │             <div>
  74 │               <strong>${window.t ? window.t('allSettled') : 'All Settled Up!'}</strong>
  75 │               <p class="text-xs text-secondary">${window.t ? window.t('noPendingDebts') : 'No pending balances between you and Dimas'}</p>
  76 │             </div>
  77 │           </div>
  78 │         </div>
  79 │       `}
  80 │ 
  81 │       <div class="action-grid">
  82 │         <button class="action-item" onclick="Router.navigate('S28')">
  83 │           <div class="action-icon action-collab"><span class="material-symbols-rounded">add</span></div>
  84 │           <span>${window.t ? window.t('expense') : 'Expense'}</span>
  85 │         </button>
  86 │         <button class="action-item" onclick="Router.navigate('S29')">
  87 │           <div class="action-icon action-collab"><span class="material-symbols-rounded">savings</span></div>
  88 │           <span>${window.t ? window.t('deposit') : 'Deposit'}</span>
  89 │         </button>
  90 │         <button class="action-item" onclick="Router.navigate('S31')">
  91 │           <div class="action-icon action-collab"><span class="material-symbols-rounded">pie_chart</span></div>
  92 │           <span>${window.t ? window.t('budgets') : 'Budgets'}</span>
  93 │         </button>
  94 │         <button class="action-item" onclick="Router.navigate('S32')">
  95 │           <div class="action-icon action-collab"><span class="material-symbols-rounded">flag</span></div>
  96 │           <span>Goals</span>
  97 │         </button>
  98 │       </div>
  99 │ 
 100 │       <div class="section-title">
 101 │         <h4>Shared Activity</h4>
 102 │         <button class="btn-text" onclick="Router.navigate('S27')">View All</button>
 103 │       </div>
 104 │       <div class="tx-list">
 105 │         ${activities.slice(0, 4).map(act => `
 106 │           <div class="tx-card" onclick="Router.navigate('S27')">
 107 │             <div class="tx-icon">
 108 │               <span class="actor-tag ${act.actor === 'Rina' ? 'actor-rina' : 'actor-dimas'}">${act.actor[0]}</span>
 109 │             </div>
 110 │             <div class="tx-details">
 111 │               <strong>${act.merchant}</strong>
 112 │               <span class="tx-sub">${act.actor} paid • ${act.wallet} • ${act.date}</span>
 113 │               <span class="text-xs text-secondary">${act.owesText}</span>
 114 │             </div>
 115 │             <div class="tx-amount text-expense">
 116 │               ${DuoState.maskAmounts ? '••••' : formatMoney(act.amount, true)}
 117 │             </div>
 118 │           </div>
 119 │         `).join('')}
 120 │       </div>
 121 │ 
 122 │       <div class="section-title mt-4">
 123 │         <h4>Shared Goal Highlight</h4>
 124 │         <button class="btn-text" onclick="Router.navigate('S32')">All Goals</button>
 125 │       </div>
 126 │       <div class="card goal-card" onclick="Router.navigate('S32')">
 127 │         <div class="goal-head">
 128 │           <div class="goal-title-area">
 129 │             <span class="material-symbols-rounded goal-icon">flight_takeoff</span>
 130 │             <div>
 131 │               <strong>Anniversary Trip</strong>
 132 │               <p class="text-xs text-secondary">Target: 15 Dec 2026 (52 days left)</p>
 133 │             </div>
 134 │           </div>
 135 │           <span class="badge badge-success">On track</span>
 136 │         </div>
 137 │         <div class="progress-bar-bg mt-3">
 138 │           <div class="progress-bar-fill" style="width: 60%;"></div>
 139 │         </div>
 140 │         <div class="goal-amounts mt-2">
 141 │           <strong>Rp 2.400.000</strong>
 142 │           <span class="text-secondary text-xs">of Rp 4.000.000 (60%)</span>
 143 │         </div>
 144 │         <div class="contributors-split mt-2">
 145 │           <span class="text-xs"><span class="dot-indicator rina"></span> Rina: Rp 1.100.000</span>
 146 │           <span class="text-xs"><span class="dot-indicator dimas"></span> Dimas: Rp 1.300.000</span>
 147 │         </div>
 148 │       </div>
 149 │     </div>
 150 │   `;
 151 │ };
 152 │ 
 153 │ // S27: Collab Transactions Feed
 154 │ Screens.renderS27 = function() {
 155 │   const activities = DuoState.data.collabActivity;
 156 │   return `
 157 │     <div class="screen feed-screen">
 158 │       <div class="screen-header">
 159 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 160 │         <h3>Shared Feed</h3>
 161 │         <button class="icon-btn" onclick="Router.openOverlay('C07')"><span class="material-symbols-rounded">filter_list</span></button>
 162 │       </div>
 163 │       <div class="search-bar">
 164 │         <span class="material-symbols-rounded">search</span>
 165 │         <input type="text" placeholder="Search shared expenses..." oninput="UI.filterCollabFeed(this.value)" />
 166 │       </div>
 167 │       <div class="chips-row">
 168 │         <button class="chip active" onclick="UI.filterCollabChip(this, 'all')">All</button>
 169 │         <button class="chip" onclick="UI.filterCollabChip(this, 'Rina')">Rina paid</button>
 170 │         <button class="chip" onclick="UI.filterCollabChip(this, 'Dimas')">Dimas paid</button>
 171 │         <button class="chip" onclick="UI.filterCollabChip(this, 'Groceries')">Groceries</button>
 172 │       </div>
 173 │       <div class="tx-list mt-2" id="collab-feed-list">
 174 │         ${activities.map(act => `
 175 │           <div class="tx-card" onclick="Router.openOverlay('C23', { actId: '${act.id}' })">
 176 │             <div class="tx-icon">
 177 │               <span class="actor-tag ${act.actor === 'Rina' ? 'actor-rina' : 'actor-dimas'}">${act.actor[0]}</span>
 178 │             </div>
 179 │             <div class="tx-details">
 180 │               <strong>${act.merchant}</strong>
 181 │               <span class="tx-sub">${act.actor} • ${act.category} • ${act.wallet}</span>
 182 │               <span class="text-xs ${act.owesText.includes('owes') ? 'text-teal font-semibold' : 'text-secondary'}">${act.owesText}</span>
 183 │             </div>
 184 │             <div class="tx-amount text-expense">${formatMoney(act.amount, true)}</div>
 185 │           </div>
 186 │         `).join('')}
 187 │       </div>
 188 │     </div>
 189 │   `;
 190 │ };
 191 │ 
 192 │ // S28: Collab Add Shared Expense
 193 │ Screens.renderS28 = function() {
 194 │   return `
 195 │     <div class="screen form-screen">
 196 │       <div class="screen-header">
 197 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 198 │         <h3>Add Shared Expense</h3>
 199 │         <div style="width:24px;"></div>
 200 │       </div>
 201 │       <div class="form-body">
 202 │         <div class="amount-input-box">
 203 │           <span class="curr-label">Rp</span>
 204 │           <input type="text" id="collab-tx-amount" value="120.000" />
 205 │         </div>
 206 │         <label class="form-group">
 207 │           <span>Description / Merchant</span>
 208 │           <input type="text" id="collab-tx-desc" placeholder="e.g. Super Indo" value="Super Indo" />
 209 │         </label>
 210 │         <label class="form-group">
 211 │           <span>Category</span>
 212 │           <select id="collab-tx-category">
 213 │             <option>Groceries</option>
 214 │             <option>Food & Drinks</option>
 215 │             <option>Bills & Utilities</option>
 216 │             <option>Shopping</option>
 217 │             <option>Household</option>
 218 │           </select>
 219 │         </label>
 220 │         <label class="form-group">
 221 │           <span>Who Paid?</span>
 222 │           <select id="collab-tx-payer">
 223 │             <option value="Rina">Rina (I paid)</option>
 224 │             <option value="Dimas">Dimas paid</option>
 225 │           </select>
 226 │         </label>
 227 │         <label class="form-group">
 228 │           <span>Funding Source</span>
 229 │           <select id="collab-tx-wallet">
 230 │             <option value="w_joint_bca">Joint BCA (Rp 8.450.000)</option>
 231 │             <option value="w_household_cash">Household Cash (Rp 400.000)</option>
 232 │             <option value="personal_rina">Rina's Personal Account (Split needed)</option>
 233 │           </select>
 234 │         </label>
 235 │         <label class="form-group">
 236 │           <span>Split Method</span>
 237 │           <select id="collab-tx-split">
 238 │             <option value="50_50">50/50 Equal Split</option>
 239 │             <option value="60_40">60/40 Split</option>
 240 │             <option value="100_0">100% Partner Owes</option>
 241 │             <option value="from_pool">Direct from Joint Pool</option>
 242 │           </select>
 243 │         </label>
 244 │         <button class="btn btn-primary mt-6" onclick="UI.saveCollabExpense()">Save to Collab Space</button>
 245 │       </div>
 246 │     </div>
 247 │   `;
 248 │ };
 249 │ 
 250 │ // S29: Collab Add Shared Income / Deposit
 251 │ Screens.renderS29 = function() {
 252 │   const isId = DuoState.lang === 'id';
 253 │   const pWallets = (DuoState.data.wallets || []).filter(w => w.scope === 'personal');
 254 │   const cWallets = (DuoState.data.wallets || []).filter(w => w.scope === 'collab');
 255 │ 
 256 │   return `
 257 │     <div class="screen form-screen">
 258 │       <div class="screen-header">
 259 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">close</span></button>
 260 │         <h3>${window.t ? window.t('contributeToPool') : 'Setor Dana Kas Bersama'}</h3>
 261 │         <div style="width:24px;"></div>
 262 │       </div>
 263 │       <div class="form-body">
 264 │         <div class="amount-input-box">
 265 │           <span class="curr-label">Rp</span>
 266 │           <input type="text" id="deposit-amount" value="1.000.000" />
 267 │         </div>
 268 │         <label class="form-group">
 269 │           <span>${window.t ? window.t('contributor') : 'Penyetor'}</span>
 270 │           <select id="deposit-actor" onchange="UI.handleDepositActorChange(this.value)">
 271 │             <option value="Rina">Rina</option>
 272 │             <option value="Dimas">Dimas</option>
 273 │           </select>
 274 │         </label>
 275 │         <div id="rina-deposit-source-group" class="form-group">
 276 │           <span>${window.t ? window.t('fromRinaPersonalWallet') : 'Dari Dompet Pribadi Rina'}</span>
 277 │           <select id="deposit-source-wallet">
 278 │             ${pWallets.map(w => `
 279 │               <option value="${w.id}">${w.name} (${formatMoney(w.balance)})</option>
 280 │             `).join('')}
 281 │           </select>
 282 │         </div>
 283 │         <label class="form-group">
 284 │           <span>${window.t ? window.t('destJointWallet') : 'Dompet Kas Bersama Tujuan'}</span>
 285 │           <select id="deposit-dest-wallet">
 286 │             ${cWallets.map(w => `
 287 │               <option value="${w.id}">${w.name} (${formatMoney(w.balance)})</option>
 288 │             `).join('')}
 289 │           </select>
 290 │         </label>
 291 │         <label class="form-group">
 292 │           <span>${window.t ? window.t('note') : 'Catatan'}</span>
 293 │           <input type="text" id="deposit-note" value="${window.t ? window.t('monthlyJointDeposit') : 'Setoran Bulanan Kas Bersama'}" />
 294 │         </label>
 295 │         <button class="btn btn-primary mt-6" onclick="UI.saveCollabDeposit()">
 296 │           ${window.t ? window.t('depositFunds') : 'Konfirmasi Setoran'}
 297 │         </button>
 298 │       </div>
 299 │     </div>
 300 │   `;
 301 │ };
 302 │ 
 303 │ // S30: Settle Up Flow & Summary
 304 │ Screens.renderS30 = function() {
 305 │   const total = DuoState.getSettleUpTotal();
 306 │   const sharedPending = DuoState.data.transactions.filter(t => t.shared && !t.isSettled);
 307 │ 
 308 │   return `
 309 │     <div class="screen detail-screen">
 310 │       <div class="screen-header">
 311 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 312 │         <h3>Settle Up</h3>
 313 │         <button class="icon-btn" onclick="Router.openDialog('D20')"><span class="material-symbols-rounded">send</span></button>
 314 │       </div>
 315 │       <div class="detail-body">
 316 │         <div class="card text-center hero-settle">
 317 │           <span class="text-xs text-secondary uppercase font-bold">Dimas owes you</span>
 318 │           <h1 class="text-teal mt-1">${formatMoney(total)}</h1>
 319 │           <p class="text-secondary text-sm mt-1">From ${sharedPending.length} shared transactions</p>
 320 │         </div>
 321 │ 
 322 │         <div class="section-title mt-4">
 323 │           <h4>Breakdown of Expenses</h4>
 324 │         </div>
 325 │         <div class="tx-list">
 326 │           ${sharedPending.map(tx => `
 327 │             <div class="tx-card">
 328 │               <div class="tx-icon"><span class="material-symbols-rounded">receipt</span></div>
 329 │               <div class="tx-details">
 330 │                 <strong>${tx.merchant}</strong>
 331 │                 <span class="tx-sub">${tx.date} • Total: ${formatMoney(tx.amount)}</span>
 332 │               </div>
 333 │               <div class="tx-right text-right">
 334 │                 <strong class="text-teal">${formatMoney(tx.dimasOwes || Math.abs(tx.amount)/2)}</strong>
 335 │                 <span class="text-xs text-secondary block">${tx.split || '50/50'}</span>
 336 │               </div>
 337 │             </div>
 338 │           `).join('')}
 339 │         </div>
 340 │ 
 341 │         <div class="mt-6 flex-column gap-2">
 342 │           <button class="btn btn-primary" onclick="Router.openOverlay('C08')">
 343 │             <span class="material-symbols-rounded">payments</span> Record Settle Payment
 344 │           </button>
 345 │           <button class="btn btn-outline" onclick="Router.openDialog('D20')">
 346 │             <span class="material-symbols-rounded">chat</span> Send Reminder to Dimas
 347 │           </button>
 348 │         </div>
 349 │       </div>
 350 │     </div>
 351 │   `;
 352 │ };
 353 │ 
 354 │ // S31: Collab Budgets
 355 │ Screens.renderS31 = function() {
 356 │   const budgets = DuoState.data.budgets.collab;
 357 │   const totalLimit = budgets.reduce((s, b) => s + b.limit, 0);
 358 │   const totalSpent = budgets.reduce((s, b) => s + b.spent, 0);
 359 │ 
 360 │   return `
 361 │     <div class="screen feed-screen">
 362 │       <div class="screen-header">
 363 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 364 │         <h3>Collab Budgets</h3>
 365 │         <button class="icon-btn" onclick="Router.openOverlay('C20')"><span class="material-symbols-rounded">add</span></button>
 366 │       </div>
 367 │       <div class="card budget-summary-card collab-accent-soft">
 368 │         <div class="summary-meta">
 369 │           <span>Joint Budgeted</span>
 370 │           <strong>${formatMoney(totalLimit)}</strong>
 371 │         </div>
 372 │         <div class="summary-meta mt-1">
 373 │           <span>Joint Spent</span>
 374 │           <strong class="text-teal">${formatMoney(totalSpent)}</strong>
 375 │         </div>
 376 │       </div>
 377 │       <div class="budgets-list mt-3">
 378 │         ${budgets.map(b => {
 379 │           const pct = Math.round((b.spent / b.limit) * 100);
 380 │           const isOver = pct > 100;
 381 │           return `
 382 │             <div class="card budget-card">
 383 │               <div class="budget-card-head">
 384 │                 <div class="budget-icon-name">
 385 │                   <span class="material-symbols-rounded">${b.icon}</span>
 386 │                   <strong>${b.category}</strong>
 387 │                 </div>
 388 │                 <span class="budget-pct ${isOver ? 'text-danger' : ''}">${pct}%</span>
 389 │               </div>
 390 │               <div class="progress-bar-bg">
 391 │                 <div class="progress-bar-fill ${isOver ? 'danger' : ''}" style="width: ${Math.min(pct, 100)}%;"></div>
 392 │               </div>
 393 │               <div class="budget-amounts">
 394 │                 <span>${formatMoney(b.spent)}</span>
 395 │                 <span class="text-secondary">Limit: ${formatMoney(b.limit)}</span>
 396 │               </div>
 397 │             </div>
 398 │           `;
 399 │         }).join('')}
 400 │       </div>
 401 │     </div>
 402 │   `;
 403 │ };
 404 │ 
 405 │ // S32: Collab Goals
 406 │ Screens.renderS32 = function() {
 407 │   const goals = DuoState.data.goals.collab;
 408 │   return `
 409 │     <div class="screen feed-screen">
 410 │       <div class="screen-header">
 411 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 412 │         <h3>Collab Goals</h3>
 413 │         <button class="icon-btn" onclick="Router.openOverlay('C03')"><span class="material-symbols-rounded">add</span></button>
 414 │       </div>
 415 │       <div class="goals-list mt-2">
 416 │         ${goals.map(g => {
 417 │           const pct = Math.round((g.saved / g.target) * 100);
 418 │           return `
 419 │             <div class="card goal-card">
 420 │               <div class="goal-head">
 421 │                 <div class="goal-title-area">
 422 │                   <span class="material-symbols-rounded goal-icon">${g.icon}</span>
 423 │                   <div>
 424 │                     <strong>${g.name}</strong>
 425 │                     <p class="text-xs text-secondary">Target: ${g.dueDate}</p>
 426 │                   </div>
 427 │                 </div>
 428 │                 <span class="badge ${g.status === 'On track' ? 'badge-success' : 'badge-danger'}">${g.status}</span>
 429 │               </div>
 430 │               <div class="progress-bar-bg mt-3">
 431 │                 <div class="progress-bar-fill" style="width: ${pct}%;"></div>
 432 │               </div>
 433 │               <div class="goal-amounts mt-2">
 434 │                 <strong>${formatMoney(g.saved)}</strong>
 435 │                 <span class="text-secondary text-xs">of ${formatMoney(g.target)} (${pct}%)</span>
 436 │               </div>
 437 │               ${g.contributions ? `
 438 │                 <div class="contributors-split mt-2">
 439 │                   <span class="text-xs"><span class="dot-indicator rina"></span> Rina: ${formatMoney(g.contributions.rina)}</span>
 440 │                   <span class="text-xs"><span class="dot-indicator dimas"></span> Dimas: ${formatMoney(g.contributions.dimas)}</span>
 441 │                 </div>
 442 │               ` : ''}
 443 │               <button class="btn btn-outline btn-sm mt-3" onclick="Router.openOverlay('C03', { goalId: '${g.id}' })">Contribute</button>
 444 │             </div>
 445 │           `;
 446 │         }).join('')}
 447 │       </div>
 448 │     </div>
 449 │   `;
 450 │ };
 451 │ 
 452 │ // S33: Collab Activity Log / Audit Trail
 453 │ Screens.renderS33 = function() {
 454 │   const logs = DuoState.data.activityLogs;
 455 │   return `
 456 │     <div class="screen feed-screen">
 457 │       <div class="screen-header">
 458 │         <button class="icon-btn" onclick="Router.back()"><span class="material-symbols-rounded">arrow_back</span></button>
 459 │         <h3>Collab Audit Trail</h3>
 460 │         <button class="icon-btn" onclick="Router.openDialog('D05')"><span class="material-symbols-rounded">delete_sweep</span></button>
 461 │       </div>
 462 │       <div class="timeline mt-3">
 463 │         ${logs.map(log => `
 464 │           <div class="timeline-item">
 465 │             <div class="timeline-dot"></div>
 466 │             <div class="timeline-content">
 467 │               <span class="timeline-time">${log.time}</span>
 468 │               <p class="timeline-text">${log.text}</p>
 469 │             </div>
 470 │           </div>
 471 │         `).join('')}
 472 │       </div>
 473 │     </div>
 474 │   `;
 475 │ };
````


**🧠 Sorotan Hafalan**

- 🧠 **8 layar** (S26–S33) dalam **475 baris**.
- 🧠 `renderS30` memakai `getSettleUpTotal()` — angka yang dijawab interceptor AI (5.2).
- 🧠 `renderS26` adalah tujuan navigasi tombol "Bersama" di `index.html` l.50.

---

## 🔁 LAMPIRAN C — REGENERASI, VERIFIKASI, & CAKUPAN DOKUMEN

### C.1 Cara Membangun Ulang Dokumen Ini

```bash
cd "/Volumes/ssd atha/rag"

# 1) Periksa naskah sumber + manifest (TIDAK menulis apa pun)
python3 doc/tools/build_listings.py --verify

# 2) Bangun doc/modul-uts.md dari doc/tools/modul-uts.src.md
python3 doc/tools/build_listings.py

# 3) Cek apakah doc/modul-uts.md sudah usang dibanding sumber
python3 doc/tools/build_listings.py --check

# 4) Bangun PDF (memakai Chromium/Chrome headless + CSS cetak)
python3 doc/tools/build_pdf.py
```

**Alur data (satu arah, tanpa edit manual):**

```
file asli proyek  ──┐
                    ├─► build_listings.py ─► doc/modul-uts.md ─► build_pdf.py ─► doc/modul-uts.pdf
modul-uts.src.md ───┘        (expand marker)      (markdown)        (cetak)         (PDF)
CODE_MANIFEST.txt ──┘
```

**Aturan penting:** `doc/modul-uts.md` adalah **artefak hasil build**. Jangan diedit langsung — setiap perubahan harus dilakukan di `doc/tools/modul-uts.src.md`, lalu dibangun ulang. Jika tidak, `--check` akan menandainya usang.

### C.2 Tiga Gerbang Verifikasi (`--verify`)

| # | Gerbang | Yang diperiksa | Syarat lulus |
|---|---|---|---|
| 1 | **Marker valid** | Setiap penanda kode menunjuk file yang ada **dan** terdaftar di manifest | 0 marker menggantung |
| 2 | **Sekali pakai** | Setiap entri manifest dipakai **tepat satu kali** | 26/26 entri terpakai |
| 3 | **Verbatim** | Buang semua gutter (`NNNN │ `) lalu `diff` dengan file asli | **0 baris berbeda** |

Gerbang ke-3 adalah inti jaminan modul ini: secara matematis membuktikan bahwa **tidak ada satu karakter pun** kode yang diubah, ditambah, atau dihilangkan.

**Cara kerja gutter** (dihitung `listing_common.py`):

```
GUTTER_WIDTH = 4                  # lebar nomor baris minimum
SEP = " │ "                       # pemisah
fence = max(backtick_run(file)) + 1, minimal 4
```

Artinya: file yang berisi blok pagar tiga-backtick di dalamnya (mis. `Modelfile`, `app.js`) otomatis dibungkus **4 backtick**, sehingga isi file tidak "membocorkan" pagar kode.

### C.3 File Proyek yang Tidak Dimuat (dan alasannya)

| File | Baris | Alasan tidak dimuat |
|---|---|---|
| `websitekeuangan-v2/styles.css` | 2.035 | Murni presentasi visual; tidak satu pun argumen modul bergantung padanya |
| `websitekeuangan-v2/components_overlays.js` | 982 | Template overlay/dialog (HTML statis) — tidak ada logika AI |
| `websitekeuangan-v2/screens_system.js` | 605 | Layar sistem/profil; tidak dirujuk Bagian 1–8 |
| `websitekeuangan-v2/screens_auth.js` | 331 | Layar login/daftar; alurnya sudah dijelaskan lewat `DuoAuth` di A.1 |
| `websitekeuangan-v2/admin.js` | 288 | Panel admin; hanya relevan untuk `handleSaveAiConfig` (sudah dibedah di 3.6) |
| `websitekeuangan-v2/layout.js` | 117 | Manajemen layout; perannya sudah dijelaskan di 3.8 l.207 |
| `vercel.json` | 8 | Konfigurasi deploy alternatif, tidak dipakai jalur Docker |

**Total tidak dimuat: 4.366 baris** (dari 10.708 baris kode proyek). Yang dimuat: **6.342 baris (59%)** — dipilih berdasarkan kriteria "disentuh langsung oleh argumen modul".

### C.4 Cara Menambahkan File Baru (1 baris)

1. Buka `doc/tools/CODE_MANIFEST.txt`.
2. Tambahkan satu baris:

```
websitekeuangan-v2/layout.js | javascript | A.11 | hl=1-20
```

3. Di `doc/tools/modul-uts.src.md`, tambahkan sub-bab dengan penanda kode untuk file tersebut.
4. Jalankan `python3 doc/tools/build_listings.py --verify` → harus lulus 3 gerbang.
5. Jalankan `python3 doc/tools/build_listings.py && python3 doc/tools/build_pdf.py`.

### C.5 Struktur Folder `doc/tools/`

| File | Fungsi |
|---|---|
| `CODE_MANIFEST.txt` | Daftar 26 file + bahasa + label + opsi sorot |
| `listing_common.py` | Utilitas bersama: baca manifest, hitung gutter, pilih fence, expand marker |
| `build_listings.py` | `--verify`, `--check`, dan build `doc/modul-uts.md` |
| `build_pdf.py` | Render markdown → HTML → PDF (Chromium headless) + nomor halaman |
| `modul-uts.src.md` | **Naskah sumber** (satu-satunya file yang diedit manusia) |

---

*Modul ini menggantikan versi 1.0 (`PANDUAN_PRESENTASI_DAN_BEDAH_KODE_LENGKAP.md`): semua rujukan baris telah diverifikasi ulang terhadap kode, seluruh 26 file ditampilkan utuh, dan setiap klaim teknis dapat dibuktikan dengan membuka halaman yang sama. Selamat belajar & sukses UTS! 🚀*
























