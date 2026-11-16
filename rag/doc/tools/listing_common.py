#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Utilitas bersama build_listings.py & build_pdf.py.

Satu sumber kebenaran untuk penomoran baris listing kode:

    CODE_MANIFEST.txt  -> file apa saja yang ditampilkan
    file proyek asli   -> isi kode (disalin apa adanya, tanpa edit)
    modul-uts.src.md   -> naskah + penanda <!--CODE:path-->

Tidak ada satu baris kode pun yang diketik tangan: semua dibaca dari disk.
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                 # .../rag
MANIFEST_PATH = HERE / "CODE_MANIFEST.txt"
SRC_PATH = HERE / "modul-uts.src.md"
OUT_MD = ROOT / "doc" / "modul-uts.md"

GUTTER_WIDTH = 4                       # lebar kolom nomor baris: "   1"
SEP = " \u2502 "                        # pemisah nomor <-> kode: " │ "

# <!--CODE:rag_engine.py-->  atau  <!--CODE:app/ingest.py-->
MARKER_RE = re.compile(r"<!--CODE:([^>\s]+?)\s*-->")


def load_manifest():
    """Baca CODE_MANIFEST.txt -> list dict(path, lang, label, hl, lines)."""
    entries = []
    for raw in MANIFEST_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 4:
            parts.append("")
        path, lang, label, extra = parts[0], parts[1], parts[2], parts[3]
        hl = None
        m = re.search(r"hl=(\d+)\s*-\s*(\d+)", extra)
        if m:
            hl = (int(m.group(1)), int(m.group(2)))
        entries.append({"path": path, "lang": lang, "label": label, "hl": hl})
    return entries


def read_text(rel):
    """Baca file proyek asli (UTF-8, newline dipertahankan apa adanya)."""
    return (ROOT / rel).read_text(encoding="utf-8")


def source_lines(rel):
    """Baris file asli tanpa '\n' pengakhir terakhir."""
    lines = read_text(rel).split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def max_backtick_run(lines):
    """Panjang rentetan backtick terpanjang di dalam file (untuk memilih fence)."""
    best = 0
    for ln in lines:
        for run in re.findall(r"`+", ln):
            best = max(best, len(run))
    return best


def fence_for(lines, minimum=3):
    """Fence yang pasti lebih panjang dari backtick mana pun di dalam kode."""
    return "`" * max(minimum + 1, max_backtick_run(lines) + 1)


def gutter(lineno, width=GUTTER_WIDTH):
    return "%*d%s" % (width, lineno, SEP)


def numbered(lines, width=GUTTER_WIDTH):
    """list baris -> list 'NNNN │ kode' (nomor dari baris asli, tidak pernah digeser)."""
    return [gutter(i, width) + ln for i, ln in enumerate(lines, 1)]


def strip_gutter(block_text, width=GUTTER_WIDTH):
    """Kebalikan numbered(): buang gutter, kembalikan kode verbatim."""
    out = []
    for n, raw in enumerate(block_text.split("\n"), 1):
        head = "%*d%s" % (width, n, SEP)
        if raw.startswith(head):
            out.append(raw[len(head):])
        elif raw.rstrip() == head.rstrip():
            out.append("")
        else:
            raise ValueError(
                "gutter rusak di baris %d\n  harap: %r\n  dapat: %r" % (n, head, raw[:40])
            )
    return out


def expand(src_text, entries=None):
    """Ganti setiap penanda <!--CODE:path--> dengan listing bernomor.

    Mengembalikan (teks_hasil, blok) dengan blok = {path: teks_listing_tanpa_fence}.
    Penanda tanpa entri manifest -> ValueError (salah ketik path langsung ketahuan).
    """
    if entries is None:
        entries = load_manifest()
    by_path = {e["path"]: e for e in entries}

    out, blocks, pos = [], {}, 0
    for m in MARKER_RE.finditer(src_text):
        rel = m.group(1)
        if rel not in by_path:
            raise ValueError("penanda <!--CODE:%s--> tidak ada di CODE_MANIFEST.txt" % rel)
        entry = by_path[rel]
        lines = source_lines(rel)
        fence = fence_for(lines)
        body = "\n".join(numbered(lines))
        out.append(src_text[pos:m.start()])
        out.append("%s%s\n%s\n%s\n" % (fence, entry["lang"], body, fence))
        blocks[rel] = body
        pos = m.end()
    out.append(src_text[pos:])
    return "".join(out), blocks
