# The Kestrel Work Order

*The authoritative sequence of work for the whole project — what gets done in what order, which gates come before which work, and why. Written 2026-08-31 under the owner's Rule #1: never redo work already completed. Supersedes the phase plan in `kestrel-strategy.md` Chapter 4 Part 3.*

## In a nutshell

**What we do first: execute the Phase 0 jitter gate on the real CM5 hardware that is now sitting on the bench.** It is the project's own stated go/no-go test — *"p99.9 block time < 5 ms over 24 h, or the architecture goes back to the drawing board before any board exists"* — it has never been run, the hardware to run it arrived weeks ago, and it can still invalidate every board design in the project. Nothing else is allowed to be more urgent than a gate that can void nine boards' worth of work.

**What we do second: freeze every board-to-board interface as a written contract** — signal lists, connector pinouts, power budgets — *before* any schematic is drawn. Contracts are cheap to change; schematics are not.

**What we deliberately do NOT do next: redraw boards 5 and 8.** They are the hub boards. Seven of their board-to-board connections are still undrawn, and every one of those seven is blocked on a board that has not been designed yet. Drawing them now would repeat exactly the mistake that cost the project two schematics and two layouts.

## Why this plan replaces the old one

The phase plan in `kestrel-strategy.md` Chapter 4 Part 3 was written at project founding (2026-08-16) and is stale in four specific ways:

1. **It predates the CM5 IO Board pivot** (2026-08-29, decision-audit item 25). Board 5 is no longer a CM5 carrier; it is a GPIO/DSI interconnect board. The old plan's board 5 assumptions are void.
2. **It predates the board 5 / board 8 restart.** Both boards' schematics and layouts were discarded. The old plan assumed a forward march that no longer describes reality.
3. **It predates the twelve features committed 2026-08-31** (R11-R13, T17-T18, A8, D17-D18, N9, U14, P17, W18) plus the reaffirmed second receiver (R7). Several of these have real hardware consequences that land on boards not yet drawn.
4. **Its hardware line is sequenced backwards for design.** It says *"Boards 5+8 first"* — correct for **bring-up** (you power and boot before anything else works), but wrong for **design**, for the reason the next section gives. The old plan never distinguished the two.

What survives unchanged: the **software** track's internal logic (contracts → simulated radio → DSP kernels against golden vectors → RP2350 firmware → CI). That sequence is still right, and its Phase 0-6 names are kept below inside Stage E so existing build-log references stay meaningful.

## The three sequencing rules

1. **Gates before the work they gate.** Anything that can invalidate a whole branch runs before that branch is built.
2. **Contracts before schematics.** Every interface is frozen in writing before the things that meet at it are built. The project already applies this to software — Chapter 4 calls the contract *"the consolidation mechanism"* and names its absence as why the T41 forks diverged. This plan applies the identical discipline to hardware.
3. **Spokes before hubs.** A board that many others connect *through* inherits requirements from all of them. It gets designed last, against frozen contracts.

## The dependency picture — why boards 5 and 8 come late

This is the central finding, and it is checkable against the real gap list rather than asserted:

| Undrawn connection | Board | Blocked on | Gap |
|---|---|---|---|
| Interface A — sample transport to board 4 | 5 | Board 4's converter/codec/clock signal list | G1 |
| T/R sequencing, PA bias, protection telemetry | 5 | Boards 1 and 2's control needs | G5 |
| Front-panel harness (interrupt line, +5V) | 5 | Board 7's real expander/encoder count | G6 |
| `+9V_ANA` output | 8 | Boards 3/4 — and board 4 has never confirmed 9 V is the right value | G7, B8-J |
| `+5V_DISP` output | 8 | Board 6, which is entirely undesigned | G7, G15 |
| `+5V_PANEL` output | 8 | Board 7's real LED/logic current draw | G7 |
| `+13V8_RELAY` output | 8 | Board 9, which is entirely undesigned | G7, G16 |

**Seven undrawn board-to-board connections. Every single one blocked on a board that does not yet exist as a design.** Boards 5 and 8 are where the whole radio's requirements converge — which is exactly why they cannot be the first thing drawn. The IO Board pivot was the *proximate* cause of the restart; this inversion is the *structural* one, and it would have forced rework even without the pivot.

## Stage A — Execute the Phase 0 gate (start here; unblocked)

