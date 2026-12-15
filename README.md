# PDS Kelas A — Kelompok 7
## DuoAI Copilot: Financial Assistant & Academic RAG System

Repositori resmi untuk proyek mata kuliah **Pengembangan Data Science (PDS)** Kelas A — Kelompok 7.

---

## 📁 Struktur Repositori

Semua modul kode, arsitektur container, knowledge base, dan frontend aplikasi terorganisir rapi di dalam folder **`rag/`**:

```text
PDS_A_Kel7/
├── README.md                           # Dokumentasi utama repositori
└── rag/                                # Direktori utama seluruh modul RAG & Aplikasi
    ├── app/                            # Microservice Vector Store & Ingest
    │   ├── embeddings.py               # Penghasil vektor 768-D via nomic-embed-text
    │   ├── ingest.py                   # Data ingestion pipeline ke OpenSearch
    │   └── vector_store.py             # Client k-NN & index management OpenSearch
    ├── doc/                            # Dokumentasi, checklist tugas, & panduan sidang
    │   ├── modul-uts.md  # Modul ujian: bedah baris kode + hafalan per role
    │   ├── CHECKLIST_PERTEMUAN6.md     # Verifikasi modul 10-12
    │   ├── CHECKLIST_PERTEMUAN7.md     # Verifikasi modul 13-16
    │   └── PANDUAN_PENGGUNA.md         # Panduan operasional DuoWallet
    ├── docker/                         # Konfigurasi container
    │   ├── Dockerfile.rag              # Image untuk microservice FastAPI
    │   ├── nginx.conf                  # Reverse proxy & GPU load balancer
    │   └── init-ollama.sh              # Skrip inisialisasi model lokal
    ├── knowledge-base/                 # Dokumen Markdown sumber pengetahuan RAG
    │   ├── presiden-indonesia.md       # Data sejarah presiden RI
    │   ├── sop-cuti-akademik.md        # SOP pengajuan cuti kuliah
    │   ├── sop-pendaftaran-krs.md      # SOP perwalian dan kartu rencana studi
    │   ├── duowallet-panduan.md        # Panduan fitur aplikasi DuoWallet
    │   └── rules.md                    # Aturan perilaku asisten DuoAI
    ├── websitekeuangan-v2/             # Frontend web aplikasi DuoWallet & Copilot
    │   ├── index.html                  # Halaman utama aplikasi
    │   ├── app.js                      # Logika DuoAI Copilot & komunikasi RAG
    │   └── styles.css                  # Desain visual antarmuka
    ├── docker-compose.yml              # Orkestrasi 5 container (Web, RAG, OpenSearch, Dashboards, Ollama)
    ├── rag_engine.py                   # FastAPI service penyedia endpoint /query k-NN
    └── test_modules_13_16.py           # Unit testing & validasi end-to-end
```

---

## 🚀 Panduan Memulai Cepat (Quickstart)

