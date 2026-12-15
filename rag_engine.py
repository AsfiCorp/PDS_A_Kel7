#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DuoAI RAG Engine — retrieval-augmented context untuk DuoAI Copilot.
Embedding: nomic-embed-text via Ollama (/api/embed, fallback /api/embeddings).
100% stdlib Python (tanpa pip), sesuai prinsip zero-dependency DuoWallet.

Perintah:
  python3 rag_engine.py --serve      # bangun index lalu serve HTTP :8000
  python3 rag_engine.py --selftest   # uji retrieval (butuh Ollama + nomic-embed-text)
  python3 rag_engine.py --rebuild    # paksa bangun ulang index embedding
  python3 rag_engine.py --chunk-eval # audit kualitas hasil chunking (tanpa Ollama)
  python3 rag_engine.py --ingest-opensearch  # salin knowledge base ke OpenSearch

Observability: Langfuse (self-host) — trace tiap /query, /vision & generation.
Aktif hanya jika LANGFUSE_PUBLIC_KEY & LANGFUSE_SECRET_KEY diset.
"""
import base64
import binascii
import datetime
import hashlib
import json
import math
import mimetypes
import os
import re
import sys
import tempfile
import threading
import time
import traceback
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request as urlreq
from urllib.parse import unquote

try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

from app.vector_store import VectorStore
from app.ingest import ingest_documents
from app.state_db import (
    MAX_STATE_BYTES as STATE_MAX_BYTES,
    MAX_USERS_BYTES as USERS_MAX_BYTES,
    SITE_CONFIG_KEY,
    delete_state,
    get_config,
    get_state,
    init_db,
    list_users,
    save_state,
    save_users,
    set_config,
    valid_user_id,
)

try:
    init_db()
except Exception as _state_err:  # jangan gagalkan import bila disk belum siap
    print(f"[rag] peringatan: DB state belum siap: {_state_err}")

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")
# Module 12-16: OpenSearch VectorStore
OPENSEARCH_BASE_URL = os.environ.get("OPENSEARCH_BASE_URL", "")
OPENSEARCH_INDEX = os.environ.get("OPENSEARCH_INDEX", "nala-academic-docs")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_DIR = os.environ.get("KB_DIR", BASE_DIR)
# Module 15 & 16: dinaikkan ke 5 karena top-3 terlalu kecil (dokumen SOP kalah tipis dari kalimat pendek presiden)
TOP_K = int(os.environ.get("RAG_TOP_K", "5"))
# Chunking lanjutan (Module 17): batas karakter, overlap antar potongan, & panjang minimal
MAX_CHUNK = int(os.environ.get("RAG_MAX_CHUNK", "800"))
CHUNK_OVERLAP = int(os.environ.get("RAG_CHUNK_OVERLAP", "160"))
MIN_CHUNK = int(os.environ.get("RAG_MIN_CHUNK", "120"))
BATCH = 32
CACHE = os.path.join(BASE_DIR, ".rag_index_cache.json")
# Versi strategi chunking: ikut jadi kunci cache agar perubahan algoritma memicu re-embed
CHUNKER_VERSION = os.environ.get("RAG_CHUNKER_VERSION", "v3-breadcrumb-dedup")

# Vision (upload gambar) — model multimodal di Ollama
VISION_MODEL = os.environ.get("VISION_MODEL", "llama3.2-vision:11b")
VISION_MODEL_FALLBACKS = [
    m.strip()
    for m in os.environ.get("VISION_MODEL_FALLBACKS", "llava:7b,llava-llama3:8b,moondream:latest").split(",")
    if m.strip()
]
MAX_IMAGE_BYTES = int(float(os.environ.get("MAX_IMAGE_MB", "10")) * 1024 * 1024)
VISION_ENABLED = os.environ.get("VISION_ENABLED", "1").lower() not in ("0", "false", "no", "off")

# Observability: Langfuse (self-host). Nonaktif jika key kosong.
LANGFUSE_HOST = os.environ.get("LANGFUSE_HOST", "")
_lf_public = os.environ.get("LANGFUSE_PUBLIC_KEY", "")
_lf_secret = os.environ.get("LANGFUSE_SECRET_KEY", "")
# URL UI untuk membuka trace langsung (LANGFUSE_HOST bisa berupa host internal
# container seperti http://langfuse:3000, yang tidak bisa dibuka browser user).
LANGFUSE_TRACE_URL = os.environ.get("LANGFUSE_TRACE_URL", "").rstrip("/")

_vector_store = VectorStore(base_url=OPENSEARCH_BASE_URL) if OPENSEARCH_BASE_URL else None

_MD_DOCS = ["PANDUAN_PENGGUNA.md", "JOBDESK.md", "LAPORAN_STRATEGI_TRAINING_DUOAI.md"]
_JSONL_DOCS = ["duoai_training_dataset.jsonl"]

_chunks = []
_vectors = []
_ready = False


# ==========================================================================
# Langfuse — observability LLM (trace / span / generation) via REST ingestion
# Tanpa dependensi pip tambahan agar tetap "stdlib only" seperti prinsip proyek.
# ==========================================================================
class Langfuse:
    """Klien tipis Langfuse Public Ingestion API (/api/public/ingestion).

    Nonaktif otomatis (no-op) bila LANGFUSE_PUBLIC_KEY / SECRET_KEY belum diisi,
    sehingga RAG tetap berjalan normal walau Langfuse belum di-deploy.
    """

    API_PATH = "/api/public/ingestion"

    def __init__(self, host, public_key, secret_key, enabled=True):
        self.host = (host or "").rstrip("/")
        self.public_key = public_key or ""
        self.secret_key = secret_key or ""
        self.enabled = bool(enabled and self.host and self.public_key and self.secret_key)
        if not self.enabled:
            print("[langfuse] nonaktif (set LANGFUSE_HOST + PUBLIC/SECRET key untuk mengaktifkan)")

    @property
    def _auth(self):
        raw = f"{self.public_key}:{self.secret_key}".encode("utf-8")
        return "Basic " + base64.b64encode(raw).decode("ascii")

    @staticmethod
    def _uuid():
        return str(uuid.uuid4())

    @staticmethod
    def _now_iso(ts=None):
        return datetime.datetime.fromtimestamp(ts or time.time(), datetime.timezone.utc).isoformat()

    def _emit(self, batch, timeout=15):
        """Kirim batch event ke Langfuse. Gagal kirim tidak boleh mematikan RAG."""
        if not self.enabled or not batch:
            return False
        payload = {"batch": batch}
        req = urlreq.Request(
            self.host + self.API_PATH,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": self._auth},
        )
        try:
            with urlreq.urlopen(req, timeout=timeout) as r:
                r.read()
            return True
        except Exception as e:
            print(f"[langfuse] gagal kirim trace: {e}")
            return False

    def start(self, name, input_data=None, metadata=None, session_id=None, user_id=None, tags=None):
        """Mulai trace baru. Mengembalikan dict internal (atau None jika nonaktif)."""
        if not self.enabled:
            return None
        tid = self._uuid()
        self._emit([{
            "id": self._uuid(),
            "type": "trace-create",
            "timestamp": self._now_iso(),
            "body": {
                "id": tid,
                "name": name,
                "timestamp": self._now_iso(),
                "input": input_data,
                "metadata": metadata or {},
                "sessionId": session_id,
                "userId": user_id,
                "tags": tags or [],
            },
        }])
        return {"trace_id": tid, "start": time.time(), "spans": []}

    def span(self, trace, name, input_data=None, metadata=None, start=None):
        """Catat awal sebuah span (tahapan pipeline). Dikirim bersama saat end_span."""
        if not self.enabled or not trace:
            return None
        sid = self._uuid()
        rec = {
            "id": self._uuid(),
            "type": "span-create",
            "timestamp": self._now_iso(),
            "body": {
                "id": sid,
                "traceId": trace["trace_id"],
                "name": name,
                "startTime": self._now_iso(start),
                "input": input_data,
                "metadata": metadata or {},
            },
        }
        return {"span_id": sid, "start": start or time.time(), "trace_id": trace["trace_id"], "create": rec}

    def end_span(self, span, output=None, metadata=None, level=None, status_message=None):
        if not self.enabled or not span or not span.get("span_id"):
            return
        batch = []
        if span.get("create"):
            batch.append(span["create"])
        body = {
            "id": span["span_id"],
            "traceId": span["trace_id"],
            "endTime": self._now_iso(),
            "output": output,
        }
        if metadata:
            body["metadata"] = metadata
        batch.append({"id": self._uuid(), "type": "span-update",
                      "timestamp": self._now_iso(), "body": body})
        if level:
            batch.append({
                "id": self._uuid(),
                "type": "event-create",
                "timestamp": self._now_iso(),
                "body": {
                    "id": self._uuid(),
                    "traceId": span["trace_id"],
                    "name": "error" if level == "ERROR" else "log",
                    "level": level,
                    "statusMessage": status_message,
                },
            })
        self._emit(batch)

    def generation(self, trace, name, model, input_data=None, output=None,
                   usage=None, start=None, end=None, metadata=None,
                   level=None, status_message=None):
        """Catat pemanggilan LLM (prompt masuk, jawaban keluar, token usage, latency)."""
        if not self.enabled or not trace:
            return
        body = {
            "id": self._uuid(),
            "traceId": trace["trace_id"],
            "name": name,
            "startTime": self._now_iso(start),
            "endTime": self._now_iso(end),
            "model": model,
            "modelParameters": {"temperature": 0.1},
            "input": input_data,
            "output": output,
            "metadata": metadata or {},
        }
        if usage:
            body["usage"] = usage
        if level:
            body["level"] = level
        if status_message:
            body["statusMessage"] = status_message
        self._emit([{"id": self._uuid(), "type": "generation-create",
                     "timestamp": self._now_iso(), "body": body}])

    def finish(self, trace, output=None, metadata=None, level=None, status_message=None):
        """Tutup trace (isi output akhir, metadata, status)."""
        if not self.enabled or not trace:
            return
        body = {"id": trace["trace_id"], "endTime": self._now_iso(), "output": output}
        if metadata:
            body["metadata"] = metadata
        if level:
            body["level"] = level
        if status_message:
            body["statusMessage"] = status_message
        self._emit([{"id": self._uuid(), "type": "trace-update",
                     "timestamp": self._now_iso(), "body": body}])

    def score(self, trace_id, name, value, comment=None):
        """Kirim score manual (mis. feedback user 👍/👎 atau relevansi retrieval)."""
        if not self.enabled or not trace_id:
            return False
        return self._emit([{
            "id": self._uuid(),
            "type": "score-create",
            "timestamp": self._now_iso(),
            "body": {
                "id": self._uuid(),
                "traceId": trace_id,
                "name": name,
                "value": value,
                "comment": comment,
            },
        }])


LANGFUSE = Langfuse(LANGFUSE_HOST, _lf_public, _lf_secret)


def _is_atomic_block(block):
    """Blok yang tidak boleh dipotong: tabel markdown atau code fence."""
    s = block.lstrip()
    if s.startswith("```"):
        return True
    lines = [ln for ln in block.splitlines() if ln.strip()]
    if len(lines) >= 2 and lines[0].strip().startswith("|") and lines[1].strip().startswith("|"):
        return True
    return False


def _is_heading_only(block, stack_titles):
    """True jika blok hanya berisi baris heading (kepala bab tanpa isi).

    Section semacam ini sering muncul sebagai chunk paling mirip query di k-NN
    (teks pendek & fokus -> vektor "tajam") padahal tidak memuat jawaban apa pun.
    """
    titles = {t[1] for t in stack_titles}
    lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
    if not lines:
        return True
    for ln in lines:
        m = re.match(r"^#{1,6}\s+(.+)$", ln)
        if m and m.group(1).strip() in titles:
            continue
        if set(ln) <= {"-", "*", "=", "_", " ", "|"}:  # garis pemisah horizontal
            continue
        return False
    return True


def _split_blocks(body):
    """Pecah body section menjadi unit: blok atomik utuh, paragraf lain per '\\n\\n'."""
    raw_blocks = [b for b in body.split("\n\n")]
    blocks, buf = [], []
    in_code = False
    for b in raw_blocks:
        if b.lstrip().startswith("```"):
            buf.append(b)
            if b.count("```") % 2 == 1:
                in_code = not in_code
            if not in_code:
                blocks.append("\n\n".join(buf))
                buf = []
            continue
        if in_code:
            buf.append(b)
            continue
        if b.strip():
            blocks.append(b)
    if buf:
        blocks.append("\n\n".join(buf))
    return blocks


def _pack_blocks(blocks, max_chunk, overlap):
    """Gabungkan blok jadi chunk <= max_chunk, dengan overlap karakter dari chunk sebelumnya."""
    chunks, cur, size = [], [], 0
    for b in blocks:
        blen = len(b)
        if cur and size + blen + 2 > max_chunk:
            chunk_text = "\n\n".join(cur)
            chunks.append(chunk_text)
            # Overlap: ambil ekor chunk sebelumnya agar konteks kalimat tidak hilang
            if overlap > 0:
                tail = chunk_text[-overlap:]
                # Hindari memotong di tengah kata
                sp = tail.find(" ")
                if sp > 0:
                    tail = tail[sp + 1:]
                cur, size = [tail], len(tail)
            else:
                cur, size = [], 0
        cur.append(b)
        size += blen + 2
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks


def _split_md(text, source):
    """Pecah markdown dengan breadcrumb heading (H1>H2>H3), overlap, & blok atomik.

    Peningkatan vs versi awal:
      - breadcrumb judul lengkap (bukan hanya heading terakhir) -> retrieval lebih presisi
      - overlap antar chunk (CHUNK_OVERLAP) -> kalimat terpotong tidak kehilangan konteks
      - tabel markdown & code fence tidak pernah dipotong di tengah
      - chunk terlalu pendek (< MIN_CHUNK) digabung ke chunk sebelumnya
    """
    lines = text.splitlines()
    sections, stack, buf = [], [], []
    for ln in lines:
        m = re.match(r"^(#{1,3}) (.+)$", ln)
        if m:
            if buf:
                sections.append((list(stack), "\n".join(buf)))
            level = len(m.group(1))
            stack = [t for t in stack if t[0] < level]
            stack.append((level, m.group(2).strip()))
            buf = [ln]
        else:
            buf.append(ln)
    if buf:
        sections.append((list(stack), "\n".join(buf)))

    out = []
    for stack_titles, body in sections:
        crumbs = " > ".join(t[1] for t in stack_titles) or "pendahuluan"
        blocks = _split_blocks(body)
        if not blocks:
            continue
        # Section yang isinya hanya baris heading (kepala bab tanpa isi) tidak
        # layak jadi chunk sendiri -> anak section yang menyusul tetap membawa
        # breadcrumb lengkap lewat stack heading, jadi tidak ada info yang hilang.
        # Ini mencegah chunk "heading-only" yang skor k-NN-nya tinggi tapi
        # nol informasi (antipola retrieval yang dibahas Module 15 Bagian 9).
        meaningful = [b for b in blocks if not _is_heading_only(b, stack_titles)]
        if not meaningful:
            continue
        blocks = meaningful
        packed = _pack_blocks(blocks, MAX_CHUNK, CHUNK_OVERLAP)
        # Gabungkan potongan yang terlalu pendek (sisa overlap / judul singkat)
        # ke tetangga kiri, atau ke kanan bila belum ada tetangga kiri.
        merged = []
        for p in packed:
            if len(p.strip()) < MIN_CHUNK:
                if merged and len(merged[-1]) + len(p) + 2 <= MAX_CHUNK + MIN_CHUNK:
                    merged[-1] = merged[-1] + "\n\n" + p
                    continue
                if p.strip():
                    merged.append(p)
                    continue
                continue
            merged.append(p)
        if not merged:
            continue
        for i, para in enumerate(merged):
            tag = f"{source} > {crumbs}" + (f" (bagian {i + 1})" if len(merged) > 1 else "")
            out.append({"text": f"[{tag}]\n{para}", "source": tag})
    return out


def _split_jsonl(path, source):
    """Pecah dataset ChatML menjadi chunk FAQ Q/A."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msgs = rec.get("messages", [])
            u = next((m.get("content", "") for m in msgs if m.get("role") == "user"), "")
            a = next((m.get("content", "") for m in msgs if m.get("role") == "assistant"), "")
            if u and a:
                cat = rec.get("category", "umum")
                text = f"[FAQ {cat}] Tanya: {u}\nJawab: {a}"[: MAX_CHUNK + 200]
                out.append({"text": text, "source": f"{source}#{cat}"})
    return out


