"""Render a Kestrel markdown document to a styled, printable PDF.

Usage:
    python md_to_pdf.py <input.md> [output.pdf]

Output defaults to docs/published/<input-stem>.pdf.

Runs two passes so the contents page carries real page numbers, then stamps
footers. Renders through headless Chrome, so tables and rules stay vector.
Requires: markdown, PyMuPDF, Google Chrome (auto-detected on Windows/macOS/
Linux; override with the KESTREL_DOCS_CHROME env var if needed).

First-time setup on a new machine (this venv is gitignored, so each machine
needs its own):
    python3 -m venv docs/internal/design/.venv
    docs/internal/design/.venv/bin/pip install pymupdf markdown openpyxl
"""

import base64
import datetime
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys

import fitz  # PyMuPDF
import markdown as md

HERE = pathlib.Path(__file__).parent
DOCS = HERE.parents[1]                      # docs/


def find_chrome():
    """Locate a headless-capable Chrome/Chromium across Windows, macOS, and
    Linux. KESTREL_DOCS_CHROME overrides everything, for a nonstandard
    install on either machine."""
    override = os.environ.get("KESTREL_DOCS_CHROME")
    if override:
        return override
    system = platform.system()
    if system == "Windows":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        names = ["chrome.exe"]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        ]
        names = ["google-chrome", "chromium"]
    else:
        candidates = [
            "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable",
            "/usr/bin/chromium-browser", "/usr/bin/chromium",
        ]
        names = ["google-chrome", "chromium-browser", "chromium"]
    for c in candidates:
        if pathlib.Path(c).exists():
            return c
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    sys.exit(
        "Could not find Chrome/Chromium. Install it, or set "
        "KESTREL_DOCS_CHROME to the executable path."
    )


CHROME = find_chrome()


def hex_rgb(h):
    """'#RRGGBB' or 'RRGGBB' -> (r, g, b) fractions, for fitz's color= kwarg."""
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


FOOTER_RULE_COLOR = hex_rgb("0F2A4A")   # --navy
FOOTER_TEXT_COLOR = hex_rgb("6B7E91")   # --muted

FONTS_DIR = HERE / "assets" / "fonts"


def _font_face_css():
    """Embed Carlito (SIL OFL, metric-compatible Calibri substitute - the
    real APRS-Command house font, see assets/fonts/NOTICE.md) as base64
    @font-face rules, so rendering doesn't depend on what's installed on
    the machine doing the rendering."""
    faces = [
        ("Carlito", "normal", "400", "Carlito-Regular.ttf"),
        ("Carlito", "normal", "600 700", "Carlito-Bold.ttf"),
        ("Carlito", "italic", "400", "Carlito-Italic.ttf"),
        ("Carlito", "italic", "600 700", "Carlito-BoldItalic.ttf"),
    ]
    blocks = []
    for family, style, weight, filename in faces:
        b64 = base64.b64encode((FONTS_DIR / filename).read_bytes()).decode("ascii")
        blocks.append(
            f"@font-face {{ font-family:'{family}'; font-style:{style}; "
            f"font-weight:{weight}; font-display:block; "
            f"src:url(data:font/ttf;base64,{b64}) format('truetype'); }}"
        )
    return "\n".join(blocks)


FONT_FACE_CSS = _font_face_css()

COVER_PHOTO = HERE / "assets" / "kestrel-cutout.png"
COVER_PHOTO_CREDIT = ('Cover photograph: American Kestrel in flight \u2014 '
                       'Andy Morffew \u00b7 CC BY 2.0')
COVER_KICKER = '100 W \u00b7 160M\u20136M SOFTWARE-DEFINED TRANSCEIVER'
COVER_BIG_TITLE = 'KESTREL'
COVER_AUTHOR = 'KE4CON'

