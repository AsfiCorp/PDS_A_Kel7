#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_pdf.py — cetak doc/modul-uts.md menjadi PDF A4 yang rapi.

Alur:
  1. Pisahkan blok kode berpagar dari markdown (agar bisa dirender sendiri).
  2. Markdown -> HTML (tabel, heading ber-id, daftar).
  3. Blok kode bergutter -> <div class="listing"> baris-per-baris.
  4. Render PDF dengan Chromium (Playwright), footer bernomor halaman.
  5. Pass-2: isi nomor halaman pada Daftar Isi (deteksi via teks PDF).
  6. Tiga gerbang: tidak ada teks melewati margin, tidak ada halaman kosong,
     ekor setiap listing muncul di PDF (bukti tidak terpotong).

Pemakaian:
    python3 doc/tools/build_pdf.py            # bangun doc/modul-uts.pdf
    python3 doc/tools/build_pdf.py --no-gate  # lewati gerbang (debug)
"""
import html
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # .../rag
MD_PATH = os.path.join(ROOT, "doc", "modul-uts.md")
PDF_PATH = os.path.join(ROOT, "doc", "modul-uts.pdf")
TMP_PDF = "/tmp/modul-uts-pass1.pdf"

FENCE_RE = re.compile(r"^(`{3,})([A-Za-z0-9_+-]*)\n(.*?)^\1[ \t]*$", re.M | re.S)
GUTTER_RE = re.compile(r"^ *(\d+) │ (.*)$")

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def read_md():
    with io.open(MD_PATH, encoding="utf-8") as f:
        return f.read()


def split_fences(md):
    """Ganti setiap blok berpagar dengan placeholder; simpan isinya."""
    blocks = []

    def repl(m):
        lang = m.group(2) or ""
        body = m.group(3)
        lines = body.split("\n")
        if lines and lines[-1] == "":
            lines = lines[:-1]
        is_listing = bool(lines) and bool(GUTTER_RE.match(lines[0]))
        blocks.append({"lang": lang, "lines": lines, "listing": is_listing})
        return "\n\n@@CODEBLOCK%d@@\n\n" % (len(blocks) - 1)

    return FENCE_RE.sub(repl, md), blocks


def esc(t):
    return html.escape(t, quote=False)


WRAP_AT = 108          # karakter per baris tampilan (listing)


def wrap_line(code, width=WRAP_AT):
    """Pecah satu baris kode menjadi beberapa potongan <= width karakter,
    memilih batas kata (spasi) terdekat agar tidak memotong kata."""
    if len(code) <= width:
        return [code]
    chunks, rest = [], code
    while len(rest) > width:
        window = rest[:width + 1]
        cut = window.rfind(" ")
        if cut < width * 0.55:            # tidak ada spasi layak -> potong paksa
            cut = width
        chunks.append(rest[:cut])
        rest = rest[cut:]
        if rest.startswith(" "):
            rest = rest[1:]
    chunks.append(rest)
    return chunks


def render_listing(block):
    out = ['<div class="listing">']
    for ln in block["lines"]:
        m = GUTTER_RE.match(ln)
        if m:
            num, code = m.group(1), m.group(2)
        else:
            num, code = "", ln
        chunks = wrap_line(code) or [""]
        out.append('<div class="ln"><span class="n">%s</span>'
                   '<span class="c">%s</span></div>' % (num, esc(chunks[0])))
        for extra in chunks[1:]:
            out.append('<div class="ln"><span class="n ct">\u21b3</span>'
                       '<span class="c">%s</span></div>' % esc(extra))
    out.append("</div>")
    return "\n".join(out)


def render_plain(block):
    body = esc("\n".join(block["lines"]))
    cls = "plain" + (" lang-%s" % block["lang"] if block["lang"] else "")
    return '<pre class="%s"><code>%s</code></pre>' % (cls, body)


def collect_headings(md):
    """Ambil (level, teks) dari heading markdown, tanpa blok kode."""
    clean = FENCE_RE.sub("", md)
    out = []
    for line in clean.split("\n"):
        m = re.match(r"^(#{2,3}) (.+)$", line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
    return out


def slug(text):
    s = re.sub(r"[`*_]", "", text).lower()
    s = re.sub(r"[^a-z0-9\u00c0-\u024f]+", "-", s)
    return s.strip("-")[:80]


def strip_emoji(s):
    out = []
    for ch in s:
        if is_emoji(ch):
            continue
        out.append(ch)
    return re.sub(r"\s{2,}", " ", "".join(out)).strip()


def clean_title(s):
    """Buang penanda markdown & emoji dari judul untuk Daftar Isi."""
    s = strip_emoji(s)
    s = s.replace("**", "").replace("`", "")
    return re.sub(r"\s{2,}", " ", s).strip()


def build_toc(headings, pages):
    rows = ['<h1 class="toc-title">DAFTAR ISI</h1>',
            '<div class="toc-note">Nomor halaman mengacu pada footer PDF. '
            'Klik judul untuk melompat (versi Markdown/GitHub).</div>',
            '<div class="toc">']
    started = False
    for level, text in headings:
        if level == 2:
            started = True
        if not started:
            continue
        key = slug(text)
        page = pages.get(key, "—")
        cls = "toc-h2" if level == 2 else "toc-h3"
        rows.append('<div class="%s"><a href="#%s">%s</a>'
                    '<span class="dots"></span><span class="pg">%s</span></div>'
                    % (cls, key, esc(clean_title(text)), page))
    rows.append("</div>")
    return "\n".join(rows)


def is_emoji(ch):
    o = ord(ch)
    return ((0x1F000 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF)
            or (0x2B00 <= o <= 0x2BFF) or (0x1F1E6 <= o <= 0x1F1FF)
            or o in (0xFE0E, 0xFE0F, 0x200D))


def norm(s):
    return re.sub(r"\s+", "", "".join(c for c in s if not is_emoji(c)))


def find_pages(pdf_path, headings):
    """Petakan slug heading -> nomor halaman (1-based) pada PDF."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    texts = []
    for i in range(len(doc)):
        tp = doc[i].get_textpage()
        texts.append(norm(tp.get_text_range()))
    doc.close()

    start = None
    for i, t in enumerate(texts):
        if "[[TOC-END]]" in t:
            start = i + 1
    if start is None:
        toc_pages = [i for i, t in enumerate(texts) if "DAFTARISI" in t]
        start = (max(toc_pages) + 1) if toc_pages else 1

    pages = {}
    for _, text in headings:
        needle = norm(text.replace("`", "").replace("**", ""))
        for i in range(start, len(texts)):
            if needle and needle in texts[i]:
                pages[slug(text)] = i + 1
                break
    return pages, start + 1, len(texts)