**Status: never executed.** The spike kit was ordered 2026-08-17 with the note *"Once the kit arrives... start Phase 0."* It arrived; board design proceeded instead. `software/` and `firmware/` contain nothing but README files.

**The gate:** p99.9 block time < 5 ms over 24 h under `SCHED_FIFO` + `isolcpus` + `mlockall`. Fail → the architecture changes before any board is committed.

**Why it is first:** it is the only remaining test that can invalidate the entire hardware program. Every board in this project assumes Linux on the CM5 can hold a 10.67 ms block deadline. That assumption has never been measured on real silicon.

**A second, equally real output:** Interface B's numbers — SPI at 62.5 MHz, 2048-sample blocks, UART at 921,600 — are still marked **PROPOSED** (decision-audit item 12), explicitly pending Phase 0/1 measurement. Those numbers set board 5's SPI routing and signal-integrity constraints. Measuring them here is not a detour from board 5; it is an **input** to board 5.

**Scope discipline:** the *gate question* ("does Linux hold the deadline") needs far less than the full receive-chain port. A representative synthetic load with the DSP's real block shape and memory access pattern answers it. The full golden-vector comparison belongs to Stage E, not here. Do not let the small gate grow into the large port.

**Bonus available now that was not available in August:** the real CM5 and its IO Board are in hand, so this can run on the actual target rather than the Pi 5 proxy.

## Stage B — Freeze the system contracts (documents only; no schematics)

Everything here is a written artifact. Nothing here is a schematic. This stage exists so that Stage D never has to be redone.

- **B1 — The whole-radio interconnect map.** Every board-to-board connection: signal list, direction, connector type, pin count, pinout, cable spec. Closes G1, G5, G6, G7 and decision-log items B8-A, B8-B, B8-L. This single document is what unblocks both hub boards. **Added 2026-09-06:** it must also carry the transmit-sample path for predistortion (feature T19), specified below.

  **B1a — the T19 transmit-sample path, as a contract.** Decision-audit **item 28** places this tap on **Kestrel-drawn copper — the board 2 annex** (the PIN-diode T/R network and its local reverse-bias supply, placed "board 2, locally" by Q7 on 2026-08-27), and **never** as a modification to a K9HZ board, whose coupler rectifies its samples on-board and cannot yield an RF sample without cutting into a board that can't be respun. That choice is what lets this contract be written **now**, with no board in the mail:

  | Item | Specification |
  |---|---|
  | Signal | `TX_SAMPLE` — board 2 annex → board 4, coaxial, single-ended 50 Ω |
  | Tap point | The antenna node, **downstream of the LPF bank** — a post-harmonic-filter sample, so the ADC never sees transmit harmonics |
  | Coupling | −40 dB nominal class. **Directional preferred, not required**: predistortion wants the forward wave, and a plain resistive tap works when SWR is bounded — directional keeps the observation clean under mismatch and is cheap enough to simply do |
  | Survival | Withstands **100 W continuous key-down indefinitely**, and withstands a **full reflection** (dead short or open). SWR faults are precisely when this must not fail |
  | Fail-safe | A **fixed pad plus a limiter**, sized so that no single failure — open tap line, ATU arc, connector fault — can present more than board 4's absolute maximum. Not optional, not a layout detail |
  | Duty | **Transmit-only.** The path is idle on receive, which is what lets T19 share the second-RX front end through a board-4-local RF mux at no Interface A cost (see finding 1) |
  | Deferred | **Exact attenuation.** First-pass arithmetic — 100 W is +50 dBm, the AD9445's 2 V p-p differential full scale is roughly +10 dBm equivalent, so ~46–50 dB total — is **unverified against the AD9445 datasheet's real input-drive requirement** and is deliberately *not* frozen here. It resolves at the board 4 detail pass with the rest of the front-end drive design |

  **Check at the board 2 detail pass:** `fcc-compliance-test-plan.md` item **E4** already calls for an “RF power tap / directional coupler, −40 dB nominal, 100 W rated, 1.8–54 MHz — buy or build.” Same part class. Ask whether one tap serves both, though they most likely stay independent for the same reason an instrument is not calibrated against itself.
