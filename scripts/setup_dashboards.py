#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Setup index pattern OpenSearch Dashboards untuk DuoAI (stdlib only, idempotent).

Dipakai oleh service one-shot `opensearch-dashboards-init` (profil `opensearch`)
di docker-compose.yml, atau bisa dijalankan manual:

    python3 scripts/setup_dashboards.py
    python3 scripts/setup_dashboards.py --url http://localhost:5601 \
        --pattern "nala-academic-docs*" --wait 180

Alur:
1. Tunggu Dashboards siap (retry sampai batas --wait detik).
2. Cek saved object index-pattern; jika title sudah ada -> skip create (pakai id yang ada).
3. Jika belum ada -> POST /api/saved_objects/index-pattern/<id> (header osd-xsrf: true).
4. Pastikan pattern menjadi defaultIndex via /api/opensearch-dashboards/settings.

Idempotent: aman dijalankan berulang, tidak membuat pattern ganda.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_URL = "http://localhost:5601"
DEFAULT_PATTERN = "nala-academic-docs*"
DEFAULT_ID = "nala-academic-docs"


def _request(method, url, body=None, timeout=15):
    """Kirim request ke API Dashboards; kembalikan (status_code, data_parsed_atau_teks)."""
    data = None
    headers = {"Accept": "application/json", "osd-xsrf": "true"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            status = resp.getcode()
    except urllib.error.HTTPError as e:
        status = e.code
        raw = e.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as e:
        raise ConnectionError(f"tidak bisa terhubung ke {url}: {e.reason}")
    try:
        return status, json.loads(raw) if raw else {}
    except ValueError:
        return status, raw


def wait_ready(base_url, wait_seconds=0, log=print):
    """Tunggu Dashboards merespons /api/status 200 (retry tiap 2 detik)."""
    base_url = base_url.rstrip("/")
    deadline = time.time() + max(0, int(wait_seconds))
    attempt = 0
    while True:
        attempt += 1
        try:
            status, _ = _request("GET", f"{base_url}/api/status", timeout=10)
            if status == 200:
                return
        except ConnectionError:
            status = None
        if time.time() >= deadline:
            raise RuntimeError(
                f"Dashboards di {base_url} belum siap (percobaan terakhir status={status})"
            )
        if attempt == 1:
            log(f"[dashboards] menunggu Dashboards siap di {base_url} (maks {wait_seconds}s)...")
        time.sleep(2)


def find_pattern(base_url, title):
    """Cari saved object index-pattern dengan title tertentu; kembalikan id atau None."""
    base_url = base_url.rstrip("/")
    page = 1
    while True:
        qs = urllib.parse.urlencode({
            "type": "index-pattern",
            "per_page": 100,
            "page": page,
            "fields": "title",
        })
        status, data = _request("GET", f"{base_url}/api/saved_objects/_find?{qs}")
        if status != 200 or not isinstance(data, dict):
            raise RuntimeError(f"gagal membaca index pattern: HTTP {status} {data}")
        objects = data.get("saved_objects") or []
        for obj in objects:
            if (obj.get("attributes") or {}).get("title") == title:
                return obj.get("id")
        total = int(data.get("total") or 0)
        if page * int(data.get("per_page") or 100) >= total or not objects:
            return None
        page += 1


def create_pattern(base_url, saved_id, title):
    """Buat saved object index-pattern; kembalikan (status, data)."""
    base_url = base_url.rstrip("/")
    url = f"{base_url}/api/saved_objects/index-pattern/{urllib.parse.quote(saved_id)}"
    return _request("POST", url, body={"attributes": {"title": title}})


def get_default_index(base_url):
    """Ambil defaultIndex aktif dari settings Dashboards."""
    status, data = _request("GET", f"{base_url.rstrip('/')}/api/opensearch-dashboards/settings")
    if status != 200 or not isinstance(data, dict):
        raise RuntimeError(f"gagal membaca settings Dashboards: HTTP {status} {data}")
    default = ((data.get("settings") or {}).get("defaultIndex") or {}).get("userValue")
    return default


def set_default_index(base_url, saved_id):
    """Jadikan index pattern sebagai defaultIndex; kembalikan (status, data)."""
    url = f"{base_url.rstrip('/')}/api/opensearch-dashboards/settings"
    return _request("POST", url, body={"changes": {"defaultIndex": saved_id}})


def setup(base_url=DEFAULT_URL, pattern=DEFAULT_PATTERN, saved_id=DEFAULT_ID, wait=0, log=print):
    """Jalankan seluruh langkah setup; kembalikan dict hasil."""
    base_url = base_url.rstrip("/")
    wait_ready(base_url, wait, log)

    existing_id = find_pattern(base_url, pattern)
    created = False
    if existing_id:
        obj_id = existing_id
        log(f"[dashboards] index pattern '{pattern}' sudah ada (id={obj_id}) — skip create")
    else:
        status, data = create_pattern(base_url, saved_id, pattern)
        if status in (200, 201):
            obj_id = (data.get("id") if isinstance(data, dict) else None) or saved_id
            created = True
            log(f"[dashboards] index pattern '{pattern}' dibuat (id={obj_id})")
        elif status == 409:
            obj_id = find_pattern(base_url, pattern) or saved_id
            log(f"[dashboards] index pattern '{pattern}' sudah ada (409) — pakai id={obj_id}")
        else:
            raise RuntimeError(f"gagal membuat index pattern: HTTP {status} {data}")

    current_default = get_default_index(base_url)
    if current_default == obj_id:
        log(f"[dashboards] defaultIndex sudah mengarah ke {obj_id}")
        default_ok = True
    else:
        status, data = set_default_index(base_url, obj_id)
        if status not in (200, 201, 204):
            raise RuntimeError(f"gagal set defaultIndex: HTTP {status} {data}")
        default_ok = get_default_index(base_url) == obj_id
        if not default_ok:
            raise RuntimeError("defaultIndex tidak berubah setelah POST settings")
        log(f"[dashboards] defaultIndex di-set ke {obj_id}")

    return {"pattern": pattern, "id": obj_id, "created": created, "default": default_ok}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Setup index pattern OpenSearch Dashboards (idempotent).")
    parser.add_argument("--url", default=DEFAULT_URL, help=f"base URL Dashboards (default {DEFAULT_URL})")
    parser.add_argument("--pattern", default=DEFAULT_PATTERN, help=f"index pattern (default {DEFAULT_PATTERN})")
    parser.add_argument("--id", default=DEFAULT_ID, help=f"saved object id saat create (default {DEFAULT_ID})")
    parser.add_argument("--wait", type=int, default=0, help="tunggu Dashboards siap sampai N detik (default 0)")
    args = parser.parse_args(argv)

    try:
        result = setup(args.url, args.pattern, args.id, args.wait)
    except Exception as e:
        print(f"[dashboards] GAGAL: {e}", file=sys.stderr)
        return 1
    print(
        f"[dashboards] selesai: pattern={result['pattern']} id={result['id']} "
        f"created={result['created']} default={result['default']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