CSS = r"""
@page { size: A4; margin: 15mm 13mm 16mm 13mm; }
* { box-sizing: border-box; }
body {
  font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
  font-size: 9.4pt; line-height: 1.5; color: #0f172a; margin: 0;
}
a { color: inherit; text-decoration: none; }
p { margin: 0 0 2.2mm; text-align: justify; }
h1 { font-size: 19pt; line-height: 1.25; margin: 0 0 3mm; }
h2 {
  font-size: 14pt; line-height: 1.3; margin: 7mm 0 2.5mm;
  padding-bottom: 1.5mm; border-bottom: 1.2pt solid #6366f1;
  break-after: avoid;
}
h3 { font-size: 11pt; line-height: 1.35; margin: 5mm 0 2mm; color: #1e293b; break-after: avoid; }
h2.pb { break-before: page; }
ul, ol { margin: 0 0 2.4mm; padding-left: 5mm; }
li { margin-bottom: 0.9mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 3.2mm; font-size: 8.2pt; }
th { background: #eef2ff; text-align: left; font-weight: 600; white-space: nowrap; }
th, td { border: 0.4pt solid #cbd5e1; padding: 1.1mm 1.5mm; vertical-align: top; word-break: break-word; }
th.num, td.num { white-space: nowrap; }
tr { break-inside: avoid; }
blockquote {
  margin: 2mm 0 3mm; padding: 2mm 3mm; background: #f8fafc;
  border-left: 2.5pt solid #a5b4fc; font-size: 9pt;
}
blockquote p { margin-bottom: 1mm; }
code {
  font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 8.1pt;
  background: #f1f5f9; padding: 0 0.5mm; border-radius: 0.8mm;
  word-break: break-word;
}
pre.plain {
  font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 7.4pt;
  line-height: 1.32; background: #f8fafc; border: 0.4pt solid #e2e8f0;
  padding: 2mm; margin: 2mm 0 3mm; white-space: pre-wrap;
  overflow-wrap: anywhere; tab-size: 4; break-inside: avoid;
}
pre.plain code { background: none; padding: 0; font-size: 7.4pt; }
.listing {
  font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 7.35pt;
  line-height: 1.28; background: #fcfcfd; border: 0.4pt solid #e2e8f0;
  padding: 1.4mm 1.4mm; margin: 2mm 0 3.2mm;
}
.ln { display: grid; grid-template-columns: 8mm 1fr; align-items: start; }
.ln .n {
  text-align: right; padding-right: 2mm;
  color: #94a3b8; font-size: 6.9pt; padding-top: 0.25mm;
}
.ln .n.ct { color: #cbd5e1; font-size: 6.2pt; }
.ln .c { white-space: pre; tab-size: 4; padding-right: 1.6mm; }
.cover { break-after: page; }
.cover .badge {
  display: inline-block; font-size: 8pt; letter-spacing: 0.6pt; text-transform: uppercase;
  background: #eef2ff; color: #4338ca; padding: 1.2mm 2.6mm; border-radius: 1.4mm; margin-bottom: 4mm;
}
.cover h1 { font-size: 26pt; }
.cover .sub { font-size: 12.5pt; color: #334155; margin-bottom: 6mm; }
.cover .rule { height: 1.6mm; background: linear-gradient(90deg,#6366f1,#0ea5e9); margin: 0 0 6mm; border-radius: 1mm; }
.cover table { font-size: 9pt; }
.cover .note { font-size: 8.8pt; color: #475569; }
.toc-title { font-size: 17pt; margin: 0 0 2mm; }
.toc-note { font-size: 8pt; color: #64748b; margin-bottom: 4mm; }
.toc { font-size: 8.6pt; }
.toc div { display: flex; align-items: baseline; }
.toc .dots { flex: 1 1 auto; border-bottom: 0.4pt dotted #cbd5e1; margin: 0 1.6mm 0.9mm; }
.toc .pg { flex: 0 0 9mm; text-align: right; color: #334155; }
.toc .toc-h2 { font-weight: 700; margin-top: 2mm; font-size: 9.2pt; }
.toc .toc-h3 { padding-left: 5mm; color: #334155; margin-top: 0.5mm; }
.toc-page { break-after: page; }
.sentinel { font-size: 0.5pt; color: #ffffff; line-height: 0; height: 0; margin: 0; }
"""