- **B2 — RP2350 pin allocation, in one deliberate pass, with all twelve new features included.** See the pin-budget warning below — this may not fit, and finding that out here costs a document revision, while finding it out in Stage D costs a schematic.
- **B3 — Interface A's final channel list.** Resolves G1 and the three-way `SD_RX2` contention (R7/R12/T19) below. Constrains both board 4 and board 5. **Unblocked 2026-08-31:** this contract's shape depended on which receive front end board 4 carries — a Tayloe feeding a PCM1804 sends I²S from a codec, while a direct-sampling ADC plus FPGA sends DDC output, and those are not the same contract. **Decision-audit item 27 settles it: board 4 is direct-sampling from the start.** Interface A is now specified against that, and against nothing else. **Fully unblocked later the same day:** the matching transmit question — whether transmit stays a PCM1794 fed by I²S or becomes direct up-conversion into the same FPGA — is also settled (item 27: **full DDC/DUC**). Interface A therefore carries **baseband I/Q in both directions to and from the FPGA**, not I²S to and from converters. Both halves of the contract are now determined and B3 can be written.
- **B4 — Real power budget per board.** What each board actually draws, at what voltage, so board 8's rails and output connectors can be specified. Closes B8-J (board 4's 9 V) and B8-H (who owns the analog LDOs).
- **B5 — Determinism-boundary assignment for each of the twelve new features.** Which side owns it: RP2350, CM5, or an I²C expander. Already sketched in `kestrel-worldclass-feature-roadmap.md` §5 and `phoenix-extensibility-analysis.md` §4 — ratify it here.
- **B6 — The board-local decision-log items that depend on none of the above** can be closed in parallel: B5-2 (the PD 5 V vs 13.8 V question — this one is a real electrical-correctness issue and should be early), B5-3, B5-5, B5-8, B5-9.1, B5-9.6, B8-C, B8-D, B8-E, B8-N, B8-O.

## Stage C — Spoke board specifications

To **interface-contract depth**, not full schematic depth. The goal is to know what each board presents to the rest of the radio, not to finish it.

Ordered by how much they block the hubs:

1. **Board 4** — the biggest and the most blocking. **Include the on-board shield fence in this pass** (Strategy Chapter 7, question E8, added 2026-12-28): it sets where the FPGA can sit and how tall the board is. **Its receiver architecture is now decided: direct sampling, built once** (decision-audit item 27) — the Tayloe receive front end is skipped rather than built and replaced. The exciter, codec, clock chain, and isolators carry over unchanged. Still to settle at this pass: ADC device selection (AD9445 vs AD9446/ADS5500), the FPGA device — the ECP5-25F may be undersized for a port of TAPR's OpenHPSDR gateware, whose Hermes target is ~40,000 Altera logic elements — the DDC gateware porting effort itself, the receive power budget against field endurance, a preselector stage (which buys more dynamic range than bit depth does), plus the second receiver (R7) and the noise-cancelling reference input (R12). Feeds Interface A.
2. **Board 1** — PA. Design draft exists; needs the bias DAC (T3, no part named), temperature/current sensing, and its control connector defined (G18).
3. **Board 2** — bought carrier, but its Kestrel additions are real unbuilt design work: the PIN-diode T/R network, its reverse-bias supply, and the control interface the RP2350 reaches it through (G19). Gates A8 (swept analyzer) and G5.
4. **Board 7** — three pieces already sourced; needs the harness contract, the interrupt line, and the U14 mute-key addition (G6, B8-L).
5. **Board 6** — needs a real panel MPN before anything else can be specified (G15). This is also a **purchase** and it gates the enclosure's front-panel dimensions.
6. **Board 9** — either specify the ATU or formally defer it with a written placeholder contract for its rail and control lines, so board 8 can be finished either way (G16).

## Stage D — Hub board design: boards 5 and 8

Only now, and only against Stage B's frozen contracts. Per board: schematic capture → ERC clean → netlist verified against the contract → **reference-design comparison** → **SPICE on the board's listed analog subcircuits** → **owner's source spot-check** → placement → routing → **noise checks on the copper** (Verification, below) → `verify_board.py` reports **ALL CLEAR** (the standing pre-fab gate) → design review against `schematic-review-checklist.md` → **human expert review** (required for board 8) → **predicted-values bring-up sheet written**. The same pipeline applies to every spoke board when it reaches schematic depth. See **Verification** below.

Board 8 may run slightly ahead of board 5 once B4's power budget is frozen, since its dependencies are narrower.

## Stage E — Software (runs in parallel from Stage B onward)

The old Phase 1-4 sequence, unchanged in logic, with the twelve new features folded in per `phoenix-extensibility-analysis.md`'s categories:

- **Phase 1 — contracts.** `core/` and `hal/` abstract interfaces. **Co-developed with Stage B** so the software contracts and hardware connectors describe the same thing — the old plan's own requirement, now enforced by ordering.
- **Phase 2 — the simulated radio.** Desktop-first, so UI and DSP development never waits on boards.
- **Phase 3 — DSP kernels against Phoenix's golden vectors.** New DSP-chain features (D17, R12's canceller) enter here under decision-audit item 26's fork-vs-improvement test.
- **Phase 4 — RP2350 firmware.** Includes W18 (fault black box) and T17's amp-control protocol.
- Multi-slice reception (R11/R13) is **explicitly deferred** — it needs the state-ownership refactor identified in `phoenix-extensibility-analysis.md` §2.7 and is gated on Rev B hardware regardless. Do not design Rev A around it; do not foreclose it either.

## Stage F — Purchase, fab, assembly

Irreversible commitments, last in their chains. Board fab orders only after Stage D's ALL CLEAR **and** every applicable layer of the verification stack below is clean. Enclosure order only after board dimensions and the board 6 panel choice are final (the "boards before case" sequencing decided 2026-08-30 (f)).

## Stage G — Bring-up and CI

The old Phase 5-6. Here the old plan's *"boards 5+8 first"* is correct and stands: power and compute come up before anything else can be tested. Then board 4 receive-only, then 3/7/6 to make a usable receiver, then 2, then 1. CI (old Phase 6) starts as early as Stage E, not at the end.

## Verification — what checks each board, and when

*Added 2026-09-13.* Stages C and D say *what* gets designed. This section says
**how each board is proven correct before money is spent on it**. No single
tool does that. Each one below catches a different class of error, and each is
blind to the others' — so a board is not ready for Stage F until it has passed
**every layer that applies to it**.

### The principle: the design must pass checks that are not the designer

*Added the same day, after the owner asked: "Since I'm not an electrical
engineer how can I trust that your designs are correct?"*

**The honest answer is that the owner should not have to.** Kestrel's board
designs are drafted by an AI assistant, and that assistant has a documented
error record on this very project: GPIO function lists transcribed into the
wrong rows, schematic wires placed near pins but not on them (2026-08-30), an
ECP5 part wrongly called BGA-only, a commit message reused from a different
commit. **Every one was caught by checking against a source — never by trusting
the author.** The stack below applies that discipline to hardware: each layer
is chosen so that its judgment is **independent of the designer**, and the
layers the owner can perform directly are marked as such.

### The verification stack, in order

| # | Layer | Who / what does it | Catches | Blind to |
|---|---|---|---|---|
| 1 | **Interface contract** | Stage B documents | A board presenting the wrong signals, pinout, or power to its neighbors | Anything inside the board |
| 2 | **Schematic rules (ERC)** | KiCad Electrical Rules Check — rules written by KiCad's developers, not the designer | Unconnected pins, output driving output, missing power flags | **Wires drawn near a pin but not on it** — the 2026-08-30 incident. ERC passing is not proof |
| 3 | **Independent read-back** | Netlist exported and compared against the contract and the real symbol and datasheet data | Connections that silently do not exist; wrong pin numbers | Wrong component *values* |
| 4 | **Reference-design comparison** | Side-by-side against the manufacturer's evaluation-board schematic (e.g. TI's TPS54560B EVM, ADI's AD9445 evaluation board, openHPSDR Hermes for board 4) | Departures from a circuit the part's own maker has built and tested | Circuits with no reference design |
| 5 | **Circuit simulation (SPICE)** | ngspice via KiCad, using **manufacturer** models | Wrong values; filters that miss their band; bias points; fault survival | Wiring errors; digital logic; the copper |
| 6 | **Source spot-check** | **The owner** — no EE background needed | A designer whose citations don't hold up | Errors in things that were never cited |
| 7 | **Layout rules (DRC)** | KiCad Design Rules Check, then `hardware/kicad/verify_board.py` → **ALL CLEAR** | Clearance, track width, unrouted nets, fab-rule violations | Whether the circuit works. **Note:** `verify_board.py` was written by the same assistant that draws the boards, so it can share the designer's blind spots — it supplements KiCad's own DRC, never replaces it |
| 8 | **Human expert review** | An experienced person who is **not** the designer — see below. **Required** for the high-stakes boards | Errors of *judgment*, which no tool models | — |
| 9 | **Subcircuit test boards** | Small, cheap 2-layer boards carrying one risky circuit, tested on the bench | A risky circuit failing before it is committed to a full board | Interactions with the rest of the board |
| 10 | **Predicted-versus-measured bring-up** | **The owner**, with a multimeter, scope, and tinySA-class analyzer (the bench cap in CLAUDE.md) | Everything the models and reviewers got wrong | — it is the final word |

