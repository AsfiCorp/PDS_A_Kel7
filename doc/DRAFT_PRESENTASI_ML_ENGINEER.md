# DRAFT PRESENTASI — PERAN ML ENGINEER
## Proyek DuoAI / DuoWallet: SLM On-Device + RAG

**Nama:** Athaillah SFI  
**NPM:** 233040102  
**Role:** Machine Learning Engineer (MLE)  
**Project:** DuoAI Copilot — asisten finansial & knowledge base berbasis SLM lokal + RAG  
**Durasi yang disarankan:** 12–15 menit (10 menit presentasi + 5 menit demo/Q&A)

---

## 0. JAWABAN SINGKAT: APAKAH 4 INSTRUKSI ITU BISA DIJAWAB?

**Ya, bisa.** Project ini memiliki semua komponen yang dibutuhkan. Berikut pemetaannya:

| No | Instruksi | Bisa? | Cara menampilkan | Bukti di project |
|---|---|---|---|---|
| 1 | Jelaskan project dan kaitannya dengan RAG | ✅ | Slide arsitektur + alur retrieval | `rag_engine.py`, `app/vector_store.py`, `websitekeuangan-v2/app.js` |
| 2 | Simulasi ketika AI belum diberi knowledge | ✅ | Toggle **Mesin → Model Only (No RAG)**, lalu tanya fakta yang tidak ada di model | `desktop.js:385–394`, `app.js:1604–1606` |
| 3 | Simulasi upload knowledge + vector database | ✅ | Taruh file `.md` baru di `knowledge-base/`, jalankan ingest ke OpenSearch, cek index | `app/ingest.py`, `app/vector_store.py`, `docker-compose.yml` |
| 4 | Simulasi ketika AI sudah diberi knowledge | ✅ | Toggle **Mesin → RAG Aktif**, tanya pertanyaan yang sama, bandingkan jawaban | `app.js:1625–1659`, `app.js:1724–1726` |

**Catatan penting yang harus disampaikan jujur:**

> Di project ini, “upload knowledge” **bukan tombol upload di browser**. Upload dilakukan dengan menaruh file ke folder `knowledge-base/` (bind mount), lalu menjalankan proses ingest ke OpenSearch. Ini tetap valid sebagai simulasi upload knowledge + vector database, dan justru lebih transparan untuk demo teknis. Jika dosen meminta upload dari UI, itu adalah enhancement terpisah yang belum ada di versi saat ini.

---

# BAGIAN 1 — ANALISIS PROJECT DARI SUDUT PANDANG ML ENGINEER

## 1.1 Apa project ini sebenarnya?

Project ini punya dua lapisan yang saling melengkapi:

1. **DuoWallet** — aplikasi keuangan pribadi & kolaboratif (pasangan/teman serumah).
2. **DuoAI Copilot** — asisten AI lokal yang bisa:
   - mencatat transaksi dari bahasa alami,
   - menghitung split bill,
   - menjawab pertanyaan finansial berdasarkan state pengguna,
   - menjawab pertanyaan dokumen resmi melalui **RAG**.

Jadi, RAG bukan seluruh project. RAG adalah **subsistem knowledge** yang membuat DuoAI bisa menjawab dokumen yang tidak ada di bobot model. Sebagai ML Engineer, fokus presentasi kita adalah **infrastruktur inferensi + retrieval**, bukan mengklaim seluruh pekerjaan DS/DE/DA.

## 1.2 Arsitektur 5 container

```
Browser pengguna
   │  http://localhost:8080
   ▼
[Nginx :8080] ──/api/*──► [Ollama :11434]   (LLM llama3.2:3b + embedding nomic-embed-text)
   │            └─/rag/*─► [RAG Engine :8000] ──► [OpenSearch :9200]
   │                                │
   │                                └──► [Ollama :11434] (embedding)
   ▼
[OpenSearch Dashboards :5601]  (GUI debugging / inspeksi index)
```

| Container | Peran | Port |
|---|---|---|
| `duoai-web` (Nginx) | Gateway same-origin, serve frontend, proxy `/api` dan `/rag` | 8080 |
| `duoai-rag` (Python stdlib) | Chunking, embedding, retrieval, HTTP `/query` | 8000 |
| `duoai-opensearch` | Vector database k-NN | 9200 |
| `duoai-opensearch-dashboards` | GUI inspeksi index | 5601 |
| `duoai-ollama` | Runtime LLM + embedding model | 11434 |

**Kenapa arsitektur ini penting untuk MLE?** Karena semua request lewat satu pintu (`8080`), tidak ada CORS, dan setiap komponen bisa dimatikan/dinyalakan tanpa merusak pengalaman pengguna. Ini adalah keputusan *deployment* dan *reliability*, bukan sekadar keputusan model.

## 1.3 Posisi MLE dalam CRISP-DM project ini

| Tahap CRISP-DM | Kontribusi ML Engineer | Bukti |
|---|---|---|
| **Business Understanding** | Menentukan batas hardware target: laptop RAM 8–16 GB, inferensi lokal, tanpa cloud | `JOBDESK.md`, `laporan_benchmark_model.md` |
| **Data Understanding** | Menghitung budget token / context window (LLaMA 3.2 = 8.192 token) | `doc/modul-uts.md` |
| **Data Preparation** | Format prompt Llama 3, stop token, system prompt | `doc/Modelfile` |
| **Modeling** | Pemilihan model, kuantisasi Q4_K_M, temperature, rule fallback | `doc/Modelfile`, `JOBDESK.md` |
| **Evaluation** | Latensi, TTFT, throughput, benchmark kualitas model | `laporan_benchmark_model.md` |
| **Deployment** | Ollama serving, Docker, Nginx, healthcheck, fallback | `docker-compose.yml`, `docker/init-ollama.sh`, `docker/nginx.conf` |

## 1.4 Kontribusi teknis MLE yang bisa ditunjukkan

1. **Pemilihan model:** `llama3.2:3b` dipilih setelah benchmark melawan `smollm2:135m`.
   - Hasil benchmark: `llama3.2:3b` rata-rata **4.5/5**, `smollm2:135m` **2.1/5**.
   - Alasan: stabil, paham instruksi bahasa Indonesia, mampu menghasilkan JSON terstruktur.