CSS = """
""" + FONT_FACE_CSS + """

@page { size: Letter; margin: 16mm 17mm 18mm 17mm; }

:root {
  /* Text and brand colors measured directly from real APRS-Command .docx
     exports (docs/internal/build-log.md has the story) - not approximated. */
  --ink:#1A1A1A; --ink-soft:#4A4A4A; --muted:#6B7E91;
  --rule:#C7D3E0; --rule-soft:#DEE6EF; --surface:#F0F4F8;
  --navy:#0F2A4A; --accent2:#1A56A0; --gold:#C8961E; --crit:#C0392B;
  --seealso:#166434; --seealso-bg:#DBFBE6; --panel:#EBF3FB;
  --sans: "Carlito","Calibri",ui-sans-serif,system-ui,-apple-system,Arial,sans-serif;
  --sans-sb: "Carlito","Calibri",ui-sans-serif,system-ui,-apple-system,Arial,sans-serif;
  --mono: ui-monospace,"Cascadia Mono","Consolas","Liberation Mono",monospace;
}

*, *::before, *::after {
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}
* { box-sizing: border-box; }

body { background:#fff; color:var(--ink); font-family:var(--sans);
  font-size:10.2pt; line-height:1.55; margin:0; }

/* --- document title block --- */
h1 { font-family:var(--sans-sb); font-size:26pt; line-height:1.08;
  letter-spacing:-.02em; font-weight:600; color:var(--navy); margin:0 0 3mm; }
h1 + p em { color:var(--ink-soft); font-size:11pt; font-style:normal;
  font-family:var(--mono); font-size:8.5pt; letter-spacing:.04em; }
/* No rule here - the contents block below supplies the top rule. */
h1 + p { margin:0 0 6mm; }

/* Real APRS-Command section headings are a full-width filled navy bar
   with white bold text, not colored text with a rule underneath -
   confirmed across three independently generated documents. */
h2 { font-family:var(--sans-sb); font-size:14pt; line-height:1.3;
  font-weight:700; color:#fff; background:var(--navy);
  margin:9mm 0 3.5mm; padding:3mm 4mm; border-radius:2px; }
h3 { font-family:var(--sans-sb); font-size:11.5pt; font-weight:600;
  margin:6mm 0 2mm; color:var(--navy); }
h4 { font-family:var(--mono); font-size:7.5pt; letter-spacing:.14em;
  text-transform:uppercase; color:var(--muted); font-weight:600; margin:5mm 0 2mm; }

h2, h3, h4 { break-after:avoid; break-inside:avoid; }
p, li { orphans:3; widows:3; }
table, pre, blockquote, .callout { break-inside:avoid; }

p { margin:0 0 3.2mm; }
ul, ol { margin:0 0 3.5mm; padding-left:6mm; }
li { margin-bottom:1.6mm; }
li::marker { color:var(--accent2); }
li > ul, li > ol { margin-top:1.6mm; }

strong { font-weight:660; }
em { font-style:italic; }
mark.acro, mark.sym, mark.ref { background:#FFE680; color:var(--ink); padding:0 .12em; border-radius:2px;
  -webkit-box-decoration-break:clone; box-decoration-break:clone; }
a { color:var(--accent2); text-decoration:none; }

code { font-family:var(--mono); font-size:.86em; background:var(--surface);
  padding:.08em .3em; border-radius:2px; }
/* Headings keep code spans at the heading's own size - both for visual
   consistency and because the print-pass page-finder locates a heading by
   its rendered font size; a shrunk code span breaks that match. */
h1 code, h2 code, h3 code { font-size:1em; background:none; padding:0; }
pre { background:var(--surface); border:1px solid var(--rule); padding:3mm 3.5mm;
  margin:0 0 3.5mm; overflow:visible; white-space:pre-wrap;
  font-family:var(--mono); font-size:8pt; line-height:1.55; }
pre code { background:none; padding:0; font-size:inherit; }

blockquote { margin:0 0 3.5mm; padding:2.5mm 4mm; background:var(--surface);
  border-left:3px solid var(--accent2); }
blockquote p:last-child { margin-bottom:0; }

/* --- callouts, written in Markdown as a blockquote whose first thing is a
   bold kind label: NOTE, TIP, CAUTION, IMPORTANT, or SEE ALSO.
   (Do NOT write the literal Markdown syntax in this comment - the bold
   marker followed by a slash spells a comment terminator and silently
   kills every rule below it. That exact bug shipped here unnoticed from
   the day callouts were added until the first document actually used one.)
   Five kinds, colors matching the real APRS-Command house style
   (measured from its .docx/.pdf exports, not guessed): Note is muted
   gray-blue, Tip is accent blue, Caution is gold, Important is red, See
   Also is green. An earlier pass here invented a "Warning" kind (should
   be Caution), swapped Tip's color with Caution's, and missed See Also
   entirely - see docs/internal/build-log.md. */
.callout { margin:0 0 3.5mm; padding:3mm 4mm; border-left:3px solid; border-radius:2px; }
.callout p:last-child { margin-bottom:0; }
.callout-label { display:block; font-family:var(--mono); font-size:7pt;
  letter-spacing:.12em; text-transform:uppercase; font-weight:700; margin-bottom:1mm; }
.callout-note { background:var(--panel); border-color:var(--muted); }
.callout-note .callout-label { color:var(--muted); }
.callout-tip { background:#E7F0FA; border-color:var(--accent2); }
.callout-tip .callout-label { color:var(--accent2); }
.callout-caution { background:#FFF8E6; border-color:var(--gold); }
.callout-caution .callout-label { color:var(--gold); }
.callout-important { background:#FFF1F0; border-color:var(--crit); }
.callout-important .callout-label { color:var(--crit); }
.callout-seealso { background:var(--seealso-bg); border-color:var(--seealso); }
.callout-seealso .callout-label { color:var(--seealso); }

hr { border:none; border-top:1px solid var(--rule); margin:7mm 0; }

table { border-collapse:collapse; width:100%; font-size:8.6pt;
  margin:0 0 4mm; table-layout:auto; }
/* overflow-wrap:break-word, NOT anywhere: "anywhere" lets the table
   layout crush narrow columns to single-character widths and break
   words mid-word ("Amaz/on", "ITE/M"); break-word keeps every column
   at least its longest word wide, breaking only a token that alone
   exceeds its line (a URL, a long part number). */
th, td { text-align:left; padding:1.8mm 2.2mm;
  border-bottom:1px solid var(--rule-soft); vertical-align:top;
  overflow-wrap:break-word; }
thead { display:table-header-group; }
thead th { font-family:var(--mono); font-size:6.6pt; letter-spacing:.1em;
  text-transform:uppercase; color:var(--navy); font-weight:600;
  background:var(--panel); border-bottom:1px solid var(--rule); }
tbody tr:last-child td { border-bottom:none; }
table { border:1px solid var(--rule); }

/* --- contents --- */
.toc { border-top:2px solid var(--navy); border-bottom:1px solid var(--rule);
  padding:4mm 0; margin:0 0 7mm; break-inside:avoid; }
.toc-h { font-family:var(--mono); font-size:7.5pt; letter-spacing:.14em;
  text-transform:uppercase; color:var(--muted); font-weight:600; margin:0 0 3mm; }
.toc ol { list-style:none; margin:0; padding:0; }
.toc li { display:flex; align-items:baseline; gap:2mm; padding:1.1mm 0;
  font-size:9.8pt; border-bottom:1px dotted var(--rule-soft); margin:0; }
.toc li:last-child { border-bottom:none; }
.toc .tnum { font-family:var(--mono); font-size:8pt; color:var(--accent2);
  font-weight:700; min-width:6mm; }
.toc .tname { flex:1; }
.toc .tpg { font-family:var(--mono); font-size:9pt; color:var(--muted);
  font-variant-numeric:tabular-nums; }
"""