### 1. Menjalankan Seluruh Service (Docker)
Masuk ke direktori `rag/`:
```bash
cd rag
docker compose up -d --build
```
Layanan akan aktif pada port:
* **Web UI DuoWallet**: [http://localhost:8080](http://localhost:8080)
* **RAG Engine FastAPI**: [http://localhost:8000](http://localhost:8000) (internal, diakses lewat proxy `/rag/`)

#### Profil opsional
* **OpenSearch (vector store) + Dashboards** — profil `opensearch` (tidak ikut `up` default agar hemat RAM):
  ```bash
  # WSL2/Docker Desktop: wajib sebelum OpenSearch dinyalakan (ulangi tiap restart Docker)
  docker run --rm --privileged --pid=host alpine sysctl -w vm.max_map_count=262144
  docker compose --profile opensearch up -d
  ```
  * **OpenSearch REST API**: [http://localhost:9200](http://localhost:9200)
  * **OpenSearch Dashboards**: [http://localhost:5601](http://localhost:5601) — index pattern `nala-academic-docs*` dibuat otomatis oleh service one-shot `duoai-opensearch-dashboards-init` (idempotent; log: `docker logs duoai-opensearch-dashboards-init`), jadi tab Discover langsung siap dipakai.
* **Langfuse (observability LLM)** — profil `observability`, buka [http://localhost:3000](http://localhost:3000):
  ```bash
  docker compose --profile observability up -d
  ```
  Isi `LANGFUSE_PUBLIC_KEY` & `LANGFUSE_SECRET_KEY` di `.env` (langkah seed: lihat `scripts/seed_langfuse.py`).
* **Model vision (upload gambar)** tidak diunduh otomatis (`VISION_PULL=0`). Pasang manual bila disk cukup:
  `docker compose exec ollama ollama pull llama3.2-vision:11b` (atau fallback lebih ringan `moondream:latest`).

> Catatan Windows: pastikan file cache ada sebelum `up` agar bind-mount tidak menjadi direktori —
> `echo {} > .rag_index_cache.json` (PowerShell: `'{}' | Out-File -Encoding ascii .rag_index_cache.json`).

### 2. Mengisi Dokumen Knowledge Base (Ingestion)
Dengan OpenSearch menyala (profil `opensearch`), masukkan dokumen dari `knowledge-base/` ke indeks k-NN OpenSearch:
```bash
docker compose exec rag python3 rag_engine.py --ingest-opensearch
```
Verifikasi: `curl "http://localhost:9200/nala-academic-docs/_count"`.

#### Upload dokumen .md dari UI (Evolution v4 #3)
Semua akun bisa menambah dokumen `knowledge-base/*.md` lewat UI: buka **DuoAI Copilot** → ikon **📚** di header chat → pilih file `.md` → **Upload & Index**. Dokumen langsung di-chunk (`_split_md`), di-embed, dan di-index ke OpenSearch (`doc_id = file.md#i`) + index in-memory (cache `.rag_index_cache.json` ikut diperbarui). Ini khusus dokumen teks `.md`, **berbeda** dari upload gambar (Vision) di kolom chat. Endpoint: `GET /rag/ingest/files`, `POST /rag/ingest` body `{filename, content}` (maks 2 MB, ≤ 80 chunk; `X-DuoAI-User` hanya untuk audit `uploaded_by`). Tidak ada fitur hapus dokumen dari UI/API — hapus manual file di `knowledge-base/` lalu rebuild/restart `rag`.

> **Penyimpanan state aplikasi (Evolution v4 #2):** data akun, data keuangan user, dan SiteConfig disimpan di SQLite `data/duowallet.db` (volume `./data:/app/data`; lihat `app/state_db.py` dan endpoint `GET/PUT /rag/state/<userId>`, `/rag/users`, `/rag/site-config`). `localStorage` tetap dipakai sebagai cache/fallback bila backend mati.
>
> **`/rag/chat` + state SQLite:** `POST /rag/chat` kini membaca ringkasan state user aktif dari SQLite (via header `X-DuoAI-User` atau `payload.user_id`) dan menyuntikkannya ke prompt sebagai `KONTEKS DATA PENGGUNA`; kirim `"include_state": false` untuk menonaktifkan. Field `user_state` pada respons menandakan apakah konteks user ikut disuntikkan.
>
> **Angka keuangan di chat UI:** sebelum `sysPrompt` dirakit, `generateAiResponse()` memanggil `DuoState.refreshFromServer()` (`GET /rag/state/<userId>` → SQLite) sehingga saldo, anggaran, Safe-to-Spend, dan utang yang dikirim ke model berasal dari database (bukan cache lama). Bila backend tidak tersedia, aplikasi otomatis memakai salinan memori/localStorage.

### 3. Menguji AI Copilot
Buka browser ke `http://localhost:8080`, buka widget **DuoAI Copilot**, dan ajukan pertanyaan:
* *"Siapa presiden kedua Indonesia?"*
* *"Bagaimana cara dan syarat mengajukan cuti kuliah?"*
* *"Apa saja tahapan pengisian KRS?"*

---

## 📖 Panduan Sidang & Pertahanan Modifikasi Dosen
Seluruh penjelasan baris demi baris, arsitektur inferensi GPU, dan simulasi tantangan modifikasi dosen tersedia lengkap di:
👉 **[`rag/doc/modul-uts.md`](rag/doc/modul-uts.md)**
