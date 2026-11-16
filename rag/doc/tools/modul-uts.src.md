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

<!--CODE:rag_engine.py-->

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

<!--CODE:app/embeddings.py-->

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

<!--CODE:app/vector_store.py-->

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

<!--CODE:app/ingest.py-->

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

<!--CODE:docker-compose.yml-->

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

<!--CODE:docker/nginx.conf-->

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

<!--CODE:websitekeuangan-v2/app.js-->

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

<!--CODE:websitekeuangan-v2/desktop.js-->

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

<!--CODE:websitekeuangan-v2/index.html-->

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

<!--CODE:app/__init__.py-->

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

<!--CODE:websitekeuangan-v2/state.js-->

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

<!--CODE:generate_dataset.py-->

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

<!--CODE:test_modules_13_16.py-->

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

<!--CODE:test_inference_prompt.py-->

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

<!--CODE:tests/test_mode_guard.js-->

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

<!--CODE:doc/Modelfile-->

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

<!--CODE:docker/Dockerfile.rag-->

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

<!--CODE:docker/init-ollama.sh-->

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

<!--CODE:knowledge-base/duowallet-panduan.md-->

**📄 A.9b** — `knowledge-base/rules.md`

<!--CODE:knowledge-base/rules.md-->

**📄 A.9c** — `knowledge-base/presiden-indonesia.md`

<!--CODE:knowledge-base/presiden-indonesia.md-->

**📄 A.9d** — `knowledge-base/sop-pendaftaran-krs.md`

<!--CODE:knowledge-base/sop-pendaftaran-krs.md-->

**📄 A.9e** — `knowledge-base/sop-cuti-akademik.md`

<!--CODE:knowledge-base/sop-cuti-akademik.md-->

**🧠 Sorotan Hafalan**

- 🧠 **5 file, 91 baris** — sengaja ringkas agar retrieval presisi.
- 🧠 Filter App-Only mencari kata **`duowallet`** pada nama sumber → hanya `duowallet-panduan.md` yang lolos.
- 🧠 Menambah pengetahuan = **tambah file** di folder ini + restart RAG (bukan retrain).
- 🧠 `presiden-indonesia.md` hanya 10 baris tapi menjadi uji *constraint* paling tajam.

---

### A.10 `duoai_training_dataset.jsonl` (66 baris) — Dataset ChatML

**📌 Ringkasan.** 66 baris, **satu baris = satu dialog** ChatML. Setiap baris adalah objek JSON dengan `messages` (system/user/assistant) dan `category`. Baris-baris ini panjang (ratusan karakter) sehingga pada PDF akan *wrap* beberapa baris visual — namun **nomor baris asli tetap 1–66**.

**📄 Kode Lengkap `duoai_training_dataset.jsonl`**

<!--CODE:duoai_training_dataset.jsonl-->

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

<!--CODE:websitekeuangan-v2/screens_personal.js-->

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

<!--CODE:websitekeuangan-v2/screens_collab.js-->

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
