2. **Kuantisasi Q4_K_M:** model ~2.0 GB, kebutuhan RAM ~3.5 GB, sehingga muat di laptop standar.
3. **Runtime Ollama:** REST API lokal di `:11434`, otomatis mendeteksi akselerasi Metal/CUDA.
4. **Embedding model:** `nomic-embed-text`, output **768 dimensi**, berjalan lokal.
5. **Vector database:** OpenSearch k-NN, index `nala-academic-docs`, mapping `knn_vector` 768-D, HNSW, `nmslib`, `cosinesimil`.
6. **Retrieval tuning:** `TOP_K` dinaikkan dari 3 → 5 karena skor cosine memadat dan dokumen SOP sempat berada di peringkat #4.
7. **Reliability:** tiga lapis fallback — OpenSearch → cache in-memory cosine → regex frontend.
8. **Serving topology:** Nginx memprioritaskan Ollama host (`host.docker.internal`, GPU Metal) lalu container `ollama` sebagai backup.
9. **Timeout & abort:** chat 120 detik, RAG 15 detik, tes endpoint 6 detik.
10. **Observability:** `/health` di RAG, `ollama list`, OpenSearch Dashboards, log container.

## 1.5 Angka pusat yang harus dihafal

| Komponen | Nilai |
|---|---|
| Dimensi embedding | **768** (`nomic-embed-text`) |
| Ukuran chunk | **~800 karakter** |
| Batch embedding | **32** |
| `TOP_K` | **5** |
| Model LLM | **Llama 3.2 3B Instruct**, Q4_K_M, ~2.0 GB |
| Context window | **8.192 token** |
| Temperature | **0.1** (Modelfile) / **0.2** (JOBDESK) |
| Throughput GPU Metal | **28,5 token/detik**, TTFT ~350 ms |
| Throughput CPU Docker | **2,1 token/detik**, TTFT ~12,8 detik |
| Rasio GPU vs CPU | **~13×** |
| Timeout chat | **120 detik** |
| Timeout RAG | **15 detik** |
| Index OpenSearch | **`nala-academic-docs`** |
| Jumlah dokumen KB saat ini | **5 file `.md`** |
| Contoh skor retrieval | cuti **0.8395**, presiden **0.8299**, KRS **0.7766** |

> Catatan: angka throughput GPU/CPU berasal dari pengukuran internal yang terdokumentasi di `doc/modul-uts.md`. Sebelum presentasi, sebaiknya diukur ulang di laptop yang akan dipakai demo agar tidak terjadi perbedaan angka.

---

# BAGIAN 2 — DRAFT PRESENTASI SLIDE-BY-SLIDE

## Slide 1 — Judul & Posisi Role

**Judul:**  
**“DuoAI: Menghubungkan SLM On-Device dengan RAG untuk Asisten Finansial dan Knowledge Base”**

**Subjudul:**  
Peran ML Engineer dalam model serving, embedding, vector retrieval, dan reliability.

**Isi slide:**
- Nama, NPM, role: ML Engineer.
- Project: DuoAI / DuoWallet.
- Fokus presentasi: RAG + SLM lokal, bukan seluruh fitur aplikasi.

**Naskah pembuka (30–45 detik):**
> “Selamat pagi/siang. Saya Athaillah, ML Engineer di project DuoAI. DuoAI adalah asisten finansial lokal di aplikasi DuoWallet. Tugas saya memastikan model kecil 3B bisa berjalan di laptop, cepat, stabil, dan bisa menjawab pengetahuan yang tidak ada di bobotnya melalui RAG. Hari ini saya akan menunjukkan arsitekturnya, peran saya, dan demo before–after ketika knowledge belum dan sudah diberikan.”

---

## Slide 2 — Project dalam Satu Gambar

**Tujuan slide:** Audiens paham project tanpa tenggelam di detail.

**Isi slide:**
- **DuoWallet:** personal & collaborative finance.
- **DuoAI Copilot:** dua kemampuan utama.
  1. **Action:** “Beli kopi 25rb pakai GoPay” → JSON action → state berubah.
  2. **Knowledge:** “Apa syarat cuti akademik?” → RAG → jawaban faktual.
- **Lapisan teknis:** SLM lokal (Ollama) + embedding + OpenSearch + Nginx.
- **Peran MLE:** inference, embedding, vector store, latency, fallback.

**Naskah (45–60 detik):**
> “DuoWallet menyelesaikan masalah keuangan pasangan: mencatat transaksi, split bill, safe-to-spend. DuoAI membuatnya bisa dikendalikan dengan bahasa alami. Ada dua jalur: jalur aksi, di mana model mengeluarkan JSON untuk mengubah state; dan jalur pengetahuan, di mana model menjawab berdasarkan dokumen. Saya sebagai ML Engineer bertanggung jawab pada jalur inferensi dan retrieval-nya.”

---

## Slide 3 — Masalah: Kenapa Butuh RAG?

**Tujuan slide:** Menjelaskan RAG dari masalah, bukan dari definisi.

**Isi slide:**
- Model 3B tidak mungkin menghafal seluruh SOP kampus dan panduan aplikasi.
- Tanpa RAG: model menjawab dari **parametric memory** → bisa halusinasi, basi, atau tidak tahu.
- RAG = **open-book exam**: cari dokumen dulu, baru jawab.
- Knowledge bisa berubah tanpa retraining.
- Data tetap lokal; tidak dikirim ke cloud.

**Naskah (45–60 detik):**
> “Model 3B itu kecil. Ia tidak mungkin menghafal semua SOP kampus, apalagi kalau dokumennya berubah setiap semester. Kalau kita paksa, ia akan berhalusinasi. RAG mengubah masalah hafalan menjadi pencarian: dokumen disimpan di luar model, diambil saat dibutuhkan, lalu dimasukkan ke prompt. Model tetap kecil, knowledge tetap update, dan kita tidak perlu retraining.”

**Kalimat kunci yang bisa ditulis di slide:**
> “RAG tidak membuat model lebih pintar. RAG membuat model punya sumber sebelum menjawab.”

---

## Slide 4 — Pipeline RAG di Project Ini

**Tujuan slide:** Menunjukkan implementasi nyata, bukan konsep umum.

