# MODUL UTS — DuoAI Copilot: RAG + SLM On-Device
### Panduan Belajar Cepat: Bedah Baris-demi-Baris, Teknik Hafalan, & Kisi-Kisi per Role

---

## 📖 BAGIAN 0 — CARA MEMAKAI MODUL INI (WAJIB DIBACA 5 MENIT)

### 0.1 Legenda Ikon
| Ikon | Arti | Kapan Dipakai |
|---|---|---|
| 🧠 | **WAJIB HAFAL** | Angka, rumus, nama fungsi — penguji bisa tanya kapan saja |
| 💡 | **Analogi** | Cara cepat *ngerti konsep* pakai perbandingan sehari-hari |
| ⚠️ | **Jebakan Dosen** | Pertanyaan jebakan yang sering membeduk mahasiswa |
| 📏 | **Baris Kode Kunci** | Patokan letak kode di file (untuk bedah hidung) |
| 🔁 | **Kartu Kilat** | Latihan tanya-jawab singkat untuk hafalan |

### 0.2 Teknik Belajar "3L" (Lihat → Lafalkan → Latihan)
1. **Lihat alur dulu** (Bagian 2): pahami "1 pertanyaan berjalan lewat 7 stasiun apa saja". Jangan hafal kode dulu sebelum paham alur!
2. **Lafalkan angka & nama** (tabel berikon 🧠): hanya ±25 item — sisanya cukup paham.
3. **Latihan ucap** (Bagian 8 flashcards): ucapkan jawaban keras-keras tanpa lihat catatan.

### 0.3 Jadwal Belajar 3 Hari (untuk kelompok 4 orang)
| Hari | Target | Durasi |
|---|---|---|
| Hari 1 | Bagian 1–2 (peta sistem & alur) + Bagian 4 (konsep dasar) | 2 jam |
| Hari 2 | Bagian 3 (bedah file sesuai role masing-masing) + Bagian 5 (fitur baru) | 3 jam |
| Hari 3 | Bagian 6–7 (kisi-kisi role + Q&A) + Bagian 8 (flashcards) | 2 jam |

---

## 🗺️ BAGIAN 1 — PETA BESAR: 1 APLIKASI, 5 CONTAINER

### 1.1 Analogi Restoran 💡
Bayangkan DuoAI adalah sebuah **restoran**:

| Container | Peran Restoran | Port |
|---|---|---|
| `duoai-web` (Nginx) | **Pramusaji** — menerima pesanan pelanggan & antar ke meja yang tepat | 🧠 **8080** |
| `duoai-rag` (FastAPI/Python) | **Kepala gudang** — cari bahan/bumbu yang relevan di rak | 🧠 **8000** |
| `duoai-opensearch` | **Rak bumbu pintar** — simpan bahan & tahu mana yang mirip dengan pesanan | 🧠 **9200** |
| `duoai-opensearch-dashboards` | **CCTV gudang** — layar monitor isi rak (GUI browser) | 🧠 **5601** |
| `duoai-ollama` | **Koki** — masak jawaban dari bahan yang disodorkan | 🧠 **11434** |

**Mnemonic port "WAKO-D"**: **W**eb 8080 → **A**PI RAG 8000 → **K**atalog 9200 → **O**bservasi 5601 → **D**apur AI 11434.

### 1.2 Tabel Rute (siapa bicara ke siapa)
```
Browser pengguna
   │  http://localhost:8080
   ▼
[Nginx :8080] ──/api/*──► [Ollama :11434]  (inferensi model LLaMA 3.2)
   │            └─/rag/*─► [RAG Engine :8000] ──► [OpenSearch :9200]
   │                                │
   │                                └──► [Ollama :11434] (embedding nomic-embed-text)
   ▼
[OpenSearch Dashboards :5601]  (dibuka langsung oleh manusia via browser)
```
⚠️ **Jebakan dosen #1**: *"Kenapa browser tidak CORS error padahal ada 3 backend?"*
✅ **Jawab**: Karena semua request lewat **satu pintu port 8080 (same-origin)**. Nginx mem-proxy `/api/*` ke Ollama dan `/rag/*` ke RAG engine — browser menganggap semuanya satu domain.

⚠️ **Jebakan dosen #2**: *"Apa gunanya Dashboards kalau user tidak pakai?"*
✅ **Jawab**: Alat **debugging & monitoring** — cek kesehatan cluster (green/yellow/red), jumlah dokumen index, dan uji kueri k-NN langsung di Dev Tools.

---

## 🚉 BAGIAN 2 — ALUR HIDUP 1 PERTANYAAN: 7 STASIUN "GARIP-OF"

> Ini adalah **tulang punggung seluruh materi**. Kalau hafal 7 stasiun ini, 70% pertanyaan dosen bisa dijawab dengan menceritakan alur.

### Mnemonic 🧠: **G-A-R-I-P-O-F**
| # | Stasiun | Fungsi | Lokasi (📏) |
|---|---|---|---|
| **G** | **Guard** | Pre-guard regex: tolak topik terlarang sesuai mode | `app.js` ~l.1608 |
| **A** | **Ambil State** | Baca saldo, hutang, safe-to-spend dari `DuoState` | `app.js` l.1584–1595 |
| **R** | **RAG fetch** | POST `/rag/query` → konteks knowledge base | `app.js` l.1626–1660 |
| **I** | **Interceptor** | Jawaban deterministik hutang Dimas (tanpa AI!) | `app.js` l.1614–1666 |
| **P** | **Prompt assembly** | Susun system prompt + riwayat multi-turn | `app.js` l.1669–1777 |
| **O** | **Ollama infer** | POST `/api/chat` model `duoai-copilot` | `app.js` l.1749–1778 |
| **F** | **Fallback** | Regex parser offline jika Ollama mati | `app.js` l.1791–1900 |

