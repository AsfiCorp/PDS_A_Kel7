# Catatan Rencana Evolution RAG v4 — DuoAI Copilot

**Proyek:** DuoAI Copilot (DuoWallet Smart Ledger)  
**Fokus catatan:** 6 pekerjaan lanjutan — observability, persistensi data, upload KB, chunking OpenSearch, guardrail prompt, agentic AI  
**Tanggal:** 15 Desember 2026  
**Status:** Rencana — belum dieksekusi  
**Prasyarat baca:** `doc/laporan_progress_rag.md` (arsitektur RAG v3)

---

## 0. Konteks & Temuan Awal (kondisi saat catatan ini dibuat)

| # | Temuan | Bukti |
|---|---|---|
| T1 | OpenSearch `nala-academic-docs` hanya berisi **5 dokumen utuh** (1 per file `knowledge-base/*.md`), belum di-chunk. | `app/ingest.py:37-54` loop per file → `index_document(doc_id=filename, text=utuh)`. |
| T2 | Chunking v3 (`v3-breadcrumb-dedup`) hanya hidup di index **in-memory/cache**: 16 chunk md + 66 chunk JSONL = 82 chunk. | `_split_md`/`_split_jsonl` di `rag_engine.py:356-437`. |
| T3 | Data keuangan user ada di **state browser** (`DuoState` + `localStorage duowallet_v2_data_<userId>`, `duowallet_users`, `duowallet_session_user`, `duowallet_site_config`). Tidak ada DB aplikasi. | `websitekeuangan-v2/state.js:1078-1195`. |
| T4 | `DuoAuth` (users/session) dan `SiteConfig` juga `localStorage`; admin panel membaca data user via `adminReadStoredUser()`. | `state.js:806-815, 960-980`; `admin.js:4-14`. |
| T5 | Saat chat, `sysPrompt` dirakit **di browser** lalu langsung ke Ollama `/api/chat` — generation tidak tercatat Langfuse (hanya trace `rag-query`). | `app.js:2444-2483, 2505-2550`; `rag_engine.py:563-616`. |
| T6 | Tidak ada LangGraph/LangChain/tool-calling — arsitektur sekarang *prompt stuffing* (state disuntik ke prompt). | grep `langgraph | langchain | tool_calls` = 0 hasil. |
| T7 | OpenSearch Dashboards `:5601` alive (`DISABLE_SECURITY_DASHBOARDS_PLUGIN=true`) tapi **belum ada index pattern** untuk `nala-academic-docs` → tab Discover kosong. | `docker-compose.yml:111-123`. |
| T8 | Vision belum ada model terpasang (Ollama hanya `duoai-copilot`, `nomic-embed-text`, `llama3.2:3b`). Upload gambar sekarang = kirim ke `/rag/vision`. | `rag_engine.py:681-743`. |
| T9 | Sumber knowledge base sekarang **file `.md` di `knowledge-base/`** (bind-mount read-only), bukan upload via UI. | `docker-compose.yml:71`; `app/ingest.py` baca `os.listdir`. |
| T10 | RAM VM Docker 3.9 GB; disk internal (`/`) ~99% penuh, SSD eksternal 427 GiB bebas. | `free -m`; `df -h`. |

---

## 1. Index Pattern OpenSearch Dashboards

**Tujuan:** Tab *Discover* di `http://localhost:5601` menampilkan isi index `nala-academic-docs` (field `metadata.source`, `text`, `embedding`), dan bisa di-setup dari repo GitHub `AsfiCorp/PDS_A_Kel7` tanpa klik manual setiap fresh deploy.

**Status sekarang:** Dashboards hidup tanpa index pattern → Discover minta buat pattern.

**Rencana implementasi:**
1. Buat script idempotent `scripts/setup_dashboards.py` (stdlib only, ikut prinsip zero-dependency):
   - cek `GET http://localhost:5601/api/saved_objects/_find?type=index-pattern` dulu; skip bila sudah ada.
   - `POST /api/saved_objects/index-pattern/nala-academic-docs` dengan header `osd-xsrf: true`, body `{"attributes":{"title":"nala-academic-docs*"}}`.
   - set default index pattern via saved object `config` (endpoint `/api/opensearch-dashboards/settings`).