**Diagram:**
```
knowledge-base/*.md
   │
   ▼
[1] Chunking heading-aware (~800 karakter)     → rag_engine.py:_split_md
   │
   ▼
[2] Embedding 768-D via Ollama                  → nomic-embed-text
   │
   ▼
[3] Indexing ke OpenSearch k-NN                 → app/vector_store.py
   │    index: nala-academic-docs
   │    mapping: knn_vector 768, HNSW, nmslib, cosinesimil
   ▼
[4] Retrieval top-5 saat user bertanya          → rag_engine.py:query()
   │
   ▼
[5] Context injection ke system prompt          → app.js:1724–1726
   │
   ▼
[6] Llama 3.2 3B menjawab dari konteks
```

**Isi slide:**
- Chunking: per heading, lalu bungkus paragraf sampai ~800 karakter.
- Embedding: `nomic-embed-text`, 768 dimensi, lokal.
- Vector DB: OpenSearch, HNSW, cosine.
- Retrieval: top-5.
- Generation: Llama 3.2 3B, temperature rendah.
- Jika OpenSearch mati: fallback in-memory cosine.

**Naskah (60 detik):**
> “Alurnya enam langkah. Pertama, dokumen dipecah per heading dan paragraf sekitar 800 karakter. Kedua, setiap chunk diubah menjadi vektor 768 dimensi oleh nomic-embed-text. Ketiga, vektor disimpan di OpenSearch dengan index knn_vector, HNSW, cosine. Keempat, saat user bertanya, pertanyaan di-embed dan dicari top-5. Kelima, hasilnya disuntikkan ke system prompt. Keenam, Llama 3.2 menjawab berdasarkan konteks itu.”

---

## Slide 5 — Peran Saya sebagai ML Engineer

**Tujuan slide:** Memisahkan kontribusi MLE dari role lain, agar tidak overclaim.

**Isi slide:**

| Role | Fokus |
|---|---|
| Data Analyst | Metrik Safe-to-Spend, SUS, UX |
| Data Scientist | Dataset, prompt, JSON schema, evaluasi EM |
| Data Engineer | LocalStorage, state, pipeline data, Docker |
| **ML Engineer** | **Model serving, kuantisasi, embedding, vector store, latency, fallback** |

**Kontribusi MLE:**
- Memilih `llama3.2:3b` setelah benchmark.
- Menjalankan Ollama + model Q4_K_M.
- Menyediakan embedding service dan OpenSearch.
- Mengatur `TOP_K`, chunk size, timeout.
- Menyiapkan fallback agar demo tidak mati.
- Mengukur latency dan throughput.

**Naskah (45–60 detik):**
> “Saya tidak mengklaim pekerjaan DS atau DE. DS merancang dataset dan prompt; DE menjaga state dan pipeline; saya menjaga mesin inferensi dan retrieval. Keputusan seperti model apa yang muat di laptop, berapa quantisasi, berapa top-k, bagaimana fallback kalau OpenSearch mati — itu bagian saya.”

---

## Slide 6 — Serving & Performance

**Tujuan slide:** Menunjukkan bahwa model lokal bisa production-ish, bukan hanya demo.

**Isi slide:**
- **Model:** Llama 3.2 3B Instruct, Q4_K_M, ~2.0 GB.
- **Runtime:** Ollama, REST API `:11434`.
- **Akselerasi:** Metal di Apple Silicon; CUDA di Nvidia.
- **Throughput:** 28,5 tok/s GPU vs 2,1 tok/s CPU Docker (~13×).
- **TTFT:** ~350 ms GPU vs ~12,8 s CPU Docker.
- **Context:** 8.192 token; 5 chunk ≈ 1.000 token.
- **Timeout:** chat 120 s, RAG 15 s.
- **Topology:** Nginx `host.docker.internal` (GPU) → `ollama` container (backup).

**Naskah (45–60 detik):**
> “Model 3B 4-bit hanya sekitar 2 GB, jadi muat di laptop. Tapi runtime-nya menentukan. Di GPU Metal kita dapat sekitar 28,5 token per detik dengan TTFT 350 ms. Di CPU Docker hanya 2,1 token per detik, TTFT hampir 13 detik. Karena itu Nginx memprioritaskan Ollama di host, dan container Ollama menjadi backup. Ini keputusan MLE yang langsung terasa di UX.”

---

## Slide 7 — Keputusan Retrieval Engineering

**Tujuan slide:** Menunjukkan kedalaman teknis RAG, bukan hanya “pakai vector DB”.

**Isi slide:**
- **768 dimensi** = dimensi native `nomic-embed-text`.
- **Cosine similarity** dipilih karena vektor ternormalisasi.
- Untuk unit vector: ranking Cosine = Dot Product = L2.
- **HNSW** → pencarian aproksimasi ~O(log N), recall tinggi.
- **TOP_K = 5** → mitigasi *cosine cramping*; dokumen SOP sempat di #4.
- **Idempotent ingest:** `doc_id = filename`, `PUT` + `refresh=true`.
- **Cache invalidation:** fingerprint MD5 isi KB + nama model embedding.

**Naskah (60 detik):**
> “Ada beberapa keputusan retrieval yang saya ambil. 768 itu dimensi native model, bukan angka arbitrary. Cosine dipilih karena vektornya unit vector; secara matematis ranking cosine, dot product, dan L2 identik. HNSW dipakai untuk pencarian aproksimasi yang cepat. TOP_K saya naikkan dari 3 ke 5 karena skor cosine memadat dan dokumen SOP sempat berada di peringkat empat. Ingest juga idempoten: doc_id adalah nama file, jadi dijalankan berulang tidak menggandakan dokumen.”

---

## Slide 8 — Reliability & Graceful Degradation

**Tujuan slide:** Menunjukkan MLE memikirkan kegagalan, bukan hanya happy path.

**Isi slide:**

| Kegagalan | Perilaku sistem |
|---|---|
| OpenSearch mati | Fallback ke in-memory cosine dari `.rag_index_cache.json` |
| Cache belum ada | RAG build ulang saat startup; retry Ollama tiap 10 detik |
| Ollama lambat | Timeout RAG 15 s; chat 120 s; frontend tidak crash |
| Ollama mati | Fallback regex untuk transaksi dasar |
| Ollama mati tetapi RAG punya konteks | Frontend mengembalikan blok konteks pertama |
| Model menghasilkan teks kotor | Regex sanitizer sebelum `JSON.parse()` |

