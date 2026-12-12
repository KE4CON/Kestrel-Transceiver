import subprocess, pathlib, re, sys
import fitz  # PyMuPDF

sys.path.insert(0, str(pathlib.Path(__file__).parent))
# CHROME, FONT_FACE_CSS, and hex_rgb are shared with md_to_pdf.py rather than
# duplicated - same Chrome-finding logic and same embedded house font/colors
# for every published document, cover included.
from md_to_pdf import (COVER_CSS, FONT_FACE_CSS, CHROME, hex_rgb,
                        build_cover_html)

HERE = pathlib.Path(__file__).parent
SRC = HERE / "architecture-study.html"
PRINT_HTML = HERE / "architecture-study-print.html"
PASS1 = HERE / "_pass1.pdf"
# HERE = docs/internal/design -> parents[1] = docs
OUT = HERE.parents[1] / "published" / "Kestrel-HF-Transceiver-RevB.pdf"

raw = SRC.read_text(encoding="utf-8")
markup = raw.split("</style>", 1)[1]

# Section titles, in document order, for the contents page.
SECTIONS = re.findall(r"<h2>(.*?)</h2>", markup, re.S)
SECTIONS = [re.sub(r"\s+", " ", re.sub(r"&nbsp;", " ", s)).strip() for s in SECTIONS]