2. Tambahkan service one-shot `opensearch-dashboards-init` (`profiles: [opensearch]`) atau `docker/init-dashboards.sh` yang dipanggil setelah dashboards healthy.
3. Tambahkan langkah verifikasi di README / `doc/`:
   ```bash
   curl -s http://localhost:5601/api/saved_objects/_find?type=index-pattern
   ```
4. Fallback manual (operator):
   ```bash
   curl -s -X POST http://localhost:5601/api/saved_objects/index-pattern/nala-academic-docs \
     -H 'osd-xsrf: true' -H 'Content-Type: application/json' \
     -d '{"attributes":{"title":"nala-academic-docs*"}}'
   ```

**Kriteria selesai:** `GET /api/saved_objects/_find?type=index-pattern` mengembalikan 1 pattern `nala-academic-docs*`; Discover menampilkan 5 dokumen (lalu 82 setelah item 4).

### Prompt eksekusi (1)
```
Kerjakan item #1 "Index Pattern OpenSearch Dashboards" di doc/rencana_evolution_rag_v4.md.

Konteks: Dashboards 2.11.0 di :5601 tanpa security plugin (DISABLE_SECURITY_DASHBOARDS_PLUGIN=true),
index nala-academic-docs sudah ada (5 dokumen). Butuh script idempotent stdlib Python (tanpa pip)
agar setup bisa diulang dari repo GitHub AsfiCorp/PDS_A_Kel7.

Langkah:
1. Buat scripts/setup_dashboards.py: cek GET http://localhost:5601/api/saved_objects/_find?type=index-pattern,
   buat index-pattern "nala-academic-docs*" via POST /api/saved_objects/index-pattern/nala-academic-docs
   (header osd-xsrf: true), jadikan default via endpoint settings (/api/opensearch-dashboards/settings).
   Sertakan --url (default http://localhost:5601) dan perilaku skip-if-exists.
2. Integrasikan ke docker-compose.yml sebagai service one-shot opsional (profiles: [opensearch])
   atau ke docker/init-dashboards.sh; jangan ganggu startup compose normal.
3. Tambahkan catatan verifikasi + snippets curl di doc/rencana_evolution_rag_v4.md.
4. Verifikasi langsung: curl /api/saved_objects/_find?type=index-pattern → 1 pattern.
Jangan ubah rag_engine.py di item ini.
```

---

## 2. Pindahkan `state.js` ke DB

**Tujuan:** State keuangan user (`DuoState.data`: wallets, transactions, budgets, goals, bills, settleUpHistory, auditTrail) dan identitas (`DuoAuth` users/session, `SiteConfig`) pindah dari `localStorage` ke database server, sehingga:
- data tidak hilang saat ganti browser/device,
- RAG/agent bisa membaca data nyata (bukan disuntik dari browser),
- admin panel tidak lagi `adminReadStoredUser()` dari `localStorage`.

**Status sekarang:** Semua di `localStorage` key: `duowallet_v2_data_<userId>`, `duowallet_users`, `duowallet_session_user`, `duowallet_site_config`, `duowallet_v2_lang` (`state.js:649, 807, 965, 1181`).

**Opsi DB (constraint RAM 3.9 GB):**

| Opsi | Kelebihan | Kekurangan |
|---|---|---|
| **A. SQLite** (`sqlite3` stdlib Python) | Zero dependency, cocok 3.9 GB RAM, cepat, sesuai prinsip proyek | Single-writer; file harus di volume persisten |
| B. Postgres container baru | Kuat, JSONB | +RAM ~100–200 MB di VM mepet |
| C. MySQL | Umum di kampus | +RAM, tidak ada skema existing |

**Rekomendasi: Opsi A (SQLite)** — file `data/duowallet.db` di volume, akses lewat endpoint baru (stdlib `sqlite3`).

**Skema minimal:**
```sql
CREATE TABLE IF NOT EXISTS user_state (
  user_id TEXT PRIMARY KEY,
  data TEXT NOT NULL,            -- JSON serialized DuoState.data
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY, name TEXT, email TEXT, role TEXT,
  password_hash TEXT, created_at TEXT
);
CREATE TABLE IF NOT EXISTS app_config (
  key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT
);
```

**Rencana implementasi:**
1. Backend endpoint baru (di `rag_engine.py` Handler atau file `app/state_db.py`):
   - `GET /state/<user_id>` → `{data, updated_at}`
   - `PUT /state/<user_id>` body `{data}` → UPSERT (validasi JSON, guard ukuran ≤ 2 MB)
   - `GET/PUT /config` untuk SiteConfig; `GET/POST /users` untuk DuoAuth.
   Tambahkan routing di `do_GET`/`do_POST`/`do_PUT` yang sudah ada, ikut CORS header yang sudah ada.
