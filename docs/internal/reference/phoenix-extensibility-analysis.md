# Staying Inside Phoenix: An Extensibility Analysis

*Real, code-cited findings on how Phoenix's actual architecture handles new features, mapped against every planned and newly-suggested Kestrel feature that touches software — so the project can add capability without repeating the T41 community's fork-fragmentation problem. Includes a short note on the legality of borrowing feature ideas from commercial SDRs. August 2026.*

## In a nutshell

The founding worry behind this document is real and specific: the T41 community has many incompatible forks of the same codebase, diverged by hand-patching with no shared reference point to reconcile against. Kestrel's own rule — port Phoenix's tests, DSP chain, CAT layer, and state machines "as code," and treat disagreement with them as a bug until proven an improvement — exists to avoid repeating that. This document asks, feature by feature: **does adding this capability mean extending Phoenix through a mechanism it already provides, or does it mean surgery on core logic, or does it require a genuine structural change?**

The short version:
- **Two of Phoenix's real mechanisms are purely additive** — the CAT command dispatch table and the StateSmith state-machine generator. Most CAT-facing and mode-level features use these and never touch existing code.
- **One area has no seam at all** — the DSP processing chain is a fixed, hand-ordered sequence of function calls. New DSP-level features mean inserting a line into that sequence. This is real surgery, but it's surgery on *the same function*, not a rewrite — which is different in kind from what fragmented the T41 world.
- **One feature is a genuine structural problem** — Flex-style multi-slice simultaneous reception. Phoenix assumes exactly one receiver everywhere, as global singleton state. This needs a deliberate refactor, not an addition — but it's a refactor of *state ownership*, not of the DSP algorithms themselves, and it's gated on hardware (Rev B) that doesn't exist yet.
- **Some new capability has no Phoenix precedent to preserve** — the network API, remote operation, and Kestrel's own planned hardware-abstraction interface are all new territory Phoenix never touched, so there's nothing to "stay within the confines of" there in the first place.

## 1. Two codebases, one determinism boundary — scoping this document