**Order:** layers 2–6 after schematic capture and before layout; layer 7 after
layout; layer 8 before Stage F for the boards that require it; layer 9 for the
circuits listed below, as soon as their schematics exist; layer 10 at Stage G.
**Nothing reaches Stage F until every applicable layer from 2 to 9 is clean.**

### Noise checks on the copper (added 2026-12-30)

Layer 7 checks spacing and connections. **It does not check noise**, so a
board can report ALL CLEAR and still carry its digital noise into the
receiver. A community builder (Oliver, KI3P, on a T41 board, December 2026)
compared a machine-routed layout with a hand layout in simulation: both were
taken through the rule checks, and the machine-routed one coupled far more
digital noise into the receiver inputs. That result is simulated, not
measured, and this project has not reproduced it.

**Board 4 (required before Stage F):**

- The receive input area (preselector interface, ADC driver, ADC inputs,
  sample clock) and the digital lines near it are **placed and routed by a
  person** in KiCad's interactive router, not by a script or an autorouter.
- An **electromagnetic simulation** of the layout estimates how much each
  digital source reaches the receive input. openEMS (free) is the candidate
  tool; it has not been used on this project yet. The pass figure is not set:
  choose it at the board 4 detail pass and write it here.
- The bench birdie survey (Strategy Chapter 7) still has the last word.

**Boards 5 and 8 (required before Stage F):**

- A **noise review** of the finished copper, by something or someone other
  than the tool that routed it: the current loop and switching node of every
  switching regulator, unbroken return paths under fast digital lines, the
  distance from noisy lines to sensitive ones and to anything leaving the
  board, and where the damping resistors sit.