2. Frontend `state.js`: ubah `initPersistence()`/`persist()` agar `fetch('/rag/state/<id>')` (async) lalu fallback ke `localStorage` jika API gagal. `persist()` → PUT (debounce 500 ms) + `localStorage` tetap sebagai cache fallback.
   - Catat: `initPersistence()` dipanggil saat login dan app mount — perlu handling state belum termuat (default `DataBible` sampai respons datang).
3. `DuoAuth.getUsers()/saveUsers()` → `/rag/users`; `SiteConfig` → `/rag/config`; sesi user tetap `localStorage` dulu.
4. `admin.js:4-14` (`adminReadStoredUser`) → pakai `fetch /rag/state/<userId>`.
5. Migrasi: saat `initPersistence()` pertama jika DB kosong dan `localStorage` ada, PUT data lama ke server (one-time).
6. Test: unit test Python untuk UPSERT/validasi + test JS untuk fallback.

**Kriteria selesai:** Ganti browser (incognito) setelah login → saldo/transaksi sama (dari DB). `localStorage` dihapus → data tetap kembali dari server.

### Prompt eksekusi (2)
```
Kerjakan item #2 "Pindahkan state.js ke DB" di doc/rencana_evolution_rag_v4.md.

Konteks: proyek 100% stdlib Python (lihat rag_engine.py, app/). VM Docker 3.9 GB RAM,
prinsip zero-dependency → pilih SQLite (sqlite3 stdlib), file data/duowallet.db.
State sekarang di websitekeuangan-v2/state.js: localStorage key duowallet_v2_data_<userId>,
duowallet_users, duowallet_session_user, duowallet_site_config.

Langkah:
1. Buat app/state_db.py (sqlite3, WAL mode): skema user_state, users, app_config;
   fungsi get_state/save_state/list_users/upsert_user/get_config/set_config, path dari env
   STATE_DB_PATH (default /app/data/duowallet.db); buat direktori & file otomatis.
2. Expose HTTP di rag_engine.py Handler: GET/PUT /state/<user_id>, GET /users, POST/PUT /users,
   GET/PUT /config; validasi JSON & ukuran; ikut CORS yang sudah ada.
   Tambahkan docker-compose volume ./data:/app/data (atau volume bernama).
3. Ubah websitekeuangan-v2/state.js:
   - initPersistence(): fetch GET /rag/state/<id>; jika 200 & valid pakai itu; jika 404 dan localStorage ada,
     PUT data lokal ke server (migrasi); fallback localStorage bila fetch gagal (jangan throw).
   - persist(): PUT /rag/state/<id> (debounce ~500ms) + tulis tetap ke localStorage.
   - DuoAuth.getUsers/saveUsers & SiteConfig.get/set → panggil endpoint /rag/users & /rag/config,
     tetap simpan cache di localStorage.
   - admin.js adminReadStoredUser → async fetch /rag/state/<userId>.
4. Tulis test: python -m unittest (tests/test_state_db.py) + node --check semua js.
5. Verifikasi manual: login, catat transaksi, buka incognito → data ada; stop server → fallback localStorage tetap jalan.
   Update status di doc/rencana_evolution_rag_v4.md.
```

---

## 3. Upload Knowledge Base di UI (bukan membaca dokumen via Vision)

**Tujuan:** Admin bisa upload file `.md` dari UI → file disimpan ke knowledge base → di-chunk → di-index ke OpenSearch, tanpa menaruh file manual di `knowledge-base/`. Vision (`/rag/vision`) tetap untuk gambar, **bukan** untuk membaca dokumen.

**Status sekarang:** KB = file di `knowledge-base/` (bind-mount `:ro`); upload gambar → `/rag/vision`; tidak ada endpoint upload dokumen; tidak ada UI upload KB.

**Rencana implementasi:**
1. Backend `POST /ingest` (stdlib `http.server` tanpa multipart → terima JSON `{filename, content}`, batasi 2 MB):
   - validasi ekstensi `.md`, sanitasi nama file (basename, regex `^[\w\.\- ]+\.md$`), cegah path traversal,
   - simpan ke `knowledge-base/` (ubah bind-mount jadi `:rw`),
   - tulis file → `_split_md` → embed → hapus dokumen lama ber-`_id` sama → insert chunk (lihat item 4) → return `{file, chunks, indexed: true}`.
   - `DELETE /ingest/<filename>` untuk hapus dokumen + doc di OpenSearch; `GET /ingest/files` untuk daftar file KB.