Kestrel's split matters here: Phoenix's C/C++ firmware is being ported to the **CM5's C++ application** (DSP, state machines, CAT, calibration, persistence, UI navigation logic) — the "soft real time" side. The RP2350's real-time firmware (T/R sequencing, PA bias, protection trips, the front-panel bus) is **new C code with no Phoenix ancestor at all**, because Phoenix ran on one Teensy 4.1 doing everything; Kestrel deliberately split that. So this document only covers features that touch the CM5-side, Phoenix-descended C++ — anything living entirely in RP2350 firmware (the fault black-box recorder, the T/R sequencer, the amp-key driver's real-time debounce) is out of scope for "does this fit in Phoenix's architecture," because it was never going to be part of that codebase regardless.

## 2. What was actually found in Phoenix's real source

Read directly from `C:\Dev\Phoenix\code` — every claim below is cited to a real file.

### 2.1 — Directory structure

`code/src/PhoenixSketch/` is a flat Arduino sketch folder (an Arduino IDE hard constraint — it only compiles files in the sketch's own directory), organized by filename prefix rather than subdirectory: `DSP*.cpp/h` (DSP), `CAT.cpp/h` (CAT), `*Sm.cpp/h` (state machines), `RFBoard.cpp/h`/`LPFBoard.cpp/h`/`BPFBoard.cpp/h` (hardware drivers), `MainBoard_Display*.cpp` (UI), `Storage.cpp/h`/`ParamSave.cpp/h` (persistence), `Globals.cpp` (all global singleton state and `setup()`). Tests live in a parallel flat `code/test/` directory.

### 2.2 — State machines: additive to generate, manual to wire in

Six real StateSmith-generated state machines exist (`ModeSm`, `UISm`, `PowerCalSm`, `ReceiveIQCalSm`, `TransmitCarrierCalSm`, `TransmitIQCalSm`), each a self-contained `.drawio` file with its own embedded code-generation config — no separate project file exists, so **generating a brand-new state machine is genuinely mechanical**: copy an existing diagram's config block, draw the new machine, run the generator.

**Wiring a new SM into the running system is manual, per-site work**, though. Every SM is a hand-declared global, started by name in `Globals.cpp::setup()`, and ticked by a hand-written function that calls each SM's dispatch function by name in sequence (`tick1ms()` in `Globals.cpp`, lines 490-499). Non-periodic events are raised by more than 35 individual call sites throughout `Loop.cpp`. There is no registry or event bus — adding a 7th state machine means adding its own line to `tick1ms()` and finding every place in `Loop.cpp` that should raise its events.

### 2.3 — The DSP chain: no plugin seam exists

`ReceiveProcessing()` and `TransmitProcessing()` (`DSP.cpp`) are fixed, hand-ordered sequences — roughly 15 straight-line calls each (`ApplyRFGain → ApplyIQCorrection → ... → AGC → Demodulate → BandEQ → NoiseReduction → ... → PlayBuffer`), with no table, no registration mechanism, and no per-stage timing budget (only one aggregate timer exists for the whole function). Kestrel's own planned "per-kernel CI budgets" is an explicit improvement over Phoenix, not something to port — Phoenix has nothing there to port.

### 2.4 — CAT commands: a genuine, clean dispatch table

`CAT.cpp` (862 lines, matching Kestrel's own docs) implements a real table: `valid_commands[]`, each row a 2-character name plus a read/write function pointer pair, scanned linearly by `command_parser()`. **Adding a command is purely additive**: write the handler functions, add one row, bump the count. Nothing existing changes. This is the cleanest extension point found anywhere in Phoenix.

### 2.5 — Hardware abstraction: Phoenix has none to preserve

There is no abstract-interface HAL in Phoenix — only three plain driver classes for specific chips (`Rotary_V12`, `AD7991`, `Si5351`), no base class, no polymorphism. Phoenix's real "simulation" mechanism is swapping entire `.cpp` files at link time (confirmed in `code/test/CMakeLists.txt` — test binaries link mock `.cpp` files instead of the real hardware driver files). Kestrel's own CLAUDE.md already commits to a real interface-based HAL (`I*Board` classes plus `hal_sim/`) — **this is new territory Kestrel is deliberately building that Phoenix never had**, not a departure from anything worth preserving.

### 2.6 — Tests: low coupling, safe to extend

699 real test cases (`grep`-counted directly) across 17 independent CMake targets, almost entirely without shared fixtures (only 9 fixture classes total, each used within a single file). A new feature's tests are new files or new independent cases — low risk to the existing suite.

### 2.7 — The one structural finding: no multi-instance model exists

Phoenix assumes exactly one receiver, everywhere, as global singleton state: a single global `DataBlock data`, single global `RXfilters`/`agc`, and even its existing two-VFO support is a fixed-size-2 array inside one global config struct (`modulation[2]`, `centerFreq_Hz[2]` in `SDT.h`), not instantiable receiver objects. **Flex-style multi-slice simultaneous reception cannot be bolted onto this** — the relevant state needs to become per-instance (arrays or real objects) instead of singletons.

## 3. The five extension-point categories

Every software-relevant feature below is tagged with one of these, based directly on the findings above:

| Category | What it means | Blast radius |
|---|---|---|
| **CAT-addition** | A new row in `valid_commands[]` plus new handler functions | None — purely additive |
| **New-state-machine** | A new `.drawio` diagram generated with Phoenix's own StateSmith workflow, then manually wired into `tick1ms()`/`Loop.cpp` | Low-to-moderate — generation is clean, wiring is manual but localized |
| **DSP-pipeline-edit** | A new stage inserted into `ReceiveProcessing()`/`TransmitProcessing()`'s hand-ordered call sequence | Moderate — touches a shared core file at a judgment-call insertion point, needs new + existing test coverage around it |
| **New-HAL-module** | A new hardware interface under Kestrel's own (not Phoenix's) planned `I*Board`/`hal_sim` pattern | None to Phoenix — this is new territory regardless of feature |
| **Needs-multi-instance-redesign** | Requires turning Phoenix's singleton receive-chain state into per-instance state | High — a real, deliberate refactor, not an addition |
| **Not Phoenix territory** | Lives entirely in RP2350 firmware, the OS/network layer, or build infrastructure — never touches the ported C++ at all | N/A |

## 4. Feature-by-feature mapping

### 4.1 — Already-planned features (from the master feature inventory)

| Feature | Category | Why |
|---|---|---|
| R10 — DSP receive chain port | DSP-pipeline-edit (mostly a straight port) | Phoenix's existing kernels (`AGC`, `Demodulate`, `NoiseReduction`, etc.) port largely as-is into the same pipeline shape |
| T14/T15 — Exciter processing, per-band calibration | DSP-pipeline-edit + direct state-machine port | `PowerCalSm`/`ReceiveIQCalSm`/`TransmitIQCalSm`/`TransmitCarrierCalSm` port directly, no new mechanism needed |
| D1 — Self-hosted digital modes (WSJT-X, etc.) | Not Phoenix territory | OS-level virtual audio device + process management, not DSP.cpp |
| D2 — USB Audio Class 2 gadget | Not Phoenix territory | Linux USB gadget configuration |
| D3 — Rear DATA jack / DATA mode | New-state-machine + CAT-addition | Closes Gap G20 (`ModeSm` has no DATA mode) using Phoenix's own generator |
| D4 — FreeDV RADE native mode | New-state-machine + DSP-pipeline-edit | A new mode state, plus a new codec-call stage inserted into the RX/TX chain (the codec math itself is an external library, not new Phoenix DSP code) |
| D5 — KISS-TCP / HF packet-APRS | Not Phoenix territory | New network module |
| D9 — Duty-cycle derate policy | Mixed | Policy decision lives in CM5 software; enforcement is RP2350 firmware (not Phoenix territory) |
| D10 — Voice keyer / CW memory keyer | New-state-machine + DSP-pipeline-edit | Builds on `DSP_CWProcessing.cpp`'s existing keyer logic; memory playback is a new sub-mode |
| D11 — RX/TX audio + I/Q recording | Not Phoenix territory (mostly) | A storage module tapping the existing data stream; doesn't restructure the pipeline |
| D12 — Waterfall persistence and recall | New-state-machine + Not Phoenix territory | UI/storage feature; touches display navigation state, not DSP |
| D13 — Multi-tone NR/notch, ML CW decode, neural NR | DSP-pipeline-edit | New kernels inserted into `ReceiveProcessing()` |
| D14 — Remote browser ops, RBN/PSK Reporter, DX cluster | Not Phoenix territory | New network module, no Phoenix precedent |
| N1 — CAT emulation (TS-480) | CAT-addition (mostly a direct port) | The whole point of `CAT.cpp`'s dispatch table |
| N2/N3 — USB gadget/host ports | Not Phoenix territory | OS-level |
| N5/N6 — Network API, multi-client | Not Phoenix territory | No Phoenix precedent exists — genuinely new module |
| N7 — Band data rides CAT | CAT-addition | — |
| U1-U13 — UI/display | New-HAL-module for rendering + New-state-machine for navigation | Kestrel replaces Phoenix's RA8875-specific display code with Qt/QML on the CM5's GPU (a deliberate, already-planned rewrite of the *rendering* layer) — but `UISm`'s navigation *state graph* is still portable using Phoenix's own StateSmith generator, since the states/events are a UI-logic concept independent of what draws the pixels |

### 4.2 — The 13 world-class suggestions

| Suggestion | Category | Why |
|---|---|---|
| 3.1 — Multi-slice simultaneous reception | **Needs-multi-instance-redesign** | The hard one — see §2.7. Gated on Rev B hardware anyway |
| 3.2 — Digital amplifier-control protocol | CAT-addition + New-HAL-module | New CAT-style command set for the protocol; the UART hardware side is a new HAL interface (RP2350-adjacent, not Phoenix's DSP) |
| 3.3 — Swept antenna analyzer | New-state-machine + DSP-pipeline-edit | A sweep-mode state machine, reusing the existing TX chain with a new low-power stepped-frequency stage |
| 3.4 — Noise-cancelling reference-antenna input | DSP-pipeline-edit, but touches multi-instance territory narrowly | Needs a second parallel signal path (not full independent demod, just a canceller reference) — smaller than full multi-slice but not a pure insertion either |
| 3.5 — Satellite/EME Doppler tracking | New-state-machine + Not Phoenix territory | A tracking mode plus a new network module (TLE fetch); drives existing VFO/CAT control, doesn't touch the DSP chain itself |
| 3.6 — Secure-by-design remote operation | Not Phoenix territory | Hardens the new network API (N5), no Phoenix precedent either way |
| 3.7 — Fault "black box" flight recorder | **Not Phoenix territory at all** | Lives entirely in RP2350 firmware, reading telemetry the RP2350 already owns |
| 3.8 — Multi-tone simultaneous auto-notch | DSP-pipeline-edit | Extends the existing notch/NR kernel area, same as D13 |
| 3.9 — Self-learned band-opening predictor | Not Phoenix territory | Reads D11/D12's stored history; doesn't touch the DSP pipeline |
| 3.10 — Voice-activated hands-free control | CAT-addition + Not Phoenix territory | Speech recognition is a new module; its output just raises existing CAT commands/state-machine events |
| 3.11 — Signed, authenticated firmware updates | Not Phoenix territory | Build/deployment infrastructure |
| 3.12 — Built-in low-power test-signal generator | New-state-machine + DSP-pipeline-edit | An engineering-mode state, reusing the existing exciter chain |
| 3.13 — Contest SO2V | Same as 3.1 | It's the same underlying capability, framed for contest use |

## 5. The honest read on "staying within the confines"

Of everything on both lists, **exactly one item (multi-slice reception, 3.1/3.13) is a genuine structural redesign**, and one more (3.4, the noise-cancelling second RX) touches the same territory in a smaller way. Everything else — including several of the most ambitious suggestions (the digital amp-control protocol, the satellite tracker, the swept antenna analyzer, the ML-assisted DSP work already in your own plan) — fits as either a purely additive CAT/state-machine extension, a disciplined edit to an existing pipeline function, or a wholly new module that never touches Phoenix's ported code because Phoenix never had anything like it to begin with.

Even the one hard case doesn't require abandoning Phoenix. The DSP kernels themselves (the actual signal-processing math) don't need to be rewritten — only *which state they operate on* needs to change, from a single global to per-instance data. That's the kind of deliberate, scoped improvement your own project rule already anticipates ("when porting and improvement conflict, improvement wins"), done once, on purpose, with a clear reason — not the ad hoc, uncoordinated divergence that produced the T41 community's fork problem. The difference between "an improvement to Phoenix's architecture, made deliberately and documented" and "a fork" is exactly that: intent, documentation, and staying inside the same codebase rather than walking away from it.

## 6. On borrowing feature ideas from FlexRadio and other commercial SDRs

*(Not legal advice — a general, non-lawyer read of the relevant principles, for the same reason every other section of this document cites real sources rather than asserting from memory.)*

- **Copyright protects expression, not function.** Writing your own code, your own UI, and your own network protocol to achieve "several independently-tunable receivers from one wideband capture" doesn't infringe FlexRadio's copyright even though SmartSDR does something similar — copyright never covers the underlying idea, only the specific code/text/graphics. This is why the wider SDR field (openHPSDR, Apache Labs' ANAN line) already has multiple independent implementations of "multi-receiver" concepts without an infringement dispute over the idea itself.
- **The real risk category is patents, not copyright.** Patent infringement doesn't require copying anything — independently inventing the same specific *method* can still infringe a valid claim on that specific technique. No patent search has been done here; that's a distinct, real task. The general concept (digitize a wide swath of spectrum, run multiple independent demodulators against it) predates FlexRadio by decades, in general SDR and multi-channel-receiver research, which makes a broad patent on the *concept itself* unlikely to be both valid and enforceable — but a patent on some specific implementation detail could still exist.
- **Trade secret law doesn't reach a publicly-sold product's user-visible features.** Since Kestrel isn't using FlexRadio's source, internal documents, or a reverse-engineered protocol, there's no trade-secret exposure from independently building a similar-sounding feature.
- **Avoid their trademarks and their specific protocol/UI details** — don't use "SmartSDR" as a name, don't literally replicate their wire protocol or a distinctive UI layout, and that risk category is closed too.

Practical bottom line: implementing an independent version of a feature idea observed in a commercial product is normal and legal, and it's how this entire field has operated for two decades. For a hobbyist, hand-built kit project, practical enforcement risk is low. If Kestrel ever moves toward selling kits at real commercial scale, a real freedom-to-operate patent search (or a patent attorney consultation) on the handful of most novel features — multi-slice reception and adaptive PA predistortion being the two most technically novel candidates — would be the responsible step, matching the diligence this project already applies to its engineering decisions.

## Sources

- Direct reading of `C:\Dev\Phoenix\code\src\PhoenixSketch\*.{cpp,h}` and `C:\Dev\Phoenix\code\test\*` — file paths, line numbers, and function/struct names cited throughout §2, gathered via a dedicated codebase-exploration pass of the real source (not Phoenix's own documentation or Kestrel's descriptions of it).
- `C:\Dev\Phoenix\code\src\PhoenixSketch\CONTRIBUTING.md` — the project's own (partially stale) extension documentation, cross-checked against the real source rather than trusted at face value.
- `docs/internal/reference/kestrel-master-feature-inventory.md` — the existing planned-feature list mapped in §4.1.
- `docs/internal/reference/kestrel-worldclass-feature-roadmap.md` — the 13 suggestions mapped in §4.2.
- `C:\Dev\Kestrel\CLAUDE.md` — the project's own porting philosophy ("port tests, don't rewrite them," "when porting and improvement conflict, improvement wins") that this document's conclusions are measured against.
