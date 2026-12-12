# Kestrel Master Feature Inventory

*A whole-radio checklist mapping every planned feature to the board and component that implements it, compiled from the project's own design record. Built as the foundation for the board 5 and board 8 from-scratch schematic rebuild. August 2026.*

## In a nutshell

This document answers one question for every feature the project has ever committed to: **which board does it live on, and which real part implements it?** It is organized into four parts:

- **Part I** — every feature, grouped by function (RF receive, RF transmit, antenna/tuning, timing, compute/interconnect, digital modes, CAT/connectivity, UI/display, front panel, power/protection, EMC/enclosure, compliance), each row marked **DESIGNED** (real parts, drawn), **SPECIFIED** (parts named, not drawn), or **GOAL** (committed scope, no parts yet).
- **Part II** — the real gaps: features with a stated goal and no component or connector behind them yet. Two are marked critical because they block the board 5 rebuild directly.
- **Part III** — what the project has explicitly decided *against*, so the rebuild doesn't relitigate settled questions.
- **Part IV** — the short version: what to keep, what to discard, and what to draw fresh, specifically for boards 5 and 8.

Every claim below is cited to a real source document — `kestrel-strategy.md`, `kestrel-board-book.md`, `decision-audit.md`, `build-log.md`, the interconnect design docs, or the real BOM/netlist files — never to memory or convention. Nothing here was read from the old, soon-to-be-discarded KiCad files, so this list is safe to use as the checklist for drawing the fresh schematics.

> **NOTE:** Board numbering used throughout: 1 = PA · 2 = LPF/SWR/T-R · 3 = BPF preselector · 4 = RF + codec · 5 = Compute interconnect · 6 = Display adapter · 7 = Front panel · 8 = Power + supervisor · 9 = Internal ATU. Board 9 was added by Strategy Ch. 4 on 2026-08-19.

## 1. RF receive chain

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| R1 | ~~Tayloe QSD quadrature detector~~ — **SUPERSEDED 2026-08-31** | Board 4 | — | decision-audit item 27 | **DROPPED.** Board 4 is built with the Rev B direct-sampling receiver from the start (R9); the Tayloe receive front end is skipped rather than built first. The Tayloe *exciter* (QSE, feature T14) is unaffected and remains |
| R2 | ~~192 kHz / 24-bit I/Q digitization via PCM1804~~ — **SUPERSEDED 2026-08-31** on the receive side | Board 4 | — | decision-audit item 27 | **DROPPED for receive**, replaced by R9's direct sampling. The PCM1794 *transmit* DAC and the NAU88C22 codec are unaffected and remain |
| R3 | Band-pass preselector, relay-switched, one filter per band group | Board 3 | Bought T41 BPF board: MASWSS0179 ×21, 74LVC1G04GW ×11, MCP23017-E/SO, LM1117-3.3, BAS70H ×4, CONSMA001-G ×4; builder-wound toroids | `k9hz-board-order.md`; BOM workbook; Board Book Ch. 3 | DESIGNED (bought) |
| R4 | RX step attenuators | Board 4 (mule board) | PE4312 ×2 on a socketed plug-in daughterboard | Strategy Ch. 4, Ch. 6 Q3; BOM workbook | SPECIFIED |
| R5 | RX antenna in/out loop — external preamps/filters/RX-only antennas, diversity entry | Board 2/3, rear panel | 2× bulkhead BNC + receive-grade bypass relay | Strategy Ch. 3, Ch. 7 §4 | GOAL (no parts) |
| R6 | Antenna-port survival chain — static bleed, GDT, RX limiter | Board 2 | 100 kΩ 2 W bleed resistor, ~350 V GDT, back-to-back PIN/switching-diode limiter (+10 dBm engage) | `engineering-analyses.md` §3 | SPECIFIED (topology open) |
| R7 | Second receiver — diversity, noise-cancelling, split/pileup, dual-band watch | Board 4 (+ reservation on board 5) | **Revised 2026-09-06 for decision-audit item 27.** The pre-DUC entry read *"needs a 2nd PCM1804 + front end"* — ~~PCM1804~~ is no longer board 4's receive converter. Split/pileup and dual-band watch **inside the sampled bandwidth now cost no extra hardware at all**: they are R11 slices off the single direct-sampling ADC. What still needs hardware is only the part that requires a *second antenna* — diversity and noise-cancelling: a **second direct-sampling ADC + RF front end feeding a second DDC channel in the ECP5**. Interface side unchanged: reserved isolator channel + FFC conductor `SD_RX2` | Strategy Ch. 6 §2.2 + Q7; features doc §1; decision-audit item 27 | GOAL — **SELECTED for active development 2026-08-31**; interface reserved only, not yet built. Second-ADC device choice finalizes with board 4's other class-level parts (gap G17) |
| R8 | "Time machine" — ~90 min continuous I/Q ring in RAM, scroll back and decode | CM5 software | Enabled by the 16 GB RAM decision; ~10 GB ring | Strategy Ch. 3; build log 2026-08-19 (c) | GOAL (software) |
| R9 | **Direct-sampling receiver — now board 4's actual receiver, not a future upgrade** (~105 dB RMDR target) | Board 4 | AD9445BSVZ-125 (100-TQFP-EP, drag-solderable), Abracon ABLNO-V-122.880MHZ-T VCXO, ECP5-class FPGA | `rev-b-front-end-review.md` Path C; decision-audit items 9 and **27** | **COMMITTED 2026-08-31.** Built once, from the start. Conditions: port TAPR's OpenHPSDR DDC gateware rather than author it, and verify the receive power budget against the field-endurance figure. Device selection still open — AD9445 vs AD9446/ADS5500, and the ECP5-25F may be undersized for a Hermes-derived port. Tripwire if the gateware proves too large: fall back to Path B (bought ADC module), never to the Tayloe |
| R10 | DSP receive chain — filtering, demod, AGC, NR, notch | CM5 software | Port of Phoenix's ~4,700-line chain; CMSIS-DSP NEON, FFTW3f | Strategy Ch. 4 Part 3; CLAUDE.md | GOAL (software port) |
| R11 | Multi-slice simultaneous reception — several independently-tunable, independently-demodulated receivers from one wideband capture (Flex/Apache-style) | Board 4 (Rev B) + CM5 software | Rev B's direct-sampling front end (feature R9) digitizes the wideband capture; slices are a DSP/software feature on top of it | `kestrel-worldclass-feature-roadmap.md` §3.1; `phoenix-extensibility-analysis.md` §2.7 | GOAL — **SELECTED 2026-08-31**; gated on Rev B hardware; needs a DSP state-ownership refactor (decision-audit item 26) |
| R12 | Adaptive-cancellation noise-reference antenna input — a second small "noise antenna" feeding an adaptive LMS canceller, subtracted from the main receive signal | Board 4/5 (second RX interface) + CM5 software | Reuses the already-reserved second-receiver interface (`SD_RX2`, feature R7); needs one more rear-panel RF input | `kestrel-worldclass-feature-roadmap.md` §3.4 | GOAL — **SELECTED 2026-08-31** |
| R13 | Contest-grade SO2V (single-op, two VFOs, one antenna), leveraging the wideband front end | Same as R11 | Same underlying capability as R11, framed for contest operating | `kestrel-worldclass-feature-roadmap.md` §3.13 | GOAL — **SELECTED 2026-08-31**; same gating as R11 |

