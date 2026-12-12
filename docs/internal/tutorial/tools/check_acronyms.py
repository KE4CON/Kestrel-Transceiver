import io, re, sys

path = sys.argv[1]
t = io.open(path, encoding="utf-8").read()
body = t.split("## Sources for this chapter")[0]

mask_patterns = [
    r"<figure.*?</figure>",
    r"<p style=.*?</p>",
    r"^# [^\n]*$",
    r"\A(?:[^\n]*\n){0,3}?\*[^*\n][^\n]*\*\n",
    r"`[^`\n]*`",
]
masks = []
for pat in mask_patterns:
    masks += [(m.start(), m.end()) for m in re.finditer(pat, body, flags=re.S | re.M)]
marks = [(m.start(), m.end()) for m in re.finditer(r'<mark class="acro">.*?</mark>', body, flags=re.S)]

def inside(i, spans):
    return any(a <= i < b for a, b in spans)

skip_re = re.compile(
    r"^(OPEN|DECISION|NOTE|CAUTION|IMPORTANT|TIP|DATA|TUNE|K9HZ|T41|IC|WSJT|GB|MB|MHZ|II|III|IV|VI|AB"
    r"|[A-Z]{1,2}\d+[A-Z]?|[A-Z]+\d{2,}[A-Z0-9]*|CM5016064|RD70HVF1C|ABLNO|LFE5U|ECP5"
    r"|RP2350B?|MASWSS0179|LM4871|BCM2712)$")
tok_re = re.compile(r"(?<![A-Za-z0-9_`\-])([A-Z][A-Z0-9]{1,}(?:/[A-Z]{1,})?)s?(?![a-z0-9_`])")

first = {}
for m in tok_re.finditer(body):
    tok = m.group(1)
    if skip_re.match(tok) or inside(m.start(), masks):
        continue
    first.setdefault(tok, m.start())

bad = []
for tok, pos in sorted(first.items(), key=lambda kv: kv[1]):
    ok = inside(pos, marks)
    if not ok:
        bad.append(tok)
    print(("  highlighted     " if ok else "  NOT HIGHLIGHTED ") + tok)
print("RESULT:", "ALL FIRST USES HIGHLIGHTED (%d acronyms)" % len(first) if not bad else "FAILURES: " + ", ".join(bad))
