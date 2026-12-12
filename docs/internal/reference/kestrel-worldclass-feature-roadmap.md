# Kestrel World-Class Feature Roadmap

*Every feature already planned or proposed for Kestrel, a set of new suggestions aimed specifically at flagship-class differentiation, and — for all of them — whether they touch a GPIO pin, which one, and on which chip. Built from the project's own feature inventory plus a real look at what today's flagship SDR transceivers actually do. August 2026.*

## In a nutshell

This document has three jobs:

1. **Confirm what's already planned that already reaches flagship territory** — Kestrel is not starting from zero; several already-committed features (the network-native multi-client architecture, the AI-assisted DSP roadmap, the three-tier GPS/RTC/NTP timing chain, graceful thermal foldback instead of a hard cutoff) are the same class of feature that separates a $4,000+ flagship from a mid-range rig.
2. **Propose real additions** — new features, each with a named precedent (what real radio or technique it borrows from), a buildability check against Kestrel's own kit-radio constraints, and an honest note on what it would take to add.
3. **Answer "does it need a GPIO pin, and which one"** for every feature — existing and newly proposed — by checking against the real, verified data already built this session: the CM5 IO Board's 40-pin header (`cm5-40pin-gpio-reference.md`), the RP2350's own native pins (from the real connection report), and the I²C GPIO-expander chips already planned on boards 2/3/7.

**The honest answer, up front: most features don't touch the CM5's 40-pin header at all.** By the project's own determinism-boundary rule, anything RF-timing-critical or safety-adjacent lives on the RP2350, not on Linux — so the bulk of "GPIO-like" control in this radio happens on the RP2350's own pins or through I²C expander chips, never on the CM5 header. Section 3 below explains all three domains before the feature tables use them.

## 1. Three domains of "GPIO" in Kestrel — read this before the tables

Kestrel has three genuinely different kinds of digital pin, and a feature can use any one of them, more than one, or none. Conflating them produces wrong answers, so every table in this document names the domain explicitly.

| Domain | What it is | Who controls it | Real source |
|---|---|---|---|
| **A — CM5/RP1 40-pin header** | The 40 physical pins on the CM5 IO Board's `J8` connector, switched by the RP1 southbridge chip inside the IO Board | The CM5 (Linux side) | `cm5-40pin-gpio-reference.md` (built this session from Raspberry Pi's own vendor files and the official RP1 datasheet) |
| **B — RP2350 native pins** | *(Updated 2026-09-15: board 5 now carries a bare **RP2350B** with **48 GPIO**, `GPIO0`–`GPIO47`, per decision-audit item 4; the text that follows described the earlier Pico 2 module.)* The Pico 2 module's own ~30 GPIOs (`GP0`–`GP28`-ish), entirely separate silicon from the CM5/RP1 pins above, connected to the CM5 side only by the physical SPI/UART wire link between the two boards | The RP2350 (the real-time authority — T/R sequencing, PA bias, protection trips, front panel, keying) | `hardware/kicad/connection-report.md` (current precedent, generated from the schematics being rebuilt — see the board 5/8 decision logs for what's being re-ratified) |
| **C — I²C GPIO expanders** | MCP23017-class chips on boards 2, 3, and 7, each adding 16 more addressable I/O lines reachable over an I²C bus rather than a dedicated physical pin | Whichever controller masters that I²C bus (the RP2350 for real-time-adjacent control, per the determinism boundary) | `k9hz-board-order.md`, board-book Ch. 2/3/7, feature T5/R3/F2 in the master inventory |

