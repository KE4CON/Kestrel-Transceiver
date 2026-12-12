# Kestrel

> **About this repository.** This is Kestrel's public home (since 2026-12-12). It starts from a fresh copy of
> the project with no earlier history, so that other people's design files the project keeps for its own
> build (Raspberry Pi's CM5 IO Board files, K9HZ and T41 Gerbers and parts lists) are not republished — each
> of those folders says where to download the originals. The full development history is preserved privately.

A 100 W, 160 m – 6 m software-defined amateur radio transceiver: **Phoenix
ported to hardware that can carry it**.

Kestrel is a descendant of [Phoenix](https://github.com/KI3P/Phoenix), the
ground-up rewrite of the T41-EP firmware. It keeps Phoenix's architectural
ideas — state-machine-controlled hardware, a hardware abstraction layer built
for testability, and a display that reads global state but never writes it —
and much of Phoenix's actual C++ code, moved onto a Raspberry Pi Compute
Module 5 running Linux, with a microcontroller underneath it owning everything
that must be deterministic.

> **Status: design.** No hardware exists yet and no code has been written.
> The architecture study is complete and is the thing to read first.

## History — how we got here

Kestrel is the third stage of a lineage, not a project that appeared from
nothing, and the people who built the first two stages deserve to be named
before anything else in this document.

**It started with a DSP algorithm, not a radio.** Frank Dziock (DD4WH)
wrote the Teensy Convolution SDR — the convolution-based receiver code
that the whole lineage's DSP chain ultimately traces back to.

**Al Peter (AC8GY) and Jack Purdum (W8TEE) built the T41-EP** — a
self-contained, 20 W, 7-band CW/SSB software-defined transceiver requiring
no PC, laptop, or tablet to operate, built around what they called the
**Experimenter's Platform**: five-to-seven small (100 × 100 mm) PCBs, each
inside the cheapest fabrication tier, each independently swappable. They
wrote a book explaining the theory and operation, published the complete
design — KiCad sources, schematics, Gerbers, and the C/C++ firmware — and,
by the project's own estimate on its website (not independently audited,
but the only number available), **more than 1,000 T41 rigs** had been
built or were being built, with **more than 4,000 copies** of the book
sold. This is the project Kestrel exists to carry forward, and nothing
below would exist without their decision to publish everything.

**A community grew around it, and dozens of people contributed code over
the years** — the T41-EP's own contributor list (as credited in the
Phoenix firmware's source) includes Greg Raven (KF5N), John Melton
(G0ORX), Jerry Kaidor (KF6VB), WMXZ, Michael Wild, David Martin (VK3KQT),
Joerg Uthoff (DB2OO), Harry Brash (GM3RVL), Tom Metty (AJ8X), and others,
alongside Al, Jack, and Frank. **Bill (K9HZ) took on the hardware side
specifically**, producing the V12 board revisions this project still
buys as bare PCBs today, and the boards remain the standard the wider
community builds against.

**That much success created its own problem.** With so many contributors
and no shared hardware abstraction layer, the codebase fragmented —
the T41 project analysis in this repository counts **eight-plus
incompatible software forks**, each solving the same problems slightly
differently, with test coverage and CI concentrated in only some of them.
Separately, the single Teensy 4.1 microcontroller doing everything —
DSP, UI, hardware control, display — was measured at **100% CPU
utilization**, with roughly half that budget spent pushing pixels to the
display controller alone. Every remaining ambition (wider spectrum
bandwidth, better noise reduction, faster display) was blocked on the same
one decision: one microcontroller running everything, with no room left.

**Oliver King (KI3P) answered the fragmentation problem with Phoenix** — a
ground-up rewrite of the T41 firmware, not another fork. Phoenix is
firmware, not hardware: it runs on the same T41 V12 boards K9HZ designs,
but brings engineering discipline the mainline never had — StateSmith
state machines generated from UML diagrams instead of hand-written control
flow, 657 unit tests running on desktop against mocked hardware, a full
hardware abstraction layer, an SDL-based simulator that runs the entire
radio on a PC with no Teensy attached, and a display layer proven separate
from the rest of the system by the fact that it can be disabled with one
commented-out line and the radio keeps working. Phoenix answers *how the
T41 world should have been built*; it does not answer the compute-ceiling
problem, because it still runs on the same Teensy the ceiling was measured
on.

**Kestrel answers the compute ceiling.** It keeps everything Phoenix got
right — the state machines, the hardware abstraction discipline, the DSP
chain, the CAT implementation, the test suite, the read-only display rule
— and moves it onto hardware built to have headroom: a Raspberry Pi
Compute Module 5 running Linux for everything that benefits from real
compute, paired with an RP2350 microcontroller that owns exactly the
handful of things that must never be at the mercy of an operating system's
scheduler. Nothing about *why* the T41 architecture works changes; what
changes is giving it a platform that isn't already full.

## Read this first

📄 **[Architecture Study, Rev B](docs/published/Kestrel-HF-Transceiver-RevB.pdf)**
— 13 pages covering processor selection, the eight-board PCB set, the software
architecture, and the real-time discipline that holds the audio deadline on
Linux. The ten-minute pitch, built around diagrams.

📘 **[The Kestrel Strategy](docs/published/kestrel-strategy.pdf)** — the
complete design record: this history, a full pros-and-cons analysis of the
T41-EP project, the architecture and language reasoning, the reuse strategy
and phased build order, the buildability rule, and every individual design
chapter (the interface contract, EMC and shielding, each new board, the
RP2350 firmware, the state-machine port, and the display) in one place.

## The one-paragraph version

Linux cannot make hard-real-time guarantees — a page fault or the scheduler
will occasionally cost a millisecond. For a 10.67 ms DSP block that is
inaudible. For the gap between key-down and PA-bias-on it is a dead pair of
finals. So Kestrel splits at the determinism boundary: an **RP2350 in plain C**
owns transmit sequencing, the iambic keyer, and the SWR trip; a **CM5 running
C++ on Linux** owns DSP, state machines, UI, CAT control, calibration, and
storage. Samples cross the boundary. Transmit timing never does.

## Target specification

| | |
|---|---|
| Coverage | 160 m – 6 m |
| Modes | SSB, CW |
| Output | 100 W |
| Supply | 13.8 V nominal, ~23 A transmit |
| Front end | Quadrature sampling detector → I/Q (direct sampling in Rev B) |
| I/Q rate | 192 kHz, headroom to 768 kHz |
| Compute | Raspberry Pi CM5 + RP2350 coprocessor |
| Application | C++20 on Linux (`linux-arm64`), Qt/QML UI |
| Real-time core | C on the RP2350 |

## Repository layout

| Path | What lives there |
|---|---|
| `docs/` | Architecture study, and the three core guides once they exist |
| `hardware/` | KiCad projects for the eight boards |
| `firmware/` | RP2350 real-time coprocessor, in C |
| `software/` | The C++ radio application (CMake) |

Each of those has its own README describing what is planned and what is built.

## What Kestrel inherits from Phoenix

Kestrel and Phoenix share a license (GPL-3.0) and, now, a language — so the
inheritance is code, not just design:

- **The state machines** — same `.drawio` diagrams, same StateSmith-generated
  sources.
- **The DSP chain (~4,700 lines)** — Phoenix's test suite already compiles it
  on desktop machines; Kestrel ports it to the CM5, where CMSIS-DSP's NEON
  build keeps the same API.
- **The CAT implementation and its 133 tests**, near-verbatim.
- **The 657-test GoogleTest suite and the golden I/Q vectors**, which make the
  port verifiable stage by stage.
- **The separation discipline**: hardware behind interfaces, display read-only,
  events queued and consumed at one point in the loop.

What is deliberately *not* inherited: the RA8875 drawing code — the display
moves to a GPU-composited Qt/QML UI, which is half the reason Kestrel exists.

## Next step

Before any board is designed, a de-risking spike measures the one genuine
unknown: Linux scheduling jitter on the CM5 under `SCHED_FIFO` with core
isolation. Build Phoenix's receive chain for `linux-arm64` on a Pi 5, feed it
the golden vectors, run 24 hours, plot the block-time histogram. p99.9 under
5 ms means the architecture is sound. See the final section of the
architecture study.

## License

GPL-3.0, inherited from Phoenix and the wider T41-EP project. See [LICENSE](LICENSE).

## Credits

Kestrel exists because of the people below — see "History," above, for how
they connect. Nothing here would exist without the first two names.

- **Al Peter (AC8GY)** and **Jack Purdum (W8TEE)** — designed and built the
  T41-EP, the self-contained transceiver and Experimenter's Platform
  concept this entire lineage descends from, and wrote the book that
  taught the community how it works.
- **Frank Dziock (DD4WH)** — wrote the Teensy Convolution SDR, the DSP
  code the T41-EP's receive chain was originally built on.
- **Bill (K9HZ)** — designs and maintains the V12 hardware, the bare
  boards this project buys and builds against.
- **Oliver King (KI3P)** — wrote Phoenix, the ground-up firmware rewrite
  Kestrel directly descends from.
- **Every other T41-EP contributor**, credited in Phoenix's own
  `Contributors.txt`: Greg Raven (KF5N), John Melton (G0ORX), Jerry Kaidor
  (KF6VB), WMXZ, Michael Wild, David Martin (VK3KQT), Joerg Uthoff
  (DB2OO), Harry Brash (GM3RVL), and Tom Metty (AJ8X).
