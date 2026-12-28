# CLAUDE.md — Kestrel SDR Transceiver

## The only live repository

All Kestrel work is pulled from and pushed to **`KE4CON/Kestrel-Transceiver`**.
`KE4CON/Kestrel-Archive` is a read-only history copy: never take current work
from it. GitHub forwards the old name `KE4CON/Kestrel` to the archive, so a
folder whose address still says `Kestrel.git` is talking to the archive.

Before any fetch, pull or push, and before saying a copy is up to date, run
`gh repo view --json nameWithOwner` in the folder. If it does not say
`KE4CON/Kestrel-Transceiver`, stop and tell the owner.

## Project Overview

**Kestrel** is a 100 W, 160 m – 6 m software-defined amateur radio transceiver.
The radio application is **C++20 on Linux**, running on a Raspberry Pi Compute
Module 5; an RP2350 microcontroller sits underneath it and owns everything that
must be timing-deterministic.

It is a descendant of **Phoenix** (`C:\Dev\Phoenix`), the C/C++ firmware for
the Teensy 4.1-based T41-EP. Phoenix's DSP chain, CAT implementation, state
machines, tests, and simulator carry over as code where porting doesn't cost
the project an improvement — consult Phoenix rather than reinventing by
default; see `docs/internal/design/kestrel-strategy.md`, Chapter 3, for the
reasoning. (An earlier design round targeted C#; the Rev B architecture study
and all current docs reflect the C++ decision.)

**Porting is the default tool, not the goal.** Kestrel exists because an
analysis of the T41 identified its real weaknesses and set out to fix them
— that's the founding motive, not a footnote to "port, not rewrite." Port
what the T41 community already debugged and where the analysis found no
fault (its RF plumbing, mostly); replace what the analysis flagged as weak
(concentrated in compute and conversion) or wherever a change genuinely
improves the radio. When porting and improvement conflict, improvement
wins — a departure from Phoenix is not itself a cost to weigh against a
change's benefits, it's what the project is for. Decision-audit.md's
adversarial-review discipline (below) is how "genuinely improves" gets
checked, not assumed.

**Current status: design only.** No board is fab-ready and no code exists yet.
The CM5, its official IO Board, 2× Pico 2, the GPS module, and the bench kit
are in hand (arrived through 2026-08-31); the K9HZ bare boards are on order
pending restock. The authoritative documents are in `docs/published/`.

## KE4CON Engineering Standard (applies to this project)
This project follows the **KE4CON Engineering Standard** — the copy in `standards/` (version in
`standards/VERSION`; source: github.com/KE4CON/Engineering-Standards). It is part of these
instructions; the rules in it apply to every change here. Do not edit files in `standards/` — update the
standard upstream and re-sync with its `scripts/sync_standard.py`.

@standards/ESSENTIALS.md

The full documents are in the same folder — read the relevant one when the task calls for it (they are
deliberately NOT imported, to keep every session's context small): `standards/PRINCIPLES.md` (the why
behind each rule), `standards/QA.md` (gates and the M0–M12 audit methods — read before any audit),
`standards/AUDIT-TRAIL.md` (record formats), `standards/WORKFLOW.md`, `standards/DOCUMENTATION.md`
(read before writing any guide), `standards/DISTRIBUTION.md` (signing and releases).

Where this project's CLAUDE.md is stricter than the standard, this file wins. Where it is looser, the
standard wins. Project-specific records live below: scope decision, layers, phases, Verified/Unverified
lists, decision records, packages.

Audit trail for this project: `docs/CHANGELOG.md` (changes) and `docs/internal/audit/FINDINGS.md`
(audits, test sessions, and their findings).

## Rule #1 — the order of work, and never redoing finished work

**The user's explicit Rule #1 (2026-08-31): "I do not want to have to redo
work we have already completed."** Kestrel has already paid this price once:
board 5's and board 8's schematics *and* layouts were both discarded and
restarted from scratch — not because of a technical error, but because they
were drawn before their inputs were settled.

**The authoritative order of work is
[`docs/internal/design/kestrel-work-order.md`](docs/internal/design/kestrel-work-order.md).**
Read it before starting any new stretch of work, and re-check it whenever new
scope lands. It **supersedes the phase plan in `kestrel-strategy.md` Chapter 4
Part 3**, which predates the CM5 IO Board pivot, the board 5/8 restart, and the
twelve features committed 2026-08-31.

