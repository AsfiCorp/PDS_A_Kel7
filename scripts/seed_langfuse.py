"""Seed org + project + API key Langfuse agar tracing bisa diverifikasi tanpa UI.

Idempotent: aman dijalankan berulang. Dipakai untuk verifikasi lokal
(`docker compose --profile observability up -d`).

Pemakaian:
    python3 scripts/seed_langfuse.py            # pakai key default
    PUBLIC_KEY=pk-lf-xxx SECRET_KEY=sk-lf-xxx python3 scripts/seed_langfuse.py

Setelah selesai, salin PUBLIC_KEY/SECRET_KEY ke `.env` lalu
`docker compose up -d rag` agar service rag membaca key tersebut.

Format kredensial mengikuti implementasi Langfuse v2 (`createAndAddApiKeysToDb`):
  - hashed_secret_key      : bcrypt(secret, cost=11)             -> dipakai verifySecretKey()
  - fast_hashed_secret_key : sha256hex(secret + sha256hex(SALT)) -> cache lookup
  - display_secret_key     : secret[:6] + "..." + secret[-4:]
  - plan                   : diturunkan dari organizations.cloud_config ({} -> "oss")
"""
import hashlib
import os
import subprocess

PUBLIC_KEY = os.environ.get("PUBLIC_KEY", "pk-lf-duoai-local")
SECRET_KEY = os.environ.get("SECRET_KEY", "sk-lf-duoai-local")
ORG = os.environ.get("LANGFUSE_ORG_ID", "org-duoai")
PROJECT = os.environ.get("LANGFUSE_PROJECT_ID", "proj-duoai")

# SALT dari docker-compose.yml service langfuse
SALT = os.environ.get("LANGFUSE_SALT", "duoai-langfuse-local-salt")


def psql(sql: str) -> str:
    out = subprocess.run(
        ["docker", "exec", "duoai-langfuse-db", "psql", "-U", "langfuse",
         "-d", "langfuse", "-v", "ON_ERROR_STOP=1", "-tAc", sql],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise SystemExit(f"psql gagal: {out.stderr.strip()}")
    return out.stdout.strip()


def create_sha_hash(secret: str, salt: str) -> str:
    """sha256hex(secret + sha256hex(salt)) — persis `createShaHash` Langfuse."""
    inner = hashlib.sha256(salt.encode("utf-8")).hexdigest()
    return hashlib.sha256((secret + inner).encode("utf-8")).hexdigest()


def bcrypt_hash(secret: str) -> str:
    """bcrypt cost 11 dijalankan di dalam container langfuse (punya bcryptjs)."""
    mod = "/app/node_modules/.pnpm/bcryptjs@2.4.3/node_modules/bcryptjs"
    out = subprocess.run(
        ["docker", "exec", "duoai-langfuse", "node", "-e",
         f"require('{mod}').hash(process.argv[1], 11)"
         ".then(h => process.stdout.write(h))",
         secret],
        capture_output=True, text=True,
    )
    if out.returncode != 0 or not out.stdout.startswith("$2"):
        raise SystemExit(f"bcrypt gagal: {out.stderr.strip() or out.stdout.strip()}")
    return out.stdout.strip()


fast_hash = create_sha_hash(SECRET_KEY, SALT)
bcrypt = bcrypt_hash(SECRET_KEY)
display = SECRET_KEY[:6] + "..." + SECRET_KEY[-4:]

psql(f"""
INSERT INTO organizations (id, name, cloud_config) VALUES ('{ORG}', 'DuoAI', '{{}}'::jsonb)
ON CONFLICT (id) DO UPDATE SET cloud_config = '{{}}'::jsonb;
INSERT INTO projects (id, name, org_id) VALUES ('{PROJECT}', 'DuoAI RAG', '{ORG}')
ON CONFLICT (id) DO NOTHING;
INSERT INTO api_keys (id, note, public_key, hashed_secret_key, display_secret_key,
                      fast_hashed_secret_key, project_id)
VALUES ('key-duoai-local', 'duoai-local', '{PUBLIC_KEY}', '{bcrypt}', '{display}',
        '{fast_hash}', '{PROJECT}')
ON CONFLICT (id) DO UPDATE SET hashed_secret_key = '{bcrypt}',
                               fast_hashed_secret_key = '{fast_hash}',
                               display_secret_key = '{display}';
""")

# Langfuse memfilter project di UI berdasarkan membership user. Seed di atas
# membuat org/project tanpa member -> project "DuoAI RAG" tidak muncul di UI
# (dan user yang signup via UI akan membuat org/project baru yang kosong).
# Daftarkan user pertama yang ada di DB sebagai OWNER org + project DuoAI.
first_user = psql("SELECT id FROM users ORDER BY created_at LIMIT 1")
if first_user:
    psql(f"""
    INSERT INTO organization_memberships (id, org_id, user_id, role, created_at, updated_at)
    SELECT 'om-duoai-first', '{ORG}', '{first_user}', 'OWNER', now(), now()
    WHERE NOT EXISTS (
        SELECT 1 FROM organization_memberships
        WHERE org_id = '{ORG}' AND user_id = '{first_user}'
    );
    INSERT INTO project_memberships (project_id, user_id, role, org_membership_id,
                                     created_at, updated_at)
    SELECT '{PROJECT}', '{first_user}', 'OWNER', om.id, now(), now()
    FROM organization_memberships om
    WHERE om.org_id = '{ORG}' AND om.user_id = '{first_user}'
      AND NOT EXISTS (
          SELECT 1 FROM project_memberships
          WHERE project_id = '{PROJECT}' AND user_id = '{first_user}'
      );
    """)
else:
    print("Peringatan: belum ada user -> login/signup dulu di UI, lalu jalankan ulang seed")

print("public_key =", PUBLIC_KEY)
print("secret_key =", SECRET_KEY)
print("project    =", psql(f"SELECT name FROM projects WHERE id='{PROJECT}'"))
print("cloud_cfg  =", psql(f"SELECT cloud_config FROM organizations WHERE id='{ORG}'"))
print("api_keys   =", psql("SELECT count(*) FROM api_keys"))
print("members    =", psql(f"SELECT count(*) FROM project_memberships WHERE project_id='{PROJECT}'"))
