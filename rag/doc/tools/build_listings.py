#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bangun doc/modul-uts.md dari naskah + kode asli proyek.

Alur:
    modul-uts.src.md (naskah, berisi <!--CODE:path-->)
        + file proyek asli (dibaca langsung dari disk)
        -> doc/modul-uts.md (naskah + blok kode bernomor baris)

Pemakaian:
    python3 doc/tools/build_listings.py             # tulis doc/modul-uts.md
    python3 doc/tools/build_listings.py --verify    # uji 2 arah: gutter <-> file asli
    python3 doc/tools/build_listings.py --check     # dokumen di disk masih sinkron?

Gerbang --verify (wajib 0 diff):
    1. setiap penanda menunjuk path yang ada di CODE_MANIFEST.txt
    2. tiap entri manifest dipakai tepat satu kali
    3. buang gutter dari listing -> harus IDENTIK dengan file asli, baris per baris
"""

import sys

import listing_common as lc


def cmd_build():
    src = lc.SRC_PATH.read_text(encoding="utf-8")
    text, blocks = lc.expand(src)

    missing = [e["path"] for e in lc.load_manifest() if e["path"] not in blocks]
    if missing:
        print("[gagal] entri manifest belum dipasang penandanya:")
        for p in missing:
            print("   -", p)
        return 1

    lc.OUT_MD.write_text(text, encoding="utf-8")
    total = sum(len(source.split("\n")) for source in blocks.values())
    print("[ok] %s" % lc.OUT_MD.relative_to(lc.ROOT))
    print("     %d file, %d baris kode verbatim, %d baris total dokumen"
          % (len(blocks), total, text.count("\n") + 1))
    return 0


def cmd_verify():
    src = lc.SRC_PATH.read_text(encoding="utf-8")
    _, blocks = lc.expand(src)
    entries = lc.load_manifest()

    problems = []
    for e in entries:
        rel = e["path"]
        if rel not in blocks:
            problems.append("%s: penanda <!--CODE:%s--> tidak ada di naskah" % (rel, rel))
            continue
        want = lc.source_lines(rel)
        got = lc.strip_gutter(blocks[rel])
        if len(want) != len(got):
            problems.append("%s: %d baris asli vs %d baris listing" % (rel, len(want), len(got)))
            continue
        for i, (a, b) in enumerate(zip(want, got), 1):
            if a != b:
                problems.append("%s baris %d beda:\n   asli   : %r\n   listing: %r" % (rel, i, a, b))
                break

    total = sum(len(lc.source_lines(e["path"])) for e in entries)
    print("verifikasi %d file / %d baris" % (len(entries), total))
    if problems:
        print("[gagal] %d masalah:" % len(problems))
        for p in problems:
            print("  -", p)
        return 1
    print("[ok] 0 diff — setiap baris listing identik dengan file asli")
    return 0


def cmd_check():
    src = lc.SRC_PATH.read_text(encoding="utf-8")
    fresh, _ = lc.expand(src)
    if not lc.OUT_MD.exists():
        print("[gagal] %s belum ada — jalankan tanpa --check" % lc.OUT_MD.name)
        return 1
    disk = lc.OUT_MD.read_text(encoding="utf-8")
    if disk == fresh:
        print("[ok] %s sinkron dengan naskah + file asli" % lc.OUT_MD.name)
        return 0
    print("[gagal] %s BASI — jalankan: python3 doc/tools/build_listings.py" % lc.OUT_MD.name)
    return 1


if __name__ == "__main__":
    if "--verify" in sys.argv:
        sys.exit(cmd_verify())
    if "--check" in sys.argv:
        sys.exit(cmd_check())
    sys.exit(cmd_build())