- Findings go in `docs/internal/audit/FINDINGS.md`. Only what the review
  flags is rerouted (Rule #1).

### Layer 4 — reference-design comparison

The most useful check available to someone who is not an electrical engineer,
because it needs **no understanding of the circuit — only the ability to compare
two drawings.** For every non-trivial part with a manufacturer evaluation board
or application-note schematic, place the two side by side. **Every difference
between Kestrel's circuit and the reference must carry a written reason** in the
board's design notes. A difference with no reason is a finding, whether or not
it turns out to be wrong.

### Layer 6 — source spot-check, done by the owner

Every value in a Kestrel design is supposed to cite its source: a datasheet page,
a vendor schematic, a document. Before each board leaves schematic stage, the
owner picks **several cited values at random**, opens the source, and confirms
it says what the design claims. This is sampling, the way an auditor works: if
the samples hold, confidence in the rest is earned; **if any one fails, the
whole board's citations get re-checked** before anything else proceeds.

### Layer 8 — human expert review

Tools catch errors of rule and value. **Errors of judgment need an experienced
person.** Kestrel has unusually good access to them, and because the design is
shared openly anyway, asking costs nothing:

- **The T41 community on groups.io** — K9HZ designs this exact class of board;
  KF5N and KI3P know the RF chain in depth. Posting schematics for review is
  normal practice there.
- **openHPSDR / TAPR contributors** — for board 4's direct-sampling ADC, clocking,
  and FPGA work.
- **A local club Elmer** with PA-building experience — for board 1.
- **A paid schematic review** by a freelance hardware engineer, for a flat fee —
  worth it wherever a mistake is dangerous rather than merely expensive.

**Required — not optional — for these, in priority order:**

| Board / circuit | Why review is mandatory |
|---|---|
| **Board 8 — power and protection** | Mistakes here start fires and destroy everything downstream |
| **Board 1 — PA** | 100 W, thermal limits, and **no trustworthy simulation model** — review substitutes for the missing SPICE layer |
| **T19's pad and limiter (board 2 annex → board 4)** | A failure destroys the receiver |
| **Board 4 — ADC, clocking, FPGA** | The most specialized design in the radio |

Record who reviewed what, when, against which schematic revision, and what they
found. A review of an older revision does not cover a newer one.

**A second AI review is a supplement, not a substitute.** A fresh session with
no memory of the design reasoning can review a schematic adversarially and will
catch some errors. But AI reviewers tend to share failure modes with an AI
designer, so it never satisfies the human-review requirement above.

### Layer 9 — subcircuit test boards

Before a risky circuit is committed to a full board, build it alone on a small
2-layer test board (a few dollars at a hobbyist fab) and test it at the bench —
dummy load first, low power, then full power. First candidates:

- **T19's pad and limiter** — verify the ADC-side level at 100 W and under full
  reflection, with a sacrificial load in place of the ADC.
- **Board 8's SCR crowbar** — verify the trip voltage and speed on a
  current-limited supply before it guards anything real.
- **The PIN-diode T/R bias network** — the K9HZ PIN-diode T/R switch board
  already on the order is a ready-made reference to measure against.

One surprise found on a test board pays for many test boards.

### Layer 10 — predicted-values bring-up sheet

**Every board ships with a bring-up sheet written before it is ever powered.**
For each test point: the expected reading, its tolerance, the conditions, and
what to do if it is out of range. Example: *"TP3, 5 V rail, board 5 powered from
bench supply at 13.8 V, current limit 0.5 A: expect 5.00 V ± 2%. If above 5.2 V
or below 4.8 V, power off and stop."* The owner measures; the sheet decides.
This needs a meter, not an engineering background.

It has two consequences upstream:

- **Boards must be designed with test points** at every rail and every critical
  node, so the sheet has somewhere to measure. That is a schematic requirement,
  not a bring-up afterthought.
- **Power-up is always staged and protected:** current-limited bench supply, low
  initial limit, dummy load on any RF output, one section at a time. A design
  error should trip a limit, not destroy a part.

### What SPICE is for — and what it is not

**SPICE** (Simulation Program with Integrated Circuit Emphasis) solves a
circuit's equations from part models. It answers *behavior* questions: the DC
voltage on each node, a filter's frequency response (AC sweep), what happens
over time when a relay opens or 100 W appears (transient), and added noise.

It is **not** a correctness check, for four reasons worth keeping in front of
every design review:

1. **It simulates what was drawn.** A missing wire produces a confident answer
   for the wrong circuit. Wiring errors belong to layers 2 and 3.
2. **It cannot run the digital side.** The CM5, the RP2350, the ECP5 FPGA, and
   the I²C behavior of the MCP23017s have no useful SPICE models.
3. **It ignores the copper.** Trace inductance, coupling, ground bounce, and
   radiated noise are invisible to a schematic simulation — and for RF and fast
   digital paths, that is often where the real problems live.
4. **It is only as good as its models.** Ideal inductors have no core loss, so a
   simulated toroid filter looks better than a wound one. RF power transistors
   (the RD70HVF1C) often have no usable model at all. Where the model is weak,
   say so in the result and let the bench decide.

**Rule for this project: simulate subcircuits, not whole boards.** Pick the
analog section where a wrong value is expensive and the models are trustworthy,
simulate that, and record the result.

### The circuits that get simulated

| Board | Circuit | Analysis | Pass condition |
|---|---|---|---|
| **4** (tap from board 2 annex) | **T19's pad and limiter** | Transient: 100 W forward, and full reflection (open and short) | Never exceeds the AD9445's absolute maximum input. **Highest priority** — a failure here destroys the receiver |
| **2 / 3** | LPF and BPF filter sections | AC sweep | Passband and harmonic rejection meet `fcc-compliance-test-plan.md` T3/T4; cross-checked later against bench sweeps and published NanoVNA data |
| **8** | SCR crowbar (2N6504 + BZX85C15) | Transient over-voltage ramp | Fires near 16 V, fast enough to protect downstream parts |
| **8** | LM5050-1 + IRLB3034 reverse-polarity stage | DC and transient, including reversed input | Blocks reverse current; acceptable drop at 23 A |
| **5** | 2× TPS54560B 5 V bucks | Startup transient; loop stability using TI's model | Clean start, no overshoot past the CM5's limits, adequate phase margin |
| **2** (annex) | PIN-diode bias and local reverse-bias supply | DC and transient at 100 W | Diodes stay reverse-biased (off) under full transmit swing |
| **4** | ADC driver and anti-alias filter | AC sweep and noise | Response and noise floor consistent with the ~105 dB RMDR target |
| **1** | PA bias network | DC operating point across temperature | Bias stays in range. **RF performance itself is not simulated** — no trustworthy device model; the bench decides |

This list grows as Stage C adds circuits. Any analog subcircuit whose failure
would damage hardware or break compliance belongs on it.

### Outside SPICE's reach — what checks those instead

| Area | Verification |
|---|---|
| FPGA gateware (DDC/DUC) | HDL (Hardware Description Language) simulation — Verilator or GHDL — against test vectors, before any board 4 exists |
| RP2350 firmware | Phase 4 loopback fixtures on the two Pico 2 modules in hand |
| C++ application and DSP | Phoenix's ported GoogleTest suite, golden I/Q vectors, `hal_sim`, sanitizers in CI (Stage E) |
| CM5 real-time timing | **Stage A's jitter gate** |
| RF and fast-digital layout | Layout rules and ground/return-path discipline at layer 5; **the noise checks on the copper** (above): electromagnetic simulation required for board 4, noise review for boards 5 and 8 |
| EMC | The existing EMC verification protocol at bring-up (tinySA-class analyzer, near-field probes) |

### Tooling, as verified 2026-09-13

- **KiCad 10.0 is installed** on the design machine, with ngspice bundled as
  `ngspice.dll`. The simulator is usable interactively inside the schematic
  editor today.
- **`kicad-cli` exports SPICE netlists directly** (`sch export netlist
  --format spice`), so a simulation can run from the *real drawn schematic*
  rather than a hand re-entered copy. That matters: re-entering a circuit
  for simulation is itself a transcription-error risk, the same failure class
  the never-guess rule exists for.
- **No standalone ngspice executable is installed** — only the library. For
  scripted batch runs whose results are checked numerically rather than by
  eye, install the ngspice console build (or drive the library from Python)
  **when the first simulation is actually due**, not before.
- **Part models:** prefer the manufacturer's own model (TI and Analog Devices
  publish many). Record where every model came from in the result. A result
  from a guessed or generic model is labeled as such.

