# Laporan Progress Proyek RAG — DuoAI Copilot

**Proyek:** DuoAI Copilot (DuoWallet Smart Ledger)  
**Fokus laporan:** Progress implementasi subsistem RAG, observability, dan multimoda  
**Tanggal laporan:** 7 Desember 2026  
**Status keseluruhan:** Selesai — tahap RAG v3, observability Langfuse, dan hardening vision

---

## 1. Ringkasan Eksekutif

Subsistem **Retrieval-Augmented Generation (RAG)** DuoAI telah berjalan end-to-end: dokumen knowledge base di-chunk, di-embed secara lokal dengan `nomic-embed-text` (768 dimensi), diindeks ke OpenSearch k-NN, lalu dipakai untuk menjawab pertanyaan pengguna lewat model lokal `llama3.2:3b` (duoai-copilot).

Sejak laporan benchmark sebelumnya, ada empat kemajuan utama:

1. **Chunking v3** (`v3-breadcrumb-dedup`) menggantikan chunking statis — 82 chunk berkualitas, 5 chunk *heading-only* dihapus.
2. **Observability penuh dengan Langfuse self-hosted** — setiap `/query`, `/chat`, dan `/vision` menghasilkan *trace*, dan umpan balik pengguna disimpan sebagai *score* melalui `trace_id`.
3. **Endpoint `/chat` mengembalikan `trace_id`** sehingga UI dapat menghubungkan feedback dengan trace yang tepat.
4. **Hardening fitur vision** — model multimodal tidak lagi diunduh otomatis saat startup (menghemat disk), dan status vision kini dilaporkan secara jujur lewat `/health` & `/config`.

Seluruh pengujian hijau: **17 unit test Python** dan **6 file test JavaScript** lulus.

---

## 2. Arsitektur Sistem

```
Browser (http://localhost:8080)
   |
   v
[Nginx :8080] -- /api/* --> [Ollama :11434]  (llama3.2:3b + nomic-embed-text)
   |               \-- /rag/* --> [RAG Engine :8000] --> [OpenSearch :9200]
   |                                              \--> [Langfuse :3000] (trace + score)
   v
[OpenSearch Dashboards :5601]
```

| Container | Peran | Port |
|---|---|---|
| `duoai-web` (Nginx) | Gateway same-origin, serve frontend, proxy `/api` & `/rag` | 8080 |
| `duoai-ollama` | Runtime LLM + model embedding | 11434 (internal) |
| `duoai-rag` (Python stdlib) | Chunking, embedding, retrieval, endpoint HTTP | 8000 (internal) |
| `duoai-opensearch` | Vector database k-NN (profil `opensearch`) | 9200 |
| `duoai-opensearch-dashboards` | GUI inspeksi index | 5601 |
| `duoai-langfuse` + `duoai-langfuse-db` | Observability LLM (profil `observability`) | 3000 |

---

## 3. Progress per Komponen

| Komponen | Sebelumnya | Sekarang | Status |
|---|---|---|---|
| Chunking | Fixed-size, ada chunk heading-only | `v3-breadcrumb-dedup`: breadcrumb + dedup, 5 heading-only dihapus | Selesai |
| Jumlah chunk aktif | ~150 | **82 chunk** berkualitas | Selesai |
| Embedding | `nomic-embed-text` 768-D | Sama, deterministik, batch 32 | Stabil |
| Vector store | OpenSearch k-NN (nmslib, cosinesimil) | Sama, index `nala-academic-docs` | Stabil |
| Retrieval | `TOP_K=5` | Sama, fallback in-memory cosine | Stabil |
| Observability | Belum ada | Langfuse self-host: trace + generation + score feedback | **Baru** |
| Feedback pengguna | — | Tersimpan sebagai score Langfuse via `trace_id` | **Baru** |
| Chat endpoint `/chat` | Jawaban + sumber saja | + `trace_id` untuk korelasi feedback | Diperbarui |
| Vision (upload gambar) | Pull otomatis `llama3.2-vision:11b` | Pull otomatis dimatikan; status model dicek dinamis | Diperbaiki |

---

## 4. Detail Implementasi Kunci

### 4.1 Chunking v3 (`v3-breadcrumb-dedup`)

Strategi chunking dinaikkan versinya agar cache embedding otomatis di-rebuild saat algoritma berubah.

- **Breadcrumb heading** disertakan pada setiap chunk agar konteks hierarki dokumen tidak hilang.
- **Deduplikasi chunk** mencegah isi yang sama masuk dua kali.
- **Penghapusan chunk heading-only** (blok yang hanya berisi judul tanpa isi substantif) — 5 chunk dibuang.
- Konfigurasi: `RAG_MAX_CHUNK=800`, `RAG_CHUNK_OVERLAP=160`, `RAG_MIN_CHUNK=120`.
- Hasil akhir: **82 chunk** dari knowledge base + dokumen training.