PRINT_CSS = """
""" + FONT_FACE_CSS + """

@page { size: Letter; margin: 15mm 15mm 18mm 15mm; }

:root {
  /* Same house palette as md_to_pdf.py's CSS, measured from real
     APRS-Command .docx exports - see docs/internal/build-log.md. */
  --bg:#FFFFFF; --surface:#FFFFFF; --surface-2:#F0F4F8;
  --ink:#1A1A1A; --ink-soft:#4A4A4A; --muted:#6B7E91;
  --rule:#C7D3E0; --rule-soft:#DEE6EF;
  --navy:#0F2A4A; --accent2:#1A56A0; --accent2-dim:#E7F0FA; --gold:#C8961E;
  --crit:#C0392B; --crit-bg:#FFF1F0; --ok:#245B47; --ok-bg:#DFEFE8;
  --warn:#75530A; --warn-bg:#FFF8E6; --shade:#EFF2F7;
  --sans: "Carlito","Calibri",ui-sans-serif,system-ui,-apple-system,Arial,sans-serif;
  --sans-sb: "Carlito","Calibri",ui-sans-serif,system-ui,-apple-system,Arial,sans-serif;
  --mono: ui-monospace,"Cascadia Mono","Consolas","Liberation Mono",monospace;
  --measure: 100%;
}

*, *::before, *::after {
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}

* { box-sizing: border-box; }

body {
  background:#fff; color:var(--ink); font-family:var(--sans);
  font-size:10pt; line-height:1.5; margin:0;
}

.wrap { max-width:none; margin:0; padding:0; display:block; }

/* --- pagination : page 1 is cover + contents, every section starts fresh --- */
section { break-before: page; display:block; margin-top:0; }
.toc { break-after: page; }
figure, .note, .board, pre, .specstrip, .toc { break-inside: avoid; }
tr, h2, h3, h4 { break-inside: avoid; }
h2, h3, h4 { break-after: avoid; }
p, li { orphans:3; widows:3; }

/* --- masthead --- */
.mast { display:block; margin-bottom:8mm; }
.eyebrow { font-family:var(--mono); font-size:7.5pt; letter-spacing:.16em;
  text-transform:uppercase; color:var(--accent2); margin:0 0 3mm; }
h1 { font-family:var(--sans-sb); font-size:30pt; line-height:1.05;
  letter-spacing:-.02em; font-weight:600; color:var(--navy); margin:0 0 4mm; }
.standfirst { font-size:12pt; line-height:1.45; color:var(--ink-soft);
  max-width:none; margin:0 0 6mm; }

.specstrip { display:grid; grid-template-columns:repeat(6,1fr); gap:1px;
  background:var(--rule); border:1px solid var(--rule); margin:0 0 8mm; }
.spec { background:#fff; padding:2.5mm 3mm; display:block; }
.spec dt { font-family:var(--mono); font-size:6.5pt; letter-spacing:.12em;
  text-transform:uppercase; color:var(--muted); margin-bottom:1mm; }
.spec dd { margin:0; font-family:var(--mono); font-size:9pt; font-weight:600;
  font-variant-numeric:tabular-nums; }

/* --- contents --- */
.toc { border-top:2px solid var(--navy); border-bottom:1px solid var(--rule);
  padding:4mm 0; margin:0; }
.toc h4 { margin:0 0 3mm; }
.toc ol { list-style:none; margin:0; padding:0; display:block; }
.toc li { display:flex; align-items:baseline; gap:2mm; padding:1.2mm 0;
  font-size:10pt; border-bottom:1px dotted var(--rule-soft); }
.toc li:last-child { border-bottom:none; }
.toc .tnum { font-family:var(--mono); font-size:8pt; color:var(--accent2);
  font-weight:700; min-width:6mm; }
.toc .tname { flex:1; }
.toc .tpg { font-family:var(--mono); font-size:9pt; color:var(--muted);
  font-variant-numeric:tabular-nums; }

/* --- headings ---
   Real APRS-Command section headings are a full-width filled navy bar
   with white bold text, not colored text with a rule underneath -
   confirmed across three independently generated documents. Font-size
   kept at 16pt (unchanged) so the print-pass page-finder's heading-size
   window doesn't need retuning. */
h2 { font-family:var(--sans-sb); font-size:16pt; line-height:1.3;
  font-weight:700; color:#fff; background:var(--navy);
  margin:0 0 4mm; padding:3mm 4mm; border-radius:2px; }
h3 { font-family:var(--sans-sb); font-size:11.5pt; font-weight:600;
  color:var(--navy); margin:6mm 0 2mm; }
h4 { font-family:var(--mono); font-size:7.5pt; letter-spacing:.14em;
  text-transform:uppercase; color:var(--muted); font-weight:600; margin:0 0 2mm; }

p { margin:0 0 3mm; max-width:none; }
ul, ol { margin:0 0 4mm; padding-left:6mm; display:block; }
li { margin-bottom:1.8mm; padding-left:.5mm; }
li::marker { color:var(--accent2); }
strong { font-weight:660; }
code { font-family:var(--mono); font-size:.86em; background:var(--surface-2);
  padding:.08em .3em; border-radius:2px; }
/* Headings keep code spans at the heading's own size - both for visual
   consistency and because the print-pass page-finder locates a heading by
   its rendered font size; a shrunk code span breaks that match. */
h1 code, h2 code, h3 code { font-size:1em; background:none; padding:0; }
a { color:var(--accent2); text-decoration:none; }

/* --- callout --- */
.note { background:var(--surface-2); border:1px solid var(--rule);
  border-left:3px solid var(--accent2); padding:3.5mm 4mm; margin:0 0 4mm;
  display:block; max-width:none; }
.note p:last-child { margin-bottom:0; }

/* --- tables --- */
.scroller { overflow:visible; border:1px solid var(--rule); margin:0 0 3mm; }
table { border-collapse:collapse; width:100%; min-width:0; font-size:8.5pt;
  table-layout:fixed; }
caption { caption-side:bottom; text-align:left; font-size:8pt; color:var(--muted);
  padding:2mm 0 4mm; max-width:none; }
th, td { text-align:left; padding:2mm 2.5mm; border-bottom:1px solid var(--rule-soft);
  vertical-align:top; overflow-wrap:break-word; }
thead th { font-family:var(--mono); font-size:6.5pt; letter-spacing:.1em;
  text-transform:uppercase; color:var(--muted); font-weight:600;
  background:var(--surface-2); border-bottom:1px solid var(--rule); }
thead { display:table-header-group; }
tbody tr:last-child td { border-bottom:none; }
td.num, th.num { font-family:var(--mono); font-variant-numeric:tabular-nums; }
td.part { font-family:var(--mono); font-size:8pt; }
.rowlead { font-weight:640; }
.pick td { background:var(--accent2-dim); }

/* --- chips --- */
.chip { display:inline-block; font-family:var(--mono); font-size:6.5pt;
  letter-spacing:.08em; text-transform:uppercase; font-weight:700;
  padding:.15em .45em; border-radius:2px; white-space:nowrap; }
.chip-crit { background:var(--crit-bg); color:var(--crit); }
.chip-warn { background:var(--warn-bg); color:var(--warn); }
.chip-ok   { background:var(--ok-bg);   color:var(--ok); }

/* --- figures : full width, vector, no clipping --- */
figure { margin:0 0 4mm; display:block; }
.figframe { background:#fff; border:1px solid var(--rule); padding:3mm;
  overflow:visible; }
figure svg { display:block; width:100%; min-width:0 !important; max-width:100%;
  height:auto; color:var(--ink); }
figcaption { font-size:8.5pt; color:var(--muted); margin-top:2mm; max-width:none; }

.svg-box   { fill:#fff; stroke:var(--ink); stroke-width:1.4; }
.svg-box-a { fill:var(--accent2-dim); stroke:var(--accent2); stroke-width:1.6; }
.svg-shade { fill:var(--shade); stroke:var(--rule); stroke-width:1; }
.svg-lbl   { font-family:var(--mono); font-size:12.5px; fill:var(--ink); }
.svg-lbl-b { font-family:var(--mono); font-size:12.5px; font-weight:700; fill:var(--ink); }
.svg-sub   { font-family:var(--mono); font-size:11px; fill:#4A5871; }
.svg-arc   { font-family:var(--mono); font-size:11px; fill:var(--accent2); font-weight:700; }
.svg-line  { stroke:var(--ink); stroke-width:1.5; fill:none; }
.svg-line-a{ stroke:var(--accent2); stroke-width:1.8; fill:none; }
.svg-dash  { stroke:var(--muted); stroke-width:1.3; fill:none; stroke-dasharray:5 4; }

/* --- board cards --- */
/* Per-card borders, not a shared grid background: a grid that breaks across
   a page otherwise leaves a filled grey band on the first page. */
.boards { display:grid; grid-template-columns:1fr 1fr; gap:2.5mm;
  background:none; border:none; margin:0 0 4mm; }
.board { background:#fff; border:1px solid var(--rule); padding:3mm 3.5mm;
  display:block; }
.board-hd { margin-bottom:1.5mm; }
.board-no { font-family:var(--mono); font-size:9pt; font-weight:700;
  color:var(--accent2); margin-right:2mm; }
.board-nm { font-weight:660; font-size:10pt; }
.board p { font-size:8.5pt; color:var(--ink-soft); margin-bottom:2mm; }
.board-meta { font-family:var(--mono); font-size:7pt; color:var(--muted); }
.board-meta span:not(:last-child)::after { content:" · "; }

/* --- code --- */
pre { margin:0 0 4mm; background:var(--surface-2); border:1px solid var(--rule);
  padding:3mm 3.5mm; overflow:visible; white-space:pre-wrap;
  font-family:var(--mono); font-size:7.8pt; line-height:1.55; }
pre code { background:none; padding:0; font-size:inherit; }
.cmt { color:var(--muted); }

footer { border-top:1px solid var(--rule); padding-top:3mm; margin-top:6mm;
  font-family:var(--mono); font-size:7.5pt; color:var(--muted); line-height:1.6; }
"""


