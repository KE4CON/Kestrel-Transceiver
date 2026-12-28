# The Kestrel Strategy

*History, analysis, and the complete design record for a 100 W, 160 m–6 m
software-defined amateur radio transceiver — how the T41-EP became
Phoenix, why Phoenix's compute ceiling motivated Kestrel, and every
architectural and hardware decision that follows from it. Consolidates
eleven previously separate design documents into one flowing record.
August 2026.*

## How to read this document

This document tells one continuous story, in the order it actually
happened: **Chapter 1** is the history — who built what, and why the next
stage became necessary each time. **Chapter 2** is a full pros-and-cons
analysis of the T41-EP project as it stands today. **Chapter 3** is the
core architectural reasoning — the determinism boundary and the language
decision — that everything else in this document implements. **Chapter
4** is the reuse strategy and the phased build order. **Chapter 5** is a
standing constraint (buildability by a hobbyist, not a factory) that
governs every chapter after it. **Chapters 6 through 13** are the
individual design documents — the interface contract, electromagnetic
compatibility (EMC) and shielding, each new board, the RP2350 firmware,
the state-machine port, and the display — in the order a builder would
actually encounter them.

**A note on acronyms:** every acronym and initialism in this document is
spelled out in full the first time it appears, then used abbreviated
after that — for example, electromagnetic compatibility (EMC), just
above. This holds across the whole document, not per chapter, since it
now reads as one continuous book rather than eleven separate files.

Each chapter keeps its own "In a nutshell" summary and its own "Open
questions" table, exactly as it did as a standalone document — those are
preserved because a reader jumping straight to Chapter 9 for the power
supervisor design still needs that chapter's own orientation and open
items without reading the rest of the book first. What's been removed is
the duplication: thirteen separate revision-history tables became one
(Chapter 14), and facts that were previously restated in three or four
places — the determinism boundary, the 13.8 V supply rationale, the
buildability rule — are now stated fully once, in the chapter where they
belong, and referenced by chapter number everywhere else.

**This document does not replace the [Architecture Study, Rev B](../../published/Kestrel-HF-Transceiver-RevB.pdf).**
The Architecture Study is the concise visual overview — thirteen pages,
built around hand-drawn diagrams of the board partitioning, the sample
path, and the processor comparison — and remains the thing to hand
someone who wants the pitch in ten minutes. This document is the
complete record for someone building the radio, reviewing a design
decision, or picking the project back up after a gap. They cross-reference
each other throughout rather than duplicate each other.

## Chapter 1 — History: Where Kestrel Comes From

*Kestrel is the third stage of a lineage, not a project that appeared from nothing. This chapter names everyone whose work it stands on before anything technical is discussed.*

### In a nutshell