2. Guard akses: hanya role `admin_ai`/`super_admin` (header `X-DuoAI-User` atau token dari item 2); tanpa auth, batasi dari jaringan (nginx only) — dokumentasikan.
3. Frontend: tambah tab **Knowledge Base** di `admin.js`: input file `.md` (drag & drop), daftar dokumen dari `/rag/ingest/files`, tombol hapus.
   - Pakai `FileReader.readAsText()` (bukan vision) → kirim JSON ke `/rag/ingest`.
   - Tampilkan progress + jumlah chunk + error.
4. Jangan campur dengan `/rag/vision`: endpoint vision tetap hanya untuk gambar; pesan UI jelas beda tombol.
5. Update `docker-compose.yml`: `./knowledge-base:/app/knowledge-base:rw`.

**Kriteria selesai:** Admin upload `sop-baru.md` dari UI → muncul di `GET /rag/ingest/files` dan bisa di-retrieve via `/rag/query`; dokumen tidak lewat vision.

### Prompt eksekusi (3)
```
Kerjakan item #3 "Upload knowledge base di UI" di doc/rencana_evolution_rag_v4.md.

Konteks: rag_engine.py stdlib http.server; KB = ./knowledge-base (bind-mount ro di compose).
Vision (/rag/vision) khusus gambar, tidak boleh dipakai membaca dokumen.

Langkah:
1. rag_engine.py: tambah handler POST /ingest (JSON {filename, content}), DELETE /ingest/<filename>,
   GET /ingest/files. Validasi ekstensi .md, basename-only, <=2MB, path traversal ditolak.
   Simpan ke folder knowledge-base (tentukan kb_folder sama seperti build_index),
   lalu re-chunk + re-embed (pakai _split_md & embed_texts) dan update OpenSearch untuk dokumen itu
   (koordinasi dengan item #4 bila sudah ada; kalau belum, _id=filename sementara).
   Kembalikan {file, chunks, engine}.
2. docker-compose.yml: ubah mount ./knowledge-base:/app/knowledge-base:ro → :rw.
3. websitekeuangan-v2/admin.js: di tab AI admin tambah panel "Knowledge Base" dengan input file .md
   (FileReader.readAsText), daftar file dari GET /rag/ingest/files, tombol Hapus. Toast hasil.
   Tandai jelas ini terpisah dari upload gambar (vision).
4. Test: curl -X POST /rag/ingest dengan file uji, verifikasi /rag/query menemukan isinya;
   test file traversal ditolak; node --check admin.js.
5. Update status di doc/rencana_evolution_rag_v4.md.
```

---

## 4. Chunk masuk ke OpenSearch

**Tujuan:** OpenSearch `nala-academic-docs` berisi **chunk** hasil chunker v3 (breadcrumb + overlap), bukan dokumen utuh per file. Retrieval OpenSearch (`/rag/query` saat `engine: opensearch`) mengembalikan `source` ber-breadcrumb dan skor per chunk.

**Status sekarang (T1/T2):** `app/ingest.py:37-54` indexing per file utuh → 5 dokumen; index in-memory sudah 82 chunk (16 md + 66 JSONL) tapi tidak di-ingest ke OpenSearch.

**Rencana implementasi:**
1. Refactor `app/ingest.py`:
   - **Rekomendasi**: pindahkan `_split_md`/`_split_jsonl`/`_pack_blocks` ke `app/chunker.py` dan import dari `rag_engine.py` agar tidak circular.
   - tambah `ingest_chunks(...)`: untuk `.md` pakai `_split_md(text, filename)`; untuk `.jsonl` pakai `_split_jsonl`.
   - tiap chunk: `doc_id = f"{filename}#{i}"`, `embedding = embed(chunk["text"])`, `metadata = {"source": chunk["source"] (ber-breadcrumb), "file": filename, "chunk_index": i, "chunker": CHUNKER_VERSION, "chars": len(text)}`.
   - sebelum ingest, hapus dokumen lama (legacy `_id=filename` + `delete_by_query metadata.file=filename`) agar re-ingest idempotent.
   - pertahankan `ingest_documents` lama untuk kompatibilitas atau hapus setelah migrasi dikonfirmasi.