def toc_html(pages=None):
    rows = []
    for i, s in enumerate(SECTIONS, 1):
        pg = f'<span class="tpg">{pages[i-1]}</span>' if pages else '<span class="tpg">&nbsp;</span>'
        rows.append(
            f'<li><span class="tnum">{i:02d}</span>'
            f'<span class="tname">{s}</span>{pg}</li>'
        )
    return (
        '<nav class="toc"><h4>Contents</h4><ol>' + "".join(rows) + "</ol></nav>"
    )


COVER = build_cover_html(
    "ARCHITECTURE STUDY · REV B",
    "Phoenix, ported to hardware that can carry it: a C++ radio application "
    "on a Raspberry Pi CM5, with a small microcontroller underneath owning "
    "everything that must be timing-deterministic.",
    "August 2026",
)


def build(pages=None):
    doc = (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>Kestrel HF Transceiver</title>"
        f"<style>{PRINT_CSS}{COVER_CSS}</style></head><body>" + COVER + markup + "</body></html>"
    )
    # Insert the contents block right after the masthead.
    doc = doc.replace("</header>", "</header>\n" + toc_html(pages), 1)
    PRINT_HTML.write_text(doc, encoding="utf-8")


def render(dest):
    if dest.exists():
        dest.unlink()
    cmd = [
        CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=4000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={dest}",
        PRINT_HTML.as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not dest.exists():
        print("CHROME FAILED", r.returncode, r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)


# --- pass 1: find which printed page each section lands on -------------------
build()
render(PASS1)
d = fitz.open(PASS1)

# Locate headings by type size, not by text: body prose repeats section
# wording, and the contents list repeats all of it.
heading_pages = {}   # normalized heading text -> 1-based page
for p in d:
    for blk in p.get_text("dict")["blocks"]:
        # Join every qualifying line in the block - a heading that wraps to
        # two lines is still one heading; matching line-by-line silently
        # misses it because no single line equals the full title text.
        block_lines = []
        for line in blk.get("lines", []):
            spans = [s for s in line["spans"] if 15.0 <= s["size"] <= 20.0]
            if spans:
                block_lines.append("".join(s["text"] for s in spans))
        if not block_lines:
            continue
        txt = re.sub(r"\s+", " ", " ".join(block_lines)).strip()
        if txt and txt not in heading_pages:
            heading_pages[txt] = p.number + 1

pages = [heading_pages.get(s, 2) for s in SECTIONS]
missing = [s for s in SECTIONS if s not in heading_pages]
if missing:
    print("WARNING: headings not located:", missing)
if pages != sorted(pages):
    print("WARNING: contents page numbers are out of order:", pages)
n1 = d.page_count
d.close()
print("pass1 pages:", n1, "| section pages:", pages)

# --- pass 2: real contents, then stamp footers -------------------------------
build(pages)
render(OUT)

d = fitz.open(OUT)
total = d.page_count
for p in d:
    if p.number == 0:
        continue  # the cover carries no running footer
    w, h = p.rect.width, p.rect.height
    y = h - 26
    p.draw_line(fitz.Point(43, y - 9), fitz.Point(w - 43, y - 9),
                color=hex_rgb("0F2A4A"), width=0.6)
    p.insert_text(fitz.Point(43, y + 1), "Kestrel HF Transceiver  ·  Rev B",
                  fontname="helv", fontsize=7.2, color=hex_rgb("6B7E91"))
    label = f"{p.number + 1} / {total}"
    tw = fitz.get_text_length(label, fontname="helv", fontsize=7.2)
    p.insert_text(fitz.Point(w - 43 - tw, y + 1), label,
                  fontname="helv", fontsize=7.2, color=hex_rgb("6B7E91"))

d.set_metadata({
    "title": "Kestrel HF Transceiver — Architecture Study, Rev B",
    "author": "KE4CON",
    "subject": "100 W C++ software-defined HF transceiver: processor selection, "
               "eight-board PCB set, real-time discipline",
    "keywords": "SDR, amateur radio, HF, transceiver, C++, CM5, RP2350, KiCad",
    "creator": "Kestrel design study",
})
TMP = HERE / "_stamped.pdf"
d.save(TMP, deflate=True, garbage=3)
d.close()
TMP.replace(OUT)

print("WROTE", OUT, "pages:", total,
      "size KB:", round(OUT.stat().st_size / 1024, 1))
PASS1.unlink(missing_ok=True)
