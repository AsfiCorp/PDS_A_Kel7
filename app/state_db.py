# app/state_db.py
# Module 22 (Evolution v4 #2) — Penyimpanan state user di SQLite (stdlib only)
"""SQLite store untuk state keuangan user, users (DuoAuth), dan app config.

Path DB diambil dari env STATE_DB_PATH (default /app/data/duowallet.db);
direktori & file dibuat otomatis. Semua operasi membuka koneksi baru
(thread-safe untuk ThreadingHTTPServer) dengan mode WAL.
"""
import json
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

DEFAULT_PATH = "/app/data/duowallet.db"
MAX_STATE_BYTES = 2 * 1024 * 1024
MAX_USERS_BYTES = 5 * 1024 * 1024
USER_ID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
SITE_CONFIG_KEY = "site_config"


def valid_user_id(user_id):
    """True bila user_id aman dipakai di path & query (huruf/angka/_/-)."""
    return isinstance(user_id, str) and bool(USER_ID_RE.match(user_id))


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _resolve_path(path=None):
    return path or os.environ.get("STATE_DB_PATH") or DEFAULT_PATH


def _connect(path=None):
    db_path = _resolve_path(path)
    parent = os.path.dirname(db_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


@contextmanager
def _db(path=None):
    conn = _connect(path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(path=None):
    """Buat skema (idempotent). Aman dipanggil berkali-kali."""
    with _db(path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS user_state (
                user_id TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                role TEXT,
                password_hash TEXT,
                created_at TEXT,
                data TEXT
            );
            CREATE TABLE IF NOT EXISTS app_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )


# ---------------------------------------------------------------------------
# user_state — data keuangan per user (DuoState.data)
# ---------------------------------------------------------------------------
def get_state(user_id, path=None):
    """Kembalikan dict {user_id, data, updated_at} atau None."""
    with _db(path) as conn:
        row = conn.execute(
            "SELECT data, updated_at FROM user_state WHERE user_id = ?", (user_id,)
        ).fetchone()
    if not row:
        return None
    try:
        data = json.loads(row["data"])
    except ValueError:
        data = None
    return {"user_id": user_id, "data": data, "updated_at": row["updated_at"]}


def save_state(user_id, data, path=None):
    """UPSERT state user; validasi dict + batas 2 MB. Kembalikan updated_at."""
    if not valid_user_id(user_id):
        raise ValueError("user_id tidak valid")
    if not isinstance(data, dict):
        raise ValueError("data harus objek JSON")
    payload = json.dumps(data, ensure_ascii=False)
    if len(payload.encode("utf-8")) > MAX_STATE_BYTES:
        raise ValueError("data melebihi batas 2 MB")
    ts = _now()
    with _db(path) as conn:
        conn.execute(
            """INSERT INTO user_state (user_id, data, updated_at) VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET
                 data = excluded.data, updated_at = excluded.updated_at""",
            (user_id, payload, ts),
        )
    return ts


def delete_state(user_id, path=None):
    """Hapus state user. True bila ada baris terhapus."""
    with _db(path) as conn:
        cur = conn.execute("DELETE FROM user_state WHERE user_id = ?", (user_id,))
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# users — registry DuoAuth
# ---------------------------------------------------------------------------
def list_users(path=None):
    """Kembalikan daftar user (objek JSON utuh); [] bila belum ada."""
    with _db(path) as conn:
        rows = conn.execute(
            "SELECT id, name, email, role, password_hash, created_at, data "
            "FROM users ORDER BY created_at, id"
        ).fetchall()
    out = []
    for row in rows:
        try:
            obj = json.loads(row["data"]) if row["data"] else None
        except ValueError:
            obj = None
        if not isinstance(obj, dict):
            obj = {
                "id": row["id"],
                "name": row["name"],
                "email": row["email"],
                "role": row["role"],
                "password": row["password_hash"],
                "created_at": row["created_at"],
            }
        out.append(obj)
    return out


def save_users(users, path=None):
    """Ganti seluruh daftar user (full-sync) dalam satu transaksi."""
    if not isinstance(users, list):
        raise ValueError("users harus array")
    cleaned = []
    for u in users:
        if isinstance(u, dict) and str(u.get("id") or "").strip():
            cleaned.append(u)
    payload = json.dumps(cleaned, ensure_ascii=False)
    if len(payload.encode("utf-8")) > MAX_USERS_BYTES:
        raise ValueError("users melebihi batas 5 MB")
    ts = _now()
    with _db(path) as conn:
        existing = {
            row["id"]: row["created_at"]
            for row in conn.execute("SELECT id, created_at FROM users")
        }
        keep_ids = []
        for u in cleaned:
            uid = str(u.get("id")).strip()
            keep_ids.append(uid)
            created = u.get("created_at") or existing.get(uid) or ts
            conn.execute(
                """INSERT INTO users (id, name, email, role, password_hash, created_at, data)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                     name = excluded.name, email = excluded.email, role = excluded.role,
                     password_hash = excluded.password_hash, data = excluded.data""",
                (
                    uid,
                    u.get("name"),
                    u.get("email"),
                    u.get("role"),
                    u.get("password"),
                    created,
                    json.dumps(u, ensure_ascii=False),
                ),
            )
        if keep_ids:
            placeholders = ",".join("?" for _ in keep_ids)
            conn.execute(f"DELETE FROM users WHERE id NOT IN ({placeholders})", keep_ids)
        else:
            conn.execute("DELETE FROM users")
    return len(cleaned)


# ---------------------------------------------------------------------------
# app_config — key/value JSON (mis. site_config)
# ---------------------------------------------------------------------------
def get_config(key, path=None):
    with _db(path) as conn:
        row = conn.execute(
            "SELECT value FROM app_config WHERE key = ?", (key,)
        ).fetchone()
    if not row:
        return None
    try:
        return json.loads(row["value"])
    except ValueError:
        return None


def set_config(key, value, path=None):
    payload = json.dumps(value, ensure_ascii=False)
    if len(payload.encode("utf-8")) > MAX_STATE_BYTES:
        raise ValueError("value melebihi batas 2 MB")
    ts = _now()
    with _db(path) as conn:
        conn.execute(
            """INSERT INTO app_config (key, value, updated_at) VALUES (?, ?, ?)
               ON CONFLICT(key) DO UPDATE SET
                 value = excluded.value, updated_at = excluded.updated_at""",
            (key, payload, ts),
        )
    return ts