# Shared with make_pdf.py, which renders architecture-study.html through a
# different stylesheet but wants the identical cover.
COVER_CSS = """
/* --- cover page --- */
@page :first { margin:0; }
.cover { width:215.9mm; height:279.4mm; background:#0F2A4A;
  box-sizing:border-box; position:relative; overflow:hidden;
  font-family:var(--sans); color:#fff; text-align:center;
  break-after:page; page-break-after:always; }
.cover-art { padding:22mm 20mm 0; }
.cover-art img { max-width:118mm; max-height:100mm; }
.cover-rule1 { border:none; border-top:1.1mm solid #C8961E; width:120mm;
  margin:10mm auto 6mm; }
.cover-kicker { font-family:var(--mono); font-size:10.5pt; letter-spacing:.16em;
  color:#C8961E; font-weight:600; margin:0 0 4mm; }
.cover-title { font-size:52pt; font-weight:700; letter-spacing:.005em;
  color:#fff; margin:0 0 6mm; line-height:1; }
.cover-rule2 { border:none; border-top:0.6mm solid #C8961E; width:60mm;
  margin:0 auto 9mm; }
.cover-dockind { font-size:19pt; font-weight:700; color:#fff;
  margin:0 22mm 5mm; line-height:1.25; }
.cover-tagline { font-size:10.8pt; color:#C7D6E8; line-height:1.55;
  margin:0 30mm 12mm; }
.cover-meta { font-size:11pt; font-weight:600; color:#fff; margin:0 0 1.5mm; }
.cover-date { font-size:9.5pt; color:#9FB3CC; margin:0; }
.cover-credit { position:absolute; bottom:9mm; left:10mm; right:10mm;
  text-align:center; font-size:7pt; color:#6E84A6; }
"""