Three sequencing rules govern it:

- **Contracts before schematics.** Every board-to-board interface (signal
  list, connector, pinout, power budget) is frozen as a written contract
  *before* the boards on either side of it are drawn. This is the same
  discipline the project already applies to software — `hal/` interfaces
  written before implementations, where Chapter 4 calls the contract "the
  consolidation mechanism" — applied to hardware.
- **Spokes before hubs.** Boards 5 and 8 are the hub boards: **seven** of
  their board-to-board connections are still undrawn, and every one is blocked
  on a board that is not yet designed. They get drawn *after* the boards
  feeding them, against frozen contracts — never before.
- **Gates before the work they gate.** The Phase 0 jitter gate ("p99.9 block
  time < 5 ms over 24 h, or the architecture goes back to the drawing board")
  is still unexecuted and can still invalidate every board design in the
  project. It runs before board design resumes.

## The build log is mandatory

`docs/internal/build-log.md` is the project's dated engineering journal.
**Every work session ends by adding an entry** (Did / Why / Decided / Waiting
on, newest first) **and updating its "Open items" table.** Money spent gets
logged with amount, vendor, and purpose. Read the Open items table at the
start of any session — it is the authoritative "where were we."

## The load-bearing architectural rule

Kestrel splits at the **determinism boundary**, and this rule governs nearly
every design decision:

- **RP2350, plain C — hard real time.** T/R sequencing, PA bias, the iambic
  keyer, SWR/over-current/over-temperature trips, front panel debounce, and the
  I²S/TDM codec streams via PIO. Jitter budget: microseconds.
- **CM5, C++ on Linux — soft real time.** DSP, state machines, UI, CAT
  control, calibration, persistence. Budget: 10.67 ms per 2048-sample block at
  192 kHz.

Samples cross the boundary. **Transmit timing never does.** If a proposed
change puts a protection or sequencing path through the CM5, Linux, or the
network, it is wrong regardless of how convenient it looks.

## Rules for code in the audio path

1. **No steady-state allocation.** Pre-allocate at startup; no `new` below the
   UI layer; lock-free ring buffers between threads.
2. **Sanitizers stay on in CI.** ASan/UBSan on every push, `-Wall -Wextra
   -Werror`. The Teensy shipped a DMAMEM NaN bug because it had neither an MMU
   nor sanitizers; we have both, permanently.
3. **Pin and isolate.** `isolcpus`/`nohz_full`, `SCHED_FIFO` priority 80,
   `mlockall`. IRQ affinity moved off the DSP core.
4. **Profile before hand-vectorizing.** CMSIS-DSP's NEON build keeps Phoenix's
   `arm_*` API; reach for intrinsics only where measurement says so. FFT is
   FFTW3f — do not write one.
5. **Per-kernel budgets in CI** via Google Benchmark, so the block budget is
   enforced kernel-by-kernel.

## Portability constraints (a QRP variant is on the roadmap)

- **Sample rate is a runtime value, never a `const`.** Filter tables and block
  sizes computed at startup.
- **Do not assume four cores.** Affinity and thread counts come from config.
- **The compute↔RF connector is a written spec** (I/Q frames over SPI, control
  over UART, defined power pinout) so the SoC can change without a redesign —
  it exists: `docs/internal/design/kestrel-strategy.md`, Chapter 6.

## Planned repository layout

```
docs/       architecture study now; installation / user / programming guides later
hardware/   KiCad projects, eight boards
firmware/   RP2350 real-time coprocessor, C
software/   the C++ application (CMake): core, statemachines, dsp, hal,
            hal_hw, hal_sim, cat, storage, ui (Qt/QML), app, tests
```

## Working with this codebase

- **State machines are generated, not hand-written.** Edit the `.drawio`
  diagram and regenerate with StateSmith. Phoenix's diagrams and generated
  sources carry over — reuse them.
- **Hardware goes behind an interface.** New hardware means a new `I*Board`
  interface in `hal/` plus a simulated implementation in `hal_sim/`, so the
  desktop build keeps working.
- **The display reads state and never mutates it.** Phoenix proves this is
  testable by disabling the display entirely; preserve that property.
- **Port tests, don't rewrite them.** Phoenix has 657 GoogleTest cases and
  golden I/Q waveforms in `C:\Dev\Phoenix\code\test\` — they come across with
  the code they test, and disagreement with them is a bug until proven an
  improvement.
- **Decisions get dissected, not just made — and revision count is free.**
  The user's explicit standing preference (2026-08-18): every load-bearing
  decision should eventually face a genuine adversarial review (the "Why
  not an FPGA" / "second CM5" / RP2350-alternatives pattern — steelman the
  alternative, run the numbers, record the verdict either way). Never
  avoid reopening a document because it would bump a revision number;
  `docs/internal/design/decision-audit.md` tracks which decisions have
  been through this and which are still unexamined.
- **A claim to match an external standard needs a source, not a memory.**
  "Match APRS-Command's house style" was implemented once from a plausible-
  sounding description (a guessed navy/gold and "Segoe UI Semibold") instead
  of by opening a real APRS-Command document and reading its actual font and
  colors — wrong on both counts, caught weeks later (build log 2026-08-18).
  The corrected, complete standard was built globally at
  `~/.claude/skills/document-standard/` (its `SKILL.md` has the full spec
  and the evidence behind every value) so it applies the same way across
  every project, not just this one. **That skill was built on the
  MacBook Pro and `~/.claude/` does not sync through GitHub, so it is not
  present on the Windows machine** (found 2026-09-15; the gap and how to
  close it are recorded in the global `CLAUDE.md`, "House doc pipeline").
  On Windows, the working reference is the global `CLAUDE.md` plus
  Kestrel's own pipeline (`docs/internal/design/md_to_pdf.py`,
  `make_pdf.py`), which implements the same measured values with comments
  citing their source. That pipeline isn't literally the same code as the
  skill's renderer, since it has Kestrel-specific
  orchestration (the architecture study's separate HTML pipeline, the BOM
  workbook conversion) that doesn't generalize; keep the two in sync by
  hand if the global spec changes. When told to match another project's
  format, branding, or convention, open
  a real artifact from that project and extract the actual values before
  writing any code or CSS.
- **Never guess or assume a technical value — calculate it, measure it,
  or pull it from a definitive source, then verify the result
  independently afterward.** This applies to every number that feeds
  into generated code or hardware: pin coordinates, dimensions,
  resistor/component values, protocol parameters, connector pinouts,
  clock frequencies — anything with a real, checkable answer.
  Real incident (2026-08-30): a KiCad schematic-generator script
  computed wire-to-pin coordinates from an assumed, centered
  pin-layout formula instead of reading the real symbol library
  file's own `(pin (at x y angle))` entries. The assumption was wrong
  on two different symbol families (real pins aren't centered the way
  guessed, and the USB-C receptacle symbol uses a completely different
  layout than assumed) — wires were drawn near their intended pins but
  not touching them, so the connections silently didn't exist. KiCad's
  own ERC did not catch it (its `pin_not_connected` check has a blind
  spot for this exact failure mode), so the defect went undetected
  across three schematic sheets until directly comparing against the
  real, extracted pin coordinates. **The fix in every case is the
  same discipline**: before writing a coordinate, value, or pinout
  into generated code, extract it from the real source (the library
  file, the datasheet, the vendor schematic, a direct measurement) —
  never reconstruct it from a remembered convention or a plausible
  pattern — and afterward, check the result against that same source
  a second, independent way (not just "did the tool report success").
  A check that has a known blind spot (like ERC here) is not
  sufficient proof by itself; when in doubt, verify with more than
  one independent method.
- **Read a git commit message back against the real diff before
  running the commit — every time, not just when it feels risky.**
  This is the same "never guess" discipline applied to git: a commit
  message is a claim about what changed, and that claim needs
  checking against the actual `git show --stat`/diff, not assumed
  from what you meant to type. Real incident (2026-08-30): the same
  session that produced the wire-placement bug above committed twice
  with a copy-pasted heredoc message left over from an earlier
  commit, describing content the commit didn't actually contain —
  and it happened a second time immediately after the first was
  caught and apologized for, in the same session, on the very next
  commit. Both were fixable locally only because nothing had been
  pushed yet. Before running `git commit`, confirm the message
  describes the files/content actually staged, not a message that
  was merely nearby or recently used.

## Rebuilding the architecture study

```bash
python docs/internal/design/make_pdf.py
```

Requires Chrome and PyMuPDF. Reads `architecture-study.html`, writes
`docs/published/Kestrel-HF-Transceiver-RevB.pdf` — two passes, so the contents
page carries real page numbers.

## Buildable on a ham's bench — with the fab house doing the fine work

**Kestrel is primarily the owner's own radio, shared openly** — the design,
schematics, and BOM are published for anyone who wants them, and others are
welcome to build it. It is not primarily a kit product, and its design
targets are set by "make this the best radio possible," not by the
lowest-common-denominator builder. *(Changed deliberately 2026-08-31; the
project began as a kit-first design and the owner revised that position
after working the design through — decision-audit item 19, build log
2026-08-31 (j).)*

- **Performance wins over solderability on part selection.** In the owner's
  words: *"I want to use the best most advanced parts for this radio that
  will make it the best radio possible. If that requires the use of parts
  that are a little difficult to solder then that is the trade off we'll
  have to make."* Fine-pitch packages — QFN, LFCSP, BGA, exposed-pad — are
  selected **on their merits** and placed by fab PCBA (JLCPCB partial
  assembly; the boards already go there). The owner hand-solders the
  ordinary tier: through-hole, SOIC, TSSOP, 0805 and larger. Other builders
  may use the same PCBA service or attempt the fine-pitch work themselves —
  that is their choice, and the design does not bend to guarantee a
  hand-only path.
- **RF shielding uses off-the-shelf hardware, not fabrication skill.**
  Board-level SMT shield cans (stamped fence + snap-on lid) solder in the
  same pass as everything else and need zero soldering skill for the lid —
  use these, not a hand-soldered continuous fence seam. Same logic for
  gasket material (conductive fabric-over-foam tape, cut to length) and
  finger stock (purchased by the strip, cut and screwed down) — buy the
  part, don't fabricate it.
- **Enclosure finish is bought, not chemically applied.** Don't design
  around conductive chromate conversion coating or masked anodizing on
  custom panels — that's a plating-shop process, not a home one. Use a
  stock enclosure with an appropriate finish already on it, and lean on
  gasket tape at every seam so the design doesn't depend on the builder's
  own surface prep.
- **Enclosure construction stays in reach of a hobbyist order.** Extruded
  aluminum (stock, cut to length) or laser-cut/bent sheet metal from a
  hobbyist-facing service (front-panel/enclosure shops that ship one-off
  orders) are real options. Die-cast is not — it needs tooling that only
  pays off at production volume Kestrel will never see.
- **Test equipment caps at a well-equipped ham shack.** Multimeter, a basic
  scope, a signal generator, near-field probes, and a tinySA-class spectrum
  analyzer (~$150 total, per the EMC verification protocol) — never design
  a bring-up step that assumes a VNA, a precision power meter, or a
  calibration lab.
- **Every board's BOM is orderable from Mouser/DigiKey**, and the fiddly
  parts go to fab PCBA rather than the bench. What used to read "must be
  assemblable by hand" no longer binds part selection — see the note above.

**Decisions this reopened, each on the record rather than silently:**
decision-audit **item 4** (Pico 2 module vs. a bare RP2350B — the QFN
objection was gone) — **closed 2026-09-15: board 5 carries a bare RP2350B,
placed by the fab house, for its 48 GPIO** (RP2350B vs. RP2354B, the variant
with 2 MB flash stacked in the package, is a B2 sub-choice) — and **item 27**'s
ADC choice (16-bit parts previously excluded on packaging are now candidates on
merit).

Where one of the **remaining** constraints above — enclosure construction,
bought shielding hardware, the bench-equipment cap — conflicts with a
"better" engineering choice, the constraint still wins: a slightly worse
S-parameter with a buildable shield beats a better one nobody can assemble.
**Package choice is the deliberate exception**, and now runs the other way:
if the best part is hard to solder, it goes to the fab house.

## Hardware facts worth not re-deriving

- **13.8 V, not 50 V.** Every mainstream 100 W HF rig (FT-891, IC-7300,
  KXPA100) runs on 13.8 V at roughly 20–23 A. A 50 V LDMOS design would need a
  200 W boost converter inside a receiver enclosure — the wrong trade.
- **~100 W dissipated** at ~50% drain efficiency. Needs a real heatsink, forced
  air, and duty-cycle derating on FT8 and similar, exactly as commercial rigs do.
- **The codec lives on the analog side of the isolation barrier.** Only digital
  I²S crosses to the compute board. Getting this backwards means the receiver
  hears the SoC — this is the single biggest EMC risk in the project.