### 4.2 Observability: Langfuse self-hosted

Langfuse dijalankan lewat profil `observability` (`langfuse` + `langfuse-db` Postgres 16). Tracing memakai REST Public Ingestion API agar tetap *stdlib only* (tanpa pip).

- Setiap request `/query`, `/chat`, `/vision` membuka **trace** (`rag-query`, `rag-chat`, `vision-answer`).
- Setiap panggilan model dicatat sebagai **generation** (`llm-chat`, `vision-ollama`) lengkap dengan usage token.
- `scripts/seed_langfuse.py` melakukan seed org + project + API key secara idempoten.
- Kredensial API diisi di `.env`: `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`.
- Bila key kosong, Langfuse menjadi **no-op** — RAG tetap berjalan normal.

### 4.3 Feedback sebagai score

Endpoint `POST /rag/feedback` menerima `trace_id`, `value` (skor), dan `comment`, lalu menyimpannya sebagai score Langfuse. Karena `/chat` kini mengembalikan `trace_id`, UI dapat mengirim feedback ke trace yang persis benar.

### 4.4 Hardening fitur vision

- **Pull otomatis dimatikan** (`VISION_PULL=0`) — sebelumnya container mencoba mengunduh `llama3.2-vision:11b` (±8 GB) di background saat startup, gagal karena disk host penuh dan meninggalkan blob parsial.
- **Status vision dicek dinamis** — `/health` dan `/config` memanggil `/api/tags` Ollama dan melaporkan `vision_enabled` sesuai model multimodal yang benar-benar terpasang.
- **Tidak mencoba model yang tidak ada** — `vision_answer` hanya mencoba kandidat yang tersedia, sehingga error lebih cepat dan jelas.
- **IPv4 pin registry** — `extra_hosts` mengarahkan `registry.ollama.ai` ke IPv4 agar `ollama pull` tetap bekerja di lingkungan Docker tanpa rute IPv6.

---

## 5. Hasil Verifikasi

| Verifikasi | Hasil |
|---|---|
| Unit test Python (`test_module_17.py`) | 17 test lulus |
| Test suite JavaScript (`tests/run_all.js`) | 6 file lulus |
| Health RAG (`/rag/health`) | `ready=true`, 82 chunk, chunker `v3-breadcrumb-dedup` |
| Engine | OpenSearch (`nala-academic-docs`) |
| Langfuse tracing | Terverifikasi (trace + generation tercatat) |
| Feedback | Tersimpan sebagai score via `trace_id` |
| Kompilasi Python & config compose | Lulus |

Contoh respons `/rag/health` (ringkas):

```json
{
  "status": "ok",
  "ready": true,
  "chunks": 82,
  "embed_model": "nomic-embed-text",
  "chunker": "v3-breadcrumb-dedup",
  "vision": { "enabled": false, "status": "unavailable" },
  "langfuse": true,
  "engine": "opensearch"
}
```

---

## 6. Kendala & Risiko

| Kendala | Dampak | Mitigasi |
|---|---|---|
| Disk host hampir penuh (sisa ±2,7 GB) | Model vision besar gagal diunduh | Pull otomatis dimatikan; model vision dipasang manual saat storage cukup |
| `llama3.2-vision:11b` (±8 GB) terlalu besar | Vision belum aktif penuh | Fallback ringan (`moondream`) direncanakan; status dilaporkan jujur |
| DNS registry Ollama memprioritaskan IPv6 | `ollama pull` gagal "network is unreachable" | `extra_hosts` pin IPv4 |
| Blob parsial gagal dibersihkan saat daemon tidak responsif | Sisa file parsial di volume | Daemon dipulihkan, dilakukan pembersihan blob parsial |

---

## 7. Rencana Selanjutnya

1. **Aktivasi model vision ringan** (`moondream`) setelah ruang disk mencukupi, lalu verifikasi `POST /rag/vision` end-to-end.
2. **Pembersihan berkala blob parsial** di volume `ollama_models`.
3. **Dokumentasi pengguna** agar tidak mengarahkan ke login Langfuse saat hanya membutuhkan RAG (Langfuse dashboard opsional).
4. **Regresi penuh** ulang (chat, vision, trace, feedback) setelah model vision aktif.

---

## 8. Kesimpulan

Subsistem RAG DuoAI telah mencapai tahap stabil dan terobservasi: retrieval berbasis chunk v3 yang bersih, tracing menyeluruh via Langfuse, jalur feedback yang tertaut ke trace, dan penanganan vision yang jujur terhadap keterbatasan storage. Seluruh test suite hijau dan siap didemokan.