**Naskah (45–60 detik):**
> “Yang membedakan demo dan sistem adalah cara menangani kegagalan. Kalau OpenSearch mati, RAG tetap jalan dengan cache in-memory. Kalau Ollama lambat, ada timeout. Kalau Ollama mati, transaksi dasar tetap jalan lewat regex fallback. Kalau model mengembalikan teks kotor, ada sanitizer sebelum JSON.parse. Ini yang saya sebut graceful degradation.”

---

## Slide 9 — Peta Demo 4 Instruksi

**Tujuan slide:** Memberi audiens peta sebelum demo.

**Isi slide:**

| Instruksi | Aksi Demo | Ekspektasi |
|---|---|---|
| 1. Project & RAG | Tunjukkan arsitektur + alur | Audiens paham retrieval → generation |
| 2. Belum ada knowledge | Toggle **Model Only (No RAG)**; tanya fakta baru | “Tidak tahu” atau halusinasi |
| 3. Upload knowledge + vector DB | Tambah file `.md`, ingest OpenSearch, cek index | Dokumen dan vektor bertambah |
| 4. Sudah ada knowledge | Toggle **RAG Aktif**, tanya pertanyaan sama | Jawaban tepat + sumber |

**Naskah (20–30 detik):**
> “Sekarang saya akan menunjukkan empat hal: project dan RAG-nya, kondisi sebelum knowledge, proses upload ke vector database, dan kondisi setelah knowledge. Saya sengaja memakai fakta baru yang tidak mungkin dihafal model, supaya perbedaannya jelas.”

---

## Slide 10 — Demo Before / After Knowledge

**Tujuan slide:** Membandingkan dua kondisi secara visual.

**Isi slide:**

| Aspek | Sebelum knowledge | Sesudah knowledge |
|---|---|---|
| Mode | Model Only / tanpa konteks | RAG Aktif |
| Sumber | Tidak ada | `beasiswa-unggulan-nusantara.md` |
| Jawaban | Tidak tahu / halusinasi | Kuota 17, IPK 3.62, 1–15 Desember |
| Vector DB | Dokumen belum ada | Dokumen + embedding 768-D |
| Mekanisme | Parametric memory | Retrieve → inject → generate |

**Naskah (30 detik):**
> “Ini perbandingannya. Sebelum knowledge, model hanya punya bobot. Sesudah knowledge, ada sumber yang bisa diperiksa. Jawaban berubah dari ‘tidak tahu’ menjadi angka yang persis. Yang berubah bukan modelnya — yang berubah adalah konteks yang diberikan.”

---

## Slide 11 — Evaluasi, Batasan, dan Roadmap

**Tujuan slide:** Menunjukkan kejujuran teknis dan arah pengembangan.

**Isi slide — Evaluasi:**
- Retrieval: top-1 source accuracy, hit@k, skor cosine.
- Generation: faithfulness terhadap konteks, correctness.
- Sistem: latency, timeout rate, fallback rate.
- Contoh bukti: cuti 0.8395; presiden 0.8299; KRS 0.7766.

**Isi slide — Batasan:**
1. `app/ingest.py` meng-embed **seluruh file** sebagai satu vektor, bukan per chunk.
2. Belum ada **threshold relevansi**; top-k selalu mengembalikan kandidat.
3. Belum ada **upload UI**; upload masih file-based + CLI.
4. Belum ada **reranker** atau hybrid BM25 + k-NN.
5. OpenSearch security dimatikan untuk lokal/dev.
6. Mode `model_only` masih punya pretraining, jadi harus diuji dengan fakta baru.

**Roadmap:**
- Chunk-level ingest agar setara dengan jalur in-memory.
- Threshold skor + cross-encoder reranker.
- Hybrid search RRF (BM25 + k-NN).
- Upload endpoint/UI.
- Gold QA set + evaluasi otomatis.
- Guardrail hallucination yang lebih ketat.

**Naskah (60 detik):**
> “Saya juga harus jujur soal batasan. Ingest ke OpenSearch saat ini meng-embed seluruh file sebagai satu vektor; jalur in-memory justru sudah chunk-level. Belum ada threshold relevansi, jadi top-k selalu mengembalikan kandidat. Belum ada upload UI. Ke depan saya akan tambahkan chunk-level ingest, threshold, reranker, hybrid search, dan eval set. Ini penting supaya RAG tidak hanya demo, tetapi bisa diukur.”

---

## Slide 12 — Closing

**Isi slide:**
- RAG membuat SLM 3B berguna untuk knowledge yang tidak ada di bobotnya.
- Tanpa retraining, tanpa cloud, data tetap lokal.
- Peran MLE: menjaga pipeline tetap **ringan, cepat, dan tahan gagal**.
- Demo membuktikan: sebelum knowledge → tidak tahu; sesudah knowledge → tepat.

**Naskah penutup (30 detik):**
> “Kesimpulannya, RAG membuat model kecil tetap relevan tanpa retraining. Model tetap 3B, tetap lokal, tetapi sekarang punya sumber. Peran saya sebagai ML Engineer adalah menjaga pipeline ini ringan, cepat, dan tidak mudah mati saat demo. Terima kasih.”

---

# BAGIAN 3 — SCRIPT DEMO 4 INSTRUKSI (LANGKAH DEMI LANGKAH)

## 3.0 Pre-flight sebelum presentasi

Jalankan dari root project:

```bash
cd "/Volumes/ssd atha/rag"

# 1. Nyalakan layanan wajib
docker compose up -d --build

# 2. Nyalakan OpenSearch (opsional, tapi diperlukan untuk demo vector DB)
docker compose --profile opensearch up -d

# 3. Cek container
docker compose ps
```

Pastikan:

```bash
# Ollama hidup dan model tersedia
curl -s http://localhost:11434/api/tags

# RAG hidup
curl -s http://localhost:8080/rag/health

# OpenSearch sehat
curl -s "http://localhost:9200/_cluster/health?pretty"
```

Expected singkat:
- `duoai-ollama` healthy.
- `duoai-rag` up.
- `duoai-web` up di `8080`.
- `duoai-opensearch` up di `9200` (jika profile aktif).
- `duoai-opensearch-dashboards` up di `5601`.