### Cerita 1 Pertanyaan (hafalkan narasi ini) 💡
> Pengguna mengetik *"Beli baso aci 25rb pake gopay"*.
> 1. **G**: Bukan topik terlarang → lolos.
> 2. **A**: JS membaca saldo GoPay, anggaran, dan hutang Dimas terkini dari LocalStorage.
> 3. **R**: Query dikirim ke RAG engine → OpenSearch balas 5 potongan dokumen paling mirip.
> 4. **I**: Bukan pertanyaan hutang → dilewati.
> 5. **P**: System prompt disusun: identitas DuoAI + data saldo user + konteks RAG + 4 pesan riwayat chat terakhir.
> 6. **O**: Ollama memproses → keluar blok JSON `{"action":"record_transaction",...}`.
> 7. **F**: (Jika Ollama mati) regex lokal menangkap `25rb` + `gopay` → transaksi tetap tercatat!

### Kartu Kilat 🔁
- **Q**: Apa itu GARIP-OF? → **A**: 7 tahap pipeline chat DuoAI: Guard, Ambil state, RAG, Interceptor, Prompt, Ollama, Fallback.
- **Q**: Tahap mana yang tidak butuh AI sama sekali? → **A**: Interceptor (jawab hutang Dimas) dan Fallback (regex offline).
- **Q**: Kalau Ollama mati, apakah app error? → **A**: Tidak — graceful degradation, regex fallback (stasiun F) menangani.

---

## 🔬 BAGIAN 3 — BEDAH FILE BARIS-DEMI-BARIS (INTI MODUL)

> **Cara baca**: tabel di tiap sub-bab memetakan `Baris → Isi → Penjelasan untuk pemula`. Baris di luar tabel = kode pendukung (cukup paham garis besar).

### 3.1 `rag_engine.py` (327 baris) — Otak Retrieval

📏 **Baris 1–12 — Header & Dokumentasi**
| Baris | Isi | Penjelasan |
|---|---|---|
| 4 | `DuoAI RAG Engine — retrieval-augmented context` | Deklarasi tujuan file |
| 6 | `100% stdlib Python (tanpa pip)` | ⚠️ "Pakai LangChain?" → Tidak, murni stdlib agar ringan & mudah di-debug |
| 9–11 | `--serve / --selftest / --rebuild` | 3 mode operasi: nyalakan server, uji retrieval, paksa rebuild index |

📏 **Baris 13–26 — Import**
| Baris | Isi | Penjelasan |
|---|---|---|
| 13–21 | `hashlib, json, math, os, re, sys, time` + `ThreadingHTTPServer` | Semua bawaan Python. `ThreadingHTTPServer` = server yang melayani banyak request bersamaan |
| 23–26 | `sys.stdout.reconfigure(line_buffering=True)` | Log tercetak langsung (penting saat `docker logs`) |

📏 **Baris 31–42 — Konfigurasi Environment 🧠 WAJIB HAFAL**
| Baris | Variabel | Default | Kenapa |
|---|---|---|---|
| 31 | `OLLAMA_HOST` | `http://localhost:11434` | Alamat koki (server AI) |
| 32 | `EMBED_MODEL` | `nomic-embed-text` | 🧠 Model teks → vektor **768 dimensi** |
| 35 | `OPENSEARCH_INDEX` | `nala-academic-docs` | Nama rak index OpenSearch |
| 39 | `TOP_K` | 🧠 **5** | Ambil 5 dokumen termirip (dulu 3 — SOP panjang kalah tipis dari kalimat presiden) |
| 40 | `MAX_CHUNK` | 🧠 **800** | Maks karakter 1 chunk (~150–200 kata) |
| 41 | `BATCH` | 32 | 32 teks di-embed sekaligus (hemat waktu) |
| 42 | `CACHE` | `.rag_index_cache.json` | Cache vektor di disk — restart tanpa embed ulang |

📏 **Baris 54–82 — `_split_md()`: Chunking Pintar**
| Baris | Isi | Penjelasan |
|---|---|---|
| 59 | `re.match(r"^#{1,3} ", ln)` | Deteksi heading `#`/`##`/`###` → potong per seksi (Heading-Aware) |
| 72 | `if size + len(p) > MAX_CHUNK` | Paragraf melebihi 800 karakter → pecah ke potongan baru |
| 80 | `tag = f"{source} > {sec_title}"` | Label asal tiap chunk: `[presiden-indonesia.md > Presiden Ke-1]` |

💡 **Analogi chunking**: Fotokopi buku resep lalu gunting jadi kartu-kartu — satu kartu = satu resep utuh, bukan gunting acak per halaman.

📏 **Baris 85–104 — `_split_jsonl()`: Dataset ChatML → FAQ**
| Baris | Isi | Penjelasan |
|---|---|---|
| 97–99 | Ambil pesan `user` & `assistant` | Dari JSONL, ambil pasangan tanya-jawab |
| 102 | `text = f"[FAQ {cat}] Tanya: {u}\nJawab: {a}"` | Format kartu FAQ yang bisa dicari RAG |

📏 **Baris 117+ — `embed_texts()`: Batch Embedding**
| Baris | Isi | Penjelasan |
|---|---|---|
| 120 | `for i in range(0, len(texts), BATCH)` | Kirim 32 teks sekali POST `/api/embed` |
| (fallback) | per-item `/api/embeddings` | Endpoint batch gagal → turun ke mode satu-satu |

📏 **Endpoint HTTP Utama**
| Endpoint | Fungsi |
|---|---|
| `POST /rag/query` | 🔁 Q: Endpoint apa yang dipanggil frontend? → A: `POST /rag/query` body `{query, top_k}` |
| `GET /rag/health` | Cek kesehatan: index siap? OpenSearch hidup? |

⚠️ **Jebakan #3**: *"Skor similarity dua dokumen hampir sama (cosine cramping), solusinya?"*
✅ **Jawab**: Top-K dinaikkan 3 → **5** sehingga potongan SOP panjang tetap masuk konteks meski skornya bukan nomor 1.