def build_cover_html(doc_kind, tagline, date_str):
    b64 = base64.b64encode(COVER_PHOTO.read_bytes()).decode("ascii")
    return f"""<section class="cover">
  <div class="cover-art"><img src="data:image/png;base64,{b64}" alt=""></div>
  <hr class="cover-rule1">
  <p class="cover-kicker">{COVER_KICKER}</p>
  <p class="cover-title">{COVER_BIG_TITLE}</p>
  <hr class="cover-rule2">
  <p class="cover-dockind">{doc_kind}</p>
  <p class="cover-tagline">{tagline}</p>
  <p class="cover-meta">{COVER_AUTHOR}</p>
  <p class="cover-date">{date_str}</p>
  <p class="cover-credit">{COVER_PHOTO_CREDIT}</p>
</section>"""


_DATE_RE = re.compile(r"([A-Z][a-z]+ \d{4})\.?\s*$")


def cover_fields_from_body(body_html):
    """Pull the doc title (h1) and its italic subtitle paragraph apart into
    the cover's doc-kind / tagline / date fields, without touching body_html."""
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", body_html, re.S)
    doc_kind = re.sub(r"<[^>]+>", "", h1_m.group(1)).strip().upper() if h1_m else ""

    sub_m = re.search(r"<p><em>(.*?)</em></p>", body_html, re.S)
    sub_text = re.sub(r"<[^>]+>", "", sub_m.group(1)) if sub_m else ""
    sub_text = re.sub(r"\s+", " ", sub_text).strip()

    date_m = _DATE_RE.search(sub_text)
    date_str = date_m.group(1) if date_m else datetime.date.today().strftime("%B %Y")
    if date_m:
        sub_text = sub_text[:date_m.start()].rstrip()

    # First sentence only - the full subtitle already appears under the h1 on page 2.
    tag_m = re.search(r"^(.*?[.!?])(\s|$)", sub_text)
    tagline = tag_m.group(1) if tag_m else sub_text
    return doc_kind, tagline, date_str


_CALLOUT_BLOCK_RE = re.compile(
    r"^>[ \t]*\*\*(NOTE|TIP|CAUTION|IMPORTANT|SEE ALSO):\*\*[ \t]*(.*(?:\n>.*)*)",
    re.M,
)


def mark_callouts(md_text):
    """`> **NOTE:** text` (also TIP/CAUTION/IMPORTANT/SEE ALSO), including
    wrapped continuation lines, becomes a styled callout div in the raw
    Markdown - done before md.markdown() runs, because Python-Markdown's
    classic blockquote parser merges adjacent `>` blocks across a blank
    line, which breaks a naive after-the-fact regex over the rendered
    HTML. Any other blockquote is left as Markdown and renders as a plain
    blockquote. Requires the md_in_html extension so the div's own content
    still gets Markdown-processed (bold, code, links inside the callout)."""
    def sub(m):
        kind = m.group(1)
        slug = kind.lower().replace(" ", "")
        body = "\n".join(line[1:].lstrip() if line.startswith(">") else line
                          for line in m.group(2).splitlines())
        return (f'<div class="callout callout-{slug}" markdown="1">\n'
                f'<span class="callout-label">{kind}</span>\n\n{body}\n</div>')
    return _CALLOUT_BLOCK_RE.sub(sub, md_text)