2. `rag_engine.py ingest_opensearch()` → panggil `ingest_chunks(...)`; pertahankan print jumlah chunk.
3. `app/vector_store.py`: cek mapping — `metadata.file` keyword; `metadata.source` text + `.keyword` ignore_above 256 (breadcrumb panjang tidak perlu di-aggregate).
4. Jalankan `docker exec duoai-rag python3 rag_engine.py --ingest-opensearch` → verifikasi:
   - `curl localhost:9200/nala-academic-docs/_count` → ~82 (16 md + 66 jsonl; atau 16 bila JSONL tidak masuk).
   - `/rag/query` → `sources` berisi `sop-cuti-akademik.md > ... > Langkah-langkah ...` + skor.
5. Dokumentasikan keputusan apakah `duoai_training_dataset.jsonl` (66 FAQ) ikut di-ingest ke OpenSearch (disarankan ya, agar paritas dengan in-memory 82).

**Catatan migrasi:** index lama (5 dokumen) harus dihapus per `_id` sebelum ingest; mapping `knn_vector` tetap kompatibel. Field `metadata` baru auto-add (dynamic mapping).

**Kriteria selesai:** `_count` OpenSearch = jumlah chunk (bukan 5); `sources` dari `engine: opensearch` memakai breadcrumb chunk; `--ingest-opensearch` dua kali berturut-turut tidak menduplikasi dokumen.

### Prompt eksekusi (4)
```
Kerjakan item #4 "Chunk masuk ke OpenSearch" di doc/rencana_evolution_rag_v4.md.

Konteks: app/ingest.py saat ini indexing utuh per file (doc_id=filename) → OpenSearch punya 5 dokumen.
Chunker v3 ada di rag_engine.py (_split_md, _split_jsonl, _pack_blocks; CHUNKER_VERSION=v3-breadcrumb-dedup).
Index OpenSearch: nala-academic-docs, mapping embedding knn_vector dim 768 nmslib cosinesimil.

Langkah:
1. Pindahkan fungsi chunker (_split_md, _split_jsonl, _pack_blocks, helper terkait) ke app/chunker.py;
   rag_engine.py mengimpor dari app.chunker (jaga nama & perilaku identik, jangan ubah logika chunking).
   Pastikan --chunk-eval dan build_index tetap menghasilkan 16 chunk md / 82 total seperti sebelumnya.
2. app/ingest.py: tambah ingest_chunks(...) yang untuk tiap file .md memakai _split_md, tiap chunk:
   doc_id=f"{filename}#{i}", metadata={source, file, chunk_index, chunker, chars}; JSONL duoai_training_dataset.jsonl
   lewat _split_jsonl (source ber-#category) → total 66 chunk. Sebelum ingest per file, hapus dokumen lama file tsb
   (legacy _id==filename + ids filename#* atau delete_by_query metadata.file).
   Pertahankan ingest_documents untuk kompatibilitas.
3. rag_engine.py ingest_opensearch(): panggil ingest_chunks, print total chunk. Jangan ubah perilaku /query /chat /health.
4. Jalankan docker exec duoai-rag python3 rag_engine.py --ingest-opensearch.
   Verifikasi: curl localhost:9200/nala-academic-docs/_count ≈ 82; curl -X POST localhost:8080/rag/query
   {"query":"syarat cuti akademik","top_k":3} → sources ber-breadcrumb.
   Jalankan ingest 2x → count tetap sama (idempotent).
5. Update status + catatan angka akhir di doc/rencana_evolution_rag_v4.md.
```

---

## 5. System prompt jadi tameng — jangan tembus ke RAG untuk pertanyaan tidak relevan

**Tujuan:** Pertanyaan di luar domain (mis. resep masakan, gosip, ramalan bintang) **ditolak sebelum menyentuh RAG/OpenSearch** — bukan setelah retrieval lalu LLM yang menolak. Hemat compute, hemat embedding call, dan trace Langfuse bersih.

**Status sekarang:** Guard `isOffDomainForAppOnly` hanya di frontend mode App-Only (`app.js:2428-2431`) — regex tetap. Untuk Full KB, RAG **selalu dipanggil** (`app.js:2446-2483`) lalu penolakan dilakukan oleh LLM di prompt (`app.js:2546-2547`). `app/rag_prompt.py` `SYSTEM_PROMPT` tidak punya guard klasifikasi.