### 3.2 `app/embeddings.py` (33 baris) — Jembatan ke Ollama Embedding

| Baris | Isi | Penjelasan |
|---|---|---|
| 8 | `def embed_text(text, base_url, model)` | 🧠 Fungsi utama: 1 teks → vektor 768-D |
| 13 | POST `/api/embed` | Endpoint **baru** (Ollama ≥ 0.1.26), body `{"model", "input"}` |
| 17–23 | `try ... except: pass` | Jika gagal → **diam-diam lanjut** ke fallback |
| 27 | POST `/api/embeddings` | Endpoint **lama**, body `{"model", "prompt"}` |

💡 **Analogi**: Menelepon nomor HP baru; kalau tidak aktif, langsung dial nomor lama — pelanggan tidak tahu perpindahan ini.
🔁 **Q**: Kenapa ada 2 endpoint embed? → **A**: Kompatibilitas versi Ollama lama/baru (graceful fallback).

### 3.3 `app/vector_store.py` (136 baris) — Klien OpenSearch k-NN

📏 **Baris 71–103 — `class VectorStore`: `ensure_index()`**
| Baris | Isi | Penjelasan |
|---|---|---|
| 78 | `client.head(...)` | Cek index sudah ada (HTTP HEAD, tanpa body) |
| 84 | `"knn": True` | 🧠 Aktifkan vector search di OpenSearch |
| 88–96 | mapping `embedding` | 🧠 `knn_vector`, dim **768**, engine **nmslib**, space **cosinesimil**, algo **HNSW** |

💡 **Analogi HNSW**: Peta rute ojek daring — lompat antar titik lewat "jalan tol berlapis", tidak cek semua rumah → O(log N).

📏 **Baris 105–120 — `index_document()`: Simpan 1 Dokumen**
| Baris | Isi | Penjelasan |
|---|---|---|
| 115 | `PUT /{index}/_doc/{doc_id}` | 🧠 **Idempotent**: doc_id = nama file → dijalankan 100× tidak duplikat, hanya menimpa |
| 116 | `params={"refresh": "true"}` | Paksa refresh segmen agar dokumen baru langsung bisa dicari |

📏 **Baris 122–136 — `search()`: k-NN Query**
| Baris | Isi | Penjelasan |
|---|---|---|
| 128–131 | `{"query":{"knn":{"embedding":{"vector": q, "k": k}}}}` | 🧠 Body k-NN: "cari k tetangga terdekat dari vektor pertanyaan" |
| 136 | `data.get("hits", {}).get("hits", [])` | Ambil daftar hasil dari response JSON |

### 3.4 `app/ingest.py` (55 baris) — Pipeline Ingestion (Module 14)

📏 **Alur `ingest_documents()` — 5 Langkah** 🧠
| # | Langkah | Baris | Penjelasan |
|---|---|---|---|
| 1 | `ensure_index` | 32 | Buat index jika belum ada |
| 2 | Loop file | 37–40 | Baca folder knowledge-base, skip file hidden (`.`) |
| 3 | `extract_text` | 14–22 | PDF (pypdf) atau teks biasa (.md/.txt) |
| 4 | `embed_text` | 44 | Teks → vektor 768-D via Ollama |
| 5 | `index_document` | 47–53 | Simpan `{text, embedding, metadata}` ke OpenSearch |

💡 **Analogi ingestion**: Stok bahan ke dapur: baca label (file) → timbang & foto (embed) → masukkan rak sesuai slot (index). Rak aman diisi ulang karena tiap bahan punya barcode (doc_id).

### 3.5 `docker-compose.yml` (101 baris) + `docker/nginx.conf` (49 baris)

📏 **docker-compose.yml — 5 Service**
| Service | Image | Port | Fungsi |
|---|---|---|---|
| `web` | nginx | 8080 | Pramusaji: proxy `/api`→ollama, `/rag`→rag |
| `rag` | python custom (`Dockerfile.rag`) | 8000 | RAG engine FastAPI |
| `ollama` | ollama/ollama | 11434 | Koki AI (LLaMA 3.2 3B) |
| `opensearch` | opensearchproject/opensearch | 9200 | Rak vektor (profile `opensearch`) |
| `opensearch-dashboards` | opensearchproject/dashboards | 5601 | Monitoring GUI |

| Baris kunci | Isi | Penjelasan |
|---|---|---|
| (opensearch env) | `plugins.security.disabled=true` | ⚠️ Matikan SSL/auth di lingkungan dev lokal saja |
| (profiles) | `--profile opensearch` | Laptop RAM kecil bisa jalankan app inti tanpa OpenSearch |
| (volume) | `ollama:/root/.ollama` | Persistensi model agar tidak unduh ulang |

📏 **nginx.conf — Dual-Priority Upstream (TRIK PENYELAMAT SIDANG)** 🧠
- **Prioritas 1**: Ollama **host** (GPU Apple Metal via `host.docker.internal:11434`) → 1–2 detik/respon.
- **Prioritas 2**: Ollama **container** (CPU) → fallback 45–120 detik.
💡 **Analogi**: Punya 2 koki — koki utama (GPU) & koki cadangan (CPU). Koki utama tidak masuk → koki cadangan otomatis masak.
⚠️ **Jebakan #4**: *"Kenapa tidak pakai Ollama di Docker saja?"* ✅ Docker Desktop macOS berjalan di VM terisolasi dari GPU Metal → performa CPU 13× lebih lambat (28.5 vs 2.1 token/detik).

### 3.6 `websitekeuangan-v2/app.js` (2014 baris) — Fokus `generateAiResponse()` (l.1579–1900)

Ini **file paling sering dibedah dosen**. Bedah mengikuti stasiun GARIP-OF:

📏 **Baris 1579–1589 — Kepala Fungsi & Ambil State**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1580 | `const q = userQuery.toLowerCase()` | Normalisasi huruf kecil agar regex konsisten |
| 1581–1583 | `lang`, `isId`, `isSu` | Deteksi bahasa UI (Indonesia/Sunda) |
| 1584–1586 | `pBal, cBal, debt` | Baca saldo pribadi, kas bersama, total hutang dari `DuoState` |
| 1587–1589 | `safeDaily, spentBudget, daysLeft` | 🧠 Data untuk state injection ke prompt |
| 1592–1595 | `currentUser, isDimas, partnerName` | Siapa login → aturan isolasi data pasangan |

📏 **Baris 1602–1606 — Toggle Engine (FITUR BARU)** 🧠
| Baris | Isi | Penjelasan |
|---|---|---|
| 1603 | `duoai_app_only` | Toggle lama: scope dokumen (Full KB ↔ App Only) |
| 1605 | `duoai_engine_mode` | **Toggle baru**: `'hybrid'` (default, RAG+Model) atau `'model_only'` |
| 1606 | `isRagActive = aiEngine !== 'model_only'` | Jika model_only → stasiun RAG (l.1626) dilewati total |

📏 **Baris 1608–1612 — Stasiun G: Pre-Guard**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1609 | Regex `/(cuti|krs|presiden|...)/i` | Daftar topik di luar aplikasi |
| 1610–1612 | `if (isAppOnly && isOffDomain)` | Tolak instan TANPA memanggil AI (hemat waktu & token) |

📏 **Baris 1614–1617 — Detektor Intent Hutang Dimas** 🧠
| Baris | Isi | Penjelasan |
|---|---|---|
| 1615 | Regex `/(hutang\s*dimas|tagih...)/i` | Tangkap "hutang dimas", "tagihan dimas", "piutang dimas", dll |
| 1616 | `q.includes('dimas') && (...'settle'...)` | Kombinasi longgar kedua |
| 1617 | `isDimas && ... 'abdi'` | Varian bahasa Sunda untuk user Dimas sendiri |

📏 **Baris 1626–1660 — Stasiun R: RAG Fetch**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1626 | `if (isRagActive)` | 🔁 Q: Kapan RAG dilewati? → A: Saat engine mode = `model_only` |
| 1633–1634 | `fetch('/rag/query', {...top_k: 5})` | Same-origin proxy, timeout 15 detik |
| 1644–1652 | filter `duowallet` | Mode App-Only: hanya izinkan chunk `duowallet-panduan.md`, buang chunk ber-"cuti/krs/presiden" |
| 1659 | `catch (e) { /* abaikan */ }` | RAG offline ≠ error fatal — lanjut tanpa konteks |

📏 **Baris 1662–1666 — Stasiun I: Interceptor Deterministik** 🧠
| Baris | Isi | Penjelasan |
|---|---|---|
| 1662 | `if (isAskingDimasDebt)` | 🔁 Q: Kenapa hutang Dimas tidak diserahkan ke AI? → A: Angka harus 100% presisi — JS membaca `DuoState.getSettleUpTotal()` langsung; AI bisa halusinasi angka |
| 1663–1665 | 3 cabang bahasa | Sunda (`sambetan`) / Indonesia / Inggris — jawaban mati dengan angka dari state (Rp 320.000) |

📏 **Baris 1669–1727 — Stasiun P: System Prompt Assembly**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1671+ | `if (isAppOnly) {...} else {...}` | Dua template: App-Only (strict) vs Full KB |
| ~1681–1695 | Identitas + saldo + privasi | Dynamic State Injection: data keuangan real-time disuntik ke teks prompt |
| ~1717–1719 | **Anti-robotic** (FITUR BARU) | 🧠 Ban kalimat pembuka "Menurut informasi di Knowledge Base..." → jawab lugas & natural |
| ~1720 | **Negative constraint guard** (FITUR BARU) | 🧠 "Presiden 1–7" = berhenti di Jokowi, DILARANG sebut Prabowo (ke-8) |
| ~1721 | **Dual-query guard** (FITUR BARU) | Pertanyaan ganda ("presiden saat ini dan yang kedua") wajib dijawab KEDUANYA benar |
| ~1725 | `sysPrompt += ragContext` | Konteks RAG ditempel di akhir system prompt |

📏 **Baris 1729–1745 — Multi-Turn Memory (FITUR BARU)** 🧠
| Baris | Isi | Penjelasan |
|---|---|---|
| 1730 | `chatMessages = [{role:'system',...}]` | Wadah pesan; elemen pertama selalu system |
| 1732–1734 | `filter(...).slice(-4)` | Ambil **4 pesan terakhir** `DuoState.aiChatHistory` (buang placeholder `'...'` & sapaan default) |
| 1736–1740 | map role user/assistant | Riwayat → format pesan Ollama |
| 1743–1744 | guard pesan terakhir | Pastikan `userQuery` baru selalu jadi pesan terakhir |

💡 **Analogi multi-turn**: Dulu AI seperti pelayan **amnesia** — tiap pertanyaan dianggap orang baru. Sekarang diberi "notes" 4 kalimat terakhir, jadi paham "lanjut bicara" tanpa hafal seluruh sejarah.
🔁 **Q**: Kenapa hanya 4 pesan? → **A**: Anggaran token! Model 3B context window terbatas; 4 pesan ringan & cukup untuk 95% pertanyaan tindak lanjut.

📏 **Baris 1747–1778 — Stasiun O: Panggil Ollama**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1748 | `setTimeout(() => ctrl.abort(), 120000)` | Timeout abort 120 detik |
| 1753–1758 | `messages: chatMessages` | 🧠 Kirim [system, ...riwayat, user baru] — bukan lagi cuma 2 pesan |
| 1757 | `temperature: 0.1` | 🧠 Deterministik — wajib untuk domain finansial |
| 1766+ | Parsing JSON action | Ekstrak blok ```json```, `JSON.parse()`, validasi, `executeAiAction(act)` |