def mark_numeric_cells(html_str):
    """Tandai sel tabel berisi angka/rentang/token pendek agar tidak dipecah baris."""
    NUMISH = re.compile(
        r"^[0-9][0-9\s.,:/–—-]*$"      # angka, rentang, daftar angka
        r"|^l\.\d+([–-]\d+)?$"          # rujukan baris "l.1584–1589"
        r"|^[A-Za-z]?\d+(\.\d+)*$"      # token pendek berangka
        r"|^—+$"
        r"|^[A-Z]\d*$"
    )

    def is_keep(txt):
        if not txt or " " in txt.strip():
            return False
        t = txt.strip()
        return len(t) <= 14 and bool(NUMISH.match(t))

    def fix_table(m):
        table = m.group(0)
        rows = re.findall(r"<tr>.*?</tr>", table, re.S)
        if len(rows) < 2:
            return table
        grid = []
        for r in rows:
            cells = re.findall(r"<t[hd][^>]*>.*?</t[hd]>", r, re.S)
            grid.append(cells)
        ncol = max(len(r) for r in grid)
        keep = set()
        for c in range(ncol):
            vals = []
            for r in grid:
                if c < len(r):
                    txt = re.sub(r"<[^>]+>", "", r[c]).strip()
                    vals.append(txt)
            vals = [v for v in vals if v]
            # sel header (th) tidak dijadikan penentu; hanya baris data
            data = []
            for r in grid:
                if c < len(r) and not r[c].startswith("<th"):
                    txt = re.sub(r"<[^>]+>", "", r[c]).strip()
                    if txt:
                        data.append(txt)
            if data and all(is_keep(v) for v in data):
                keep.add(c)
        if not keep:
            return table
        out_rows = []
        for r in rows:
            cells = re.findall(r"<t[hd][^>]*>.*?</t[hd]>", r, re.S)
            new_cells = []
            for c, cell in enumerate(cells):
                if c in keep:
                    cell = re.sub(r"^<(t[hd])([^>]*)>",
                                  lambda mm: "<%s%s class=\"num\">" % (mm.group(1), mm.group(2)),
                                  cell)
                new_cells.append(cell)
            new_row = r
            for old, new in zip(cells, new_cells):
                new_row = new_row.replace(old, new, 1)
            out_rows.append(new_row)
        new_table = table
        for old, new in zip(rows, out_rows):
            new_table = new_table.replace(old, new, 1)
        return new_table

    return re.sub(r"<table>.*?</table>", fix_table, html_str, flags=re.S)