**Rencana implementasi (2 lapis):**
1. **Lapis 1 — klasifikasi intent di backend sebelum retrieval** (`app/guard.py`):
   - fungsi `is_domain_query(q)` → cepat, tanpa LLM: lexicon domain (duowallet, keuangan, krs, cuti, presiden, kampus, sks, semester, dosen, dll) + regex out-of-domain; dengan unit test.
   - Tambah field respons: `{blocked: true, reason: "out_of_domain"}` pada `/query` dan `/chat` sebelum embed/k-NN; **tidak memanggil** span embed/knn; trace singkat `rag-query` tetap dibuat dengan metadata `blocked: true` agar audit ada.
2. **Lapis 2 — prompt tameng** (`app/rag_prompt.py`): perkuat `SYSTEM_PROMPT` dengan instruksi eksplisit + contoh penolakan; tambah `build_messages(question, context, allow_out_of_domain=False)`.
3. **Frontend**: `app.js:2446` — jika respons `blocked`, langsung tampilkan pesan penolakan tanpa call LLM.
4. **Observability**: trace `rag-query` yang di-block tetap created dengan metadata `blocked: true`, tanpa span embed/knn.
5. **Test**: query domain lolos; query out-of-domain → `blocked: true` tanpa memanggil embedding.

**Kriteria selesai:** `curl -X POST /rag/query -d '{"query":"resep nasi goreng"}'` → `{blocked: true}` tanpa span embed/knn; query domain tetap normal.

### Prompt eksekusi (5)
```
Kerjakan item #5 "System prompt jadi tameng — guard out-of-domain sebelum RAG" di doc/rencana_evolution_rag_v4.md.

Konteks: rag_engine.py /query & /chat selalu embed + k-NN (span embed-query, knn-search-*) untuk semua query;
aturan penolakan sekarang hanya di prompt frontend (app.js:2546) dan rules.md. Ingin guard di backend
sebelum retrieval untuk pertanyaan tidak relevan, dengan prompt tameng yang lebih ketat.

Langkah:
1. Buat app/guard.py: is_out_of_domain(query) berbasis lexicon domain (keuangan/duowallet/krs/cuti/presiden/kampus/
sks/semester/dosen + kata umum) + regex out-of-domain (resep masakan, gosip, ramalan, selebriti, dll);
   buat unit test lengkap (daftar in-domain & out-of-domain). Kata kunci sesuai isi knowledge-base/ dan rules.md.
2. rag_engine.py handler /query & /chat: sebelum query()/embed, panggil guard; bila out-of-domain return 200
   {blocked: true, reason: "out_of_domain"} (dan untuk /chat jangan panggil LLM); trace Langfuse tetap dibuat
   (rag-query/rag-chat) dengan metadata blocked=true, TANPA span embed/knn. Jangan break respons sukses yang ada.
3. app/rag_prompt.py: perkuat SYSTEM_PROMPT (tameng: tidak mengarang, wajib merujuk KONTEKS, tolak konsisten
   dengan template rules.md bila di luar domain/konteks kosong); tambah argumen opsional di build_messages.
4. websitekeuangan-v2/app.js: bila rData.blocked → langsung return pesan penolakan (pakai teks yang sudah ada
   di app.js:2546-2547 / mode app-only), tanpa call Ollama; jangan isi _lastChatMeta.sources.
5. Test: python -m unittest tests/test_guard.py; curl /rag/query out-of-domain → blocked true & log tanpa embed;
   curl /rag/query in-domain → tetap sources normal. node --check app.js.
   Update status di doc/rencana_evolution_rag_v4.md.
```

---

## 6. Gunakan LangGraph — jadikan Agentic AI

**Tujuan:** Mengubah orkestrasi chat dari "frontend rakit prompt → kirim ke Ollama" (prompt stuffing) menjadi **agen** yang direncanakan: StateGraph/LangGraph dengan node-node (router intent → retrieve → tools → generate → verifikasi), plus tool-calling (baca state user dari DB, cari KB, catat transaksi, cek saldo). Tool call & generation akhir tercatat di Langfuse.

**Status sekarang (T6):** Tidak ada LangGraph/LangChain; alur di `websitekeuangan-v2/app.js:2398-2900` (generateAiResponse) — RAG call → sysPrompt → `/api/chat`; aksi transaksi lewat parsing JSON dari jawaban model; interceptor deterministik di `app.js:2486-2500, 2743-2770`.