A digital signal processing (DSP) algorithm (Frank Dziock's Teensy
Convolution software-defined radio (SDR)) became a radio (Al Peter and
Jack Purdum's T41-EP), the radio grew a large open-source community that
eventually fractured across incompatible forks, one contributor (Oliver
King) answered the fracturing with a ground-up firmware rewrite called
Phoenix, and Kestrel is the next stage: taking everything Phoenix got
right and giving it a compute platform that isn't already full.

### It started with a DSP algorithm, not a radio

Frank Dziock (DD4WH) wrote the Teensy Convolution SDR — the
convolution-based receiver code that the whole lineage's DSP chain
ultimately traces back to. This is worth stating plainly rather than
assuming: none of what follows is a radio project that grew its own
signal processing from scratch. It began as a DSP project that later
became the heart of a complete transceiver.

### Al Peter (AC8GY) and Jack Purdum (W8TEE) built the T41-EP

A self-contained, 20 W, 7-band continuous wave (CW, the on-off keyed mode
Morse code uses) and single-sideband (SSB) software-defined transceiver
requiring no personal computer (PC), laptop, or tablet to operate, built
around what they called the **Experimenter's Platform**: five-to-seven
small (100 × 100 mm) printed circuit boards (PCBs), each inside the
cheapest fabrication tier, each independently swappable. They wrote a book explaining the theory and operation,
published the complete design — KiCad sources, schematics, Gerbers, and
the C/C++ firmware — and, by the project's own estimate on its website
(not an independently audited figure, but the only number available and
not implausible given the project's visible activity), **more than 1,000
T41 rigs** had been built or were being built, with **more than 4,000
copies** of the book sold.

This is the project Kestrel exists to carry forward, and nothing else in
this document would exist without their decision to publish everything.

### A community grew, and dozens of people contributed code over the years

The T41-EP's own contributor list (as credited in the Phoenix firmware's
source) includes Greg Raven (KF5N), John Melton (G0ORX), Jerry Kaidor
(KF6VB), WMXZ, Michael Wild, David Martin (VK3KQT), Joerg Uthoff (DB2OO),
Harry Brash (GM3RVL), Tom Metty (AJ8X), and others, alongside Al, Jack,
and Frank. **Bill (K9HZ) took on the hardware side specifically**,
producing the V12 board revisions this project still buys as bare PCBs
today, and the boards remain the standard the wider community builds
against — Kestrel's own board order (Chapter 4) is built entirely from
K9HZ's catalog.

### That much success created its own problem

With so many contributors and no shared hardware abstraction layer, the
codebase fragmented. Chapter 2 quantifies this in full; the headline
numbers are worth stating here too: **eight-plus incompatible software
forks**, each solving the same problems slightly differently, with test
coverage and continuous integration (CI — automatically building and
testing the code on every change) concentrated in only some of them.
Separately, the single Teensy 4.1 microcontroller doing everything — DSP,
user interface (UI), hardware control, display — was measured at **100%
central processing unit (CPU) utilization**, with roughly half that
budget spent pushing pixels to the display controller alone. Every
remaining ambition (wider spectrum bandwidth, better noise reduction,
faster display) was blocked on the same one decision: one microcontroller
running everything, with no room left.

### Oliver King (KI3P) answered the fragmentation problem with Phoenix

A ground-up rewrite of the T41 firmware, not another fork. Phoenix is
**firmware, not hardware** — worth stating explicitly, since it is easy
to conflate the two when reading quickly: Phoenix runs on the same T41
V12 boards K9HZ designs, but brings engineering discipline the mainline
never had — StateSmith state machines generated from Unified Modeling
Language (UML) diagrams instead of hand-written control flow, 657 unit
tests running on desktop against mocked hardware, a full hardware
abstraction layer, a Simple DirectMedia Layer (SDL)-based simulator that
runs the entire radio on a PC with no Teensy attached, and a display
layer proven separate from the rest of the system by the fact that it can
be disabled with one commented-out line and the radio keeps working.

Phoenix answers *how the T41 world should have been built*. It does not
answer the compute-ceiling problem, because it still runs on the same
Teensy the ceiling was measured on.

### Kestrel answers the compute ceiling

It keeps everything Phoenix got right — the state machines, the hardware
abstraction discipline, the DSP chain, the CAT implementation, the test
suite, the read-only display rule — and moves it onto hardware built to
have headroom: a Raspberry Pi Compute Module 5 running Linux for
everything that benefits from real compute, paired with an RP2350
microcontroller that owns exactly the handful of things that must never
be at the mercy of an operating system's scheduler. Nothing about *why*
the T41 architecture works changes; what changes is giving it a platform
that isn't already full. The rest of this document is that story told in
full: what's wrong with the T41 world as it stands (Chapter 2), the
reasoning behind Kestrel's specific answer to it (Chapter 3), and every
design decision that follows from it (Chapters 4 onward).

## Chapter 2 — The T41-EP Project: An Analysis

*Written as design rationale for Kestrel. Assessment as of August 2026.*

### In a nutshell

The T41-EP is the most successful open amateur SDR construction project of its
generation, and it is running out of architectural room. Its own instrumentation
shows the Teensy at **100% CPU utilization** with half the budget spent pushing
pixels at a display controller. Every serious remaining problem — spectrum
bandwidth, noise reduction quality, display frame rate — is downstream of one
decision made years ago: **one microcontroller does everything**.

The second problem is social rather than technical, and is arguably worse:
**effort is dispersed across eight-plus incompatible software forks** with no
shared hardware abstraction to unify them.

---

### What the T41-EP gets right

**It is genuinely, completely open.** KiCad sources, schematics, Gerbers, full
C/C++ firmware, and a published book explaining the theory. Not "open" as in a
released binary and a block diagram — open as in you can fabricate the boards
and understand every decision. This is rarer than it should be and is the
project's single greatest asset.

**The Experimenter's Platform concept is real.** Five to seven 100 × 100 mm
boards, each inside the cheapest fab tier, each swappable. Someone who wants to
try a different mixer replaces one board and keeps the rest. Very few projects
make experimentation this cheap, and the board split has held up across a
decade of hardware revisions.

**It is standalone.** No PC, no laptop, no tablet. Most open SDR projects are
a Universal Serial Bus (USB) dongle plus somebody else's desktop software. The
T41 is a radio you can take to a field day and operate — which is a
fundamentally harder engineering problem and the reason the project attracts
builders.

**The Teensy 4.1 was a shrewd choice.** 600 MHz Cortex-M7 with a real
floating-point unit (FPU) for about $30, programmable from the Arduino
integrated development environment (IDE), with an unusually good audio
library ecosystem. It put real-time DSP within reach of hobbyists who would
have bounced off a field-programmable gate array (FPGA) toolchain or a Yocto
build.

**The book is a teaching artifact, not marketing.** It is why the community
exists and why forks are written by people who actually understand the signal
path.

**Phoenix, specifically, is professional-grade work.** Worth calling out
separately from the mainline: StateSmith-generated state machines from UML
diagrams, 657 unit tests running on desktop with mocked hardware, a hardware
abstraction layer, an SDL simulator that runs the whole firmware on a PC, and
a display layer so cleanly separated it can be disabled with one commented
line. That is a level of engineering discipline almost never seen in amateur
radio firmware.

---

### Where it is weak

#### Hardware

**1. The CPU is saturated, and the display is why.**

This is the finding that matters most, and it comes from the project's own
measurements ([`code/docs/DrawDisplay_Timing_Baseline.md`](../../../../Phoenix/code/docs/DrawDisplay_Timing_Baseline.md)):

| Stage | Time per second | Share of CPU |
|---|---|---|
| `DrawSpectrumPane` | 510 ms | **51.0%** |
| `PerformSignalProcessing` | 464 ms | 46.4% |
| Rest of `DrawDisplay` | 26 ms | 2.6% |

That totals 100%. Loop iteration is ~10.5 ms against a 10 ms audio budget —
there is no headroom left at all. **Over half the compute in a software-defined
radio goes to drawing, not to signal processing.**

The root cause is the RA8875 display controller on a serial bus. Every spectrum
bin is a transaction. Phoenix's V1.2 optimization — back-buffering the trace on
a second layer and publishing the whole rectangle in one hardware blit — cut
`DrawSpectrumPane` from ~5 ms to ~2 ms per chunk and total CPU share from 51%
to 45%. Excellent work, and it is still the largest consumer in the loop. You
cannot optimize your way out of this; it is architectural.

**2. The local oscillator is a $1 clock generator.**

The Si5351 is a clock chip being asked to be a receiver local oscillator (LO —
the reference signal a receiver mixes against to tune to a frequency). Its phase noise
sets a reciprocal-mixing floor that caps close-in dynamic range — the number
that decides whether you can hear a weak signal next to a strong one, which is
the number that actually matters in a contest or a crowded band. The community
debate about Si5351 phase noise is more nuanced than "it is bad" (loading and
output filtering matter a great deal), but it remains the wrong class of part
for the job, and it is not helped by being clocked from a plain crystal.

**3. Converter dynamic range caps the receiver.**

The audio-codec-as-SDR-frontend approach (PCM1808-class analog-to-digital
converter (ADC) on receive, SGTL5000 on the transmit/mic path) is what makes
the design cheap and is also
what bounds it. Front-end dynamic range is set by the converter, and audio
codecs are built for audio, not for a signal environment containing a 60 dB
stronger neighbor 5 kHz away.

**4. Visible bandwidth is a generation behind.**

192 kHz of spectrum was impressive when the design was laid down. In 2026 a
$200 commercial radio shows the whole band, and direct-sampling architectures
have become the expectation rather than the exotic option. This is the
capability gap builders notice first.

**5. No memory protection, and it shows.**

The Cortex-M7 has no memory management unit (MMU — the chip that gives each
running program its own protected memory space). A recent Phoenix commit
fixes NaN values leaking out
of uninitialized `DMAMEM` into the DSP arrays, causing noise-reduction dropouts
after a cold power cycle. That class of bug — silent memory corruption
manifesting as an audio artifact three subsystems away — is endemic to
single-address-space embedded designs and costs enormous debugging time.

**6. Inter-Integrated Circuit (I²C) is doing too much.** Band filters, front
panel expanders, the standing-wave-ratio (SWR) analog-to-digital converter,
and the synthesizers all share this one bus. It is slow, it is half-duplex,
and it is fragile in an environment with 20 W of radio frequency (RF) energy
nearby.

#### Software

**1. The mainline is accreted, not designed.** Phoenix's own README puts it
plainly: authored by dozens of people over the years. T41EEE's author warns
users the original suffered "thousands of individual code changes." Neither is
a criticism of any individual — it is what happens to a successful hobby
codebase with no architectural owner and no test suite to make refactoring safe.

**2. Global mutable state is the default.** Even in Phoenix, the cleanest
descendant, `SDT.h` carries 48 `extern` declarations and a single `ED`
configuration struct that most of the firmware reaches into directly. Any
module can change any setting at any time; nothing enforces who owns what.

**3. Configuration is scattered** across `Config.h`, `SDT.h`, and `Globals.cpp`
with no clear boundary. Button-to-function mapping is `#define` macros, so
remapping a button is a recompile rather than a setting.

**4. Duplication drifts.** Phoenix carries three near-identical copies of the
Si5351 driver (1,820 / 1,811 / 1,806 lines) across the main sketch and two
board-test sketches. They will diverge; the only question is when someone
notices.

**5. Large modules that resist change.** `Loop.cpp` is 1,515 lines: roughly 40
forward declarations of functions that live in display files, a ~420-line
`ConsumeInterrupt()` switch, and a ~570-line `HandleButtonPress()`. This is the
file that hurts every time.

**6. No CI in most forks.** Phoenix's 657 tests are the exception, not the norm,
and the value of a test suite collapses when it is not run on every push.

#### The fork problem

This is the most serious project-level weakness, and it is not a coding issue.

The table below uses several abbreviations spelled out here rather than
repeatedly in the table cells: hardware abstraction layer (HAL, already
defined above); Compandored Extended Single Sideband (CESSB, a transmit
audio-processing technique that raises average power without distorting
the signal); FT8 (a popular weak-signal digital mode, named for its
creators rather than standing for a phrase); WSJT-X (the amateur radio
software suite FT8 runs through); and narrow-band frequency modulation
(NFM).

| Fork | Maintainer | Character |
|---|---|---|
| [AC8JF/T41-EP_original](https://github.com/AC8JF/T41-EP_original) | AC8JF | Historical reference — as released by W8TEE / AC8GY |
| [justingiorgi/T41-V12-SDT](https://github.com/justingiorgi/T41-V12-SDT) | Justin | The "official" vanilla V12.6 line, merged with the G0ORX/K9HZ MCP23017 front panel *(the K9HZ mainline itself has since moved on to V12.8 — confirmed 2026-08-19; whether this fork tracks that is unchecked)* |
| [KI3P/Phoenix](https://github.com/KI3P/Phoenix) | KI3P | **Ground-up rewrite.** State machines, HAL, 657 tests, simulator |
| [KI3P/SDTVer066-9](https://github.com/KI3P/SDTVer066-9) | KI3P | The version matching the current book |
| [Greg-R/T41EEE](https://github.com/Greg-R/T41EEE) | Greg KF5N | C++ modernization, CESSB, FT8 via WSJT-X, auto-calibration. **V10/V11 only** |
| [tmr4/T41_SDR](https://github.com/tmr4/T41_SDR) | tmr4 | Forked from 049.2K |
| [AnttiVL/T41-V12-SDT](https://github.com/AnttiVL/T41-V12-SDT) | AnttiVL | Ongoing V12 development |
| [KD0RC](https://github.com/KD0RC/T41-EP_SDT), [peterbmarks](https://github.com/peterbmarks/T41-EP-SDT), [ai6ym](https://github.com/ai6ym/t41) | various | Individual variants |
| KN6ZDE (Terrance) | — | Mouse/keyboard input, beacon monitor, NFM and data modes |

Read that table as an engineer and the picture is stark. Two of the most
interesting forks — Phoenix and T41EEE — **cannot share code at all**: Phoenix
is V12-only, T41EEE is V11-only. CESSB transmission and FT8 integration exist
in T41EEE. A tested HAL, generated state machines, and a desktop simulator exist
in Phoenix. **Nobody gets both**, and nobody ever will under the current
arrangement.

Meanwhile every fork independently re-fixes the same display bottleneck, the
same calibration quirks, the same I²C flakiness. For a project with maybe a few
dozen active developers, that is a catastrophic multiplier on effort.

---

### How I would improve the hardware

Ordered by payoff per unit of work.

**1. Get the display off the DSP processor.** Half the CPU, recovered. Three
options in ascending order of ambition:

- *Cheapest:* a second microcontroller unit (MCU) (RP2350, ~$1) owns the panel
  entirely. The radio MCU sends it a spectrum array over a Serial Peripheral
  Interface (SPI) bus; it does all the drawing. Frees ~50% CPU for one small
  chip and one new firmware image.
- *Better:* replace the RA8875 with a panel driven over a parallel or Display
  Serial Interface (DSI) bus with direct memory access (DMA — moving data
  without the processor copying it byte by byte), so frames move without CPU
  involvement.
- *Architectural:* move the application to a system on chip (SoC) where the
  graphics processing unit (GPU) composites the waterfall and drawing costs
  approximately nothing. This is what Kestrel does.

**2. Fix the local oscillator cheaply, then properly.** A 0.5 ppm
temperature-compensated crystal oscillator (TCXO) reference for the Si5351
plus attention to output loading and filtering is a few dollars and measurably
improves stability and close-in noise. The proper fix is a synthesizer
designed for receiver duty.

**3. Upgrade the receive converter.** ~~A dedicated 24-bit ADC (PCM1804 class,
~112 dB signal-to-noise ratio (SNR)) in place of an audio codec, mounted
centimeters from the detector.~~ — **superseded 2026-08-31 (item 27) by a
larger version of the same fix**: board 4 now digitizes the RF directly with an
AD9445-class converter behind an FPGA, so there is no detector to sit next to.
The weakness this bullet identified is real and is still what board 4 exists to
fix; only the remedy grew. Cheap, and it directly raises the ceiling on
everything the DSP can do.

**4. Open a direct-sampling path.** A high-speed ADC with a small FPGA doing
the digital down-conversion, presenting decimated in-phase/quadrature (I/Q —
the pair of signal components an SDR needs to tell positive from negative
frequencies) samples to the application processor. Full-band visibility, no
image-rejection calibration, no preselector dependence. This is the real
generational upgrade — and if the connector between the front end and the
compute board is specified as "I/Q frames," it becomes a one-board swap
rather than a redesign.

**Dissected 2026-08-19, corrected same day** (decision-audit row 9;
[Rev B: The Direct-Sampling Front End](../published/rev-b-front-end-review.pdf),
`design/rev-b-front-end-review.md`, Rev 0.2): seven independent sourcing
passes — the first draft found no ready-made board or module clears
6 m, direct-sampling performance, and buildability at once, then a
slower, more thorough pass corrected that: **AD9445BSVZ-125 (14-bit,
125 MSPS, Active, in stock) plus a hand-solderable ECP5-class FPGA plus
a low-jitter VCXO clock delivers full 1.8–54 MHz direct sampling on
Kestrel's own board, ~$200–220 in silicon, no bought module** — using
the same drag-solder-plus-reflowed-pad technique already accepted for
the audio codec. **Recommended: Path C** (own-board, full-band); an
HF-only hybrid and a bought daughterboard remain documented fallbacks.
**Open question, board 4 scope**: the device-selection and DDC-gateware
detail pass.

**5. Split the compute along the determinism boundary.** A small MCU for
transmit/receive (T/R) sequencing, keying, and protection; an application
processor for everything else. Once that split exists, the application side
can be upgraded independently forever.

**6. Move control traffic off I²C to SPI**, and treat the digital/analog
boundary as a real EMC boundary — isolators, separate ground pours,
low-dropout (LDO — a voltage regulator that works with very little headroom
between its input and output) analog rails, fixed-frequency switchers with
spread spectrum disabled.

### How I would improve the software

**1. Consolidate the forks around a hardware abstraction layer.** This is the
highest-value change available to the project and it costs nothing to fabricate.
Define a stable HAL contract — `IRfBoard`, `ILpfBoard`, `IBpfBoard`, `ICodec`,
`IFrontPanel` — implement it for V11 and V12, and suddenly T41EEE's CESSB and
Phoenix's test suite can live in the same repository. Hardware variation stops
forcing software forks. Phoenix has already built most of this; what is missing
is the social agreement to adopt it.

**2. Adopt Phoenix's practices as the project baseline.** Generated state
machines from UML, mocked hardware, desktop tests, a simulator. These are not
Phoenix's private preferences — they are what makes a multi-author codebase
survivable, and their absence is why the mainline accreted.

**3. Retire global state.** The `ED` struct should be owned and passed, not
`extern`'d 48 ways. Start by making it read-only everywhere except one owner
module; the compiler will find the violations.

**4. Break up `Loop.cpp`.** `ConsumeInterrupt`'s 420-line switch becomes a
dispatch table; `HandleButtonPress`'s 570 lines become one function per
action. Forward declarations of display functions move to a header.

**5. Deduplicate the Si5351 driver.** One copy, one place, shared by the sketch
and the board tests.

**6. Make configuration data, not macros.** Button mapping belongs in a config
file the user can edit, not in `#define`s that require a toolchain to change.

**7. Add CI.** Build every fork on every push, run Phoenix's 657 tests. Cheap,
and it is the thing that keeps a HAL contract honest once forks start sharing it.

---

### The fair verdict

Judge the T41-EP against what it set out to be — a teaching platform and an
open construction project — and it is an unqualified success. It is not trying
to beat an IC-7300 on dynamic range, and criticizing it on that basis misses
the point.

But it has reached the end of what a single microcontroller can deliver. The
CPU is at 100%. Display and DSP are fighting over the same cycles, and the
display is winning. Every future feature — wider spectrum, better noise
reduction, new modes — has to be paid for by taking cycles from something else.

Two things unlock the next decade: **move the display off the signal-processing
processor**, and **agree on a hardware abstraction layer so the forks can share
work again**. The first is an afternoon of architecture and a few dollars of
silicon. The second is harder, because it is a conversation rather than a
commit — and it is worth more.

### Sources and verification

This chapter names real people, real repositories, and specific
measurements, and it is written knowing the community it describes may
read it — so every checkable claim in it was independently verified
against a primary source on 2026-08-17, not asserted from memory. This
section exists so a challenge to any claim above can be resolved by
checking the same source, rather than taking this document's word for it.

**Verified directly against Phoenix's own source** (`C:\Dev\Phoenix`, the
repository this analysis was written from):

| Claim | Source | Result |
|---|---|---|
| `SDT.h` carries 48 `extern` declarations | `grep -c "^extern " code/src/PhoenixSketch/SDT.h` | Exact match: 48 |
| `Loop.cpp` is 1,515 lines | `wc -l code/src/PhoenixSketch/Loop.cpp` | Exact match: 1,515 |
| `ConsumeInterrupt()` is a ~420-line switch | Function spans lines 994–1415 | 421 lines — matches |
| `HandleButtonPress()` is a large function | Function spans lines 393–963 | **571 lines**, not the ~500 originally estimated — corrected in this revision |
| Three near-duplicate Si5351 drivers at 1,820/1,811/1,806 lines | `RFBoard_si5351.cpp` (main sketch), `TestDualClock/RFBoard_si5351.cpp`, `TestRFBoard/si5351.cpp` | Exact match on all three line counts |
| The DMAMEM NaN bug (noise-reduction dropout after cold power cycle from uninitialized memory) | Phoenix git history: commits `9edf6a4` ("Fix NR audio dropout after cold power cycle (uninitialized DMAMEM)") and `e419188` | Confirmed — commit messages describe exactly the bug as characterized |
| `DrawDisplay` CPU timing: `PerformSignalProcessing` 464 ms/46.4%, `DrawSpectrumPane` 510 ms/51.0%, rest 26 ms/2.6% | `code/docs/DrawDisplay_Timing_Baseline.md` | Exact match, including the ~10.5 ms iteration figure |
| V1.2's optimization cut `DrawSpectrumPane` from ~5 ms to ~2 ms per chunk, 51%→45% CPU share | Phoenix `README.md`, "V1.2 Release Notes" | Exact match |
| John Melton's callsign is G0ORX | `github.com/g0orx` (account name "John Melton"), QRZ.com/db/G0ORX, QRZCQ.com/call/G0ORX | Confirmed. **Note:** Phoenix's own `Contributors.txt` misspells it "GO0RX" (letter-O/digit-0 transposed) — this document uses the callsign-format-correct G0ORX throughout, not the typo |

**Verified against independent, non-project sources** (a 2026-08-17
research pass, not project-supplied material). One source below is a
Federal Communications Commission (FCC) Universal Licensing System
(ULS) lookup — the FCC's public database of U.S. amateur radio
licenses, searchable by callsign:

| Claim | Source | Result |
|---|---|---|
| T41-EP originally designed by Al Peter (AC8GY) and Jack Purdum (W8TEE) | Amazon book listing; independent ham-radio sites DXZone and 4SQRP.com | Confirmed by sources independent of the T41 project's own materials |
| Bill K9HZ maintains the V12 hardware | `github.com/DRWJSCHMIDT` (Dr. William J Schmidt II); FCC ULS vanity-callsign lookup confirms K9HZ = Schmidt, William J; repos `DRWJSCHMIDT/T41` and `DRWJSCHMIDT/K9HZ` | Confirmed from an FCC public record, independent of any T41-project self-description |
| "More than 1,000 rigs built," "more than 4,000 books sold" | `t41sdrtransceiver.wordpress.com` (fetched live) | The site's own quoted figures — an internal, unaudited estimate, not a third-party count. Quoted accurately; treated as the project's claim, not verified fact |
| Every fork in the table (AC8JF, justingiorgi, KI3P/Phoenix, KI3P/SDTVer066-9, Greg-R/T41EEE, tmr4, AnttiVL, KD0RC, peterbmarks, ai6ym) exists at the stated URL with the stated maintainer and character | Each repository's own README/description, fetched directly | All ten confirmed to exist and match, with two minor corrections folded into the table above: the justingiorgi fork's front-panel work is jointly credited to G0ORX **and K9HZ**, not G0ORX alone; AC8JF's repo *description field* (not its README) misspells AC8GY as "AC8JY," which is that repository owner's own typo, not this document's error |
| T41EEE's author describes the codebase as having suffered "thousands of individual code changes" | `kf5n.com/software/t41eee/` (Greg Raven's own site) | Confirmed verbatim in the live page source — not a fabricated or misremembered quote |
| Greg Raven's callsign is KF5N | `kf5n.com`, self-identified and signed on the page | Confirmed |

**What remains a judgment call, not a checked fact.** "Eight-plus
incompatible software forks" is this document's own count of the table
above (eleven repositories/individuals listed, several mutually
incompatible by hardware-version or feature set) — a defensible reading
of public evidence, not a number any external source states directly.
Likewise, "the T41 world fractured" is this document's characterization
of the fork table's implications, not a claim any of the fork maintainers
themselves have made in those words. Readers who maintain one of these
forks and see it differently are encouraged to say so — the point of
listing sources this explicitly is to make disagreement easy to locate
and resolve, not to foreclose it.

## Chapter 3 — The Architecture Decision: Splitting at the Determinism Boundary

*Chapter 2 diagnosed the T41 world's two problems: a fragmented codebase and a single microcontroller that has run out of room. This chapter is Kestrel's answer to both — the reasoning behind the split between the Raspberry Pi Compute Module 5 (CM5) and the RP2350, and the language decision that lets the answer keep everything Phoenix already got right. The complete processor comparison, board-by-board detail, and diagrams live in the companion [Architecture Study](../../published/Kestrel-HF-Transceiver-RevB.pdf); this chapter is the reasoning in prose.*

### In plain language, first

**"Determinism" here means one specific thing: a promise about the
*worst case*, not about *speed*.** A deterministic system can state a
hard ceiling — "never more than 38 microseconds" — that holds every
single time, including the worst moment of the worst day. That is a
completely different property from being fast, and the two barely
correlate: the Linux computer in this design is roughly a thousand
times faster than the small chip sitting next to it, and it is the
small chip that can make the promise. Speed buys a good *average*.
Only a system with no scheduler, no cache misses, no memory paging, and
nothing else competing for its attention can promise a *ceiling*.

The everyday version of this trade is already familiar: your car's
infotainment screen runs a full operating system on a fast processor,
and it occasionally stutters or takes a moment to redraw — nobody
minds. Your car's airbag controller is a small, comparatively feeble
chip, and nobody would dream of putting airbag deployment on the
infotainment processor instead — not because that processor is slow
(it is far faster), but because "usually within 15 milliseconds" is
not a specification a safety system can be built on. Kestrel makes the
same choice, for the same reason, applied to a radio: some jobs need
"always in time, guaranteed," and general-purpose computers — no
matter how fast — cannot make that promise, because everything that
makes them fast *on average* (a scheduler juggling other work, a
memory cache that occasionally misses, background housekeeping) works
by trading away the worst case.

So Kestrel has two processors doing two different kinds of work, split
by exactly this line: the small **RP2350 microcontroller** owns
everything where being late — even once, even by a little — would
weld a relay, destroy the power amplifier, or put a wrong signal on
the air: transmit/receive switching, keying, protection trips. The
**Raspberry Pi Compute Module 5**, a real Linux computer, owns
everything else: signal processing, the display, the user interface,
calibration, networking — jobs where a rare few-millisecond hiccup is
completely invisible. The whole rule compresses into one sentence,
repeated throughout this document because every future feature gets
tested against it: **samples cross between the two chips freely;
transmit timing never does.** The measured result of taking the small
chip's promise seriously: **38 microseconds, worst case, from
key-down to radio-frequency output — every time**, immune to anything
the Linux side is doing, because the path that guarantees it never
passes through Linux at all. A full plain-language treatment — the
mechanism behind why Linux can't promise this, worked examples from
this project's own decisions, and a simple test for where any future
feature belongs — is its own document:
[The Determinism Boundary, Explained](../published/the-determinism-boundary.pdf).

> **NOTE:** This document uses the word "boundary" for a second, unrelated
> thing later on — the **isolation barrier** (Chapter 6/7) between the
> radio's analog side and the computer's digital side, built from
> physical isolator chips and its own power supply. That one is about
> keeping electrical noise out of the receiver. This one is about timing
> guarantees. They live on the same board but solve different problems;
> confusing the two is the single most common misreading of this design.

### In a nutshell

A radio has two deadlines with completely different tolerances: a DSP
audio block can survive an occasional missed millisecond, but the gap
between key-down and PA bias turning on cannot — that path protects a
finals transistor. Linux, on any application processor, cannot promise
the second kind of deadline. So Kestrel splits the design along that
boundary: an **RP2350 in plain C** owns everything that must be
microsecond-deterministic; a **Raspberry Pi Compute Module 5 running C++
on Linux** owns everything that benefits from real compute and can
tolerate the occasional missed millisecond. Samples cross the boundary.
Transmit timing never does. And because the language constraint that
would have forced a rewrite turned out to be optional, Kestrel is a
**port** of Phoenix, not a rewrite of it — the same DSP chain, the same
CAT implementation, the same 657-test suite, the same state machines,
moved to new hardware rather than reinvented.

### The one decision that shapes the hardware

Kestrel's application is C++ — chosen so that Phoenix's DSP chain, CAT
implementation, test suite, and simulator port as code rather than being
rewritten (the reasoning is its own section below). But the language is
not what shapes the hardware. **What shapes it is that the T41's
remaining problems all trace to one processor doing everything, and that
the fix — an application processor running Linux — cannot make
hard-real-time promises.** Linux cannot promise a bounded worst case: a
page fault or the scheduler deciding otherwise will occasionally cost a
millisecond. For a 10 ms DSP block, that is survivable. For the gap
between key-down and PA bias on, it is not.

So the design splits along the determinism boundary. Phoenix runs both
halves on one Teensy — hard real time and soft real time coexisting
because the Teensy's bare-metal loop has no scheduler to contend with in
the first place. Kestrel puts the microsecond-deterministic work — T/R
sequencing, the iambic keyer, PA bias, SWR/over-current/over-temperature
trips, front-panel debounce — on an **RP2350 in plain C**, and everything
else — DSP, state machines, UI, CAT control, calibration, storage — on
the **CM5 in C++ on Linux**. Worst-case key-down to RF: 38 µs, immune to
anything Linux or the CM5 does, because the path that guarantees it never
enters Linux at all.

### Choosing the application processor

Four candidates survive the filter of "runs Linux with enough compute for
the DSP chain and a GPU-composited display" — the full comparison table,
with idle-power figures and EMC trade-offs, is in the Architecture Study.
The short version: the **Raspberry Pi CM5** is the recommendation for a
mains-and-battery-capable station — roughly 12× the DSP headroom the
current chain needs, at the cost of being the worst EMC problem of the
four candidates (which is why an entire chapter of this document, Chapter
7, exists to manage that cost). A Pi CM4 or an STM32MP257 would idle
cooler with less headroom to spare; a Pi Zero 2 W would fit a field/POTA
variant with no margin left for growth. The CM5's headroom is what turns
"port the existing DSP chain" into "port the chain *and* still have
budget for 768 kHz spectrum, real spectral-subtraction noise reduction,
and a second receiver" — see the Architecture Study's "Holding the
deadline on Linux" section for the measured numbers (roughly 1.1 ms of
the 10.67 ms budget for the full Phoenix receive chain, ported).

### The language decision: C++, not C#, not Rust

An earlier design round targeted C# — a workable constraint, closable
with NativeAOT, a hand-written FFT, and a strict zero-allocation
discipline enforced at runtime. **Freed of that constraint, C++20 on the
CM5 and plain C on the RP2350 is simply the better choice**, because it
converts Kestrel's software from a *rewrite* of Phoenix into a *port* of
Phoenix. The table below refers to an application programming interface
(API — the fixed set of function calls a library exposes for other code
to use):

| Asset | Evidence of portability | In C++, becomes |
|---|---|---|
| DSP chain (~4,700 lines) | The test suite already compiles it on x86 via `arm_functions.c` shims for the ~95 CMSIS calls | **Port.** On Cortex-A76, CMSIS-DSP's A-profile/NEON build keeps the same API |
| 657 GoogleTest cases | Already CMake + GoogleTest on desktop | **Ports with the code it tests** |
| CAT (862 lines + 133 tests) | Plain C++, byte protocol | **Near-verbatim** |
| SDL radio simulator (1,800 lines) | Already a desktop program | **Seed for Kestrel's simulator** |
| State machines | StateSmith `.drawio`, generates C | **Same generated files** |
| Golden I/Q vectors (~550 KB) | Data | Same either way |

The license aligns end to end: Phoenix is licensed under the GNU General
Public License version 3.0 (GPL-3.0), Kestrel is GPL-3.0, and even FFTW —
the best FFT on this core — is GPL. Nothing needs relicensing, rewriting
for license reasons, or approximating.

**Why not Rust.** Rust was the credible challenger, and one finding from
Chapter 2's analysis argues for it directly: the DMAMEM NaN bug — silent
memory corruption surfacing as an audio artifact three subsystems away —
is a class of defect Rust prevents at compile time. Weighed against that:
reuse collapses (Phoenix's kernels, tests, and simulator would re-enter
through `unsafe` foreign function interface (FFI) code or be rewritten —
the same cost that disqualified C#); the community can't follow (the T41
world writes C/C++, and a GPL radio whose natural contributors cannot
read it forfeits the fork-consolidation goal Chapter 2 calls the
highest-value change available); and the safety gap narrows on this
specific hardware anyway — the Teensy has no MMU and no sanitizers,
which is why the DMAMEM bug shipped in the first place, while the CM5
runs the DSP tests under AddressSanitizer/UndefinedBehaviorSanitizer
(ASan/UBSan — compiler tools that catch memory and undefined-behavior
bugs at test time) in CI with real process memory protection underneath.
Not Rust-grade safety, but the bulk of the Teensy's exposure was the
platform, not the language. For a green-field team of systems
programmers with no legacy, Rust would be a defensible — probably right —
choice. For a project whose greatest asset is 40k lines of tested GPL C++
and whose contributors are ham operators, it is the wrong trade.

**Why not stay with C#.** The Rev A study showed the C# architecture
closes — it was workable. But every mechanism that made it workable
(NativeAOT, the zero-allocation discipline, the garbage collector (GC)
assertion, a hand-written FFT) existed to *neutralize the runtime*, and
the reward for that effort was rewriting the one thing Phoenix had
already finished. Freed of the constraint, the effort and the rewrite
both disappear.

**What does not change.** The hardware. Every board, the CM5 + RP2350
split, and the determinism boundary survive the language decision
unchanged, because none of them were about C# in the first place: Linux
is still not a real-time operating system (RTOS — one that guarantees a
worst-case response time), PA protection still cannot depend on a process
scheduler, and the display still belongs on a GPU. Three rules govern
everything downstream of this chapter: **the HAL is the law** (nothing
above it knows whether I/Q came from real hardware or a simulator),
**Phoenix is the oracle** (every kernel, timing value, and calibration
routine is verified against Phoenix's vectors and tests, not intuition),
and **the audio path never allocates** (pre-allocated buffers, no `new`
below the UI layer, enforced by ASan/UBSan and `-Wall -Wextra -Werror` in
CI rather than a runtime counter).

### Headroom and future-proofing — how far this hardware carries the software

The hardware choices above weren't made only for what the radio does at
first light; they were made for what the radio grows into. An honest
accounting of where the headroom is real, where it is bounded, and where
the genuine limits are:

**Where the headroom is large and structural:**

- **DSP compute: roughly 90% of the budget is idle.** The full ported
  Phoenix receive chain costs about 1.1 ms of the 10.67 ms per-block
  budget, and the CM5 was chosen with ~12× the headroom the current
  chain needs. Future ambitions — better noise-reduction algorithms,
  wider real-time spectrum (768 kHz is already in the target
  specification), a second simultaneous receiver, machine-learning
  signal classification — all fit inside the existing block deadline
  without touching the hard-real-time side at all.
- **The display is functionally free, forever.** On the T41, drawing ate
  51% of the only processor in the radio — the single biggest reason it
  ran out of room (Chapter 2). On Kestrel the GPU composites the screen,
  so UI ambition (richer waterfall, more panes, the HDMI console mode,
  higher-resolution future panels) costs approximately nothing against
  the DSP budget. This is the largest single structural improvement over
  the T41's ceiling.
- **The determinism boundary is itself the future-proofing mechanism.**
  Because nothing on the CM5 side can affect the RP2350's guarantees,
  arbitrarily ambitious CM5-side software — new modes, remote control,
  logging integrations, a rethought UI — never reopens the question
  "does the radio still meet its 38 µs key-down figure." That question
  only recurs if the RP2350's own firmware changes, and that firmware is
  small, stable, and deliberately dull by design (Chapter 11).
- **The HAL extends the same protection to hardware evolution.** The
  interface contract (Chapter 6) exists so the front end (Rev B direct
  sampling) or the entire compute board (a future QRP variant) can be
  replaced without the software noticing. That is future-proofing against
  hardware change — a harder problem than software headroom, and one this
  design solves by contract rather than by hope.

**Where the headroom is real but narrower — the RP2350 side:**

- Of the RP2350's three PIO blocks, only two are spoken for; **PIO 2 is
  explicitly held in reserve** (Chapter 8) for future features or the
  QRP variant.
- The sample rate is a runtime value, so raising it toward the 768 kHz
  headroom is configuration, not redesign — but it compresses the SPI
  link's timing margin and needs re-validation, not just a settings
  change.
- Core 1 is permanently dedicated to the keyer and T/R sequencer, alone.
  That is the design working as intended, not a limitation — but any
  *future* hard-real-time addition (a new protection interlock, for
  example) must justify its place on a core kept deliberately empty.

**The two honest limits, both already flagged as board-5 decisions:**

1. **RAM is soldered and fixed at order time — decided 2026-08-19:
   16 GB.** The 8 GB baseline had deliberately left the 16 GB option
   open for the receive "time machine" I/Q ring buffer and larger
   machine-learning noise-reduction models; the user closed it on the
   principle that memory is the one resource you cannot add later to a
   soldered module, and the ~$30 delta is the cheapest insurance in
   the radio. Consequences: the time-machine feature is **un-gated**
   (a 16 GB unit holds roughly 90 minutes of continuous 192 kHz I/Q
   in a 10 GB ring while leaving the OS and DSP more than the old
   baseline), and future software may assume 16 GB on Kestrel proper —
   the QRP variant makes its own call.
2. **Bulk storage needed a board-level answer before fabrication — and
   got one.** The 32 GB eMMC is comfortable for the OS, logs, and
   calibration data but genuinely tight for extended raw I/Q recording.
   The clean answer — routing the CM5's PCI Express (PCIe) lane to an
   **M.2 socket for a Non-Volatile Memory Express (NVMe) solid-state
   drive** — could not be patched in after boards were made, so it is
   **decided: board 5 includes the M.2 socket** (Chapter 8). The drive
   itself is optional equipment a builder adds when a feature wants it
   (a 500 GB NVMe drive runs about $40 and holds ~90 hours of raw
   192 kHz I/Q); the socket costing a connector and a routed lane now is
   what keeps that door open forever.

**The I/O budget, now committed rather than left unmapped:** board 5
carries three rear-panel data ports — the USB-C CAT gadget port, a
**second USB-C as a host port** (keyboard for console mode, flash drive
for log/recording export and offline software updates, USB accessories),
and a **wired Gigabit Ethernet jack**. Ethernet is the deliberate
counterpart to the no-Wi-Fi CM5 decision (Chapter 8): the radio gets
network access — remote CAT, future I/Q streaming to a desktop console,
time sync — through a cable that can be unplugged in the field, instead
of a 2.4 GHz transmitter permanently inside an HF receiver. All three
ports appear in the chassis penetration schedule (Chapter 7 §4) with
their filtering specified; none is a later hack.

### Why not an FPGA — asked and answered

The question comes up naturally: would an FPGA — as the main compute, as
the real-time controller, or as a hybrid system-on-chip with FPGA fabric
(Zynq-class) — future-proof the radio better than the CM5 + RP2350 pair? The answer is no for the two roles
already filled, and yes for exactly one role the plan already assigns it:

- **As the real-time controller, it solves a problem that doesn't
  exist.** An FPGA would sequence T/R with even tighter determinism than
  the RP2350 — but the RP2350 already delivers 38 µs worst-case
  key-down, comfortably inside what the finals need. What the swap
  *would* cost is the Pico-2 module's $5 hand-solderable buildability
  (Chapter 8) and a toolchain (plain C, Pico SDK) the T41 community can
  read — traded for hardware-description languages, synthesis tooling,
  and timing closure, a skill set even further from this community than
  the Rust option Chapter 3 already rejected for exactly that reason.
- **As the main compute, it forces the rewrite this whole chapter
  exists to avoid.** Phoenix's DSP chain is C/C++ that runs on a CPU
  core; moving it into FPGA fabric means reimplementing every filter and
  the FFT in a hardware description language — abandoning the project's
  single largest asset to relieve a CPU that is currently 90% idle. The
  architecture study already rejected the milder version of this trade
  (the STM32MP257's Buildroot/Yocto toolchain cost, against the CM5);
  a Zynq-class part asks for that cost plus bitstream development.
- **Where an FPGA genuinely earns its place — and is already planned:**
  the Rev B direct-sampling front end (Chapter 2's improvement #4,
  Chapter 6's board-4 swap) pairs a high-speed ADC with a small FPGA
  doing digital down-conversion — mixing, decimating, and filtering at
  rates no CPU core could sustain. That is the one job on this radio
  that is textbook FPGA work, and because the interface contract fixes
  board 4↔5 at "I/Q frames over SPI," the FPGA's existence is invisible
  to every line of software above it. The radio doesn't avoid FPGAs —
  it confines one to the single place it outperforms everything else,
  behind a contract that keeps it from complicating anything else.
- **One escape valve, documented but not designed:** if some future
  feature ever genuinely exhausts the CM5 (unlikely at 12× margin, not
  impossible), a coprocessor FPGA bolted onto a spare interface for one
  heavy task is architecturally clean — it would sit beside the HAL, not
  inside the determinism boundary, and nothing about today's design
  precludes it. It is an option deliberately left open, not a plan.

### The commercial benchmark: IC-7300, and what its Mk2 changes

The architecture study names the Icom IC-7300 the closest commercial
analogue to Kestrel — a direct-sampling SDR putting 100 W out of a
13.8 V box you can carry. In 2025 Icom released the **IC-7300MK2**, and
its upgrade list is worth recording here for two reasons: it
independently validates Kestrel's design direction, and it moves the
receiver bar Rev B should be designed against.

**What the Mk2 changed** (verified against dealer and comparison
sources, 2026-08-18): reciprocal mixing dynamic range (RMDR — the
measure of how well a receiver hears a weak signal beside a strong one)
improved from roughly 97 dB to **roughly 105 dB at 2 kHz spacing**;
transmit phase noise improved ~12 dB (−139 dBc/Hz at 1 kHz offset); a
**built-in LAN port** with PC-less remote operation (via Icom's paid
RS-BA1 Version 2 software); an **HDMI output** — Icom's first on an
HF/50 MHz radio — that mirrors the scope and menus to an external
monitor; **USB-C** replacing USB-B, with dual virtual COM ports; a
built-in CW decoder; dedicated receive-antenna in/out jacks; and lower
receive-standby power. The 4.3″ 480 × 272 touch panel, the 100 W
output, and the direct-sampling core are unchanged.

**The validation:** Ethernet remote, an external-display output, USB-C —
the market leader's 2025 refresh added, feature for feature, what this
document committed to board 5 in the same revision that records this
section. The difference in kind remains: the Mk2's HDMI port *mirrors*
its fixed 4.3″ interface onto a monitor, while Kestrel's console mode
re-lays the UI out for the large screen; the Mk2's remote requires
Icom's proprietary Windows software, while Kestrel's network layer is
open; and the Mk2's DSP remains fixed-function silicon that will never
gain a feature Icom doesn't ship, against Kestrel's ~90% idle compute
budget and open codebase. The CW decoder is a solved problem in the
T41 lineage already (the mainline advertises one), and extended I/Q
recording to the NVMe socket has no Mk2 equivalent at any price.

**The consequence for Rev B:** the receiver target is now the Mk2's
number, not the original's. When the Rev B front-end design is written,
its sample-clock phase-noise budget and ADC selection should be
specified against **~105 dB RMDR at 2 kHz spacing** — matching the
radio a builder could buy instead — rather than the ~97 dB that was the
class benchmark when the architecture study was drafted.

**One idea worth borrowing — now borrowed:** the Mk2's dedicated
receive-antenna in/out loop is cheap (a relay and two connectors in the
receive path) and genuinely useful — receive-only antennas, external
preamps or filters inserted in the RX path. Flagged here 2026-08-18 and
**committed 2026-08-19**: two rear-panel BNC jacks (RX out / RX in)
with a bypass relay in board 2/3's receive path, rows added to the
chassis penetration schedule. The commitment gained a second argument
in the meantime: the provisioned second receiver's marquee use case is
diversity reception, and **the RX loop is how a second antenna — a
beverage, or a noise-sensing loop for the noise-cancelling
configuration — physically enters the radio.** Detail (relay selection,
insertion point relative to the attenuator and RX limiter) lands in
the board 2/3 receive-path pass.

## Chapter 4 — Reuse Strategy and the Phased Plan

*What we take from the open-source T41 ecosystem, what must be designed from scratch, and how the software gets written. Follows from the T41 project analysis. Revised for the C++ language decision (see language-decision.md). August 2026.*

### In a nutshell

About **40% of Kestrel's hardware is a port** of proven T41 circuits — the
~~Tayloe front end~~ *(dropped 2026-08-31, item 27 — board 4 is Kestrel's own
direct-sampling/DUC design now, which moves the port fraction down)*, the filter
banks, and the protection topology carry over with component-level changes. About **60% is new**, and nearly all of the new
work concentrates on one board: the compute carrier. On the software side the
story is stronger still: with C++ on the compute module, Kestrel's application
is a **port of Phoenix to better hardware**, not a rewrite. The DSP chain, the
CAT implementation, the 657-test suite, and the SDL simulator already compile
on desktop machines and carry the same GPL license. What gets written new is
what the new hardware demands: the HAL implementations, the RP2350 firmware,
and the Qt UI.

One practical note up front that reshapes the reuse column: **Bill K9HZ sells
the bare V12.8 PCBs** — under $5 each via the
[SoftwareControlledHamRadio](https://groups.io/g/SoftwareControlledHamRadio)
forum. You populate the components yourself. For every board Kestrel reuses,
the cheapest and fastest path is to *buy the board, not re-lay it out* — and
purchasing his boards also renders the licensing question moot for those
boards. (The residual legal note: the K9HZ **hardware repo** states no
explicit license, so *republishing modified KiCad files* still needs a note to
Bill asking his terms. Buying and populating his boards does not. The
same logic, and the same caveat, applies to T41-EP's own original
hardware — its real license is "Freeware," noncommercial only — and
neither license is changed by Kestrel's own choice of TAPR OHL for its
own new boards; full scope discussion in Chapter 4's license section
below.)

> **IMPORTANT:** "V12.6" was carried through this document unverified since
> the project's founding commit — never checked against Bill's actual current
> hardware until the user asked. **Corrected 2026-08-19** against Bill's own
> primary source (["The New T41 V12.8 Boards," April 25, 2026](https://github.com/DRWJSCHMIDT/T41/blob/main/T41_V012_Files/T41_V012_Differences_in_Versions/Why%20The%20New%20T41%20V12.8%20boards.pdf)):
> V12.8 already existed months before this project began — this was wrong
> from day one, not a change that happened underneath the project. Same class
> of catch as this session's house-style and RD100HHF1 corrections: an
> assumed fact stood unchallenged until someone actually checked the source.
> All references in this document updated accordingly; see the board-order
> document's header for the full technical delta.

---

### Part 1 — What we reuse from the open-source ecosystem

> **Clarified 2026-08-20:** "port, not a rewrite" (§ above, and used
> throughout this document) is a *default tool*, not the project's goal.
> The goal, stated from Chapter 1 on, is fixing the T41's weaknesses —
> that's the actual founding motive. Port what the community already
> debugged and the analysis found no fault with; replace what the
> analysis flagged as weak, or wherever a change genuinely improves the
> radio. Where the two conflict, improvement wins — a departure from
> Phoenix or a K9HZ/T41 board is not itself a cost to weigh against a
> change's benefits (board 1's own PA and Chapter 10's encoder decision
> are both real instances of this, not exceptions to apologize for).

The rule for what qualifies: a circuit earns reuse when the T41 community has
already paid the debugging cost and the analysis found no fault with it. The
T41's weaknesses are concentrated in *compute and conversion*; its RF
plumbing is mature and field-proven across hundreds of builds.

#### Purchased as bare boards and populated

The strongest form of reuse: K9HZ's bare PCBs, bought and stuffed.

- **BPF preselector** — buy the T41 BPF board outright. It is MCP23017/I²C
  controlled, which Kestrel's plan already accommodates (isolated I²C across
  the barrier). Kestrel's board 3 may simply *be* this board.
- **Front panel boards** — the K9HZ switch and encoder boards are
  MCP23017-based; the RP2350 drives them over I²C exactly as the Teensy did.
  Candidate to replace Kestrel's board 7 design outright, at least for Rev A.
- **LPF module** — K9HZ's LPF module is designed to pair with his amplifier
  chain; verify its power rating against 100 W continuous before adopting,
  but it is the obvious starting point for board 2.
- **100 W PA module** — K9HZ sells 20 W and 100 W amplifier boards (both an
  RD100HHF1 lineage and an MRF454 lineage, per his own repo). **Superseded
  2026-08-18/19**: Bill's 100 W board's availability came into doubt, so
  board 1 is now Kestrel's own from-scratch design (RD70HVF1C push-pull —
  see `board1-pa-design.md`) rather than an evaluate-and-buy candidate.
  **Dropped from the project entirely 2026-08-20**: the user asked Bill
  directly and he confirmed the board still isn't ready — "getting
  closer," a status he's given for a long while with no firm date.
  Board 1 stays Kestrel's own RD70HVF1C design; Bill's board is no longer
  tracked as an alternative for it or for anything else in the project.
- **The V12.8 RF board as a development mule.** Kestrel's board 4 relocates
  the codec and adds a TCXO, so the T41 RF board is not the end state — but a
  purchased V12.8 RF board wired to the Pi 5 spike rig gives the software a
  *real antenna-fed front end* months before Kestrel's own RF board exists.
  Cheap insurance that the DSP port is debugged against reality, not just
  golden vectors. **Confirmed current 2026-08-19**, and worth noting: this
  revision's own changes are relevant precedent for board 4's design —
  attenuators moved from hand-soldered QFN to plug-in daughterboard modules
  (a buildability win — **note 2026-09-06: the reason for that move is gone.**
  Item 19 sends fine-pitch work to fab PCBA, so a directly-placed PE4312 QFN is
  now a legitimate option for feature R4; re-decide at the board 4 detail pass
  rather than inheriting the daughterboard by default), and the oscillator moved to an 8-output Si5351A-B-GM
  specifically to let RX and TX clock simultaneously for automated
  calibration, directly relevant to the ported `PowerCalSm`/`ReceiveIQCalSm`/
  `TransmitIQCalSm` state machines.

#### Reused nearly as-is

**~~The Tayloe QSD/QSE core (RF board).~~ — SUPERSEDED 2026-08-31 (item 27):
board 4 is direct-sampling in and direct up-conversion out; neither the QSD nor
the QSE carries over. The paragraph below records why it was originally kept.** The quadrature sampling detector and
exciter — FST3253-class switch, op-amp integrators, the 4× LO divider — is the
heart of the V12 RF board and among the best-documented Tayloe implementations
anywhere, with the book deriving every component value. The analysis found no
fault with the topology; the faults were in what surrounds it (clocking and
conversion, both replaced below). Port the topology, re-enter the schematic.

**The BPF preselector (entire board).** The analysis called this the least
interesting board and the one to port wholesale — receive-side, small-signal,
proven relay-switched band-pass bank. The only change is the control interface
(isolated SPI instead of raw I²C). This is the closest thing to a direct copy
in the project.

**LPF filter topology and the SWR bridge.** The K9HZ LPF module's elliptic
filter sections and directional-coupler SWR bridge are standard, proven
designs. Component values re-derive for 100 W (T94-2/T106-2 cores, 500 V C0G
capacitors, relay contact ratings), but the topology and the AD7991-based
measurement approach port directly — Phoenix's SWR calibration code already
matches it.

**The 100 W PA lineage.** The K9HZ 20 W and 100 W amplifier modules establish
the push-pull LDMOS pattern, the bias arrangement, and the T/R switching the
community already builds. Kestrel's PA (RD70HVF1C pair at 13.8 V) is a
component-level redesign on that pattern rather than a new invention.

**Power sequencing concept.** The T41's ATTiny85 soft-power block — hold power
until the processor confirms it has saved state — is exactly the supervisor
behavior board 8 needs. The concept ports; the implementation grows up
(the RP2350 supervises, and the thing being waited for is a Linux halt).

**The experimenter's form factor itself.** 100 × 100 mm module grid, one
function per board, boards swappable. This is the T41's best idea and Kestrel
keeps it deliberately, so that a T41 builder looking at Kestrel sees a
familiar shape.

#### Reused as reference designs

**Front panel arrangement** — G0ORX's MCP23017-based encoder/button matrix
informs board 7, but wired to the RP2350 so debounce stays deterministic.

**Si5351 clocking** — kept for revision A (with the TCXO fix below) because
Phoenix's driver logic, dual-VFO scheme, and calibration all assume it, and
one revision should not change the synthesizer *and* the converter *and* the
compute platform simultaneously.

#### From the wider open-source world (not T41)

Two other permissive open-source licenses appear below: the Berkeley
Software Distribution (BSD) license and the Massachusetts Institute of
Technology (MIT) license, both of which — unlike the GPL above — let
Kestrel use the code without requiring Kestrel itself to be released
under the same license.

- **Pico SDK** (BSD) — the RP2350 firmware foundation; Programmable I/O
  (PIO — the RP2350's hardware for generating precise, custom signal timing
  without using CPU cycles) I²S examples exist.
- **OpenAudio_ArduinoLibrary** (MIT-style) — not linked, but its float
  implementations of automatic gain control (AGC) and filters are a
  reference during the DSP port.
- **StateSmith** (MIT) — same generator Phoenix uses; emits C natively, the
  form both Phoenix and Kestrel consume.
- **Qt 6 / QML** — the UI framework, radio and desktop alike (see the
  language decision).
- **KiCad 9** — same toolchain as the T41 community, so Kestrel's boards
  remain forkable by the same people.

---

### Part 2 — What must be designed from the ground up

Each item traces to a specific weakness in the analysis.

**1. The compute carrier (board 5) — the big one.**
Nothing like it exists in the T41 world: CM5 socket and power tree, embedded
MultiMediaCard (eMMC — the CM5's onboard flash storage), RP2350 with PIO
fanned to four time-division multiplexing (TDM — carrying several audio
streams over one set of wires by giving each a time slice) streams, the
62.5 MHz SPI sample link, USB-C gadget port, and a shield can over the whole
module. Six layers, controlled impedance, double-data-rate (DDR — a memory
technology, referring here to the CM5's high-speed RAM traces)-adjacent
routing rules. This board is ~half the new-design
effort and it directly implements the analysis's two biggest fixes: display
off the DSP processor, and compute split at the determinism boundary.
*It is also the board that de-risks first and cheapest — a Pi 5 plus an I²S
breakout emulates it for $150 before any copper is poured.*

**2. The isolation barrier and grounding scheme.**
The T41 has no equivalent because the T41 never put a 2.4 GHz SoC inside a
high-frequency (HF — the 3–30 MHz radio band this project covers most of, per
the "160 m–6 m" range in the title) receiver. ADuM-class isolators as the only
crossing, separate ground pours
joined at one point, LDO-post-regulated analog rails, fixed-frequency
switchers with spread-spectrum off, feedthroughs on every conductor leaving
the shielded volume. This is new *analysis* work as much as new layout — plan
switcher harmonics out of band, budget a board spin for what the first
receiver hears.

**3. The RP2350 sample-transport and protection design.**
PIO programs for four simultaneous I²S/TDM streams, the DMA double-buffering
into 2048-sample blocks, the SPI frame protocol to the CM5, and the hardware
trip latch (SWR/over-current/over-temperature) that works with the CM5 absent.
The Pico SDK provides primitives; the architecture is Kestrel's own.

**4. The codec placement and conversion chain.**
~~PCM1804 in, PCM1794 out~~ — **superseded 2026-08-31 (item 27): a
direct-sampling ADC in and an AD9744 out, both behind board 4's FPGA** — on the
*analog* side of the barrier, clocked from the TCXO domain. The placement
argument below is unaffected and is the part that mattered. The T41 puts conversion next to the Teensy; Kestrel putting it
next to the detector is a new layout problem (and fixes analysis weakness #3).

**5. The 13.8 V / 23 A power architecture (board 8).**
The T41's power handling is modest; 23 A through a chassis near a microvolt
receiver is a new magnetic-layout problem: star topology, heavy copper on its
own connector, the supervisor handshake, reverse-polarity and over-voltage
protection at current.

**6. The display path.**
DSI to a 1024 × 600 panel with GPU composition — no T41 precedent (the RA8875
is the thing being escaped). Board 6 is trivial electrically; the new work is
software (below).

**7. The interface specification.**
The written contract between boards 4 and 5 — I/Q frames over SPI, control
over UART, defined power pinout. No T41 analogue exists, and it is what makes
the direct-sampling Rev B front end and the future QRP compute board
one-board swaps. Cheap to write, expensive to skip.

---

### Part 3 — How the software gets written

#### What transfers from Phoenix, and in what form

| Asset | Form it transfers in | Effort |
|---|---|---|
| ModeSm, UISm, 3 calibration state machines (SMs) | **Same .drawio files and same generated C** | Near zero |
| DSP chain (~4,700 lines) | **Port.** Already compiles on x86 via the test suite's `arm_functions.c` shims; on the A76, CMSIS-DSP's NEON build keeps the same `arm_*` API | Medium — mostly build system and profiling |
| CAT (862 lines + 133 tests) | **Near-verbatim port** | Small |
| 657 GoogleTest cases | Already CMake + GoogleTest on desktop — **ports with the code** | Small–medium |
| SDL simulator (1,800 lines) | Seed for the Kestrel desktop simulator | Small |
| 8 golden I/Q vector sets (~550 KB) | Data, unchanged | Trivial |
| Calibration math, band tables, tone tables | Code and data, ported | Small |

What is genuinely new: the `hal/` implementations for the new boards, the
RP2350 firmware, the Qt/QML UI (replacing the RA8875 drawing code, which is
the one large part of Phoenix deliberately *not* wanted), storage on
nlohmann/json, and the real-time thread plumbing. The GPL is no obstacle in
either direction — Phoenix and Kestrel share the same license, as does FFTW.

#### The order of work

> **SUPERSEDED for whole-project sequencing (2026-08-31).** The phase
> sequence below was written at project founding and predates the CM5 IO
> Board pivot, the board 5/8 schematic-and-layout restart, and the twelve
> features committed 2026-08-31. **The authoritative order of work is now
> `docs/internal/design/kestrel-work-order.md`.** Two corrections matter
> most: this section's *"Boards 5+8 first"* is right for **bring-up** but
> backwards for **design** (they are the hub boards — seven of their
> board-to-board connections are blocked on boards not yet designed), and
> the Phase 0 gate below was never executed. What remains valid here is the
> **software** track's internal logic (Phases 0-6), which the work order
> keeps intact inside its Stage E.

**Phase 0 — the spike proves the premise (~2 weekends, $150).**
Build Phoenix's receive chain for `linux-arm64` on a Pi 5 — the code already
compiles on desktop, so this is a build-system exercise plus an I²S input.
Feed it the golden vectors; require matching output. Then 24 hours of
block-time histogram under `SCHED_FIFO` + `isolcpus`. The question is no
longer "can the language hold the deadline" — it is "how much jitter does
Linux on the CM5 actually have." **Gate: p99.9 < 5 ms over 24 h, or the
architecture goes back to the drawing board before any board exists.**

**Phase 1 — the contracts.**
`core/` (types, band plan, events) and `hal/` (abstract interfaces only:
`IRfBoard`, `IBpfBoard`, `ILpfBoard`, `ICodec`, `IFrontPanel`,
`IPaController`). Written before any implementation, reviewed against the
board-4/5 interface spec so software contracts and hardware connectors say the
same thing. This is the step the T41 mainline never took, and its absence is
why the forks diverged — the contract *is* the consolidation mechanism.

**Phase 2 — the simulated radio, before any hardware.**
The simulated HAL (synthetic I/Q sources: single tone, two-tone, band noise,
recorded off-air — seeded from Phoenix's SDL simulator), the same generated
state machines, and the Qt/QML UI running on Windows. The result is Phoenix's
simulator promoted to *primary development target*: the whole radio — tuning,
modes, menus, calibration screens — works on the desktop while the boards are
still in layout. UI development never waits for hardware; hardware bring-up
never waits for UI.

**Phase 3 — DSP kernels against the answer key.**
Port kernels in Phoenix's chain order, each landing with a golden-comparison
test at the same tap point Phoenix's `SaveData` calls mark, running under
ASan/UBSan in CI. CMSIS-DSP's NEON build keeps the `arm_*` API, so most
kernels port with their calls intact; profile on the A76 and hand-vectorize
only where measurement says so. The FFT is FFTW3 single-precision — GPL like
the project, no FFT authoring. Google Benchmark gates per-kernel budgets so
the 10.67 ms block budget is enforced kernel-by-kernel, not discovered at
integration.

**Phase 4 — RP2350 firmware, in parallel with Phase 3.**
Plain C, Pico SDK, deliberately dull: PIO TDM in/out, DMA double-buffering,
the SPI block protocol, keyer, T/R sequencer, trip latch. Its own small test
story: loopback fixtures on a Pico 2 dev board, a logic analyzer on the
sequencing (bias after relay, drop before release), and a soak against a
signal generator. **Nothing in this firmware may wait on the CM5** — the link
timeout drops to receive, and that behavior is tested by unplugging the SPI
cable mid-transmit.

**Phase 5 — hardware bring-up, one board at a time.**
Boards 5+8 first (does it boot, does the link run at rate, does shutdown
handshake). Then board 4 receive-only — and here the phases converge:
`Kestrel.Hal.Hardware` implements the same interfaces the simulator
implements, so the UI, DSP, and state machines that have been running for
months on synthetic I/Q now run on real I/Q *unchanged*. Bring-up debugging
narrows to "the HAL implementation and the physics," because everything above
the HAL is already tested. Boards 3, 7, 6 make it a usable receiver — operate
it for a month before transmitting. Board 2, then board 1, with the PA driven
from a bench generator into a dummy load before it ever meets the exciter.

**Phase 6 — close the loop with Phoenix's discipline.**
CI on every push: the ported GoogleTest suite, golden comparisons, ASan/UBSan
runs, kernel benchmarks, plus an on-target nightly on a CM5 dev jig streaming
recorded I/Q and checking block-time percentiles. The analysis criticized the
T41 world for having tests in only one fork and CI in none; Kestrel starts
with both.

#### External control: two layers, one already decided

The question "should Kestrel have something like Icom's CI-V
('Communication Interface V,' Icom's late-1980s single-wire binary
control bus)?" has a two-layer answer, and the layers must not be
confused:

**Layer 1 — standard rig control: Kenwood TS-480 emulation, already
decided, deliberately not invented here.** Phoenix's CAT layer (862
lines, 133 tests, in the transfer table above) presents the radio as a
Kenwood TS-480 over the USB-C CAT port. Every program a ham actually
runs — WSJT-X, fldigi, N1MM, anything on hamlib/flrig — has a mature
TS-480 driver, so the ecosystem works on day one with zero driver
development. Cloning CI-V instead would buy nothing (its value is the
Icom ecosystem expecting specific Icom models), and inventing a novel
protocol for this layer would repeat the community-compatibility mistake
this chapter's language decision exists to avoid. With Ethernet
committed (Chapter 8), the same TS-480 byte stream exposed on a TCP
port yields network CAT for free — a configuration line, not a feature
build, and no proprietary client software (compare the IC-7300MK2's
LAN remote, which requires Icom's paid Windows application). The
accessory-bus role CI-V also plays is covered the same way: amplifiers
and tuners poll CAT ports as standard practice.

**Layer 2 — the Kestrel-native API: developed here, as a network
protocol, when its features arrive.** TS-480 has no vocabulary for
spectrum/waterfall streaming to a remote console, I/Q recording control,
calibration procedures, noise-reduction selection, RP2350 telemetry, or
multi-client console sessions. That layer is Kestrel's own — and because
the radio has Linux and Ethernet, it is a **network API, not a serial
protocol** (an option the CI-V era never had): a TCP control channel
carrying JSON messages (nlohmann/json is already in the stack;
human-readable, versioned from day one, debuggable with `netcat`), plus
a separate binary streaming channel for spectrum and I/Q framed with
the same discipline as the interface spec's sample blocks — sequence
numbers, CRC, drop-don't-stall. Precedents to follow: FlexRadio's
SmartSDR API and the openHPSDR protocol (TCP control + framed binary
streams). Per the house pattern, the protocol is **written as a
contract before it is implemented** — it is a Chapter-6-class document,
and it is post-first-light work: nothing about the radio working
depends on it.

**One requirement added to that contract now (2026-08-19): the API
also speaks KISS-TCP** — the standard terminal-node-controller
protocol every packet application already understands. Paired with a
software TNC (Direwolf-class, running on the CM5 — route 1 of the
digital-mode data path), this makes Kestrel a native HF packet/APRS
radio with no soundcard cabling and no adapter hardware, and it means
**APRS-Command connects to Kestrel directly** — the user's own APRS
application and this radio meet over one TCP socket. Costs a line in
the contract today and a post-first-light software task; buys an
entire operating mode and a cross-project integration.

**A second requirement, added the same day: the API carries receive and
transmit audio, not only spectrum and I/Q.** The streaming channel was
specified for spectrum and I/Q; audio was left implied. Making it
explicit is what completes the "serve a second computer" story: the USB
gadget serves one machine over a cable, and **every additional machine
is served over the network** — control by CAT-over-TCP (already free),
audio by this channel, both with the same framing discipline (sequence
numbers, cyclic redundancy check, drop-don't-stall — a late audio
packet is dropped, never allowed to stall the pipeline). The practical
result: a logging computer in the shack, a digital-modes laptop on the
bench, and a remote console over the network can coexist without any of
them needing the one USB cable. Post-first-light, like the rest of the
native API — but specified now so the contract is written once.

**A real candidate client, surveyed 2026-08-19:** the user's own
IcomRigControl application — a mature, ~20,000-line rig-control program
built for Icom radios — was checked for portability to Kestrel. Full
findings in
[IcomRigControl → Kestrel: A Real Integration Path](../published/icomrigcontrol-kestrel-integration.pdf).
Headline: no drop-in port (it has no existing rig abstraction to plug
into), but most of its codebase is radio-agnostic and reusable, and its
`WebRemoteServer` component — a browser remote-control surface built
independently, before this API existed — already speaks a JSON-plus-
binary-audio wire protocol close enough to this one that it reads as
the same design problem solved twice. **Recommendation carried into
this contract's eventual detail pass**: check field naming against
`WebRemoteServer`'s existing schema
(`freq`/`mode`/`ptt`/`s`/`power`/`swr`/`alc`/`volts`/`amps`) before
inventing new names — alignment costs nothing now and turns a
20,000-line existing application into a working Kestrel client with no
duplicated protocol design.

#### The post-first-light software backlog (committed as scope, 2026-08-19)

Recorded so these ship as features rather than surviving as folklore —
none touches hardware, none blocks Phases 0–5:

- **Voice keyer and CW memory keyer** — contest-standard message
  memories, keyed from board 7's buttons and CAT.
- **RX/TX audio and I/Q recording** — the NVMe socket's stated purpose,
  now a committed feature rather than a capability; its RAM-ring
  "time machine" variant is now un-gated by the 16 GB RAM decision
  (2026-08-19; open item 8 closed).
- **Battery telemetry page** — supply volts, amps, and session
  watt-hours surfaced in the UI from board 8's existing protection
  sensors, turning the engineering analyses' receive-power budget into
  a live field instrument ("4.2 hours left at this rate"). One
  requirement rides on board 8: the current-sense placement serves
  measurement as well as protection — recorded in Chapter 9's
  requirements.
- **Waterfall persistence and recall** — spectrum history tools on the
  GPU's idle budget.

#### The internal antenna tuner — board 9, committed 2026-08-19

The one operator-facing gap left against the commercial rigs Kestrel
benchmarks itself against: an IC-7300 or FT-891 has an internal antenna
tuning unit (ATU), and a field radio lives on compromise antennas. The
decision, made now because a tuner claims **enclosure volume, a board
slot, and a front-panel control** — all can't-patch-in-later resources:
**Kestrel gets an internal ATU as board 9.** The eight-board set becomes
nine (the partitioning review, decision-audit queue item 2, inherits
board 9 in its scope).

The envelope committed now; the detail pass later:

- **Architecture:** relay-switched L-network with binary-weighted
  inductor and capacitor banks — the **N7DDC ATU-100 open-source
  precedent**, proven at exactly this power class and squarely inside
  the buildability rule (relays and hand-wound toroids, the skill the
  BPF/LPF winding tables already assume).
- **Position:** between board 2's SWR bridge and the antenna connector,
  so the bridge measures the *unmatched* condition the tuning algorithm
  needs, and the protection foldback keeps seeing truth. Bypass relay
  default — the tuner out of circuit contributes nothing but two relay
  contacts.
- **Matching range, stated honestly:** internal tuners are 3:1-class
  devices (the IC-7300's is), not substitutes for a wide-range external
  unit. The requirement is **3:1 guaranteed at 100 W across 160 m–6 m**,
  wider accepted where the L/C banks reach at reduced power; the
  published spec says so plainly rather than implying an MFJ-993 in a
  drawer.
- **Control split, per the house rule:** the tuning *algorithm* (an
  SWR-minimizing search, seconds long, run against a low-power carrier)
  is CM5 software — soft real time, exactly its kind of job. But relay
  actuation is **gated by the RP2350**: relays never switch above a
  power threshold the RP2350 enforces from telemetry it already owns —
  hot-switching an L-network at 100 W welds contacts, and contact
  protection is a protection path, which the CM5 may request and never
  command. Same argument as the amplifier key, applied to twelve more
  relays.
- **Tuner memories are software:** per-frequency solutions stored and
  recalled by the VFO (the radio always knows its frequency to GPS
  accuracy), so the relay-clatter search runs once per antenna per
  band segment, not once per QSO.
- **Front panel:** one of board 7's eighteen keys becomes TUNE — a
  mapping decision, no hardware change.
- **Enclosure:** board 9's volume joins the depth figures the Par-Metal
  quote is waiting on (E1's list grows by one line). No new chassis
  penetrations — the tuner lives between existing connectors.
- **External-tuner bypass, made a stated requirement (owner request,
  2026-08-29):** the operator must be able to run an external tuner
  (an LDG-class unit named as the example) instead of board 9. The
  hardware already gets this for free — single rear antenna
  connector, no new penetration, and the existing bypass relay
  already routes straight through with nothing but its own two
  contacts in the path, so an external tuner patches in exactly the
  way it would on any radio with an internal ATU: inline between
  Kestrel's antenna jack and the real feedline, board 9 held in
  bypass. What was missing is the *firmware* half, now specified:
  **a persistent, operator-selected "External Tuner" mode**, not just
  the transient idle-bypass state — it must survive band changes and
  power cycles, and while it's active the TUNE key must never let
  board 9's relays actuate. The same key should still do something
  useful: **repurposed to key the existing low-power test-carrier
  capability** already required for board 9's own tuning algorithm
  (§ above — "run against a low-power carrier") so an external
  tuner's own tune cycle gets a proper assisted trigger instead of
  the operator having to turn down power and key manually. The mode
  should be shown on the display whenever active, the same discipline
  as every other state that changes what a key press does.

Open questions filed for the board 9 detail pass: exact L/C bank values
and relay selection (100 W-rated, hand-solderable), the board 2 ↔ 9
interface (likely two coax jumpers and an I²C or SPI control run),
whether K9HZ's in-progress ATU design lands in time to be evaluated
against building from the ATU-100 lineage — the same
evaluate-before-designing courtesy board 1 was owed — and **new:**
whether the SWR-foldback protection's threshold needs to relax (or be
explicitly suppressed) during an assisted low-power tune cycle while
External Tuner mode is active, since a deliberately unmatched load is
exactly what the foldback logic is designed to react to.

#### Break-in, the license, and the speaker amp — committed 2026-08-19

**Full break-in (QSK) and semi break-in, both.** The operator chooses;
the radio supports each honestly. Semi break-in (a hang delay after the
last element) is what the relay-based sequencing already does. Full
QSK — hearing the band between your own dits — **can** technically be
done with relays: the IC-7300 does exactly that, switching two
mechanical T/R relays at element rate — and the result is the 7300's
best-documented CW complaint: audible relay clatter at every dit
(the putty-mod cottage industry exists for a reason) and mechanical
wear accumulating in the millions of cycles at speed. **Kestrel
chooses PIN-diode receive-path switching instead — microseconds,
silent, and wear-free** — which makes its QSK better than the
benchmark's, not merely present. (Corrected 2026-08-19 from an earlier
"cannot be done with relays" overstatement, after checking the 7300's
actual mechanism.) The commitment and its consequences,
named: board 2's T/R architecture becomes a **hybrid** — relays select
band and antenna and stay put for the whole transmission, while a
PIN-diode network does the element-rate receive-path switching, which
is how every serious QSK design at this power class works. This is a
genuine addition to the bought-board plan (the K9HZ LPF/T/R carrier is
relay-only), so it lands as a first-class requirement on the board 2
detail pass: PIN stack selection and bias supply (fast switching at
100 W needs real reverse bias), insertion loss on receive, and the
RP2350 sequencer's QSK mode (mute/unmute at element rate on core 1 —
exactly the class of timing that core exists for). One operating
honesty recorded now: **QSK with an external amplifier is limited by
the amplifier's own relays** — the radio holds the amp keyed through
a configurable hang in QSK mode rather than pretending the amp can
follow dits.

**The license, decided.** Kestrel is open source, in the lineage it
descends from: **GPLv3 for all code** (the RP2350 firmware and the C++
application — noting the ported Phoenix code's own license terms
propagate, to be read off the actual Phoenix tree on the Windows
machine and recorded, open item 15's list), and the **TAPR Open
Hardware License for the hardware designs** — the license TAPR created
for exactly this situation and proved on the openHPSDR project, the
closest thing Kestrel has to a spiritual ancestor in open SDR
hardware. Documents default to CC BY-SA 4.0 unless a review argues
otherwise. LICENSE files land in the repository ahead of any public
release; the decision is recorded now so nothing is written under an
ambiguous license from this point on.

**Scope, checked against the actual TAPR OHL text rather than
assumed (2026-08-20).** The owner asked directly: does choosing TAPR
OHL for Kestrel's own boards also cover the T41-EP and K9HZ boards this
project buys and reuses, or do their own licenses still apply? Checked
the real license text (tapr.org's official copy) rather than reason
from the license's name: §1.4 states the Agreement applies only to
*"Documentation which contains a notice stating it is subject to the
TAPR Open Hardware License"* — i.e., only what its own rights-holder
actually marks with it. §1.6 additionally excludes software/firmware
from the hardware license's own scope, confirming the GPLv3/TAPR split
above is correct and not overlapping. **No license can reach out and
cover a separate party's own copyrighted work just by being used
alongside it** — the same principle as a GPL project not relicensing a
proprietary library it happens to call. So: three separate license
situations exist inside one project, not one project-wide license.

1. **Kestrel's own new boards** (1, 5, 6, 8, 9, and anything else
   designed from scratch) — TAPR OHL, as decided above.
2. **T41-EP's original hardware** (Al Peter AC8GY and Dr. Jack Purdum
   W8TEE) — checked the actual hardware-files repository
   ([peterbmarks/T41-EP-SDT](https://github.com/peterbmarks/T41-EP-SDT),
   sourced from the authors' own groups.io distribution), not a
   downstream reseller's claim: its real `LICENSE.txt` is
   **"Freeware"** — noncommercial use is fine, commercial use needs
   written permission from Purdum and Peter directly. One kit reseller's
   README ([ai6ym/t41](https://github.com/ai6ym/t41)) separately claims
   T41-EP hardware is "licensed under TAPR OHL" — that claim could not
   be traced to anything the original authors themselves wrote, so it
   is **flagged as unconfirmed, not repeated as fact here**.
3. **Bill K9HZ's boards** — no formal license file exists in his repos
   (confirmed again 2026-08-20; `DRWJSCHMIDT/T41`'s root carries no
   `LICENSE`). Just the informal notice already on record
   (`NOTE_ON_COPYRIGHT.pdf`, entry (s)): commercial use draws legal
   action, personal use is unaddressed either way.

**What this means in practice, extending the pattern already recorded
for Bill's boards to T41-EP's original hardware too:** buying a bare
board and populating it yourself doesn't trigger any of this — nothing
is being redistributed, just built from a purchased PCB. The question
only becomes live if Kestrel ever **republishes modified design files**
derived from T41-EP's or K9HZ's own work. At that point their original
terms bind that specific derivative regardless of what license the rest
of the Kestrel repository carries, and republishing needs their actual
written permission first — Purdum/Peter for anything derived from
original T41-EP files, Bill for anything derived from his.

**The internal speaker amplifier, assigned a home.** The codec drives
headphones; the internal speaker needs its own watt or two, and until
now that amplifier belonged to no board. Assigned: **board 4's detail
pass**, in the analog domain beside the codec, with two requirements
that follow the house rules — **class-AB, not class-D** (a class-D
speaker amp is a switching converter feeding an unshielded coil,
i.e., a birdie generator with a wire antenna, in the analog
compartment; the watt of efficiency it saves is not worth a row in
E3), and muted by the sequencer during transmit and by headphone
insertion. The speaker's leads already have their penetration-schedule
treatment; now the thing driving them exists.

#### The three rules that hold it together

1. **The HAL is the law.** Nothing above it knows whether I/Q came from a
   PCM1804 or a synthesizer. This is what makes the desktop radio real, the
   Rev B front end a swap, and the fork disease structurally impossible.
2. **Phoenix is the oracle.** Every DSP kernel, the keyer timing, the CAT
   responses, the calibration convergence — all verified against Phoenix's
   vectors and tests, not against intuition. Disagreements with the oracle are
   bugs until proven improvements, and proven improvements get new golden
   vectors checked in.
3. **The audio path never allocates.** Pre-allocated buffers, no `new` below
   the UI layer, enforced by review and by ASan/UBSan + `-Wall -Werror` in
   CI. Same discipline the C# plan had; different enforcement mechanism.

---

### The honest cost accounting

| | Reused | New |
|---|---|---|
| **Hardware** | ~~Tayloe core~~ *(dropped — item 27)*, BPF board, LPF+SWR topology, ~~PA pattern~~ *(board 1 is Kestrel's own design — item 8)*, power-sequencing concept, form factor | Compute carrier, isolation/grounding scheme, RP2350 transport+protection, codec placement, 23 A power board, display path, interface spec |
| **Software** | State machines (same generated code), DSP chain (ported), CAT (ported), 657 tests (ported), simulator (seeded), vectors, calibration math, band data | HAL implementations, RP2350 firmware, Qt/QML UI, storage, RT thread plumbing |

The reuse column is why this is a one-to-two-person project instead of a
five-person one. The new column is concentrated where the analysis said the
T41's limits are — compute, conversion, and the boundary between them — which
is exactly where new work *should* be spent.

## Chapter 5 — Buildable on a Ham's Bench, Not a Factory Floor

*A standing constraint that governs every hardware decision from this point in the document onward, and the story of the one time it was checked too late.*

### In a nutshell

Kestrel is a **kit** — bare boards plus a BOM, assembled by amateurs at
home, the same model as the T41 community it descends from (Chapter 1).
Every hardware decision downstream of this chapter is constrained by
that, not just by cost. When a buildability constraint and a
marginally-better engineering choice conflict, **the constraint wins.** A
slightly worse S-parameter with a buildable shield beats a better one
nobody can assemble.

### The rule, stated in full

> **REVERSED IN PART — decision-audit item 19 (2026-08-31).** The first bullet
> below is the **pre-reversal** rule and no longer binds part selection. Kestrel
> is now primarily the owner's own radio, shared openly, not primarily a kit;
> **fine-pitch packages are selected on merit and placed by fab PCBA.** The
> authoritative current statement lives in `CLAUDE.md` ("Buildable on a ham's
> bench — with the fab house doing the fine work") and is deliberately **not**
> restated here, so there is only one copy to go stale. Every *other* bullet in
> this section — bought shielding hardware, bought enclosure finish, hobbyist
> enclosure construction, and the ham-shack test-equipment cap — **still binds,
> unchanged.**

- ~~**No reflow oven, pick-and-place, or wave solder required.** Hot-air
  rework is fine to *assume the builder might have* (common in the T41
  world), but never *require*. Package choice follows: prefer through-hole
  and hand-solderable SMD (SOIC, TSSOP, 0805 and larger) on every board
  the builder populates. QFN/BGA are only acceptable pre-assembled onto a
  module the builder sockets or plugs in — the CM5 is the model for this,
  not a precedent for hand-soldering fine-pitch parts (see Chapter 8's
  Pico-2-module decision for the RP2350, made for exactly this reason).~~
  **Superseded — see the callout above.**
- **RF shielding uses off-the-shelf hardware, not fabrication skill.**
  Board-level SMT shield cans (stamped fence + snap-on lid) solder in the
  same pass as everything else and need zero soldering skill for the
  lid — use these, not a hand-soldered continuous fence seam. Same logic
  for gasket material (conductive fabric-over-foam tape, cut to length)
  and finger stock (purchased by the strip, cut and screwed down) — buy
  the part, don't fabricate it.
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
- **Test equipment caps at a well-equipped ham shack.** Multimeter, a
  basic scope, a signal generator, near-field probes, and a tinySA-class
  spectrum analyzer (~$150 total, per Chapter 7's verification protocol) —
  never design a bring-up step that assumes a VNA, a precision power
  meter, or a calibration lab.
- **Every board must be assemblable from a Mouser/DigiKey BOM by hand.**
  Ordering SMT assembly from a fab house for the fiddly parts is a
  builder's *option*, the way it already is in the T41 world — never the
  only path.

### The one time this got checked too late

This rule exists in writing because it was violated, unintentionally, in
an earlier draft of Chapter 7 — worth telling honestly rather than
quietly editing away, because the failure mode is instructive. The EMC
and shielding design's first draft specified the board-5 digital-island
shield as a "soldered fence" seam, called for "conductive chromate
finish" on chassis mating surfaces with masked anodizing on custom
panels, and listed die-cast as a real enclosure-construction option. All
three assume manufacturer-grade fabrication — a hand-soldered continuous
RF-tight seam, a plating-shop chemical process, and production-volume
tooling — none of which belong on a kit builder's bench. The fix, once
caught, was not just a wording change: the shield can became a **stock
SMT part** that is both more buildable *and* better sealed than a
hand-soldered fence (§7 below), the chassis bond leans on gasket tape
instead of requiring plated surfaces, and die-cast was dropped outright.
Chapter 7 carries the corrected version; this chapter exists so the next
board design doesn't repeat the mistake.

The lesson generalizes: **a document can read as technically excellent
and still fail this constraint**, because "best EMC practice" and
"buildable by one person with an iron" are not the same checklist, and
nothing forces a writer — human or otherwise — to run both
automatically. Every chapter from here on has been checked against this
rule explicitly, not assumed to pass by virtue of being well-reasoned.

## Chapter 6 — The Compute–RF Interface Contract

*The two frozen seams of the Kestrel architecture: the board 4 ↔ board 5 isolation-barrier connector, and the CM5 ↔ RP2350 sample-and-control link. Rev 0.1 draft — written before any hardware, to be reviewed against the Phase 1 `hal/` contracts and frozen before board layout begins. August 2026.*

### In a nutshell

Kestrel's portability promise — "the QRP variant is a board swap, not a
redesign" — only holds if the boundary between compute and RF is a **written
contract** rather than whatever the first layout happened to route. This
document is that contract. It defines two interfaces:

- **Interface A** — the physical connector between board 4 (RF + codec) and
  board 5 (compute carrier). It carries **digital audio (I²S/TDM) through
  isolators, an isolated control bus, and one isolated supply rail — and
  nothing else**. No analog crosses it. No shared ground crosses it.
- **Interface B** — the link between the CM5 and the RP2350 on board 5:
  **I/Q sample blocks over SPI, control and telemetry over UART**. This is
  the seam that makes the SoC replaceable; it is also the seam the software's
  `hal_hw/` layer implements against.

The one iron rule inherited from the architecture study: **samples cross
these interfaces; transmit timing never does.** Every message the CM5 can
send is advisory. The RP2350 sequences, protects, and — if the link dies
mid-transmit — drops to receive on its own authority.

Everything in this document marked **[PROPOSED]** is a concrete starting
value chosen so that Phase 1 code and board 5 layout can begin; it may move
during bring-up. Everything marked **[FROZEN]** comes from the architecture
study and does not move without a revision of that study. Unresolved items
live in the Open Questions table at the end, not silently in the prose.

**Ratification status (2026-08-28):** the owner approved the layout
ratification memo, so every [PROPOSED] value in this chapter that the
boards 5/8 schematics realize — the §2.2 line set, the §2.4 control
bus, the §3.1/§3.2 link assignments, and the Q1 pin map — now has a
drawn, ERC-verified, ratified realization on the sheets. The tags stay
as history of what was a proposal, but changing one of these values now
costs a schematic revision and (after fabrication) a board respin, not
a paragraph edit. Bring-up remains the final arbiter for the tunable
values (SPI clock rate, UART baud) that don't move copper.

### 1. Why this seam is written down

The T41 project analysis found that the T41 world fractured because its
boundaries lived in layouts and folklore instead of documents: every fork
re-derived what the last one meant. Kestrel's build strategy makes the
opposite bet — Phase 1 writes the software contracts (`IRfBoard`, `ICodec`,
…) **reviewed against this document**, so the software interface and the
copper interface are provably the same thing.

Two future events this document must survive:

1. **The Rev B front end.** Direct sampling replaces board 4 with an
   ADC-plus-FPGA board. Interface B is untouched — the CM5 still receives
   decimated complex I/Q blocks over SPI. Interface A changes (an FPGA
   speaks a different stream than a PCM1804), which is why A and B are
   specified separately instead of as one lump.
2. **The QRP variant.** A different SoC means a new board 5. Everything
   upstream survives if and only if board 5's edges — Interface A on one
   side, and the board 6/7/8 connectors on the other — are the only things
   a new compute board must reproduce.

### 2. Interface A — the isolation-barrier connector (board 4 ↔ board 5)

#### 2.1 What the barrier is for **[FROZEN]**

The ADC and digital-to-analog converter (DAC) live on the **analog side** of the barrier, centimeters from
the antenna-side front end (~~the Tayloe detector~~ — now the direct-sampling
input stage, item 27). Only digital signals cross to the compute board, through
ADuM-class digital isolators, so the receiver front end never shares a ground
with a 2.4 GHz quad-core SoC. This is the single biggest EMC decision in the
project; the connector exists to enforce it mechanically.

Consequences, stated as rules:

- **No analog signal crosses the connector.** Not audio, not AGC, not a
  reference voltage. If a future feature wants one, it is digitized on the
  analog side first.
- **No common ground crosses the connector.** The isolators' two sides are
  powered from opposite sides of the barrier; the only "return" pins are the
  isolated-domain grounds for the supply defined in §2.4.
- **The connector is shielded FFC** (flat flexible cable), per the
  architecture study's interconnect plan. **[FROZEN]** Exact pin count and
  FFC pitch are open (Q1).

#### 2.2 Audio streams **[PROPOSED]**

Four logical streams cross the barrier, matching the four PIO-clocked
I²S/TDM streams the RP2350 was chosen for. The table below uses the
standard radio shorthand RX (receive) and TX (transmit):

> **SUPERSEDED IN PART — decision-audit item 27 (2026-08-31).** The two I/Q rows
> below describe the *pre-DUC* board 4. Board 4 is now a **full DDC/DUC design**:
> the ADC and DAC live behind the FPGA, and Interface A carries **baseband I/Q to
> and from the FPGA, not I²S to and from converters**. The two codec rows are
> unaffected — the NAU88C22 survived item 27 and still serves mic, speaker,
> headphones and the DATA jack. **Open consequence for B3:** the BCLK rationale
> below ("one bit clock serves both domains — 192 kHz × 64 and 48 kHz × 256
> are the same 12.288 MHz") was a *converter* coincidence. The FPGA side no longer
> has to honor it, so the shared-clock argument must be re-derived rather than
> inherited. Rows kept as written for the record; **B3 replaces this table.**

| Stream | Direction | Converter (Rev A, superseded) | Rate | Width |
|---|---|---|---|---|
| ~~RX I/Q~~ | board 4 → 5 | ~~PCM1804 stereo ADC~~ — now DDC output from the FPGA | 192 kHz | 24-bit |
| ~~TX I/Q~~ | board 5 → 4 | ~~PCM1794 stereo DAC~~ — now DUC input to the FPGA (AD9744 beyond it) | 192 kHz | 24-bit |
| Mic | board 4 → 5 | audio codec ADC (Q2) | 48 kHz | 24-bit |
| Speaker / phones | board 5 → 4 | audio codec DAC (Q2) | 48 kHz | 24-bit |

Physical lines crossing the barrier for these streams:

| Line | Direction | Purpose |
|---|---|---|
| BCLK | 4 → 5 | Bit clock, common to all streams |
| FSYNC | 4 → 5 | Frame sync (LRCLK) |
| SD_RX | 4 → 5 | Serial data: RX I/Q (+ mic as TDM slot, Q2) |
| SD_TX | 5 → 4 | Serial data: TX I/Q (+ speaker as TDM slot, Q2) |
| RESET_n | 5 → 4 | Codec/synthesizer hardware reset, active low |

~~Whether mic and speaker ride as extra TDM slots or separate lines~~ —
**resolved 2026-08-18 by the isolation-barrier review
(`isolation-barrier-review.md`), and not the way Q2's framing assumed:
the PCM1804/PCM1794 are plain stereo converters with no TDM slot
capability, so the I/Q paths were never shareable.** The plan is
per-converter data lines plus the codec's own in/out pair — ten logic
channels and the isolated rail, with one shared 12.288 MHz bit clock
serving both the 192 kHz and 48 kHz domains (192 k × 64 = 48 k × 256).
Full channel table and isolator budget in the review document.

**Second receiver: planned (promoted from provisioned, 2026-08-19).**
The second-receiver thread ran through the record in three places since
day one — the T41-Second-receiver-adapter on the K9HZ board order, the
second-VFO Si5351 daughterboard, and Chapter 3's explicit reservation of
CM5 headroom — and stood as *interface provisioning only*, gated on
reference-T41 bench experiments before Kestrel committed to building
one. **The user has now committed to it directly**, and for a reason
worth recording: a second, fully independent receiver is the IC-7610's
own headline feature (Chapter 3's IC-7610 comparison), and closing that
gap is a stated project goal. The interface consequence, recorded so
Q2 could not accidentally foreclose it and **corrected 2026-08-18 by
the isolation-barrier review**: the original "spare TDM slot, zero
pins" framing died once the PCM1804 turned out to have no TDM slot
mode. The reservation as it truly is: **one reserved isolator-channel
position and one reserved FFC conductor (SD_RX2)** — a second converter (~~PCM1804~~ — post-item-27, a second direct-sampling ADC
feeding a second DDC channel)
drives its own data line, PIO capacity already covered by the reserved
PIO 2 block, the SPI link has bandwidth to spare (a second 192 kHz I/Q
stream adds ~12 Mb/s against a 62.5 MHz full-duplex link). Cost when
populated: one pin and roughly $1.50 of isolator silicon.

What it buys: **diversity reception** (two antennas, phase-combined —
including the noise-cancelling configuration, which points a second
antenna at a local noise source and subtracts it, via the RX
antenna-loop input already committed for exactly this), split/pileup
monitoring, and dual-band watch — the same use cases the IC-7610 sells
its second receiver on. **What stays open, honestly** *(restated 2026-08-31 for item 27)*: a
second **direct-sampling ADC** and its own front end — or a second DDC
channel off the existing ADC where a second *antenna* is not required
— plus the DSP combining work, are real board 4 design and firmware
effort, not yet specified — the reference-T41
adapter experiments (already ordered) now inform *how* the second
receiver is built rather than *whether* it gets built. Q7 restated
accordingly.

#### 2.3 Clocking **[PROPOSED]** — the sample clock lives on the analog side

The 0.5 ppm TCXO is on board 4, disciplining the two Si5351A synthesizers.
The converters' master clock (MCLK, 256 × fs = 49.152 MHz at 192 kHz) is
generated **on board 4** from the same TCXO domain, and **board 4 masters
BCLK/FSYNC** across the barrier; the RP2350's PIO state machines *slave* to
the incoming clocks.

Why this way around: the sample clock and the VFOs must not drift against
each other (phase-coherent tuning, and Rev B's direct-sampling ADC will
demand a clean TCXO-domain clock anyway), and MCLK at 49 MHz is exactly the
kind of aggressive digital edge that should never cross the barrier — so it
doesn't. Only the ~12 MHz BCLK does.

Consequence for portability: any future board 4 must master its own
converter clocks; any future board 5 must tolerate slaving its stream
peripherals. Both are the common case for their hardware classes.

#### 2.4 Control bus and power **[PROPOSED]**

| Line | Standard | Purpose |
|---|---|---|
| SCL, SDA | I²C, 400 kHz, isolated | CM5-mastered control of board 4 devices: 2 × Si5351A, step-attenuator control, codec configuration |
| 3V3_ISO, GND_ISO | power | Board 5 supplies the barrier-side (field-side) power for the isolators sitting on board 4 |

- The I²C bus is **configuration-rate only** — nothing on it is in the
  transmit path or any protection path. Tuning the VFO is a Si5351 register
  write; that is a *frequency* change, not a *timing* one, and it is the one
  latency-tolerant control the CM5 owns directly.
- Device addressing and the attenuator control mechanism (native serial vs.
  I²C expander) follow from the **V12.8** RF board schematics once Bill's
  documentation is in hand (Q3) — corrected 2026-08-19; the attenuators
  themselves are now confirmed to be plug-in daughterboard modules rather
  than parts soldered directly to the RF board, per Bill's own document.
- Power crossing the connector is **one isolated 3.3 V rail for the isolator
  field side and nothing more**. Board 4's analog rails come from board 8
  directly and never appear on this connector. **[FROZEN in intent]**

#### 2.5 What Interface A is *not*

- Not a T/R path. The T/R sequencer, PA bias, and trip logic act through
  boards 1, 2, and 8 wiring that belongs to the RP2350 — specified with
  those boards, not here. Board 4's exciter is *enabled* as part of the
  RP2350's sequence; the mechanism (a sequenced supply or an RP2350-owned
  enable line routed outside this connector) is open (Q4).
- Not a wideband path. If Rev B needs more than audio-rate streams, it
  presents a new Interface A but the same Interface B — see §4.

### 3. Interface B — the CM5 ↔ RP2350 link

Both ends live on board 5, but this is the seam that defines the
architecture, so it is frozen as if it were a connector: **any future
compute board reproduces these two channels bit-for-bit.**

#### 3.1 Sample link: SPI **[PROPOSED values, FROZEN shape]**

The table below uses DRDY as a general-purpose input/output (GPIO — a
pin the firmware can individually read or drive) signal name, and a
cyclic redundancy check (CRC — a small checksum that detects corrupted
data) to protect each transferred block:

| Parameter | Value | Notes |
|---|---|---|
| Topology | CM5 master, RP2350 slave | CM5's SPI0, RP2350 via PIO/DMA |
| Clock | 62.5 MHz | From the architecture study |
| Transfer unit | One block per 2048-sample period (10.67 ms at 192 kHz) | |
| Duplex | Full — one transaction moves both directions | MISO: RX I/Q + mic + status. MOSI: TX I/Q + speaker + advisory state |
| Pacing | RP2350 raises DRDY (a GPIO) when its outbound block is staged; CM5 clocks the transaction | The DSP thread blocks on DRDY, not on a timer |
| Integrity | CRC32 over each direction's payload; sequence number in each header | A failed CRC drops the block and counts; it is never retried (a 10.67 ms hole is inaudible; a stall is not) |

Block layout, each direction — sized so one full-duplex transaction at
62.5 MHz takes ~2.4 ms of the 10.67 ms period:

| Field | Size | Contents |
|---|---|---|
| Header | 32 B | Magic, sequence number, sample rate code, flags, status words (§3.3) |
| I/Q payload | 16 KiB | 2048 complex samples, 24-in-32-bit, I then Q interleaved |
| Audio payload | 2 KiB | 512 samples at 48 kHz, 24-in-32-bit (mic up / speaker down) |
| CRC | 4 B | CRC32 of header + payloads |

The sample-rate code exists because **the sample rate is a runtime value**
(portability rule): the same framing carries 96/192/384 kHz with block
duration scaling accordingly; nothing in the protocol assumes 192 kHz.

#### 3.2 Control link: UART **[PROPOSED]**

| Parameter | Value |
|---|---|
| Rate, framing | 921 600 baud, 8N1 |
| Message format | Length-prefixed frames, CRC16, command/response plus unsolicited telemetry |
| Master | Either end may initiate; the CM5 configures, the RP2350 reports |

Command classes (CM5 → RP2350), all configuration or advisory:

- **Keyer**: speed (words per minute (WPM)), **key mode (straight /
  iambic A / iambic B)**, weight, paddle swap, sidetone pitch.
- **T/R timing**: relay-settle and bias-drop delays, per-band hang time.
- **Protection thresholds**: SWR trip point, over-temperature and
  over-current limits, plus *read-only* acknowledgment of a latched trip —
  clearing a trip requires operator action at the radio, and the command to
  clear it states which trip it is clearing.
- **Advisory state**: "the operator asked to transmit" (PTT via CAT or
  screen). The RP2350 treats this exactly like a PTT contact closure — it
  runs its own sequence and reports what it actually did.

Telemetry (RP2350 → CM5, unsolicited at ~10 Hz plus on-event): PTT/keying
state, forward and reflected power, SWR, PA temperature, trip events with
cause, link statistics (CRC failures, sequence gaps).

#### 3.3 The status words ride with the samples

The 32-byte SPI header (§3.1) carries a compressed copy of the latest
telemetry in every block. The DSP thread therefore always has
sample-synchronous knowledge of PTT state and trip status without ever
waiting on the UART — the UART is for configuration and logging, the SPI
header is for the audio path's view of reality.

#### 3.4 Link-loss behavior **[FROZEN]** — nothing in the RP2350 waits on the CM5

| Event | RP2350 behavior |
|---|---|
| No SPI transaction for 3 block periods (~32 ms) | If transmitting: complete the T/R sequence to **receive** and stay there. Latch a "link" flag in telemetry. |
| UART silent | No effect whatsoever. Last-written configuration persists. |
| CM5 reboot / crash / kernel stall | Identical to the above — the RP2350 cannot distinguish them and does not need to. Keyer, trips, and sequencer continue functioning as a standalone protection layer. |
| RP2350 reset | Comes up in receive, PA bias off, trips armed, default thresholds; waits for configuration. Fail-safe is *receive*, always. |

Per the build strategy, this behavior is **tested by unplugging the SPI
ribbon mid-transmit** on the bench. That test is the acceptance criterion
for this section.

### 4. What a replacement board must honor

**A new board 4** (Rev B direct sampling): may redefine Interface A entirely
(an FPGA does not speak PCM1804), but the RP2350 still presents Interface B
to the CM5 unchanged — same block framing, same status words, same UART
dialect. The software never learns the front end changed.

**A new board 5** (QRP variant, future SoC): must reproduce Interface A as
specified in §2 (slave-clocked streams, isolated I²C, one isolated rail)
and Interface B's semantics toward its own application processor. The
RP2350-class coprocessor is part of board 5 and travels with it.

**The software contract** (`hal_hw/`): implements exactly one producer of
I/Q blocks and one consumer of TX blocks against §3.1's framing, and one
`IPaController`/keyer configuration path against §3.2. The Phase 1 review
walks these interfaces against this document clause by clause.

### 5. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| ~~Q1~~ | ~~FFC pin count, pitch, and pin map for Interface A~~ — **closed 2026-08-28 by ratification of the drawn map** (sheet B5-04, `Kestrel-Layout-Ratification-Memo`): **22-pin 0.5 mm shielded FFC**, ground-signal-ground interleave throughout (the 2026-08-18 cable-choke requirement, honored as drawn — every clock and data line has an adjacent ground return), pins 19/22 are GND_ISO returns bracketing the doubled 3V3_ISO pair, pins 20/21 spare, SD_RX2 reserved for the second receiver. The authoritative row-by-row pinout is the Connection Report's Interface A nets. Isolator part numbers still finalize at board 4's detail pass, against this now-fixed map | — | Closed |
| ~~Q2~~ | ~~Mic/speaker codec and framing~~ — **closed 2026-08-18 by the isolation-barrier review** (`isolation-barrier-review.md`): TDM was never possible with the PCM1804/PCM1794; per-converter lines, ten channels + reserved SD_RX2 + isolated rail, one shared 12.288 MHz BCLK; codec selected there. Isolator part numbers finalize with the Q1 pin map at layout | — | Closed |
| Q3 | Attenuator control mechanism and I²C address map on the **V12.8** RF board (corrected 2026-08-19 from V12.6) — now known in outline: plug-in daughterboard modules, single- or dual-PE4312 chip, socketed rather than soldered | §2.4 device table | Bill's schematics / board docs in hand |
| Q4 | Exciter-enable mechanism during T/R (sequenced rail vs. dedicated enable line outside Interface A) | Board 2/4/8 T/R wiring spec | The T/R sequencer's logic is now designed (`rp2350-firmware-design.md` §2.1); the wiring choice itself still waits on board 2/4/8 detail passes |
| Q5 | SPI electrical validation at 62.5 MHz on real CM5 silicon (signal integrity, driver support at rate) | §3.1 clock value | Phase 0/5 bench measurement |
| Q6 | UART flow control needed at 921 600 baud under telemetry burst? | §3.2 | Restated as `rp2350-firmware-design.md` Q4 — still open, now with a firmware home to close against |
| Q7 | ~~Second receiver: whether to build one~~ — **decided 2026-08-19: yes, planned for Rev A.** Remaining: the reference-T41 adapter + second-VFO experiments inform *how* — which antenna feeds it (the RX loop, §9), where the second Tayloe (or, under Rev B Path C, ADC tap) lives, diversity-combining DSP. Interface reserved: one isolator channel + FFC conductor (SD_RX2) per §2.2 | Board 4 detail pass | Reference-T41 experiments, then board 4 design |

## Chapter 7 — EMC and Shielding

*How Kestrel keeps its own computer out of its receiver and its own 100 W out of its computer: the zone architecture, the enclosure and gasketing plan, the chassis penetration schedule, grounding rules, and the bench verification protocol. Consolidates and extends the EMC decisions already made in the architecture study, the interface spec, and the display design. August 2026.*

### In a nutshell

Kestrel contains, in one box, the quietest thing in the station and two of
the loudest: a receiver trying to hear **0.05 µV** signals, a quad-core SoC
with DDR memory running at **4267 MT/s**, and a transmitter putting
**100 W (+50 dBm)** onto a wire a few centimeters away. Loudest to
quietest spans roughly **eighteen orders of magnitude** in power. No single
shield buys that; the design gets there by **defense in depth** — four
nested zones, each with its own barrier, so no coupling path crosses the
whole radio in one hop:

1. **The board level** — ground planes, guard rings, fixed-frequency
   switchers, and short returns keep each board from being a transmitter or
   a victim in the first place.
2. **The digital island** — everything digital lives under a stock SMT
   shield can on board 5, behind galvanic isolators. This is the wall
   between the SoC and the receiver.
3. **Compartments inside the chassis** — the PA and LPF live in their own
   metal boxes; the RF/analog boards in another; digital in a third.
4. **The chassis itself** — one bonded aluminum shell, with **every** wire
   that pierces it filtered at the point of entry, and every seam either
   conductive or short.

The two rules that do most of the work: **every conductor crossing a zone
boundary gets treated at the boundary** (feedthrough capacitor, ferrite,
common-mode choke, or isolator — no bare wire through a shield, ever), and
**no return current shares a path with signal ground** — especially the
23 A PA feed.

### 1. The threat model — three problems, one physics

**Problem 1: self-generated noise into the receiver (receive-time).** The
CM5's DDR bus, its switching regulators, the DSI link, and the backlight
boost converter all emit from HF through microwave. If any of it reaches
the antenna port, the front end, or the codec, the operator hears carriers
("birdies") and a raised noise floor on exactly the bands the radio exists
to receive. The architecture study rates this **the risk most likely to
sink the project**.

**Problem 2: transmit RF into the electronics (transmit-time ingress —
the subject of this document's title).** 100 W leaving the box finds its
way back in: onto the DSI ribbon, the encoder harness, the microphone
lead, the power leads. Symptoms range from buzz on transmitted audio
(RF rectified in the mic preamp) through garbage SWR readings, encoder
ghost-steps, SPI/UART corruption, and at worst a CM5 brown-out or reset
mid-transmission.

**Problem 3: the outside world.** Nearby transmitters, switching supplies
in the shack, and — in the other direction — Kestrel's own spurious
emissions, which regulation and neighborliness both bound.

The physics is reciprocal: **a leak out is a leak in.** A seam that lets
DDR noise reach the antenna also lets transmit RF reach the DDR bus. This
is good news — one fix closes both doors, and a receive-time birdie survey
finds transmit-time weak spots before the PA even exists.

#### The four coupling paths (in plain words)

| Path | What it means | The counter |
|---|---|---|
| **Conducted** | Noise rides a wire through the boundary | Filter the wire at the boundary: feedthrough caps, ferrites, chokes |
| **Radiated onto cables** | A wire inside or outside the shield acts as an antenna | Shielded cable, shortest runs, chokes at both ends; cables never cross zones un-treated |
| **Aperture leakage** | Fields pass through holes and seams in a shield | Keep openings electrically small; gasket long seams; screw spacing sets the real slot length |
| **Common impedance** | Two circuits share a ground path; one's return current becomes the other's input voltage | Star returns; the 23 A path touches nothing else; one deliberate analog–digital ground tie |

### 2. Zone architecture

**Zone D — the digital island (board 5, plus boards 6/7 as satellites).**
The shield can over the CM5 + RP2350 is the most demanding shield in the
radio because its contents emit into the GHz range, where a shield's holes
must be **millimeters** small. A lid held by four corner screws does not
achieve that (the gap between screws is a slot antenna). **This is a bought
part, not a hand-fabrication task**: a stock board-level SMT shield —
stamped-metal fence plus a snap-on lid, sold by the reel at any distributor
carrying RF/EMI hardware — solders down in the same reflow or hand-solder
pass as every other part on the board, and the lid needs no soldering at
all, just a firm press. That is both more buildable *and* better sealed
than a hand-soldered continuous fence seam. The can's penetrations are
exactly: the isolated FFC to board 4 (Interface A), the FFC to board 6
(DSI + High-Definition Multimedia Interface (HDMI)), the harness to board 7,
digital power from board 8, and the rear-panel USB-C and HDMI jacks — each
treated per the schedule in §4.

**Zone A — the analog/RF compartment (boards 3 and 4).** Small-signal RF
and the converters, on solid analog ground with the board-4 guard ring.
Its enemies are both neighbors: Zone D's clocks and Zone P's field. It
talks to Zone D only through the isolation barrier — ADuM isolators,
I²S/TDM and I²C only, one isolated rail, no shared ground (per the
interface spec).

**Board 4's own digital noise (added 2026-12-28).** The paragraph above was
written when board 4 was a quadrature detector feeding audio-rate
converters. Since the direct-sampling decision (decision-audit item 27,
2026-08-31) board 4 also carries a fast analog-to-digital converter (ADC)
sampling at 122.88 million samples per second, a field-programmable gate
array (FPGA), the transmit digital-to-analog converter (DAC) and the sample
clock. That puts a noise source inside Zone A, a short way from the most
sensitive signal in the radio. Neither the board 5 can nor the isolation
barrier helps: both stand between board 4 and the rest of the radio, not
between the FPGA and board 4's own input.

Requirements for the board 4 detail pass (board 4 is not drawn; no can part
number, size or layout is chosen yet):

- **A stock shield can over the receive input side** (stamped fence plus
  snap-on lid): the signal path up to the ADC input, and the sample clock.
- **The FPGA outside that fence**, in its own compartment or can if the
  layout allows. A fence with internal walls is one way to do both.
- **Fence footprints in the first layout**, even if a lid ends up being left
  off. Leaving a lid off costs nothing; adding a fence later costs a board
  spin.
- **The ground plane unbroken under the fence**, signals crossing the fence
  line routed between ground planes, and FPGA supply rails filtered where
  they cross, the same treat-it-at-the-boundary rule as everywhere else.
- **Heat checked before the lids are chosen.** A closed can over a part that
  runs warm traps its heat.

**Zone P — the power compartment (boards 1 and 2 + heatsink).** The PA and
LPF live in their own metal sub-enclosure bolted to the chassis heatsink.
At +50 dBm internally, even −60 dB of leakage is still a milliwatt —
enormous by receiver standards — so this compartment is about attenuating
a huge field down to something the other zones' own shielding can finish
off. RF enters and leaves on coax (SMA pigtails); DC and control enter
through feedthrough capacitors in the compartment wall.

**Zone C — the chassis.** Aluminum, all panels bonded metal-to-metal. This
is a **buy-it-finished-right problem, not a plating-shop problem**: order
the enclosure in a conductive finish (bare, iridited/chromate-conversion,
or chromate-plated — all stock options from hobbyist-facing enclosure
vendors), never plan on anodizing-and-masking a custom panel — that is a
process only a plating shop runs, not a home bench. Whatever the base
finish turns out to be, **conductive gasket tape at every long seam**
(§3) means the bond does not depend on the builder's own surface prep.
The chassis is the reference "earth" everything else bonds to, and the
last line against both leakage out and ingress in.

**Every board, by zone letter — quick reference (added 2026-08-19):**

| Zone | Name | Boards | Note |
|---|---|---|---|
| **A** | RF compartment | Board 3 (BPF), Board 4 (RF, converters, FPGA, codec) | Its own local shield wall/partition against Zone P, still an open item (§3). Board 4 also needs its own on-board shield fence (§2, open question E8) |
| **D** | Digital island | Board 5 (Compute carrier), Board 6 (Display adapter)*, Board 7 (Front panel)* | Board 5 alone gets the CM5+RP2350 shield can; 6/7 are satellites, not inside it |
| **P** | Power compartment | Board 1 (100 W PA), Board 2 (LPF/SWR — filter, control, TR-carrier sub-boards) | Own metal sub-enclosure, bolted to the chassis heatsink |
| **C** | Chassis | — | The enclosure itself; not a populated board |
| *(unzoned)* | — | Board 8 (Power supervisor), Board 9 (ATU) | Not yet assigned — **formally flagged to the partitioning review (audit queue 2) on 2026-08-26**, with recorded priors: board 9 (100 W RF relays between the SWR bridge and the antenna jack) belongs with or beside Zone P; board 8 (the radio's densest concentration of deliberate switchers, plus the single ground tie) likely warrants its own designation near the rear power entry with the shortest possible 23 A path. The review decides with numbers |

\* Boards 6 and 7 are named satellites of Zone D, grouped with it functionally but outside board 5's own shield can.

### 3. The enclosure: seams, apertures, and the three big holes

**The seam rule.** A gap in a shield behaves as a slot antenna; it leaks
when its longest dimension approaches a quarter-wave. Keeping slots under
**λ/20 of the highest frequency that matters on that boundary** is the
working rule. Consequences differ by zone: for the chassis, whose job is
HF/VHF containment (50 MHz → λ/20 = 30 cm), ordinary screw spacing is
fine. For the board-5 can, whose job is GHz containment, the stock SMT
shield (§2) already gives a continuous fenced seam by construction — no
extra work at assembly. Long chassis panel joints get **conductive
gasket** rather than relying on paint-to-paint contact: fabric-over-foam
strip (a roll, cut to length and stuck down) or beryllium-copper finger
stock (sold by the strip, cut and screwed down) — both bought parts a
builder fits with scissors and a screwdriver, not fabricated.

**Ventilation.** The PA needs forced air, and a fan hole is a big
aperture. The standard answer: **many small holes beat one big one** — a
honeycomb waveguide-below-cutoff vent panel over the fan opening keeps
each individual aperture electrically tiny while passing the same air.
This is a stock catalog part sold specifically for this job (any EMI
hardware distributor carries them by panel size) — order one to fit the
fan cutout rather than drilling a perforated pattern by hand; a drilled
pattern is a fallback if a stock size doesn't fit, not the default. The
fan itself sits *outside* the shielded volume (on the heatsink, which is
outside Zone P's electrical boundary), so only its DC/tach leads penetrate
— through feedthroughs, like everything else.

**The display window — the biggest hole in the radio.** A 7″ panel is a
~90 × 155 mm aperture in the front panel. Options, in escalating order:

1. **Rely on the panel itself** — an in-plane switching (IPS — a
   liquid-crystal display technology with a metal frame behind the glass)
   module's metal backframe, grounded to the front panel at multiple
   points, plus the fact that board 6 keeps the backlight boost off the RF
   ground. This is what commercial rigs (IC-7300 class) do, and it is the
   starting position.
2. If the survey shows leakage through the window: bond the panel frame
   with conductive gasket around its full perimeter.
3. Last resort: a transparent conductive window (indium tin oxide
   (ITO)-coated, a transparent conductive coating, or fine mesh laminate)
   in front of the panel. Costs money and a little clarity;
   almost certainly unnecessary at HF, where the window is electrically
   small below 20 m. Decision deferred to measurement (V1).

**Speaker grille:** small perforations, electrically negligible. The
speaker's *leads* are the real path and are treated in §4.

**Sourcing the enclosure — recommendation.** The T41 community's own
enclosure kit (AI6YM, built for a 7″ display) is the obvious first place
to look, and **is not currently a live option**: as of this survey the
product listing has been pulled from the vendor's shop entirely,
redirecting to the assembly manual with no purchase path, and the
vendor's own page states plainly that another production run is not
scheduled — pre-order signup only. Bill K9HZ does not sell an enclosure.
So Kestrel needs its own sourcing decision rather than inheriting the
community's.

Evaluated against the buildability rule (no die-cast, no production
tooling, ordered in a conductive finish rather than masked-and-anodized)
and the size envelope the 7″ panel and 100 × 100 mm board stack impose
(roughly 180–260 mm front-panel width, 200–300 mm depth):

- **Recommended: Par-Metal Products' "Create-A-Size" line** (par-metal.com,
  Linden, NJ) — a real, currently-operating metal shop building a box to
  exact requested dimensions, no minimum quantity, 2–10 day delivery.
  Their own finish part-number codes settle the conductive-finish question
  without ambiguity: alodine finishes (`-A`/`-N`) are labeled by the
  vendor itself *"EMI/RFI shielded,"* while anodized finishes (`-B`/`-C`)
  are labeled *"no EMI/RFI shielding"* — the clearest possible confirmation
  that this is a finish-selection problem, not a masking problem, and that
  ordering it right the first time (§ above) is real and available. Order
  the alodine finish; skip the anodize options entirely rather than plan
  around scraping contact points. A CAD-based quote (their pricing is
  per-dimension, not off a size chart) waits for real board 4/5/8/9 depth
  figures, which is why this stays a recommendation and not a purchase.
- **Fallback: Modushop/HiFi2000's Galaxy "Maggiorato" (GX285)** — an
  Italian DIY-audio chassis with a genuine 10 mm extruded heatsink
  integral to each side panel (external 230 × 165 × 350 mm, ~210 mm
  internal width — a close match to the panel width), roughly $75–95
  direct from Italy or a US-stocked equivalent at a 40–60% premium to
  avoid aluminum-import tariff uncertainty. **Anodized**, so it needs the
  masking/scraping/star-washer treatment above rather than a shipped
  conductive finish — worth having as a known-good, in-hand option if
  Par-Metal's lead time or a custom quote doesn't work out.
- **Ruled out:** SendCutSend and OSH Cut, despite being fast, cheap, and
  popular with makers, **offer no conductive finish at all** — anodize or
  powder coat only — which fails this project's grounding requirement
  outright regardless of price. Hammond's and Bud Industries' catalog
  heatsink lines top out narrower than the panel needs. Full-custom
  houses (Front Panel Express, Protocase, Xometry) all offer a genuine
  chromate/alodine finish and remain an option if a shape other than a
  stock box is ever needed, but cost more than a sized-to-order metal
  shop for a box this simple.

**The owner's decision (2026-08-19): Front Panel Express.** The user
chose the premium path deliberately — this is their radio, it should be
very nice, and FPE's machining-and-engraving service means **the front
panel carries etched control legends** instead of labels, designed in
FPE's free Front Panel Designer tool against board 7's real control
positions. The choice is also technically sound, not just handsome:
FPE's EMC-oriented aluminum stock is **anodized on the visible face and
chromated (conductive) on the rear** — the anodize-versus-bonding
dilemma this section documents, solved at the factory on every panel.
FPE builds complete enclosures as well as panels, no minimums, ~5-day
production. What carries over from the analysis unchanged: the thermal
mounting requirements (the bolted-extrusion heatsink's panel
thickness/flatness spec), the penetration schedule as the drawing's
review checklist, and gasket tape at the seams. Par-Metal and the
Modushop Galaxy stand down to documented alternates. The order still
waits on board 4/5/8/9 depth figures — the decision closes *who*;
dimensions close *when*.

**A first-pass floor-plan check, and a real finding (2026-08-19).** The
180–260 mm width estimate above came from the panel and board-grid size
alone, before anyone actually laid the nine boards out. Doing that as a
napkin sketch — horizontal mounting throughout (§8), boards grouped by
EMC zone, gaps for standoffs and service access — comes out closer to
**≈410 × 340 × 105 mm (≈16.1″ × 13.4″ × 4.1″)**, meaningfully past that
early estimate. Not a mistake in the earlier number so much as a gap it
never covered: a modular, board-per-function radio (nine boards here,
versus six on stock T41) needs real floor area a panel-size guess can't
see. Board sizes used: 100 × 100 mm for boards 2–8 per the hardware
README (stated); board 1 (PA) estimated ~100 × 160 mm and board 9 (ATU)
estimated ~100 × 100 mm, both **unverified — no real board exists yet**;
the LPF module counted as its documented three boards (filter, control,
TR carrier).

**Revised same day, against real precedent, not just first-pass
reasoning.** The caution above against stacking across zones was
checked against Apache Labs' own ANAN-100D teardown documentation — a
shipped, mass-market openHPSDR-based transceiver — and turns out to be
too conservative. ANAN is built on exactly the pattern this section
warned against: the RF/PA board sits on top with its final transistors
bolted straight to the case lid as the heatsink, the digital control
board sits on a separate level at the bottom, and the only thing between
them is a plain grounded sheet-metal shield plate with cable cutouts —
no gasket, no fancy shield-can hardware. The two levels connect by
discrete cables (coax, ribbon, a Molex power lead), not a backplane,
which is also the more mature choice: openHPSDR's own original reference
design (the Pandora card-cage with a DIN41612 backplane) was more
elaborate, and it is exactly what Apache Labs moved away from for their
real shipping product. **Revised recommendation: a two-tier stack —
digital deck on the bottom, RF/PA/LPF deck on top, separated by a solid
grounded shield plate — is a proven technique, not a risk to avoid**, so
long as the plate is genuine solid sheet metal with full coverage and a
real ground bond, not a perforated standoff platform standing in for
one. Recomputed on this basis: **≈440 × 230 mm** in width and depth —
depth drops by about 4.3″ from the single-level figure (now close to the
IC-7300's own 9.4″), at the cost of about 1.2″ more width from board 1
sitting as its own column beside the RF/LPF block in this pass.

**Height is a separate correction, and it does not follow the same
trend.** The electronics-stack figure this section first published
(≈95 mm) never checked against the 7-inch display (Chapter 8): its
active area alone is ~150 × 94 mm, already almost the entire 95 mm
budget, before the physical panel's own bezel/PCB frame adds anything.
Checked against a real anchor rather than guessed: the **IC-7610** — a
commercial rig with essentially the same class of 7″ 800×480-ish
display — is **118 mm tall** (verified against Icom's own listing), from
a manufacturer with every incentive to make it shorter. The electronics
stack was never the binding constraint on height; the display is, and
**95 mm undersells it**. Revised height: **≈120 mm (≈4.7″)**, anchored to
the IC-7610 figure rather than the stack-up, pending the real front-panel
control layout (board 7) once it exists. Combined revised footprint:
**≈440 × 230 × 120 mm (≈17.3″ × 9.1″ × 4.7″)** — net volume still smaller
than the single-level figure's 14.6M mm³ (about 12.1M mm³, ~17% smaller),
just not by as much as the height-only comparison first suggested.

**One thing the two-tier plate does *not* solve, and this section
should not be read as implying otherwise: Zone A vs. Zone P.** The plate
addresses the Zone D/RF-PA boundary — that's the one ANAN's own
construction verifies. It says nothing about the separate reason Zone P
already gets its own metal sub-enclosure (§2): the PA runs at +50 dBm
internally, so even −60 dB of leakage into the receiver sitting next to
it on the same open top deck is still a milliwatt. Boards 3–4 and the
LPF/PA boards would share that top deck with nothing between them unless
a local wall or partition is added specifically for that boundary — a
genuinely separate design decision from the tier-plate question, still
open, not resolved by going two-tier.

**Mounting and bonding the new metal pieces, and what Front Panel
Express can actually supply.** The shield plate and any Zone A/Zone P
partition follow the same discipline already set for the case's own
seams (§6), not a new technique: metal standoffs (brass or steel, not
nylon, at this span) for mechanical support, and **conductive gasket
tape or copper foil tape at the actual bond** — a few standoff screws
alone leave gaps between them, and a gap is a slot antenna at the right
frequency, the same physics already flagged for the CM5 shield can's
four-corner-screw problem. Foil-backed copper tape suits a flat internal
seam (plate edge against a wall) better than the thicker fabric-over-foam
gasket tape, which is really for a compressing seal like a lid closing
against a lip — worth having both, not a new sourcing category either
way. Checked directly against Front Panel Express's own site rather than
assumed: their **Milled Parts** category (flat stock to 10 mm, DXF
contours, custom hole patterns) covers the flat shield plate outright,
same vendor and order as the enclosure itself. A genuinely 3D partition
box, if Zone A ends up needing one instead of a flat wall, is
**unconfirmed** — nothing on FPE's site describes bending or forming
walls onto a base, only CNC milling of flat or near-flat stock. A flat
partition *sheet* (not a full box) between Zone A and Zone P would still
be a Milled Part; a real box would need a direct question to FPE or a
second vendor.

**Revised again, same day: a third tier, the owner's own suggestion.**
Asked whether going taller could buy back some of the width the two-tier
version spent, and whether that needs more metal. It does, and the
answer turns out better than a simple trade: give board 1 (the PA) its
own tier — still bolted to the lid for its heatsink, the one piece of
the ANAN trick that has to stay put — instead of sharing the middle
deck's floor space as an extra column. With board 1 off the floor plan,
the middle deck (boards 2a–2c, 3, 4, 9) sets the width on its own, at its
natural 3-column size. **Width: confident, ≈345 mm (13.6″)**, down from
≈440 mm (17.3″) — solid board-count arithmetic, not a guess. Depth is
unchanged at ≈230 mm (9.1″).

The "does it need more metal" question resolves for free: **a second
shield plate between the new PA tier and the middle deck is exactly the
Zone A/Zone P separation already flagged as open two paragraphs above**
— not a new requirement, just the same one reoriented from a lateral
wall on a shared deck to a horizontal plate between two tiers. One open
item closes as a side effect of solving the width problem.

**Height: deliberately left unquantified, not corrected to a new wrong
number.** The "2–3 inches taller" estimate floated when this idea first
came up turned out to be reasoning from this section's own illustrative
exploded-view gaps, not real mechanical clearances — the same failure
mode that produced the ≈95 mm figure this section already had to
correct once. A tighter pass using realistic standoff gaps instead of
those illustrative ones suggests the real number could land well under
2″, possibly close to the 120 mm the display already forces — but board 1
has no real layout yet (output transformer height, bias network, real
standoff minimums all unknown), so a specific figure would be another
guess dressed up as a finding. The owner has said 5–6″ overall is
acceptable if it comes to that, which removes the pressure to find a
tight minimum before board 1 exists — recorded here so a future session
doesn't need to re-derive that tolerance.

**Serviceability, the real cost of three tiers.** Stacking has a
direction-dependent effect on access, and it should be named rather than
discovered later. It helps board 1: the PA sits right under the lid now,
the most reachable board in the stack — a genuinely good outcome, since
a bad match or a keying fault taking out an output transistor is a real,
common failure mode and now the easiest one to get at. It hurts
everything on the bottom deck, board 5 above all: reaching it means lid
off, disconnect and lift the PA tier, remove shield plate 2, disconnect
and lift the whole middle deck, remove shield plate 1 — a full teardown
to reflash eMMC, reseat the CM5 module, reach USB debug, or swap the
board, all realistically frequent touches, now buried under two shield
plates and an entire deck. The real precedent already on record answers
this the expensive way: ANAN-100D's own two plates ride in rail/channel
slots machined into the case sides so the stack slides out the back for
service, without fully unstacking — more mechanical complexity than this
project has assumed elsewhere.

**Decided: the case's exterior bottom panel is a removable service
panel, separate from the internal shield-plate stack.** Board 5 already
mounts on standoffs above the case floor (§8), so a removable bottom
cover reaches it directly from underneath without touching the PA or
RF/LPF tiers at all — one extra removable panel, not a rail system,
targeting the board that actually needs the most routine access.

**The mechanism, checked against Front Panel Express's own real
construction system rather than assumed generic:** their enclosures
build from two families of extruded aluminum profile, not just flat
panels bolted to a box. **Side Profile** (1/2) is fixed at exactly 42 mm
or 56 mm tall — doesn't fit Kestrel's 120 mm+ requirement at all.
**Housing Profile** is the freely-dimensioned family Kestrel actually
needs, and it splits again: **Housing Profile 1** panels self-tap M5
machine screws into the profile's grooves (fine for the case's fixed
faces); **Housing Profile 2**, in FPE's own words, *"offers easy access
to internal components"* — panels thread into **slide nuts** riding in
the profile groove, a real captive nut rather than a screw self-tapping
into bare aluminum, meaning it tolerates repeated opening without wearing
the thread out. Profile 1 and 2 mix freely in one enclosure. **The
bottom access panel specifically should use Housing Profile 2's
slide-nut track; the case's other, rarely-opened faces can use the
simpler Profile 1 screws.** This replaces the earlier generic "gasket
tape and full-perimeter fasteners" language with FPE's actual mechanism
— gasket tape at the seam still applies (§6), it's just riding on a
slide-nut track instead of self-tapped screws.

**Also from the same source, worth its own line item:** FPE's manual
states a stabilizing corner bracket (part GZ WI 10 01) is recommended
once enclosure width *or* height exceeds 150 mm. Kestrel's box is
345 mm wide and 120 mm+ tall — both past that threshold — so this joins
the parts list as a real, sourced requirement, not a maybe.

**What the manual does *not* settle, asked directly and worth naming
rather than assuming: can the internal shield plates (§3 above) actually
mount using this same profile system?** The groove-and-slide-nut
mechanism just described is shown for the box's six *outer* faces —
front, back, top, bottom, left, right. Shield plate 1 and shield plate 2
aren't outer faces; they're free-floating horizontal partitions inside
the volume, at whatever height the tier stack puts them, and nothing in
the manual's profile cross-sections confirms a second, independent
channel for inserting a plate at an arbitrary internal height the way a
card-cage rail system would. **Fallback that works regardless of the
answer:** mount the internal plates on standoffs screwed or tapped
directly into the inside face of the side panels — ordinary hardware,
not FPE-specific, buildable whether or not their extrusion turns out to
have a spare internal channel. Worth a direct question to FPE alongside
the Zone A box-vs-partition question already on record — cheap to ask,
answers a real open point before the order rather than after.

Exact fastener count, slide-nut spacing, and gasket run still wait on
the same real board 4/5/8/9 depth figures the rest of the drawing waits
on — the requirement and the mechanism are both committed now, the
drawing detail is not yet. Folds into E7: board 5/8 connector placement
should favor facing down, toward this panel, once real layout exists.

This is a working sketch, not a layout ready for the Front Panel Express
drawing — it exists to catch a fit problem before the order, not to
specify one. Real board 4/5/8/9 depths (and a real board 1/2/9 footprint,
none of which exist yet) still gate the actual drawing.

### 4. The chassis penetration schedule

Every hole in the chassis, every conductor through it, and the treatment
at the point of entry. This table is the checklist the enclosure drawing
gets reviewed against — **a wire added later without a row added here is
how the design fails.** The table uses TVS (transient voltage suppressor,
a diode that clamps voltage spikes) and PWM (pulse-width modulation, a
way of controlling power by rapidly switching it on and off) without
further expansion below.

| Penetration | Location | Treatment at entry |
|---|---|---|
| Antenna (SO-239/N) | Rear | The intentional port. Bulkhead connector bonded 360° to chassis; the LPF's second harmonic job starts here. Station-side: a feedline common-mode choke is *assumed present* but the radio must survive without one (see §6) |
| 13.8 V / 23 A (Powerpoles) | Rear | Brute-force filter on board 8 at the connector: feedthrough or pi-filter (CM choke rated 25 A + bypass), reverse/over-voltage protection behind it. The DC lead is the best HF antenna attached to the radio |
| Key / paddle jack | Rear | Series ferrite bead + RC to ground + TVS on each contact, physically at the jack, before the run to the RP2350. A classic RF-ingress path and it feeds the most timing-critical input in the radio |
| Microphone jack | Front | The classic audio-rectification path: small series R (≈100 Ω) + shunt C (100 pF–1 nF) + ferrite at the connector, *then* the run to the codec. PTT line in the same jack gets the key-jack treatment |
| Headphone jack | Front | Shunt C + ferrite at the jack; the cable is an antenna during TX |
| Speaker (internal) | — | Bypass caps at the speaker terminals and at the amplifier output; twisted pair, kept away from Zone A |
| USB-C ×2 (CAT gadget + host) | Rear | Common-mode choke on each data pair, ferrite on VBUS, ESD array, shells bonded to chassis at the jacks; the host port's sourced 5 V is current-limited at the port |
| Ethernet (RJ45) | Rear | Shielded magjack bonded to chassis; integrated transformer magnetics provide galvanic isolation and common-mode rejection by construction. A plugged-in Ethernet cable is an antenna, same as HDMI — included in the V1 birdie survey and V3 key-down test with a cable attached |
| HDMI (console) | Rear | Shielded jack bonded 360° at the rear panel; common-mode choke/ferrite sleeve inside; ESD network on **board 5, which hosts the jack on its rear edge** (moved from board 6, decided 2026-08-26 — the HDMI signals originate on board 5's copper and never ride an inter-board cable). Field operation = unplugged; full-power test with a monitor attached is mandatory (V4) |
| Fan power + tach | Rear/heatsink | Feedthrough caps in the compartment wall; ferrite on the harness; choose a brushless fan without PWM control noise on the supply, or filter the PWM |
| DATA jack (6-pin mini-DIN: line audio in/out, PTT in, squelch out) | Rear | Same treatment as the microphone jack, per contact: series R + shunt C + ferrite *at the jack*, before the run to the codec. Every pin is an audio-rectification path and the attached cable is an antenna during transmit |
| Amplifier key jack (RCA) | Rear | Switches an inductive relay load in someone else's equipment: flyback diode across the switching element, TVS to chassis, series ferrite, RC at the jack. Rated for the legacy case (older amplifiers key at up to 150 V / 100 mA, some with the opposite polarity — see §9) |
| Global Positioning System (GPS) antenna in | Rear | Bulkhead SMA bonded 360°, its own bandpass ahead of the receiver module, direct-current bias for an active antenna injected *inside* the shielded volume. The GPS module's own clock harmonics land in the high-frequency bands, so it lives in its own can and joins the V1 birdie survey — this hole is now a committed penetration, not the reserved placeholder it was |
| Transverter IF port (reserved) | Rear | Reserved bulkhead SMA, bonded, for the 2 m / 70 cm transverter path (Chapter 8 §9) — listed now so it appears in the enclosure drawing as a planned, treated hole rather than a later hack, exactly the GPS port's precedent. Carries a low-level 28 MHz intermediate frequency in both directions; treated as a receive-grade port (shunt ESD, ferrite at entry) |
| RX antenna out / RX antenna in (2× BNC) | Rear | The receive-path loop committed 2026-08-19 (Chapter 3 benchmark section): bulkhead BNCs bonded to chassis, bypass relay on board 2/3 so the loop out-of-circuit is two closed contacts. Receive-grade treatment (shunt ESD, ferrite at entry); both cables are antennas during transmit and join the V3 test with the loop patched through. The second receiver's diversity antenna enters here |

**Internal boundary crossings** (not chassis, but same discipline): the
Interface A FFC is shielded with its drain terminated at both ends;
the DSI ribbon gets ferrites at the shield-can boundary and pair-length
matching (display design); the board 7 encoder/key harness — the "unshielded
encoder harness" the study warns about — runs as twisted pairs with a
ferrite where it enters the digital island, and its MCP23017 expanders'
I²C stays entirely inside Zone D.

**The cable choke plan (decided 2026-08-18).** The penetration schedule
treats every cable *at the jack*; this plan treats the cable *itself*,
because common-mode current on attached cables is the dominant noise
path at HF in both directions. Every external cable gets a ferrite
common-mode choke **at the radio end, as close to the chassis as the
connector allows**, chosen by one rule — **wind turns where the cable
permits it, clip on only where it doesn't** — since choking impedance
scales with the *square* of the turns count: 5–7 turns on a wound
toroid yields thousands of ohms where a single-pass clip-on yields
tens.

| Cable | Choke | Notes |
|---|---|---|
| DC supply lead | **5+ turns, both conductors together, FT240-31 toroid** at the Powerpoles | The radio's biggest antenna; conductors stay paired to preserve the differential path; leads twisted |
| Ethernet | 4–5 turns of the Cat cable through an FT240-31 | Gigabit survives winding; treats the never-quiet 1000BASE-T cable (noise analysis §2) |
| DATA, key/paddle, amplifier key, audio lines | 5+ turns each on FT140-31 | Thin cables wind easily; mix 31 covers the low bands where audio rectification bites hardest |
| USB-C ×2, HDMI | Mix-43 clip-on at the radio end (connector-laden cables that can't wind); quality double-shielded cables with molded shells | The 8 kHz USB comb and the HDMI console case (V4) both ride common mode |
| GPS antenna coax | Mix-43 clip-on near the SMA | Protects the GPS entry during transmit; the bandpass handles what the choke doesn't |
| Antenna feedline | 1:1 current choke at the feedpoint, second choke at the radio in stubborn stations | Station-side, already assumed by §6 — restated here as part of one plan |

Mix selection is deliberate, not assorted: **mix 31 for the wound
toroids** (best suppression across 160–40 m, where the bands are widest
and the antennas longest), **mix 43 for the clip-ons** (peaks in the
upper HF/VHF range where the clip-on cables' noise lives). The ferrite
budget line in §8 buys this specific kit, not a grab bag. These are
operator-applied treatments — cut-to-length, wind, done — so the
operating manual owes a one-page cable-dressing section repeating this
table with photographs; flagged in the documentation inventory.

**Internal ribbons (added 2026-08-18).** The wound-toroid rule cannot
apply to a flat cable, so the internal FFC/ribbon runs get their own
half of the plan, using the flat-cable versions of the same physics:

| Ribbon | Treatment | Notes |
|---|---|---|
| Interface A FFC (board 4 ↔ 5) | Shielded FFC, drain terminated both ends (already specified) **+ G-S-G ground interleave in the pin map** — now a requirement on interface-spec Q1, not an option | The pinout is the best choke available: a ground adjacent to every clock/data line keeps each signal's return one conductor away. Costs pins, not parts — counted against the isolator/pin budget with Q2 |
| DSI ribbon (board 5 → 6 → panel) | **Flat-cable ferrite core at the shield-can boundary** — a catalog part with a rectangular aperture sized to the ribbon width (Fair-Rite, Laird, Würth, Kitagawa all carry them; hinged snap-on versions retrofit a terminated cable) | This resolves the display design's "ferrites at the shield-can boundary" to a named part class. Single-pass is the norm; a second pass quadruples the impedance if slack allows. Catalog mixes peak at tens of MHz and up — correct here, since DSI hash is VHF+, not 80 m energy |
| Board 6 FFC (DSI + touch + backlight — HDMI removed 2026-08-26, its jack now on board 5) | Same flat-cable core class at the can boundary; pair-length matching already specified | Same aggressor profile as the DSI ribbon |
| Board 7 harness (switches/encoders) | **Per-line filtering at the connector on the PCB** (RC + ferrite bead per line), which slow lines can afford and fast lines cannot — plus the twisted-pair-and-ferrite-at-entry treatment already specified | For slow signals, connector-level filtering outperforms anything clamped on the cable |
| Any ribbon too tight for a core | Adhesive flexible ferrite sheet along the run (Würth/TDK/3M class) | The phone-industry solution; less impedance than a real core, fits where nothing else does. A fallback, not the default |

**Board 7 harness, one more layer under consideration (added
2026-08-19).** Decoupling the switches (Chapter 10) grows this harness
from four encoder cables to potentially eighteen-plus switch
conductors — real enough growth to consider a **conductive braided EMI
shielding sleeve** (tinned copper braid, a real off-the-shelf product,
not custom) over the whole bundle, grounded to the chassis at the Zone D
end, in addition to the three layers already specified above. Plain
plastic split-loom or braided sleeving — worth using regardless, for the
tidiness rule (Rev 1.28) — is purely mechanical and does nothing for
EMC; the conductive kind is the one that adds real shielding along the
run rather than just suppression at the two ends. Not yet sized or
priced — waits on Q5 (Chapter 10) settling the actual conductor count,
since that determines whether this is worth the extra part at all.

The ferrite kit in §8 gains **2–3 flat-cable cores sized to the DSI and
board 6 ribbons** (width is known only at board 6 detail, so the kit
line notes them as sized-at-layout) and one sheet of flexible ferrite
as the fallback stock.

**Wire and cable management: buildability, not just EMC (added
2026-08-19).** The owner raised the "mess of wires" look common to T41
build photos and asked for Kestrel to route neatly by design, not by
luck. Checked against the actual T41 Builders Manual (Purdum/Peter)
rather than assumed: the stock design's own instructions call for the
boards to be "interconnected by means of ribbon cables, 50 ohm mini
coax, or audio cables… or the user may elect to direct wire the
connections," and its chassis power wiring is hand-run point-to-point —
loose wires from the fuse holder and ground tabs to screw-terminal
blocks. The 92-page manual contains **zero** mentions of "harness,"
"strain relief," or cable dressing. The mess in the photos isn't sloppy
builders; it's a gap in the reference design itself, with every builder
solving routing on their own.

Kestrel is already structurally ahead of this in three places worth
naming rather than re-deciding: the isolation barrier limits the
board 4 ↔ 5 crossing to digital I²S only, so there's no equivalent of
T41's loose 3.5 mm audio patch cables between modules; board 8 is a real
power-distribution board (13.8 V in, 23 A PA path, soft-start), replacing
chassis-wired fuse-holder-and-terminal-block wiring with a connectorized
board-to-board power path; and the board 4 ↔ 5 link is already a written
interface spec rather than point-to-point wire. **New rule: that same
discipline extends to every remaining inter-board and board-to-panel
connection, not just board 4 ↔ 5** — front panel harness, LPF/PA control
lines, GPS/RTC module, internal speaker, and the internal runs from the
front/rear jacks already covered by the penetration schedule above. Each
gets a defined, keyed connector with a documented pinout in the relevant
board's design doc; a bare point-to-point soldered wire between two
boards is no longer an allowed pattern.

Two buildability-preserving choices carry that rule out, consistent with
this project's kit constraints (`CLAUDE.md`, "buildable on a ham's
bench"): **pre-made, off-the-shelf cable assemblies at fixed lengths**
(IDC ribbon — press-terminated, no crimp tool needed — or pre-terminated
JST-XH/PH or Molex KK pigtails, ordered from Digikey/Mouser at the exact
length the layout calls for) rather than hand-cut, self-crimped wire; and
**physical cable-management hardware bought, not fabricated** — adhesive
P-clips or clamps at chassis tie-down points added to the same enclosure
drawing the penetration schedule already governs, from the same
hobbyist-facing vendor as the enclosure itself (§3). The build manual's
already-planned cable-dressing page (the EMC choke plan above) grows to
cover general routing and strain relief in the same pass — a builder
doing this once should do it right for both reasons at once.

Exact connector part numbers and cable lengths wait on board 4/5/7/8
layout and the enclosure drawing, the same dependency E1 already carries
— tracked as new open question **E7** below.

### 5. Switching regulators: the placed-birdie strategy

Every switcher in the radio is **fixed-frequency with spread spectrum
disabled** (architecture study, board 8). This is deliberate and slightly
counter-intuitive: spread spectrum flattens a switcher's emission peak by
smearing it across the band — which *raises the floor everywhere* and can
never be tuned away. A fixed-frequency switcher concentrates all its
energy into narrow, predictable birdies. The strategy:

- **Choose switching frequencies so that no harmonic lands in an amateur
  band** at any dial setting — a spreadsheet exercise across 160 m–6 m,
  done once, at design time, for every buck in the radio plus the
  backlight boost (whose frequency the display design already requires to
  be pinned "somewhere harmless").
- LDO post-regulation on **every analog rail** (board 8), so what reaches
  Zone A has already had the switching residue stripped.
- The birdie survey (V2) then verifies the spreadsheet against reality —
  any spur found gets identified by frequency arithmetic and fixed at its
  source, not padded over.

### 6. Grounding rules

1. **The 23 A PA return is sacred.** It runs short, heavy, and alone from
   board 1 to board 8 to the negative input terminal, and touches nothing
   else. A milliohm of shared path carries 23 mV of transmit-frequency
   ripple into whatever shares it — that is 60 dB over the receiver's
   whole dynamic range.
2. **One deliberate analog–digital ground tie** (architecture study:
   "separate ground pours joined at one point"), at board 8. Everywhere
   else, the barrier keeps the domains apart.
3. **Chassis bonds are engineered, not assumed.** Every board mounts to
   standoffs with defined chassis-bond points; every panel mates on bare
   conductive finish. One deliberately poor bond turns the chassis into a
   dipole driven by whatever leaks into it.
4. **Coax shields bond at the bulkhead**, 360°, at the point of entry —
   not via a pigtail to a board two inches inside.
5. **The station side matters but cannot be relied on.** Common-mode
   current on the feedline (an antenna fed without a choke, a bad balun)
   is the classic cause of "the radio reboots on 20 m." Kestrel assumes a
   choked feedline as *good practice* but every penetration in §4 is
   specified so the radio survives a hostile one — the documentation will
   tell the user to fix the antenna anyway.

### 7. Verification protocol — measure, don't believe

The build order already stages this ("start measuring the EMC problem
while it is still cheap to fix"). The instruments: a **near-field probe
set + a tinySA-class spectrum analyzer** (~$150 total) join the bench
before board 4 bring-up.

- **V1 — Birdie survey (receive).** Antenna port terminated in 50 Ω.
  Record the noise floor and every spur across all nine bands, with the
  digital island in every state: idle, DSP under load, display animating,
  HDMI monitor attached, USB active, Ethernet cable plugged and passing
  traffic, NVMe drive installed and writing — and, per the noise
  analysis: Ethernet plugged but *idle* (1000BASE-T idles are not
  silent), Ethernet forced to 100 Mb (the documented quiet fallback,
  measured before it is needed), USB audio streaming to a tethered host
  (the digital-mode session profile — continuous isochronous traffic
  during weak-signal receive is the worst correlation), NVMe socket
  *empty* as the A/B baseline, GPS powered and tracking, and the
  amplifier key line cycling into a dummy relay load. Catalog each spur
  against the
  switching-frequency spreadsheet (§5). Once board 4 is in the radio, add its
  FPGA idle and processing, and repeat with the board 4 shield lid off to see
  what the can is actually doing. Acceptance: no spur above the
  terminated noise floor attributable to the radio itself on any amateur
  band. Repeat after every enclosure or board change — the survey is a
  regression test and its results ledger lives in `docs/internal/audit/`.
- **V2 — Near-field sniff.** Probe every seam, cable, and connector of
  the powered radio; before-and-after any gasket or can change. Finds the
  *where* that V1's *whether* cannot.
- **V3 — Transmit ingress torture (the one that matters).** 100 W into a
  dummy load, every band, long key-down and voice: watch transmitted
  audio for buzz, the SWR/power telemetry for garbage, the encoders for
  ghost steps, the display for glitches — and the **interface-spec link
  statistics (SPI CRC failures, sequence gaps, UART CRC errors) as a
  built-in EMC instrument**: a counter that ticks only during key-down is
  RF ingress caught red-handed, with a timestamp. Then repeat into a real
  antenna, which is harsher than any dummy load. **V3a (added by the
  noise analysis):** repeat the real-antenna case with the station
  amplifier keyed by Kestrel's own key line at full station power — a
  legal-limit amplifier puts roughly 10 dB more field on every cable,
  seam, and penetration than the 100 W these treatments were sized
  against, and the radio should be tested in the station it was
  designed for, not just barefoot.
- **V4 — The HDMI case.** V3 repeated with a monitor and 2 m cable
  attached (the display design's flagged open item). If it fails, the
  console feature gets a documented restriction (\"disconnect above X W\")
  rather than a silent problem — but chokes and the §4 treatment are
  expected to pass it.
- **V5 — Conducted emissions on the DC lead**, current probe or a
  simplified line impedance stabilization network (LISN — a standard
  piece of EMC test gear that presents a known impedance to the power
  lead so conducted noise can be measured consistently), because the
  power cable is the radio's biggest antenna and other stations share
  the shack supply.

### 8. Cost and design-budget impact

| Item | Rough cost | When |
|---|---|---|
| Near-field probe set + tinySA | ~$150 | Before board 4 bring-up |
| Conductive gasket tape, finger stock, feedthrough caps — all bought parts | ~$60–90 across the build | Enclosure + each board |
| **Ferrite kit, specified not assorted** (§4 cable choke plan): **10× FT240-31** (one size covers both roles — FT140-31 verified effectively unobtainable at mainstream distributors 2026-08-18, and the larger core substitutes everywhere at a better qty-10 price), ~10× Fair-Rite 0443-series mix-43 hinged clip-ons in 2–3 cable diameters, plus one sheet of adhesive flexible ferrite (fallback stock for tight ribbons) | ~$100–110 | With the EMC bench kit purchase (open item 9) — generic parts, no reason to wait for layout; verified sources in `hardware/kestrel-new-parts.md` |
| Flat-cable ferrite cores for the DSI and board 6 ribbons, 2–3× (§4 internal-ribbons table) | ~$10–20 | **At board 6 detail** — aperture is sized to the actual ribbon width, so these alone wait for layout |
| Board-5 stock SMT shield can (standard catalog footprint, ordered with the board 5 BOM) | ~$10–30 | Board 5 assembly |
| Board-4 stock shield can or cans (§2) | Not yet priced | Board 4 assembly |
| Honeycomb vent panel (stock catalog part, sized to the fan cutout) | ~$15–30 | Enclosure order |
| Enclosure ordered in a stock conductive finish | Finish decision, small delta | Enclosure order |
| One spare board-4/5 spin explicitly budgeted for EMC findings | One fab run | After V1–V3 |

The architecture study already budgets the board spin; this document makes
the rest of the line items visible so they land in the project ledger
(build log) as they are spent.

### 9. Open questions

| # | Question | Closes when |
|---|---|---|
| E1 | ~~Enclosure construction and finish~~ — **decided 2026-08-19: Front Panel Express**, the owner's deliberate premium choice (§3): engraved control legends, and FPE's anodized-face/chromated-rear stock solves the bonding dilemma at the factory. Par-Metal and Modushop stand down to documented alternates. **A first-pass floor-plan sketch (§3), revised twice more the same day, now recommends a three-tier stack** — PA on its own level (still bolted to the lid for its heatsink), a new shield plate below it doing double duty as the Zone A/Zone P separation, then the unchanged digital-vs-RF/PA shield plate, then the digital deck: **≈345 × 230 mm confident in width/depth (13.6″ × 9.1″), height deliberately left unquantified** — the owner has said 5–6″ is acceptable, so no pressure to pin a tight minimum before board 1 has a real layout. FPE's Milled Parts category covers both shield plates as flat stock. **Checked against FPE's own real enclosure-assembly manual (2026-08-19)**: the bottom access panel rides on their Housing Profile 2 slide-nut track (built for repeated opening); a housing bracket (GZ WI 10 01) is a real requirement past their own 150 mm width/height threshold, which this box exceeds. **Not settled by that manual: whether the internal shield plates can mount via the same profile system, or need standoffs into the side panels instead** (either way is buildable) — a direct question to FPE, alongside the Zone A box-vs-partition question. Remaining: the panel/enclosure drawing in Front Panel Designer against real board 4/5/8/9 depths and board 7's control positions, checked against the penetration schedule, then the order | Board 4/5/8/9 depth figures + board 7 layout exist; board 1's real layout to close the height question; FPE's answer on internal-plate mounting and the Zone A box-vs-partition question |
| E2 | Display window: does option 1 (panel backframe grounding) suffice? | V1/V2 with display running |
| E3 | Clock plan: **every oscillator in the box — switchers *and* crystals — vs. all band harmonics** (widened 2026-08-18 from switchers-only by the noise analysis, which found all three common reference-crystal choices put a 2nd harmonic in 6 m). Seeded computationally by `docs/internal/design/clock_plan.py`; current best switcher window 840 kHz. **Includes, by name: the isolation barrier's transformer-driver supply** — a switcher standing at the analog boundary (barrier review §5); frequency chosen against the scan at part selection. **First selections registered 2026-08-27:** board 5's TPS54560B set (now three) and board 8's three rail copies all at the scan's 840 kHz best window (resistor-programmed); the through-hole Murata OKR-T/10 module was rejected for exactly this reason — its internally fixed 600 kHz puts its 3rd harmonic at 1.80 MHz, inside 160 m across tolerance (`power-part-selection.md`). **Also registered: the isolation barrier's SN6505B transformer driver at its fixed 420 kHz** — first in-band harmonic is the 9th, in 80 m; accepted for a 1 W push-pull and noted for the V1 survey. **Caveat on the record:** the TPS54560B pulse-skips (Eco-mode) at light load, where its spectrum is no longer the planned fixed frequency — the lightly-loaded 3.3 V rail is the one to listen to in the V1 survey | Board 8 / board 6 design; re-run the script per part selection |
| E4 | Fan selection and drive scheme — ownership closed 2026-08-26 (the supervisor drives it); **scheme closed 2026-08-27: 4-wire PWM at 25 kHz, 12 V via linear regulator, drawn in schematic B8-05.** Remaining: fan selection at thermal design; the drive edge rates checked in the V1 survey | Thermal design |
| E5 | Does the HDMI console survive V4 at 100 W, or does it carry a power restriction? | V4 |
| E6 | Feedline common-mode choke: ship guidance only, or offer/include one? | User documentation phase |
| E7 | Wire/cable management (§4): connector part numbers, cable-assembly lengths, and chassis tie-down point placement for the newly-general "every inter-board link is connectorized, off-the-shelf" rule. Now also carries a serviceability requirement (§3): board 5/8 connectors should favor facing down, toward a removable bottom access panel, so the digital deck stays reachable without unstacking the PA and RF/LPF tiers above it | Board 4/5/7/8 layout + enclosure drawing (same dependency as E1) |
| E8 | Board 4 shield fence (§2): one can or separate compartments, where the fence line runs between the ADC's input and the FPGA, heat under a closed lid, and lid height against the tier spacing | Board 4 detail pass (work order Stage B) |

## Chapter 8 — Board 5: Compute Carrier

*The biggest new board in the set: the CM5 socket, the RP2350 real-time subsystem, and everything that turns "a Raspberry Pi" and "a microcontroller" into one radio board. Rev 0.1 draft — written from the architecture study, the interface spec, and the EMC design, before any hardware or layout exists. For review against the Phase 1 `hal/` contracts. August 2026.*

> **IMPORTANT:** **This chapter is superseded in large part. Read it as history.** It was written for a board 5 that no longer exists: a from-scratch carrier with the **CM5 mounted on it**. Two later decisions changed that:
>
> 1. **2026-08-29 — the CM5 left board 5** (decision-audit **item 25**). Real routing attempts hit a pin-escape wall at the CM5 connector's fine pad spacing, so Kestrel adopted Raspberry Pi's **official CM5 IO Board**. Board 5 became a smaller **interconnect board** that joins the IO Board through its 40-pin GPIO header and DSI connector, and carries the RP2350. **Everything below about the CM5 socket, its connector as the fab-assembly exception, DDR-adjacent keepouts, the CM5 shield can, and CM5 power routing on this board no longer applies.** See `board5-interconnect-design.md` and the board 5 decision log.
> 2. **2026-09-15 — the Pico 2 module left board 5** (decision-audit **item 4**). Board 5 carries a **bare RP2350B, placed by the fab house**, for its 48 GPIO. See §3's callout.
>
> **What still holds:** the determinism boundary and the RP2350's job on this board, the E9 erratum design-in rule, the STM32H745-class fallback, the interface requirements, and the EMC reasoning where it isn't specific to a CM5 sitting on board 5. **The current order of work for board 5 is `kestrel-work-order.md` Stage D**, drawn against Stage B's contracts. *(Banner added 2026-09-15 under standing rule 6: the chapter predated the rule and had never been swept after the item 25 pivot.)*

### In a nutshell

Board 5 is where the determinism boundary physically lives: a **CM5**
running the C++ radio application sits centimeters from an **RP2350**
running the hard-real-time firmware, and the only thing that crosses
between them is the sample-and-control link the interface spec already
defines. This document is about how that pairing gets built by one person
at a bench, not a factory:

- The **CM5** mounts on its official high-density connector pair — the one
  deliberate exception to hand-soldering everything, and a bounded,
  well-precedented one (see §6).
- The **RP2350** is not a bare chip on this board. It is a **Raspberry Pi
  Pico 2 module**, mounted the same way the T41 main board mounts its
  Teensy 4.1 — a pre-assembled, pre-tested MCU module with castellated
  edges a builder solders (or sockets) by hand. This single decision is
  what keeps board 5 inside the buildability rule despite the RP2350 only
  existing in QFN packages.
- Board 5 supplies the **isolated-side power** for board 4's isolators
  (per the interface spec) but does not host the isolators themselves —
  they live on board 4, on the analog side of the barrier.
- The **shield can is a stock SMT part** (per the EMC design), sized to
  cover the CM5, the Pico 2, and the fast digital traces between them —
  not something soldered up from sheet metal.

### 1. What this board has to do

Everything below traces to a document already on record; nothing here is
invented without a source.

| Requirement | Source |
|---|---|
| CM5 socket, module config **16 GB RAM** / ≥32 GB eMMC / no Wi-Fi — RAM tier raised from the 8 GB baseline 2026-08-19 (build log (c) there; open item 8 closed): soldered memory is unfixable later, the delta is ~$30, and it un-gates the time-machine ring buffer. **Module purchased 2026-08-26: CM5016064 (64 GB eMMC)** — the 32 GB variant stayed scarce and the 64 GB sibling appeared in stock at the same price; RAM and no-wireless (the two parameters that matter) match the decision, the extra eMMC is a strict superset | Build log 2026-08-17 (c), amended 2026-08-19 and 2026-08-26; architecture study board-set table |
| RP2350: dual Cortex-M33 @ 150 MHz, 3 PIO blocks / 12 state machines | Architecture study, "Choosing the application processor" |
| **RP2350 E9 erratum design-in**: no input relies on the internal pull-downs — external pull-down resistors (a few kΩ) wherever a pulled-low input is needed; verify the RP2350B's silicon stepping at purchase and the erratum's current status in Raspberry Pi's errata (updated 2026-09-15, item 4) | Choice re-examined 2026-08-18 (build log (t)); the erratum is fully characterized and trivially designed around, but only if the layout knows about it |
| Fallback part, recorded not planned: **STM32H745-class dual-core** is the named migration target if Raspberry Pi silicon ever becomes unavailable — the only alternative surveyed that preserves the core-isolation guarantee; it trades away PIO, the $6 module, and the Pi ecosystem, which is why it is the fallback and not the choice | Build log 2026-08-18 (t) |
| Four simultaneous I²S/TDM streams via PIO (RX I/Q, TX I/Q, mic, speaker) | Architecture study; interface spec §2.2 |
| SPI sample link to CM5, 62.5 MHz, full-duplex, 2048-sample blocks | Interface spec §3.1 |
| UART control/telemetry link, 921,600 baud | Interface spec §3.2 |
| Second M33 core: keyer + T/R sequencer, nothing else on it | Architecture study |
| Worst-case key-down to RF: 38 µs, immune to CM5/Linux scheduler stalls | Architecture study |
| USB-C gadget port for CAT (CM5 presents a virtual serial port — detailed in §9) | Architecture study board-set table |
| Second USB-C (host), Gigabit Ethernet jack, M.2/NVMe socket on the CM5's PCIe lane | Decided 2026-08-18 (build log); detailed in §9 |
| USB gadget port also presents a USB Audio Class 2 sound-card interface alongside the serial port (no hardware impact; specification and bring-up test item) | Decided 2026-08-18 (b) (build log); detailed in §9 |
| Rear DATA jack (6-pin mini-DIN): fixed-level audio in/out, PTT in, squelch out | Decided 2026-08-18 (b); §9. Channel count feeds Q2 |
| Rear amplifier key jack (RCA), **wired to the RP2350's T/R sequencer, not the CM5** | Decided 2026-08-18 (b); §9 and Chapter 12 §2.1 |
| GPS receiver module (u-blox NEO-M8N/M9N class breakout) + rear SMA for an external active antenna; serial + pulse-per-second to the CM5 | Decided 2026-08-18 (b); §9 |
| Isolated 3.3 V rail supplied to board 4's isolators | Interface spec §2.4 |
| **Real-time clock battery: a standard CR2032 in a mechanical holder, replaceable in two minutes with a screwdriver** — never a soldered cell. Requirements: (a) primary (non-rechargeable) cell with **no trickle-charge path** to it; (b) holder positioned so removing the top cover reaches it — not under a board, not under a shield-can lid, not requiring the CM5 to come out; (c) sited away from the heatsink end; (d) a "replacing the clock battery" page in the manual with the part number | Decided 2026-08-19 — see the note below on why this is a stated requirement rather than an assumption |
| Shield can over the whole module, stock SMT part | EMC design §2 (Rev 0.2) |
| 6 layers, controlled impedance | Architecture study board-set table |
| Boots and proves the SPI link at rate with a signal generator standing in for the RF chain — the first bring-up test | Build strategy, Phase 5 |

### 2. CM5 socket and module

The CM5 mounts on Raspberry Pi's official high-density board-to-board
connector pair (two connectors, per the CM4/CM5 mechanical spec) — the
same interface the official CM5 IO Board uses, so board 5 can be validated
against a real CM5 before board 5 itself exists (the IO Board is already
on the Phase 5 shopping list as a flashing/bring-up jig).

**Module configuration** (decided 2026-08-19, purchased 2026-08-26):
**16 GB RAM, 64 GB eMMC, no wireless — SKU CM5016064.** (The decision
was 16 GB / ≥32 GB / no Wi-Fi; the 64 GB eMMC is the in-stock sibling
bought at the 32 GB variant's price — this stale paragraph previously
still said 8 GB, a body-text drift from the 2026-08-19 RAM decision,
corrected here.) The eMMC lives on the CM5 module itself — board 5
does not carry a separate eMMC chip, only the socket. No Wi-Fi keeps a
2.4 GHz radio out of an HF receiver enclosure; if network access is wanted
at the desk, it comes over wired Ethernet broken out on this board.

**Module facts that size board 5's design** (from the CM5016064 product
spec block, owner-captured 2026-08-26; re-confirm against the full
datasheet at layout):

- **Power: a single +5 V input, up to 5 A** (25 W envelope) — the
  module's on-board PMIC does the rest. This closed Q1: board 8's
  digital rail and board 5's point-of-load regulation size against
  5 V / 5 A plus the Pico 2 and peripherals.
- **USB: 1 × USB 2.0 (the OTG/gadget controller — the CAT port) and
  2 × USB 3.0 host ports**, simultaneous 5 Gbps — the rear host port
  takes one, leaving a spare USB 3.0 interface (Q9).
- **PCIe Gen 2 ×1 (5 Gbps)** — the M.2/NVMe socket's lane. Real-world
  ~450+ MB/s: raw 192 kHz I/Q is ~1.5 MB/s and even 768 kHz is
  ~6 MB/s, so recording headroom is two orders of magnitude past any
  planned use.
- **Gigabit Ethernet PHY on-module, with IEEE 1588 support** — the
  carrier needs only the magjack (§9), and hardware timestamping for
  Precision Time Protocol is available on the wire if the time-sync
  path ever wants better than NTP.
- **Video: 2 × HDMI 2.0 and 2 × 4-lane MIPI DSI/CSI** — confirms the
  display plan's arithmetic (DSI panel + HDMI console jack) with a
  second HDMI and a camera-capable port to spare.
- **−20 °C to +85 °C operating range**, and **production guaranteed
  until at least January 2036** — the module outlives the kit's likely
  build tail, which matters for a design whose compute is a socketed
  module by intent.

#### Why the clock battery is a stated requirement

Because the benchmark radio gets it wrong, and its owners pay for it.
The **IC-7300's clock cell is a soldered surface-mount rechargeable
(ML414H)** positioned close to the main processor. When it dies — and
they do — the owner's options are hot-air rework beside the CPU, a paid
"battery modification service" from a dealer, or the widely-shared DIY
fix of gluing a coin-cell holder inside the radio and wiring it to the
old pads *with a series diode*, because the original circuit tries to
charge a cell that must not be charged. An entire cottage industry
exists to service one component that should have cost nothing to make
serviceable.

Kestrel's requirement above is therefore specific about three things
that are cheap at design time and impossible afterwards: a **mechanical
holder** (the difference between a screwdriver and a soldering iron), a
**primary cell with no charge path** (the mistake the DIY diode fix
exists to correct), and **placement reachable without disassembling the
radio** — a board-5 layout constraint that will otherwise be assigned
the worst available spot, because board 5 is the most crowded board in
the design.

Two supporting notes. First, the expected service life is long — a
temperature-compensated RTC drawing a few microamps from a ~220 mAh
CR2032 runs for the better part of a decade — so this is a
once-in-the-radio's-life operation that should nonetheless be pleasant.
Second, **Kestrel degrades gracefully where the 7300 does not**: with
the three-tier time story (network, GPS, RTC), a dead cell costs
nothing but a few seconds of satellite acquisition at the next power-up,
where on a radio whose only timekeeper is that cell it means the clock
resets at every power cycle. The battery is the *least* critical tier
here — and it is the replaceable one.

*(A supercapacitor was considered and rejected: it never needs
replacing, but holds time for days-to-weeks rather than years, and a
radio that sits out a season should still know the date.)*

### 3. RP2350: a Pico 2 module, not a bare chip — SUPERSEDED 2026-09-15: bare RP2350B, fab-placed

**The decision — REOPENED 2026-08-31, see the note below.** The RP2350 is
only available in QFN packages (QFN-60 for RP2350A, QFN-80 for RP2350B) —
hand-soldering either with an iron is not a realistic ask of a kit
builder. Raspberry Pi
sells the chip pre-assembled onto a **Pico 2** module: a small carrier PCB
with the RP2350, its flash, and support circuitry already reflow-soldered
at the factory, broken out to **castellated edge pads** designed
specifically to be soldered into a host board by hand — the same role a
Teensy 4.1 plays on the **T41 main board**, the hardware Phoenix's firmware
runs on. (Phoenix is firmware, not a board — it's the T41-EP community's
hardware that carries the Teensy; Phoenix is the ground-up firmware
rewrite Kestrel descends from.) Board 5 sockets or solders down a Pico 2
exactly the way the T41 main board carries its Teensy.

> **IMPORTANT:** The premise above — *"hand-soldering either with an iron is
> not a realistic ask of a kit builder"* — **no longer holds.** On 2026-08-31 the
> owner reversed the kit-first buildability rule: Kestrel is primarily his own
> radio, shared openly, and **fine-pitch packages are now selected on merit and
> placed by fab PCBA** (decision-audit item 19; CLAUDE.md, "Buildable on a ham's
> bench — with the fab house doing the fine work"). The QFN objection that made
> this decision *"not optional"* is therefore gone, and a bare **RP2350B in QFN-80
> exposes 48 GPIO against the Pico 2's 26** — directly relevant to the tight
> RP2350 pin budget found at Stage B (~16–20 needed against 17 free).
>
> This is **not** a reversal by default. The Pico 2 is $5, socketed, replaceable if
> damaged, and carries its own crystal, flash, power and USB; a bare chip means
> designing all of that and handling the E9 erratum. **Decision-audit item 4 is
> REOPENED and re-decides at the work order's B2 pin-allocation pass** — not
> before, and not here. Everything below describes the Pico 2 path as it stands
> unless and until B2 says otherwise.
>
> **DECIDED 2026-09-15 (owner): board 5 carries a bare RP2350B, placed by the
> fab house, for its 48 GPIO** (decision-audit item 4). The mounting discussion
> below is historical. Board 5 now supplies what the module did — flash (or the
> RP2354B, with 2 MB stacked in the package), crystal, core-supply parts, USB
> boot, and debug — from Raspberry Pi's hardware design guide at B2. **Elsewhere
> in this document, "Pico 2" means the production MCU where it describes board 5,
> and remains correct only where it describes the development board used for
> Phase 4 loopback fixtures.**

**Mounting: solder the castellations directly, footprint permits pin
headers too.** Direct-soldering the module to plated through-holes at its
castellated edges is the standard, mechanically robust Pico-carrier
pattern — no reflow oven needed, an iron and solder wick handle it same as
any through-hole part. The KiCad footprint should also accept 1×20 female
headers at the same pad positions, so a builder who wants a
field-replaceable Pico 2 (in case of MCU-side firmware-flash trouble) can
choose that instead. Both options are iron-solderable; this is a
builder-preference choice, not an engineering one.

**Core allocation** (from the architecture study, restated here as the
board-5 firmware's job, detailed in the companion RP2350 firmware design
document): core 0 runs the sample-transport and link protocol; **core 1
runs the keyer and T/R sequencer with nothing else scheduled on it**,
which is what makes the 38 µs worst-case key-down-to-RF figure hold
regardless of what core 0 or the CM5 are doing.

**PIO allocation** (3 blocks × 4 state machines = 12 total):

| PIO block | State machines | Job |
|---|---|---|
| PIO 0 | Up to 4 | The four I²S/TDM streams (RX I/Q, TX I/Q, mic, speaker) — PIO's reason for existing on this board, since a Pi's own I²S peripheral cannot run four streams at once |
| PIO 1 | 1–2 **[PROPOSED]** | The CM5 sample link, implemented as a PIO SPI-slave program rather than the RP2350's hardware SPI peripheral — PIO's fractional clock divider hits 62.5 MHz exactly; the hardware SPI peripheral's coarser divider may not, and this keeps it free for other uses |
| PIO 2 | Reserve | Headroom for the portable/QRP variant roadmap item, and for whatever Q2 (mic/speaker TDM-slot vs. separate-line) resolves to needing |

The PIO-vs-hardware-SPI choice for the CM5 link is a firmware design
decision, detailed in the RP2350 firmware design document; it is noted
here because it affects nothing about board 5's copper (both approaches
use the same physical pins) — this is a firmware choice, not a layout one.

### 4. Interface A — the connector to board 4

Per the interface spec, this is a shielded FFC carrying exactly:

- BCLK, FSYNC, SD_RX, SD_TX, RESET_n (§2.2) — **board 4 masters the
  clocks**; board 5's PIO state machines slave to them.
- SCL, SDA — isolated I²C, 400 kHz, CM5-mastered configuration traffic
  only (Si5351 tuning, attenuator control, codec configuration).
- 3V3_ISO, GND_ISO — **board 5 supplies this.** The isolators physically
  live on board 4, on the analog side of the guard-ring; board 5's job is
  only to source clean isolated-domain power for their field side. No
  analog signal and no shared ground cross this connector, ever (interface
  spec §2.1).

Exact pin count, FFC pitch, and pin ordering are interface-spec Q1 —
unchanged here, still open, closes when Q2 (TDM-slot vs. separate-line for
mic/speaker) closes and the connector's full signal list is final.

### 5. Interface B — the CM5↔RP2350 link stays on-board

Unlike Interface A, this is not a connector — the CM5 and RP2350 (via its
Pico 2 module) are both on board 5, so the 62.5 MHz SPI link (interface
spec §3.1) and the UART control link (§3.2) are **controlled-impedance PCB
traces**, which is the reason this board is 6 layers rather than 2 or 4:
a clean, short, matched-length run between the CM5 connector footprint and
the Pico 2 footprint, routed away from the DDR-adjacent keepout the
architecture study flags as the layout discipline this board needs.

### 6. The one deliberate exception: the CM5 connector

Every buildability rule in this document set *used to say* "hand-solderable,
no reflow required" (reversed for package choice on 2026-08-31 — decision-audit
item 19; the section below is kept because its reasoning is still the clearest
statement of *why* the exception was unavoidable even under the old rule) — and
the CM5's own high-density board-to-board connector
pair is a genuine, acknowledged exception: it is a fine-pitch part that
essentially every CM4/CM5 carrier board in the hobbyist and commercial
world alike gets professionally reflow-assembled, including Raspberry
Pi's own official CM4 IO Board. Nobody hand-solders it with an iron, and
no design choice changes that — it is inherent to using a CM5 at all,
which this project already committed to in the architecture study, before
the buildability rule existed.

This is why the buildability rule in CLAUDE.md explicitly allows
fab-house SMT assembly as a builder *option*: for board 5, it stops being
optional for this one connector. The practical plan: order board 5's bare
PCBs with **partial SMT assembly** from the fab house — the CM5 connector
pair populated at the factory, everything else (Pico 2, passives,
connectors, the shield can) hand-populated by the builder same as every
other board in the set. This is a small, well-defined, cheap line item
(a handful of dollars per board at any fab offering SMT assembly), not a
demand for factory-grade tooling at the builder's bench.

### 7. Power tree (topology, pending exact numbers)

Board 5 does not generate its own supply from 13.8 V — that is board 8's
job (13.8 V in, star topology, LDO-regulated analog rails, the shutdown
handshake). Board 5 receives the **protected, supervisor-gated 13.8 V
digital branch** (architecture 2026-08-26, completed at part selection
2026-08-27) from board 8 over the digital-power connector already
listed in the EMC penetration schedule, and converts it **single-stage
to 5 V beside the CM5** — the architecture that survives the harness
arithmetic at the CM5's confirmed 5 A appetite (Chapter 9 §3). The
converters are **three TI TPS54560B** (60 V-rated, 5 A, HSOIC-8; the
exposed-pad exception on this board, with the back-side-via iron
technique documented in the assembly instructions): rail A feeds the
CM5 alone; rail B feeds the peripherals — the USB host port through
its AP2553W6 load switch; rail C makes **3.3 V** for the RTC, the GPS
breakout, local logic, and — through a second AP2553W6 gated by the
CM5's `M2_PWR_EN` — the M.2 slot (the once-listed 1.8 V rail is
deleted: nothing on the board needs it). All three run at the E3
scan's **840 kHz** best window (resistor-set; first in-band harmonic
at 12×), with compensation computed by the TI design method at that
frequency. Splitting the rails means a USB or NVMe load transient
never sits on the CM5's supply. The isolated field-side rail for
Interface A is an **SN6505B + Würth 750313638 + MCP1804** chain
(barrier review §5), its 420 kHz registered in E3. The Pico 2 module
accepts USB-typical 1.8–5.5 V on its VSYS pin per its own datasheet, which
gives board 5 wide latitude in what it hands the Pico 2 regardless of what
the CM5 turns out to need.

**Shutdown handshake, board 5's side:** the front-panel power button's
signal reaches the supervisor on board 8; board 8 asks the CM5 (over a
GPIO or the UART) to save state and halt; once the CM5 confirms halted (or
a timeout elapses), board 8 cuts power. Board 5's role is simply to route
that request/acknowledge signal between the button, the CM5, and board 8 —
the actual sequencing logic belongs to board 8's supervisor, detailed in
the board 8 design document.

### 8. Shield can

Per the EMC design (Rev 0.2): a **stock board-level SMT shield** — stamped
fence plus a snap-on lid, ordered as a normal BOM line item and populated
in the same assembly pass as everything else. Sized to cover the CM5
connector footprint, the Pico 2, and the DDR-adjacent routing the
architecture study flags as the highest self-generated radio-frequency
interference (RFI) risk in the radio. Exact footprint dimensions are a layout-stage decision (Q4);
picking the can's *catalog size* early enough to route board 5 against its
real keep-out is worth doing before layout starts, not after.

The can is also the CM5's **thermal path**, not just its shield: fins
and airflow don't exist inside a sealed can, so the in-radio cooling
follows the standard shielded-compute pattern — a thermal gap pad
conducts the SoC's heat to the can lid, and the can radiates (or
couples onward to the chassis). The official Raspberry Pi Cooler for
CM5 — a **passive** clip-on heatsink; Raspberry Pi's CM5 lineup has no
"active cooler" product, that name belongs to a Pi 5 accessory, and CM5
fan cooling comes from the IO Case or third parties — remains a
bench-and-IO-Board accessory. Detail is Q15, decided together with
Q4's can selection.

**Do the enclosure's internal shield plates make this can redundant?
No — asked and answered (2026-08-26).** The owner raised it directly
once the three-tier stack with grounded deck plates (Chapter 7 §3)
existed: if sheet metal already separates the zones, why keep the can?
Because the two shields work different frequency ranges, and the seam
rule (Chapter 7 §3) splits them cleanly. The deck plates are HF/VHF
barriers — solid sheet, but with cable cutouts and cm-scale edge seams,
which λ/20 forgives below ~300 MHz and nothing forgives at the CM5's
emission frequencies (a 4267 MT/s DDR bus and multi-GHz SoC clocks need
millimeter-tight containment). The can holds GHz *by construction*;
a plate assembly never will. Worse, without the can, every cable leaving
board 5 — DSI ribbon, front-panel harness, Interface A FFC, power —
originates centimeters from an unshielded gigahertz radiator, picks up
its near field, and carries it *through the plates' own cable cutouts*
into the RF deck: the plate can't stop what rides through its holes on
copper. With the can, that noise is contained at the source and the
plates only have to do the job they're actually good at — bulk zone
separation and the 100 W transmit field. This is the four-zone
defense-in-depth model working as designed (Chapter 7 §2): the layers
are nested, not alternatives. Two practical points seal it: the can is
also the CM5's thermal path (above), and it makes board 5's GHz
containment a *board-level* property — testable on the bench at
Phase 5's boards-5+8-first bring-up, months before an enclosure
exists — instead of a hope about final assembly. Cost of keeping it:
~$10–30 and zero builder skill. Cost of deleting it: re-coupling the
project's single biggest EMC risk to enclosure build quality.

**Mounting orientation: horizontal, made explicit (decided 2026-08-19).**
Board 5 mounts flat, standoff-mounted to the enclosure's bottom panel,
like every other board in the stack — not a vertical card in a
card-cage. This was already implicit in the clock-battery requirement
above ("reachable on removing the top cover" only parses for boards
lying flat under a removable lid) and in the shared 100 × 100 mm
module-grid convention every other board follows (hardware README); it's
recorded here as a stated rule rather than left to infer. Grounded in the
real T41 precedent — the Builders Manual has the whole board stack
standoff-mounted to the enclosure's *Bottom Panel*, not slotted into
guide rails — and in three practical reasons specific to board 5: the
CM5's thermal solutions all assume a horizontal board (the clip-on
passive cooler sheds heat upward, fan-equipped arrangements blow
downward, and the shield-can conduction path of Q15 wants gravity
holding pad contact); board 5's
own dense rear-panel I/O (USB-C ×2, Ethernet, GPS SMA, DATA jack,
amplifier key jack, §9) sits close to the rear panel without long cable
runs when the board decks in flat near it; and Front Panel Express is an
enclosure/panel shop, not a precision card-cage machinist, so a vertical
slotted arrangement would be fighting the chosen vendor rather than using
it. Exact position within the stack (height off the bottom panel,
distance from the rear wall) is still an E1/board-5-layout detail, not
decided here — only the orientation is.

### 9. Rear-panel I/O: two USB-C ports, Ethernet, and the M.2 socket

Board 5 carries the radio's data I/O, all committed now — before layout —
so none of it becomes a later hack (each of these either uses a routed
high-speed lane or a chassis hole, and neither can be patched in after
fabrication):

**USB-C #1 — the CAT gadget port.** Wired to the CM5's USB-C port
configured in **USB gadget/On-The-Go (OTG — a USB mode that lets a
single port act as either a host or a peripheral) mode**, presenting a
Communications Device Class Abstract Control Model (CDC-ACM — the USB
standard for "look like a serial port to whatever you're plugged into")
virtual serial port to whatever the operator plugs in — the same
mechanism the CM5's official IO Board uses for its own USB-C port, so a
well-trodden configuration, not a new one. Kestrel's CAT layer (ported
near-verbatim from Phoenix, Kenwood TS-480 emulation) talks over this
port exactly as it would over any serial CAT interface.

**The gadget presents multiple serial ports, not one (added
2026-08-19).** A composite USB gadget can expose several independent
CDC-ACM interfaces alongside the audio-class interface, and the
requirement is **at least two, ideally three**: one for the logging
program, one for the digital-mode application, one spare for whatever
the operator is debugging — the same arrangement the IC-7300MK2 ships
as "dual virtual COM ports," and for the same reason. It costs nothing
but configuration; a single port would force operators into the COM-port
sharing utilities the ham world has tolerated for twenty years.

**Why the second USB-C cannot be a second gadget port, stated so nobody
tries.** USB device mode requires a dedicated device controller, and
the CM5 has one. USB-C #2 is host-only *by hardware* — the radio is the
host there. Serving a **second computer** is therefore a network job,
not a USB job (§ the network API), with the DATA jack available as an
independent analog audio path for a second machine that wants wires.
This is not a limitation the design regrets: one cable to one computer,
and the network for everything else, is the cleaner arrangement anyway.

**USB-C #2 — a host port.** Wired to one of the CM5's host-capable USB
interfaces: a keyboard for the HDMI console mode, a flash drive for
exporting logs and recordings or applying software updates offline, USB
audio accessories. Unlike the gadget port this one **sources 5 V**, so
its supply rail is a small line item in board 5's power budget (drawn
from board 5's own point-of-load 5 V output, current-limited at the
port — and that
current limiter is **a linear load switch, not another switching
converter**: a converter here would add an unplanned switching frequency
to the clock plan for no benefit, per the noise analysis). Exact
interface allocation against the CM5's available USB lanes is confirmed
at datasheet review alongside Q1.

#### The data path: three routes, one of them free

"Support digital modes" means something different here than on a
commercial radio. On an IC-7300 it means *present a sound card so an
external computer can do the work*, because the radio's fixed-function
digital signal processor cannot run anything else. Kestrel already **is**
a Linux computer with roughly 90% of its block budget idle (Chapter 3),
so the same job has three routes, and they need different things:

**Route 1 — self-hosted, no external computer.** WSJT-X, fldigi, or
JS8Call runs on the CM5 itself, alongside the radio application. Audio
moves between them through virtual sound devices rather than wires, and
the control link is a local socket rather than a cable. This is the
version the 7300 class structurally cannot do, and it costs no hardware
at all — it is a software and packaging problem, deliberately left to
post-first-light work.

**Route 2 — tethered to a computer, over the existing USB-C.** The
gadget port (USB-C #1, above) presents its Communications Device Class
Abstract Control Model serial port **plus a USB Audio Class 2 (UAC2 —
the USB standard for "look like a sound card") interface**, as one
composite gadget. This is the modern commercial convention (it is what
the IC-7300MK2's USB-C offers) and it is the **only** route for
software that cannot run on the radio itself — VARA HF for Winlink is
Windows-only and closed-source, so a tethered Windows machine is the
sole way to reach it. Adding the audio function is a configuration
change on a port already committed and already routed: **no new hole,
no new part, no layout impact.** It is recorded here because it must
appear in the port's specification and its bring-up test, not be
discovered during Phase 5.

**Route 3 — the rear DATA jack, for equipment that has no USB at all.**
A **6-pin mini-DIN** carrying line-level receive audio out, line-level
transmit audio in, a PTT input, and a squelch/busy output. The audio is
deliberately **independent of the front-panel volume and microphone gain
controls** — that fixed-level property is the entire point of a data
jack, and the reason a soundcard interface plugged in here behaves the
same at any knob setting. It serves hardware terminal node controllers
and modems, older interfaces of the SignaLink class, and any station
computer whose USB audio is uncooperative. The connector is standard,
cheap, and hand-solderable, and the cable is one every operator already
owns.

> **NOTE:** Route 3 is the one genuinely optional item in this section.
> If Route 2 proves sufficient in practice, the DATA jack is a hole in
> the shield and four audio-rectification paths bought for very little —
> see Q12. It is designed in now because a jack omitted from the rear
> panel cannot be added later, while a jack fitted and unused costs
> nothing but its penetration treatment.

**How the data audio reaches the codec** is not free, and it touches an
already-open question. Fixed-level receive audio is a tap taken *ahead*
of the volume control, and the transmit input is an alternate source
selected in place of the microphone — so the jack needs either an
additional converter channel or an analog multiplexer ahead of the
microphone's. Either way it changes the channel count Q2 is deciding, so
**Q2 now has to answer for the data path as well as microphone and
speaker.**

#### The amplifier key line — the gap this exercise actually found

Reviewing the rear panel for a data port surfaced something missing
outright: **Kestrel has no way to key an external amplifier.** Chapter 4
notes that amplifiers and tuners can poll the CAT port, and they can —
but polling is not keying. An amplifier needs a hard contact closure a
few milliseconds *before* radio-frequency energy appears at its input,
and released *after* it stops, because switching an amplifier's relays
with power already flowing burns the contacts. A 100 W radio is exactly
the radio someone puts in front of a kilowatt amplifier, so this is a
real omission rather than a nicety.

It is fixed with a rear **RCA jack** and, more importantly, with **where
the signal comes from**. The amplifier key is a hard-real-time
sequencing output: it belongs to the RP2350's transmit/receive
sequencer, on core 1, alongside the relay and bias it already orders —
**never** to a general-purpose output toggled by Linux. Routing it
through the CM5 would put a relay-protection path through a
non-deterministic scheduler, which the project's load-bearing rule
forbids. Chapter 12's sequencer gains the amplifier key as its new
first and last step, with its own settle delay, and the existing
logic-analyzer bring-up test (Phase 4) extends to cover it at no extra
cost.

The electrical side has to respect what is actually out there: modern
amplifiers key with a low-voltage, low-current closure, but plenty of
older equipment keys a relay coil at up to 150 V and 100 mA, and some
older designs key with the opposite polarity. The design assumes the
legacy case — a relay or suitably rated switching element with flyback
clamping and a transient-voltage-suppression device — rather than a bare
transistor sized only for modern gear.

**Band data is deliberately not on this jack.** Automatic band switching
for an amplifier or tuner rides the CAT port, as Chapter 4 already
plans and as modern accessories expect. Adding four binary-coded-decimal
band lines would mean a bigger connector and four more treated
penetrations for a convention that is on its way out.

#### Transverter-ready: how 2 m and 70 cm happen without redesigning the radio

Native 144/432 MHz operation is **physically outside Kestrel's
architecture** — ~~the Tayloe detector's 4×-frequency clock would need
592 MHz (2 m) or ~1.74 GHz (70 cm) from an Si5351 that tops out near
200–225 MHz~~ *(that specific obstacle vanished with the Tayloe front end on
2026-08-31, item 27)*, **and the conclusion is unchanged for the reason stated
next**: boards 1–4 are HF designs in filters, switching, and layout
practice. The Rev B direct-sampling front end doesn't reach
either (an HF analog-to-digital converter undersamples to 6 m, not
440 MHz). The amateur world's standard answer is the right one here: a
**transverter** — a bought module (SG Labs / Down East Microwave class,
~$100–300 per band, satisfying the buildability rule) that converts
each band to a 28 MHz intermediate frequency the radio already speaks.

What Kestrel commits now, while it is nearly free (decided 2026-08-18):

- **A reserved rear-panel transverter IF port** — the penetration
  schedule row above. A hole reserved in the drawing costs nothing; a
  hole added after fabrication is the exact failure the schedule
  exists to prevent.
- **Transverter keying rides the amplifier key jack** — a per-band
  configuration flag routes the same RP2350-sequenced closure (Chapter
  12 §2.1, including its settle times and the un-mute ordering) to the
  transverter instead of an amplifier. No new hardware, no new firmware
  path — a configuration bit on one that exists.
- **The software roadmap items, all CM5-side, none touching the
  determinism boundary:** band-table entries for 2 m/70 cm (the
  portability rules already made band data runtime values);
  **transverter offset handling** in the VFO, display, logging, and
  CAT reporting (the one genuinely fiddly piece — sign conventions and
  LO-inversion cases); per-band power/IQ calibration entries; and a
  compliance-test-plan extension when the bands go live. One honest
  limitation recorded: the **TS-480 CAT emulation cannot express
  144/432 MHz** (the real TS-480 is an HF+6 m radio) — day-one
  operation uses client-side transverter offsets, which WSJT-X and
  hamlib support natively; the clean long-term options are a TS-2000
  emulation mode (a Kenwood sibling that does speak VHF/UHF) or the
  Kestrel-native network API, which has no vocabulary limits.

A noted convergence rather than a plan: the selected PA device
(RD70HVF1C) is itself a VHF/UHF part characterized through 520 MHz, so
a future dedicated 2 m/70 cm amplifier module could share the device
selection and purchase channel. The bottleneck was never the PA; it is
the LO chain, and the transverter carries that.

Frequency stability at 432 MHz is the last piece the plan already
covers: 0.5 ppm of TCXO drift is ~200 Hz there — marginal for FT8
alone, comfortable with the GPS receiver's discipline, and another
quiet argument for the Rev B GPS-disciplined-reference path.

#### GPS: the answer to a question digital modes ask and the radio cannot currently answer

The reserved SMA in Chapter 7's penetration schedule becomes a
**committed GPS receiver**, for a specific reason. FT8, FT4, and JS8 are
transmit/receive slot protocols: they need the radio's clock correct to
within roughly a second, and decoding degrades badly beyond about two.
Networked at the desk, the Ethernet jack solves this through the Network
Time Protocol (NTP) and nothing more is required. **In the field it is
unsolved** — Kestrel deliberately has no wireless networking (Chapter 2),
its network cable is unplugged by design, and the CM5 carries no
battery-backed real-time clock. A radio that does FT8 at home and cannot
do it from a summit is not the portable radio this project claims to be.

**The module** is a standard u-blox NEO-M8N/M9N-class receiver **on a
breakout module**, plugged or soldered onto board 5 the same way the
Pico 2 is (Chapter 8, §3) — satisfying the buildability rule the same
way, since the bare receiver is a fine-pitch part and the module is not.
Its pulse-per-second (PPS) output is accurate to tens of nanoseconds,
which is roughly seven orders of magnitude better than these modes
need; the requirement is met with enormous margin by the cheapest part
in the category.

**The interface, and which side of the boundary it lands on.** The
receiver presents National Marine Electronics Association (NMEA)
sentences over a serial line plus the PPS edge, and both go to **the
CM5, not the RP2350**. This looks like it contradicts the determinism
rule and does not: time-of-day is a soft-real-time concern — the
standard `gpsd`/`chrony` arrangement disciplines the system clock on the
Linux side, and nothing about transmit timing depends on it. The
RP2350's 38 µs guarantee is a *relative* timing property of its own
clock and is unaffected by what the wall clock says.

**What it buys beyond time:** the operator's grid square, populated
automatically for digital-mode exchanges and the log, instead of typed
in and forgotten after a move; position for portable operation; and a
documented upgrade path — a disciplined frequency reference is the
natural companion to the Rev B direct-sampling front end, whose
sample-clock cleanliness Chapter 3 identifies as the thing standing
between Kestrel and the ~105 dB benchmark. **Rev A scopes the receiver
to time and position only.** Frequency discipline needs an oven-
controlled oscillator and a control loop, which is its own project; the
SMA and the module choice leave the door open without walking through
it.

**The electromagnetic problem is the real work, in both directions.** A
GPS receiver is a sensitive wideband receiver at 1575.42 MHz living
inside a box with a 100 W transmitter, and it is also a digital device
with its own ~26 MHz reference whose harmonics land squarely in the
high-frequency bands Kestrel is trying to hear. So it gets treated as
both a victim and an aggressor: **its own shield can** (not merely a
corner of board 5's), the bandpass filter already anticipated in the
penetration schedule, an **external active antenna** — a receiver
buried in a bonded metal enclosure sees no satellites, so the antenna is
always outside and its bias is injected inside the shielded volume — and
a **mandatory row in the V1 birdie survey**, run with the receiver
powered and tracking. If it raises the noise floor or plants a birdie in
a band, that is a bring-up finding to place, exactly as the switching
regulators are placed (Chapter 7, §5).

**Gigabit Ethernet.** A rear-panel RJ45 jack with integrated magnetics,
wired to the CM5's on-module Ethernet interface. This is the deliberate
counterpart to the no-Wi-Fi module choice (§2): the radio gets network
access — remote CAT, future I/Q streaming to a desktop console, time
sync — through a cable that unplugs in the field, instead of a 2.4 GHz
transmitter permanently inside an HF receiver. The jack's transformer
magnetics provide galvanic isolation by construction; the EMC treatment
is in the penetration schedule below.

**M.2 socket (NVMe storage).** The CM5's PCIe lane routes to an **M.2
socket** accepting a standard NVMe drive (both defined in Chapter 3's
headroom section). The socket ships
**empty** — the OS, application, and calibration data all live on the
eMMC, and nothing requires a drive to be present. It exists so
storage-hungry future features (extended raw I/Q recording most of all —
a $40, 500 GB drive holds roughly 90 hours at 192 kHz) are a drive the
builder clicks in, not a board respin. The socket is inside the chassis
(no penetration), sited outside the shield can, and its PCIe pair
routing joins the same controlled-impedance discipline as the SPI link
(§5). A drive is the one component on this board a builder installs
tool-free.

**No capacity limit — but a recommended drive class (added
2026-08-19).** Nothing in the architecture cares how large the drive is:
the filesystem scales past any drive that exists, and the recording
workload is about **1.5 MB/s** — a rounding error against even a single
PCI Express lane. What *does* constrain the choice is that this drive
lives **inside a sealed, shielded enclosure whose fan is deliberately
off during receive**, so the real limits are power, heat, and the
switching noise every drive's onboard regulators make (Chapter 7's
placed-birdie concern, applied to a part this project does not design):

- **Socket: M.2 2280**, with standoff positions for shorter 2242/2260
  drives — the widest compatibility, closing the remaining half of Q7.
- **Recommend single-sided, DRAM-less, modest-speed drives.** The
  workload never approaches any modern drive's capability, so buy the
  cool and quiet one, not the fast one: single-sided runs cooler and
  clears a crowded board; DRAM-less idles lower; a Gen3-class drive is
  already a hundred times faster than needed.
- **Power management must be enabled** (link and device low-power
  states). A drive left in a high-power idle burns 1–2 W continuously
  for nothing — a meaningful bite out of a 13–20 W receive budget, and
  heat inside a box with no airflow.
- **Practical sweet spot: 500 GB to 1 TB** — 90 to 180 hours of
  continuous I/Q. Larger works and is not discouraged; it is simply
  answering a question few operators ask, since nobody reviews 300
  hours of recording.
- **The build guide names a measured-clean model** once the V1 birdie
  survey has been run with one, per the noise analysis — "any NVMe
  drive" invites a lottery on an unpublished switcher.

Every one of them is EMC-treated per the penetration schedule:
common-mode choke on the USB data pairs, ferrite on VBUS, ESD arrays,
shells bonded to chassis at the jack; the Ethernet jack shielded and
bonded with its magnetics doing the isolation work; the DATA jack's four
signal contacts treated per-pin exactly like the microphone jack; the
amplifier key jack clamped for an inductive load in someone else's
equipment; and the GPS antenna entry bandpass-filtered with its module
canned separately.

### 10. Board 5's row in the chassis penetration schedule

Cross-referencing the EMC design's schedule (§4 there) for the
penetrations specific to this board:

| Penetration | Treatment |
|---|---|
| Interface A FFC (to board 4) | Shielded, drain terminated both ends |
| FFC to board 6 (DSI + touch + backlight; HDMI removed 2026-08-26) | Ferrites at the shield-can boundary, pair-length matched (display design) |
| Harness to board 7 (front panel) | Twisted pairs, ferrite where it enters the digital island |
| Digital power + shutdown-handshake lines from board 8 | Feedthrough at the can boundary |
| Rear-panel USB-C ×2 (CAT gadget + host) | Per §9: common-mode chokes on data pairs, VBUS ferrites, ESD, shells bonded at the jacks |
| Rear-panel Ethernet (RJ45) | Shielded magjack bonded to chassis; transformer magnetics provide galvanic isolation; common-mode choke integrated in the magnetics; tested in the V1 birdie survey with a cable attached (a plugged-in Ethernet cable is an antenna, same as HDMI) |

The M.2/NVMe socket is internal — no chassis penetration. **Board 5
hosts the rear-panel HDMI console jack on its rear edge** (decided
2026-08-26, reversing an earlier board 6 allocation that predated the
enclosure floor plan): the CM5's HDMI signals originate on board 5's
copper, board 6 sits behind the front panel while the jack is a rear
penetration, and moving it keeps the fastest signals in the radio off
any inter-board cable entirely. Chapter 13's own open-items list had
already placed the jack's ESD network on board 5 — this decision
resolves that internal inconsistency toward the geometrically correct
side. Rear-edge crowding (now seven connectors) is the acknowledged
cost, absorbed at layout.

### 11. Buildability checklist for this board

Applying CLAUDE.md's rule concretely, board by component:

| Component | Buildable how |
|---|---|
| CM5 connector | Fab-house partial SMT assembly (§6) — the one exception |
| ~~Pico 2 (RP2350)~~ **RP2350B** | **Fab-placed (JLCPCB partial assembly)** — item 4, 2026-09-15; ~~hand-soldered castellations or header socket~~ |
| Shield can | Stock SMT part, solders in the normal assembly pass, lid press-fits |
| Passives, connectors, USB-C jacks, RJ45 magjack, M.2 socket | Ordinary hand-solderable SMD/THT (the M.2 connector's pins are fine-pitch but a standard hand-solderable part; if it proves troublesome it joins the CM5 connector in the fab-house partial-assembly pass) |
| NVMe drive (optional) | Tool-free click-in — not soldered at all |
| Everything else on this board | Hand-populated from a Mouser/DigiKey BOM |

### 12. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| ~~Q1~~ | ~~CM5 module's exact input rail voltage/current~~ — **closed 2026-08-26 from the product spec block** (owner-supplied, from the CM5016064 listing): the module takes a **single +5 V input, up to 5 A** (25 W envelope; the spec words it as "supports USB PD for up to 5A @ 5V" — on board 5 it's just a regulated 5 V rail, no PD negotiation involved). Board 8's digital rail + board 5's point-of-load regulator size against 5 V at 5 A for the module, plus the Pico 2 and peripherals on top. Final regulator part selection at the board 5/8 detail pass; re-confirm against the full CM5 datasheet at layout | ~~Board 8's digital-rail spec~~ | Closed (part selection remains) |
| Q2 | *(shared with interface spec)* Mic/speaker **and the DATA jack's fixed-level pair**: TDM slots vs. separate I²S lines, and whether the data path needs its own converter channels or an analog multiplexer ahead of the microphone's | Interface A pin count; PIO 0 program design | Codec selection |
| Q3 | PIO-based vs. hardware-SPI-peripheral implementation of the CM5 link | RP2350 firmware design, not board 5 layout | Firmware design document |
| Q4 | Shield can catalog footprint/size selection | Board 5 layout keep-out | Before layout starts |
| ~~Q5~~ | ~~Pico 2 mounting: solder-down only, or ship the header-socket option too~~ — **moot 2026-09-15**: item 4 replaced the module with a fab-placed RP2350B | BOM, assembly instructions | — |
| ~~Q6~~ | ~~CM5 second HDMI output breakout: which FFC pin group~~ — **closed 2026-08-26: none.** The HDMI console jack moves to board 5's rear edge (§10), so HDMI never leaves board 5 and the board 6 FFC carries only DSI, touch, and backlight | — | Closed |
| ~~Q7~~ | ~~M.2 socket: include or forgo~~ — **decided 2026-08-18: included** (§9); **key/length closed 2026-08-19: M.2 2280 socket with standoff positions for shorter drives** — widest compatibility, and the drive-class guidance (single-sided, DRAM-less, power management on) is in §9 | ~~Board 5 layout~~ | Closed |
| ~~Q8~~ | ~~Ethernet: commit or leave unrouted~~ — **decided 2026-08-18: rear-panel RJ45 included** (§9). Remaining detail: magjack part selection (integrated-magnetics, shielded, EMC-grade) | Board 5 BOM | Component selection pass |
| ~~Q9~~ | ~~Second USB-C host port: which CM5 USB interface~~ — **mapping closed 2026-08-26 from the product spec block**: the CM5 provides 1 × USB 2.0 (the OTG/gadget-capable controller — that's the CAT gadget port) plus **2 × USB 3.0 host ports with simultaneous 5 Gbps**. The rear host port maps to USB 3.0 #1; **USB 3.0 #2 is spare** — unrouted headroom for a future internal or rear accessory. Remaining: the host port's sourced-5 V current limit (a current-limit switch part choice, e.g. 1.5 A class) at the detail pass; re-confirm controller roles against the full datasheet at layout | Board 5 layout | Mapping closed (current-limit part remains) |
| Q10 | Amplifier key switching element: relay vs. rated solid-state device, and the voltage/current/polarity envelope to support (legacy gear keys up to ~150 V at ~100 mA, some with reversed polarity) | Board 5 BOM; the jack's protection network | Component selection pass |
| Q11 | GPS module placement and canning — **narrowed 2026-08-27: the purchased SparkFun NEO-M9N breakout mounts as a daughterboard** (it carries its own SAW filter, LNA, and active-antenna bias, so board 5 needs no GPS RF chain at all; schematic B5-06). Remaining: whether the daughterboard gets its own can, and where the rear-SMA coax runs relative to the can wall | Board 5 layout; V1 birdie survey setup | Board 5 layout + first birdie survey |
| Q12 | Whether the rear DATA jack survives to production, or USB Audio Class 2 (Route 2) proves sufficient and the jack is dropped to save a penetration and four audio-rectification paths. *(Drawn meanwhile 2026-08-27 on schematic B5-05 with the de-facto standard 6-pin data pinout — TX audio / GND / PTT / RX 9600 / RX 1200 / squelch — so SignaLink-class gear plugs straight in if it survives). New weight on the survive side, 2026-08-28: the owner owns SCS P4dragon DR-7800 PACTOR modems, and this jack plus the USB host port plus Pat = fully self-hosted PACTOR Winlink — the jack's strongest concrete use case yet)* | Rear-panel drawing; board 5 codec channel count (with Q2) | After first digital-mode operating experience |
| ~~Q13~~ | ~~Field time source beyond GPS~~ — **closed 2026-08-19: yes, a battery-backed real-time clock joins board 5** (I²C RTC + coin-cell holder, a few dollars). The radio then keeps FT8-grade time through a cold start in a valley with no satellites and no cable: GPS disciplines the clock when it can, the RTC carries it when it can't, NTP wins at the desk. Part selection closed 2026-08-27 with the schematic: **DS3231M** on the I2C1 bus, CR2032 in a mechanical holder per the Chapter 7 serviceability requirement (schematic B5-06). The CM5's own integrated RTC was considered and rejected — its plain crystal cannot hold FT8-grade time off-grid the way the DS3231's 2 ppm TCXO can; the CM5 VBAT pin is left unconnected | — | Closed |
| Q14 | Transverter IF port detail: drive level, receive-path routing (shared with the main port via switching vs. dedicated low-level tap on board 4), and connector wiring | Board 4 detail pass; rear-panel drawing | Board 4 exciter/receive detail |
| Q15 | CM5 thermal path inside the shield can: a finned cooler is a bench accessory only (fins in a sealed can sit in dead air, and the can is too low for one anyway) — the in-radio answer is conduction, the standard shielded-compute pattern: thermal gap pad from the SoC to the can lid, the can as radiator, optionally coupled onward to the chassis; a perforated stock can (mm-scale holes, waveguide-below-cutoff, same physics as the fan vent) adds convection without breaking GHz containment. Pad thickness, can height, and chassis coupling are one decision with Q4's can selection. Note: the enclosure height math of 2026-08-19 (Chapter 7 §3) budgeted an active cooler in the electronics stack — resolving this toward conduction only *shrinks* that stack, and the case height is display-bound (~120 mm) regardless, so no recorded dimension changes either way | Board 5 layout, Q4, enclosure thermal design | Board 5 detail pass, verified at Phase 5 bring-up with the V1 survey's DSP-under-load state |

## Chapter 9 — Board 8: Power and Supervisor

*13.8 V in, every other rail in the radio out: the star-ground power architecture, the shutdown handshake, and the protection that has to work whether or not the CM5 is even running. Rev 0.1 draft — written from the architecture study and the EMC design, before any hardware exists. August 2026.*

### In a nutshell

Board 8 is the reason the build strategy tests **boards 5 and 8 first** —
if this board's soft-start doesn't work, or its shutdown handshake stalls,
or its star ground turns out not to be a real star, nothing downstream can
be trusted. Three jobs, in order of how badly they fail if skipped:

1. **Take 13.8 V at up to 23 A and not let that current become a signal
   the receiver can hear** — the star-topology, keep-the-PA-feed-alone
   discipline the EMC design already calls "sacred."
2. **Generate every other rail from that one input**, analog rails through
   LDO post-regulation, digital rails through fixed-frequency switchers
   with spread spectrum off (the EMC design's placed-birdie strategy),
   never the other way around.
3. **Own the shutdown handshake and the protection that has to survive the
   CM5 crashing** — soft-start, reverse-polarity, over-voltage, and the
   power-button sequence that lets the application save state before
   anything loses power.

### 1. What this board has to do

| Requirement | Source |
|---|---|
| 13.8 V in on Anderson Powerpoles, ~23 A transmit / ~2 A receive | Architecture study; hardware facts in CLAUDE.md |
| 23 A PA feed: short, heavy, physically separated, never touches signal ground | Architecture study; EMC design §6 |
| Separate analog/digital ground domains, one deliberate tie point | Architecture study; EMC design §6 |
| LDO post-regulation on every analog rail | Architecture study |
| Fixed-frequency switchers, spread spectrum off, harmonics planned out of every amateur band | Architecture study; EMC design §5 |
| Soft-start | Architecture study board-set table |
| Reverse-polarity and over-voltage protection | Architecture study board-set table |
| Shutdown handshake: button asks → application saves and halts → supervisor cuts power | Architecture study |
| 4 layers, 2 oz copper, 23 A path | Architecture study board-set table |
| Digital rail delivered to board 5 over a dedicated connector | Board 5 design §7 (this document set) |
| Fan power/tach feedthrough | EMC design §4 penetration schedule |
| Every switcher's harmonics planned against the amateur band plan | EMC design §5, open question E3 |
| Input voltage and current sensing placed to serve **measurement as well as protection** — the supply telemetry (volts, amps, session watt-hours) feeds the UI's battery page, added 2026-08-19 | Chapter 4's software backlog; engineering analyses §4.4 (the receive-power budget this makes into a live instrument) |

### 2. The star ground, stated as a rule

**The 23 A PA return runs alone.** From board 1 (the PA) through board 8
to the negative supply terminal, short, heavy, physically separated from
every other conductor on the board — the EMC design's grounding rule §6
restated here because board 8 is where it gets implemented in copper, not
just stated in prose. A milliohm of shared path at 23 A is 23 mV of
transmit-frequency ripple injected into whatever shares it — 60 dB over
the receiver's entire dynamic range. This is not a routing nicety; it is
the difference between a receiver that works at 100 W and one that
doesn't.

**One deliberate analog–digital ground tie**, on this board, at a single
point — everywhere else, boards stay on their own ground domain and the
interface spec's isolation barrier keeps them apart.

### 3. Rail plan

| Rail | Feeds | Regulation | Notes |
|---|---|---|---|
| 13.8 V raw (protected) | Board 1 (PA) directly | Soft-start, reverse-polarity, over-voltage only — no regulation, the PA wants the raw rail | The 23 A path; never shares a via, plane pour, or connector with anything below |
| **Digital 13.8 V branch → board 5 (architecture 2026-08-26; completed at part selection 2026-08-27)** | Board 5's on-board 5 V converters (thence CM5, Pico 2, NVMe, USB host port) | Protection + supervisor-gated soft-start only — no conversion on board 8 | The CM5's confirmed 5 V / 5 A appetite made direct 5 V delivery fail the harness arithmetic (50 mΩ of round-trip harness drops 0.35 V at 7 A-class load — outside tolerance), so conversion happens beside the CM5. The 2026-08-26 decision provisionally interposed an ~8–9 V intermediate buck here; part selection (2026-08-27, owner-approved) found the selected 60 V converter (TI TPS54560B, two of them on board 5, resistor-set to the E3 scan's 840 kHz window) takes the protected battery rail directly — the middle step bought nothing, so the intermediate buck is deleted. Board 8 ships the protected, soft-start-gated 13.8 V digital branch at ~2–3 A; one fewer switcher in the box |
| Board 9 relay rail (added 2026-08-26; drawn 2026-08-27) | The antenna tuner's relay bank, actuation gated by the RP2350 | **Fused, unregulated 13.8 V branch (`+13V8_RELAY`)** — 12 V-class relays are happy at 13.8, and an honest name beats a pretend regulator; schematic B8-03 | The rail plan predated board 9's existence — row added so the inventory is complete |
| PIN-diode reverse-bias supply (added 2026-08-26) | Board 2's full-break-in receive-path switch | **Generation point genuinely open**: centrally here on board 8, or locally on board 2 | PIN receive isolation typically wants a higher or negative bias voltage; decided at the board 2 detail pass — the row exists so it can't be forgotten |
| Analog rails → boards 3, 4 | RF/codec/synthesizer supplies | LDO post-regulation, fed from a switcher upstream | The switcher noise gets stripped before it reaches anything that touches a signal path |
| Front-panel rail → board 7 | MCP23017 expanders, 18 switches, **and 4 DuPPa rings — 192 individually addressable RGB LEDs (re-marked 2026-08-26; the old “small, low-noise load” description predates the encoder decision)** | Sized at board 7 integration | The LED brightness cap is a design parameter, not a preference — worst-case full-white draw is amps, capped draw is modest. EMC note: addressable-LED data is a fast serial waveform on an unshielded panel harness — one more reason the braided-sleeve option (Rev 1.36) stays live |
| Display rail → board 6 | DSI panel, backlight boost | Kept off the RF ground per the display design; switching frequency planned like every other switcher | See E3 |

**[PROPOSED — pending E3]** every switcher on this board (and the
backlight boost on board 6, which the display design already flags as
needing the same discipline) gets its frequency chosen so no harmonic
lands in an amateur band at any dial setting, worked out once as a
spreadsheet across 160 m–6 m. This board is where that spreadsheet turns
into actual part selection.

### 4. Soft-start and protection

**Soft-start** holds the PA rail (and the rest of the board's outputs)
back until the supply has stabilized and, per the architecture study,
until **the CM5 confirms it has halted** on the shutdown path — soft-start
is not just a power-up behavior, it is the same mechanism the shutdown
handshake uses in reverse.

**Reverse-polarity protection**: a series element (a metal-oxide-
semiconductor field-effect transistor (MOSFET)-based switch, not a
diode — a diode drop at 23 A is real wasted heat) between the Powerpole
input and everything downstream, sized for the transmit current.

**Over-voltage protection**: a crowbar or disconnect stage sized for
whatever fault the supply side can realistically produce (a bad bench
supply, a miswired battery) — protects the PA and the digital rails alike
from an input fault, independent of anything the CM5 or RP2350 are doing.

**None of this depends on the CM5.** Consistent with the project's whole
determinism-boundary premise, board 8's protection is a hardware behavior,
not a firmware one — the same discipline the RP2350's trip latch uses for
SWR/over-current/over-temperature, restated here for the supply side.

**The supervisor is a named part now (decided 2026-08-26).** The record
had been split — this chapter said “board 8's supervisor” while the
build strategy's heritage line said “the RP2350 supervises” — and
neither answered who is *awake when the radio is off* to see the power
button (the RP2350 lives on unpowered board 5 in that state). Resolved:
**a small always-on supervisor microcontroller on board 8** — an
ATtiny-class part on a microamp-standby low-dropout regulator, the
T41's ATTiny85 soft-power block “grown up” exactly as the build
strategy forecast — owning the power button, the soft-start switches,
the halt-acknowledge timeout, **the battery-telemetry
analog-to-digital conversion** (the volts/amps/watt-hours sensing this
chapter already requires), and **the fan drive** (consolidating E4's
ownership). The division of authority is now three-way and clean: the
RP2350 is the *transmit* authority, the supervisor is the *power*
authority, and the CM5 is advisory to both. Its firmware is a few
hundred lines of deliberately dull plain C, in the family the project
already writes.

### 5. The shutdown handshake, in full

The architecture study states it in one sentence: "the button asks, the
application saves and halts, the supervisor then cuts power." Expanded
into the actual sequence, cross-referenced against board 5's role (§7 of
that document):

1. **Operator presses the front-panel power button** — wired to board
   8's always-on supervisor MCU, the one part guaranteed awake in every
   power state, radio-off included (this is what makes soft power-on
   possible at all). The deterministic-debounce rule for front-panel
   inputs is satisfied by the supervisor owning this one input
   directly.
2. **The supervisor asks the CM5 to halt** over a dedicated
   general-purpose input/output line, and informs the RP2350 — path
   architecture decided 2026-08-26; only the connector pinout remains
   (Q2).
3. **The CM5's application saves state** (calibration, last-used
   frequency/mode, whatever storage's versioned JSON model holds) and
   signals it has halted, or a **timeout** elapses if it doesn't.
4. **The supervisor cuts power** — soft-start's "hold back until stable"
   logic runs in reverse here: rails come down in a controlled order
   rather than all at once.

**Failure mode, stated explicitly:** if the CM5 hangs and never
acknowledges, the supervisor must still cut power after the timeout —
otherwise a crashed CM5 becomes a radio that can never be turned off from
the front panel. This is the same "receive is always the fail-safe"
philosophy the interface spec applies to link loss (§3.4 there), applied
here to power-down instead of transmit.

### 6. Fan power

Per the EMC design's penetration schedule: feedthrough capacitors in the
compartment wall, ferrite on the harness, brushless fan preferred (no PWM
switching noise on the supply) or the PWM drive filtered if a PWM fan is
used instead. **Ownership decided 2026-08-26: the fan drive belongs to
the supervisor MCU** (§4) — thermal management must work during boot,
during a CM5 crash, and during shutdown, which is precisely the
supervisor's always-on jurisdiction. E4's remaining half is the drive
scheme detail (voltage vs. filtered PWM), at the thermal design pass.

### 7. Buildability

Every part on this board is ordinary through-hole or hand-solderable SMD:
the soft-start FET, reverse-polarity FET, switching regulator ICs (SOIC/
QFN-with-exposed-pad packages that hand-solder fine with a decent iron and
flux, unlike the RP2350's finer-pitch QFN), Powerpole connectors, bulk
capacitors. Nothing on this board needs the CM5-connector exception board
5 requires — board 8 should need no fab-house assembly at all.

### 8. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| E3 *(shared with EMC design)* | Switching-frequency spreadsheet: every regulator on this board plus the backlight boost, against every amateur band | Regulator IC/inductor selection | Board 8 detail layout |
| ~~E4~~ *(shared with EMC design)* | ~~Fan drive scheme~~ — **closed 2026-08-27: a 4-wire PWM fan** (Intel pinout), 25 kHz PWM and tach from the supervisor, 12 V from an L7812 linear regulator off the *switched* branch — the fan cannot run in standby, because a linear regulator's quiescent current on the always-on rail would wreck the 51 µA budget. Drawn: schematic B8-05. Fan-size selection itself stays with the thermal design | — | Closed (scheme) |
| ~~Q1~~ | ~~Digital rail voltage for board 5~~ — **architecture closed 2026-08-26** (conversion beside the CM5; direct 5 V delivery fails the harness arithmetic); **completed at part selection 2026-08-27: the answer to "exact intermediate voltage" is 13.8 — no intermediate conversion.** The selected 60 V TPS54560B converters on board 5 take the protected battery branch directly, so the provisional ~8–9 V buck is deleted (owner-approved; §3) | ~~Regulator selection~~ | Closed |
| Q2 | Shutdown-request path — **architecture closed 2026-08-26: button → supervisor MCU → CM5 over a dedicated GPIO, RP2350 informed** (§5). Remaining: the actual connector pinout across boards 5/7/8 | Board 5/8/7 connector pinout | Layout pass |
| ~~Q6~~ (added 2026-08-26) | ~~Supervisor MCU part selection~~ — **closed 2026-08-27: ATtiny1626-SU** (tinyAVR 2-series, SOIC-20, 12-bit differential ADC for the battery telemetry, ~$1.17, stocked) on an **MCP1804T-3302I/OT** standby LDO (SOT-23-5, 28 V input rating for battery transients, 150 mA, 50 µA quiescent). Whole-supervisor standby ≈ 51 µA at 13.8 V — about 1.2 mAh/day, negligible on any battery. Firmware scope per §4 | ~~Board 8 BOM~~ | Closed (`power-part-selection.md`) |
| ~~Q7~~ (added 2026-08-26) | ~~PIN-diode reverse-bias generation point~~ — **closed 2026-08-27 on recommendation: board 2, locally.** High or negative bias stays beside its load instead of riding the harness through the enclosure; board 8's rail table drops the row (schematic B8-03 records it) | — | Closed |
| Q3 | Soft-start and shutdown timing values (hold-off duration, halt-acknowledge timeout) | Supervisor firmware | Bench measurement during Phase 5 bring-up |
| ~~Q4~~ | ~~Over-voltage protection topology~~ — **closed 2026-08-27: SCR crowbar** (2N6504, TO-220) tripped at ≈ 16 V by a BZX85C15 zener; it blows the 30 A input fuse. Simple, hand-solderable, ham-classic, fails safe — drawn on schematic B8-01 | — | Closed |
| ~~Q5~~ | ~~Reverse-polarity FET at 23 A~~ — **closed 2026-08-27: LM5050-1 ideal-diode controller + IRLB3034** (40 V, 1.4 mΩ, TO-220): 23 A drops ~32 mV / 0.74 W, versus ~10 W in any hand-solderable P-FET, and the body diode conducts at first power so the radio works before the controller does. Both parts verified active and stocked; drawn on B8-01 | — | Closed |

## Chapter 10 — Board 7: Front Panel Integration

*Not a from-scratch PCB design — for Rev A, board 7 is K9HZ's bare switch matrix and encoder boards, bought and populated, wired to the RP2350 instead of a Teensy. This document is the integration: what's bought, what's new, and how debounce and event ordering stay deterministic. Rev 0.1 draft. August 2026.*

### In a nutshell

The build strategy already settled this: the K9HZ front-panel boards are
**"a candidate to replace Kestrel's board 7 design outright, at least for
Rev A"** — they're MCP23017-based, the same chip G0ORX's reference design
and the T41 mainline both use, and they're already on the board order sent
to Bill. So unlike boards 5 and 8, this document is not a ground-up PCB
design. It's the answer to one question: **what changes when the RP2350
drives these boards instead of a Teensy?** Answer: almost nothing
electrically — the I²C wiring is identical — and everything that matters
architecturally: debounce and event ordering move to the RP2350, so they
stay deterministic regardless of what the CM5 or Linux are doing, exactly
the same discipline the T/R sequencer and keyer already get.

### 1. What's bought

Per the K9HZ board order (sent 2026-08-17):

| Board | Quantity ordered | Carries |
|---|---|---|
| Front panel switch matrix board | ~~2~~ **1** | Eighteen keys, MCP23017 I/O expanders. **Quantity corrected 2026-09-06:** the second copy was for the reference radio, and that role moved to the AI6YM kit (which brings its own front panel) on 2026-08-19 — the order document was updated then and this table was not |
| ~~Dual encoder board~~ | ~~4 (2 per radio)~~ | ~~Two optical encoders per board — four encoders total, matching the panel~~ **Dropped 2026-08-20 — see the encoder-sourcing note below.** Kestrel's own four encoders are now DuPPa I2C RGB encoders, not K9HZ's board |

These are bare boards, hand-populated from their own BOMs (already
compiled in `hardware/vendor-boms/`) exactly like every other board in the
set — nothing about front-panel assembly is harder than any other board,
and nothing here needs the fab-house exception board 5's CM5 connector
does. **One populated-as-bought exception, decided 2026-08-19: the
switch board's own eighteen keys are not populated on-board — see the
switch-decoupling note below.**

**Switch decoupling, decided the same day the owner started planning the
Front Panel Express order.** Bill's switch matrix board is only half
flexible: the four encoders already aren't on it — they're their own
small boards on extendable ribbon cable, and Bill's own manual says
they're *"flexible with respect to encoder placement."* The eighteen
keys are the other half of the story: verified against the real K9HZ
manual and AI6YM's own front-panel assembly manual, they're **soldered
directly onto the switch matrix PCB at fixed positions matching T41's
own stock panel** — a real problem for a from-scratch custom-engraved
panel, since that board would dictate exactly where the button holes go,
and they're the bare, unbezeled kind that don't read as "nice" next to a
commercial rig.

**Decision: extend the encoders' own pattern to the switches.** Leave
the eighteen on-board switch footprints unpopulated — a completely
standard PCB technique, not a rework — and run a cable harness from
those pads to real panel-mount switches, positioned wherever the custom
panel wants them. Bill's proven MCP23017 wiring and the ported Phoenix
button-scan firmware stay completely unchanged; only the mechanical path
from switch to board changes. This is not the "replace K9HZ's boards
outright" option already on record in §5 below — that's a bigger,
deferred move. This is smaller: keep buying and populating Bill's
boards exactly as before, just skip populating one part class and route
it externally instead, the same way the encoders already are.

**Switch sourcing, checked against real current parts rather than
generic "nicer switch":**

| Option | Part | Spec | Price (1–25 pcs) |
|---|---|---|---|
| Illuminated, stainless | E-Switch PV6F240SS-341 (DigiKey EG4732-ND) | 16 mm round, IP65, SPST-NO momentary, 2 A @ 48 VDC, blue LED (2.8 V), solder-lug | ~$15.60 ea |
| Illuminated, broadcast/pro-audio precedent | NKK LB15SKW01-5C-JC (DigiKey 360-2026-ND) | 16.2 mm square, SPDT momentary (wire NO pole), 3 A @ 125 VAC, red LED (1.9 V), solder/quick-connect | ~$24–30 ea |
| Non-illuminated, same body | NKK LB15CKW01 (DigiKey 1046410) | 22 mm round, SPDT momentary, 3 A @ 125 VAC, solder/quick-connect, no LED drive needed | ~$18–22 ea |

All three are single-part purchases — switch, bezel, and actuator cap in
one, no separate cap order needed. The NKK LB family has real trade-press
precedent in broadcast/pro-audio panels, the closest verifiable analog to
"commercial-rig look" found; no specific Icom/Yaesu/Elecraft OEM part
could be confirmed, since those use custom molded caps over PCB-mount
tactiles, not discrete panel-mount switches. **Recommended default: the
non-illuminated LB15CKW01.** Illuminated options cost real money at
eighteen-off (roughly $280–540 vs. ~$325–400 either way) and need a
driver stage the MCP23017 can't provide on its own — a real LED per key
is a genuine nice-to-have, not something this decision should default
into without a specific reason, given the added BOM and firmware surface.
Final call is the owner's, both options are real and priced.

**Encoder sourcing, decided 2026-08-20: K9HZ's dual-encoder boards
dropped, replaced with DuPPa's I2C RGB encoder system.** The owner asked
about DuPPa's illuminated encoder line (duppa.net) as a possible fit.
Checked against real product pages and the published datasheet rather
than assumed: the system is **DuPPa RGB Encoder** (mechanical, 24 pulses
per rotation, integrated pushbutton, transparent shaft, €4.00 ex VAT) +
**I2CEncoder V2.1** (€5.50 ex VAT — a small board that does quadrature
decode, debounce, and RGB LED driving on its own onboard microcontroller,
exposing position and button state over I²C; address set by solder
jumper, open-drain interrupt pin, 3.3–5 V, up to 400 kHz) + optionally
**RGB LED Ring v1.1** (€14.90 ex VAT — 48 individually addressable RGB
LEDs around a 40 mm ring with a 9 mm center hole, confirmed compatible
with the RGB Encoder's shaft). **Decided: adopt the full RGB-ring
version for all four encoders** — €24.40 ex VAT each, €97.60 ex VAT for
four (roughly $105–110 before shipping and the US import duty that now
applies to all inbound packages regardless of value; DuPPa ships from
Italy, exact landed cost only resolves at their own checkout).

This isn't just a nicer-looking part swap — it's a real architecture
change from what K9HZ's boards would have provided, and it happens to
close an open question below (Q3) in the process: quadrature decode and
debounce move from "somewhere on the RP2350" to each DuPPa board's own
onboard microcontroller, so the RP2350's job shrinks to reading a
position register over I²C and handling one interrupt per change rather
than decoding raw quadrature itself. The real cost is that this is a
genuine departure from "port, don't rewrite" for this one subsystem —
K9HZ's optical encoders and whatever interface Phoenix's own
encoder-handling code assumed for them don't carry over; a new, small
I²C driver for board 7's encoders is real (if bounded) new firmware
scope, not a drop-in replacement of a physically-identical part.

**EMC consequence, not yet closed.** Eighteen switches wired remotely is
more of the exact category Chapter 7 §3 already names and treats — the
"unshielded encoder harness" twisted-pair-plus-ferrite mitigation — not
a new risk category. How much more cable depends on whether Bill's
board truly scans a row/column matrix (a handful of conductors) or wires
each key to its own MCP23017 pin (eighteen-plus individual conductors) —
the board's own name implies scanned matrix, but this isn't confirmed
against the real schematic yet. Added as Q5 below.

### 2. What's new: the RP2350 owns this bus, not the CM5

**The one architectural change from the T41/Phoenix precedent.** Phoenix's
Teensy drives these same MCP23017-based boards directly. Kestrel moves
that ownership to the **RP2350**, not the CM5, for the same reason the
T/R sequencer and keyer live there: **debounce and event ordering are a
timing-sensitive, hard-real-time concern**, and anything routed through
Linux — even something as \"soft\" as a button press — inherits Linux's
scheduling jitter. A double-counted encoder tick or a missed key edge
because the CM5's DSP thread was mid-block is exactly the kind of bug the
determinism boundary exists to prevent. Per the architecture study: "Four
optical encoders, eighteen keys, and MCP23017 expanders — wired to the
RP2350, not the CM5, so debounce and event ordering stay deterministic."

**Consequence for board 5's I/O budget:** the RP2350 needs an I²C master
(driving the front-panel boards' MCP23017 expanders and, as of the
2026-08-20 encoder-sourcing decision above, four DuPPa I2CEncoder V2.1
boards over the same class of bus — no dedicated quadrature-decode pins
needed, since that decode now happens on each encoder board itself; or a
dedicated I²C bus separate from the one it already uses toward board 4 —
see open question Q1) and a harness connector to board 7, already listed
in board 5's penetration schedule (§10 of that document) and the EMC
design's chassis penetration schedule: twisted pairs, ferrite where the
harness enters the digital island.

### 3. Event path to the application

Once debounced on the RP2350, key and encoder events become **advisory
state** the CM5 reads over the UART link (interface spec §3.2) — the same
"advisory, nothing waits on it" pattern every other CM5-facing signal in
this architecture follows. A key press does not block anything on the
RP2350 side; it becomes a queued event the CM5's UI thread picks up
whenever Linux schedules it, which is fine, because nothing about a menu
navigation or a VFO knob turn has a hard-real-time deadline — only the
*debounce and ordering* did, and that's already resolved before the event
ever reaches the link.

**Mapping to the display's soft keys**: the display design's home-screen
layout physically aligns soft-key labels to the eighteen physical keys —
this document doesn't repeat that mapping, it's the display design's job;
board 7's job stops at "the RP2350 knows key 7 was pressed," and the CM5
UI layer decides what key 7 means in the current screen context.

### 4. What Kestrel does *not* need to design for Rev A

Because these are bought boards: no new connector design beyond the
harness to board 5 (§2), no new I²C address planning beyond what K9HZ's
existing boards already use (their addressing is a fact to read off their
schematics once in hand, not a Kestrel design decision), and no
buildability concerns beyond ordinary hand-population — this is, if
anything, the *easiest* board in the set from a builder's-bench
standpoint, precisely because it isn't new.

### 5. What might change later (not now)

The build strategy frames the K9HZ boards as the Rev A answer, not
necessarily the permanent one. A future revision — likely alongside the
portable/QRP variant — could consolidate the switch matrix and both
encoder boards into one custom board 7, trading four boards and their
interconnects for one, at the cost of losing the "if a T41 builder looks
at this, it's still buildable with parts they already understand"
property Rev A deliberately keeps. Not worth designing until Rev A is
built and operated — flagged here so the option is on record, not
decided.

### 6. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| Q1 | Front-panel I²C bus: shared with the board 4 control bus (isolated) or a separate RP2350-local bus, since board 7 doesn't cross the isolation barrier and doesn't need isolation | Board 5 connector pinout, RP2350 firmware I/O plan | Board 5 detail pass |
| Q2 | K9HZ boards' actual MCP23017 I²C addresses and encoder pinout | Firmware I²C driver, harness pinout | Bill's board schematics in hand |
| ~~Q3~~ | ~~Encoder quadrature decoding: RP2350 PIO vs. simple GPIO interrupt decode~~ — **closed 2026-08-20, third path**: decode moves off the RP2350 entirely onto each DuPPa I2CEncoder V2.1 board's own microcontroller (encoder-sourcing decision above); the RP2350 reads a position register over I²C and handles one interrupt per change | — | Closed |
| Q4 | Physical key-to-softkey numbering convention, so board 7's event indices and the display design's soft-key layout agree from day one | Display design ↔ firmware event mapping | Front panel bring-up (Phase 5) |
| Q5 | Whether Bill's switch matrix board truly scans a row/column matrix (few conductors to route remotely) or wires each key to its own MCP23017 pin (eighteen-plus conductors) — sets how much cable/ferrite treatment the switch-decoupling harness actually needs | Harness conductor count, EMC treatment sizing | Bill's board schematics in hand (same dependency as Q2) |

## Chapter 11 — RP2350 Firmware

*The hard-real-time half of Kestrel: PIO sample transport, the CM5 link protocol, the T/R sequencer, the iambic keyer, and the trip latch that works with the CM5 absent. Rev 0.1 draft — written from the architecture study, the interface spec, and board 5's design, before any firmware or hardware exists. Closes interface-spec open questions Q4 and Q6. August 2026.*

### In a nutshell

Everything in this document runs on the **RP2350** board 5 carries — a bare,
fab-placed **RP2350B** since 2026-09-15 (decision-audit item 4; formerly the
Pico 2 module, §3 of the board 5 design) — in **plain C on the Pico SDK**, deliberately
dull — Phase 4 of the build strategy calls this out by name: no clever
abstractions, no dynamic allocation, nothing that makes the one guarantee
that matters — **38 µs worst-case key-down to RF, immune to anything the
CM5 or Linux does** — harder to verify by reading the code. Two Cortex-M33
cores split the work along the same determinism boundary that splits the
whole project:

- **Core 0** owns the sample transport: four PIO-driven I²S/TDM streams in,
  the SPI link to the CM5 out, DMA double-buffering between them.
- **Core 1** owns the keyer and T/R sequencer **and nothing else** — no
  interrupt, no peripheral, no code path shares this core with anything
  that could jitter it.

The rule that governs every design choice below, restated from the
interface spec: **nothing in this firmware may wait on the CM5.** A stalled
SPI link drops to receive on a timer, not on a response.

### 1. Core 0 — sample transport

#### 1.1 PIO allocation (per board 5 §3)

| PIO block | Job |
|---|---|
| PIO 0 | Four I²S/TDM state machines: RX I/Q in, TX I/Q out, mic in, speaker out — clocked from board 4's BCLK/FSYNC (board 5 slaves, does not master, per interface spec §2.3) |
| PIO 1 | The CM5 SPI link, as a PIO-implemented SPI-slave program (board 5 §3, Q3) — chosen over the hardware SPI peripheral for the fractional clock divider's precision at exactly 62.5 MHz |
| PIO 2 | Reserved — portable/QRP variant headroom, and whatever interface-spec Q2 (TDM-slot vs. separate-line for mic/speaker) ends up needing |

#### 1.2 DMA double-buffering

Each PIO stream's first-in-first-out buffer (FIFO — a queue where data
leaves in the same order it arrived) feeds a DMA channel writing into one of two
2048-sample buffers per direction; the PIO/DMA pair fills buffer B while
buffer A is being handed to the SPI link, and swaps on the block boundary.
This is what lets core 0 stay off the sample-critical path entirely below
the block-assembly layer — the same "no steady-state allocation, lock-free
buffers" discipline CLAUDE.md requires of the CM5 side applies here too,
just enforced by DMA hardware instead of a ring-buffer data structure.

#### 1.3 The SPI block protocol (implements interface spec §3.1)

- **DRDY line**: core 0 raises it once an outbound 2048-sample block is
  staged in its buffer; the CM5's DSP thread blocks on DRDY rather than a
  timer, exactly as the interface spec specifies.
- **Block assembly**: the 32-byte header (magic, sequence number, sample
  rate code, flags, status word — §1.4 below), the 16 KiB I/Q payload, the
  2 KiB audio payload, and the CRC32 trailer, written into the outbound
  buffer as the DMA channels fill it — no separate copy step.
- **CRC handling**: a failed inbound CRC drops that block and increments a
  counter; it is never retried, and it is never escalated to anything that
  could stall the sample path. Per interface spec §3.1, a 10.67 ms hole is
  inaudible — a stall is not.
- **Sample rate is a runtime value** (CLAUDE.md's portability rule): the
  block-assembly code reads the configured rate from a startup-time
  register, never a compile-time constant, so 96/192/384 kHz all run the
  same firmware image.

#### 1.4 The status word — telemetry rides with the samples

Per interface spec §3.3, every outbound block's header carries a
compressed snapshot of the latest telemetry (PTT/keying state, trip
status) so the CM5's DSP thread has sample-synchronous knowledge of the
radio's state without ever touching the UART. Core 1 (§2 below) writes
this snapshot; core 0 only copies it into the next outbound header — no
cross-core lock needed if the snapshot is a single word core 1 writes
atomically.

### 2. Core 1 — keyer and T/R sequencer, alone

**Nothing else is scheduled on this core.** Not the UART handler, not
telemetry formatting, not anything that could introduce jitter — the
38 µs figure depends on this core having exactly one job.

#### 2.1 T/R sequencer

The state machine the architecture study's "Worst-case key-down to RF:
38 µs" figure describes:

1. PTT asserted (paddle/key contact closure, or an **advisory** request
   relayed from the CM5 via UART — treated identically to a hardware PTT
   closure, per interface spec §3.2: the RP2350 runs its own sequence and
   reports what it actually did).
2. **External amplifier key asserted first**, its own settle time
   enforced — a separate, longer delay than the internal relay's, since
   it is waiting on someone else's hardware (tens of milliseconds is
   typical, and it is configurable for that reason). If no amplifier is
   connected the step still runs; it costs an unused output and a delay
   the operator can set to zero.
3. T/R relay commanded, settle time enforced (a fixed delay, tuned during
   bring-up — Q1).
4. **PA bias enabled only after the relay has settled** — never before.
5. RF path live.
6. On release, the whole order reverses: **bias dropped before the relay
   releases**, and the **amplifier key released last of all** — the
   ordering that protects Kestrel's own PA from hot-switching its relay
   contact, and the external amplifier's relays from switching with power
   flowing through them.
7. **The receive path un-mutes only after the amplifier-key release
   settle time expires** (a configurable delay, zero when no amplifier
   is configured) — not merely after the radio's own relay. The external
   amplifier's relay releases with an inductive kick and a contact-break
   click at the exact moment the receiver comes back to life; un-muting
   before that transient settles puts a thump in the operator's ears at
   the end of every single transmission. One extra state in a sequencer
   that already exists, and it closes the classic "relay click in the
   headphones" complaint before it can be filed (per the noise
   analysis, §6).

This sequence is what the build strategy's Phase 4 test story checks with
a logic analyzer directly on the sequencing signals — "amplifier key
first, bias after relay, drop before release, amplifier key last" is not
a comment in the code, it is a waveform a builder can verify with $30 of
bench equipment.

The amplifier key belongs **here and nowhere else**. It is a
relay-protection path with millisecond ordering requirements, so routing
it through the CM5 — through Linux, a scheduler, and a 32 ms link
timeout — would violate the determinism rule the whole architecture is
built on. The CM5 may configure the amplifier's settle delay; it may
never key it. This is the same argument as the keyer and the trip latch,
applied to a third signal, and it is the reason the rear-panel amplifier
key jack (Chapter 8, §9) is wired to the RP2350 rather than to a
convenient spare CM5 output.

#### 2.2 Iambic keyer

Configuration surface matches interface spec §3.2's command class exactly:
speed (WPM), key mode, weight, paddle swap, sidetone pitch — all
CM5-configurable over UART, all **advisory only**: the keyer's actual
timing runs from core 1's own clock, unaffected by whether the UART
command that last changed the speed arrived promptly or not.

**Key mode: straight key, added 2026-08-19.** A straight key closes one
contact for exactly as long as the operator holds it — there is no
element to time, no dit-dah state machine, no memory of a paddle side.
In straight-key mode, core 1 **bypasses the iambic timing logic
entirely**: the raw contact closure drives PTT and RF keying directly,
debounced but otherwise unmodified, with the sidetone (if enabled)
following the same raw closure rather than a synthesized element. This
is strictly *less* logic than iambic mode, not more — a subset, not an
addition — so it costs no new hardware and a small firmware branch. Key
mode is a front-panel/CAT setting, not a jack: the same rear key/paddle
jack accepts a straight key, a paddle in iambic A, or a paddle in iambic
B, and the radio interprets whichever is plugged in according to
whatever mode the operator selected.

#### 2.3 The trip latch

SWR foldback, over-current, and over-temperature — a **hardware trip path
that does not consult the CM5**, per the architecture study. The trip
condition, once latched, holds until an operator clears it at the radio;
the interface spec's telemetry carries the trip event and cause to the
CM5 for display and logging, but clearing the condition is a front-panel
action, not a CM5 command — a "read-only acknowledgment" of the trip, per
interface spec §3.2, is the most the CM5 can do about it.

### 3. The UART link (implements interface spec §3.2)

Length-prefixed frames, CRC16, 921,600 baud 8N1. Command classes the CM5
sends (keyer config, T/R timing, protection thresholds, advisory PTT
state) all land as configuration writes core 1 reads asynchronously —
never a blocking call, never something core 1 waits on mid-sequence.
Telemetry (PTT/keying state, forward/reflected power, SWR, PA temperature,
trip events, link statistics) goes out unsolicited at roughly 10 Hz plus
on-event, generated by whichever core has the freshest data (core 1 for
keying/trip state, core 0 for link statistics) and queued for the UART
without either core blocking on the transmit completing.

### 4. Link-loss behavior (implements interface spec §3.4)

This is the section the build strategy's Phase 4 acceptance test is built
around, restated here as the actual firmware logic:

| Event | Firmware behavior |
|---|---|
| No SPI transaction for 3 block periods (~32 ms) | If transmitting: complete the current T/R sequence to **receive**, then stay there. Latch a "link down" flag in the status word. |
| UART silent | No effect — last-written configuration (keyer speed, thresholds, etc.) persists indefinitely. |
| CM5 reboot, crash, or kernel stall | Indistinguishable from the above from the RP2350's side, and it doesn't need to distinguish them — the timeout logic is the same either way. |
| RP2350 reset | Boots to receive, bias off, trips armed at default thresholds, waits for CM5 configuration. Fail-safe is always *receive*. |

The acceptance test is physical, not a unit test: **unplug the SPI ribbon
mid-transmit** and confirm the radio drops to receive within one link
timeout window. Per the build strategy, this is Phase 4's own small test
story, separate from and prior to Phase 5's board-level bring-up.

### 5. Development and test plan (Phase 4, expanded)

- **Loopback fixtures on a Pico 2 dev board** — the $5 official dev board,
  not board 5 itself, so PIO/DMA/link-protocol code gets exercised and
  debugged before any custom PCB exists. This is the same "de-risk cheap
  and early" pattern Phase 0 applies to the CM5 side.
- **Logic analyzer on the T/R sequencing** — verifies the bias-after-relay,
  drop-before-release ordering directly on the signal lines, independent
  of whatever the firmware's internal state claims.
- **Soak against a signal generator** — the T/R sequencer and keyer
  exercised continuously against a bench signal source standing in for
  real key/paddle input, checking for timing drift or missed events over
  an extended run.
- **The unplug-mid-transmit test** (§4) as the explicit acceptance
  criterion for link-loss behavior, run before board 5 exists (on the dev
  board fixture) and again during Phase 5 bring-up (on real hardware).

### 6. Open questions

| # | Question | Closes when |
|---|---|---|
| Q1 | T/R relay settle time and bias-drop timing — exact values | Bench measurement, board 2/4 bring-up |
| Q2 | Trip thresholds: default SWR/over-current/over-temperature setpoints | Calibration pass, cross-referenced against Phoenix's `PA100Wactive` config fields |
| Q3 | Sidetone generation: PWM-filtered analog out from the RP2350, or a request routed to the CM5's audio path | Board 5/7 audio routing detail |
| Q4 | Telemetry rate under burst conditions — does 921,600 baud need flow control (interface spec Q6) | RP2350 firmware implementation, measured against real traffic |
| Q5 | Exact status-word bit layout in the SPI block header | Interface spec §3.3 detail pass, alongside board 5's connector pinout |

## Chapter 12 — State Machine Porting

*How Phoenix's StateSmith-generated state machines carry over to Kestrel — what ports verbatim, what changes shape, and the one real design question the port surfaces. Grounded directly in Phoenix's source (`C:\Dev\Phoenix\code\src\PhoenixSketch\`), not a generic description. Rev 0.1 draft. August 2026.*

### In a nutshell

CLAUDE.md states the rule: **"state machines are generated, not
hand-written. Edit the `.drawio` diagram and regenerate with StateSmith.
Phoenix's diagrams and generated sources carry over — reuse them."** This
document is what that means concretely, checked against Phoenix's actual
files rather than assumed: **six state machines are genuine StateSmith
output and port with a regenerate, not a rewrite; one more (`HardwareSm`)
only sounds like one and needs re-deriving; and the event-delivery
mechanism that feeds all of them changes shape completely**, because
Phoenix's single-threaded main loop, running on the T41's Teensy, has no
equivalent to a determinism boundary between two chips — Kestrel's does.

### 1. What StateSmith actually outputs, and why it ports for free

Every `*Sm.drawio` file in Phoenix's tree has a matching generated
`.h`/`.cpp` pair, and every one of those pairs is **plain C wrapped in a
.cpp extension** — a C-style API (`ModeSm_ctor`, `ModeSm_start`,
`ModeSm_dispatch_event`), an opaque struct carrying only `state_id` and a
small `vars` block, and enum tables for every state and event, plus
`_state_id_to_string`/`_event_id_to_string` for logging — generated by a
tool version stamped right in the file header (`StateSmith 0.20.0+...`).
None of this is C++-specific, none of it touches Teensy hardware directly,
and none of it needs the language decision's C++ port to change a single
line: **the generated code is already the form Kestrel consumes.**
Concretely:

| State machine | Drawio file | What it governs |
|---|---|---|
| `ModeSm` | `ModeSm.drawio` | Radio operating mode: SSB/CW receive and transmit, the CW keyer's mark/space/wait sub-states, and the four calibration modes (frequency, power, RX IQ, TX IQ) |
| `UISm` | `UISm.drawio` | Menu/screen state: HOME, MAIN_MENU, SECONDARY_MENU, FREQ_ENTRY, EQUALIZER, SPLASH, UPDATE, plus the calibration screens |
| `PowerCalSm` | `PowerCalSm.drawio` | Power calibration procedure |
| `ReceiveIQCalSm` | `ReceiveIQCalSm.drawio` | Receive I/Q calibration procedure |
| `TransmitCarrierCalSm` | `TransmitCarrierCalSm.drawio` | Transmit carrier calibration procedure |
| `TransmitIQCalSm` | `TransmitIQCalSm.drawio` | Transmit I/Q calibration procedure |

**The port, mechanically:** open each `.drawio` in draw.io (or edit it, if
a change is ever needed), run StateSmith's CLI (`ss.cli run`) targeting
Kestrel's `software/statemachines/` directory instead of Phoenix's
`PhoenixSketch/`. The tool does not know or care that the surrounding
application changed languages or platforms — it emits the same C either
way. This is the "near zero effort" line in the build strategy's transfer
table, and it's near zero because the generator's output was never
Teensy-specific to begin with.

### 2. `HardwareSm` is not StateSmith output — read the name carefully

`HardwareSm.h`/`.cpp` exist in the same directory and sound like a
seventh member of the set. They are not: there is no `HardwareSm.drawio`,
and the file is **hand-written**, defining plain enums —
`RFHardwareState` (`RFCWMark`, `RFCWSpace`, `RFReceive`, `RFTransmit`, the
calibration variants) and `TuneState` — that Phoenix's own code uses to
track what state the RF hardware is in. This is conceptually close to
what Kestrel's `hal/IRfBoard` interface needs to express, but it is
**Teensy-register-coupled hand code, not a portable artifact**, and per
the build strategy's "hardware goes behind an interface" rule, this is
exactly the kind of thing that gets *redesigned* as a HAL contract during
Phase 1, not copied. Treat `HardwareSm`'s enum values as a **checklist of
states the new `IRfBoard`/`ITuneState`-equivalent interface needs to be
able to express**, not as source to port.

### 3. The event-delivery mechanism does not port — and here is exactly why

Phoenix's `Loop.cpp` is explicit about its own architecture (its header
comment states this outright): hardware interrupts queue into a **FIFO
buffer**; a single main loop — one thread, no operating system (OS),
target under 10 ms per
iteration — drains that FIFO, calls `dispatch_event()` on `ModeSm`/`UISm`,
runs DSP processing, and redraws the display, all in strict sequence, all
on one core. That works because a Teensy has exactly one core doing
everything and no scheduler to contend with.

Kestrel has neither property. Sample-critical events (PTT, key press
timing) now originate on the **RP2350**, which per the architecture study
and the RP2350 firmware design does not wait on anything and reports what
it did rather than being told what to do. Non-critical events (menu
navigation, mode changes) still need to reach `UISm` and `ModeSm`, but
those state machines now live in a CM5 thread that Linux schedules
alongside DSP, UI rendering, and everything else — there is no single
loop left to drain a FIFO into. This is exactly why the architecture
study's feature-mapping table lists "Interrupt FIFO in Loop.cpp →
Lock-free event queue" as a **port**, not an unchanged line: the state
machines' *dispatch_event() call sites* are the same shape, but what
calls them is a lock-free queue consumed by a dedicated thread, not a
bare-metal main loop.

### 4. The one real open question this port surfaces

`ModeSm`'s own event and state enums make something explicit that was
easy to gloss over in earlier documents: **`ModeSm` currently owns both
"what mode is the radio in" (SSB vs. CW vs. calibration — a CM5/Linux-
appropriate, non-time-critical concern) and the CW keyer's actual
mark/space/wait timing sub-states** (`CW_TRANSMIT_DAH_MARK`,
`CW_TRANSMIT_DIT_MARK`, `CW_TRANSMIT_KEYER_SPACE`,
`CW_TRANSMIT_KEYER_WAIT`) **— and the RP2350 firmware design already
puts keyer timing on the RP2350's core 1, alone, for exactly the
determinism reasons this whole project exists for.**

Those two facts are in tension, and this document surfaces the tension
rather than silently picking a side:

- **Option A** — `ModeSm` ports with its keyer sub-states intact, but they
  become vestigial: the CM5 tracks "the radio believes it is in
  CW_TRANSMIT_DIT_MARK" for UI/display purposes only, while the RP2350
  is the actual authority on real keying edges. Risk: two sources of
  truth that can disagree, exactly the kind of bug class this
  architecture is designed to avoid elsewhere.
- **Option B** — `ModeSm`'s `.drawio` gets trimmed during the port: the
  keyer sub-states are removed (they move to the RP2350 firmware's own
  state, which is not StateSmith-generated and doesn't need to be, per
  CLAUDE.md's real-time rules), and `ModeSm` on the CM5 only tracks
  mode-level state (SSB/CW/calibration), receiving "the RP2350 reports it
  is currently keying" as a single advisory status bit rather than a
  full sub-state machine. This keeps one source of truth (the RP2350) at
  the cost of touching the diagram before the first regenerate.

**No answer given here** — this is a Phase 1 `hal/` design decision, not
a state-machine-porting mechanics question, and belongs in whichever
document defines the CM5-side event/status contract with the RP2350 link
(the interface spec's status word, §3.3, is the natural home). Flagged as
Q1 below so it doesn't get silently resolved by whoever happens to run
the first regenerate.

### 5. The display reads state and never mutates it

CLAUDE.md's rule — carried over from Phoenix, which "proves this is
testable by disabling the display entirely" — applies directly to these
state machines: the Qt/QML UI layer reads `UISm_state_id` (and whatever
`ModeSm` state is relevant to what's on screen) to decide what to render,
and never calls `*Sm_dispatch_event()` itself except through the same
event path everything else uses. `UISm`'s states (`HOME`, `MAIN_MENU`,
`SECONDARY_MENU`, `FREQ_ENTRY`, `EQUALIZER`, `SPLASH`, `UPDATE`, plus the
four calibration screens) map close to one-to-one onto QML screen
components — this state machine's shape barely needs to change for the
GPU-composited display any more than its C source does.

### 6. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| Q1 | `ModeSm`'s keyer sub-states: port as-is (Option A) or trim to mode-only and let the RP2350 own keying state exclusively (Option B) | `hal/` event contract, interface-spec status word detail, `ModeSm.drawio` itself | Phase 1 `hal/` design pass |
| Q2 | Exact lock-free queue implementation feeding `UISm`/`ModeSm` from the RP2350 link and from local CM5-side UI input | Phase 1 `core/` design | Phase 1 |
| Q3 | Whether `HardwareSm`'s state coverage (RF board CW mark/space/receive/transmit/calibration variants) maps cleanly onto a single `IRfBoard` interface or needs splitting across `IRfBoard`/`IPaController` | `hal/` interface design | Phase 1, reviewed against the interface spec |

## Chapter 13 — Display and UI Design

*Kestrel display subsystem: panel selection, board 6 implications, and the readability-first UI rules. Also covers the 7-inch upgrade path for the AI6YM kit radio. August 2026.*

### In a nutshell

Kestrel's built-in display is a **7-inch, 1280 × 800 IPS panel on DSI** —
the largest panel that keeps the radio a field radio — and the portability
versus eyesight trade is resolved by the CM5's second display output:
**an HDMI console port on the back panel**. At the shack desk, plug in any
monitor and the same UI re-lays itself out as a big-screen console; in the
field, the built-in panel runs alone. On the T41 the display is the most
expensive thing the radio does; on Kestrel it is free, because the GPU
composites the screen while the DSP cores never touch a pixel. That freedom
is spent on type size, a font-scale setting, and the console mode — so
readability is a menu item and a cable, not a soldering job. The AI6YM kit
radio gets its own cheaper path: the 7-inch sibling of its stock panel, same
controller, same resolution, every glyph 43% larger with zero software
changes.

### The requirement, in numbers

"Larger display" deserves better than guesswork, so here is the arithmetic
the rest of this document follows.

Reading comfort is set by the angle a character subtends at the eye.
Ergonomics practice puts *comfortable* prolonged reading around **20
arcminutes of character height**, with glanceable primary data (the number
you read mid-QSO from across the bench) wanting considerably more. One
arcminute at a 60 cm operating distance is 0.175 mm; the targets fall out
directly:

| Text role | Target angle | Height at 60 cm | On a 7″ 1280 × 800 panel |
|---|---|---|---|
| Fine labels, units, menu hints | ≥ 16′ | ≥ 2.8 mm | ≥ 24 px cap height (~34 px font) |
| Body: menu items, pane values | ≥ 20′ | ≥ 3.5 mm | ≥ 30 px cap height (~43 px font) |
| Primary data: S-meter value, filter width | ≥ 30′ | ≥ 5.2 mm | ≥ 44 px cap height (~63 px font) |
| The frequency readout | ≥ 60′ | ≥ 10.5 mm | ≥ 89 px cap height (~127 px font) |

(A 7″ 1280 × 800 panel has a ~150 × 94 mm active area — 0.118 mm per pixel,
so 8.5 px per mm. The floors are millimeter targets, so they hold on any
panel; only how much fits beside them changes.)

These are the *floor* at the 100% font setting. The font-scale setting below
raises everything from there.

### Panel selection: portability sets the size

A 100 W field radio has to fit a vehicle dash, a Field Day table, and a
carry case. A 10.1″ panel forces a ~250 mm-wide front panel — a base-station
console, not a portable. The T41's own enclosure proves ~7″ is the ceiling
for this class of radio. So the built-in panel is sized for the *field* case,
and the *shack* case is solved a different way (next section).

| | Stock T41 5″ | T41 7″ upgrade | **Kestrel built-in 7″** | 10.1″ (rejected) |
|---|---|---|---|---|
| Resolution | 800 × 480 | 800 × 480 | 1280 × 800 | 1280 × 800 |
| Active area | ~108 × 65 mm | ~154 × 86 mm | ~150 × 94 mm | ~217 × 136 mm |
| mm per pixel | 0.135 | 0.193 | 0.118 | 0.170 |
| Front panel it forces | ~130 mm | ~180 mm | ~180 mm | ~250 mm |
| Drawing cost | ~45% of the Teensy | ~45% of the Teensy | ~0% of DSP cores | ~0% |

**Recommendation: 7″ 1280 × 800 IPS with an integrated DSI driver**
(Waveshare-class module with capacitive touch on I²C). Reasoning:

- **It is the same front-panel footprint as the kit radio's 7″ upgrade** —
  one enclosure philosophy serves both radios, and it stays luggable.
- **DSI over HDMI for the internal panel.** The CM5 has two 4-lane DSI
  interfaces. DSI keeps board 6 to a ribbon, backlight power, and mounting —
  no HDMI cable coiled inside an RF enclosure.
- **IPS is non-negotiable.** A radio display is read from oblique angles;
  twisted nematic (TN, an older, cheaper liquid-crystal display type with
  poor off-angle contrast) panels wash out precisely when you lean back.
- **Touch is optional equipment.** The panel ships with it, the UI may use it
  for menu shortcuts, but every function remains reachable from the 18 keys
  and 4 encoders. A radio must be operable with RF-dry fingers in winter.

### The shack answer: an HDMI console port

The portability-versus-eyesight trade dissolves because the CM5 has **two
HDMI outputs in addition to DSI**. Kestrel routes one to a rear-panel HDMI
jack:

- **At the desk**, plug in any monitor — 24″, 32″, whatever the shack has —
  and the UI presents a **console layout**: the same information, re-laid-out
  by Qt for the larger canvas, with the spectrum given the acreage and every
  character size recomputed from the same arcminute floors at a 70–80 cm
  monitor distance. This is how the SDR desktop world (Flex/Thetis,
  SDR-Console) already works, and it is strictly better for aging eyes than
  any built-in panel could be.
- **In the field**, nothing is plugged in and the 7″ panel runs alone.
- Both displays can run simultaneously (mirrored panel + console), because
  the GPU composites and the DSP never notices.
- Cost: one HDMI connector, one ESD/filter network on board 5, and a Qt
  layout variant — no new boards, no new silicon.

The QRP variant inherits this for free: a tiny radio with a big-screen home
mode is an unusual and genuinely useful combination.

### What this does to board 6

Board 6 (display adapter) stays trivial, and should be kept that way:

- DSI ribbon pass-through with pair-length matching; ferrites on the ribbon
  at the shield-can boundary (the DSI clock is a radiator; the T41 analysis's
  EMC discipline applies here more than anywhere).
- Backlight: the panel module's own boost converter — but its switching
  frequency gets the same treatment as every switcher in the radio:
  documented, fixed-frequency, planned out of band. Dimming via PWM from the
  RP2350 so brightness works before Linux is up and during a CM5 crash.
- Touch controller I²C routed to the RP2350, not the CM5, like every other
  human input — one debounce/ordering authority.
- The rear-panel HDMI console jack is **not board 6's** (decided
  2026-08-26): it lives on board 5's rear edge with its ESD/choke
  network, so board 6's FFC carries only DSI, touch, and backlight —
  another step toward the "stays trivial" goal.
- Mounting is now the hard part: the 7″ panel dictates front-panel geometry
  (an earlier draft of this line said 10.1″ — a leftover from before this
  chapter's own panel decision, caught 2026-08-26). The enclosure inherits
  from the panel, not the other way around.

### The appliance rule (adopted 2026-08-19)

Kestrel runs Linux. **The operator must never be able to tell.** No
filesystem types, no mount points, no partition schemes, no package
manager, no network manager — the computer is an implementation detail,
and every place it threatens to surface in the interface is a design
failure to be closed at design time rather than exposed as a menu.

The rule exists because a radio that happens to contain a computer has
an unlimited supply of settings it *could* offer, and each one costs
the operator attention in the field. The test for any proposed setting:
**would a commercial radio in this class ask this question?** If not,
the answer belongs in the design record permanently, decided once by
the people who can reason about it, rather than asked of someone in a
tent with cold hands.

What the rule settles, beyond storage (below):

- **Networking** — address by automatic configuration; a static address
  is available but buried. Never a general-purpose network manager.
- **Software updates** — one action. The A/B tryboot decision (see the
  engineering analyses) means there is no version pinning, no package
  selection, and no rollback interface, because rollback is automatic.
- **Time** — network, then satellite, then the real-time clock, all
  automatic. Manual setting exists and should almost never be needed.
- **The escape hatch** — the console mode's external display and a
  keyboard is where a genuine Linux shell lives for the operator who
  truly wants one. That is the right home for it: available,
  documented, and out of the way.

### Storage: six menu items, and no administration

Applying the rule to the M.2 drive (Chapter 8 §9). The decisions made
permanently in the design, never exposed: the filesystem (journaled —
a field radio loses power mid-write and the journal is what survives
it), partitioning, mounting, and the requirement that a drive yanked
while recording is *survivable* rather than preventable.

What the operator actually gets:

| Menu item | Why it must be operator-facing |
|---|---|
| **Status** | Drive present, capacity, and — the honest unit — **hours of recording remaining**, not gigabytes free |
| **Prepare drive** | One confirmation, erases and formats. No options, no filesystem choice |
| **When full: overwrite or stop** | A real operator preference (continuous-loop versus preserve-everything), with a sane default |
| **Export recordings** | See below — the reason the filesystem choice never has to leak into the interface |
| **Delete recordings** | With confirmation |
| **Safe eject** | Flush and unmount before the drive is pulled |

**Getting recordings off the radio** is what makes the rest work.
Because the design already commits to a USB host port ("a flash drive
for exporting logs and recordings") and a network application
programming interface, recordings leave by **export**, not by pulling
the drive and reading it on another computer. That single fact removes
the tradeoff that would otherwise force the filesystem into the
interface: the on-drive format can be chosen purely for
power-loss safety rather than for compatibility with whatever computer
the operator happens to own. Two features already committed for other
reasons quietly solved a third problem.

### UI layout at 1280 × 800

Phoenix's home screen packs twelve panes into 800 × 480. Kestrel has 2.7×
the pixels and a GPU; the win is not *more* panes, it is *bigger type in
calmer panes*. The layout keeps Phoenix's information inventory almost
exactly, and spends the new area on the four things an operator actually
reads continuously:

<figure>
<svg viewBox="0 0 880 560" role="img" aria-label="Kestrel home screen layout at 1280 by 800. A large frequency readout spans the top. Below it, a spectrum and waterfall pane dominates the left two-thirds. A right column holds S-meter, mode and filter, and status panes. A bottom strip carries soft-key labels aligned with physical buttons." style="max-width:100%;height:auto;font-family:ui-monospace,Consolas,monospace;">
  <rect x="10" y="10" width="860" height="540" rx="6" fill="none" stroke="#5F6E88" stroke-width="2"/>
  <!-- frequency bar -->
  <rect x="22" y="22" width="620" height="90" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="46" y="82" font-size="44" font-weight="bold" fill="#131E33">7.200.000</text>
  <text x="330" y="82" font-size="20" fill="#5F6E88">VFO A · LSB · 40 m</text>
  <text x="46" y="104" font-size="11" fill="#8F4E1C">FREQUENCY — 60+ arcmin, ~11 mm digits, tabular-nums</text>
  <!-- s-meter -->
  <rect x="654" y="22" width="204" height="90" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="668" y="60" font-size="26" font-weight="bold" fill="#131E33">S9+10</text>
  <text x="668" y="84" font-size="12" fill="#5F6E88">bar graph, 30 arcmin value</text>
  <text x="668" y="104" font-size="11" fill="#8F4E1C">S-METER</text>
  <!-- spectrum -->
  <rect x="22" y="124" width="620" height="300" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="46" y="158" font-size="14" fill="#131E33">SPECTRUM + WATERFALL — GL pane, 30 fps</text>
  <text x="46" y="180" font-size="12" fill="#5F6E88">frequency labels at 16+ arcmin; filter edges as grabbable wide targets</text>
  <polyline points="46,340 120,300 180,330 250,260 320,335 420,310 500,250 560,320 618,300" fill="none" stroke="#8F4E1C" stroke-width="2"/>
  <!-- right column -->
  <rect x="654" y="124" width="204" height="90" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="668" y="162" font-size="22" font-weight="bold" fill="#131E33">2.8 kHz</text>
  <text x="668" y="184" font-size="12" fill="#5F6E88">filter · shows on adjust</text>
  <text x="668" y="206" font-size="11" fill="#8F4E1C">MODE / FILTER</text>
  <rect x="654" y="226" width="204" height="90" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="668" y="264" font-size="22" font-weight="bold" fill="#131E33">100 W</text>
  <text x="668" y="286" font-size="12" fill="#5F6E88">power · SWR 1.3</text>
  <text x="668" y="308" font-size="11" fill="#8F4E1C">TX STATUS</text>
  <rect x="654" y="328" width="204" height="96" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="668" y="362" font-size="14" fill="#131E33">AGC M · NR2 · notch</text>
  <text x="668" y="384" font-size="14" fill="#131E33">14:32Z · 13.8 V</text>
  <text x="668" y="412" font-size="11" fill="#8F4E1C">STATUS — secondary, 16 arcmin floor</text>
  <!-- softkeys -->
  <rect x="22" y="436" width="836" height="102" rx="3" fill="#EEF1F6" stroke="#5F6E88"/>
  <text x="46" y="470" font-size="14" fill="#131E33">SOFT-KEY STRIP — labels physically aligned above/below the 18 front-panel keys</text>
  <text x="46" y="492" font-size="12" fill="#5F6E88">20 arcmin labels · active key states shown as filled chips · reflows with font scale</text>
  <text x="46" y="522" font-size="11" fill="#8F4E1C">Everything reachable by key/encoder; touch is a shortcut, never a requirement</text>
</svg>
<figcaption>Schematic layout, not pixel art: the four continuously-read
elements (frequency, spectrum, S-meter, TX status) get the area and the type
size; everything else is secondary and may not drop below the 16-arcminute
floor.</figcaption>
</figure>

Implementation notes for the Qt/QML build:

- **The waterfall is one OpenGL (GL — the standard cross-platform graphics
  programming interface Qt uses to talk to the GPU) quad** with a
  scrolling texture the DSP thread writes into a ring buffer; the GPU does
  the palette and scroll. Target 30 fps — double Phoenix's hard-won 18.8,
  at zero DSP cost.
- **Layouts, not absolute positions.** Every pane is a QML layout item so the
  font-scale setting reflows the screen instead of clipping it.
- **`tabular-nums` everywhere digits change** — the frequency readout must
  not shimmy as it tunes.

### Readability rules (the part that is policy, not preference)

1. **Font scale is a first-class setting**: 100 / 125 / 150%, persisted,
   applied at the QML root. At 150% the layout drops the status pane rather
   than shrinking anything below its floor.
2. **Nothing below 16 arcminutes, ever.** If a label cannot fit at its floor
   size, the label is wrong, not the size.
3. **Dark theme is the default** — a black-background spectrum is both radio
   convention and lower glare at a dim bench. A high-contrast light theme
   ships too; both must hold 7:1 contrast for primary data (the strictest
   "AAA" tier of the Web Content Accessibility Guidelines (WCAG), the
   published standard for readable contrast), 4.5:1 for secondary.
4. **Color is never the only channel.** TX state is a filled banner *and*
   red; an out-of-band warning is an icon *and* amber. Protanopia-safe
   palette check before Rev A ships.
5. **Backlight dimming on an encoder long-press** — reachable without menus,
   because night vision is also an eyesight issue.

### The kit radio: the 7-inch swap

The AI6YM kit's stock display is a 5″ EastRising RA8875 panel at 800 × 480.
EastRising's **7″ module (ER-TFTM070 series) uses the same RA8875 controller
at the same 800 × 480** — the firmware cannot tell them apart, and every
glyph gets 43% larger linearly. No Phoenix changes, no performance change
(the RA8875 draws the same pixels either way).

Checklist for the swap, pending Bill's answer to question 3 of the order
email (which display driver board variant and panel interface option):

1. Order the 7″ module configured for the **same interface mode** as the
   stock 5″ (the T41 uses SPI) and matching backlight option.
2. Use the display driver adapter board variant Bill recommends (the BOMs
   show 3.3 V and 3.3&5 V versions).
3. The enclosure cutout and mounting bosses change — the T41 repo's 3D-print
   front panel files will need the 7″ variant, or a new bezel.
4. Keep the 5″ panel; it becomes the development-mule display.

### Open items

- Panel part selection: pick the specific 7″ 1280 × 800 DSI module once the
  CM5 carrier's DSI connector choice is fixed (Phase 1 hardware work).
  **Update 2026-08-26 — two official candidates entered the field** when
  Raspberry Pi's Touch Display 2 line was checked against this decision
  (owner-prompted, on the 10-inch model's July 2026 release):
  - **The 10.1″ Touch Display 2 ($80, 1200 × 1920 IPS, 4-lane DSI):
    evaluated and rejected for the built-in slot, by the numbers** — its
    161.8 × 247.3 mm housing means ~247 mm of front-panel width (almost
    exactly the ~250 mm figure this chapter used to reject the 10.1″
    class) and 161.8 mm (6.4″) of height, over both the decided ~120 mm
    case height and the owner's stated 5–6″ ceiling. Electrically it
    would work fine; the front panel says no, and the HDMI console
    already serves the big-screen desire better. The rejection is a
    validation: the official product's real dimensions land on the
    numbers the original reasoning predicted.
  - **The 7″ Touch Display 2 ($60, 1280 × 720 IPS, DSI): a serious
    named candidate** for this open item, with two virtues no
    Waveshare-class panel matches — Raspberry Pi's production-longevity
    commitment (the same property that made the CM5 attractive, and
    which matters for a kit whose builders arrive over years) and
    first-party driver support. Its real cost: **720 rows versus the
    spec's 800** — the millimeter-based arcminute floors all hold, but
    the home-screen layout loses roughly the status pane's worth of
    vertical space at 100% scale. The panel-selection pass weighs this
    against the Waveshare-class 1280 × 800 with both datasheets in
    hand. **Decided 2026-08-26: the Waveshare-class 1280 × 800 panel is
    the primary** — all three architectural rules (800-row layout,
    RP2350 PWM dimming working before Linux is up, touch through the
    RP2350) survive as written — **and the 7″ Touch Display 2 is the
    named supply-chain fallback**, its three rule impacts (720 rows,
    OS-path brightness, CM5-side touch) documented above so a future
    forced substitution is a known trade, not a surprise. The specific
    Waveshare-class module still gets picked once board 5's DSI
    connector choice is fixed — the class is decided, the part number
    is not.
- Rear-panel HDMI console jack: ESD/filtering network and shield-can
  penetration design on board 5; verify EMC at full TX power with a monitor
  attached (a plugged-in HDMI cable is an antenna).
- The console-mode Qt layout variant and the monitor-distance type scale
  (same arcminute floors at 70–80 cm) once the QML skeleton exists.
- Confirm the RP2350-PWM backlight path against the chosen module's dimming
  input range.
- The 150% reflow behavior needs a design pass once the QML skeleton exists.
- Bill's answer to the display driver question feeds the kit-radio swap.

## Chapter 14 — Document History

*One consolidated history for the whole book, replacing the thirteen separate per-document revision tables this document used to carry.*

### This document

| Rev | Date | Change |
|---|---|---|
| 1.51 | 2026-12-28 | Chapter 7 brought up to date with direct sampling: board 4 now carries a fast ADC, an FPGA, the transmit DAC and the sample clock inside Zone A, which the shielding plan did not cover. Added requirements for an on-board shield fence (§2), a birdie-survey step (§7), a cost line (§8) and open question E8 (§9). Nothing designed or measured yet. |
| 1.50 | 2026-08-29 | Board 9 gains a stated external-tuner-bypass requirement (owner request): confirmed the existing hardware (single antenna jack, bypass relay) already supports patching in an external unit (LDG named as the example); added the missing firmware half — a persistent, operator-selected External Tuner mode that holds bypass and repurposes the TUNE key to fire the already-planned low-power test carrier for the external tuner's own use. New open question filed for the board 9 detail pass: whether SWR foldback needs to relax during that assisted tune cycle. |
| 1.49 | 2026-08-28 | **Layout ratified.** The owner approved `Kestrel-Layout-Ratification-Memo` after the verification pass it records: against the CM5IO vendor netlist, VBUS_EN found mis-wired (an enable output, not a sense input — now NC) and the Ethernet MDI ESD arrays added (2× RT9742SNGV-class, a first-placement short between pairs 1/2 caught by the Connection Report method); R_ILIM computed from the AP2552/53 equations (R41 13.0 kΩ ≈ 1.6 A host, R43 10.5 kΩ ≈ 2.0 A M.2); the board 8 rail-copy audit passed; the three PROPOSED pin maps cross-checked pin-by-pin (GPIO4/5 is UART2 in Pi-5/RP1 naming — notes fixed, no wiring). **Interface Q1 closed** with the drawn 22-pin G-S-G map; the ratification-status note added to Chapter 6; the PROPOSED flags struck from sheets B5-02/03/04. ERC zero errors both boards. **Layout (F8) begins.** |
| 1.48 | 2026-08-27 | **Pre-layout detail pass executed on the schematics** (plan Rev 0.6; all sheets remain ERC zero-error): **board 8 Q4 closed** (SCR crowbar, ~16 V trip, blows the fuse) and **Q5 closed** (LM5050-1 + IRLB3034 ideal diode — 0.74 W at 23 A); board 5 gains its **third TPS54560B** (3.3 V rail; the 1.8 V rail deleted as needless) and a **second AP2553W6** gating M.2 power; the **isolated field-side supply drawn** (SN6505B + Würth 750313638 + MCP1804, 420 kHz registered in E3 with its order-9 80 m note); Interface A's FFC corrected to carry **GND_ISO returns** bracketing the 3V3_ISO pair; **three TPD4EUSB30 ESD arrays** added per the CM5 IO reference (both USB ports + HDMI slow lines; TMDS direct, as the vendor does); buck **compensation recomputed by the TI method at 840 kHz** for every rail (the 5 V rails' 16.2 kΩ/4.7 nF/22 pF replace naively rescaled values — the guess was 2× off) and the Eco-mode light-load caveat registered in E3. |
| 1.47 | 2026-08-27 | **All eleven schematic sheets of boards 5 and 8 are drawn** (`hardware/kicad/`, ERC zero errors both projects; see the schematic plan Rev 0.5 for the sheet-by-sheet state). Decisions recorded on recommendation during the pass: **board 8 Q7 closed** (PIN bias generated locally on board 2); **E4 scheme closed** (4-wire PWM fan, 25 kHz, L7812 12 V off the switched branch, drawn B8-05); **Q11 narrowed** (GPS = the purchased NEO-M9N breakout as a daughterboard — no board-5 GPS RF chain); **Q12's jack drawn** with the standard 6-pin data pinout (survival question untouched); **Q13's part closed** (DS3231M; the CM5's integrated RTC rejected — no TCXO); relay rail recorded as fused unregulated `+13V8_RELAY`; board 8's other rails drafted as three more 840 kHz TPS54560B copies pending the board 8 audit; the 23 A reverse-protection element left as a named stand-in (ideal-diode controller selection joins board 8 Q5). The supervisor–board 5 harness is pinned (8 conductors, J11/J50); the CM5 GPIO map and RP2350 pin map are drawn as PROPOSED, to be ratified against the firmware design. |
| 1.46 | 2026-08-27 | Power part selection (`docs/internal/design/power-part-selection.md`, owner-approved on recommendation): **(1)** board 5's 5 V conversion is **two TI TPS54560B** (60 V, 5 A, HSOIC-8) at the E3 scan's 840 kHz — rail A for the CM5, rail B for peripherals; the Murata OKR-T/10 through-hole module rejected because its fixed 600 kHz lands a 3rd harmonic in 160 m. **(2)** The 60 V input rating completes Q1's deferred "exact voltage": board 5 converts **single-stage from the protected 13.8 V branch, and board 8's provisional intermediate buck is deleted** — one fewer switcher, ~2–3 % efficiency back, simpler board 8 (§7/§3 and the rail table updated). **(3)** Q6 closed: supervisor is an **ATtiny1626-SU** on an **MCP1804T-3302I/OT** standby LDO, ≈ 51 µA whole-supervisor standby. LM2678-class TO-263 parts checked and found obsolete; every selected part verified active and stocked. |
| 1.45 | 2026-08-26 | PA power level dissected at the owner's prompt (“what about 200 or 400 W?”) and **100 W internal reaffirmed**: +3 dB is half an S-unit against a supply that breaks 30 A, device physics that gets exotic below one ohm of load impedance, every downstream rating (LPF cores, ATU, PIN stack, power tap), doubled thermals, and −3 dB of every EMC margin — and 400 W at 13.8 V is simply not buildable, forcing the 50 V + boost-converter architecture the study rejected on day one. **The growth path is now on the roadmap instead: a future homebuilt high-power external amplifier** (W6PQL-class LDMOS kit, own supply and enclosure), keyed by the amplifier key jack and sequenced by the RP2350 — the jack this project already committed is that plan's hardware half. |
| 1.44 | 2026-08-26 | Chapter 9 Rev 0.2 — five decisions on recommendation after the board 8 discussion: **(1)** the digital rail becomes an intermediate ~8–9 V from board 8 with 5 V point-of-load conversion on board 5 beside the CM5 (board 8 Q1 closed; the CM5's confirmed 5 A made direct 5 V delivery fail the harness arithmetic; board 5 §7/§9 updated to match); **(2)** rail-plan rows added for board 9's relay bank and board 2's PIN reverse-bias supply (generation point open as new Q7); **(3)** the front-panel rail re-marked for the 192 addressable ring LEDs, brightness cap named a design parameter, LED-data EMC note added; **(4)** the supervisor is a named always-on ATtiny-class MCU on board 8 (new Q6) owning button, soft-start, halt timeout, battery telemetry, and the fan (E4 ownership closed; handshake steps rewritten; the supervisor-identity ambiguity resolved: RP2350 = transmit authority, supervisor = power authority, CM5 advisory to both); **(5)** boards 8/9 zone assignment formally flagged to the partitioning review with recorded priors. |
| 1.43 | 2026-08-26 | Two board 6 decisions from the owner, on recommendation after a full pros/cons pass: **(1) the rear-panel HDMI console jack moves to board 5's rear edge** — HDMI never leaves board 5's copper, board 5's Q6 closes as "none," the board 6 FFC drops to DSI + touch + backlight, and an internal inconsistency resolves (Chapter 13's open items already said the ESD network was on board 5 while three other places said board 6); acknowledged cost is rear-edge crowding, seven connectors, absorbed at layout. **(2) The panel: Waveshare-class 1280 × 800 is the primary** (all three architectural rules survive as written) **with the official 7″ Touch Display 2 as the named supply-chain fallback**, its three rule impacts documented; the specific module still waits on board 5's DSI connector choice. |
| 1.42 | 2026-08-26 | Chapter 13's panel-selection open item gains the Raspberry Pi Touch Display 2 evaluation, prompted by the owner on the 10-inch model's July 2026 release and checked against real specs (raspberrypi.com, press coverage): the 10.1″ is rejected for the built-in by the numbers — its 161.8 × 247.3 mm housing lands almost exactly on the ~250 mm front-panel width the chapter's original reasoning used to reject the 10.1″ class, and its 6.4″ height exceeds both the decided ~120 mm case and the owner's 5–6″ ceiling — while the 7″ Touch Display 2 ($60, 1280 × 720) enters as a serious named candidate against the Waveshare-class 1280 × 800, trading 80 rows of layout for Raspberry Pi's production-longevity commitment and first-party drivers. Neither committed; the panel-selection pass decides with datasheets in hand. |
| 1.41 | 2026-08-26 | CM5 purchase and datasheet capture, same day: the module bought is **CM5016064** (16 GB / 64 GB eMMC / no wireless — the in-stock sibling of the scarce 32 GB config, same $370 price, verified non-wireless on the live product page; spec floor stays ≥32 GB). Chapter 8 §2's module-configuration paragraph corrected in the same pass — it still said 8 GB, a body-text drift from the 2026-08-19 RAM decision that updated the requirements table but not the prose. §2 gains a "module facts that size board 5's design" block from the owner-captured product spec: single +5 V/5 A input (**closes Q1**), 1×USB 2.0 OTG + 2×USB 3.0 (**closes Q9's mapping**, one USB 3.0 spare), PCIe Gen 2 ×1 sizing the NVMe recording headroom at two orders of magnitude past planned use, Gigabit PHY with IEEE 1588, 2×HDMI 2.0 + 2×MIPI, −20…+85 °C, production guaranteed to ≥Jan 2036. All facts flagged for re-confirmation against the full datasheet at layout. |
| 1.40 | 2026-08-26 | Chapter 8: the CM5's in-radio thermal path made an explicit open question (new Q15, appended after Q14 — an earlier draft of this change had collided with the amplifier-key Q10 and was renumbered), prompted by the owner asking whether the official CM5 passive cooler is needed and then spotting the real conflict himself: a finned cooler wants the airflow the shield can (rightly) blocks. §8 records the answer's shape — the cooler is a bench/IO-Board accessory; in-radio cooling is conduction, the standard shielded-compute pattern (thermal gap pad from SoC to can lid, can as radiator, optionally coupled to chassis; perforated stock cans add mm-scale-hole convection without breaking GHz containment). Also corrected a product-name error carried since Rev 1.29: Raspberry Pi's CM5 accessory lineup has no "active cooler" — that name belongs to a Pi 5 accessory; the official CM5 cooler is the passive clip-on, and CM5 fan cooling comes from the IO Case or third parties. The mounting-orientation rationale reworded accordingly (all CM5 thermal solutions still assume a horizontal board, so the orientation rule stands unchanged). Q15 notes the 2026-08-19 height math budgeted an active cooler in the stack — conduction only shrinks that stack, and case height is display-bound regardless, so no dimension changes. Same day, the owner challenged whether the enclosure's internal shield plates make the can redundant — §8 records the answer (no: plates are HF/VHF-grade with cable cutouts, the can is GHz-tight by construction, cables would otherwise carry the CM5's near field through the plates' own holes, the can is the thermal path, and it keeps GHz containment a bench-testable board-level property). |
| 1.39 | 2026-08-20 | Governing-principle clarification, prompted by the owner directly: "port, not a rewrite" is a default tool, not the project's goal — the actual goal, from Chapter 1 on, is fixing the T41's identified weaknesses, and where porting and improvement conflict, improvement wins. Recorded as a callout at the top of Part 1 (Chapter 3) rather than a rewrite of existing text, since the "rule for what qualifies" already stated there was consistent with this — the callout makes the priority explicit rather than implied. |
| 1.38 | 2026-08-20 | Chapter 10 (Board 7): K9HZ's dual-encoder boards dropped in favor of DuPPa's I2C RGB encoder system (RGB Encoder + I2CEncoder V2.1 + RGB LED Ring v1.1, checked against real product pages and the published datasheet), all four encoders, illuminated. Closes open question Q3 (encoder quadrature decoding) by moving decode off the RP2350 entirely — each DuPPa board decodes on its own onboard microcontroller and exposes position over I²C, so the RP2350 just reads a register and takes one interrupt per change. Flagged honestly as a real (if bounded) new-firmware-scope departure from "port, don't rewrite," since K9HZ's optical encoders and whatever interface Phoenix assumed for them no longer apply to this subsystem. |
| 1.37 | 2026-08-20 | Chapter 4's license decision gains a real scope clarification, checked against the actual TAPR OHL text (tapr.org) rather than assumed: the license only covers Documentation its own rights-holder marks with it (§1.4) and explicitly excludes software (§1.6), so Kestrel's choice of TAPR OHL for its own new boards cannot extend to or override T41-EP's or K9HZ's separately-owned designs. T41-EP's actual hardware license verified directly from the authors' own files repository (not a downstream reseller's claim): "Freeware," noncommercial-only, written permission needed from Purdum/Peter for commercial use — one kit reseller's README claim that T41-EP is "TAPR OHL licensed" could not be traced to the original authors and is flagged as unconfirmed rather than repeated. K9HZ's repos confirmed to still carry no formal license, consistent with the earlier NOTE_ON_COPYRIGHT finding. Three separate license situations now stated explicitly instead of implied: Kestrel's own boards (TAPR OHL), T41-EP originals (Freeware), K9HZ boards (informal notice only) — with the existing "buying a bare board sidesteps this, republishing modified files does not" rule extended from Bill's boards to cover T41-EP's originals too. |
| 1.36 | 2026-08-19 | Chapter 7 §3's internal-ribbons table gains a fourth possible layer for the board 7 harness: a conductive braided EMI shielding sleeve over the whole bundle, grounded at the Zone D end, on top of the three treatments already specified (connector-level filtering, twisted pairs, ferrite at entry) — worth considering now that decoupling the switches (Rev 1.35) grows this harness from four encoder cables to potentially eighteen-plus conductors. Distinguished explicitly from plain plastic loom, which helps tidiness (Rev 1.28) but does nothing for EMC. Not sized or priced yet — waits on Q5 settling the real conductor count. |
| 1.35 | 2026-08-19 | Two findings from real Front Panel Express documentation (their own enclosure-assembly manual, supplied by the owner) and a real front-panel decision, all the same day. Chapter 7 §3: the bottom access panel's mechanism is now FPE's actual Housing Profile 2 slide-nut track, built for repeated opening, not a generic "removable panel" placeholder; a stabilizing corner bracket (GZ WI 10 01) is added as a real requirement since the box exceeds FPE's own 150 mm width/height threshold for one; whether the *internal* shield plates can also mount via this profile system, or need standoffs into the side panels instead, is flagged as genuinely unconfirmed by the manual rather than assumed either way — a real question for FPE, not a settled detail. Chapter 10 (Board 7): decided to leave Bill's switch board's eighteen on-board key positions unpopulated and wire real panel-mount switches remotely instead, extending the same decoupling the encoders already have — keeps Bill's proven MCP23017 wiring and ported firmware unchanged, only the mechanical path changes. Real sourced switch options added (NKK LB15CKW01 non-illuminated recommended by default; illuminated NKK/E-Switch alternatives priced and available if wanted). New Q5: whether Bill's board truly scans a matrix or wires each key individually, sizing the harness EMC treatment. |
| 1.34 | 2026-08-19 | Chapter 7 §3 gains a serviceability note the three-tier stack made worth naming: stacking helps the PA (now the most reachable board, under the lid, a real win given how often output transistors are the actual field failure) and hurts the bottom deck, board 5 above all (now buried under two shield plates and a whole deck, despite being one of the more routinely-touched boards — eMMC reflash, USB debug, module reseating). ANAN-100D's own rail-mounted sliding plates already answer this, but add real mechanical complexity beyond what this project has assumed elsewhere. Recommended instead: a removable exterior bottom panel, separate from the internal shield-plate stack, reaching board 5 directly from underneath. E7 updated to carry a connector-orientation consequence: board 5/8 connectors should favor facing down, toward that panel. |
| 1.33 | 2026-08-19 | Chapter 7 §3 revised again the same day, on the owner's own suggestion: give board 1 (the PA) its own third tier, still bolted to the lid for its heatsink, instead of sharing the middle deck's floor space as an extra column. Width becomes confident again — ≈345 mm (13.6″), down from ≈440 mm (17.3″), the middle deck's own 3-column size now setting it. The "does this need more metal" question resolves for free: the new shield plate between the PA tier and the middle deck is the same Zone A/Zone P separation already flagged as open, just reoriented from a lateral wall to a horizontal plate — one open item closes as a side effect. Height deliberately left unquantified rather than corrected to a second wrong number: the "2–3 inches taller" estimate turned out to be reasoning from the diagram's own illustrative exploded-view gaps, the same failure mode that produced the ≈95 mm figure Rev 1.32 corrected. The owner has said 5–6″ overall is acceptable, removing the pressure to pin a tight minimum before board 1 has a real layout. E1 updated. |
| 1.32 | 2026-08-19 | Chapter 7 §3's two-tier height figure (≈95 mm) corrected the same day: it was computed purely from the electronics stack-up and never checked against the 7-inch display (Chapter 8), whose active area alone is ~94 mm tall — already nearly the whole budget, before the physical panel's own bezel adds anything. Checked against a real anchor rather than guessed: the IC-7610, a commercial rig with an equivalent-class display, is 118 mm tall (verified against Icom's own listing). Revised height: ≈120 mm, anchored to that figure rather than the stack-up. Combined footprint ≈440 × 230 × 120 mm — net volume still ~17% smaller than the single-level figure, not the ~34% the height-only comparison first suggested. E1 updated to match. Also added, at the owner's request: a table of every board grouped by its EMC zone letter (A/D/P, plus unzoned boards 8 and 9), for quick reference. |
| 1.31 | 2026-08-19 | Chapter 7 §3's floor-plan finding revised same day against a real precedent: Apache Labs' ANAN-100D (a shipped openHPSDR-based transceiver) is built on exactly the two-tier, shield-plate-separated stack Rev 1.30 cautioned against, so that caution is walked back — proven technique, not a risk to avoid, as long as the plate is genuine solid sheet metal with a real ground bond. Recomputed footprint: ≈440 × 230 × 95 mm, trading ~1.2″ more width for ~4.3″ less depth (now close to the IC-7300's own 9.4″) versus the single-level figure. Explicitly clarified what the plate does *not* solve — Zone A vs. Zone P still needs its own local wall or partition, a separate problem (PA leakage into the receiver) from the one the plate addresses (digital noise into RF). Mounting/bonding method specified for the new metal pieces: metal standoffs for support, conductive gasket or copper foil tape for the actual ground bond, matching the discipline §6 already sets for the case's own seams. Checked directly against Front Panel Express's site: their Milled Parts category covers a flat shield plate or partition sheet outright; a genuinely 3D partition box is unconfirmed, since nothing on their site describes forming or bending. E1 updated to carry all of this. |
| 1.30 | 2026-08-19 | Chapter 7 §3 gains a first-pass floor-plan check: laid out flat by EMC zone, the real nine-board stack comes to ≈410 × 340 × 105 mm (≈16.1″ × 13.4″ × 4.1″), past the 180–260 mm width this project originally estimated from panel size alone before the board count was worked through — not an error in that number so much as a gap it never covered. Standoff-stacking within a zone (boards 3+4 in Zone A, into a two-tier ~100×100mm tower) is recommended as the way to claw back depth; stacking across zones (RF under digital) is explicitly discouraged since it trades a floor-space win for a materially harder EMC boundary. E1 updated to carry the finding. Board sizes used are flagged stated (2–8, from the hardware README) vs. estimated (1, 9 — no real board exists yet). |
| 1.29 | 2026-08-19 | Chapter 8 §8 gains an explicit mounting-orientation rule for board 5: **horizontal, standoff-mounted to the bottom panel, like every other board — not a vertical card-cage.** Previously only implicit in the clock-battery requirement's "reachable on removing the top cover" language; made a stated rule, grounded in the real T41 Builders Manual (boards standoff-mount to the enclosure's Bottom Panel) plus three board-5-specific reasons: the CM5's official active cooler assumes a horizontal, fan-blows-down orientation; board 5's dense rear-panel I/O sits close to the rear panel without long runs when decked in flat; and Front Panel Express is a panel/enclosure shop, not a card-cage machinist. Exact stack position remains an E1/layout detail. |
| 1.28 | 2026-08-19 | Chapter 7 §4 gains a new rule: **every inter-board and board-to-panel connection is a defined, keyed connector with a documented pinout — never a bare point-to-point soldered wire.** Prompted by the owner flagging the "mess of wires" look common to T41 build photos; verified against the real T41 Builders Manual rather than assumed, which calls for boards "interconnected by means of ribbon cables… or the user may elect to direct wire the connections" and contains zero mentions of harness, strain relief, or cable dressing — the mess is a gap in the reference design's own instructions, not sloppy builders. Named three places Kestrel already does better structurally (the isolation barrier's digital-only crossing, board 8 as a real power-distribution board, the board 4↔5 written interface spec) and extended the same discipline everywhere else: pre-made off-the-shelf cable assemblies at fixed lengths (no crimp tool required) and bought, not fabricated, chassis cable-management hardware, consistent with the kit's existing buildability constraints. New open question **E7** for the concrete connector/length/tie-down specifics, gated on the same board-layout dependency as E1. |
| 1.27 | 2026-08-19 | **Board version corrected: V12.6 → V12.8**, verified against Bill's own primary source ("The New T41 V12.8 Boards," April 25, 2026) and his live GitHub repo — wrong since the founding commit, not a change that happened underneath the project. Real technical deltas folded in: attenuators moved to plug-in daughterboard modules (a buildability win — the hardest hand-solder task on the reference RF board no longer exists), the oscillator moved to an 8-output Si5351A-B-GM enabling simultaneous RX/TX clocking for automated calibration, and the LPF/TR carrier board was modified specifically to insert an antenna tuner ahead of the antenna-selection switch — real precedent for board 9. Board 1's PA bullet also corrected (stale reference to "evaluate before designing" superseded by the RD70HVF1C decision). **Gerber-availability/licensing question answered**: Bill's own `NOTE_ON_COPYRIGHT.pdf` prohibits commercial use, says nothing about personal fabrication — not a formal license either way. Self-fabricating to route around his restock delay is not recommended: probably not cheaper or faster at small quantity, doesn't address the actual (software) critical path, and the relationship is worth more than the workaround. |
| 1.26 | 2026-08-19 | Chapter 4's network API section gains a cross-reference to `icomrigcontrol-kestrel-integration.md` — a real portability survey of the user's own IcomRigControl application, run against its actual current GitHub state after an initial pass against a stale local checkout was caught and discarded. No architecture changes; records a recommendation for the eventual network-API contract to align its JSON field naming with `WebRemoteServer`'s existing, independently-designed schema. |
| 1.25 | 2026-08-19 | Chapter 3's determinism-boundary explanation rewritten in plain language — the user found it still confusing despite the technical content being correct. New "In plain language, first" section leads with the worst-case-vs-speed distinction, the airbag/infotainment analogy, and the samples-cross/timing-never-does rule, before the existing technical "In a nutshell" and detailed sections (kept, unchanged, for readers who want the engineering register). Cross-references the standalone `the-determinism-boundary.md` explainer for the full treatment, and adds a short disambiguation note against the unrelated isolation barrier — the most common way this design gets misread. |
| 1.24 | 2026-08-19 | Second receiver promoted from **provisioned** to **planned** — a direct commitment, stated reason: closing this specific gap against the IC-7610 (whose headline feature is dual independent receivers) is a project goal. Interface-spec Q7 restated: whether to build one is decided (yes); the reference-T41 adapter experiments now inform how, not whether. Chapter 6 §2.2 and the RX-loop cross-reference updated to match. |
| 1.23 | 2026-08-19 | Rev B correction, same day as 1.22: the slower, most thorough of the seven sourcing passes found AD9445BSVZ-125 (125 MSPS, Active, in stock) plus a hand-solderable ECP5-class FPGA plus a proper VCXO sample clock — none of which the six faster passes had surfaced — delivering full 1.8–54 MHz direct sampling on Kestrel's own board with no bought module, at the same buildability tier already accepted for the audio codec. Chapter 2's forward reference updated to recommend this path (C); the two earlier compromise paths remain documented fallbacks. |
| 1.22 | 2026-08-19 | Rev B's direct-sampling front end dissected (decision-audit row 9 closed to survived review): six independent sourcing passes found no ready-made path — not even openHPSDR's own reference lineage, now unbuildable as drawn — clears 6 m coverage, direct-sampling performance, and hand-solderability simultaneously. Two real paths recorded in Chapter 2 with a new board 4 open question deciding between them: an all-hand-solderable HF-only front end (6 m stays on Rev A permanently) versus a bought ADC daughterboard covering the full band, on the same exception precedent as the CM5/Pico2/codec. |
| 1.21 | 2026-08-19 | Straight-key mode added to the RP2350 keyer (Chapter 12 §2.2) — a bypass of the iambic timing logic, strictly a subset of what already exists, selectable alongside iambic A/B on the same key/paddle jack. Interface-spec §3.2's advisory command class updated to carry key mode explicitly. |
| 1.20 | 2026-08-19 | **The appliance rule adopted** (Chapter 11): Kestrel runs Linux and the operator must never be able to tell — every setting a commercial radio in this class would not ask about is decided permanently in the design rather than exposed as a menu; the rule settles networking, updates, time, and the console-mode escape hatch as well as storage. Storage specified as **six menu items and no administration**, with export (USB flash drive or network) as the mechanism that lets the on-drive filesystem be chosen for power-loss safety instead of for compatibility. M.2 sizing question closed: **2280 socket**, no capacity limit, with a recommended drive *class* instead (single-sided, DRAM-less, power management enabled) because the real constraints inside a sealed shielded box with the fan off during receive are power, heat, and switcher noise — not capacity. Q7 fully closed. |
| 1.19 | 2026-08-19 | The real-time clock battery made a stated board 5 requirement — CR2032 in a mechanical holder, primary cell with no charge path, reachable on removing the top cover, away from the heatsink — with a note recording why: the IC-7300's soldered surface-mount ML414H beside the main processor spawned a cottage industry of paid mod services and DIY holder-plus-diode fixes (verified against owner accounts and dealer listings). Also noted: Kestrel's three-tier time story means a dead cell costs seconds of satellite acquisition, not a clock that resets every power cycle. Supercapacitor considered and rejected. |
| 1.18 | 2026-08-19 | Two multi-client fixes from a user question (what happens when two devices each need serial and a sound card): the USB gadget now specifies **2–3 CDC-ACM virtual serial ports** alongside the audio interface (the IC-7300MK2's arrangement, free in configuration, sparing operators the COM-port sharing utilities), with a note recording why the second USB-C *cannot* be a second gadget port (the CM5 has one device controller — host-only by hardware); and the network API's streaming channel now explicitly carries **receive and transmit audio**, not just spectrum and I/Q, which is what completes the serve-a-second-computer story — one machine on the cable, every other over the network. |
| 1.17 | 2026-08-19 | QSK paragraph corrected for accuracy after the user's question: relays *can* do full break-in — the IC-7300 does, with two mechanical relays clattering at element rate, its best-documented CW complaint — so Kestrel's PIN-diode choice is recorded as better-than-benchmark (silent, wear-free), not as the only possible QSK. |
| 1.16 | 2026-08-19 | Three commitments (Chapter 4): full QSK *and* semi break-in — board 2's T/R becomes a hybrid (relays hold band/antenna, PIN-diode network switches the receive path at element rate; a first-class requirement on the board 2 detail pass, since the K9HZ carrier is relay-only), with the amp-key hang honesty recorded; licensing decided — GPLv3 code, TAPR Open Hardware License for hardware (the openHPSDR precedent), CC BY-SA 4.0 docs default, Phoenix's inherited terms to be read off the real tree (item 15); and the internal speaker amplifier assigned to board 4 — class-AB not class-D, sequencer- and jack-muted. |
| 1.15 | 2026-08-19 | Enclosure vendor decided: Front Panel Express, the owner's deliberate premium choice — engraved front-panel control legends, complete-enclosure capability, and the anodized-face/chromated-conductive-rear stock that solves the bonding dilemma at the factory. Par-Metal and Modushop stand down to documented alternates; thermal mounting requirements, penetration-schedule review, and gasket discipline carry over unchanged. E1 narrows to the drawing-and-order step. |
| 1.14 | 2026-08-19 | Two closures: board 5 Q13 closed — a battery-backed RTC (DS3231-class, coin cell) joins board 5 alongside GPS, completing the three-tier field time story (NTP → GPS → RTC); and the CM5 RAM tier decided at 16 GB (open item 8 closed) on the user's principle that soldered memory is the one resource you cannot add later — un-gating the time-machine I/Q ring buffer and letting Kestrel software assume 16 GB. |
| 1.13 | 2026-08-19 | Four feature commitments from the what-else discussion: the RX antenna in/out loop (flagged from the 7300MK2 benchmark 2026-08-18, now committed — two rear BNCs + bypass relay on board 2/3, penetration rows added, and the second receiver's diversity antenna path); KISS-TCP added to the network-API contract (software TNC → direct APRS-Command integration over one socket); the post-first-light software backlog recorded as scope (voice/CW memory keyers, RX/TX and I/Q recording, waterfall persistence); and the battery telemetry page, with its one hardware requirement — board 8's current sensing placed to serve measurement as well as protection — added to Chapter 9's requirements. |
| 1.12 | 2026-08-19 | Internal antenna tuner committed as board 9 (Chapter 4): N7DDC ATU-100-lineage relay-switched L-network between the SWR bridge and the antenna jack, 3:1 guaranteed at 100 W stated honestly, tuning algorithm on the CM5 with relay actuation power-gated by the RP2350 (the amplifier-key argument applied to twelve more relays), per-frequency memories in software, one board 7 key becomes TUNE, volume added to the E1 quote dependencies. The eight-board set becomes nine; the partitioning review (audit queue 2) inherits board 9. K9HZ's in-progress ATU noted for evaluation before from-scratch design, per the board 1 courtesy. |
| 1.11 | 2026-08-18 | Decision-audit queue item 1 executed: the isolation barrier dissected (`isolation-barrier-review.md`, published) — null hypothesis argued at full strength and rejected on Kestrel-specific grounds; the TDM framing Q2 carried since the interface spec discovered impossible with the actual PCM1804/PCM1794 converters and the channel plan rederived (ten channels + reserved SD_RX2 + isolated rail, one shared 12.288 MHz BCLK); the second-receiver reservation restated as channel + pin; the isolated supply added to E3 by name; the RF-stitch condition attached; and the codec selected from live verification (NAU88C22YG — with the finding that the hand-solderable codec is extinct as a category, the QFN clause invoked with an iron path preserved, and an ES8388 daughterboard as named fallback). Q2 closed. §2.2 and Q7 corrected accordingly. |
| 1.10 | 2026-08-18 | The RP2350 choice re-examined at the user's request against Teensy 4.1 (disqualified: single core, no home for the core-isolation guarantee), STM32H7-class (the genuine competitor — named as the migration fallback), and heterogeneous Linux+M-core SoCs (a QRP-variant idea, not a Rev A one). Choice stands. Two concrete outputs recorded in board 5's requirements: the E9 pull-down erratum as an explicit design-in rule, and the STM32H745-class fallback. |
| 1.9 | 2026-08-18 | Ferrite kit corrected against a live sourcing verification: FT140-31 is effectively unobtainable at mainstream distributors, so the kit consolidates on 10× FT240-31 (which substitutes in every §4 role at a better quantity price) plus Fair-Rite 0443-series mix-43 clip-ons; verified vendors and prices recorded in `hardware/kestrel-new-parts.md`'s new bench-equipment section. |
| 1.8 | 2026-08-18 | Second receiver promoted from three scattered mentions (the ordered T41 second-receiver adapter, the second-VFO daughterboard, Chapter 3's CM5 headroom reservation) to recorded provisioning: Chapter 6 §2.2 documents that a second RX I/Q stream crosses the barrier as another TDM slot on the existing SD_RX line — no new pins, no new isolator channels, ~12 Mb/s against a 62.5 MHz link — and Q2 now carries the requirement to keep one RX-side TDM slot spare. Interface-spec Q7 opened: experiments run on the reference T41 first; nothing in Rev A depends on the outcome. |
| 1.7 | 2026-08-18 | Transverter-ready commitment for 2 m / 70 cm: native operation is physically outside the Rev A architecture (the Tayloe clock would need 592 MHz / 1.74 GHz from a ~200 MHz-ceiling Si5351) and outside Rev B's HF direct-sampling reach, so the standard transverter path is adopted instead — a reserved rear-panel IF SMA joins the penetration schedule (the GPS port's precedent), transverter keying rides the existing RP2350-sequenced amplifier key jack as a per-band configuration flag, and the software roadmap gains band-table entries, transverter offset handling, and the honest CAT limitation (TS-480 emulation cannot express 144/432; client-side offsets day one, TS-2000 emulation or the native API later). Q14 opened for IF-port detail. Noted convergence: the selected RD70HVF1C is itself characterized through 520 MHz. |
| 1.6 | 2026-08-18 | The cable choke plan gained its internal-ribbons half: flat-cable ferrite cores (a real catalog part class — rectangular aperture sized to the ribbon) at the shield-can boundary on the DSI and board 6 ribbons, resolving the display design's "ferrites at the boundary" to a named part; G-S-G ground interleave promoted to a requirement in interface-spec Q1 (the pinout is the best choke available — costs pins, not parts); per-line connector filtering for the slow board 7 harness; flexible ferrite sheet as the tight-ribbon fallback. Ferrite kit updated; flat cores alone wait for board 6 layout since their aperture is sized to the actual ribbon width. |
| 1.5 | 2026-08-18 | Chapter 7 §4 gained the cable choke plan: every external cable gets a ferrite common-mode choke at the radio end, wound turns where the cable permits (impedance scales with turns squared — 5+ turns on a mix-31 toroid for DC, Ethernet, and audio/key lines), clip-on mix 43 only where connectors forbid winding (USB, HDMI, GPS coax). The §8 ferrite budget line changed from "assortment" to a specified kit (FT240-31 / FT140-31 / mix-43 clip-ons, ~$60–80), purchasable with the EMC bench kit since nothing depends on layout. Operating manual owes a cable-dressing page; flagged for the documentation inventory. |
| 1.4 | 2026-08-18 | Five fold-backs from the standalone noise analysis (`docs/internal/design/noise-analysis.md`, published PDF) of the day's I/O commitments: E3 widened from switchers-only to every oscillator in the box (computed by the new `clock_plan.py` — all three common reference-crystal choices put a 2nd harmonic in 6 m, so containment, not frequency choice, carries that band; best switcher window 840 kHz); V1's state list gained the correlation cases (idle gigabit link, 100 Mb fallback, USB audio streaming profile, NVMe A/B, GPS tracking, amp-key cycling); V3a added — full station power ingress with the amplifier keyed by the radio's own key line (~10 dB margin erosion vs. barefoot); the Chapter 12 sequencer gained step 7, receive un-mute deferred past the amplifier-key release settle; and board 5's host-port 5 V limiter pinned to a linear load switch. |
| 1.3 | 2026-08-18 | Chapter 7 §3 gained an enclosure-sourcing recommendation, researched against real vendor pages rather than assumed: the T41 community's own AI6YM enclosure kit is currently unavailable (pulled from the vendor's shop, no scheduled restock), so Kestrel needs its own choice. Recommended Par-Metal's "Create-A-Size" line in an alodine finish (its own part-number codes explicitly label alodine "EMI/RFI shielded" vs. anodize "no EMI/RFI shielding," independently confirming this document's own finish rule), with Modushop's Galaxy Maggiorato as a stocked anodized fallback needing the masking/scraping treatment. Ruled out SendCutSend and OSH Cut for offering no conductive finish at all. E1 narrowed from an open question to a recommendation awaiting real board depth figures. |
| 1.2 | 2026-08-18 | Digital-mode readiness pass, and the rear panel finished. Chapter 8 §9 gained "The data path: three routes," specifying self-hosted operation (WSJT-X and friends on the CM5 itself, the thing a fixed-function radio cannot do), a USB Audio Class 2 function added to the already-committed gadget port (no hardware impact; the only route to Windows-only software such as VARA HF), and a rear 6-pin mini-DIN DATA jack for equipment with no USB — the last flagged as genuinely optional (Q12). **Found and closed a real omission: the radio had no way to key an external amplifier.** A rear RCA jack is added and, load-bearingly, wired to the RP2350's transmit/receive sequencer rather than the CM5 — Chapter 12 §2.1's sequence gains the amplifier key as its new first and last step, extending the logic-analyzer bring-up test. **GPS promoted from a reserved hole to a committed receiver:** field time synchronization is what FT8/FT4/JS8 need and what a radio with no wireless networking and no battery-backed clock could not previously provide away from an Ethernet cable; scoped to time and position for Rev A, with frequency discipline left as a documented Rev B path. Chapter 7's penetration schedule gained rows for all three. Q2 widened to cover the data path's converter channels; Q10–Q13 opened. |
| 1.1 | 2026-08-18 | Chapter 2 gained a "Sources and verification" section after an independent fact-check of every checkable claim (three corrections: the `HandleButtonPress` line count, the justingiorgi fork's front-panel credit, and the rig/book figures reworded as the project's own estimate). Full acronym audit: every acronym spelled out at first use, document-wide. Chapter 3 gained "Headroom and future-proofing," "Why not an FPGA," and the IC-7300MK2 benchmark section (Rev B receiver target raised to ~105 dB RMDR at 2 kHz). Chapter 4 gained "External control: two layers" (TS-480 CAT kept as the ecosystem layer; a Kestrel-native network API as the feature layer, contract-first, post-first-light). Board 5 I/O committed before layout: second USB-C (host), Gigabit Ethernet, and the M.2/NVMe socket on the CM5's PCIe lane — closing Q7/Q8 as decided, adding Q9; Chapter 7's penetration schedule and V1 survey updated to match. |
| 1.0 | 2026-08-17 | First edition. Consolidates eleven previously separate design documents (T41 project analysis, build strategy, language decision, interface spec, EMC/shielding design, board 5/7/8, RP2350 firmware design, state-machine porting notes, display design) into one chapter-structured book, in narrative order: history → analysis → the architecture decision → the phased plan → buildability → the individual design chapters. Two chapters are new synthesis rather than folded content: Chapter 1 (History) and Chapter 3 (The Architecture Decision). Chapter 5 (buildability) is promoted from a CLAUDE.md rule to its own chapter, since it now governs every board chapter that follows it. The Architecture Study remains a separate, diagram-led companion document rather than being folded in. |

### Provenance — what each chapter traces back to

Each chapter below its "In a nutshell" carries the source document's own
prior revision history where one exists. This table is the map from
chapter back to source, so anyone checking a fact against git history
knows which original file and commit to look at.

| Chapter | Original document | Prior revisions |
|---|---|---|
| 1. History | New — synthesized from the README's history section, itself grounded in Phoenix's `README.md` and `Contributors.txt` | — |
| 2. T41-EP Analysis | `t41-project-analysis.md` | No revision table — original draft, 2026-08-16 |
| 3. The Architecture Decision | New — synthesizes `language-decision.md` and the Architecture Study's determinism-boundary and processor-selection sections | `language-decision.md`: no revision table — original draft, 2026-08-17 |
| 4. Reuse Strategy and Phased Plan | `build-strategy.md` | No revision table — original draft, 2026-08-16; C#/Avalonia references purged 2026-08-17 |
| 5. Buildable on a Ham's Bench | New — elevates the standing rule added to `CLAUDE.md` on 2026-08-17 | — |
| 6. Interface Contract | `interface-spec.md` | Rev 0.1, 2026-08-17 |
| 7. EMC and Shielding | `emc-shielding.md` | Rev 0.2, 2026-08-17 — corrected three buildability violations (stock shield can, gasket tape instead of chromate finish, die-cast dropped) |
| 8. Board 5: Compute Carrier | `board5-compute-carrier.md` | Rev 0.3, 2026-08-17 — two rounds of Phoenix/T41 terminology correction |
| 9. Board 8: Power and Supervisor | `board8-power-supervisor.md` | Rev 0.1, 2026-08-17 |
| 10. Board 7: Front Panel Integration | `board7-front-panel-integration.md` | Rev 0.1, 2026-08-17 |
| 11. RP2350 Firmware | `rp2350-firmware-design.md` | Rev 0.1, 2026-08-17 |
| 12. State Machine Porting | `state-machine-porting-notes.md` | Rev 0.2, 2026-08-17 — Phoenix/T41 terminology correction |
| 13. Display and UI Design | `display-design.md` | No revision table — original draft, 2026-08-17 |

The eleven original files remain in git history at every commit prior to
this consolidation, in full, if a past revision needs to be checked
independently of this document.