def render_html(md, blocks, headings, pages):
    import markdown

    body = markdown.markdown(
        md,
        extensions=["tables", "sane_lists", "attr_list"],
        output_format="html5",
    )

    order = list(headings)
    counter = {"i": 0, "h2": 0}

    def add_id(m):
        tag = m.group(1)
        if counter["i"] >= len(order):
            return m.group(0)
        level, text = order[counter["i"]]
        if level != int(tag):
            return m.group(0)
        counter["i"] += 1
        cls = ""
        if tag == "2":
            counter["h2"] += 1
            if counter["h2"] > 1:
                cls = ' class="pb"'
        return '<h%s id="%s"%s>%s</h%s>' % (tag, slug(text), cls, m.group(2), tag)

    body = re.sub(r"<h([23])>(.*?)</h\1>", add_id, body, flags=re.S)
    body = mark_numeric_cells(body)

    for i, b in enumerate(blocks):
        html_block = render_listing(b) if b["listing"] else render_plain(b)
        body = body.replace("<p>@@CODEBLOCK%d@@</p>" % i, html_block)
        body = body.replace("@@CODEBLOCK%d@@" % i, html_block)

    cover = """
<section class="cover">
  <div class="badge">Modul UTS &middot; Versi 2.0</div>
  <h1>DuoAI Copilot:<br/>RAG + SLM On-Device</h1>
  <div class="sub">Panduan Bedah Kode Lengkap &mdash; semua file proyek ditampilkan utuh, baris-demi-baris</div>
  <div class="rule"></div>
  <table>
    <tr><th style="width:34%">Cakupan kode</th><td><b>26 file &middot; 6.342 baris</b> verbatim (dari 10.708 baris proyek)</td></tr>
    <tr><th>Metode</th><td>Kode disalin otomatis oleh <code>doc/tools/build_listings.py</code>; nomor baris asli di setiap baris</td></tr>
    <tr><th>Verifikasi</th><td>3 gerbang: penanda valid, setiap file dipakai sekali, dan <b>0 baris berbeda</b> terhadap file asli</td></tr>
    <tr><th>Struktur</th><td>Bagian 0&ndash;2 alur &middot; Bagian 3 bedah 10 file inti &middot; Bagian 4&ndash;8 hafalan &middot; Lampiran A&ndash;C kode pendukung</td></tr>
    <tr><th>Stack</th><td>LLaMA 3.2 3B (Ollama) &middot; nomic-embed-text &middot; OpenSearch k-NN &middot; Nginx &middot; Docker Compose</td></tr>
  </table>
  <p class="note" style="margin-top:6mm">Dokumen ini dibangkitkan dari <code>doc/tools/modul-uts.src.md</code>. Jangan mengedit PDF secara langsung &mdash; ubah naskah sumber lalu jalankan <code>python3 doc/tools/build_listings.py &amp;&amp; python3 doc/tools/build_pdf.py</code>.</p>
</section>
"""

    toc = ('<section class="toc-page">%s'
           '<div class="sentinel">[[TOC-END]]</div></section>' % build_toc(headings, pages))
    content = body

    return ("<!doctype html><html lang=\"id\"><head><meta charset=\"utf-8\"/>"
            "<title>Modul UTS &mdash; DuoAI Copilot (RAG + SLM)</title>"
            "<style>%s</style></head><body>%s%s%s</body></html>"
            % (CSS, cover, toc, content))


FOOTER = (
    '<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7pt;'
    'color:#94a3b8;padding:0 13mm;display:flex;justify-content:space-between;">'
    '<span>DuoAI Copilot &mdash; Modul UTS (RAG + SLM On-Device)</span>'
    '<span>Hal <span class="pageNumber"></span> / <span class="totalPages"></span></span>'
    "</div>"
)


def to_pdf(html_str, out_path):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.set_content(html_str, wait_until="load")
        page.emulate_media(media="print")
        page.pdf(
            path=out_path,
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=FOOTER,
            margin={"top": "15mm", "right": "13mm", "bottom": "16mm", "left": "13mm"},
            prefer_css_page_size=True,
        )
        browser.close()



# ------------------------------- GERBANG -------------------------------

