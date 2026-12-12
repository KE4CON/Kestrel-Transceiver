# Kestrel Power Part Selection — the Bucks and the Supervisor

*Component selection for board 5's 5 V conversion, board 8's (now-deleted)
intermediate buck, and the board 8 supervisor microcontroller (Chapter 9
open question Q6). Every claim below was verified against a live
manufacturer or distributor listing on 2026-08-27 — no part was selected
from memory. August 2026.*

**In a nutshell:** board 5 converts the protected 13.8 V digital branch
to 5 V **single-stage**, beside the CM5, with **two TI TPS54560B** buck
converters resistor-set to **840 kHz** — the frequency the E3 clock scan
computed as the best window (first in-band harmonic at 12×). The
obvious through-hole module (Murata OKR-T/10) was rejected because its
internally fixed 600 kHz puts its 3rd harmonic at 1.80 MHz — inside
160 m. The selected converters are rated to 60 V input, which made
board 8's provisional ~8–9 V intermediate buck pointless; with the
owner's approval it is deleted. The supervisor is an **ATtiny1626-SU**
(SOIC-20) on an **MCP1804T-3302I/OT** standby LDO — whole-supervisor
standby about 51 µA.

## 1. What was being selected, and against what rules

Three selections were open after board 8's Rev 0.2 decisions:

| Slot | Requirement (from the schematic plan and Chapter 9) |
|---|---|
| 5 V point-of-load conversion, board 5 | ≥ 6 A of 5 V total, input from board 8's digital feed, **known fixed switching frequency** (open question E3), hand-solderable or a purchased module |
| Intermediate buck, board 8 | 13.8 V (11–15 V swing) in, ~8–9 V out, ~5 A, same package rules |
| Supervisor MCU + standby LDO (Q6) | Always-on at microamp standby; ADC for battery telemetry; pins for power button, soft-start, CM5 halt handshake, RP2350 notify, fan PWM + tach, I²C; hand-solderable; hobbyist-friendly toolchain |

The governing constraints: ~~the buildability rule (no package the builder
can't hand-solder; modules may hide anything)~~ — **relaxed 2026-08-31,
decision-audit item 19: fine-pitch parts are now selected on merit and placed
by fab PCBA, so package is no longer a filter here.** Re-check any part this
document rejected on packaging alone. The E3 discipline (every
switcher's frequency chosen against the `clock_plan.py` band-harmonic
scan **at part selection** — that is this document), and the Mouser/
DigiKey-BOM rule.

## 2. The candidates, and what checking them found

### The through-hole module: Murata OKR-T/10-W12-C

The best buildability story in the field: a through-hole SIP, 10 A /
50 W, 4.5–14 V in, trim-set 0.591–6.0 V out, ~92 % efficient, stocked at
DigiKey, drop-in simple — no compensation network, no catch diode, no
exposed pad. One fatal number: it is a **600 kHz synchronous buck and
the frequency is internal and fixed.** Running the E3 scan:
600 kHz × 3 = **1.800 MHz**, and across the ±3 % tolerance window the
3rd harmonic sweeps 1.75–1.85 MHz — inside 160 m, covering the FT8
sub-band at 1.840. A 10 A converter's 3rd harmonic is among its
strongest spurs. The in-band crystals the noise analysis already
accepted (Ethernet's 50 MHz, the CM5's 54 MHz) are *unavoidable*;
this one is avoidable by choosing a part whose frequency can be set.
**Rejected for the avoidable 160 m spur** — recorded here as the named
fallback if the buildability argument is ever re-weighed, spur and all.

### The obsolete classic: TI LM2678 (TO-263, 5 A, 260 kHz)

The old SIMPLE SWITCHER — D2PAK tab, plain-iron solderable, fixed
260 kHz. Checked and **obsolete at TI**; no longer stocked once
distributor inventory drains. Off the table, and a reminder of why the
selection rule says *verify against a live listing*.

### The selection: TI TPS54560B (60 V, 5 A, HSOIC-8 PowerPAD)

Active, mainstream, stocked everywhere. 4.5–60 V input, 5 A, integrated
high-side FET (non-synchronous — one external catch Schottky),
current-mode **constant-frequency** control, and the deciding feature:
switching frequency set by a resistor, 100 kHz–2.5 MHz — so it can sit
exactly in the scan's **840 kHz** window, where the first harmonic that
can touch any amateur band is the 12th. The 60 V rating shrugs at
battery-swing and load-dump transients that crowd a 14 V-max module.

Its cost is the package: HSOIC-8 with an exposed thermal pad — the one
exception to the no-exposed-pad preference in the digital power chain.
It is still hand-assemblable with a plain iron via the standard
back-side-via technique (a few vias in the pad, soldered from the
bottom face), with hot air as the easier path for builders who have it.
The assembly instructions will document the via technique explicitly,
so nothing *requires* hot air.

## 3. The architecture consequence: the intermediate buck is deleted

The provisional 2026-08-26 architecture interposed an ~8–9 V
intermediate buck on board 8, partly because module-class 5 V
converters top out at 14 V input and want a bounded feed. The moment
the selected converter is a 60 V part, that reasoning inverts: the
TPS54560B takes the **protected 13.8 V branch directly**, and the
middle conversion buys nothing — it costs a converter, ~2–3 % of
efficiency (two cascaded stages), a slot in the E3 spreadsheet, and
board 8 area. The harness arithmetic that created the architecture is
untouched: conversion still happens beside the CM5; the harness carries
~13.8 V at 2–3 A (drop ≈ 1 %, irrelevant), not 5 V at 7 A. **Decided
with the owner 2026-08-27: single-stage; board 8's intermediate buck
is deleted.** Board 8's digital branch is now protection + the
supervisor-gated soft-start FET only. (Chapter 9 Q1's closure said
"exact voltage at part selection" — this is that answer: 13.8, no
conversion.)

## 4. Two converters, not one — the rail split

One TPS54560B is a 5 A part; board 5's worst-case 5 V total (CM5 spec
ceiling 5 A + USB host budget + M.2) can pathologically reach ~6.5 A.
Rather than hunt a bigger monolithic (the ≥ 6 A field is all QFN), the
5 V system splits into **two identical TPS54560B copies**:

| Rail | Feeds | Sizing logic |
|---|---|---|
| Rail A — `+5V_CM5` | The CM5 alone | CM5 realistic sustained draw is 2.5–3.5 A (its 5 A spec ceiling assumes it powers heavy USB loads itself — on Kestrel, USB power comes from rail B). Brief peaks ride the TPS54560B's ~7 A cycle-by-cycle limit |
| Rail B — `+5V_PERIPH` | USB host port (through the linear load switch), M.2 slot's 3.3 V sub-regulator (per the CM5 IO Board reference), local 3V3/1V8 LDOs | Sums to well under 5 A; a USB or NVMe load transient never appears on the CM5's supply |

Same part number twice: one debugged design, one BOM line, one
compensation calculation, copied. Both run at 840 kHz from the same RT
resistor value. Thermal check at the realistic worst case (13.8 V in,
5 V out, 3.5 A): roughly 1.5–2 W in the IC — fine on a proper copper
pour; the pathological 5 A corner is transient-only by construction of
the rail split, and the assumption is recorded here deliberately.

## 5. The supervisor: ATtiny1626-SU + MCP1804T-3302I/OT

**MCU — Microchip ATtiny1626-SU** (tinyAVR 2-series, SOIC-20, ~$1.17,
stocked, ships-today at DigiKey): 16 KB flash / 2 KB SRAM, 17 GPIO
(the supervisor's pin census — button, soft-start enable, CM5
halt-request/halt-ack, RP2350 notify, fan PWM + tach, two ADC senses,
I²C, UPDI, a status LED — fits with spares), and the 2-series'
**12-bit differential ADC** is exactly the battery-telemetry front end
the volts/amps/watt-hours page wants. Sleep current is ~1 µA with the
RTC running. Single-wire UPDI programming, and first-class Arduino
(megaTinyCore) support — squarely inside the kit-builder toolchain
ethos. The 14-pin siblings (ATtiny424/824/1624) were considered and
passed over: the pin census fits but leaves nothing spare.

**Standby LDO — Microchip MCP1804T-3302I/OT** (SOT-23-5, stocked):
3.3 V fixed, 150 mA, and the two numbers that matter — **28 V maximum
input** (survives battery transients that kill 16 V-max micropower
LDOs; board 8's input TVS clamps the rest) and **50 µA quiescent**.

**Standby arithmetic:** 50 µA (LDO) + ~1 µA (sleeping ATtiny) ≈
**51 µA at 13.8 V ≈ 0.7 mW — about 1.2 mAh per day.** A 10 Ah battery
would take over twenty years to notice. The "microamp standby" budget
in Chapter 9 §4 is met with a margin measured in orders of magnitude.

## 6. What this feeds and what remains open

Recorded in: Strategy Rev 1.46 (rail table, board 5 §7, Q1 completion,
Q6 closure, E3 registration), the KiCad schematic plan Rev 0.3, and
`hardware/kestrel-new-parts.md`. Still open in the power chain: the
front-panel, display, relay, and analog pre-regulator supplies on
board 8 (each gets this same scan-at-selection treatment), the PIN
bias question Q7, and the fan drive scheme E4.

## Sources

- [TPS54560B product page](https://www.ti.com/product/TPS54560B) and
  [datasheet](https://www.ti.com/lit/ds/symlink/tps54560b.pdf) — TI
  (active; 4.5–60 V, 5 A, RT/CLK 100 kHz–2.5 MHz, HSOIC-8 PowerPAD)
- [OKR-T/10-W12-C datasheet](https://pim.murata.com/asset/pim4/nonIsolatedDCDCconverter/OKR-T10-W12_PDF_NONISOLATEDDCDCCONVERTER) — Murata
  (600 kHz synchronous, 4.5–14 V in, 0.591–6.0 V out, 10 A SIP);
  [DigiKey listing](https://www.digikey.com/en/products/detail/murata-power-solutions-inc/OKR-T-10-W12-C/2199630)
- [LM2678S-ADJ at TI](https://www.ti.com/product/LM2678/part-details/LM2678S-ADJ/NOPB) — obsolete
- [ATtiny1626 at Microchip](https://www.microchip.com/en-us/product/ATtiny1626);
  [ATTINY1626-SU at DigiKey](https://www.digikey.com/en/products/detail/microchip-technology/ATTINY1626-SU/12153585)
- [MCP1804 at Microchip](https://www.microchip.com/en-us/product/mcp1804) and
  [datasheet](https://ww1.microchip.com/downloads/en/devicedoc/20002200d.pdf)
  (2.0–28 V in, 150 mA, 50 µA quiescent)
- `docs/internal/design/clock_plan.py` — the E3 scan (840 kHz window,
  600 kHz × 3 in 160 m), re-run for this selection 2026-08-27

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-27 | Initial selection, owner-approved on recommendation: TPS54560B ×2 at 840 kHz single-stage on board 5 (intermediate buck deleted); ATtiny1626-SU + MCP1804T-3302I/OT supervisor; OKR-T/10 named fallback with its 160 m spur recorded. |