Jika OpenSearch gagal start di macOS/Docker Desktop, jalankan:

```bash
docker run --rm --privileged --pid=host alpine sysctl -w vm.max_map_count=262144
```

Lalu ulangi `docker compose --profile opensearch up -d`.

**Siapkan model agar tidak cold start saat demo:**

```bash
curl -s http://localhost:11434/api/chat -H "Content-Type: application/json" -d '{
  "model": "duoai-copilot",
  "messages": [{"role":"user","content":"tes"}],
  "stream": false
}' > /dev/null
```

---

## 3.1 Instruksi 1 — Jelaskan project dan kaitannya dengan RAG

### Yang ditampilkan
- Slide arsitektur 5 container.
- Diagram pipeline RAG 6 langkah.
- File `rag_engine.py`, `app/vector_store.py`, `app/ingest.py`, `websitekeuangan-v2/app.js`.

### Naskah
> “Project ini adalah DuoWallet, aplikasi keuangan pribadi dan kolaboratif, dengan DuoAI sebagai copilot. Ada dua jalur: action dan knowledge. RAG adalah jalur knowledge. Dokumen dipecah, di-embed menjadi 768 dimensi, disimpan di OpenSearch, lalu di-retrieve saat user bertanya. Hasil retrieval dimasukkan ke system prompt, dan Llama 3.2 3B menjawab berdasarkan konteks itu. Jadi RAG adalah open-book exam: model tidak menghafal, model membaca sumber.”

### Bukti kode yang bisa dibuka
- `rag_engine.py:54–104` — chunking markdown dan JSONL.
- `rag_engine.py:117–139` — embedding batch.
- `rag_engine.py:213–248` — retrieval top-k + fallback.
- `app/vector_store.py:71–136` — `ensure_index`, `index_document`, `search`.
- `app/ingest.py:25–55` — ingestion ke OpenSearch.
- `websitekeuangan-v2/app.js:1625–1659` — frontend memanggil `/rag/query`.
- `websitekeuangan-v2/app.js:1724–1726` — konteks disuntik ke system prompt.

### Kalimat kunci
> “Yang dicocokkan bukan kata kunci, tetapi makna. Itulah kenapa pertanyaan ‘izin tidak kuliah’ bisa menemukan dokumen ‘SOP Cuti Akademik’.”

---

## 3.2 Instruksi 2 — Simulasi ketika AI belum diberi knowledge

### Tujuan
Menunjukkan bahwa tanpa retrieval, model 3B tidak punya knowledge kampus yang spesifik.

### Pilihan A — paling bersih: matikan RAG lewat toggle
1. Buka `http://localhost:8080`.
2. Login (gunakan akun demo).
3. Buka panel **DuoAI Copilot**.
4. Pada baris **Mesin**, klik toggle sampai menjadi **Model Only (No RAG)**.
   - Ini mengubah `localStorage.duoai_engine_mode` menjadi `model_only`.
   - Frontend **tidak** memanggil `/rag/query` (`app.js:1604–1606`).
5. Tanyakan fakta baru yang belum ada di knowledge base:

> **“Berapa kuota, IPK minimal, dan masa pendaftaran Beasiswa Unggulan Nusantara 2026?”**

### Ekspektasi jawaban sebelum knowledge
Tergantung model, bisa salah satu dari:
- “Saya tidak memiliki informasi tentang beasiswa tersebut.”
- Jawaban umum yang tidak menyebut angka.
- Halusinasi angka yang tidak sesuai dokumen.

**Ini normal dan justru poin demo.** Model hanya punya **parametric memory**; dokumen belum diberikan.

### Pilihan B — tetap RAG aktif, tetapi dokumen belum ada
Jika ingin menunjukkan bahwa RAG pun tidak tahu karena dokumen belum di-index:

```bash
curl -s -X POST http://localhost:8080/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query":"Berapa kuota Beasiswa Unggulan Nusantara 2026?","top_k":5}' | jq .
```

Yang akan terlihat:
- `sources` berisi dokumen lain yang tidak relevan (karena top-k selalu mengembalikan kandidat).
- Tidak ada `beasiswa-unggulan-nusantara.md`.
- Skor bisa rendah, tetapi **tidak ada threshold** yang membuangnya.

### Kalimat yang harus diucapkan
> “Perhatikan: model tidak tahu karena dokumen ini belum ada di knowledge base. Bahkan kalau RAG aktif, retrieval tidak punya sumber yang tepat. Ini membuktikan bahwa jawaban faktual bergantung pada kualitas knowledge dan retrieval, bukan hanya pada model.”

### Catatan penting untuk demo yang adil
Jangan memakai pertanyaan yang jawabannya sudah ada di pretraining model, misalnya:
- “Siapa presiden ke-7?” → Llama 3.2 kemungkinan tahu.
- “Apa itu machine learning?” → model tahu dari pretraining.
- “Apa itu cuti akademik?” → model bisa menjawab secara umum.

Gunakan **fakta fiktif/spesifik** seperti Beasiswa Unggulan Nusantara dengan angka unik.

---

## 3.3 Instruksi 3 — Simulasi upload knowledge + vector database

### Tujuan
Menunjukkan proses menambahkan dokumen baru ke knowledge base dan meng-index-nya ke vector database.

### Langkah 1 — Buat dokumen baru
Buat file:

`knowledge-base/beasiswa-unggulan-nusantara.md`

Isi:

```markdown
# SOP Beasiswa Unggulan Nusantara (BUN) 2026

## Ketentuan Umum
1. Beasiswa Unggulan Nusantara 2026 hanya diperuntukkan bagi mahasiswa semester 5.
2. Kuota penerima adalah 17 mahasiswa per program studi.
3. Indeks Prestasi Kumulatif (IPK) minimal adalah 3.62.
4. Pendaftaran dibuka pada 1–15 Desember 2026 melalui portal bun.kampus.ac.id.
5. Penerima beasiswa mendapatkan Rp 7.500.000 per semester dan 8 sesi mentoring.
```

> Gunakan angka yang unik (17, 3.62, 1–15 Desember, Rp 7.500.000) agar tidak mungkin ditebak model.

### Langkah 2 — Pastikan container RAG melihat file baru
Karena `knowledge-base` di-bind mount:

```bash
docker compose exec rag ls -la /app/knowledge-base
```

