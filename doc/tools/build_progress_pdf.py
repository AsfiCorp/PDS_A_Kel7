#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_progress_pdf.py — cetak doc/laporan_progress_rag.md menjadi PDF A4.

Alur: markdown -> HTML sederhana (heading, tabel, list, code block) -> PDF
dengan Chromium (Playwright) + footer nomor halaman.

Pemakaian:
    python3 doc/tools/build_progress_pdf.py
"""
import html
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MD_PATH = os.path.join(ROOT, "doc", "laporan_progress_rag.md")
PDF_PATH = os.path.join(ROOT, "doc", "laporan_progress_rag.pdf")

CSS = r"""
@page { size: A4; margin: 17mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
  font-size: 9.6pt; line-height: 1.55; color: #0f172a; margin: 0; }
p { margin: 0 0 2.4mm; text-align: justify; }
h1 { font-size: 22pt; line-height: 1.2; margin: 0 0 3mm; color: #1e1b4b; }
h2 { font-size: 14pt; line-height: 1.3; margin: 7mm 0 2.6mm; color: #312e81;
  padding-bottom: 1.4mm; border-bottom: 1.3pt solid #6366f1; break-after: avoid; }
h3 { font-size: 11pt; margin: 5mm 0 2mm; color: #1e293b; break-after: avoid; }
ul, ol { margin: 0 0 2.6mm; padding-left: 5.5mm; }
li { margin-bottom: 1mm; }
strong { color: #111827; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 8.3pt;
  background: #eef2ff; color: #3730a3; padding: 0.2mm 0.8mm; border-radius: 1mm; }
pre { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 7.6pt;
  line-height: 1.35; background: #f8fafc; border: 0.5pt solid #e2e8f0;
  border-radius: 1.2mm; padding: 2.2mm 2.6mm; margin: 2mm 0 3.2mm;
  white-space: pre-wrap; overflow-wrap: anywhere; break-inside: avoid; }
pre code { background: none; padding: 0; color: #0f172a; font-size: 7.6pt; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 3.4mm; font-size: 8.4pt; }
th { background: #eef2ff; text-align: left; font-weight: 700; color: #1e1b4b; }
th, td { border: 0.5pt solid #cbd5e1; padding: 1.3mm 1.8mm; vertical-align: top; }
tr { break-inside: avoid; }
hr { border: none; border-top: 0.5pt dashed #cbd5e1; margin: 4mm 0; }
blockquote { margin: 2mm 0 3mm; padding: 2mm 3mm; background: #f8fafc;
  border-left: 2.5pt solid #a5b4fc; }
"""

FOOTER = (
    '<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7pt;'
    'color:#94a3b8;padding:0 14mm;display:flex;justify-content:space-between;">'
    '<span>DuoAI Copilot &mdash; Laporan Progress RAG</span>'
    '<span>Hal <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
)



def inline(t):
    t = html.escape(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    return t


def md_to_html(md):
    lines = md.splitlines()
    out = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
            continue
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|", lines[i + 1]):
            header = [c.strip() for c in ln.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            h = "<table><thead><tr>" + "".join("<th>%s</th>" % inline(c) for c in header) + "</tr></thead><tbody>"
            for r in rows:
                h += "<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>"
            out.append(h + "</tbody></table>")
            continue
        if re.match(r"^#\s", ln):
            out.append("<h1>%s</h1>" % inline(ln[2:].strip()))
            i += 1
            continue
        if re.match(r"^##\s", ln):
            out.append("<h2>%s</h2>" % inline(ln[3:].strip()))
            i += 1
            continue
        if re.match(r"^###\s", ln):
            out.append("<h3>%s</h3>" % inline(ln[4:].strip()))
            i += 1
            continue
        if ln.strip() == "---":
            out.append("<hr/>")
            i += 1
            continue
        if re.match(r"^\d+\.\s", ln):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i]):
                items.append(inline(re.sub(r"^\d+\.\s+", "", lines[i])))
                i += 1
            out.append("<ol>" + "".join("<li>%s</li>" % x for x in items) + "</ol>")
            continue
        if ln.lstrip().startswith("- "):
            items = []
            while i < len(lines) and lines[i].lstrip().startswith("- "):
                items.append(inline(lines[i].lstrip()[2:]))
                i += 1
            out.append("<ul>" + "".join("<li>%s</li>" % x for x in items) + "</ul>")
            continue
        if ln.strip() == "":
            i += 1
            continue
        buf = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() != "" and not re.match(
            r"^(#|\||```|---|\d+\.\s|- )", lines[i]
        ):
            buf.append(lines[i])
            i += 1
        parts = []
        for raw in buf:
            brk = raw.endswith("  ") or raw.endswith("\\")
            text = raw.strip().rstrip("\\").strip()
            parts.append(inline(text) + ("<br/>" if brk else ""))
        out.append("<p>%s</p>" % " ".join(parts))
    return "\n".join(out)


def main():
    md = io.open(MD_PATH, encoding="utf-8").read()
    body = md_to_html(md)
    html_str = (
        '<!doctype html><html lang="id"><head><meta charset="utf-8"/>'
        "<title>Laporan Progress RAG &mdash; DuoAI Copilot</title>"
        "<style>%s</style></head><body>%s</body></html>" % (CSS, body)
    )

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.set_content(html_str, wait_until="load")
        page.emulate_media(media="print")
        page.pdf(
            path=PDF_PATH,
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=FOOTER,
            margin={"top": "17mm", "right": "14mm", "bottom": "16mm", "left": "14mm"},
            prefer_css_page_size=True,
        )
        browser.close()
    print("PDF_WRITTEN", PDF_PATH, os.path.getsize(PDF_PATH))


if __name__ == "__main__":
    main()

