# How Kestrel Works — The Book Plan

*The plan, conventions, and reading guide for a complete, graduate-depth tutorial on the Kestrel transceiver: every stage from the antenna to the speaker, and from the microphone back out to the antenna, explained in plain words. A living document, delivered one chapter at a time. First edition, September 2026.*

## In a nutshell

This book teaches how Kestrel works, all of it, at the depth an engineer with a doctorate would expect, in language that doesn't require one. It follows a signal the way the signal itself travels:

- **In** from the antenna, through every board and chip, until it comes out of the speaker as a voice.
- **Out** from the microphone, through every board and chip, until it leaves the antenna as 100 watts of radio energy.

Along the way, every component gets its own explanation: what it does, why it was chosen, the physics and mathematics that make it work, how it can fail, and how you test it. Every planned feature is explained where it lives in the signal path, with how it cooperates with the rest.

The goal is practical. When you finish a chapter, you should be able to **measure that part of the radio, recognize when it is wrong, and reason about why**. That is what makes the book a debugging and quality-control tool, not just an education.

## Why this book exists, and what it replaces

Kestrel already has a **Board Book**. It explains each board and how to assemble it. This book has a different job, and the two are divided deliberately (decided 2026-09-15):

| Document | Owns | Organized by |
|---|---|---|
| **How Kestrel Works** (this book) | **How and why it works** — physics, mathematics, design reasoning, failure modes, and what to measure | The path the signal travels |
| **The Kestrel Board Book** | **How to build it** — parts, assembly order, winding tables, bring-up steps | Board by board |

Each topic lives in exactly one place. As chapters of this book are finished, the Board Book's theory passages get trimmed to point here, so the two can't drift apart and contradict each other.

## This is a living document

Kestrel's design is not finished. Board 4's exact converter and <mark class="acro">field-programmable gate array (FPGA)</mark> parts, the second receiver's hardware, the clock plan, the Interface A channel list, and the redraw of boards 5 and 8 are all still open.

**The rule this book follows:** describe the radio **as currently decided**, and mark every undecided item where it appears, like this:

> **CAUTION:** **OPEN DECISION —** what is undecided, which candidates are in play, where in the work order it gets settled, and what in this chapter would change when it does.

When a decision closes, the affected chapters are revised and regenerated. Every chapter carries a revision table. **If a chapter disagrees with the decision audit or the work order, the audit and work order win** until the chapter is updated.

## How the book is delivered

**One chapter at a time**, each as its own <mark class="acro">Portable Document Format (PDF)</mark> file. The reason is the same as Rule #1: each chapter builds on the ones before it, so you study it and correct it before the next one is built on top. When all chapters exist, they are assembled into one volume.

## Conventions used in every chapter

**Structure.** Every chapter opens with **In a nutshell** so a skim still teaches something, and closes with the same three sections:

- **What to measure, and what it tells you**: the test points and expected behavior for that stage.
- **Troubleshooting**: symptom → likely cause → what to check.
- **Check yourself**: a few questions that confirm you understood the chapter, not just read it.

**Equations.** Real equations are used, because the numbers matter for debugging. **Every equation is followed by an explanation of each symbol and each step in plain words**, and a worked example using Kestrel's own parts. You never need to already know the math; you do need to read the explanation that follows it. **Part 0 teaches every piece of math the book uses, from the ground up** — read it first if symbols, logarithms, or decibels have ever confused you.

**Acronyms.** Spelled out in full on first use in every chapter, even when an earlier chapter already did. **The first definition is highlighted, the full expansion and the short form together**, like this: <mark class="acro">digital signal processing (DSP)</mark>. The highlight reinforces the term where it's introduced, and makes the definition easy to spot by eye when you flip back to check what an acronym means. Later uses in the same chapter stay plain. *(Rule added 2026-09-15 at the owner's suggestion, and adopted into the house documentation standard for every project.)*

**Symbols.** The first time a chapter uses a math symbol, the words that say what it means are highlighted the same way, for example <mark class="sym"><i>f</i><sub>s</sub>, the sample rate</mark>. Every symbol is also said in words the first time, so you can read an equation aloud. **No symbol ever means two different things in the same chapter**; where textbooks reuse a letter, this book picks a different one and says so. *(Rule added 2026-09-15 at the owner's request, and adopted into the house documentation standard.)*

**Reference codes.** Kestrel's design record gives every feature, decision, and plan step a short code, and the chapter list below uses some of them. <mark class="ref">A feature code is one letter plus a number, like T19</mark>: the letter names the part of the radio (**R** receive, **T** transmit, **A** antenna, **C** clocking, **P** compute, **D** digital modes, **N** computer control and connectivity, **U** user interface, **F** front panel, **W** power and protection, **E** enclosure, **V** compliance) and the number just counts within it, so T19 is the nineteenth transmit feature, transmit predistortion. <mark class="ref">A gap code, like G17, is a known hole in the design</mark>; <mark class="ref">"item 27" is a decision in the decision audit</mark>; and <mark class="ref">a work-order code like B3 is a step in the project plan</mark> (the third step of Stage B). **Every chapter explains the codes before using them, and names each code in words at its first mention.** Chapter 1 has the full key. *(Rule added 2026-09-15 at the owner's request, and adopted into the house documentation standard.)*