Expected: `beasiswa-unggulan-nusantara.md` muncul.

### Langkah 3 — Ingest ke OpenSearch (vector database)
```bash
docker compose exec rag python3 rag_engine.py --ingest-opensearch
```

Expected output kurang lebih:

```text
[rag] Memulai ingest dokumen dari '/app/knowledge-base' ke OpenSearch 'nala-academic-docs' (http://opensearch:9200) ...
[rag] Ingest selesai: 6 dokumen ter-index ke 'nala-academic-docs'.
```

> Jumlah bisa berbeda tergantung isi folder. Yang penting: **bertambah satu** dari sebelumnya.

### Langkah 4 — Buktikan dokumen dan vektor tersimpan
Cek jumlah dokumen:

```bash
curl -s "http://localhost:9200/nala-academic-docs/_count?pretty"
```

Cek dokumen baru:

```bash
curl -s "http://localhost:9200/nala-academic-docs/_search?pretty" \
  -H "Content-Type: application/json" \
  -d '{
    "size": 1,
    "query": { "term": { "metadata.source": "beasiswa-unggulan-nusantara.md" } }
  }'
```

Yang harus terlihat:
- `_source.text` berisi isi SOP.
- `_source.embedding` berisi array angka (768 dimensi; di output akan sangat panjang).
- `_source.metadata.source` = `beasiswa-unggulan-nusantara.md`.

### Langkah 5 — Buktikan dimensi embedding 768
```bash
docker compose exec rag python3 -c \
  "from rag_engine import embed_texts; print('Dimensi:', len(embed_texts(['tes dimensi'])[0]))"
```

Expected: `Dimensi: 768`.

### Langkah 6 — Tampilkan di OpenSearch Dashboards (opsional, visual)
1. Buka `http://localhost:5601`.
2. Masuk **Dev Tools**.
3. Jalankan:

```http
GET nala-academic-docs/_search
{
  "size": 10,
  "query": { "match_all": {} }
}
```

4. Tunjukkan dokumen baru dan field `embedding`.

### Kalimat yang harus diucapkan
> “Saya upload knowledge dengan menaruh file markdown di folder knowledge-base. Folder ini di-bind mount ke container RAG, jadi langsung terlihat. Lalu saya jalankan ingest: teks diekstrak, di-embed menjadi 768 dimensi oleh nomic-embed-text, dan disimpan ke OpenSearch dengan index knn_vector. Perhatikan jumlah dokumen bertambah dan field embedding terisi.”

### Catatan operasional penting
- `--ingest-opensearch` **menambah/menimpa** dokumen berdasarkan `doc_id = filename`.
- Ingest **tidak menghapus** dokumen yang filenya sudah dihapus dari folder. Untuk menghapus dokumen dari index, gunakan:

```bash
curl -X DELETE "http://localhost:9200/nala-academic-docs/_doc/beasiswa-unggulan-nusantara.md?refresh=true"
```

- Jika ingin memakai jalur in-memory (tanpa OpenSearch):

```bash
docker compose exec rag python3 rag_engine.py --rebuild
docker compose restart rag
```

`--rebuild` hanya menulis cache; server yang sedang berjalan perlu di-restart agar memuat cache baru. Untuk demo vector database, tetap gunakan OpenSearch.

---

## 3.4 Instruksi 4 — Simulasi ketika AI sudah diberi knowledge

### Tujuan
Menunjukkan bahwa setelah dokumen di-index, jawaban berubah menjadi tepat dan bisa dilacak sumbernya.

### Langkah 1 — Nyalakan RAG
Di panel DuoAI:
- Klik toggle **Mesin** sampai menjadi **RAG Aktif** (`hybrid`).
- Pastikan **Scope** = **Full Knowledge Base**.

### Langkah 2 — Tanyakan pertanyaan yang sama
> **“Berapa kuota, IPK minimal, dan masa pendaftaran Beasiswa Unggulan Nusantara 2026?”**

### Ekspektasi jawaban setelah knowledge
Jawaban harus memuat:
- Kuota: **17 mahasiswa per program studi**.
- IPK minimal: **3.62**.
- Pendaftaran: **1–15 Desember 2026**.
- Portal: **bun.kampus.ac.id**.
- Benefit: **Rp 7.500.000 per semester** dan **8 sesi mentoring**.

### Langkah 3 — Tunjukkan bukti retrieval di terminal
```bash
curl -s -X POST http://localhost:8080/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query":"Berapa kuota, IPK minimal, dan masa pendaftaran Beasiswa Unggulan Nusantara 2026?","top_k":5}' | jq .
```

Expected shape:

```json
{
  "context": "[beasiswa-unggulan-nusantara.md > Ketentuan Umum]\n...",
  "sources": [
    {
      "source": "beasiswa-unggulan-nusantara.md",
      "score": 0.8
    }
  ],
  "engine": "opensearch"
}
```

> Skor bisa berbeda di setiap mesin. Yang penting: `source` top-1 adalah dokumen baru dan `engine` = `opensearch`.

### Langkah 4 — Bandingkan before/after
Tunjukkan tabel:

| Pertanyaan | Sebelum knowledge | Sesudah knowledge |
|---|---|---|
| Kuota BUN 2026 | Tidak tahu / angka karangan | 17 mahasiswa per prodi |
| IPK minimal | Tidak tahu / salah | 3.62 |
| Pendaftaran | Tidak tahu / salah | 1–15 Desember 2026 |
| Sumber | Tidak ada | `beasiswa-unggulan-nusantara.md` |
| Engine | Model only | OpenSearch k-NN |

### Kalimat yang harus diucapkan
> “Sekarang saya nyalakan RAG dan tanyakan pertanyaan yang sama. Retrieval menemukan dokumen baru dengan skor tinggi, konteksnya masuk ke prompt, dan model menjawab dengan angka yang persis. Yang berubah bukan bobot model — yang berubah adalah sumber yang diberikan. Inilah nilai RAG: knowledge baru bisa masuk tanpa retraining.”

---

# BAGIAN 4 — Q&A KRITIS KHUSUS ML ENGINEER

## Q1: “Kenapa tidak fine-tuning saja, kenapa RAG?”