**Rekomendasi desain (bertahap, jangan big-bang):**
1. **Fase 1 — pindahkan generation ke backend dulu** (prasyarat item #5 & #4): `rag_engine.py` sudah punya `chat_answer()`; frontend tinggal POST `/rag/chat` dengan `messages`/`system` dan state user (dari DB item #2). Ini menutup gap observability (T5).
2. **Fase 2 — dependencies LangGraph**: `pip install langgraph` → ubah `docker/Dockerfile.rag` (image pakai pip, tidak lagi 100% stdlib — **catat trade-off**); definisikan `requirements.txt` (langgraph, langchain-core).
3. **State & nodes** (`app/agent.py`, `langgraph.graph.StateGraph`):
   - State: `{messages, user_id, query, intent, context, sources, tool_calls, answer, blocked}`
   - Node `classify` → in/out domain (pakai `app/guard.py` item #5) → bila out: `respond_block` → END.
   - Node `retrieve` → panggil `query(q)` (OpenSearch chunk, item #4) → context + sources.
   - Node `tools` (ToolNode/Ollama tools) → tools: `get_user_state(user_id)` (DB item #2), `search_kb(query)`, `record_transaction(params)`, `get_settle_up(user_id)` → **gantikan interceptor deterministik** app.js.
   - Node `generate` → panggil `chat_answer` (Ollama `duoai-copilot`; gunakan format `tools` di payload `/api/chat`; bila llama3.2:3b kurang andal, fallback ke pola JSON action yang sudah ada tapi dieksekusi backend).
   - Node `verify` → validasi jawaban berisi sumber/angka sesuai konteks; bila tidak, retry/fallback.
4. **Endpoint**: `POST /rag/agent` (body `{query, user_id, session_id, messages}`) → `{answer, sources, tools_used, blocked, trace_id}`. Frontend `generateAiResponse` memanggil `/rag/agent`; fallback ke alur lama jika endpoint tidak ada.
5. **Observability Langfuse**: seluruh node menghasilkan trace `agent-rag` dengan span `classify`, `retrieve`, `tool:get_user_state`, `generation llm-chat`, dsb.
6. **Tool calling di Ollama**: gunakan format `tools` di payload `/api/chat` (Ollama ≥0.4 mendukung tools); validasi argumen di backend.
7. **Test**: unit test node (mock LLM), integrasi `/rag/agent` untuk 3 skenario: pertanyaan saldo, pertanyaan KB, catat transaksi; test out-of-domain = tidak ada tool/retrieve.
8. **Dokumentasi**: update `doc/laporan_progress_rag.md` (arsitektur menjadi agentic), catat trade-off dependency, dan diagram alur.

**Risiko:** (a) RAM 3.9 GB — tambahan dependency Python ringan (langgraph), semua LLM tetap Ollama; (b) tool-calling llama3.2:3b bisa kurang andal → mitigasi: validasi argumen + fallback ke interceptor existing; (c) memecah prinsip zero-dependency → dokumentasikan, atau pilih opsi "mini agent" sendiri (state machine stdlib) bila pip tidak diinginkan — bandingkan di laporan.

**Kriteria selesai:** `/rag/agent` menjawab pertanyaan saldo dengan memanggil tool `get_user_state` (bukan dari prompt browser), pertanyaan KB lewat `retrieve`, catat transaksi lewat tool `record_transaction`, dan Langfuse menampilkan trace `agent-rag` dengan span per node.

### Prompt eksekusi (6)
```
Kerjakan item #6 "LangGraph + Agentic AI" di doc/rencana_evolution_rag_v4.md.

Prasyarat: item #2 (state di DB), #4 (chunk OpenSearch), #5 (guard) sudah/sedang jalan — periksa dulu apa yang sudah ada.
Konteks: alur sekarang di websitekeuangan-v2/app.js generateAiResponse (RAG /rag/query → sysPrompt → Ollama /api/chat);
aksi transaksi = JSON di teks → executeAiAction; interceptor deterministik di app.js:2486-2500, 2743-2770.

Langkah (bertahap, jangan big-bang):
FASE 1: pastikan /rag/chat dipakai frontend (atau /rag/chat menerima messages+system) sehingga generation Ollama tercatat di Langfuse.
  Tambah tools sebagai fungsi Python di app/tools.py (get_user_state, search_kb, record_transaction, get_settle_up)
  yang membaca DB item #2.
FASE 2: tambah requirements.txt (langgraph, langchain-core), update Dockerfile.rag (pip install -r requirements.txt);
  catat trade-off non-stdlib di doc. Buat app/agent.py dengan StateGraph:
   State {messages, user_id, query, intent, context, sources, tool_calls, answer, blocked}
   node classify (pakai app/guard.py) → respond_block atau retrieve → tools (ToolNode/Ollama tools API) →
   generate (chat_answer dengan context) → verify → END.
   Tool: get_user_state(user_id), search_kb(query), record_transaction(params), get_settle_up(user_id).
   Validasi argumen tool di backend; gunakan format tools Ollama /api/chat; jika llama3.2:3b kurang andal,
   fallback ke pola JSON action yang ada tapi dieksekusi backend.
   Observability: trace Langfuse "agent-rag" + span classify, retrieve, tool:<name>, generation llm-chat.
FASE 3: expose POST /rag/agent di rag_engine.py Handler (body {query,user_id,session_id,messages}) →
   {answer,sources,tools_used,blocked,trace_id}; ubah websitekeuangan-v2/app.js generateAiResponse mode hybrid memanggil
   /rag/agent (fallback ke alur lama bila gagal); ganti interceptor deterministik (app.js:2486-2500,2743-2770) dengan tool
   backend (atau panggil /rag/agent).
Test: unit test node (mock), integrasi /rag/agent 3 skenario (saldo, KB, catat transaksi), out-of-domain → tidak ada retrieve/tool;
   docker compose up -d --build rag; curl /rag/agent; cek trace di Langfuse UI (http://localhost:3000).
Update doc/laporan_progress_rag.md (arsitektur agentic + trade-off dependency). Update doc/rencana_evolution_rag_v4.md status.
```

---

## 7. Urutan Eksekusi & Dependensi

```
#1 Index Pattern Dashboards   (independen, cepat)
#2 state.js → DB (SQLite)      (independen, prasyarat #6 tools)
#3 Upload KB di UI             (butuh #4 untuk re-index chunk)
#4 Chunk → OpenSearch          (prasyarat #6 retrieve; independen dari #2/#3)
#5 Guard out-of-domain         (prasyarat #6 classify)
#6 LangGraph Agent             (butuh #2, #4, #5)
```

**Rekomendasi urutan:** 1 → 2 → 4 → 3 → 5 → 6.

**Checklist verifikasi global (setelah semua):**
- [ ] `curl -s localhost:5601/api/saved_objects/_find?type=index-pattern` → 1 pattern.
- [ ] Incognito: login → data keuangan user muncul (dari DB).
- [ ] Admin upload `sop-baru.md` → `/rag/query` menemukan; bukan lewat vision.
- [ ] `curl -s localhost:9200/nala-academic-docs/_count` → jumlah chunk (≈82), sources ber-breadcrumb.
- [ ] `curl -X POST /rag/query -d '{"query":"resep nasi goreng"}'` → `blocked: true` tanpa span embed/knn.
- [ ] `POST /rag/agent` `{"query":"berapa saldo saya"}` → memanggil tool `get_user_state`; trace `agent-rag` di Langfuse menampilkan span per node.

---

## 8. Catatan Risiko & Trade-off

| Item | Risiko utama | Mitigasi |
|---|---|---|
| #2 DB | VM RAM 3.9 GB; SQLite single-writer | SQLite WAL, satu proses rag; backup file db; batasi ukuran JSON |
| #3 Upload | Path traversal / file besar | Sanitasi basename + regex, limit 2 MB, hanya role admin; bind-mount rw |
| #4 Chunk OS | Duplikasi dokumen saat re-ingest; `metadata.source.keyword` ignore_above 256 | delete_by_query per file sebelum insert; simpan `metadata.file` keyword terpisah |
| #5 Guard | Lexicon miss (false block/allow) | Unit test daftar query; trace blocked utk audit; bisa upgrade ke classifier LLM kecil |
| #6 LangGraph | Menyalahi prinsip zero-dependency; tool-calling llama3.2:3b tidak selalu andal | requirements terpisah + dokumentasi; validasi argumen & fallback ke pola JSON; alternatif state machine stdlib |

---

*Catatan ini adalah rencana, bukan implementasi. Setiap prompt eksekusi di atas dapat dijalankan berurutan di Act mode.*