A pin name like "GPIO4" is ambiguous without saying which domain — Domain A's GPIO4 (header pin 7, carrying `GPS_RX`) and Domain B's `GP4` (the RP2350's own pin, carrying `FP_SDA`) are two unrelated physical pins on two different chips that happen to share a number. Every table below spells out the domain.

## 2. What's already planned that already reaches flagship territory

Before proposing anything new, it's worth being explicit about what Kestrel has already committed to that most amateur transceivers — including some flagships — don't have:

- **A true network-native, multi-client control architecture** (feature N5/N6) — the same class of design as FlexRadio's SmartSDR and Apache Labs' networked ANAN line, built in from day one rather than bolted on.
- **An AI-assisted DSP roadmap already in scope**: FreeDV RADE neural voice codec (D4), ML-assisted CW decode and neural noise reduction (D13) — most flagships as of 2026 still use classical DSP only for these.
- **A three-tier absolute-time chain** (GPS → RTC → NTP, features C3–C6) — very few amateur rigs carry a GPS-disciplined RTC at all; most rely on a plain crystal that drifts.
- **Graceful three-step thermal foldback** (T10) instead of the hard cutoff most PAs use — a real reliability differentiator borrowed from professional RF PA design practice.
- **A continuous ~90-minute I/Q "time machine"** (R8) — scroll-back-and-decode on stored raw spectrum, enabled by 16 GB of RAM that a typical embedded rig doesn't have.
- **A/B tryboot field-recoverable firmware** (P15) — most rigs have no graceful update-failure story at all; a bad update means a trip back to the factory or a JTAG session.

These are real, cited, already-decided scope — not aspirational. The suggestions below are additions on top of this foundation, not replacements for it.

## 3. New feature suggestions for flagship-class differentiation

Each entry below names a real precedent, explains why it fits Kestrel specifically, and gives an honest buildability read against the project's own constraints.

> **NOTE — the buildability reads below were written under the old rule.** Every "Buildability" line in this section was judged against the project's then-current *kit-radio* constraints (hand-solderable, bench-testable with a tinySA-class analyzer, **no fab-house-only parts**). **Decision-audit item 19 reversed the package half of that on 2026-08-31**: fine-pitch parts are now chosen on merit and placed by fab PCBA. The other constraints — bench-testable with a tinySA-class analyzer, bought shielding hardware, hobbyist enclosure construction — **still bind**. Where a read below says a feature is limited by *package* or *fab-house-only parts*, it is stale; where it cites test equipment or enclosure work, it stands.

### 3.1 — Multi-slice simultaneous reception (Flex-style independent VFOs)

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature R11 (and R13, its contest-SO2V framing). Systematic integration planning pending.

**What it is:** Multiple independent receiver "slices" — each its own VFO, mode, and filter — demodulated simultaneously from one wideband capture and displayed on the same panadapter.

**Precedent:** This is literally FlexRadio SmartSDR's signature feature — 4 slices on the FLEX-6000 series, 8 on the FLEX-8000 series, each an independent VFO/mode/DSP instance pulled from one wideband digitized capture ([FlexRadio SmartSDR Software User Guide](https://edge.flexradio.com/www/uploads/20200818184951/SmartSDR-Software-User-Guide.pdf); [FlexRadio Community](https://community.flexradio.com/flexradio/topics/receiver_slices)).

**Why it fits Kestrel:** Rev B's planned direct-sampling front end (feature R9, ~105 dB RMDR target) digitizes a wide swath of spectrum at once — architecturally, this is *already* most of what multi-slice reception needs. Once that hardware exists, additional slices are a software/DSP-budget question, not a new-hardware one, and Kestrel's CM5 has the headroom (Strategy Ch. 3's own "~90% of the block budget idle" figure) to run several.

**Buildability:** **Unblocked 2026-08-31 by decision-audit item 27.** This entry originally read *"Rev B only — the Rev A Tayloe QSD (feature R1) has a single analog local oscillator and can't produce multiple independent slices,"* with a limited two-slice Rev A workaround. **There is no longer a Rev A stage to wait through:** board 4 carries the direct-sampling front end from the start, so the wideband capture multi-slice needs exists in the first build. The gate is now purely the DSP state-ownership refactor (decision-audit item 26), not hardware. No new connectors or board changes — this is a DSP/UI feature.

**Digital control:** None new. Rides the existing SPI sample link (Domain A/B boundary already defined) and the Si5351 synthesizer interface already planned.

### 3.2 — Digital amplifier control protocol (replaces the bare analog amp-key line)

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature T17. Systematic integration planning pending.

**What it is:** Instead of a dumb relay-closure keying line, a real bidirectional digital protocol — band data, fault status, requested power level — riding the same physical amp-key jack, backward-compatible with a plain analog closure for older amps.

**Precedent:** Elecraft's ACC-port amplifier control and Icom's CI-V band-data output both do this; modern solid-state amps (e.g. the current crop of LDMOS auto-tuning amps) expect digital band data rather than BCD lines.

**Why it fits Kestrel:** This directly resolves **Gap G3** (the amp-key jack currently has no rated driver at all) with something more capable than the minimum fix, and reuses the already-decided "band data rides CAT, not BCD lines" philosophy (feature N7) for the amplifier link too.

**Buildability:** High. No new connector — J26 (the RCA jack) gets a small microcontroller-side UART instead of just a switching FET, and the switching FET (needed regardless per Gap G3's own requirement) stays for backward compatibility with legacy amps that only understand a closure.

**Digital control:** Domain B (RP2350 native) — needs one UART pair from the RP2350, in addition to the switching FET's existing gate-drive pin.

### 3.3 — Built-in swept antenna/SWR analyzer ("poor man's VNA")

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature A8. Systematic integration planning pending.

**What it is:** A full swept return-loss plot (not just a single-frequency SWR number) shown on the display, using the transmitter's own synthesizer at very low power stepped across a band and the existing directional coupler (feature T5) to log the reflection at each step.

**Precedent:** The IC-7300's built-in antenna analyzer does a single-frequency SWR reading; a full swept plot is closer to what a dedicated antenna analyzer (e.g. a RigExpert or the tinySA already in the project's own bench kit) provides, done here without leaving the radio.

**Why it fits Kestrel:** The project's whole EMC/bring-up philosophy already caps test equipment at a tinySA-class analyzer — this feature effectively builds a basic version of that capability into the radio itself, which fits the "buildable on a ham's bench" ethos exactly instead of fighting it.

**Buildability:** High. Reuses T5's coupler and the already-planned low-power TUNE-cycle sequencing (feature A4) — the RP2350 already knows how to fire a low-power test carrier for the ATU; sweeping its frequency across a band during that same low-power window is a firmware extension, not new hardware.

**Digital control:** None new — reuses A4's existing sequencing and T5's existing ADC path.

### 3.4 — Adaptive-cancellation noise-reference antenna input

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature R12. Systematic integration planning pending.

**What it is:** A second, small "noise antenna" RF input (a short whip or loop placed near a local noise source) feeding an adaptive LMS (least-mean-squares) canceller in DSP, subtracted in real time from the main receive signal.

**Precedent:** This is the DSP-native equivalent of external analog noise-cancelling accessories (e.g. the MFJ-1026 class of product) that many contest and DXpedition stations already run externally — Kestrel's compute headroom lets this happen adaptively inside the radio instead of as an outboard box with manual phase/gain knobs.

**Why it fits Kestrel:** Extends the already-reserved second-receiver interface (feature R7, which already lists "noise-cancelling" as one of its intended uses) with a concrete implementation path.

**Buildability:** Medium — needs one more rear-panel RF input (a BNC, matching the existing RX loop's connector class per feature R5) and an ADC channel, but no new digital control logic beyond what R7 already reserves.

**Digital control:** None new — pure RF input plus DSP; the interface (SD_RX2 on Interface A) is already reserved per feature R7.

### 3.5 — Satellite and EME Doppler-tracking VFO automation

**Status: not selected (as of 2026-08-31)** — the only one of the 13 suggestions the owner did not include when logging features to be done. Left here as a live suggestion, not withdrawn.

**What it is:** Using the radio's own GPS position fix plus a satellite ephemeris (TLE) pulled over the network, automatically track Doppler shift on both RX and TX VFOs in real time during a satellite or EME (moonbounce) pass, with the pass geometry shown on the GPU-composited display.

**Precedent:** Widely used externally today via software like SatPC32 or Gpredict driving a rig's CAT interface from a separate computer; Kestrel already has CAT, GPS, and a network stack natively, so this becomes a built-in mode rather than a tethered-PC dependency.

**Why it fits Kestrel:** Builds directly on already-committed features C3 (GPS position) and the CAT/network stack (N1/N5) — no new hardware, just software that connects capabilities the radio already has.

**Buildability:** High — pure software.

**Digital control:** None.

### 3.6 — Secure-by-design remote operation

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature N9. Systematic integration planning pending.

**What it is:** TLS-encrypted, authenticated network control instead of the plaintext CAT-over-network protocols common in the ham radio industry (a real, frequently-cited weak point in remote-operable rigs).

**Precedent:** Standard practice for any modern network-connected device; conspicuously absent or optional-and-off-by-default in most amateur radio remote-control implementations today.

**Why it fits Kestrel:** Directly hardens the already-planned network API (feature N5) and multi-client capability (N6) — this is a software design decision to make at N5's implementation time, not a bolt-on.

**Buildability:** High — the CM5 has ample compute for TLS; this is an implementation-detail decision on N5, best recorded as a requirement now so it isn't skipped later under time pressure.

**Digital control:** None.

### 3.7 — Fault "black box" flight recorder

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature W18. Systematic integration planning pending.

**What it is:** A small persistent ring buffer, continuously logging the last several seconds of protection-relevant telemetry (SWR, PA temperature, supply current, bias state, trip flags), that freezes and saves the instant a hardware trip fires — so a field failure's post-mortem doesn't depend on the operator's memory of what happened right before the radio tripped.

**Precedent:** Standard practice in automotive and aviation fault recording; not something amateur transceivers typically do, and a genuine reliability/diagnosability differentiator.

**Why it fits Kestrel:** The RP2350 already owns exactly this telemetry as the real-time protection authority (feature T11) — this proposal is "keep a short rolling log of what T11 already watches," not new sensing.

**Buildability:** High — a small SPI flash or even RP2350-internal RAM ring buffer, sized for a few seconds at the trip-relevant sample rate.

**Digital control:** Domain B (RP2350 native) — no new external pins; it's a firmware feature operating on telemetry T11 already reads.

### 3.8 — Multi-tone simultaneous auto-notch

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature D17. Systematic integration planning pending.

**What it is:** Extends the already-planned auto-notch (part of feature D13) to suppress several simultaneous interfering carriers at once, not just one.

**Precedent:** Multi-tone adaptive notching is standard in professional DSP receivers; most ham-radio auto-notch implementations (including many flagships) still handle only a single tone well.

**Buildability:** High — a DSP algorithm change within the already-planned D13 scope, no hardware impact.

**Digital control:** None.

### 3.9 — Self-learned band-opening predictor

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature D18. Systematic integration planning pending.

**What it is:** Instead of (or alongside) externally-sourced propagation prediction, the radio learns from its **own** long-term recorded receive history at its **own** location — using the already-planned recording (features D11/D12) and the time-machine buffer (R8) — to notice patterns ("this path from this grid square tends to open around this local time on this band") and surface a notification.

**Precedent:** Not aware of any shipping amateur transceiver that does this from its own data; existing tools (VOACAP, PSK Reporter overlays) all use third-party or crowd-sourced data rather than the radio's own history at its own specific location and antenna.

**Why it fits Kestrel:** This is close to unique to Kestrel's specific combination of always-on recording (D11/D12), a large local storage budget, and real compute headroom — a good candidate for a genuinely novel, patent-worthy-flavor differentiator rather than a catch-up feature.

**Buildability:** Medium — needs real data science work (even a simple historical-pattern-matching heuristic is a meaningful engineering task), but no new hardware.

**Digital control:** None.

### 3.10 — Voice-activated hands-free control

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature U14. Systematic integration planning pending.

**What it is:** Local (not cloud-dependent, consistent with the appliance rule's "no unnecessary internet dependency") wake-word-triggered voice commands — "set 20 meters," "log this contact" — using the CM5's compute for on-device speech recognition.

**Precedent:** Increasingly common in consumer electronics; essentially absent in amateur radio.

**Why it fits Kestrel:** The CM5's GPU/compute headroom (already cited for D13's neural DSP work) can run a small local wake-word/command model without a network dependency, keeping the appliance rule intact.

**Buildability:** Medium — real integration work, but no new RF or protection-adjacent hardware. Optionally wants a dedicated "listening" indicator LED and a physical mute/disable control (a real feature that should exist regardless, for privacy — a radio that might be listening needs an unambiguous hardware "definitely not listening" control, not just a software toggle).

**Digital control:** A dedicated hardware mute switch/LED is a good idea regardless of whether the voice feature ships — this would be a new front-panel control. **Domain C (I²C expander)** — natively fits alongside board 7's existing MCP23017-scanned key matrix (feature F2) as one more key, rather than needing a dedicated new pin anywhere.

### 3.11 — Signed, authenticated firmware updates

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature P17. Systematic integration planning pending.

**What it is:** Cryptographically signed firmware images for both the CM5 and the RP2350, so a corrupted or malicious update can't be installed even if someone gets access to the update mechanism.

**Precedent:** Standard practice for any consumer device with field-updatable firmware; extends the already-planned A/B tryboot recovery (feature P15) with an integrity guarantee tryboot alone doesn't provide (tryboot protects against a *bad* update bricking the radio; signing protects against a *malicious* one being installed at all).

**Buildability:** High — a software/build-pipeline addition to P15, no hardware impact.

**Digital control:** None.

### 3.12 — Built-in low-power test-signal generator ("engineering mode")

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature T18. Systematic integration planning pending.

**What it is:** A CW/two-tone/swept-frequency test signal generated internally from the exciter chain at controlled low power, for the builder's own bring-up and periodic self-check, without needing an external signal generator.

**Precedent:** Matches the project's own stated bench-equipment cap (multimeter, basic scope, signal generator, near-field probes, tinySA-class analyzer — CLAUDE.md) by making the radio partly self-testing instead of assuming the builder always has an external generator on hand.

**Buildability:** High — reuses the existing exciter and Si5351 synthesizer chain (features T14, C1), sequenced through the already-planned low-power TUNE-cycle path (A4).

**Digital control:** None new.

### 3.13 — Contest-grade SO2V (single-op, two VFOs, one antenna) leveraging the wideband front end

**Status: SELECTED by the owner 2026-08-31** — logged as master inventory feature R13. Systematic integration planning pending.

**What it is:** The contest-operating framing of suggestion 3.1 — listening to two spots within the same band simultaneously on one radio and one antenna, a capability serious contesters specifically shop for.

**Precedent:** Native to Flex/Apache-class SDRs' multi-slice architecture; a well-known, named operating technique (SO2V) in the contesting community.

**Buildability / digital control:** Identical to 3.1 — Rev B hardware-enabled, software-only once that exists.

## 4. Considered and not recommended

For the same rigor the project already applies to its "explicitly decided against" list (master inventory, Part III), a few ideas were considered here and are **not** being recommended, with the reason:

| Idea | Why not |
|---|---|
| Onboard large-language-model conversational assistant | Gimmick risk — real value (voice VFO control, logging) is better delivered as suggestion 3.10's narrow, local wake-word command set than as an open-ended chatbot, which also strains the appliance rule (Kestrel should never feel like it's running a chatbot). |
| Built-in cellular modem for remote access without Wi-Fi/Ethernet | Directly conflicts with the project's own decided-against internal-wireless-transmitter policy (master inventory Part III) — a cellular modem is exactly the kind of internal RF source the no-Wi-Fi decision exists to keep out of an HF receiver enclosure. |
| Decorative RGB case lighting beyond the already-planned functional encoder rings (feature F3) | Doesn't serve an operating purpose; the front-panel RGB budget is already allocated to a real function (encoder feedback), and adding more risks the brightness/current budget flagged in feature F4 for no operational gain. |
| Touchscreen-only control (no physical keys/encoders) | Directly contradicts the project's own field-radio ethos and the eighteen-key/four-encoder physical control philosophy (features F1/F3) — gloved-hand, bright-sunlight field operation needs physical controls, a lesson the whole front-panel design already reflects. |

## 5. Digital-control census — every feature that touches a real pin

This table covers every feature (existing, from `kestrel-master-feature-inventory.md`, plus the new suggestions above) that involves **some** form of digital control — a GPIO pin on either chip, or an I²C-expander line. Features with no digital-control involvement at all are grouped in Section 6 instead of repeated here.

| Feature | Domain | Pin(s) / bus | How it's incorporated |
|---|---|---|---|
| SPI sample link (feature P3) | A + B | Header pins 19/21/23/24/22 (GPIO10/9/11/8/25) ↔ RP2350 GP16/19/18/17/20 | Fixed by RP1's hardware SPI0 peripheral location on the header side; matched to the RP2350's own hardware SPI0 pins on its side. Ratified. |
| UART control/telemetry link (feature P4) | A + B | Header pins 8/10 (GPIO14/15) ↔ RP2350 GP0/GP1 | Fixed by RP1's hardware UART0 location; RP2350's own UART0 pins on its side. Ratified. |
| GPS PPS + NMEA to the CM5 (feature C4) | A | Header pins 7/12/29 (GPIO4/18/5) | Plain digital I/O, not a fixed hardware-peripheral location — chosen deliberately clear of the SPI cluster. Ratified 2026-08-29, corrected after a real conflict was caught against the halt-request signal. |
| Shutdown handshake (feature W8) | A | Header pins 26/31 (GPIO7/6) | `CM5_HALT_REQ`/`CM5_HALTED_n`, sourced from board 8's supervisor via harness connector J50, passed through board 5, terminating on the CM5 header. Ratified. |
| Backlight enable (feature U4) | A (drawn) vs. B (specified) — **unresolved, Gap G10** | Header pin 36 (GPIO16) as drawn; RP2350 as specified in Strategy Ch. 13 | Contradiction not yet resolved — see `board5-decision-log.md`. |
| Touch controller interrupt (feature U5) | A (drawn) vs. B (specified) — **unresolved, Gap G10** | Header pin 37 (GPIO26) as drawn; RP2350 as specified in Board Book Ch. 6 | Same open contradiction as above. |
| Front-panel I²C trunk (feature F5) | B | RP2350 GP4/GP5 (`FP_SDA`/`FP_SCL`) | Masters the I²C bus that reaches boards 2/3/7's expander chips (Domain C) — this is where Domain B and Domain C connect. |
| BPF relay switching (feature R3) | C | MCP23017 on board 3 | Board 3's own onboard expander; mastered over I²C from board 5/7's bus per feature F5. |
| LPF relay + attenuator/SWR-detector control (feature T5) | C | MCP23017, ULN2803A driver array, `74HC237`/`CD74HC4514M96` decoders on board 2 | Same I²C-expander pattern as R3, on board 2. |
| Front-panel key/encoder scan (feature F2) | C | 2× MCP23017 on board 7 | Board 7's own expanders, same bus. |
| I2C1 bus (unconfirmed) | A — **open, question B5-1** | Header pins 3/5 (GPIO2/GPIO3), candidate only | Mentioned as "already allocated" in the interconnect design's prose but never given a ratified pin number — needs a real decision before it's used for anything, including any of this document's suggestions. |
| RP_RUN — RP2350 reset (unconfirmed) | A — **open, question B5-1** | Header pin 13 (GPIO27), candidate only | Pre-pivot document proposed this; never ratified post-pivot. |
| T/R sequencer, PA bias DAC (features T3/T8/T9) | B | Not yet assigned — **Gap G5** | Real RP2350 pins, but the connector carrying them to boards 1/2 doesn't exist yet in the fresh design. |
| Amp-key driver (feature T16, Gap G3) | B | Not yet assigned | Needs a real RP2350 GPIO (or, if suggestion 3.2 is adopted, a UART pair) once G3 is resolved. |
| **New — 3.2 Digital amp-control protocol** | B | Not yet assigned (a UART pair, in addition to the existing switching-FET gate pin) | Proposed alongside resolving Gap G3, not instead of the FET (kept for legacy-amp backward compatibility). |
| **New — 3.7 Fault black-box recorder** | B | No new pins — reads telemetry T11 already owns | Firmware-only addition to the RP2350's existing protection-monitoring role. |
| **New — 3.10 Voice-control mute switch/LED** | C | A new key on board 7's existing MCP23017 scan matrix | No new dedicated pin — rides the existing key-scan expander, same pattern as every other front-panel key. |
| CW key/paddle jack (Gap G2) | B | Not yet assigned — needs 1–2 RP2350 GPIOs (straight key = 1 contact; iambic paddle = 2) | Real open item; the pin(s) exist on the RP2350, just not chosen yet. |
| DATA jack PTT/squelch (Gap G4) | B | Not yet assigned | Same situation — real RP2350 pins needed, not yet chosen. |

## 6. Features that need no digital control pin at all

Grouped rather than itemized one-by-one, since the reasoning is the same within each group:

- **Pure RF/analog signal path** — the entire RF receive chain (R1, R2, R4, R6, R9), RF transmit chain (T1, T2, T4, T12, T13, T14), antenna system (A1's actual L/C network, A6, A7), and the noise-cancelling antenna input (suggestion 3.4)'s RF path itself. These are signals, not control lines; where a relay or switch in these chains needs *actuating*, that control line is listed in Section 5 under the relevant Domain-C entry, but the RF path itself is not a GPIO.
- **Pure software/compute features with no hardware trigger** — the entire digital-modes list (D1, D2, D4–D16), the CAT/network stack (N1, N5, N6), most of the UI (U1, U3, U6–U11, U13), and new suggestions 3.1, 3.3 (partially — see below), 3.5, 3.6, 3.8, 3.9, 3.11, 3.13. These run entirely on the CM5's compute and never assert a dedicated pin.
- **Timing/clock generation that's a synthesizer output, not a digital control line** — the Si5351 LO chain (C1), the shared BCLK/FSYNC master clock (C2). These are analog/RF clock signals riding dedicated synthesizer outputs, conceptually different from a GPIO even though they originate from digital hardware.
- **Compliance and verification protocol (V1–V9)** — these are test *procedures*, not features that live in the radio's own hardware.
- **Enclosure/mechanical/EMC features (E1–E13)** — physical construction, not digital control.
- **Suggestion 3.3 (swept antenna analyzer)** is listed here as "no *new* control" specifically because it reuses A4's existing low-power TUNE sequencing (which does live on the RP2350) rather than adding anything new — see the entry's own writeup above rather than treating it as a new Domain-B item.

## Sources

- `docs/internal/reference/kestrel-master-feature-inventory.md` — the full existing feature list and Gap numbering referenced throughout.
- `docs/internal/reference/cm5-40pin-gpio-reference.md` — the real CM5/RP1 40-pin header capability and assignment data (Domain A).
- `hardware/kicad/connection-report.md` — real RP2350-side pin assignments (Domain B), generated from the schematics currently being rebuilt; treated as precedent per the board 5/8 decision logs, not as unquestionable final fact.
- `docs/internal/design/kestrel-strategy.md` Ch. 3, 8, 11 — PIO allocation, determinism-boundary rule, RP2350's real-time authority.
- `docs/internal/design/board5-decision-log.md`, `board8-decision-log.md` — open questions this document's suggestions must go through before any of them become real commitments.
- [FlexRadio SmartSDR Software User Guide](https://edge.flexradio.com/www/uploads/20200818184951/SmartSDR-Software-User-Guide.pdf) and [FlexRadio Community — receiver slices](https://community.flexradio.com/flexradio/topics/receiver_slices) — real multi-slice architecture precedent (suggestions 3.1, 3.13).
- [Elecraft K4 product page](https://elecraft.com/products/k4-transceiver) and [Hamshack Reviews — Elecraft K4](https://hamshackreviews.com/elecraft-k4-direct-sampling-hf-transceiver/) — real current flagship dynamic-range and architecture benchmarks referenced in Section 2.
- [HamPost — Best HF Transceivers 2026](https://www.hampost.com/guides/best-hf-transceivers-home-station) — real 2026 market-tier context.

## A note on how to use this document

**Update, 2026-08-31:** the owner has selected 12 of the 13 suggestions in Section 3 (all but 3.5, satellite/EME Doppler tracking) as features to be done for this project, and logged them into `kestrel-master-feature-inventory.md` as GOAL-status features (R11, R12, R13, T17, T18, A8, D17, D18, N9, U14, P17, W18). Each selected suggestion above is marked with its status and the master-inventory feature number it became. This closes the gap between "suggestion" and "committed scope" for those twelve — **but committing to the scope is not the same as deciding how to build it.** The owner has explicitly deferred that second question — how to systematically incorporate these thirteen (now twelve-plus-existing) features alongside everything else already planned, in an organized and deliberate order that doesn't repeat the board 5/board 8 schematic-rebuild's error rate — to its own dedicated planning session, not something to improvise feature-by-feature as each is touched. Suggestion 3.5 remains an open, un-selected suggestion, not withdrawn.