### Where results live

Each simulation is recorded next to the board it verifies: the netlist or
schematic revision it ran against, the model sources, the analysis settings,
the numeric pass/fail against the table above, and a plot. A result that
cannot be traced to a specific schematic revision does not count — once the
schematic changes, the simulation is re-run.

## Newly discovered, and why Stage B exists

Three findings from this analysis that were not visible before, each of which would have caused rework if board 5 had been redrawn first:

**1. Three features now claim the same single reserved conductor.** The second receiver (R7) reserves Interface A's `SD_RX2` channel. The adaptive noise-cancelling reference input (R12) was logged as *"reuses the already-reserved second-receiver interface (`SD_RX2`, feature R7)."* Transmit predistortion (T19, added 2026-09-06) makes it three: it digitizes the PA sample through that same second RX front end. All three are committed. **One reserved conductor cannot serve multiple simultaneous independent inputs.** Either Interface A gains a channel (affecting board 4 *and* board 5 *and* the 22-pin FFC's pin budget), or the contending features are declared mutually exclusive at runtime.

The third claimant is the *easy* one, and it is worth saying why before B3 runs: **T19 only samples during transmit, when diversity receive (R7) and the noise antenna (R12) are both idle.** It time-shares naturally, through a board-4-local RF input mux, and costs no extra Interface A channel. R7 versus R12 is the real conflict — both want to be listening at the same moment. B3 should resolve them on that basis rather than treating all three alike. Decided in B3, before either board is drawn.

**2. The RP2350 pin budget may now overflow.** The earlier analysis found roughly 16-20 pins needed against 17 genuinely free — already tight. T17 (digital amp control) adds a UART pair, and W18 (fault black box) may add up to four more if it uses an external SPI flash rather than internal storage. That plausibly pushes demand past what the Pico 2 exposes. The fallbacks all have real consequences — an I²C expander on the RP2350 side, moving functions to the CM5, a second Pico, or a bare RP2350B — and every one of them changes board 5's schematic. **Corrected 2026-09-06:** this paragraph previously dismissed the RP2350B as *"QFN-only (which fails the hand-solder rule)"*. **That rule was reversed on 2026-08-31** — fine-pitch work now goes to fab PCBA — so the RP2350B is a live candidate on merit, and a strong one here: **QFN-80 exposes 48 GPIO against the Pico 2's 26**, which is precisely the pressure this finding describes. It is not an automatic win (the Pico 2 is $5, socketed, replaceable, and brings its own crystal, flash, power and USB; a bare chip means designing all of that plus the E9 erratum) — decision-audit **item 4** is reopened on exactly this point. **Resolve in B2.** **RESOLVED 2026-09-15 — the owner decided item 4: board 5 carries a bare RP2350B, fab-placed, for its 48 GPIO.** This finding therefore changes character: B2 no longer asks *whether the pins fit*, it allocates 48 GPIO deliberately, and it gains three board 5 design tasks the Pico 2 used to cover — flash (or the **RP2354B** with 2 MB stacked in the package, a B2 sub-choice), the crystal and core-supply parts, and USB boot plus a debug connection, all from Raspberry Pi's hardware design guide.