**Jawab:**
> “Fine-tuning mengubah perilaku dan format output; RAG mengubah sumber fakta. Untuk knowledge yang berubah-ubah seperti SOP kampus, RAG lebih tepat karena tidak perlu retraining setiap ada dokumen baru. Di project ini, fine-tuning/dataset dipakai untuk perilaku dan format JSON; RAG dipakai untuk fakta.”

## Q2: “Kenapa memilih Llama 3.2 3B, bukan 7B atau 70B?”

**Jawab:**
> “Targetnya on-device: RAM 8–16 GB, tanpa cloud. Llama 3.2 3B Q4_K_M hanya ~2 GB dan cukup stabil untuk instruksi bahasa Indonesia serta output JSON. Benchmark internal menunjukkan 4.5/5 vs 2.1/5 untuk smollm2:135m. Model 7B/70B akan lebih akurat, tetapi tidak realistis untuk laptop penguji.”

## Q3: “Kenapa memakai nomic-embed-text?”

**Jawab:**
> “Karena menghasilkan 768 dimensi, berjalan lokal via Ollama, dan cukup baik untuk Bahasa Indonesia. Ukurannya juga ringan. Kita tidak perlu model embedding cloud yang menambah biaya dan melanggar privasi.”

## Q4: “Kenapa OpenSearch, bukan FAISS atau Chroma?”

**Jawab:**
> “OpenSearch memberi vector search k-NN, REST API, index management, dan Dashboards untuk inspeksi. Untuk demo dan pembelajaran, itu nilainya besar. FAISS lebih ringan, tetapi kita harus membangun sendiri lapisan API, persistence, dan observability. Kami juga menyiapkan fallback in-memory agar tidak bergantung penuh pada OpenSearch.”

## Q5: “Kenapa TOP_K = 5, bukan 3?”

**Jawab:**
> “Karena skor cosine memadat. Dokumen SOP yang panjang bisa kalah tipis dari kalimat pendek seperti daftar presiden. Pada pengujian, SOP sempat berada di peringkat #4. Menaikkan top-k ke 5 membuat dokumen tersebut tetap masuk konteks. Trade-off-nya token lebih banyak, tetapi masih aman di context window 8.192 token.”

## Q6: “Kenapa cosine, bukan L2?”

**Jawab:**
> “Karena output nomic-embed-text adalah unit vector. Untuk unit vector, ranking cosine, dot product, dan L2 identik secara matematis. Cosine lebih intuitif karena mengukur sudut makna, bukan panjang vektor.”

## Q7: “Apa yang terjadi kalau OpenSearch mati?”

**Jawab:**
> “RAG engine menangkap exception, lalu fallback ke in-memory cosine dari cache `.rag_index_cache.json`. User tidak melihat crash. Ini adalah graceful degradation. Kalau cache belum ada, RAG membangun ulang saat startup dan retry Ollama setiap 10 detik.”

## Q8: “Apa yang terjadi kalau Ollama mati?”

**Jawab:**
> “Frontend mendeteksi kegagalan koneksi dan beralih ke regex fallback untuk transaksi dasar. Kalau RAG sempat menemukan konteks, frontend bisa mengembalikan blok konteks pertama. Jadi aplikasi tetap berguna, meskipun kemampuan generatifnya turun.”

## Q9: “Bagaimana mengukur kualitas RAG?”

**Jawab:**
> “Saat ini kami menampilkan source dan skor cosine sebagai bukti retrieval. Untuk evaluasi formal, perlu gold QA set: top-1 source accuracy, hit@k, MRR, faithfulness, answer correctness, dan latency. Saya akui belum ada eval harness otomatis; itu roadmap berikutnya.”

## Q10: “Apakah upload knowledge bisa dari UI?”

**Jawab:**
> “Belum. Saat ini upload adalah file-based: taruh file di `knowledge-base/`, lalu jalankan ingest. Ini cukup untuk simulasi dan demo teknis. Kalau ingin tombol upload di browser, perlu endpoint baru di RAG engine dan UI; itu enhancement terpisah.”

## Q11: “Apakah model benar-benar tidak tahu sebelum knowledge?”

**Jawab:**
> “Model masih punya pretraining. Karena itu demo harus memakai fakta baru yang tidak mungkin ada di pretraining, seperti SOP Beasiswa Unggulan Nusantara dengan angka unik. Kalau memakai pertanyaan umum seperti ‘siapa presiden’, model bisa saja sudah tahu. Jadi kita menguji knowledge yang memang baru.”

## Q12: “Apa batasan terbesar sistem ini?”

**Jawab:**
> “Tiga hal: (1) ingest OpenSearch masih whole-file, belum chunk-level; (2) belum ada threshold relevansi dan reranker; (3) belum ada upload UI dan eval harness. Untuk prototipe, ini acceptable; untuk produksi, harus diperbaiki.”

---

# BAGIAN 5 — RISIKO DEMO & CARA MENGAMANKANNYA

| Risiko | Mitigasi |
|---|---|
| Ollama cold start / lambat | Pre-warm model sebelum demo; gunakan pertanyaan pendek |
| OpenSearch gagal start | Jalankan `vm.max_map_count`; atau gunakan fallback in-memory |
| Model menjawab benar tanpa RAG | Gunakan fakta fiktif/baru, bukan fakta umum |
| Model tetap salah setelah ingest | Cek `sources` di `/rag/query`; cek dokumen di OpenSearch; cek `top_k` |
| File baru tidak terlihat container | Cek bind mount `./knowledge-base:/app/knowledge-base:ro`; `docker compose exec rag ls` |
| Ingest tidak menambah dokumen | Pastikan file `.md` tidak tersembunyi; cek output ingest; cek `_count` |
| Demo terlalu lama | Siapkan file demo dan perintah di terminal; jangan mengetik live |
| Internet mati | Semua lokal; tidak butuh internet setelah image/model tersedia |
| Proyektor/layar kecil | Siapkan screenshot before/after sebagai backup |

---

# BAGIAN 6 — CHECKLIST SEBELUM PRESENTASI

## 6.1 Teknis