📏 **Baris 1791–1900 — Stasiun F: Offline Regex Fallback**
| Baris | Isi | Penjelasan |
|---|---|---|
| 1792–1794 | Deteksi intent | Regex: pengeluaran (`beli|jajan|bayar`), collab (`split|patungan`), income (`gaji|bonus`) |
| 1800–1815 | Parse nominal | `25rb`→25000, `1.5jt`→1500000, `25k`→25000 |
| 1818–1821 | Parse wallet | `bca`→`w_bca`, `cash`→`w_cash`, `kas bersama`→`w_joint_bca` |
| 1824–1833 | Parse merchant | Buang kata sisa → "Baso Aci" |
| 1836+ | Kategori otomatis | `grab|gojek`→Transport, `indomaret`→Groceries, `pln|pulsa`→Bills |

### 3.7 `websitekeuangan-v2/desktop.js` (537 baris) — Toggle UI
| Bagian | Isi | Penjelasan |
|---|---|---|
| Handler scope | `duoai_app_only` | Toggle lama: Full KB ↔ Khusus DuoWallet |
| **Handler engine** 🧠 | `duoai_engine_mode` | Toggle baru: **Hybrid (RAG)** ↔ **Model Only** — persist di localStorage |
| Sinkron label | "RAG Aktif" / "Model Only" | Update badge di header chatbox setelah toggle |

### 3.8 `websitekeuangan-v2/index.html` (216 baris)
- Elemen toggle engine (desktop & mobile) → event → handler `desktop.js`.
- 🔁 Q: Kenapa ada 2 versi tombol? → A: Layout responsif desktop vs mobile, state localStorage yang sama.

### 3.9 File Pendukung (cukup paham 1 kalimat)
| File | Peran 1 Kalimat |
|---|---|
| `state.js` | Otak data (DuoState): dompet, transaksi, hutang + persist ke localStorage |
| `knowledge-base/*.md` | 5 dokumen sumber RAG: presiden, KRS, cuti, rules, duowallet-panduan |
| `generate_dataset.py` | Generator 66 dialog ChatML untuk benchmark |
| `duoai_training_dataset.jsonl` | Dataset latih JSONL (1 baris = 1 dialog) |
| `doc/Modelfile` | Resep model `duoai-copilot`: base LLaMA 3.2 3B + system prompt + temp 0.1 |
| `test_modules_13_16.py` | Unit test pipeline ingestion → search → response |

---

## 📐 BAGIAN 4 — KONSEP & RUMUS INTI (WAJIB PAHAM SEMUA ROLE)

### 4.1 RAG vs Fine-Tuning (Pertanyaan Wajib Muncul) 💡
- ⚠️ **Dosen**: *"Kenapa tidak fine-tuning saja?"*
- ✅ **Jawab**: *"Fine-tuning itu seperti menyuruh calon dokter **menghafal** jutaan jadwal piket dengan sekolah berbulan-bulan — mahal, dan begitu jadwal berubah harus sekolah ulang. RAG itu **ujian open-book**: AI sudah bisa menalar bahasa, saat ujian kita taruh SOP & saldo terbaru di hadapannya. Fakta bisa diupdate 0 detik retrain — cukup index dokumen baru."*

### 4.2 Lexical (BM25/LIKE) vs Semantic (k-NN)
| Aspek | BM25 / SQL LIKE | k-NN Vector Search |
|---|---|---|
| Cocokkan apa? | **Huruf** persis | **Makna** (vektor 768-D) |
| "biaya kuliah" vs "uang pangkal"? | ❌ Tidak cocok | ✅ Cocok (mirip makna) |
| Kekuatan | Akronim/kode unik (`KRS-2024`) | Pertanyaan natural |

### 4.3 Rumus Cosine Similarity & Teorema Unit-Vector 🧠
$$\cos(\theta) = \frac{A \cdot B}{\|A\| \, \|B\|}$$
- Skor 1 = arah sama persis; 0 = tidak berhubungan.
- 🧠 **Teorema**: `nomic-embed-text` menghasilkan **unit-vector** (‖A‖=‖B‖=1), sehingga **Cosine, L2, dan Dot Product menghasilkan RANKING identik** — pilih metrik apa pun, urutan hasil sama.
- 💡 **Analogi**: Vektor seperti **jarum kompas arah makna**. Cosine mengukur sudut antar jarum, bukan panjangnya.

### 4.4 Rumus Safe-to-Spend 🧠 (Role DA wajib hafal mati)
$$\text{Safe-to-Spend/hari} = \frac{\text{Total Saldo} - \text{Alokasi Dana Darurat \& Pagu Tagihan}}{\text{Jumlah Hari Tersisa Bulan Ini}}$$
💡 **Analogi**: Sisa makanan di kulkas dibagi rata untuk sisa hari bulan ini — biar tidak kehabisan sebelum gajian.

### 4.5 Angka-Angka Kunci Se-Sistem 🧠 (kartu hafalan pusat)
| Angka | Arti |
|---|---|
| **768** | Dimensi vektor `nomic-embed-text` |
| **800** | MAX_CHUNK karakter |
| **5** | TOP_K dokumen |
| **32** | BATCH embedding |
| **3B / 4-bit** | LLaMA 3.2 3B kuantisasi Q4_K_M (~2GB RAM) |
| **0.1** | Temperature inferensi (deterministik) |
| **0.9** | top_p di Modelfile |
| **4** | Jumlah pesan riwayat multi-turn |
| **120s / 15s** | Timeout Ollama chat / RAG fetch |
| **28.5 vs 2.1** | Token/detik GPU Metal vs CPU Docker (13×) |
| **Rp 320.000** | Hutang Dimas dari state (via `getSettleUpTotal()`) |

### 4.6 Metrik Evaluasi
- **Recall@5**: % dokumen jawaban benar masuk 5 teratas (dicapai 100% di dataset uji).
- **Action Exact Match (EM)**: akurasi parameter JSON (nominal/kategori/wallet) >95%.
- **TTFT (Time to First Token)**: latency token pertama (~350ms GPU Metal).

---