**Sources.** Every technical claim about Kestrel cites where it comes from: the decision audit, the work order, a design review, a datasheet, a vendor schematic. General physics and engineering facts cite a standard reference where one matters. **If a number in this book can't be traced to a source, treat that as a defect and report it.** This is the "source spot-check" layer of the work order's verification stack, and this book is one of the places you perform it.

**Diagrams.** Block diagrams, signal-flow charts, spectrum sketches, and timing diagrams are drawn for this book, not copied. Two colors carry meaning throughout:

- **Warm (cream and gold): the analog side of the isolation barrier**, where radio signals exist as voltages.
- **Cool (blue): the digital and compute side**, where signals exist as numbers.

## The chapter plan

The plan below is the whole book. Chapter numbers may shift slightly as it's written; the path won't.

### Part 0 — The math you need (read this first)

*Added 2026-09-15 at the owner's request. Chapter 1 already uses logarithms and decibels, so these come before it. They're numbered M1–M3 so the chapters after them keep their numbers.*

| Ch. | Title | What it covers |
|---|---|---|
| M1 | **Reading the Math** | Every symbol the book uses, said in words: subscripts, the raised dot, fractions, powers and roots, π, ≈, ⇒, and the Greek letters; powers of ten and scientific notation, starting from counting zeros |
| M2 | **Logarithms From Zero** | A logarithm as the answer to "how many times did I multiply?"; base 10 and base 2; why logarithms turn multiplying into adding; getting one from a phone calculator |
| M3 | **Decibels** | Built on M2: dB, dBm, and dBc; why voltage uses 20 instead of 10; S-units; adding up a chain of amplifiers and filters on paper |

### Part I — The whole radio, and the ideas it rests on

| Ch. | Title | What it covers |
|---|---|---|
| 1 | **The Whole Radio in One Pass** | Both signal paths end to end; the nine boards and two computers; the determinism boundary; the scale of signals; sampling in brief; where every feature lives |
| 2 | The Physics Toolkit | Waves and wavelength; decibels in use, building on M3; impedance and matching; resonance and filters; noise and noise figure; mixing; nonlinearity and intermodulation; dynamic range |
| 3 | Signals as Numbers | Sampling and aliasing; quantization; complex numbers and <mark class="acro">in-phase and quadrature (I/Q)</mark> signals; negative frequencies; decimation and interpolation; the Fourier transform and the <mark class="acro">fast Fourier transform (FFT)</mark> |

### Part II — The receive path: antenna to speaker

| Ch. | Title | What it covers |
|---|---|---|
| 4 | The Antenna Port | The jack; static bleed, gas-discharge tube, and receive limiter; board 9 in bypass; the receive antenna loop |
| 5 | Board 2 on Receive | <mark class="acro">Transmit/receive (T/R)</mark> switching with relays and <mark class="acro">PIN (p-type, intrinsic, n-type)</mark> diodes; <mark class="acro">full break-in (QSK)</mark> |
| 6 | Board 3 — The Band-Pass Preselector | Filter design, switching, why preselection matters for a direct-sampling receiver |
| 7 | Board 4 — The Analog Front End | Gain and attenuation ahead of the converter; the <mark class="acro">analog-to-digital converter (ADC)</mark> driver; the anti-alias filter |
| 8 | Board 4 — The ADC and Its Clock | Direct sampling; clock jitter and phase noise; the <mark class="acro">voltage-controlled crystal oscillator (VCXO)</mark>; what really limits dynamic range |
| 9 | Board 4 — Digital Down-Conversion in the FPGA | The <mark class="acro">numerically controlled oscillator (NCO)</mark>; <mark class="acro">cascaded integrator-comb (CIC)</mark> and <mark class="acro">finite impulse response (FIR)</mark> decimation; multiple receivers from one capture |
| 10 | The Isolation Barrier | Why the wall exists; digital isolators; grounding; what may and may not cross |
| 11 | Board 5 — The RP2350 | Programmable I/O; Interface B; hard real time; what it owns and why |
| 12 | The <mark class="acro">Compute Module 5 (CM5)</mark> and Real-Time Linux | Scheduling, isolated cores, the block budget, and the Stage A jitter gate |
| 13 | The Receive DSP Chain | Filtering, demodulation of <mark class="acro">single sideband (SSB)</mark>, <mark class="acro">continuous wave (CW)</mark>, <mark class="acro">amplitude modulation (AM)</mark>, and <mark class="acro">frequency modulation (FM)</mark>; <mark class="acro">automatic gain control (AGC)</mark>; noise reduction; notches; the spectrum and waterfall |
| 14 | Audio Out | Back across the barrier; the NAU88C22 codec's <mark class="acro">digital-to-analog converter (DAC)</mark>; the class-AB speaker amplifier; headphones |
| 15 | The Receive Features | Second receiver (R7), noise-cancelling reference antenna (R12), time machine (R8), multi-slice and <mark class="acro">single operator, two variable-frequency oscillators (SO2V)</mark> (R11, R13), band-opening predictor (D18) |

