# Kestrel documentation

Documentation is split into **public** material — what users and contributors
read — and an **`internal/`** area holding engineering documents that do not
ship.

## Layout

| Path | Contents |
|---|---|
| `published/` | Finished, shareable `.pdf` deliverables. Tracked in git. |
| `internal/` | Engineering documents users never need to see. |
| `internal/design/` | Design documents (Markdown), the architecture study (HTML), the shared PDF pipeline, and cover assets. |

## What exists today

Four published PDFs, all sharing one visual identity (navy `#1F3A5F` +
gold `#D9A521`, matching the APRS-Command house style) and the same cover —
the project wordmark over an American Kestrel in flight, per-document title
and tagline pulled automatically from that document's own heading:

- **[Architecture Study, Rev B](published/Kestrel-HF-Transceiver-RevB.pdf)**
  — the concise visual overview: processor selection, the eight-board PCB
  set, the software architecture, real-time discipline, and risks, built
  around hand-drawn diagrams. Source: `internal/design/architecture-study.html`.
- **[The Kestrel Strategy](published/kestrel-strategy.pdf)** — the complete
  design record, one flowing document rather than a pile of separate
  files. Fourteen chapters: history, a full pros-and-cons analysis of the
  T41-EP project, the core architecture and language decisions, the reuse
  strategy and phased build order, the buildability standing rule, and
  then every individual design chapter — the compute–RF interface
  contract, EMC and shielding, boards 5/8/7, the RP2350 firmware, the
  state-machine port, and the display design. Source:
  `internal/design/kestrel-strategy.md`. These two documents cross-reference
  each other rather than duplicate each other — read the Architecture
  Study for the ten-minute pitch, the Strategy for everything else.
- The K9HZ board order (`hardware/k9hz-board-order.md`) and the consolidated
  component BOM (built from `hardware/vendor-boms/`).

**Prior to 2026-08-17, this project's design record was eleven separate
Markdown documents** — T41 project analysis, language decision, build
strategy, display design, the interface spec, the EMC design, and one
document per board/firmware/state-machine topic. They read as
disjointed — the same facts restated in three or four places, no
narrative connecting them, thirteen separate revision-history tables to
check. All eleven are now chapters of *The Kestrel Strategy* instead;
their content is unchanged (only deduplicated and reordered into one
continuous story), and every one of them is still recoverable in full
from git history at any commit before the consolidation.

## The complete documentation set

This is the full inventory — what exists, what is next, and what only
becomes possible once there is hardware or a UI to describe. Kept up to
date here so no category gets forgotten as the project grows; the build
log's Open Items table tracks the near-term work, this table tracks shape.

### Engineering & design documents — `internal/design/`

| Document | Status |
|---|---|
| Architecture Study (Rev B) | **Done** — the concise visual overview |
| The Kestrel Strategy | **Done** — the complete record, 14 chapters (see above) |
| Board 6 hardware detail, beyond the display design chapter | *Not started* — folded into Strategy Ch. 13 for now; may warrant its own chapter later |
| The Kestrel Board Book | **Done** (first edition 2026-08-26) — what each of the nine boards does, how it works, and how it's assembled; the engineering companion the per-board step-by-step assembly instructions will build on |
| Per-board step-by-step assembly instructions | *Next* — one document per board, written in the Phase 5 order against the Board Book, following the T41 community's own per-board manual precedent |
| Calibration & Bring-Up Test Plan | *Not started* — becomes concrete during Phase 5, will likely become Strategy Ch. 15 |

### Hardware order & reference — `hardware/`

| Document | Status |
|---|---|
| K9HZ Board Order | **Done** — sent to Bill 2026-08-17 |
| Component BOMs | **Done** — consolidated from vendor sheets |

### Internal process documents — `internal/`

The house standard's audit/reference/testing layer. Exists in spirit today
via the build log; not yet split into its own files because there is not
yet enough material to justify the split.

| Document | Status |
|---|---|
| Build Log (`internal/build-log.md`) | **Done** — the dated engineering journal, mandatory every session |
| `internal/audit/` — EMC survey results ledger (V1–V5 runs) | *Not started* — first entry lands with Phase 5 bring-up |
| `internal/reference/CAPABILITIES.md` | *Not started* — what the HAL/software supports vs. planned, once `hal/` exists |
| `internal/reference/` datasheet extracts | *Not started* — RP2350, CM5, PCM1804/1794, Si5351 notes as they get used |
| `TESTING_CHECKLIST.md` | *Not started* — golden-vector tests, sanitizer runs, per-kernel budgets, per-board bring-up |

### User-facing documents — three core guides, plus one naming decision

House standard calls for an Installation Guide, User Manual, and
Programming Guide, each built by the full python-docx pipeline (`build.py`
+ `chapters/*.json` + a shared `style.py`, matching APRS-Command's DOCX
output exactly) rather than the Markdown pipeline above — that schema is
built for step-by-step, screenshot-and-callout content, which these three
are and the engineering documents above are not.

**Naming note worth deciding before these are scaffolded:** for most house
projects "Installation Guide" means installing software. Kestrel is a kit
build — assembling eight PCBs into an enclosure is the bigger, more
error-prone task, and it is not a software install at all. The plan is two
separate documents rather than one overloaded one:

| Document | Purpose | Screenshots |
|---|---|---|
| `build-guide/` (proposed name) | Physical assembly: boards, enclosure, EMC gasketing, bring-up order | Photos, not screenshots |
| `installation-guide/` | Flashing the CM5 image and RP2350 firmware, first power-on | Yes |
| `user-manual/` | Operating the finished radio — every menu, control, and CAT command | Yes |
| `programming-guide/` | How and why the code works, for maintainers | No — it is a code book |

None of these four can be written until there is a radio and a UI to
describe (Phase 2 onward). They are listed here, with the naming question
flagged, so the layout is agreed before the content arrives rather than
renamed midway through writing it.

## Rebuilding a document

Every Markdown design document, plus the architecture study and the BOM,
render through the same pipeline and pick up the same cover automatically:

```bash
python internal/design/md_to_pdf.py internal/design/<doc>.md
python internal/design/make_pdf.py            # architecture study specifically
python ../hardware/vendor-boms/make_bom_pdf.py # component BOM specifically
```

Requires Chrome (headless rendering, so tables and diagrams stay vector) and
PyMuPDF. Each build runs two passes: the first measures where each section
lands, the second writes the contents page with real page numbers and stamps
the footers. Output goes to `published/`.

The cover — wordmark, gold rule, per-document title/tagline, and the kestrel
photograph — is defined once in `internal/design/md_to_pdf.py`
(`COVER_CSS` / `build_cover_html()`) and imported by every other build
script, so there is one place to change the identity, not several. See
`internal/design/assets/README.md` for the cover photo's license and credit.