def _get(path, timeout=30):
    """GET JSON dari Ollama (mis. /api/tags untuk daftar model terpasang)."""
    req = urlreq.Request(OLLAMA_HOST.rstrip("/") + path, method="GET")
    with urlreq.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _post(path, payload, timeout=120):
    req = urlreq.Request(
        OLLAMA_HOST.rstrip("/") + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlreq.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def embed_texts(texts):
    """Embed daftar teks via /api/embed (batch), fallback per-item /api/embeddings."""
    embs = []
    for i in range(0, len(texts), BATCH):
        part = texts[i : i + BATCH]
        got = None
        try:
            res = _post("/api/embed", {"model": EMBED_MODEL, "input": part})
            e = res.get("embeddings")
            if e and len(e) == len(part):
                got = e
        except Exception:
            got = None
        if got is None:
            got = []
            for t in part:
                try:
                    res = _post("/api/embeddings", {"model": EMBED_MODEL, "prompt": t[:2000]})
                    got.append(res.get("embedding") or [])
                except Exception:
                    got.append([])
        embs.extend(got)
    return embs


def _cos(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def kb_folder():
    """Folder knowledge base aktif (dipakai build_index, chunk_eval, ingest, upload)."""
    env_dir = os.environ.get("KB_DIR")
    if env_dir and os.path.isdir(env_dir):
        return env_dir
    default = os.path.join(BASE_DIR, "knowledge-base")
    return default if os.path.isdir(default) else KB_DIR


KB_FILENAME_RE = re.compile(r"^[A-Za-z0-9_\-][A-Za-z0-9_\-\. ]{0,78}\.md$")
MAX_KB_BYTES = int(float(os.environ.get("MAX_KB_MB", "2")) * 1024 * 1024)
MAX_KB_CHUNKS = int(os.environ.get("MAX_KB_CHUNKS", "80"))
_kb_lock = threading.Lock()


def valid_kb_filename(name):
    """True bila nama file .md aman (basename, tanpa traversal)."""
    if not isinstance(name, str):
        return False
    if ".." in name or "/" in name or "\\" in name or name.startswith("."):
        return False
    return bool(KB_FILENAME_RE.match(name))


def _chunk_owner(source):
    """Nama file pemilik chunk dari field source (breadcrumb 'file.md > H1' atau 'data.jsonl#cat')."""
    head = str(source or "").split(" > ", 1)[0]
    if "#" in head:
        head = head.split("#", 1)[0]
    return head


def _collect_chunks():
    """Kumpulkan seluruh chunk dari JSONL + knowledge-base (urutan kanonik sama dengan build_index)."""
    chunks = []
    for name in _JSONL_DOCS:
        for folder in [KB_DIR, BASE_DIR]:
            p = os.path.join(folder, name)
            if os.path.exists(p):
                chunks += _split_jsonl(p, name)
                break
    folder = kb_folder()
    if os.path.isdir(folder):
        for fname in sorted(os.listdir(folder)):
            if fname.endswith(".md"):
                fp = os.path.join(folder, fname)
                with open(fp, encoding="utf-8") as f:
                    chunks += _split_md(f.read(), fname)
    if not chunks:
        for name in _MD_DOCS:
            for guess in [KB_DIR, BASE_DIR, os.path.join(BASE_DIR, "doc")]:
                p = os.path.join(guess, name)
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        chunks += _split_md(f.read(), name)
                    break
    return chunks


def _write_cache(chunks, vectors):
    """Tulis ulang .rag_index_cache.json dengan signature yang sama seperti build_index."""
    try:
        sig = hashlib.md5(
            (CHUNKER_VERSION + "\x00" + "\x00".join(ch["text"] for ch in chunks)).encode("utf-8")
        ).hexdigest()
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump({"model": EMBED_MODEL, "sig": sig, "chunker": CHUNKER_VERSION,
                       "chunks": chunks, "vectors": vectors}, f)
        return True
    except Exception as e:
        print(f"[rag] gagal menulis cache: {e}")
        return False


def _rebuild_memory_index(precomputed=None):
    """Sinkronkan _chunks/_vectors dengan isi KB di disk; vektor lama dipakai ulang (reuse by text).

    precomputed: dict {text: vector} opsional (hasil embed upload) agar tidak embed dua kali.
    """
    global _chunks, _vectors, _ready
    with _kb_lock:
        old_map = {c["text"]: v for c, v in zip(_chunks, _vectors) if v}
    if precomputed:
        for text, vec in precomputed.items():
            if vec:
                old_map[text] = vec
    chunks = _collect_chunks()
    if not chunks:
        return False
    missing = [i for i, c in enumerate(chunks) if c["text"] not in old_map]
    vectors = [old_map.get(c["text"]) for c in chunks]
    if missing:
        new_vecs = embed_texts([chunks[i]["text"] for i in missing])
        for j, i in enumerate(missing):
            vectors[i] = new_vecs[j] if j < len(new_vecs) else []
    ok = all(v for v in vectors)
    with _kb_lock:
        _chunks, _vectors, _ready = chunks, vectors, ok
    if ok:
        _write_cache(chunks, vectors)
    return ok


def _opensearch_delete_file(filename):
    """Hapus dokumen OpenSearch milik satu file (legacy _id=filename + chunk metadata.file)."""
    if not _vector_store:
        return 0
    removed = 0
    try:
        if _vector_store.delete_document(OPENSEARCH_INDEX, filename):
            removed += 1
    except Exception as e:
        print(f"[rag] hapus legacy doc '{filename}' gagal: {e}")
    try:
        removed += _vector_store.delete_by_query(
            OPENSEARCH_INDEX, {"term": {"metadata.file.keyword": filename}})
    except Exception as e:
        print(f"[rag] delete_by_query '{filename}' gagal: {e}")
    return removed


def _opensearch_index_chunks(filename, chunks, vectors):
    """Ganti dokumen OpenSearch milik satu file dengan chunk-level (doc_id filename#i)."""
    if not _vector_store:
        return False
    try:
        _vector_store.ensure_index(OPENSEARCH_INDEX)
    except Exception as e:
        print(f"[rag] ensure_index OpenSearch gagal: {e}")
        return False
    _opensearch_delete_file(filename)
    try:
        for i, (ch, vec) in enumerate(zip(chunks, vectors)):
            _vector_store.index_document(
                OPENSEARCH_INDEX,
                doc_id=f"{filename}#{i}",
                text=ch["text"],
                embedding=vec,
                metadata={"source": ch["source"], "file": filename, "chunk_index": i,
                          "chunker": CHUNKER_VERSION, "chars": len(ch["text"])},
            )
        return True
    except Exception as e:
        print(f"[rag] index chunk OpenSearch gagal untuk '{filename}': {e}")
        return False


def _list_kb_files(folder=None):
    """Daftar file .md di folder KB (nama, ukuran, mtime) — untuk GET /ingest/files."""
    folder = folder or kb_folder()
    out = []
    if not os.path.isdir(folder):
        return out
    for fname in sorted(os.listdir(folder)):
        if not fname.endswith(".md"):
            continue
        fp = os.path.join(folder, fname)
        if not os.path.isfile(fp):
            continue
        try:
            st = os.stat(fp)
            out.append({"file": fname, "size": st.st_size,
                        "modified": datetime.datetime.fromtimestamp(
                            st.st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        except OSError:
            out.append({"file": fname, "size": 0, "modified": None})
    return out


def ingest_kb_file(filename, content, uploaded_by=None):
    """Validasi + simpan file .md ke knowledge-base, chunk, embed, index (memory + OpenSearch).

    Terbuka untuk semua akun (tanpa guard role); uploaded_by hanya dicatat untuk audit.
    Mengembalikan (http_status, body_dict).
    """
    if not valid_kb_filename(filename):
        return 400, {"error": "nama file tidak valid (harus *.md, tanpa path/traversal)"}
    if not isinstance(content, str) or not content.strip():
        return 400, {"error": "field 'content' (teks markdown) wajib diisi"}
    content = content.replace("\r\n", "\n").replace("\r", "\n")
    raw = content.encode("utf-8")
    if len(raw) > MAX_KB_BYTES:
        return 413, {"error": f"dokumen melebihi batas {MAX_KB_BYTES // (1024 * 1024)} MB"}
    chunks = _split_md(content, filename)
    if not chunks:
        return 422, {"error": "dokumen tidak menghasilkan chunk (isi kosong / tanpa konten)"}
    if len(chunks) > MAX_KB_CHUNKS:
        return 413, {"error": f"dokumen terlalu panjang ({len(chunks)} chunk > {MAX_KB_CHUNKS})"}

    # Embed dulu sebelum menulis disk: gagal embed -> file lama (bila ada) tidak tersentuh.
    vectors = embed_texts([c["text"] for c in chunks])
    if not vectors or len(vectors) != len(chunks) or any(not v for v in vectors):
        return 502, {"error": "gagal membuat embedding (Ollama + nomic-embed-text siap?)"}

    folder = kb_folder()
    try:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, filename)
        tmp = path + ".tmp-" + uuid.uuid4().hex[:8]
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(tmp, path)
    except Exception as e:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        return 500, {"error": "gagal menyimpan dokumen", "detail": str(e)}

    indexed = _opensearch_index_chunks(filename, chunks, vectors)
    ok = _rebuild_memory_index({c["text"]: v for c, v in zip(chunks, vectors)})
    print(f"[rag] upload KB: {filename} ({len(chunks)} chunk, os={'ya' if indexed else 'tidak'}, "
          f"memory={'ya' if ok else 'tidak'}) oleh {uploaded_by or 'anonim'}")
    return 200, {
        "ok": True,
        "file": filename,
        "chunks": len(chunks),
        "indexed": bool(indexed),
        "engine": "opensearch" if indexed else ("in-memory" if ok else "none"),
        "bytes": len(raw),
        "uploaded_by": uploaded_by,
    }


def build_index(force=False, lf_trace=None):
    """Bangun (atau muat dari cache) index vektor seluruh knowledge base."""
    global _chunks, _vectors, _ready
    chunks = _collect_chunks()

    if not chunks:
        print("[rag] PERINGATAN: tidak ada dokumen knowledge base ditemukan")
        return False

    # Sidik jari isi KB: dokumen bisa di-edit (bind mount) tanpa jumlah chunk berubah.
    # CHUNKER_VERSION ikut dihitung agar perubahan algoritma chunking memicu re-embed.
    sig = hashlib.md5(
        (CHUNKER_VERSION + "\x00" + "\x00".join(ch["text"] for ch in chunks)).encode("utf-8")
    ).hexdigest()

    if not force and os.path.exists(CACHE):
        try:
            with open(CACHE, encoding="utf-8") as f:
                c = json.load(f)
            if c.get("model") == EMBED_MODEL and c.get("sig") == sig:
                _chunks, _vectors, _ready = c["chunks"], c["vectors"], True
                print(f"[rag] index dimuat dari cache: {len(_chunks)} chunk")
                return True
        except Exception:
            pass

    t0 = time.time()
    lf_span = LANGFUSE.span(lf_trace, "embed-knowledge-base",
                            input_data={"chunks": len(chunks), "model": EMBED_MODEL},
                            metadata={"chunker": CHUNKER_VERSION, "force": bool(force)})
    _chunks = chunks
    _vectors = embed_texts([c["text"] for c in chunks])
    ok = all(len(v) > 0 for v in _vectors)
    _ready = ok
    if ok:
        _write_cache(_chunks, _vectors)
    elapsed = time.time() - t0
    print(f"[rag] index dibangun: {len(_chunks)} chunk dalam {elapsed:.1f}s (ready={ok})")
    LANGFUSE.end_span(lf_span, output={"chunks": len(_chunks), "ready": ok},
                      metadata={"duration_s": round(elapsed, 2)})
    return ok


def query(q, top_k=TOP_K, lf_trace=None, lf_extra=None):
    """Retrieve top-k chunk paling relevan untuk pertanyaan q via OpenSearch k-NN (fallback: in-memory)."""
    t_start = time.time()
    sp_embed = LANGFUSE.span(lf_trace, "embed-query",
                             input_data={"query": q, "model": EMBED_MODEL})
    qv = embed_texts([q])[0]
    LANGFUSE.end_span(sp_embed, output={"dim": len(qv)},
                      metadata={"duration_s": round(time.time() - t_start, 3)})

    # Module 16: coba retrieval lewat OpenSearch VectorStore jika tersedia
    if _vector_store:
        t_os = time.time()
        sp_os = LANGFUSE.span(lf_trace, "knn-search-opensearch",
                              input_data={"index": OPENSEARCH_INDEX, "top_k": top_k})
        try:
            hits = _vector_store.search(OPENSEARCH_INDEX, qv, k=top_k)
            if hits:
                parts, sources = [], []
                for h in hits:
                    src = h.get("_source", {})
                    text = src.get("text", "")
                    meta = src.get("metadata", {})
                    source_name = meta.get("source", h.get("_id", "opensearch"))
                    score = h.get("_score", 0.0)
                    if text:
                        parts.append(text)
                        sources.append({"source": source_name, "score": round(score, 4)})
                if parts:
                    LANGFUSE.end_span(sp_os, output={"hits": len(parts), "sources": sources},
                                      metadata={"duration_s": round(time.time() - t_os, 3)})
                    return {"context": "\n\n---\n\n".join(parts), "sources": sources, "engine": "opensearch"}
            LANGFUSE.end_span(sp_os, output={"hits": 0}, metadata={"duration_s": round(time.time() - t_os, 3)})
        except Exception as e:
            # OpenSearch tidak aktif / belum ter-index, lanjut fallback in-memory
            LANGFUSE.end_span(sp_os, output={"error": str(e)}, level="WARNING",
                              status_message="OpenSearch gagal, fallback in-memory",
                              metadata={"duration_s": round(time.time() - t_os, 3)})

    if not _ready:
        return {"context": "", "sources": [], "engine": "none"}

    t_mem = time.time()
    sp_mem = LANGFUSE.span(lf_trace, "knn-search-in-memory",
                           input_data={"top_k": top_k, "vectors": len(_vectors)})
    scored = sorted(((_cos(qv, v), i) for i, v in enumerate(_vectors)), reverse=True)
    parts, sources = [], []
    for score, i in scored[: max(1, min(top_k, 8))]:
        if score <= 0.0:
            continue
        parts.append(_chunks[i]["text"])
        sources.append({"source": _chunks[i]["source"], "score": round(score, 4)})
    LANGFUSE.end_span(sp_mem, output={"hits": len(parts), "sources": sources},
                      metadata={"duration_s": round(time.time() - t_mem, 3)})
    return {"context": "\n\n---\n\n".join(parts), "sources": sources, "engine": "in-memory"}


def _normalize_usage(res):
    """Ambil token usage dari respons Ollama (format /api/chat & /api/generate)."""
    pe = res.get("prompt_eval_count")
    ec = res.get("eval_count")
    if pe is None and ec is None:
        return None
    usage = {}
    if pe is not None:
        usage["input"] = int(pe)
    if ec is not None:
        usage["output"] = int(ec)
    if pe is not None and ec is not None:
        usage["total"] = int(pe) + int(ec)
    return usage or None


def _vision_candidates():
    """Urutan model yang dicoba: VISION_MODEL lalu fallback-nya."""
    seen, chain = set(), []
    for m in [VISION_MODEL] + list(VISION_MODEL_FALLBACKS):
        if m and m not in seen:
            seen.add(m)
            chain.append(m)
    return chain


def _available_vision_models():
    """Return model names reported by Ollama, without pulling anything."""
    if not VISION_ENABLED:
        return set()
    try:
        result = _get("/api/tags", timeout=10)
        return {str(item.get("name", "")).strip()
                for item in result.get("models", []) if item.get("name")}
    except Exception as exc:
        print(f"[rag] gagal mengecek model vision Ollama: {exc}")
        return set()


def _vision_model_status():
    available = _available_vision_models()
    candidates = _vision_candidates()
    selected = next((model for model in candidates if model in available), None)
    return {
        "enabled": bool(selected),
        "configured": VISION_ENABLED,
        "model": selected or VISION_MODEL,
        "available_models": sorted(available),
        "candidates": candidates,
        "status": "ready" if selected else "unavailable",
    }


def _split_data_url(image):
    """Terima data URL (data:image/png;base64,xxx) atau base64 murni -> (mime, b64)."""
    s = (image or "").strip()
    m = re.match(r"^data:([^;,]+);base64,(.+)$", s, re.S)
    if m:
        return m.group(1), m.group(2)
    return None, s


def vision_answer(question, image_b64, mime=None, lf_trace=None, session_id=None):
    """Kirim gambar + pertanyaan ke model multimodal Ollama. Return dict hasil."""
    t0 = time.time()
    if not VISION_ENABLED:
        return {"error": "fitur vision dinonaktifkan", "detail": "VISION_ENABLED=0",
                "hint": "Set VISION_ENABLED=1 dan sediakan model multimodal Ollama."}
    prompt = (question or "").strip() or "Jelaskan isi gambar ini secara rinci dan akurat."
    tried, last_err = [], None

    available = _available_vision_models()
    candidates = [model for model in _vision_candidates() if model in available]
    if not candidates:
        return {"error": "model vision tidak tersedia",
                "detail": "Tidak ada model multimodal yang sudah terpasang di Ollama.",
                "tried_models": [],
                "hint": "Pasang model vision saat storage tersedia: ollama pull llama3.2-vision:11b"}

    for model in candidates:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt, "images": [image_b64]}],
            "stream": False,
            "options": {"temperature": 0.1},
        }
        g_start = time.time()
        try:
            res = _post("/api/chat", payload, timeout=300)
            answer = ((res.get("message") or {}).get("content") or res.get("response") or "").strip()
            if not answer:
                raise RuntimeError("jawaban kosong")
            LANGFUSE.generation(
                lf_trace, "vision-ollama", model,
                input_data={"prompt": prompt, "image_mime": mime, "image_bytes_b64": len(image_b64)},
                output=answer, usage=_normalize_usage(res),
                start=g_start, end=time.time(),
                metadata={"duration_s": round(time.time() - g_start, 2), "attempts": tried + [model]},
            )
            return {
                "answer": answer,
                "model": model,
                "mime": mime,
                "engine": "ollama-vision",
                "elapsed_s": round(time.time() - t0, 2),
                "fallbacks_tried": tried,
            }
        except Exception as e:
            last_err = e
            tried.append(model)
            LANGFUSE.generation(
                lf_trace, "vision-ollama", model,
                input_data={"prompt": prompt, "image_mime": mime},
                output=None, start=g_start, end=time.time(),
                level="ERROR", status_message=str(e),
                metadata={"duration_s": round(time.time() - g_start, 2)},
            )
            print(f"[rag] vision model '{model}' gagal: {e}")

    return {
        "error": "model vision tidak tersedia",
        "detail": str(last_err) if last_err else "unknown",
        "tried_models": tried,
        "hint": f"Jalankan di container ollama: ollama pull {VISION_MODEL}",
    }


def _num(n):
    """Koersi aman ke float (data user bisa saja berisi string/None)."""
    try:
        return float(n or 0)
    except Exception:
        return 0.0


def _fmt_rp(n):
    """Format angka rupiah ringkas untuk konteks prompt (mis. Rp1.250.000)."""
    v = int(round(_num(n)))
    sign = "-" if v < 0 else ""
    return f"{sign}Rp{abs(v):,}".replace(",", ".")


def _state_items(section):
    return section if isinstance(section, list) else []


def build_user_state_context(user_id, max_transactions=8, max_chars=4000):
    """Ringkas state keuangan user dari SQLite (app/state_db.py) jadi konteks prompt.

    Hanya membaca user_id yang diberikan pemanggil (tidak pernah user lain).
    Mengembalikan string kosong bila user_id kosong / state tidak ada / error.
    """
    if not user_id:
        return ""
    try:
        row = get_state(user_id)
    except Exception as e:
        print(f"[rag] gagal membaca state user '{user_id}': {e}")
        return ""
    if not row or not isinstance(row.get("data"), dict):
        return ""
    data = row["data"]
    lines = []

    user = data.get("currentUser") if isinstance(data.get("currentUser"), dict) else {}
    if user.get("name") or user.get("email"):
        lines.append(f"User aktif: {user.get('name', '-')} ({user.get('email', '-')}, role={user.get('role', '-')})")

    wallets = [w for w in _state_items(data.get("wallets")) if isinstance(w, dict)]
    personal = sum(_num(w.get("balance")) for w in wallets if w.get("scope") == "personal")
    collab = sum(_num(w.get("balance")) for w in wallets if w.get("scope") == "collab")
    lines.append(f"Total saldo pribadi: {_fmt_rp(personal)}; kas bersama: {_fmt_rp(collab)}")
    if wallets:
        lines.append("Dompet: " + "; ".join(
            f"{w.get('name', 'Dompet')} ({w.get('scope', '-')}) {_fmt_rp(w.get('balance'))}" for w in wallets
        ))

    budgets = data.get("budgets") if isinstance(data.get("budgets"), dict) else {}
    for scope in ("personal", "collab"):
        items = [b for b in _state_items(budgets.get(scope)) if isinstance(b, dict)]
        if items:
            lines.append(f"Anggaran {scope}: " + "; ".join(
                f"{b.get('category', '-')} {_fmt_rp(b.get('spent'))}/{_fmt_rp(b.get('limit'))}" for b in items
            ))

    goals = data.get("goals") if isinstance(data.get("goals"), dict) else {}
    for scope in ("personal", "collab"):
        items = [g for g in _state_items(goals.get(scope)) if isinstance(g, dict)]
        if items:
            lines.append(f"Target tabungan {scope}: " + "; ".join(
                f"{g.get('name', '-')} {_fmt_rp(g.get('saved') if g.get('saved') is not None else g.get('current'))}"
                f"/{_fmt_rp(g.get('target'))} (status {g.get('status', '-')})"
                for g in items
            ))

    bills = data.get("bills") if isinstance(data.get("bills"), dict) else {}
    for scope in ("personal", "collab"):
        items = [b for b in _state_items(bills.get(scope)) if isinstance(b, dict)]
        if items:
            lines.append(f"Tagihan {scope}: " + "; ".join(
                f"{b.get('name', '-')} {_fmt_rp(b.get('amount'))} ({b.get('status', '-')})" for b in items
            ))

    txs = [t for t in _state_items(data.get("transactions")) if isinstance(t, dict)]
    if txs:
        lines.append(f"Transaksi terakhir (total {len(txs)}): " + "; ".join(
            f"{t.get('date', '-')} {t.get('merchant') or t.get('title') or 'Transaksi'} "
            f"{'+' if _num(t.get('amount')) >= 0 else '-'}{_fmt_rp(abs(_num(t.get('amount'))))} "
            f"[{t.get('category', '-')}{', shared' if t.get('shared') else ''}]"
            for t in txs[:max_transactions]
        ))
    debt = sum(_num(t.get("dimasOwes")) for t in txs if t.get("shared") and not t.get("isSettled"))
    if debt:
        lines.append(f"Total utang patungan belum lunas (Dimas owes): {_fmt_rp(debt)}")

    # Safe-to-Spend harian — rumus sama dengan frontend DuoState.getSafeToSpendDaily
    unpaid_bills = sum(
        _num(b.get("amount")) for b in _state_items(bills.get("personal"))
        if isinstance(b, dict) and b.get("status") != "Paid"
    )
    goals_commit = sum(
        _num(g.get("monthlyCommitment")) for g in _state_items(goals.get("personal"))
        if isinstance(g, dict)
    )
    raw_buffer = data.get("safetyBuffer")
    buffer_rp = _num(raw_buffer) if isinstance(raw_buffer, (int, float)) else 500000
    raw_days = data.get("daysLeftInMonth")
    days = max(1, int(_num(raw_days))) if isinstance(raw_days, (int, float)) and raw_days else 8
    safe_daily = int(max(0, personal - unpaid_bills - goals_commit - buffer_rp)) // days
    lines.append(
        f"Safe-to-Spend harian (estimasi backend): {_fmt_rp(safe_daily)}/hari "
        f"(saldo pribadi {_fmt_rp(personal)} - tagihan belum bayar {_fmt_rp(unpaid_bills)} "
        f"- komitmen goal {_fmt_rp(goals_commit)} - buffer {_fmt_rp(buffer_rp)}) / {days} hari"
    )
    if isinstance(data.get("monthlyIncome"), (int, float)) and data.get("monthlyIncome"):
        lines.append(f"Pemasukan bulanan: {_fmt_rp(data.get('monthlyIncome'))}")

    context = "\n".join(f"- {ln}" for ln in lines)
    if len(context) > max_chars:
        context = context[:max_chars].rsplit("\n", 1)[0] + "\n- ...(ringkasan dipotong)"
    return context


def chat_answer(question, context="", lf_trace=None, session_id=None, model=None, user_context=""):
    """Generation LLM (duoai-copilot) dengan konteks RAG — dicatat sebagai span generation."""
    from app.rag_prompt import build_messages  # helper prompt terpusat

    mdl = model or os.environ.get("LLM_MODEL", "duoai-copilot")
    messages = build_messages(question, context, user_context=user_context)
    g_start = time.time()
    try:
        res = _post("/api/chat", {"model": mdl, "messages": messages,
                                  "stream": False, "options": {"temperature": 0.1}}, timeout=300)
        raw = ((res.get("message") or {}).get("content") or res.get("response") or "").strip()
        LANGFUSE.generation(
            lf_trace, "llm-chat", mdl,
            input_data={"messages": messages, "context_chars": len(context or "")},
            output=raw, usage=_normalize_usage(res),
            start=g_start, end=time.time(),
            metadata={"duration_s": round(time.time() - g_start, 2), "rag": bool(context),
                      "user_state": bool(user_context)},
        )
        return {"answer": raw, "model": mdl, "engine": "ollama-chat",
                "elapsed_s": round(time.time() - g_start, 2)}
    except Exception as e:
        LANGFUSE.generation(
            lf_trace, "llm-chat", mdl, input_data={"messages": messages},
            output=None, start=g_start, end=time.time(),
            level="ERROR", status_message=str(e),
        )
        return {"error": "gagal memanggil model LLM", "detail": str(e)}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-DuoAI-Session, X-DuoAI-User")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else "{}"
        return json.loads(raw or "{}")

    def _session(self, payload=None):
        sid = self.headers.get("X-DuoAI-Session") or (payload or {}).get("session_id")
        uid = self.headers.get("X-DuoAI-User") or (payload or {}).get("user_id")
        return sid, uid

    def do_OPTIONS(self):
        self._send(204, {})

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/health"):
            vision = _vision_model_status()
            self._send(200, {
                "status": "ok",
                "ready": _ready,
                "chunks": len(_chunks),
                "embed_model": EMBED_MODEL,
                "chunker": CHUNKER_VERSION,
                "vision_model": vision["model"],
                "vision": vision,
                "langfuse": LANGFUSE.enabled,
                "engine": "opensearch" if _vector_store else "in-memory",
            })
        elif path == "/config":
            vision = _vision_model_status()
            self._send(200, {
                "vision_enabled": vision["enabled"],
                "vision_model": vision["model"],
                "vision_fallbacks": VISION_MODEL_FALLBACKS,
                "vision_status": vision["status"],
                "max_image_mb": MAX_IMAGE_BYTES // (1024 * 1024),
                "top_k": TOP_K,
                "chunker": CHUNKER_VERSION,
                "max_chunk": MAX_CHUNK,
                "chunk_overlap": CHUNK_OVERLAP,
                "langfuse": LANGFUSE.enabled,
                # URL untuk membuka trace di UI Langfuse (dipakai tombol "Lihat trace")
                "langfuse_trace_url": LANGFUSE_TRACE_URL,
            })
        elif path.startswith("/state/"):
            # Evolution v4 #2 — state keuangan user (SQLite)
            user_id = unquote(path[len("/state/"):])
            if not valid_user_id(user_id):
                self._send(400, {"error": "user_id tidak valid"})
                return
            row = get_state(user_id)
            if not row:
                self._send(404, {"error": "not found"})
                return
            self._send(200, {"data": row["data"], "updated_at": row["updated_at"]})
        elif path == "/users":
            self._send(200, {"users": list_users()})
        elif path == "/site-config":
            self._send(200, {"value": get_config(SITE_CONFIG_KEY)})
        elif path == "/ingest/files":
            # Evolution v4 #3: daftar dokumen KB (read-only, semua akun)
            self._send(200, {"files": _list_kb_files()})
        else:
            self._send(404, {"error": "not found"})

    # ------------------------------------------------------------------
    def _handle_query(self, payload):
        q = (payload.get("query") or "").strip()
        if not q:
            self._send(400, {"error": "query kosong"})
            return
        k = int(payload.get("top_k") or TOP_K)
        sid, uid = self._session(payload)
        lf = LANGFUSE.start("rag-query", input_data={"query": q, "top_k": k},
                            metadata={"endpoint": "/query", "chunker": CHUNKER_VERSION},
                            session_id=sid, user_id=uid, tags=["rag", "query"])
        try:
            result = query(q, k, lf_trace=lf)
            if lf:
                result["trace_id"] = lf["trace_id"]
            self._send(200, result)
            LANGFUSE.finish(lf, output={"sources": result.get("sources", []),
                                        "engine": result.get("engine")},
                            metadata={"hit_count": len(result.get("sources", []))})
        except Exception as e:
            traceback.print_exc()
            LANGFUSE.finish(lf, level="ERROR", status_message=str(e))
            self._send(500, {"error": "internal", "detail": str(e)})

    def _handle_chat(self, payload):
        q = (payload.get("query") or payload.get("message") or "").strip()
        if not q:
            self._send(400, {"error": "query kosong"})
            return
        k = int(payload.get("top_k") or TOP_K)
        sid, uid = self._session(payload)
        # Evolution v4 #2/#6: baca ringkasan state user aktif dari SQLite (hanya uid sendiri)
        state_ctx = ""
        if uid and payload.get("include_state", True) is not False:
            state_ctx = build_user_state_context(uid)
        lf = LANGFUSE.start("rag-chat", input_data={"query": q, "top_k": k},
                            metadata={"endpoint": "/chat", "user_state": bool(state_ctx)},
                            session_id=sid, user_id=uid, tags=["rag", "chat"])
        try:
            rag = query(q, k, lf_trace=lf)
            out = chat_answer(q, rag.get("context", ""), lf_trace=lf, session_id=sid,
                              user_context=state_ctx)
            if out.get("error"):
                LANGFUSE.finish(lf, level="ERROR", status_message=out.get("detail"))
                self._send(502, out)
                return
            self._send(200, {"answer": out["answer"], "model": out.get("model"),
                             "sources": rag.get("sources", []),
                             "engine": rag.get("engine"),
                             "elapsed_s": out.get("elapsed_s"),
                             "user_state": bool(state_ctx),
                             "trace_id": (lf or {}).get("trace_id")})
            LANGFUSE.finish(lf, output={"answer": out["answer"],
                                        "sources": rag.get("sources", [])},
                            metadata={"engine": rag.get("engine"),
                                      "user_state": bool(state_ctx)})
        except Exception as e:
            traceback.print_exc()
            LANGFUSE.finish(lf, level="ERROR", status_message=str(e))
            self._send(500, {"error": "internal", "detail": str(e)})

    def _handle_vision(self, payload):
        question = (payload.get("query") or payload.get("question") or "").strip()
        image = payload.get("image") or payload.get("image_base64") or ""
        if not image:
            self._send(400, {"error": "field 'image' (data URL / base64) wajib diisi"})
            return
        mime, b64 = _split_data_url(image)
        approx = len(b64) * 3 // 4  # perkiraan ukuran asli dari base64
        if approx > MAX_IMAGE_BYTES:
            limit = MAX_IMAGE_BYTES // (1024 * 1024)
            self._send(413, {"error": f"gambar terlalu besar (maks {limit} MB)"})
            return
        head = b64[:2048]
        try:
            base64.b64decode(head + "=" * (-len(head) % 4), validate=False)
        except (binascii.Error, ValueError):
            self._send(400, {"error": "base64 gambar tidak valid"})
            return
        sid, uid = self._session(payload)
        lf = LANGFUSE.start("vision-answer",
                            input_data={"question": question, "image_mime": mime,
                                        "image_kb": round(approx / 1024, 1)},
                            metadata={"endpoint": "/vision"},
                            session_id=sid, user_id=uid, tags=["vision"])
        try:
            out = vision_answer(question, b64, mime=mime, lf_trace=lf, session_id=sid)
            if out.get("error"):
                LANGFUSE.finish(lf, level="ERROR", status_message=out.get("detail"))
                self._send(503, out)
                return
            if lf:
                out["trace_id"] = lf["trace_id"]
            self._send(200, out)
            LANGFUSE.finish(lf, output={"answer": out["answer"], "model": out.get("model")},
                            metadata={"fallbacks_tried": out.get("fallbacks_tried", [])})
        except Exception as e:
            traceback.print_exc()
            LANGFUSE.finish(lf, level="ERROR", status_message=str(e))
            self._send(500, {"error": "internal", "detail": str(e)})

    def _handle_feedback(self, payload):
        trace_id = (payload.get("trace_id") or "").strip()
        if not trace_id:
            self._send(400, {"error": "trace_id wajib diisi"})
            return
        value = payload.get("value")
        if value is None:
            self._send(400, {"error": "value wajib diisi"})
            return
        ok = LANGFUSE.score(trace_id, payload.get("name") or "user-feedback",
                            int(value), payload.get("comment"))
        self._send(200 if ok else 503, {"ok": ok, "langfuse": LANGFUSE.enabled})

    def _handle_ingest_upload(self, payload):
        """Evolution v4 #3: upload dokumen .md ke knowledge base (semua akun)."""
        raw_name = payload.get("filename") if isinstance(payload, dict) else None
        filename = raw_name.strip() if isinstance(raw_name, str) else ""
        content = payload.get("content") if isinstance(payload, dict) else None
        sid, uid = self._session(payload)
        status, body = ingest_kb_file(filename, content, uploaded_by=uid)
        self._send(status, body)

    # ---- Evolution v4 #2: state user / users / site-config (SQLite) ----
    @staticmethod
    def _json_bytes(obj):
        return len(json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _handle_save_state(self, user_id, payload):
        data = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(data, dict):
            self._send(400, {"error": "field 'data' (objek JSON) wajib diisi"})
            return
        if self._json_bytes(data) > STATE_MAX_BYTES:
            self._send(413, {"error": "data melebihi batas 2 MB"})
            return
        try:
            updated_at = save_state(user_id, data)
        except Exception as e:
            self._send(500, {"error": "gagal menyimpan state", "detail": str(e)})
            return
        self._send(200, {"ok": True, "user_id": user_id, "updated_at": updated_at})

    def _handle_save_users(self, payload):
        users = payload.get("users") if isinstance(payload, dict) else None
        if not isinstance(users, list):
            self._send(400, {"error": "field 'users' (array) wajib diisi"})
            return
        if self._json_bytes(users) > USERS_MAX_BYTES:
            self._send(413, {"error": "users melebihi batas 5 MB"})
            return
        try:
            count = save_users(users)
        except Exception as e:
            self._send(500, {"error": "gagal menyimpan users", "detail": str(e)})
            return
        self._send(200, {"ok": True, "count": count})

    def _handle_save_site_config(self, payload):
        value = payload.get("value") if isinstance(payload, dict) else None
        if not isinstance(value, dict):
            self._send(400, {"error": "field 'value' (objek JSON) wajib diisi"})
            return
        if self._json_bytes(value) > STATE_MAX_BYTES:
            self._send(413, {"error": "value melebihi batas 2 MB"})
            return
        try:
            updated_at = set_config(SITE_CONFIG_KEY, value)
        except Exception as e:
            self._send(500, {"error": "gagal menyimpan site config", "detail": str(e)})
            return
        self._send(200, {"ok": True, "updated_at": updated_at})

    def _state_route(self, payload, save_handler):
        """PUT /state/<user_id> — validasi id lalu panggil handler simpan."""
        path = self.path.split("?")[0].rstrip("/") or "/"
        if not path.startswith("/state/"):
            return False
        user_id = unquote(path[len("/state/"):])
        if not valid_user_id(user_id):
            self._send(400, {"error": "user_id tidak valid"})
            return True
        save_handler(user_id, payload)
        return True

    def do_PUT(self):
        path = self.path.split("?")[0].rstrip("/") or "/"
        try:
            payload = self._read_json()
        except Exception:
            self._send(400, {"error": "bad json"})
            return
        if self._state_route(payload, self._handle_save_state):
            return
        if path == "/users":
            self._handle_save_users(payload)
        elif path == "/site-config":
            self._handle_save_site_config(payload)
        else:
            self._send(404, {"error": "not found"})

    def do_DELETE(self):
        path = self.path.split("?")[0].rstrip("/") or "/"
        if path.startswith("/state/"):
            user_id = unquote(path[len("/state/"):])
            if not valid_user_id(user_id):
                self._send(400, {"error": "user_id tidak valid"})
                return
            deleted = delete_state(user_id)
            self._send(200 if deleted else 404, {"ok": deleted})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/") or "/"
        try:
            payload = self._read_json()
        except Exception:
            self._send(400, {"error": "bad json"})
            return
        # Evolution v4 #2: dukung POST /users & POST /site-config (alias PUT)
        if path == "/users":
            self._handle_save_users(payload)
            return
        if path == "/site-config":
            self._handle_save_site_config(payload)
            return
        routes = {
            "/query": self._handle_query,
            "/chat": self._handle_chat,
            "/vision": self._handle_vision,
            "/feedback": self._handle_feedback,
            "/ingest": self._handle_ingest_upload,
        }
        handler = routes.get(path)
        if not handler:
            self._send(404, {"error": "not found", "routes": sorted(routes)})
            return
        handler(payload)

    def log_message(self, fmt, *args):
        print("[rag-http]", fmt % args)


def selftest():
    assert build_index(force=False), "index gagal dibangun (Ollama/nomic-embed-text siap?)"
    for q in [
        "Bagaimana cara melunasi utang Dimas lewat Settle Up?",
        "Apa itu Safe-to-Spend dan bagaimana dihitung?",
        "Bagaimana mencatat pengeluaran lewat DuoAI?",
    ]:
        r = query(q, 2)
        assert r["sources"], f"retrieval kosong untuk: {q}"
        print(f"Q: {q}\n  Top-1: {r['sources'][0]}")
    print("SELFTEST OK")


def chunk_eval():
    """Audit kualitas chunking tanpa memanggil Ollama (untuk laporan/evaluasi)."""
    chunks = []
    folder = kb_folder()
    if os.path.isdir(folder):
        for fname in sorted(os.listdir(folder)):
            if fname.endswith(".md"):
                with open(os.path.join(folder, fname), encoding="utf-8") as f:
                    chunks += _split_md(f.read(), fname)
    if not chunks:
        print("[chunk-eval] tidak ada dokumen .md di knowledge-base/")
        return
    sizes = [len(c["text"]) for c in chunks]
    atomic_ok, overlap_ok = 0, 0
    for i, c in enumerate(chunks):
        if _is_atomic_block(c["text"]):
            atomic_ok += 1
        if i and any(c["text"].startswith(prev_tail) for prev_tail in
                     [chunks[i - 1]["text"][-CHUNK_OVERLAP:].split(" ", 1)[-1][:60]]):
            overlap_ok += 1
    print(f"[chunk-eval] chunker={CHUNKER_VERSION} files={len({c['source'].split(' > ')[0] for c in chunks})}")
    print(f"[chunk-eval] total chunk   : {len(chunks)}")
    print(f"[chunk-eval] min/avg/max   : {min(sizes)} / {sum(sizes)//len(sizes)} / {max(sizes)} karakter")
    print(f"[chunk-eval] di atas limit : {sum(1 for s in sizes if s > MAX_CHUNK + MIN_CHUNK)}")
    print(f"[chunk-eval] blok atomik   : {atomic_ok}")
    print(f"[chunk-eval] overlap aktif : {overlap_ok}/{max(1, len(chunks) - 1)}")
    print("\n[chunk-eval] contoh 5 chunk pertama:")
    for c in chunks[:5]:
        head = c["text"].split("\n", 1)[0]
        body = c["text"].split("\n", 1)[1] if "\n" in c["text"] else ""
        print(f"  - {head}\n    {body[:110].replace(chr(10), ' ')}...")


def ingest_opensearch():
    url = OPENSEARCH_BASE_URL or "http://localhost:9200"
    vs = VectorStore(base_url=url)
    kb = kb_folder()
    print(f"[rag] Memulai ingest dokumen dari '{kb}' ke OpenSearch '{OPENSEARCH_INDEX}' ({url}) ...")
    count = ingest_documents(kb, vs, OPENSEARCH_INDEX, OLLAMA_HOST)
    print(f"[rag] Ingest selesai: {count} dokumen ter-index ke '{OPENSEARCH_INDEX}'.")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--rebuild" in sys.argv:
        lf = LANGFUSE.start("rebuild-index", metadata={"trigger": "cli"})
        build_index(force=True, lf_trace=lf)
        LANGFUSE.finish(lf, output={"chunks": len(_chunks)})
    elif "--chunk-eval" in sys.argv:
        chunk_eval()
    elif "--ingest-opensearch" in sys.argv:
        ingest_opensearch()
    else:
        lf = LANGFUSE.start("rag-startup", metadata={"embed_model": EMBED_MODEL,
                                                     "chunker": CHUNKER_VERSION})
        while not build_index(lf_trace=lf):
            print("[rag] Ollama belum siap, mencoba lagi dalam 10 detik ...")
            time.sleep(10)
        LANGFUSE.finish(lf, output={"chunks": len(_chunks), "ready": _ready})
        port = int(os.environ.get("RAG_PORT", "8000"))
        print(f"[rag] layanan RAG berjalan di port {port} (model embed: {EMBED_MODEL}, "
              f"chunker: {CHUNKER_VERSION}, vision: {VISION_MODEL}, langfuse: {LANGFUSE.enabled})")
        ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