## ⭐ BAGIAN 5 — FITUR TERBARU (PEMBEDA NILAI KELOMPOK KALIAN)

> ⚠️ Dosen paling suka bertanya *"apa modifikasi kalian?"* — 4 fitur ini jawabannya. Hafalkan **masalah → solusi → hasil** untuk tiap fitur.

### 5.1 Engine Toggle: Hybrid (RAG) ↔ Model Only 🧠
- **Masalah**: Perlu membuktikan kontribusi RAG vs model murni saat demo.
- **Solusi**: Kunci `duoai_engine_mode` di localStorage; `'model_only'` melompati fetch `/rag/query` (baris 1606 & 1626 di `app.js`).
- **Hasil**: Bisa demo A/B langsung — "dengan RAG jawab akurat, tanpa RAG bisa keliru".

### 5.2 Interceptor Deterministik Hutang Dimas 🧠
- **Masalah**: Model 3B kadang halusinasi angka hutang (menjawab Rp 100rb padahal Rp 320rb).
- **Solusi**: Regex deteksi intent (l.1614–1617) → jawaban LANGSUNG dari `DuoState.getSettleUpTotal()`, 3 bahasa (id/su/en) — AI tidak dilibatkan sama sekali (l.1662–1666).
- **Hasil**: Akurasi 100% untuk data finansial kritis.
- 💡 **Analogi**: Kasir restoran tidak menanyakan koki untuk harga menu — harga sudah tertulis di daftar menu (state).

### 5.3 Multi-Turn Memory (4 Pesan Terakhir) 🧠
- **Masalah**: Payload lama hanya `[system, user]` → AI amnesia, tidak paham "kalau yang kedua tadi siapa?".
- **Solusi**: `DuoState.aiChatHistory.filter(...).slice(-4)` disuntik sebelum pesan baru (l.1729–1745).
- **Hasil**: Percakapan lanjutan ("lanjutkan", "yang kedua saja") dipahami benar.

### 5.4 Anti-Robotic + Constraint Guards di Prompt 🧠
- **Masalah**: (a) Jawaban berbau kaku "Menurut informasi di Knowledge Base..."; (b) minta presiden 1–7 tetap keluar nomor 8 (pattern-completion bias); (c) pertanyaan ganda dijawab salah pasangan.
- **Solusi**: 3 direktif baru di system prompt (l.1717–1721): ban boilerplate, negative constraint ("DILARANG KERAS sebut presiden ke-8"), dual-query guard.
- **Hasil** (teruji live): *"urutkan presiden 1–7"* → berhenti tepat di Jokowi; *"presiden saat ini dan yang kedua"* → "Prabowo Subianto. Presiden kedua Soeharto."

---

## 🎯 BAGIAN 6 — MATRIKS HAFALAN PER ROLE (SIAPA HAFAL APA)

> **Aturan anti-bingung**: Setiap orang hafal **3 hal**: (1) tabel angka pusat (Bagian 4.5 — semua role), (2) alur GARIP-OF (semua role), (3) kolom khusus role di bawah. **Jangan hafal kolom role lain** — cukup paham garis besarnya.

### Tabel Silang "Siapa Hafal Apa"
| Materi | DA | DS | DE | MLE |
|---|---|---|---|---|
| Angka pusat (4.5) | ✅ | ✅ | ✅ | ✅ |
| Alur GARIP-OF | ✅ | ✅ | ✅ | ✅ |
| Rumus Safe-to-Spend & logika split-bill | ✅ hafal mati | paham | paham | paham |
| Chunking, embedding, k-NN, cosine | paham | ✅ hafal mati | ✅ hafal mati | paham |
| Docker, nginx proxy, port, LocalStorage | paham | paham | ✅ hafal mati | paham |
| Modelfile, temperature, benchmark TTFT | paham | ✅ hafal mati | paham | ✅ hafal mati |
| Interceptor hutang + toggle engine (Bagian 5) | ✅ (demo UI) | ✅ (prompt) | ✅ (state/localStorage) | ✅ (inferensi) |

### 6.1 🟢 DATA ANALYST (DA) — "Juru Bicara Bisnis"
**File wajib kuasai**: `PANDUAN_PENGGUNA.md`, `screens_personal.js`, `screens_collab.js`, `desktop.js` (UI toggle)
**Hafalan khusus** 🧠:
1. Rumus Safe-to-Spend (4.4) + cara jelasnya pakai analogi kulkas.
2. 6 kategori anggaran: *Food & Drinks, Transport, Bills & Utilities, Groceries, Entertainment, Shopping*.
3. Logika settle-up: hitung selisih bersih (net debt) → **1× transfer**, bukan bolak-balik.
4. SUS (System Usability Scale): 10 pertanyaan baku, target skor >75 (grade B+).
5. Demo toggle: Hybrid ↔ Model Only = bukti kontribusi RAG ke pengguna.

**3 pertanyaan pembantaian khas DA** ⚠️
1. *"Apa bukti Safe-to-Spend efektif?"* → ✅ *"Diproyeksikan langsung ke kartu dashboard & prompt AI; saat user tanya beli X, sistem hitung apakah kuota harian jadi minus."*
2. *"Kenapa SUS, bukan survei biasa?"* → ✅ *"SUS standar global, validitas teruji puluhan tahun — skor kami bisa dibandingkan tolok ukur industri objektif."*
3. *"Kenapa split 50:50?"* → ✅ *"Default sederhana untuk pasangan muda; sistem siap persentase kustom."*

### 6.2 🔵 DATA SCIENTIST (DS) — "Arsitek Otak AI"
**File wajib kuasai**: `Modelfile`, `generate_dataset.py`, `duoai_training_dataset.jsonl`, sistem prompt di `app.js` (l.1669–1727)
**Hafalan khusus** 🧠:
1. Struktur ChatML: 3 peran `system`/`user`/`assistant` (JSONL: 1 baris = 1 dialog).
2. Modelfile: `temperature 0.1` (deterministik), `top_p 0.9` (variasi kosakata), `stop "<|eot_id|>"` (stop giliran LLaMA-3).
3. 3 direktif prompt baru (Bagian 5.4): anti-robotic, negative constraint, dual-query guard.
4. Metrik: Recall@5 (100%), Action EM (>95%), 66 dialog dataset sintetis.
5. Teknik Dynamic State Injection: saldo real-time disuntik ke system prompt (bukan ke training).