def gate_overflow(pdf_path):
    """Tidak boleh ada karakter (non-spasi) di area konten yang melewati margin."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    bad = []
    for i in range(len(doc)):
        page = doc[i]
        width, height = page.get_width(), page.get_height()
        limit = width - 13 * 72 / 25.4 + 2.0     # margin kanan + toleransi glyph 0,7mm
        top = 15 * 72 / 25.4 - 2.0               # area konten (footer dikecualikan)
        bottom = height - 16 * 72 / 25.4 + 2.0
        tp = page.get_textpage()
        for j in range(tp.count_chars()):
            try:
                box = tp.get_charbox(j)
            except AttributeError:
                box = tp.get_charbounds(j)
            if box[1] < top or box[3] > bottom:
                continue                          # header/footer
            if box[2] > limit:
                ch = tp.get_text_range(j, 1)
                if ch.strip() == "":
                    continue
                bad.append((i + 1, round(box[2], 1), round(box[1], 1), ch))
                break
    doc.close()
    return bad


def gate_blank(pdf_path):
    """Tidak boleh ada halaman hampir kosong (<50 karakter)."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    out = []
    for i in range(len(doc)):
        txt = doc[i].get_textpage().get_text_range()
        if len(txt.strip()) < 50:
            out.append((i + 1, len(txt.strip())))
    n = len(doc)
    doc.close()
    return out, n


def gate_fill(pdf_path, threshold=700):
    """Laporkan halaman berisi sangat sedikit teks (kandidat halaman orphan)."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    low = []
    for i in range(len(doc)):
        txt = doc[i].get_textpage().get_text_range().strip()
        if len(txt) < threshold:
            low.append((i + 1, len(txt)))
    doc.close()
    return low


def gate_tails(pdf_path):
    """Ekor & kepala setiap listing harus muncul di PDF (bukti tak terpotong)."""
    import pypdfium2 as pdfium
    sys.path.insert(0, HERE)
    import listing_common as lc

    doc = pdfium.PdfDocument(pdf_path)
    alltext = norm("".join(doc[i].get_textpage().get_text_range() for i in range(len(doc))))
    doc.close()

    missing = []
    for e in lc.load_manifest():
        lines = lc.source_lines(e["path"])
        for idx in (0, len(lines) - 1):
            raw = lines[idx].strip()
            if not raw:
                continue
            probe = norm(raw)[:40]
            if probe and probe not in alltext:
                missing.append((e["label"], idx + 1, raw[:60]))
    return missing


def main():
    no_gate = "--no-gate" in sys.argv
    md = read_md()
    md, blocks = split_fences(md)
    headings = collect_headings(md)

    listings = [b for b in blocks if b["listing"]]
    total_rows = sum(len(b["lines"]) for b in listings)
    print("[1/5] markdown: %d blok kode (%d listing, %d baris bergutter)"
          % (len(blocks), len(listings), total_rows))
    print("[1/5] heading terdeteksi: %d" % len(headings))

    html1 = render_html(md, blocks, headings, {})
    print("[2/5] render pass-1 (Daftar Isi tanpa nomor)...")
    to_pdf(html1, TMP_PDF)

    pages, start, n1 = find_pages(TMP_PDF, headings)
    print("[3/5] pass-1: %d halaman; konten mulai halaman %d; %d/%d heading terpetakan"
          % (n1, start, len(pages), len(headings)))
    missing = [t for _, t in headings if slug(t) not in pages]
    for t in missing[:10]:
        print("      tak terpetakan: %r" % t[:70])

    html2 = render_html(md, blocks, headings, pages)
    print("[4/5] render pass-2 (Daftar Isi bernomor) -> %s" % PDF_PATH)
    to_pdf(html2, PDF_PATH)

    _, n2 = gate_blank(PDF_PATH)
    print("[5/5] pass-2: %d halaman (%s)" % (n2, "stabil" if n2 == n1 else "BERGESER"))

    if no_gate:
        print("gerbang dilewati (--no-gate)")
        return 0

    ok = True

    over = gate_overflow(PDF_PATH)
    if over:
        ok = False
        print("[GAGAL] %d halaman punya teks melewati margin:" % len(over))
        for p, x, y, ch in over[:10]:
            print("   hal %d: x=%.1f y=%.1f char=%r" % (p, x, y, ch))
    else:
        print("[ok] gerbang 1: tidak ada teks melewati margin kanan")

    blanks, _ = gate_blank(PDF_PATH)
    if blanks:
        ok = False
        print("[GAGAL] halaman hampir kosong: %s" % blanks[:10])
    else:
        print("[ok] gerbang 2: tidak ada halaman kosong")

    tails = gate_tails(PDF_PATH)
    if tails:
        ok = False
        print("[GAGAL] %d baris listing tidak ditemukan di PDF:" % len(tails))
        for lab, ln, txt in tails[:10]:
            print("   %s l.%d: %r" % (lab, ln, txt))
    else:
        print("[ok] gerbang 3: kepala & ekor semua listing hadir di PDF")

    low = gate_fill(PDF_PATH)
    if low:
        print("[info] halaman berisi <700 karakter (periksa visual): %s" % low[:12])
    else:
        print("[ok] gerbang 4: tidak ada halaman berisi sangat sedikit teks")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