## 2. RF transmit chain

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| T1 | 100 W PEP output, 160 m–6 m from 13.8 V | Board 1 | RD70HVF1C ×2 push-pull class AB (+2 spares); 1:1 input balun, 4:1 output transformer, 3.3 Ω load | `board1-pa-design.md` §2–4; decision-audit item 21 | SPECIFIED (no schematic) |
| T2 | 6 m at full power, in spec | Board 1 | Closed by RD70HVF1C (characterized to 520 MHz) | `board1-pa-design.md` §7 | SPECIFIED |
| T3 | PA bias as a digital value, not a trimmer — per-side, temp-compensated | Board 1 + RP2350 | Bias DAC channel owned by RP2350; flange temp sensor | `board1-pa-design.md` §5; Board Book Ch. 1 | GOAL — no part named, no signal drawn |
| T4 | Six-band LPF bank, harmonics stripped per band | Board 2 | K9HZ LPF board: HF41F-12-ZS ×24, T68/106/94-2/17 toroids, 500 V C0G caps, 2× CONSMA001-G | Board Book Ch. 2; BOM workbook | DESIGNED (bought; 100 W rating unverified — question to Bill) |
| T5 | Forward/reflected power + SWR measurement | Board 2 | Directional coupler → AD7991YRJZ 4-ch I²C ADC + REF3440IDBVR, or AD8307 log detector; MCP23017-E/SO, ULN2803A ×3, 74HC237, CD74HC4514M96, MASWSS0179 ×5 | Board Book Ch. 2; BOM workbook (options are mutually exclusive) | DESIGNED (bought) |
| T6 | T/R switching — hybrid: relays for band/antenna, PIN diodes for element-rate RX switching | Board 2 | PIN stack + locally generated reverse-bias supply (Q7 closed 2026-08-27). Bought: HF41-F12-ZS ×2, BS170, 2× SMA | Strategy Ch. 4, Ch. 9 §3 + Q7 | GOAL — Kestrel addition, no parts named |
| T7 | Full QSK (silent, PIN-diode) + semi break-in, operator-selectable | Boards 2 + RP2350 | RP2350 core 1 mute/unmute at element rate | Strategy Ch. 4; build log 2026-08-19 (e)/(f) | GOAL |
| T8 | T/R sequencer — amp key → T/R relay + settle → PA bias → RF; reverse on release | RP2350 core 1 | RP2350B GPIO outputs (item 4, decided 2026-09-15) | Strategy Ch. 11 §2.1, Ch. 8 §9 | GOAL — no sequencer outputs drawn on board 5 |
| T9 | 38 µs worst-case key-down to RF, immune to Linux | RP2350 core 1 | Core 1 runs nothing else | Strategy Ch. 3, Ch. 8 §3, Ch. 11 | GOAL (firmware) |
| T10 | Three-step graceful thermal foldback 100 → 50 → 25 W; hard trip retained as backstop | RP2350 + Board 1 sensors | RP2350 owns temp telemetry + trip latch | `engineering-analyses.md` §1.5 | GOAL |
| T11 | Hardware trip latch — SWR / over-current / over-temperature, works CM5-absent, cleared only at the radio | RP2350 | — | Strategy Ch. 11 §2.3, Ch. 6 §3.2 | GOAL — no telemetry inputs drawn on board 5 |
| T12 | FT8-class continuous duty within the 0.25 °C/W sink budget | Board 1 + chassis heatsink + fan | Heatsink-mounted module, forced air | `engineering-analyses.md` §1; CLAUDE.md | SPECIFIED |
| T13 | Spurious emissions −43 dB HF / −60 dB 6 m | Board 2 LPFs, test-verified | — | `fcc-compliance-test-plan.md` T3/T4 | GOAL (verification) |
| T14 | Exciter — transmit I/Q back to RF, **now by direct up-conversion (DUC)** | Board 4 | **AD9744** (14-bit, 210 MSPS, ~$36 — order the `ACPZRL7` reel variant, which is in stock) driven by the same FPGA that does the DDC. ~~PCM1794 DAC + Tayloe QSE run backward~~ — **SUPERSEDED 2026-08-31** | decision-audit item 27; Hermes precedent | **COMMITTED.** Board 4 is a full DDC/DUC design, drawn once. Retires `TransmitIQCalSm` and `TransmitCarrierCalSm`. Requires the larger **ECP5 LFE5U-45F** (44K LUTs, TQFP-144) rather than the 25F |
| T15 | Per-band power / IQ calibration | CM5 software | Ports Phoenix `PowerCalSm` / `ReceiveIQCalSm` / `TransmitIQCalSm` | Strategy Ch. 4 Part 3, Ch. 12 | GOAL (software) |
| T16 | Amplifier keying, sequenced — RCA line first-asserted, last-released | Board 5 jack + RP2350 | Same Sky RCJ-014 RCA (J26); switching element = Q10, currently a bare 2N7002 marked "(see note)" | Strategy Ch. 8 §9, Ch. 11 §2.1; `board5-bom.csv` | DESIGNED-PARTIAL — see Gap G3 |
| T17 | Digital amplifier-control protocol — replaces the bare analog amp-key closure with a real bidirectional link (band data, fault status, power-level request), backward-compatible with a plain closure | Board 5 jack (J26) + RP2350 | A UART pair on the RP2350, alongside the existing switching FET kept for legacy-amp compatibility; directly extends closing Gap G3 | `kestrel-worldclass-feature-roadmap.md` §3.2; `phoenix-extensibility-analysis.md` §4.2 | GOAL — **SELECTED 2026-08-31** |
| T18 | Built-in low-power test-signal generator ("engineering mode") — CW/two-tone/swept signal from the exciter chain at controlled low power, for bring-up and self-check without external test gear | Board 4 (exciter) + RP2350 sequencing | Reuses the existing exciter and Si5351 synthesizer chain (T14, C1), sequenced through the existing low-power TUNE-cycle path (A4) | `kestrel-worldclass-feature-roadmap.md` §3.12 | GOAL — **SELECTED 2026-08-31** |
| T19 | **Transmit predistortion (PureSignal-class) — coupler-fed adaptive linearization of the PA** | **Board 2 annex** (Kestrel-drawn tap) → Board 4 (second RX front end) + CM5 software | **Tap placement decided 2026-09-06 — decision-audit item 28.** The tap is **Kestrel-owned copper on the board 2 annex** (the PIN-diode T/R network + local reverse-bias supply, Q7 2026-08-27), **not** a modification to K9HZ's coupler — that coupler rectifies its samples on-board, so no RF sample leaves it, and re-loading its secondary would disturb the calibration the SWR protection trip depends on. Tap sits at the antenna node **downstream of the LPFs**; the second RX digitizes the sample and the CM5 pre-corrects the exciter I/Q before it reaches the AD9744 (T14). **Parts:** −40 dB-class tap (directional preferred) + **fixed pad and limiter** so no single failure can exceed board 4's absolute max + a board-4-local RF input mux. Exact attenuation deferred to the board 4 detail pass | `rev-b-front-end-review.md` §5 — *"one idea worth stealing regardless"*, independently measured at ">30 dB IMD improvement, over 40 dB on 80/40/30 m"; decision-audit item 28 | GOAL — **ADDED 2026-09-06.** Contract written: **work order B1a**. Because the tap is Kestrel's own copper, this **no longer gates on the K9HZ boards arriving**; inspecting their coupler is now an optional optimization, not a blocker. Transmit-only duty means it time-shares `SD_RX2` with R7/R12 at no Interface A cost → **B3** |

## 3. Antenna system and tuning

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| A1 | Internal ATU — relay-switched L-network, binary-weighted L/C banks, 3:1 guaranteed at 100 W, 160 m–6 m | Board 9 | N7DDC ATU-100 lineage; 100 W-rated hand-solderable relays, wound toroids, bypass relay | Strategy Ch. 4; Board Book Ch. 9; decision-audit item 24 | GOAL — no parts named; detail pass paused pending K9HZ's in-progress ATU |
| A2 | Per-frequency tuner memories, recalled by VFO | CM5 software | — | Strategy Ch. 4 | GOAL |
| A3 | RP2350-gated relay actuation — relays never switch above a power threshold the RP2350 enforces | RP2350 + Board 9 | `+13V8_RELAY` fused unregulated branch on board 8 (F2, 2 A) | Strategy Ch. 4, Ch. 9 §3 | Rail DESIGNED on board 8; gating signal + output connector not drawn — see Gap G7 |
| A4 | Persistent "External Tuner" mode — holds bypass, locks out board 9, survives band changes/power cycles; TUNE key fires the low-power test carrier | Firmware | No new hardware — single rear jack + existing bypass relay | Strategy Ch. 4 (2026-08-29); Board Book Ch. 9 | GOAL (firmware only) |
| A5 | TUNE key — one of board 7's eighteen keys | Board 7 | Mapping decision only | Strategy Ch. 4 | GOAL |
| A6 | Transverter IF port (reserved) — 2 m / 70 cm via a bought transverter at 28 MHz IF, keyed through the amp-key jack | Rear panel; board 4 detail | Reserved bulkhead SMA; transverter bought separately | Strategy Ch. 8, Ch. 7 §4, Q14 | GOAL — reserved hole only |
| A7 | Single rear antenna connector (SO-239/N), bulkhead bonded 360° | Chassis | — | Strategy Ch. 7 §4 | SPECIFIED |
| A8 | Built-in swept antenna/SWR analyzer ("poor man's VNA") — a full swept return-loss plot, not just a single-frequency SWR reading, shown on the display | Board 2 (coupler) + CM5 software | Reuses board 2's existing directional coupler (feature T5) and the existing low-power TUNE-cycle sequencing (A4) | `kestrel-worldclass-feature-roadmap.md` §3.3 | GOAL — **SELECTED 2026-08-31** |