**3 pertanyaan pembantaian khas DS** ⚠️
1. *"Kenapa model 3B, bukan 7B/70B?"* → ✅ *"On-device: RAM ~2GB (4-bit), >25 token/detik di laptop biasa, penalaran instruksi tetap memadai + fallback deterministik."*
2. *"Temperature kenapa 0.1?"* → ✅ *"Domain finansial butah kepatuhan angka & format JSON, bukan kreativitas."*
3. *"Bagaimana mencegah halusinasi jawaban?"* → ✅ *"3 lapis: RAG grounding, interceptor deterministik untuk angka kritis, prompt memaksa rujuk konteks."*

### 6.3 🟠 DATA ENGINEER (DE) — "Penjaga Pipa Data"
**File wajib kuasai**: `rag_engine.py`, `app/vector_store.py`, `app/ingest.py`, `docker-compose.yml`, `nginx.conf`, `state.js`
**Hafalan khusus** 🧠:
1. Pipeline ingestion 5 langkah (Bagian 3.4) + analogi stok bahan.
2. Chunking: heading-aware → pecah paragraf >800 karakter + label `[file > seksi]`.
3. Idempotency: `PUT /_doc/{filename}` + `refresh=true` → jalan berulang tanpa duplikat.
4. 3 lapis ketahanan (fault-tolerance): OpenSearch → cache `.rag_index_cache.json` → regex frontend.
5. 5 port & rute proxy: 8080→(`/api`→11434, `/rag`→8000), 9200 internal, 5601 GUI.
6. LocalStorage: persist 0ms, offline-first, data tetap ada walau tab ditutup.

**3 pertanyaan pembantaian khas DE** ⚠️
1. *"Kalau OpenSearch mati mendadak?"* → ✅ *"Fallback ke cache in-memory `.rag_index_cache.json`; cosine dihitung lokal — user tidak pernah lihat crash."*
2. *"Ingestion dijalankan 2×, dobel dong?"* → ✅ *"Tidak — doc_id = nama file, PUT menimpa (idempotent)."*
3. *"Kenapa LocalStorage, bukan PostgreSQL?"* → ✅ *"Prototipe offline-first: latensi 0ms, tanpa server DB, privasi data tetap di perangkat user."*

### 6.4 🔴 ML ENGINEER (MLE) — "Operator Mesin Inferensi"
**File wajib kuasai**: `docker/init-ollama.sh`, `doc/Modelfile`, `laporan_benchmark_model.md`, fallback `app.js` (l.1791–1900)
**Hafalan khusus** 🧠:
1. Benchmark: GPU Metal **28.5 tok/s (TTFT ~350ms)** vs CPU Docker **2.1 tok/s (TTFT ~12.8s)** → 13×.
2. Dual-priority upstream nginx: host GPU dulu → container CPU fallback.
3. Perintah ops: `curl :11434/api/tags` (cek model), `ollama list` di container.
4. Timeout & abort: chat 120s, RAG 15s; kegagalan → regex fallback.
5. Kuantisasi **Q4_K_M** → RAM ~2GB; context window LLaMA 3.2 = 8.192 token.

**3 pertanyaan pembantaian khas MLE** ⚠️
1. *"User RAM 4GB bisa jalan?"* → ✅ *"Ya — 3B 4-bit ~2GB RAM; kalau OpenSearch berat, jalankan tanpa profile opensearch (fallback cache aktif)."*
2. *"Kenapa Ollama host lebih cepat dari container?"* → ✅ *"Docker Desktop macOS terisolasi dari GPU Metal (VM Linux) — 13× lebih lambat, makanya dual-upstream."*
3. *"Latency paling buruk seburuk apa?"* → ✅ *"Timeout 120s lalu degrade ke parser regex — transaksi tetap tercatat, user tidak lihat error."*

---

## 💬 BAGIAN 7 — BANK Q&A SIDANG TERKURASI (20 TERBAIK)

> Format ringkas agar mudah hafal. Jawaban maksimal 2-3 kalimat — ucapkan dengan percaya diri.

**Konsep RAG & Model**
1. *"Apa itu RAG dalam 1 kalimat?"* → Retrieval-Augmented Generation: ambil dokumen relevan dulu (OpenSearch), baru AI menyusun jawaban berdasarkan konteks itu.
2. *"Modelnya belajar dari mana?"* → LLaMA 3.2 3B pretrained publik; pengetahuan lokal disuntik via RAG + state injection, bukan retraining.
3. *"Kenapa tidak LangChain?"* → Zero-dependency stdlib Python: ringan, transparan baris-per-baris, tidak kena breaking changes framework.

**Infrastruktur**
4. *"Sebutkan 5 container & portnya!"* → Web-Nginx 8080, RAG 8000, OpenSearch 9200, Dashboards 5601, Ollama 11434.
5. *"CORS gimana?"* → Same-origin via nginx: semua lewat 8080, proxy ke backend.
6. *"Security OpenSearch?"* → `plugins.security.disabled=true` khusus dev lokal; jaringan privat antar container Docker.

**Data & Retrieval**
7. *"Ukuran chunk kenapa 800?"* → ~150–200 kata: cukup utuh satu pasal SOP, hemat token (5 chunk ~1.000 dari 8.192 token context).
8. *"Top-K kenapa 5?"* → Antisipasi cosine cramping: dokumen SOP panjang tetap masuk meski skor bukan tertinggi.
9. *"HNSW itu apa?"* → Graf berlapis untuk k-NN aproksimasi — pencarian O(log N), skalabel ke ratusan ribu dokumen.
10. *"Idempotency ingestion?"* → doc_id = nama file + PUT: jalan 100× hasilnya tetap 1 set dokumen.