**3. The Phase 0 gate was queued and then passed over.** Not a technical failure, a process one: the plan said "start Phase 0 when the kit arrives," the kit arrived, and hardware design continued instead. Stage A exists to close that.

## What this plan deliberately does not change

- The determinism boundary, the buildability rules, the 13.8 V decision, and every other entry in `decision-audit.md` — untouched.
- The software track's internal sequence — still right, still Phase 0-6, now nested inside Stage E.
- The bring-up order in Stage G — the old plan's "boards 5+8 first" was always correct *for bring-up*; this plan only separates that from design order.
- The bought-board strategy — the K9HZ boards on order arrive on their own schedule and gate nothing in Stages A-C. **This was briefly untrue and is true again.** Feature T19 (transmit predistortion) initially pointed its tap at the coupler on K9HZ's bought LPF module, which would have made B1 wait on hardware in the mail. **Decision-audit item 28 (2026-09-06) resolves it by construction**: the tap is Kestrel-drawn copper on the board 2 annex, so B1a can be written today and the K9HZ coupler's topology is an optional optimization to look at when the boards land.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.6 | 2026-12-30 | Noise checks on the copper added to Verification and Stage D: hand layout and electromagnetic simulation required for board 4, noise review required for boards 5 and 8. |
| 0.5 | 2026-09-15 | Finding 2 resolved by the owner's decision on decision-audit item 4: bare RP2350B, fab-placed, 48 GPIO. B2 now allocates against 48 pins and picks up flash (or RP2354B), crystal, core supply, USB boot, and debug as board 5 design tasks. |
| 0.4 | 2026-09-13 | **Verification section added.** A seven-layer stack (contract → ERC → independent read-back → SPICE → DRC/`verify_board.py` → design review → bench), each layer's blind spot stated. Eight analog subcircuits named for simulation with pass conditions, T19's pad/limiter first. What SPICE cannot check, and what checks it instead. Tooling verified on the design machine: KiCad 10.0 with bundled ngspice; `kicad-cli` exports SPICE netlists from the real schematic; no standalone ngspice binary yet. Stage D's pipeline gains the SPICE step; Stage F's gate references the stack. **Expanded the same day** after the owner asked how a non-engineer can trust AI-drafted board designs: the stack grows to ten layers built on the principle that **the design must pass checks that are not the designer**. Added reference-design comparison, an owner-performed source spot-check, mandatory human expert review for board 8, board 1, T19's pad/limiter, and board 4, subcircuit test boards for the riskiest circuits, and a predicted-values bring-up sheet (with test points as a schematic requirement). Notes that `verify_board.py` shares its author's blind spots, and that a second AI review supplements but never satisfies human review. |
| 0.1 | 2026-08-31 | First edition. Written under the owner's Rule #1 after the board 5/8 restart. Establishes the three sequencing rules, documents the hub/spoke inversion with the seven blocked connections, and supersedes `kestrel-strategy.md` Ch. 4 Part 3's phase plan for whole-project ordering. |
| 0.3 | 2026-09-06 | **B1a written**: the T19 transmit-sample path is now a full contract (signal, tap point, coupling, survival, fail-safe, duty, and the one number deliberately deferred), on the strength of decision-audit **item 28** placing the tap on Kestrel-drawn copper rather than on a bought K9HZ board. "Bought boards gate nothing in Stages A-C" restored explicitly. |
| 0.2 | 2026-09-06 | Transmit predistortion (feature T19) folded into Stage B before it could become rework: B1 gains the board 2 coupler-tap → board 4 RF path, and finding 1 becomes a **three-way** `SD_RX2` contention with the note that T19 time-shares naturally (TX-only) while R7 and R12 genuinely conflict. Finding 2's stale *"QFN-only (which fails the hand-solder rule)"* dismissal of the RP2350B corrected — that rule was reversed 2026-08-31, and QFN-80's 48 GPIO now bears directly on the pin budget finding 2 describes. |