## 4. Timing, frequency reference and clocking

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| C1 | Dual Si5351A synthesizers on a 0.5 ppm TCXO — independent RX/TX local oscillators | Board 4 | 2× Si5351A + 0.5 ppm TCXO; converter MCLK (49.152 MHz) from the same TCXO domain | Strategy Ch. 6 §2.3; decision-audit item 10 | SPECIFIED (class-level) |
| C2 | Board 4 masters BCLK/FSYNC across the barrier; RP2350 PIO slaves | Boards 4 → 5 | One shared 12.288 MHz BCLK serves both 192 kHz (×64) and 48 kHz (×256) domains | Strategy Ch. 6 §2.3; `isolation-barrier-review.md` §4 | SPECIFIED |
| C3 | GPS receiver — FT8-grade time off-grid, automatic grid square and position | Board 5 | SparkFun NEO-M9N breakout (bought $70.95) on 1×6 socket J55; own SAW filter/LNA/bias; Bingfu active antenna + Ahoaepy U.FL→SMA pigtails | Strategy Ch. 8 §9; `board5-bom.csv`; `kestrel-new-parts.md` | DESIGNED (sheet B5-06) |
| C4 | GPS PPS + NMEA to the CM5 (soft real time, not the RP2350) | Board 5 → IO Board | `GPS_TX`/`GPS_RX`/`GPS_PPS` on 40-pin header GPIO5/GPIO4/GPIO18 (pins 29/7/12) | `board5-interconnect-design.md` §1 | DESIGNED |
| C5 | Battery-backed RTC — carries FT8-grade time through a cold start, no satellites, no cable | Board 5 | DS3231M (U8, SOIC-16W) on I2C1 + CR2032 in a Keystone-class mechanical holder (BT1); no trickle charge; CM5's own RTC rejected (plain crystal); CM5 VBAT left unconnected | Strategy Ch. 8 Q13 | DESIGNED |
| C6 | Three-tier time story: NTP over Ethernet → GPS → RTC, automatic | Software | IEEE 1588 hardware timestamping available on the CM5's PHY | Strategy Ch. 8 §2, §9, Ch. 13 | GOAL |
| C7 | GPS as an EMC aggressor as well as victim — own shield can, 1575.42 MHz bandpass at entry, mandatory V1 birdie-survey row | Board 5 + chassis | Bandpass filter not selected | Strategy Ch. 8 §9 + Q11, Ch. 7 §4 | GOAL |
| C8 | Placed-birdie clock plan — every oscillator scanned against every amateur band; spread spectrum off, always | All boards | 6× TPS54560B at 840 kHz (resistor-set); SN6505B at its fixed 420 kHz (9th harmonic in 80 m, accepted). Rejected: Murata OKR-T/10-W12-C (3rd harmonic lands in 160 m) | Strategy Ch. 7 §5 + E3; `clock_plan.py` | DESIGNED (board 8's remaining rails still need the scan) |
| C9 | GPS-disciplined frequency reference | — | Explicitly out of Rev A scope — needs an OCXO and control loop | Strategy Ch. 8 §9 | Out of scope for Rev A |

## 5. Compute, determinism and interconnect

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| P1 | CM5 application processor, 16 GB RAM / 64 GB eMMC / no wireless | Official Raspberry Pi CM5 IO Board (off Kestrel boards since 2026-08-29) | CM5016064; PiShop bundle 5450-SC1578 ($416.75); single +5 V/5 A in; USB 2.0 OTG + 2× USB 3.0; PCIe Gen 2 ×1; GbE PHY with IEEE 1588; 2× HDMI 2.0 + 2× 4-lane DSI/CSI | Strategy Ch. 8 §2; decision-audit item 25 (reversed); `cm5-carrier-architecture-review.md` | DESIGNED (bought) |
| P2 | RP2350 real-time coprocessor as a **bare RP2350B, fab-placed** — ~~as a Pico 2 module~~ (changed 2026-09-15) | Board 5 | **RP2350B** (QFN-80, 48 GPIO) or **RP2354B** (same, with 2 MB stacked flash) — B2 sub-choice; board 5 now supplies flash, crystal, core-supply parts, USB boot, and debug; E9 erratum design-in: external pull-downs only | Strategy Ch. 8 §3; decision-audit items 3, 4 | **DECIDED** (part variant and support circuit at B2; Q5 moot) |
| P3 | Interface B — SPI sample link, 62.5 MHz, full-duplex, 2048-sample blocks, CRC32, DRDY pacing, drop-don't-stall | Board 5 ↔ IO Board | `SPI_MOSI/MISO/SCLK/CE0/DRDY` — Pico GP16/19/18/17/20 ↔ CM5 GPIO10/9/11/8/25 (header pins 19/21/23/24/22) | Strategy Ch. 6 §3.1; `board5-interconnect-design.md` §1 | DESIGNED |
| P4 | Interface B — UART control/telemetry, 921,600 baud 8N1, CRC16 frames | Board 5 ↔ IO Board | `UART_RP_TX/RX` — Pico GP0/GP1 ↔ CM5 GPIO14/15 (pins 8/10) | Strategy Ch. 6 §3.2 | DESIGNED |
| P5 | Interface A — the isolation barrier, 22-pin 0.5 mm shielded FFC, G-S-G interleave, 10 logic channels + reserved SD_RX2 + isolated rail; no analog and no shared ground ever crosses | Boards 4 ↔ 5 | Hirose FH12-22S-0.5SH ZIF socket (J54) on board 5; isolators (ADuM/Si86xx-class, ~$10–14) live on board 4 | Strategy Ch. 6 §2 (Q1 closed); `isolation-barrier-review.md` §4; decision-audit item 11 | Connector drawn only — see Gap G1 |
| P6 | Isolated 3V3 field-side rail for board 4's isolators | Board 5 | SN6505BDBVR transformer driver + Würth 750313638 transformer + MCP1804T-3302I/OT LDO → `+3V3_ISO`/`GND_ISO` on J54 | Strategy Ch. 8 §7; `isolation-barrier-review.md` §5 | DESIGNED |
| P7 | Controlled RF stitch across the barrier — Y-class caps / overlapping-plane capacitance for DC isolation without an RF slot | Board 4/5 boundary | Not drawn | `isolation-barrier-review.md` §5 | GOAL |
| P8 | PIO allocation: PIO 0 = four I²S/TDM streams, PIO 1 = CM5 SPI-slave link, PIO 2 held in reserve | RP2350 | — | Strategy Ch. 8 §3, Ch. 11 §1.1 | GOAL (firmware) |
| P9 | Link-loss fail-safe — no SPI transaction for ~32 ms → complete T/R sequence to receive and stay there; RP2350 reset boots to receive, bias off, trips armed | RP2350 | — | Strategy Ch. 6 §3.4, Ch. 11 §4 | GOAL |
| P10 | Board 5 → IO Board physical interconnect — three shielded links | Board 5 | J56 24-pin `Conn_02x12` (JST PHD S24B-PHDSS) → IO Board J8 40-pin GPIO, cable 3M HF365/40SF; J57 4-pin → IO Board J2 boot/power, cable Belden 9534; J58 Hirose FH12-22S → IO Board J5 "CAM/DISP 0", shielded FFC | `board5-interconnect-design.md` §1, §3, §6 | DESIGNED (placed, DRC-clean; copper unrouted) |
| P11 | Standing rule: shielded cable on every link, not just DSI | All interconnects | Real parts named for every link | `board5-interconnect-design.md` §6 | DESIGNED (rule) |
| P12 | USB-PD source circuit — IO Board's J11 needs 5 V @ 5 A over PD; the 40-pin header's +5 V pins can't carry it | Board 5 | TI TPS25751D (38-pin QFN) + Microchip 24LC512 EEPROM + 15 caps + 3 resistors. `ADCIN1`→LDO_3V3, `ADCIN2`→GND (SafeMode + I²C Address Index #1). `VBUS_IN`/`PPHV` fed from `+13V8_DIG`. Supersedes TPS25740B (found NRND) | `board5-interconnect-design.md` §7; build log 2026-08-30 (g)/(h)/(i) | DESIGNED (sheet `10_usb_pd_source`, placed; I²C bus unrouted) |
| P13 | Board 5 hosts panel-facing USB jacks re-presenting the IO Board's own ports | Board 5 | J61 8-pin JST-PH → IO Board J11, cable Belden 9538; J62 panel gadget jack (CC pulled down 5.1k = device/UFP); J59 4-pin → IO Board J12 port 0, cable Belden 9534; J60 panel host jack (CC pulled up 56k = host/DFP) | Build log 2026-08-30 (c); `board5-interconnect-design.md` §6 | DESIGNED |
| P14 | Board 5 board size | Board 5 | Grown to 120.1 × 130.1 mm (2026-08-30) after the merged J61 wouldn't fit | Build log 2026-08-30 (e) | DESIGNED |
| P15 | A/B tryboot field updates — the radio must be unbrickable | CM5 software / partition layout | A/B root filesystems with fallback; config/calibration on a separate journaled partition; RP2350 dual-bank flash with checksum-before-switch; eMMC-flash-jig (CM5 IO Board) as recovery floor | `engineering-analyses.md` §5; decision-audit item 23 | GOAL (day-one) |
| P16 | Pre-fab verification gate — `verify_board.py <board>` must print ALL CLEAR before any fab order | Boards 5, 8 | KiCad 10 python | `pre-fab-verification.md` | DESIGNED (board 8 = ALL CLEAR 2026-08-29; board 5 is not) |
| P17 | Signed, authenticated firmware updates for both the CM5 and the RP2350 | CM5 + RP2350 build pipeline | Extends the already-planned A/B tryboot recovery (P15) with a cryptographic integrity guarantee tryboot alone doesn't provide | `kestrel-worldclass-feature-roadmap.md` §3.11 | GOAL — **SELECTED 2026-08-31** |

## 6. Digital modes and software

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| D1 | Route 1 — self-hosted digital modes: WSJT-X, fldigi, JS8Call run on the CM5, no external computer | CM5 | Virtual audio devices + local socket | Strategy Ch. 8; build log 2026-08-18 (f) | GOAL |
| D2 | Route 2 — USB Audio Class 2 sound-card gadget alongside CDC-ACM serial on the same USB-C; the only route to Windows-only closed software (VARA HF) | Board 5 / IO Board USB-C OTG | Configuration only, no new hole/part | Strategy Ch. 8 §9; build log 2026-08-18 (b)/(f) | GOAL |
| D3 | Route 3 — rear DATA jack, 6-pin mini-DIN, fixed-level audio, PTT in, squelch out | Board 5 (jack) + Board 4 (codec) | Same Sky MD-60SM shielded mini-DIN-6 (J25): TX audio / GND / PTT / RX 9600 / RX 1200 / squelch | Strategy Ch. 8 §9 + Q12 (still open — may be dropped) | DESIGNED-PARTIAL — see Gap G4 |
| D4 | FreeDV RADE as a native mode — ML+DSP digital voice at −2 dB SNR in ~1.5 kHz | CM5 | Open-source `rade_c` library. Licensing verified 2026-08-28: RADE is 2-clause BSD, FreeDV/Codec 2 are LGPL 2.1 — Part 97 published-spec requirement met. Zero hardware impact | Features doc §1, §5 | GOAL (committed backlog) |
| D5 | KISS-TCP in the network API — native HF packet/APRS; APRS-Command connects over one TCP socket | CM5 | Direwolf-class software TNC | Strategy Ch. 4; build log 2026-08-19 (b) | GOAL |
| D6 | PACTOR 3/4 Winlink via owned SCS P4dragon DR-7800 modems | Board 5 jacks | Hardware already owned; zero schematic impact | Features doc §5; Strategy Ch. 8 Q12 | GOAL |
| D7 | Software growth roadmap: JS8Call, fldigi, WSPR both directions, QSSTV, Winlink (Pat + ARDOP), FreeDATA, HF APRS — none changes a schematic | CM5 | — | Features doc §5 | GOAL |
| D8 | VARA, in three honest tiers: (a) tethered PC — supported; (b) self-hosted Wine+Box64 — experimental; (c) native — never (closed source) | — | — | Features doc §5 | (c) excluded |
| D9 | Duty-cycle derate policy for FT8-class modes — firmware enforces it, no operator-facing table | RP2350 | — | `engineering-analyses.md` §1.5 | GOAL |
| D10 | Voice keyer + CW memory keyer — contest message memories from board 7 keys and CAT | CM5 | — | Strategy Ch. 4 backlog | GOAL |
| D11 | RX/TX audio + I/Q recording to NVMe | CM5 + M.2 | ~5.5 GB/hr at 192 kHz | Strategy Ch. 4, Ch. 8 §9 | GOAL |
| D12 | Waterfall persistence and recall | CM5 GPU | — | Strategy Ch. 4 backlog | GOAL |
| D13 | Spectral-subtraction NR, CW decoder, neural NR, ML-assisted CW decode | CM5 | CM5 headroom reserved (~90% block budget idle) | Features doc §1, §5 | GOAL (planned, not committed) |
| D14 | Remote operation in a browser, Reverse Beacon/PSK Reporter feeding, on-radio logging + DX cluster + POTA/SOTA spots | CM5 + Ethernet | — | Features doc §5 | GOAL |
| D15 | State machines generated, not hand-written — Phoenix's `.drawio` + StateSmith C ports verbatim | CM5 | StateSmith (MIT) | Strategy Ch. 4 Part 3, Ch. 12 | GOAL |
| D16 | 657 GoogleTest cases + 8 golden I/Q vector sets port with the code | CM5 | — | CLAUDE.md; Strategy Ch. 4 | GOAL |
| D17 | Multi-tone simultaneous auto-notch — suppress several interfering carriers at once, not just one | CM5 software | Extends the existing planned auto-notch (feature D13) | `kestrel-worldclass-feature-roadmap.md` §3.8; `phoenix-extensibility-analysis.md` §4.2 | GOAL — **SELECTED 2026-08-31** |
| D18 | Self-learned band-opening predictor — learns from the radio's own recorded receive history at its own location to notice propagation patterns and surface a notification | CM5 software | Built from the already-planned recording (D11/D12) and the time-machine buffer (R8); no new hardware | `kestrel-worldclass-feature-roadmap.md` §3.9 | GOAL — **SELECTED 2026-08-31** |

## 7. CAT control and connectivity

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| N1 | Kenwood TS-480 CAT emulation over USB and network | CM5 software | Phoenix's CAT layer, 862 lines + 133 tests, near-verbatim port | Strategy Ch. 4; decision-audit item 14 | GOAL (software port) |
| N2 | USB-C CAT gadget port — 2–3 independent CDC-ACM ports + UAC2 sound card as one composite gadget | Board 5 J62 → IO Board J11 → CM5 OTG | GCT USB4105-xx-A receptacle; J62 CC pulled down 5.1k | Strategy Ch. 8 §9; build log 2026-08-19 (j), 2026-08-30 (c) | DESIGNED (hardware); GOAL (software) |
| N3 | USB-C host port — keyboard, flash drive, accessories; cannot be a second gadget port (one device controller) | Board 5 J60 → IO Board J12 (USB2 speed only) | AP2553W6 load switch (U5), R41 = 13.0 kΩ (ILIM ~1.6 A) linear load switch | Strategy Ch. 8 §9, Q9; build log 2026-08-19 (j), 2026-08-30 (c) | DESIGNED |
| N4 | Gigabit Ethernet — deliberately no Wi-Fi | IO Board (post-pivot); board 5's own design had A70-112-331N126 magjack + SRV05-4 ×2 + Bob Smith termination | Same magjack part number is on the IO Board | Strategy Ch. 8 §9, Q8; `cm5-carrier-architecture-review.md` §6a | DESIGNED — now redundant on board 5, see Gap G8 |
| N5 | Kestrel-native network API — TCP + JSON control channel, separate binary streaming channel for spectrum/I-Q/audio, framed with sequence+CRC, drop-don't-stall | CM5 | Precedents: FlexRadio SmartSDR, openHPSDR; field naming aligned to IcomRigControl's `WebRemoteServer` schema | Strategy Ch. 4; build log 2026-08-18 (c), 2026-08-19 (j)/(r) | GOAL (contract to be written) |
| N6 | Multi-client operation as a first-class capability | CM5 | — | Build log 2026-08-19 (j) | GOAL |
| N7 | Amplifier/tuner band data rides CAT, deliberately not the key jack — no BCD band lines | — | Explicit decision | Strategy Ch. 8 §9 | Decided against — see Part III |
| N8 | M.2/NVMe socket for bulk I/Q recording, ships empty | Post-pivot: IO Board's own populated Socket M. Board 5's own: J24 + AP2553W6 (U14), R43 = 10.5 kΩ (ILIM ~2.0 A) | Drive guidance: 1 TB in 2242 or 2230, single-sided, DRAM-less, never the performance tier | Strategy Ch. 8 §9 + Q7; `cm5-carrier-architecture-review.md` §6a | DESIGNED — now redundant on board 5; also see Gap G9 |
| N9 | Secure-by-design remote operation — TLS-encrypted, authenticated network control instead of plaintext CAT-over-network | CM5 software | Hardens the already-planned network API (N5) and multi-client capability (N6) at implementation time | `kestrel-worldclass-feature-roadmap.md` §3.6 | GOAL — **SELECTED 2026-08-31** |

## 8. User interface and display

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| U1 | 7″ 1280 × 800 IPS DSI panel with capacitive touch — the largest panel that keeps it a field radio | Board 6 | Waveshare-class 1280 × 800 primary; official Raspberry Pi 7″ Touch Display 2 ($60, 1280×720) is the named fallback. 10.1″ Touch Display 2 rejected by the numbers (247×161.8 mm) | Strategy Ch. 13; build log 2026-08-26 (e)/(f); decision-audit item 15 | GOAL — class decided, no part number |
| U2 | HDMI console mode — rear jack; UI re-lays itself out for a monitor; both displays simultaneous | Post-pivot: IO Board. Board 5's own: J23 HDMI type A (EDAC 690-019-298-412) + SRV05-4 (U22) + 500 mA polyfuse (F50) | One connector, one ESD/filter network, one Qt layout variant | Strategy Ch. 13, Ch. 8 §10 | DESIGNED — now redundant on board 5, see Gap G8 |
| U3 | Board 6 stays trivial — DSI ribbon pass-through, pair-length matching, backlight boost, touch I²C, mounting. HDMI removed 2026-08-26 | Board 6 | Panel's own boost converter, entered in the clock plan | Strategy Ch. 13; Board Book Ch. 6 | GOAL — board 6 entirely undesigned |
| U4 | Backlight PWM dimming from the RP2350 — works before Linux is up, and during a CM5 crash | Board 6 + RP2350 | `DISP_BL_EN` ratified to CM5 GPIO16 (pin 36) post-pivot | Strategy Ch. 13; `board5-interconnect-design.md` §1 | Contradiction — see Gap G10 |
| U5 | Touch controller I²C to the RP2350, not the CM5 — one debounce/ordering authority | Board 6 + RP2350 | `DISP_TOUCH_INT` ratified to CM5 GPIO26 (pin 37); `DISP_SCL`/`DISP_SDA` ride the D-PHY connector's SCL0/SDA0 | Strategy Ch. 13; `board5-interconnect-design.md` §1, §3 | Contradiction — same as Gap G10 |
| U6 | Readability policy — arcminute floors: ≥16′ fine labels, ≥20′ body, ≥30′ primary data, ≥60′ frequency readout | CM5 Qt/QML | 7″ 1280×800 = 0.118 mm/px, 8.5 px/mm | Strategy Ch. 13 | GOAL |
| U7 | Font scale as a first-class setting (100/125/150%), persisted, layout reflows | CM5 | QML layout items, tabular-nums on changing digits | Strategy Ch. 13 | GOAL |
| U8 | Dark theme default + high-contrast light theme, WCAG AAA; color never the only channel; protanopia-safe check before Rev A | CM5 | — | Strategy Ch. 13 | GOAL |
| U9 | Home screen — frequency readout, spectrum+waterfall (target 30 fps), S-meter, mode/filter, TX status, status pane, soft-key strip aligned to the 18 keys | CM5 | GPU composites; DSP never touches a pixel | Strategy Ch. 13 | GOAL |
| U10 | The appliance rule — never look like Linux; escape hatch is a real shell on the HDMI console | CM5 | — | Strategy Ch. 13; build log 2026-08-19 (l) | GOAL (policy) |
| U11 | Storage UI = six menu items: Status, Prepare drive, When full policy, Export, Delete, Safe eject | CM5 | Journaled filesystem; recordings leave only by export | Strategy Ch. 13 | GOAL |
| U12 | Battery telemetry page — live volts, amps, session watt-hours | CM5 UI ← board 8 sensors | INA180A1 + Ohmite LVK25R002FER 2 mΩ 2 W shunt → ATtiny1626 12-bit differential ADC (gain 20 V/V) | Strategy Ch. 4 backlog, Ch. 9 §1; `board8-bom.csv`; sheet B8-05 | DESIGNED (hardware) / GOAL (UI) |
| U13 | The display reads state and never mutates it | CM5 | Phoenix property preserved | CLAUDE.md; Strategy Ch. 12 §5 | GOAL |
| U14 | Voice-activated hands-free control — local, wake-word-triggered voice commands ("set 20 meters," "log this contact"), no cloud dependency | CM5 software (+ a hardware mute switch/LED) | Local speech recognition using CM5 GPU/compute headroom; the mute control rides board 7's existing MCP23017 key-scan matrix, no new dedicated pin | `kestrel-worldclass-feature-roadmap.md` §3.10 | GOAL — **SELECTED 2026-08-31** |

## 9. Front panel and physical controls

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| F1 | Eighteen keys, one is TUNE | Board 7 | NKK LB15CKW01 panel-mount, DigiKey 1046410, 22 mm round SPDT momentary — $19.23 × 18 = $346.14 | Strategy Ch. 10 §1; purchasing guide §5 | DESIGNED (chosen, not ordered) |
| F2 | Switch decoupling — K9HZ's on-board key footprints deliberately unpopulated; keys wire back by harness | Board 7 | Bill's MCP23017-E/SO ×2 wiring + ported Phoenix button-scan firmware unchanged | Strategy Ch. 10 §1; Board Book Ch. 7 | DESIGNED (decision) |
| F3 | Four encoders with illuminated RGB rings | Board 7 | DuPPa RGB Encoder (€4.00) + I2CEncoder V2.1 (€5.50) + RGB LED Ring v1.1 (€14.90, 48 LEDs) — €97.60 for four, direct from duppa.net. Replaces K9HZ's dual-encoder boards | Strategy Ch. 10 §1; build log 2026-08-20 (d) | DESIGNED (chosen) |
| F4 | 192 individually addressable RGB LEDs (4 rings × 48) | Board 7, powered from board 8 `+5V_PANEL` | Brightness cap is a design parameter, not a preference | Strategy Ch. 9 §3 | Rail SPECIFIED; no output connector — see Gap G7 |
| F5 | The RP2350 owns the front-panel bus, not the CM5 — deterministic debounce/event ordering | Board 5 (RP2350) + Board 7 | Board 5 J53, JST-XH B3B 3-pin (`FP_SDA`=GP4, `FP_SCL`=GP5, GND), 2.2 kΩ pull-ups | Strategy Ch. 10 §2–3; `board5-bom.csv` | DESIGNED-PARTIAL — see Gap G6 |
| F6 | Power button works when everything else is off or crashed | Board 7 → Board 8 | JST-XH B2B-XH-A (SW1) into the always-on ATtiny1626 supervisor; 100 kΩ pull-up + 100n debounce | Strategy Ch. 9 §4–5; `board8-bom.csv`; sheet B8-04 | DESIGNED |
| F7 | CW key/paddle jack — straight key, iambic A, iambic B; series ferrite + RC + TVS per contact at the jack, before the RP2350 | Rear panel → RP2350 | — | Strategy Ch. 7 §4; Ch. 11 §2.2; Features doc §1 | GOAL — no board owns it; see Gap G2 |
| F8 | Sidetone | RP2350 or CM5 audio path | Undecided: PWM-filtered analog out from the RP2350, or routed via the CM5 | Strategy Ch. 11 Q3 | GOAL — see Gap G13 |
| F9 | Mic jack (front), headphone jack (front), internal speaker | Board 4 (codec + amp), front panel | Nuvoton NAU88C22YG codec (mic + speaker/headphone + DATA jack pair from one chip). Class-AB speaker amp, LM4871-class — class-D explicitly excluded | `isolation-barrier-review.md` §6; Strategy Ch. 4 | SPECIFIED (board 4 has no schematic) |
| F10 | Front Panel Express machined + engraved control legends | Chassis | FPE Housing Profile 1/2; GG WS 0111 corner brackets ($13.78/4) | Strategy Ch. 7 E1; decision-audit item 20 | GOAL (quote gated on board depths) |
| F11 | Backlight dimming on an encoder long-press, reachable without menus | Board 7 + Board 6 | — | Strategy Ch. 13 readability rule 5 | GOAL |

## 10. Power, protection and field operation

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| W1 | 13.8 V in at up to 23 A | Board 8 | J10 M4 bolt-through ring-lug terminal (15 mm pitch); 30 A ATO blade fuse + holder (F1) | Strategy Ch. 9 §1; `board8-bom.csv`; sheet B8-01 | DESIGNED |
| W2 | The 23 A PA feed runs alone — star topology, never shares a via/plane/connector | Board 8 | J2 M4 bolt terminal to board 1; NT2 net-tie = the PA star point; 4 layers, 2 oz copper | Strategy Ch. 9 §2; build log 2026-08-28 (f), 2026-08-29 (e) | DESIGNED + ROUTED |
| W3 | One deliberate analog–digital ground tie, single point, on board 8 | Board 8 | NT1 net-tie (GND/GNDA), sheet B8-02 | Strategy Ch. 9 §2 | DESIGNED |
| W4 | Reverse-polarity protection at 23 A (MOSFET, not a diode) | Board 8 | LM5050MK-1/NOPB ideal-diode controller + IRLB3034PBF (40 V, 1.4 mΩ, TO-220) | Strategy Ch. 9 Q5 | DESIGNED |
| W5 | Over-voltage protection | Board 8 | SCR crowbar 2N6504 (TO-220) tripped ≈16 V by a BZX85C15 zener, blows the 30 A fuse; plus 5KP15A TVS (D10) and BZX85C12 (D12) | Strategy Ch. 9 Q4 | DESIGNED |
| W6 | Soft-start, and the same mechanism in reverse on shutdown | Board 8 | IRF4905 P-FET (Q10, TO-220) gated via 2N7002 (Q11) from the supervisor's `SOFTSTART_EN` | Strategy Ch. 9 §4 | DESIGNED |
| W7 | Always-on supervisor MCU — the power authority (RP2350 is the transmit authority; CM5 is advisory to both) | Board 8 | Microchip ATtiny1626-SU (SOIC-20, ~$1.17) on an MCP1804T-3302I/OT standby LDO (28 V-tolerant, 50 µA Iq); whole-supervisor standby ≈51 µA ≈1.2 mAh/day; UPDI header J1 | Strategy Ch. 9 §4 + Q6; `power-part-selection.md` §5 | DESIGNED |
| W8 | Shutdown handshake — button → supervisor asks CM5 to halt → CM5 confirms → supervisor cuts rails in order, with a mandatory timeout | Boards 8 ↔ 5 | `CM5_HALT_REQ`/`CM5_HALTED_n`/`RP2350_NOTIFY` over Molex Mini-Fit Jr 5566-08A 2×4 (J11↔J50); halt pair continues to 40-pin header GPIO7/GPIO6 | Strategy Ch. 9 §5; `board5-interconnect-design.md` §1 | DESIGNED |
| W9 | Digital rail to board 5 — protected, supervisor-gated 13.8 V (the intermediate 8–9 V buck was deleted) | Board 8 → Board 5 | `+13V8_DIG` at ~2–3 A over J11/J50 | Strategy Ch. 9 §3 + Q1; `power-part-selection.md` | DESIGNED |
| W10 | Board 5 point-of-load conversion beside the CM5 (direct 5 V delivery fails the harness arithmetic) | Board 5 | 3× TPS54560BDDA (HSOIC-8, exposed pad): rail A `+5V_CM5`, rail B `+5V_PERIPH`, rail C `+3V3`, all at 840 kHz. 3.3 µH Bourns SRP1038CC-3R3M ×3, B560C catch Schottkys | Strategy Ch. 8 §7; `power-part-selection.md`; `board5-bom.csv` | DESIGNED |
| W11 | Board 8's other rails | Board 8 | 3× TPS54560BDDA (U6/U7/U8) → `+9V_ANA`, `+5V_DISP`, `+5V_PANEL`; plus `+13V8_RELAY` fused (F2, 2 A) unregulated branch for board 9 | Strategy Ch. 9 §3; sheet B8-03; `board8-bom.csv` | DESIGNED-PARTIAL — see Gaps G7, G12 |
| W12 | LDO post-regulation on every analog rail | Board 8 (or downstream) | Named as a requirement; the `+9V_ANA` switcher is drawn, LDOs are not | Strategy Ch. 9 §1, §3 | GAP — see G12 |
| W13 | Fan power and control, owned by the supervisor | Board 8 | 4-wire PWM fan (Intel pinout) at 25 kHz + tach, Molex KK-254 AE-6410-04A (J12); 12 V from an L7812 off the switched branch | Strategy Ch. 9 §6 + E4 | DESIGNED (fan size still open) |
| W14 | Power envelope: full performance 11.5–15.0 V; reduced 10.5–11.5 V; survive 0–18 V continuous and 40 V transient (load dump) | Board 8 | Requires the OV path to absorb/crowbar a 40 V / 400 ms class event | `engineering-analyses.md` §4.1–4.2 | SPECIFIED |
| W15 | Brownout handshake — signal the CM5 at 11.0 V falling, execute shutdown at 10.5 V; RP2350/protection ride through anything above 6 V | Board 8 | Reuses the shutdown path with a comparator trigger; `VBAT_SENSE` divider (100k/17.8k) into the ATtiny ADC | `engineering-analyses.md` §4.3 | Sense hardware DESIGNED; thresholds/holdup are firmware + an uncomputed line item |
| W16 | Receive power budget ~13–20 W (~1.1–1.6 A) → ~13–18 h on a 20 Ah LiFePO4; FT8 at 50 W ≈ 3.5–4 h | Whole radio | — | `engineering-analyses.md` §4.4 | Computed, to be measured |
| W17 | RF exposure evaluation worksheet (FCC-required since 2021) | Documentation | OET Bulletin 65 method, pre-computed | `engineering-analyses.md` §6 | GOAL |
| W18 | Fault "black box" flight recorder — a persistent ring buffer of protection-relevant telemetry (SWR, PA temperature, current, bias, trip flags) that freezes and saves the instant a hardware trip fires | RP2350 firmware | Reads telemetry the RP2350 already owns as the protection authority (feature T11); no new sensing | `kestrel-worldclass-feature-roadmap.md` §3.7; `phoenix-extensibility-analysis.md` §4.2 | GOAL — **SELECTED 2026-08-31** |

## 11. EMC, enclosure and mechanical

| # | Feature | Board(s) | Real components | Source | Status |
|---|---|---|---|---|---|
| E1 | Four-zone architecture: A = RF (3,4) · D = digital island (5, with 6/7 satellites) · P = power compartment (1,2) · C = chassis | All | — | Strategy Ch. 7 §2 | SPECIFIED; boards 8/9 zone assignment still open |
| E2 | Board-level SMT shield can over the CM5 + Pico 2 + fast digital traces | Was board 5 | Stock catalog fence + snap-on lid; also the CM5's thermal path | Strategy Ch. 8 §8, Ch. 7 §2 | Invalidated by the pivot — see Gap G11 |
| E3 | Chassis penetration schedule — 17 rows, each with entry treatment | Chassis | Ferrites, RC networks, TVS, CM chokes, ESD arrays, bonded bulkheads, feedthrough caps | Strategy Ch. 7 §4 | SPECIFIED — the audit list for the rebuild |
| E4 | Cable choke plan — ferrite CM chokes at the radio end of every external cable | Chassis | Fair-Rite 2631803802 (FT240-31) ×10, 0443167251 ×5 + 0443164251 ×5 clip-ons; adhesive ferrite sheet — ordered $115.00 | Strategy Ch. 7 §4; `kestrel-new-parts.md` | DESIGNED + BOUGHT |
| E5 | Internal ribbon treatment — flat-cable ferrite cores at zone boundaries | Boards 5/6 | Fair-Rite/Laird/Würth/Kitagawa class | Strategy Ch. 7 §4 | GOAL |
| E6 | Every inter-board and board-to-panel connection is a keyed connector with a documented pinout — no bare soldered wire | All | Exact SKUs/lengths = open item E7 | Strategy Ch. 7 §4 | DESIGNED (rule) |
| E7 | Enclosure: Front Panel Express, ~345 × 230 mm, height unpinned (5–6″ accepted); three-tier stack (PA level, shield plate, digital deck) | Chassis | Alternates: Par-Metal, Modushop Galaxy GX285. Ruled out: SendCutSend/OSH Cut (no conductive finish), Hammond/Bud (too narrow), die-cast (tooling) | Strategy Ch. 7 §3 + E1 | GOAL (quote gated on board depths; boards before case) |
| E8 | Honeycomb waveguide-below-cutoff vent panel over the fan opening | Chassis | Bought catalog part, ~$15–30 | Strategy Ch. 7 §3 | GOAL |
| E9 | Display window — start with the panel's grounded metal backframe; escalate to gasket, then ITO/mesh only if needed | Chassis + board 6 | — | Strategy Ch. 7 §3 + E2 | GOAL |
| E10 | Board 5 mounts horizontally, standoff-mounted to the bottom panel | Board 5 | — | Strategy Ch. 8 §8 | DESIGNED (rule) |
| E11 | Board 5 / board 8 standoff stacking — board 8 fits entirely under board 5; ~20–25 mm standoffs estimated | Boards 5, 8 | ~~Pico 2 socket 8.5 mm~~ (no socket since item 4, 2026-09-15), Schurter 0031.8201 fuse holder 11.5 mm; TO-220 ~15–16 mm flagged as not freshly cited | Build log 2026-08-30 (f) | PARKED for the enclosure pass |
| E12 | Buildability contract — every board populates with an iron; hot air allowed, never required | All | — | Strategy Ch. 5; Board Book Ch. 10 | DESIGNED (rule) |
| E13 | Wound components are a first-class skill — boards 1, 2, 3, 9 | 1, 2, 3, 9 | T41 BPF Manual V1.10 winding tables | Board Book Ch. 10 | DESIGNED (method) |

## 12. Compliance and verification protocol

| # | Feature | Source | Status |
|---|---|---|---|
| V1 | Birdie survey (receive) — every band, digital island in every state, repeated after every enclosure/board change | Strategy Ch. 7 §7; `noise-analysis.md` §10 | GOAL |
| V2 | Near-field sniff of every seam, cable and connector | Strategy Ch. 7 §7 | GOAL |
| V3 | Transmit-ingress torture — 100 W into a dummy load and a real antenna, all bands, watching the interface-spec link statistics as a built-in EMC instrument | Strategy Ch. 7 §7 | GOAL |
| V4 | HDMI at 100 W with a monitor and 2 m cable | Strategy Ch. 7 §7 | GOAL |
| V5 | Conducted emissions on the DC lead, both directions | Strategy Ch. 7 §7; `engineering-analyses.md` §4.2 | GOAL |
| V6 | Transmit cleanliness — two-tone ledger | `engineering-analyses.md` §2 | GOAL |
| V7 | 1.8–54 MHz clock-spur sweep of the CM5 + IO Board — added by the pivot (a divided 100 MHz PCIe reference could land at 50/25 MHz) | `cm5-carrier-architecture-review.md` §7a | GOAL |
| V8 | FCC test plan: station verification, power output, spurious HF/6m, occupied bandwidth, CW keying envelope, two-tone IMD, frequency accuracy, digital-path cleanliness, RF exposure, Part 15 cross-check | `fcc-compliance-test-plan.md` §4 | GOAL |
| V9 | Bench kit cap: multimeter, basic scope, signal generator, near-field probes, tinySA-class analyzer — never a VNA, precision power meter, or calibration lab | CLAUDE.md; `kestrel-new-parts.md`; build log 2026-08-27 (g)/(h)/(i) | DESIGNED + BOUGHT ($567.95) |

## Part II — real gaps

These are features with a stated goal and design intent but **no component or connector behind them yet**. They are the direct input to the board 5 and board 8 rebuild — every open question in the top-down review traces back to one of these.

> **IMPORTANT:** **Gap G1 — Interface A is a connector with nothing behind it.** `BCLK`, `FSYNC`, `SD_RX`, `SD_TX`, `SD_RX2`, `RESET_n`, `SCL_ISO`, `SDA_ISO` exist only as pins on J54 in the old `04_interface_a.kicad_sch` — verified by the Connection Report (each net has exactly one member) and a per-signal grep across all ten board 5 sheets. The entire receive/transmit sample transport is undrawn. This is the single largest hole in board 5. Source: `connection-report.md`; direct grep of `board5-compute-carrier/*.kicad_sch`.

> **IMPORTANT:** **Gap G2 — no CW key/paddle jack exists on any board.** The penetration schedule requires one, with a specific treatment ("series ferrite bead + RC to ground + TVS on each contact, physically at the jack... the most timing-critical input in the radio"), and three key modes are specified. Grep for `KEY`/`PADDLE` across board 5 finds only `AMP_KEY`. Source: Strategy Ch. 7 §4, Ch. 11 §2.2.

| Gap | What's missing | Board(s) | Detail |
|---|---|---|---|
| G3 | The amplifier key jack has no driver | Board 5 | `RP_AMP_KEY` connects only to Q50's gate and R64 — no RP2350 pin sources it. The switching element is a bare 2N7002 marked "(see note)", while the requirement (Q10) is to survive legacy gear keying at up to 150 V / 100 mA, sometimes reversed polarity, with flyback clamp and TVS. *Strategy Ch. 8 §9 + Q10; `connection-report.md`.* |
| G4 | The DATA jack's signals go nowhere | Board 5 | `DATA_TX_AF`, `DATA_RX_1200`, `DATA_RX_9600`, `DATA_PTT`, `DATA_SQL` each terminate at J25 alone. Audio must reach board 4's NAU88C22 mux/AUXOUT across Interface A; PTT must reach the RP2350 — neither path is drawn. Q12 (whether to keep the jack at all) is still open. *Strategy Ch. 8 §9 + Q2/Q12.* |
| G5 | No T/R sequencing, PA bias, or protection telemetry exists anywhere in copper | Boards 1, 2, 5 | Grep for `TR_`, `RELAY`, `BIAS`, `SWR`, `TEMP`, `PTT` on board 5 finds nothing. The connector to boards 1/2 for the sequencer, bias DAC, and trip-latch telemetry does not exist, and boards 1/2 have no schematics to receive it. *Strategy Ch. 11 §2.1/§2.3; `board1-pa-design.md` §5.* |
| G6 | The front-panel harness is incomplete at both ends | Boards 5, 7 | Board 5's J53 is a 3-pin JST-XH carrying only `FP_SDA`/`FP_SCL`/GND. Board 7 needs, at minimum, an interrupt line (the DuPPa encoder's open-drain INT; the MCP23017s' INT outputs) and `+5V_PANEL` for 192 LEDs — which board 8 generates but has no connector for (Gap G7). *Strategy Ch. 10 §2 + Q1; Ch. 9 §3.* |
| G7 | Board 8 generates four rails with no output connectors | Board 8 | `+9V_ANA`, `+5V_DISP`, `+5V_PANEL`, `+13V8_RELAY` each terminate at their inductor/feedback network. No harness connector exists on board 8 to boards 3, 4, 6, 7, or 9 — J11 (to board 5) and J2 (to board 1) are the only outputs. `GNDA` likewise only touches the NT1 net-tie. *`connection-report.md`; `board8-bom.csv`.* |
| G8 | Board 5's rear-I/O sheet is stale and now redundant | Board 5 | `05_rear_io.kicad_sch` and `02_cm5_module.kicad_sch` still carry the full CM5-direct design: USB-C ×2, magjack, HDMI, M.2 socket, and the CM5's 204-pad footprint — all superseded by the IO Board pivot. Build-log Open Item 22 still lists this as open. *`cm5-carrier-architecture-review.md` §6, §6a.* |
| G9 | M.2 socket length is contradictory across three documents | Board 5 (moot post-pivot) | `board5-bom.csv` says 2280; `kestrel-new-parts.md` says "2230/2242/2260 only — the 2280 standoff was deleted"; `kestrel-remaining-purchases.md` still says 2280; Strategy Ch. 8 Q7 says 2280. Moot since the socket is now on the IO Board, but flagged so the number isn't carried forward by habit. |
| G10 | Backlight and touch ownership contradicts the ratified pin map | Boards 5, 6 | Strategy Ch. 13 and Board Book Ch. 6 both say backlight PWM and touch I²C go to the RP2350 ("so brightness works before Linux is up and during a CM5 crash"; "one debounce/ordering authority"). `board5-interconnect-design.md` §1 ratifies `DISP_BL_EN`/`DISP_TOUCH_INT` onto CM5 GPIO16/GPIO26 instead. Unreconciled. |
| G11 | The board 5 shield can no longer covers the CM5, and nothing replaces it | Board 5 / enclosure | Strategy Ch. 8 §8 argues the can is essential for both GHz-class EMC containment and CM5 thermal path. Post-pivot the CM5 is on a vendor board Kestrel doesn't lay out. `cm5-carrier-architecture-review.md` §7 flags "the IO Board needs its own RF containment" with no solution designed. |
| G12 | LDO post-regulation on the analog rails has no parts | Board 8 (or downstream) | Strategy Ch. 9 §1 requires it; only the `+9V_ANA` switcher is drawn in `board8-bom.csv`. Whether the LDOs live on board 8 or on boards 3/4 is unstated. |
| G13 | Sidetone generation is undecided | RP2350 or CM5 | Strategy Ch. 11 Q3: RP2350 PWM-filtered analog out, or a request routed through the CM5's audio path. No hardware either way. |
| G14 | Exciter-enable during T/R is undecided | Boards 2, 4, 8 | Interface-spec Q4: a sequenced rail vs. a dedicated RP2350 enable line routed outside Interface A. Blocks the board 2/4/8 T/R wiring spec. |
| G15 | Board 6 is entirely undesigned | Board 6 | No panel MPN (class decided only), no backlight boost IC, no connector part numbers, no ribbon ferrite apertures, no mounting geometry. `hardware/README.md` still says "7″ 1024 × 600," contradicting Ch. 13's decided 1280 × 800. |
| G16 | Board 9 is entirely undesigned | Board 9 | Relay bank, binary L/C toroid set, and bypass relay named only by function. Detail pass paused pending evaluation of K9HZ's in-progress ATU. Open question: whether SWR foldback relaxes during an assisted low-power tune cycle in External Tuner mode. |
| G17 | Board 4's parts are all class-level | Board 4 | **Restated 2026-09-06 for item 27.** The receive/transmit converters are no longer class-level: **AD9445BSVZ-125** (or a 16-bit alternative on merit) and **AD9744** are named, and the FPGA is ECP5-class (`LFE5U-45F-7TG144C` identified). The **NAU88C22YG** codec has a real MPN and price. Still class-level and finalizing at the Q1 pin map / layout: the **second-receiver ADC** (R7), the **T19 tap, pad and limiter** (B1a), "2× Si5351A" — **and whether the Si5351s are still needed at all**, since direct sampling removes the receive LO — "0.5 ppm TCXO", and the isolators. |
| G18 | Board 1's driver stage has no device | Board 1 | "The classic small RD parts are EOL." Transformer cores, bias DAC, and temperature/current sensors likewise unnamed. |
| G19 | Board 2's Kestrel additions have no parts | Board 2 | PIN stack, reverse-bias voltage/topology, RX insertion loss, the RX loop's bypass relay and its insertion point relative to the attenuator and RX limiter. |
| G20 | `ModeSm` has no DATA mode at all | CM5 software | Phoenix's mode state machine covers SSB, CW, and four calibration modes only. A `.drawio` edit is required, and collides with the open DATA-jack question (G4). *Build log 2026-08-18 (f).* |
| G21 | Chassis EMI hardware is unpriced and unsourced | Chassis | Conductive gasket tape, finger stock, feedthrough capacitors (~$100–150), honeycomb vent panel (~$15–30), board 7 conductive braided sleeve (vendor "TBD," waits on Q5's conductor count). |
| G22 | Supply risk: the HF41F-12-ZS relays (30 across board 2's filter/control boards) are sourced as "Surplus from eBay" | Board 2 | Not a distributor line — a real single-source risk on a safety-adjacent part. |
| G23 | Board 5 copper routing is essentially not done | Board 5 | The project's scripted router is documented as unreliable (11 real shorts + 57 clearance violations while reporting "DRC-clean"). J56's 17 signals, J58's 2 signals + 6 differential DSI pairs, and the PD circuit's remaining connections are all unrouted. `verify_board.py board5` has not returned ALL CLEAR. *Build log Open Item 22; `pre-fab-verification.md`.* |

## Part III — explicitly decided against

What **not** to design for, so the rebuild doesn't relitigate settled questions.

| Rejected | Why, and where recorded |
|---|---|
| Wi-Fi / Bluetooth | A 2.4 GHz transmitter permanently inside an HF receiver enclosure. The CM5 is ordered as the no-wireless SKU; Ethernet is the deliberate counterpart. *CLAUDE.md; Strategy Ch. 8 §2, §9.* |
| Internal battery | Deliberate no. *Build log 2026-08-19 (b).* |
| Second display | Deliberate no — HDMI console serves the big-screen desire. *Build log 2026-08-19 (b).* |
| Rotator control | Deliberate no. *Build log 2026-08-19 (b).* |
| A custom CM5 carrier board | **Reversed 2026-08-29.** Four independent FreeRouting attempts across board size, layer count, and via size all hit the same ~43–46% pin-escape wall, root-caused to the CM5 connector's real 0.2 mm pad-to-pad gap. Adopt the official IO Board instead. *decision-audit item 25; `cm5-carrier-architecture-review.md`.* |
| A second USB-C gadget port | Impossible by hardware — USB device mode needs a dedicated controller and the CM5 has one. USB-C #2 is host-only. *Strategy Ch. 8 §9.* |
| 50 V LDMOS / a boost converter | Every mainstream 100 W HF rig runs 13.8 V at 20–23 A; a 200 W boost converter inside a receiver enclosure is the wrong trade. *CLAUDE.md.* |
| 200 W or 400 W internal PA | At 400 W, 13.8 V is simply not buildable. Growth path is an external W6PQL-class amplifier keyed through the existing RCA jack. *`board1-pa-design.md` §1.* |
| K9HZ's 100 W PA board | Dropped entirely 2026-08-20 — never firmly ready. *Build log open item 19.* |
| K9HZ's dual-encoder boards | Dropped 2026-08-20 for DuPPa's I²C RGB encoder system. *Build log 2026-08-20 (d).* |
| Relay-based QSK | Produces the IC-7300's best-documented CW complaint — audible clatter. PIN-diode switching instead. *Strategy Ch. 4; build log 2026-08-19 (e)/(f).* |
| Class-D speaker amplifier | A switching converter feeding an unshielded coil in the analog compartment. Class-AB only. *Strategy Ch. 4.* |
| Spread-spectrum switching regulators | Smearing raises the floor everywhere; Kestrel places its birdies deliberately instead. *Strategy Ch. 7 §5.* |
| Murata OKR-T/10-W12-C | Fixed 600 kHz → 3rd harmonic lands at 1.800 MHz, inside 160 m. *`power-part-selection.md`.* |
| TPS25740 / -A / -B / TPS25750 | All Not Recommended for New Designs, including TI's own named successor. Replaced by TPS25751D. *Build log 2026-08-30 (g).* |
| TI LM2678 | Obsolete at TI. *`power-part-selection.md`.* |
| Vendor USON-10 ESD arrays | Fail the buildability rule; replaced by SRV05-4 SOT-23-6. |
| The CM5's own internal RTC | Plain crystal, cannot hold FT8-grade time off-grid. CM5 VBAT left unconnected. *Strategy Ch. 8 Q13.* |
| A supercapacitor for the RTC | Holds time for days-to-weeks, not the years a season-idle radio needs. *Strategy Ch. 8.* |
| A soldered rechargeable clock cell | The IC-7300's ML414H is the explicit anti-pattern. *Strategy Ch. 8.* |
| 10.1″ display | Forces ~250 mm width and 161.8 mm height — a base station, not a portable. *Strategy Ch. 13; build log 2026-08-26 (e).* |
| BCD band-data lines on the amp key jack | A bigger connector and more treated penetrations for a convention on its way out. Band data rides CAT. *Strategy Ch. 8 §9.* |
| Native 144/432 MHz | Outside both Rev A and Rev B's front-end physics. Transverter instead. *Strategy Ch. 8.* |
| Wideband general-coverage receive (0.5–750 MHz class), including via a USB SDR dongle on the rear host port | Evaluated 2026-08-31 against the Retevis HS5, which offers it. Not reachable on Kestrel's own receiver by architecture — Rev A's Tayloe is capped near 56 MHz by the Si5351's ~225 MHz ceiling divided by four, and Rev B's ADC Nyquist is ~62.5 MHz. The only sane path was an external USB SDR integrated in software: no hardware cost (the rear host port already exists), but real integration work — a second SDR pipeline, its own UI and band plan, and WFM/AM/NFM demodulators the radio does not otherwise need. **Declined by the owner.** The two genuinely useful cases — RFI hunting and EMC spur-finding for this project's own V1/V2 surveys — are already served by the tinySA in the bench kit, and scanner/monitoring use by an owned Uniden SDS; the remainder (air band, weather-satellite downlinks, MW DXing) is not of interest. Recorded so it is not re-raised later as an RF problem. |
| An FPGA as main compute or real-time controller | As controller it solves a non-problem (38 µs is already inside spec) at the cost of a $5 solution and an unreadable toolchain. As main compute it forces the rewrite the whole project exists to avoid. Confined to exactly one job: Rev B's digital down-conversion. *Strategy Ch. 3; decision-audit item 1.* |
| C# and Rust | C++ chosen so Phoenix's DSP chain, CAT layer, 657 tests, simulator, and state machines port as code. *Strategy Ch. 3; decision-audit item 5.* |
| VARA as a native mode | Closed source; tethered-PC and Wine+Box64 tiers only. *Features doc §5.* |
| Vertical / card-cage board mounting | *Strategy Ch. 8 §8.* |
| Die-cast enclosures; SendCutSend/OSH Cut; chromate conversion or masked anodizing on custom panels | Tooling that only pays off at volume; no conductive finish offered; plating-shop processes. *CLAUDE.md; Strategy Ch. 7 §3.* |
| Test equipment beyond a well-equipped ham shack | No VNA, precision power meter, or calibration lab in any bring-up step. *CLAUDE.md.* |
| Self-fabricating K9HZ's boards from his published Gerbers | Checked 2026-08-19 and declined. *Build log open item 1.* |
| Reflow oven / pick-and-place / wave solder as a requirement | Hot-air may be assumed available, never required. *CLAUDE.md; Board Book Ch. 10.* |

## Part IV — the short version for the rebuild

Board 5's schematic currently contains three distinct layers of content, and the rebuild has to separate them:

1. **Superseded** — `02_cm5_module` (204-pad CM5 footprint) and most of `05_rear_io` (USB-C ×2, magjack, HDMI, M.2). All of it now lives on the IO Board, which carries the same magjack part number and Raspberry Pi's own ESD design. (Gap G8.)
2. **Correct and current** — `01_power_pol` (3× TPS54560B + isolated-rail chain), `03_pico2_rt` (Pico 2, SPI, UART, front-panel I²C — **no longer current for the Pico 2 itself**: item 4 replaced the module with a bare RP2350B on 2026-09-15, so this sheet's MCU section is redrawn; its SPI/UART/I²C net intent carries over), `06_timing_gps_rtc` (DS3231M + CR2032 + NEO-M9N), `07_cm5_io_interconnect` (J56/J57/J58), `08_usb_host`/`09_usb_cat_gadget` (J59–J62), `10_usb_pd_source` (TPS25751D + 24LC512).
3. **Missing entirely** — the sample transport behind Interface A (G1), the CW key jack (G2), the amp-key driver (G3), the DATA jack's audio/PTT routing (G4), the T/R + bias + protection connector to boards 1/2 (G5), and the front-panel harness's interrupt and 5 V lines (G6).

Board 8 is structurally complete and ALL-CLEAR on its own terms, but it powers a radio it cannot yet reach: four of its seven rails (`+9V_ANA`, `+5V_DISP`, `+5V_PANEL`, `+13V8_RELAY`) and `GNDA` have no output connector (G7), and the required analog LDO post-regulation has no parts (G12).

> **NOTE:** Two documents need reconciling before drawing begins. Strategy Chapter 8 still describes board 5 as a full CM5 carrier and is explicitly flagged as needing a rewrite (build-log Open Item 22); `hardware/README.md` still lists eight boards, a 1024×600 display, and V12.6 sourcing. **Board Book Chapter 5** and `board5-interconnect-design.md` are the current, authoritative law — use those, not Strategy Ch. 8 or the README, wherever they disagree.

## Sources read for this inventory

`kestrel-strategy.md` (Ch. 2, 3, 4, 6, 7, 8, 9, 10, 11, 13) · `kestrel-features.md` · `kestrel-board-book.md` (all nine board chapters) · `decision-audit.md` · `cm5-carrier-architecture-review.md` · `board5-interconnect-design.md` · `isolation-barrier-review.md` · `board1-pa-design.md` · `engineering-analyses.md` · `power-part-selection.md` · `pre-fab-verification.md` · `schematic-review-checklist.md` · `fcc-compliance-test-plan.md` · `build-log.md` (full entry index, plus 2026-08-18 (f), 2026-08-19 (b)/(j), 2026-08-30 (c)/(f), Open Items table) · `hardware/README.md` · `hardware/kestrel-new-parts.md` · `hardware/k9hz-board-order.md` · `hardware/kicad/kicad-schematic-plan.md` · `hardware/kicad/connection-report.md` · `board5-bom.csv` · `board8-bom.csv` · the real `.kicad_sch` netlists (grepped per-signal) · `kestrel-purchasing-guide.md` · `kestrel-remaining-purchases.md` · `Kestrel_V12.6_Component_BOM.xlsx` · `vendor-boms/`.