**AI Copilot & Frontend**
11. *"Bagaimana AI tahu saldo user?"* → Dynamic State Injection: saldo/hutang/safe-to-spend disuntik ke system prompt tiap request.
12. *"Output AI bentuknya apa?"* → Blok JSON action (`record_transaction`/`record_collab_expense`/`record_income`) → diparse & dimutasi ke DuoState.
13. *"Format nominal gaul didukung?"* → Ya: `25rb/25k/25.000/1.5jt` di-parse fallback & model.
14. *"Bahasa Sunda?"* → UI 3 bahasa (id/su/en); dataset sintetis memuat dialog Sunda; interceptor hutang pun 3 bahasa.
15. *"Hutang Dimas kenapa tidak dijawab AI?"* → Interceptor deterministik: angka dari state langsung — akurasi 100%, anti-halusinasi.

**Fitur Baru (poin nilai plus)**
16. *"Modifikasi terbaru kalian?"* → 4 fitur: engine toggle hybrid/model-only, interceptor hutang deterministik, multi-turn memory 4 pesan, prompt guards anti-robotic & anti-overflow.
17. *"Buktikan multi-turn bekerja!"* → Demo: tanya "presiden ke-2 siapa?" lalu "terus yang sekarang?" — AI paham konteks tanpa sebut ulang.
18. *"Kenapa cuma 4 pesan riwayat?"* → Budget token model 3B — 4 pesan cukup untuk 95% tindak lanjut tanpa membebani context.
19. *"Model-only vs hybrid bedanya apa di praktik?"* → Hybrid: fakta dokumen akurat via RAG. Model-only: lebih cepat (skip fetch) tapi bisa keliru soal dokumen internal.
20. *"Kalau diberi 1 bulan lagi?"* → Hybrid search RRF (BM25+kNN), cross-encoder reranker, dan multi-user realtime sync.

---

## 🃏 BAGIAN 8 — KARTU KILAT (FLASHCARDS) & CHEAT SHEET 1 HALAMAN

### 8.1 Flashcards Alur & Konsep 🔁
| Q (tutup kolom kanan!) | A |
|---|---|
| 7 stasiun pipeline chat? | **GARIP-OF**: Guard, Ambil state, RAG, Interceptor, Prompt, Ollama, Fallback |
| 5 container + port? | Web 8080, RAG 8000, OpenSearch 9200, Dashboards 5601, Ollama 11434 |
| RAG = ? | Open-book exam: retrieval dulu, generate kemudian |
| Chunking strategy? | Heading-aware + pecah >800 karakter, label `[file > seksi]` |
| Dimensi embedding? | 768 (nomic-embed-text) |
| TOP_K & alasannya? | 5 — antisipasi cosine cramping |
| 3 metrik distance identik karena? | Unit-vector ‖A‖=1 → cosine, L2, dot ranking sama |
| Temperature & top_p? | 0.1 & 0.9 |
| Stop token LLaMA-3? | `<|eot_id|>` |
| Idempotency lewat apa? | `PUT /_doc/{filename}` + `refresh=true` |
| 3 lapis fault-tolerance? | OpenSearch → cache JSON → regex frontend |
| GPU vs CPU Docker? | 28.5 vs 2.1 tok/s (13×) |
| Endpoint RAG dari frontend? | `POST /rag/query` body `{query, top_k}` |
| 2 toggle & localStorage key? | `duoai_app_only` (scope) & `duoai_engine_mode` (hybrid/model_only) |
| Hutang Dimas dijawab siapa? | Interceptor JS dari state — bukan AI |
| Multi-turn berapa pesan? | 4 terakhir via `slice(-4)` |

### 8.2 Cheat Sheet 1 Halaman (cetak/foto — bawa saat ujian)
```
┌─ ANGKA EMAS ────────────────────────────────────────────┐
│ 768-D embed │ 800 chunk │ TOP_K 5 │ BATCH 32 │ temp 0.1│
│ 3B Q4 ~2GB  │ 4 pesan multi-turn │ 28.5 tok/s GPU      │
├─ ALUR GARIP-OF ─────────────────────────────────────────┤
│ G uard regex → A mbil state → R AG fetch → I nterceptor │
│ → P rompt(+riwayat 4) → O llama temp 0.1 → F allback    │
├─ FITUR BARU (SEBUT SAAT DITANYA MODIFIKASI!) ───────────┤
│ 1. Toggle engine hybrid/model_only                      │
│ 2. Interceptor hutang deterministik (Rp 320.000, 3 bhs) │
│ 3. Multi-turn memory slice(-4)                          │
│ 4. Prompt guards: anti-robotic / anti-overflow / dual-Q │
├─ RUMUS ─────────────────────────────────────────────────┤
│ Safe-to-Spend = (Saldo − Alokasi) / Hari Tersisa        │
│ cosine = (A·B) / (‖A‖·‖B‖)   [unit-vector: ranking ≡]   │
└─────────────────────────────────────────────────────────┘
```

### 8.3 Doa & Ritual Sebelum Ujian 🎓
1. Tidur cukup — hafalan konsolidasi saat tidur.
2. Pagi hari: ulang Bagian 8.1 (tutup kolom kanan, ucapkan jawaban).
3. Saat ditanya: mulai dari **alur besar (GARIP-OF)** → baru turun ke detail baris.
4. Tidak tahu detail? Jujur + tunjuk arsitektur: *"Secara arsitektur, tahap ini ada di stasiun X, detailnya kami dokumentasikan di modul."*

---

*Modul ini menggantikan `PANDUAN_PRESENTASI_DAN_BEDAH_KODE_LENGKAP.md` — diringkas, direstrukturisasi, dan disesuaikan dengan fitur terbaru (engine toggle, interceptor, multi-turn memory, prompt guards). Selamat belajar & sukses UTS! 🚀*