### Part III — The transmit path: microphone to antenna

| Ch. | Title | What it covers |
|---|---|---|
| 16 | Microphone and Speech Processing | The codec's ADC; equalization and compression; the DATA jack path |
| 17 | Modulation in Software | Generating SSB as numbers; CW and the iambic keyer on the RP2350; digital modes |
| 18 | Board 4 — Digital Up-Conversion and the DAC | Interpolation; the NCO on transmit; the AD9744; reconstruction filtering |
| 19 | Board 1 — The Power Amplifier | Push-pull class AB; bias as a digital value (T3); transformers; heat; thermal foldback (T10) |
| 20 | Board 2 on Transmit | Low-pass filters and harmonics; the directional coupler and <mark class="acro">standing-wave ratio (SWR)</mark> (T5); spectral purity and the <mark class="acro">Federal Communications Commission (FCC)</mark> limits |
| 21 | Board 9 — The Antenna Tuner | The L-network; the tuning algorithm (A1); external tuner mode (A4); the swept SWR analyzer (A8) |
| 22 | Transmit Predistortion | Closing the loop from the <mark class="acro">power amplifier (PA)</mark> output back to the exciter (T19) |
| 23 | Sequencing and Protection | The T/R sequencer (T8, T9); the hardware trip latch (T11); the fault black box (W18) |

### Part IV — The systems around the signal

| Ch. | Title | What it covers |
|---|---|---|
| 24 | Board 8 — Power and Supervision | Power entry; reverse-polarity and over-voltage protection; the supervisor; rails; fans |
| 25 | Boards 7 and 6 — Hands and Eyes | The front panel, encoders, and keys; the display; why the display never changes state |
| 26 | Control and Connectivity | <mark class="acro">Computer-aided transceiver (CAT)</mark> control; network control and its security (N9); <mark class="acro">Universal Serial Bus (USB)</mark> audio and serial (D2); on-radio digital modes (D1); voice control (U14); amplifier control (T17) |
| 27 | Timing and Frequency Accuracy | The frequency reference; <mark class="acro">Global Positioning System (GPS)</mark> discipline; the whole-radio clock plan |
| 28 | <mark class="acro">Electromagnetic Compatibility (EMC)</mark> and the Enclosure | Why a computer inside a receiver is hard; shielding, gaskets, penetrations |
| 29 | Firmware and Software Architecture | The <mark class="acro">hardware abstraction layer (HAL)</mark>; generated state machines; testing; signed updates (P17) |
| 30 | Calibration and Self-Test | Power calibration (T15); engineering-mode test signals (T18) |

### Part V — The book at the bench

| Ch. | Title | What it covers |
|---|---|---|
| 31 | Troubleshooting the Whole Radio | Fault isolation by splitting the chain; reading symptoms; safe power-up |
| 32 | Quality Control, Board by Board | Acceptance checks that tie to the work order's verification stack |
| — | Glossary | Every term used in the book |
| — | Symbols and Equations | Every equation, collected, with its chapter |
| — | Sources | Every document, datasheet, and standard cited |

## The older decibels paper

`decibels-and-spurious-emissions.md` already explains decibels, then spurious emissions. When **M3** is finished, the decibel basics move here and that paper is trimmed to its spurious-emission and FCC-limit material, pointing to M3 for the basics. It isn't trimmed before M3 exists, so the material is never missing in between.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.4 | 2026-09-15 | Reference-code key added to the conventions, so the codes in the chapter list below are explained before they appear. |
| 0.3 | 2026-09-15 | **Part 0 added: M1 Reading the Math, M2 Logarithms From Zero, M3 Decibels**, placed before Chapter 1 because Chapter 1 already uses them. Symbol first-definitions are now highlighted like acronyms, and no symbol means two things in one chapter. Plan recorded to trim the older decibels paper once M3 exists. |
| 0.2 | 2026-09-15 | **Highlighted acronym definitions**, added the same day at the owner's suggestion: every acronym's first definition in a chapter is highlighted, expansion and short form together. Applied to this plan and to Chapter 1, and adopted into the house documentation standard. |
| 0.1 | 2026-09-15 | First edition. Plan, conventions, and chapter list set with the owner: living document with open decisions marked; chapter-by-chapter delivery; real equations explained in plain words; this book owns "how it works," the Board Book owns "how to build it." |