- [ ] `docker compose up -d --build` sukses.
- [ ] `docker compose --profile opensearch up -d` sukses.
- [ ] `docker compose ps` menunjukkan semua container up/healthy.
- [ ] `curl http://localhost:8080/rag/health` mengembalikan `ready: true`.
- [ ] `curl http://localhost:11434/api/tags` menampilkan `llama3.2:3b`, `nomic-embed-text`, `duoai-copilot`.
- [ ] `curl http://localhost:9200/_cluster/health` mengembalikan status `green`/`yellow`.
- [ ] Ingest awal sudah dijalankan: `docker compose exec rag python3 rag_engine.py --ingest-opensearch`.
- [ ] Dokumen demo `doc/beasiswa-unggulan-nusantara.md` sudah disiapkan, tetapi **belum** di-upload/di-ingest sampai demo dimulai.
  - Upload saat demo: buka **DuoAI Copilot** → ikon **📚** (Knowledge Base) → pilih `doc/beasiswa-unggulan-nusantara.md` → **Upload & Index** (Evolution v4 #3; langsung chunk + embed + index ke OpenSearch & in-memory). Alternatif CLI lama: salin ke `knowledge-base/` lalu `--ingest-opensearch`.
  - Dokumen berisi 4 section (Ketentuan Umum, Tahapan Pendaftaran, Kewajiban Penerima, Kontak Resmi) → 4 chunk.
- [ ] Panel DuoAI bisa dibuka dan toggle **Mesin** berfungsi.
- [ ] Sudah mencoba pertanyaan before/after minimal sekali.
- [ ] Screenshot/video backup sudah disiapkan.

## 6.2 Materi

- [ ] Slide 1–12 sudah final.
- [ ] Angka pusat sudah dihafal: 768, 800, 5, 32, 2 GB, 8.192, 120 s, 15 s.
- [ ] Bisa menjelaskan GARIP-OF: Guard → Ambil state → RAG → Interceptor → Prompt → Ollama → Fallback.
- [ ] Bisa menjelaskan perbedaan peran MLE vs DS vs DE.
- [ ] Bisa menjawab 12 Q&A di Bagian 4.
- [ ] Bisa mengakui batasan tanpa terdengar ragu.

## 6.3 Demo

- [ ] Urutan demo: jelaskan project → before → upload → after.
- [ ] File demo dan perintah sudah dibuka di terminal/tab terpisah.
- [ ] Toggle **Model Only** dan **RAG Aktif** sudah dicoba.
- [ ] Pertanyaan demo sudah disiapkan:
  - Before: “Berapa kuota, IPK minimal, dan masa pendaftaran Beasiswa Unggulan Nusantara 2026?”
  - After: pertanyaan yang sama.
- [ ] Perintah verifikasi sudah disiapkan:
  - `curl /rag/query`
  - `curl OpenSearch _count`
  - `docker compose exec rag ls`
- [ ] Rencana jika demo gagal: tunjukkan screenshot/video, lalu jelaskan penyebabnya.

---

# LAMPIRAN A — RINGKASAN SATU HALAMAN UNTUK DIHAFAL

```
PROJECT: DuoWallet + DuoAI Copilot
ROLE: ML Engineer — model serving, embedding, vector store, latency, fallback

STACK:
- LLM: Llama 3.2 3B Instruct, Q4_K_M, ~2 GB, Ollama :11434
- Embedding: nomic-embed-text, 768-D, Ollama
- Vector DB: OpenSearch :9200, index nala-academic-docs
- Retrieval: HNSW, nmslib, cosinesimil, TOP_K=5
- Web: Nginx :8080, proxy /api dan /rag
- RAG: Python stdlib :8000, tanpa pip

PIPELINE:
KB .md → chunk ~800 char → embed 768-D → OpenSearch k-NN
→ retrieve top-5 → inject system prompt → Llama 3.2 answer

ANGKA:
768 dimensi | 800 chunk | 5 top-k | 32 batch | 2 GB model
8.192 token | 120 s chat | 15 s RAG | 28,5 tok/s GPU | 2,1 tok/s CPU

3 LAPIS FALLBACK:
OpenSearch → cache in-memory cosine → regex frontend

DEMO 4 INSTRUKSI:
1. Project & RAG: arsitektur + pipeline
2. Before: toggle Model Only, tanya fakta baru → tidak tahu/halusinasi
3. Upload: taruh .md di knowledge-base, ingest OpenSearch, cek index
4. After: toggle RAG Aktif, tanya sama → jawaban tepat + source

BATASAN:
- ingest OpenSearch masih whole-file, belum chunk-level
- belum ada threshold relevansi / reranker
- belum ada upload UI
- model_only masih punya pretraining → gunakan fakta fiktif
```

---

# LAMPIRAN B — JAWABAN SINGKAT UNTUK DOSEN

**“Jadi RAG-nya di mana?”**  
> Di `rag_engine.py` dan `app/`. Dokumen di-chunk, di-embed, disimpan di OpenSearch, lalu di-retrieve dan dimasukkan ke prompt.

**“Buktikan AI-nya tidak tahu sebelum diberi knowledge.”**  
> Toggle Mesin ke **Model Only**, lalu tanya SOP Beasiswa Unggulan Nusantara yang belum ada di KB. Model akan mengaku tidak tahu atau mengarang.

**“Buktikan upload knowledge-nya.”**  
> Taruh file `.md` baru di `knowledge-base/`, jalankan `docker compose exec rag python3 rag_engine.py --ingest-opensearch`, lalu tunjukkan jumlah dokumen di OpenSearch bertambah dan field `embedding` terisi.

**“Buktikan setelah diberi knowledge jawabannya berubah.”**  
> Toggle Mesin ke **RAG Aktif**, tanya pertanyaan yang sama. Jawaban memuat angka yang persis dari dokumen, dan `/rag/query` menunjukkan `source: beasiswa-unggulan-nusantara.md`.

**“Kenapa modelnya kecil?”**  
> Target on-device, RAM 8–16 GB, tanpa cloud. 3B Q4_K_M ~2 GB; 7B/70B tidak realistis untuk laptop penguji.

**“Kalau OpenSearch mati?”**  
> Fallback ke in-memory cosine dari cache; user tidak melihat crash.

**“Kalau Ollama mati?”**  
> Fallback regex untuk transaksi dasar; aplikasi tetap jalan.

---

*Dokumen ini adalah draft. Sebelum presentasi, validasi ulang angka dan jalankan demo sekali lagi di laptop yang akan dipakai. Jika ada perubahan kode, perbarui nomor baris dan perintah di dokumen ini.*