def build_html(body_html, titles, dest, pages=None, cover_html=""):
    rows = []
    for i, t in enumerate(titles, 1):
        pg = pages[i - 1] if pages else "&nbsp;"
        rows.append(
            f'<li><span class="tnum">{i:02d}</span>'
            f'<span class="tname">{t}</span><span class="tpg">{pg}</span></li>'
        )
    toc = ('<nav class="toc"><p class="toc-h">Contents</p><ol>'
           + "".join(rows) + "</ol></nav>")

    # Contents sits after the title block (h1 + its subtitle paragraph).
    split = re.search(r"</p>", body_html)
    at = split.end() if split else 0
    doc = body_html[:at] + toc + body_html[at:]

    dest.write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<style>{CSS}{COVER_CSS}</style></head><body>{cover_html}{doc}</body></html>",
        encoding="utf-8",
    )


def render(src_html, dest_pdf):
    if dest_pdf.exists():
        dest_pdf.unlink()
    r = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
         "--run-all-compositor-stages-before-draw",
         "--virtual-time-budget=4000", "--no-pdf-header-footer",
         f"--print-to-pdf={dest_pdf}", src_html.as_uri()],
        capture_output=True, text=True, timeout=180,
    )
    if not dest_pdf.exists():
        sys.exit(f"Chrome failed ({r.returncode}): {r.stderr[-1500:]}")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1]).resolve()
    out = (pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2
           else DOCS / "published" / (src.stem + ".pdf"))
    out.parent.mkdir(parents=True, exist_ok=True)

    text = mark_callouts(src.read_text(encoding="utf-8"))
    body = md.markdown(text, extensions=["extra", "sane_lists", "md_in_html"])
    titles = [re.sub(r"<[^>]+>", "", t).strip()
              for t in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
    cover = build_cover_html(*cover_fields_from_body(body))

    tmp_html = src.with_suffix(".print.html")
    pass1 = src.with_suffix(".pass1.pdf")

    # Pass 1 - find the printed page each h2 lands on, by type size not text.
    build_html(body, titles, tmp_html, cover_html=cover)
    render(tmp_html, pass1)
    d = fitz.open(pass1)
    found = {}
    for p in d:
        for blk in p.get_text("dict")["blocks"]:
            # Join every qualifying line in the block, not just one line at a
            # time - a heading that wraps to two lines is still one heading,
            # and matching line-by-line silently misses it (falls back to
            # page 1) because no single line equals the full title text.
            block_lines = []
            for line in blk.get("lines", []):
                spans = [s for s in line["spans"] if 13.0 <= s["size"] <= 18.5]
                if spans:
                    block_lines.append("".join(s["text"] for s in spans))
            if not block_lines:
                continue
            t = re.sub(r"\s+", " ", " ".join(block_lines)).strip()
            if t and t not in found:
                found[t] = p.number + 1
    d.close()
    pass1.unlink(missing_ok=True)
    pages = [found.get(t, 1) for t in titles]
    if pages != sorted(pages):
        print("WARNING: contents page numbers out of order:", pages)

    # Pass 2 - real contents, then stamp footers.
    build_html(body, titles, tmp_html, pages, cover_html=cover)
    render(tmp_html, out)
    tmp_html.unlink(missing_ok=True)

    doc_title = re.sub(r"<[^>]+>", "",
                       re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1)).strip()
    d = fitz.open(out)
    total = d.page_count
    for p in d:
        if p.number == 0:
            continue  # the cover carries no running footer
        w, h = p.rect.width, p.rect.height
        y = h - 26
        p.draw_line(fitz.Point(48, y - 9), fitz.Point(w - 48, y - 9),
                    color=FOOTER_RULE_COLOR, width=0.6)
        p.insert_text(fitz.Point(48, y + 1), doc_title, fontname="helv",
                      fontsize=7.2, color=FOOTER_TEXT_COLOR)
        lbl = f"{p.number + 1} / {total}"
        tw = fitz.get_text_length(lbl, fontname="helv", fontsize=7.2)
        p.insert_text(fitz.Point(w - 48 - tw, y + 1), lbl, fontname="helv",
                      fontsize=7.2, color=FOOTER_TEXT_COLOR)
    d.set_metadata({"title": doc_title, "author": "KE4CON",
                    "creator": "Kestrel docs pipeline"})
    stamped = out.with_suffix(".stamped.pdf")
    d.save(stamped, deflate=True, garbage=3)
    d.close()
    stamped.replace(out)

    print(f"WROTE {out}  pages: {total}  "
          f"size KB: {round(out.stat().st_size / 1024, 1)}")


if __name__ == "__main__":
    main()
