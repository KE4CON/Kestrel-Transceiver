"""Check that every math symbol's first prose use in a chapter is inside a
<mark class="sym"> highlight (house documentation standard, 2026-09-15).

Symbols can't be found reliably by pattern, so each chapter keeps an explicit
list: tools/symbols-<chapter>.txt, one "label<TAB>regex" per line, where the
regex matches the symbol as written in the chapter's Markdown source.

Usage: python check_symbols.py <chapter.md> <symbols-list.txt>
"""
import io, re, sys

md_path, list_path = sys.argv[1], sys.argv[2]
body = io.open(md_path, encoding="utf-8").read().split("## Sources for this chapter")[0]

masks = []
for pat in (r"<figure.*?</figure>", r"<p style=.*?</p>", r"\A[^\n]*\n\n\*[^\n]*\*\n", r"`[^`\n]*`"):
    masks += [(m.start(), m.end()) for m in re.finditer(pat, body, flags=re.S)]
marks = [(m.start(), m.end()) for m in re.finditer(r'<mark class="sym">.*?</mark>', body, flags=re.S)]
inside = lambda i, spans: any(a <= i < b for a, b in spans)

bad, n = [], 0
for line in io.open(list_path, encoding="utf-8"):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"):
        continue
    label, rx = line.split("\t", 1)
    n += 1
    first = next((m.start() for m in re.finditer(rx, body) if not inside(m.start(), masks)), None)
    if first is None:
        print("  NOT FOUND        " + label); bad.append(label); continue
    ok = inside(first, marks)
    print(("  highlighted      " if ok else "  NOT HIGHLIGHTED  ") + label)
    if not ok:
        bad.append(label)
print("RESULT:", ("ALL %d SYMBOLS HIGHLIGHTED AT FIRST USE" % n) if not bad else "FAILURES: " + ", ".join(bad))
sys.exit(1 if bad else 0)
