# Kestrel KiCad Schematic Plan — Boards 5 and 8

> **IMPORTANT:** **Superseded in part, 2026-09-15.** This document describes board 5 built around a **Raspberry Pi Pico 2 module**. Decision-audit **item 4** was closed that day: board 5 now carries a **bare RP2350B, placed by the fab house**, for its 48 GPIO. Every Pico 2 part, footprint, pin number, and mounting detail below is historical; the RP2350's intended *signals* (SPI and UART to the CM5, the front-panel I²C bus, sequencer and protection lines) carry forward into the redraw, which is allocated against the RP2350B at work order step **B2**.

**Rev 0.1 — 2026-08-27**

This is the working contract for the two KiCad projects that live beside it:

| Project | Board | Governing spec |
|---|---|---|
| `board5-compute-carrier/` | Board 5 — Compute Carrier | Strategy Chapter 8; interface contract Chapter 6; EMC Chapter 7 |
| `board8-power-supervisor/` | Board 8 — Power Entry & Supervisor | Strategy Chapter 9 (Rev 0.2); EMC Chapter 7 |

Each project is a hierarchical schematic: one root sheet showing the block
map, one sub-sheet per functional block. The sub-sheets exist and are
titled; **their content gets drawn in the KiCad graphical editor against
the tables in this document and the Strategy chapters they cite.** The
schematic is the drawing; the Strategy is the requirement; this file is
the crosswalk between them. When the two disagree, the Strategy wins and
this file gets fixed.

## Toolchain note (recorded 2026-08-27)

The Strategy names "KiCad 9 — same toolchain as the T41 community." The
machine now runs **KiCad 10.0.5**, and these projects are authored in it
(the scaffold files are written in the KiCad 8-era file format, which
KiCad 10 opens and upgrades on first save). One consequence worth knowing:
**a file saved by KiCad 10 will not open in KiCad 9 or 8.** Anyone forking
the hardware needs KiCad 10 or newer — free, current, and what the T41
community is migrating onto anyway. Not a problem; just no longer
literally "KiCad 9."

## House conventions for every Kestrel schematic

- **One functional block per sheet.** A sheet either fits on one printed
  A3 page legibly or it splits.
- **Net names are the interface-contract names.** Signals that cross a
  board edge use the exact names from Strategy Chapter 6 (`BCLK`,
  `FSYNC`, `SD_RX`, `SD_TX`, `RESET_n`, `PPS`, …) so the schematic, the
  contract, and eventually the firmware all say the same word. Power nets:
  `+13V8_RAW` (protected input), `+13V8_PA` (the PA star feed),
  `+13V8_DIG` (the supervisor-gated digital branch to board 5),
  `+5V_CM5`, `+5V_PERIPH`, `+3V3`, `+1V8`,
  `+3V3_ISO`, `+5V_USB_HOST`, `+12V_RELAY`, `VBAT_RTC`. Grounds: `GND`
  (digital), `AGND` (analog), joined at exactly one tie point — on
  board 8, sheet 02.
- **Reference designators are per-board, conventional classes** (R, C, L,
  D, Q, U, J, K, F, SW), annotated by KiCad; no cross-board numbering
  scheme.
- **Every off-board connector pin gets a label on the schematic naming
  where the other end goes** ("→ Board 4 J2 via shielded FFC").
- **ERC runs clean at every commit.** `kicad-cli sch erc` on both roots;
  a commit with violations needs a written waiver in the commit message.
- **Title blocks carry the cross-reference.** Company = Kestrel — KE4CON;
  Comment 1 = the Strategy section that specifies the sheet. Revision on
  the root sheet tracks design maturity (0.1 = scaffold, 0.5 = all sheets
  drawn, 1.0 = released to layout).
- **No part goes on a sheet that fails the buildability rule.** Hand-
  solderable packages only (SOIC/TSSOP/0805+, through-hole), QFN/BGA only
  as a purchased module (CM5, Pico 2, GPS module). The CM5's two
  high-density connectors are the one standing exception: fine-pitch, but
  fab-assembled per the Strategy — the builder never solders them.

## Symbol and footprint sourcing

1. **KiCad's shipped libraries first** — regulators, LDOs, FETs, ESD
   arrays, magjacks, USB-C receptacles, M.2 sockets, and the passives all
   exist in the standard libraries that installed with KiCad 10.
2. **Raspberry Pi's official design files second.** Raspberry Pi
   publishes the CM5 IO Board as a full KiCad project — it contains the
   exact symbols and footprints for the CM5's two high-density
   connectors, plus known-good reference circuits for HDMI, USB, Gigabit
   Ethernet magnetics, and the M.2 slot. That is the T41-heritage move:
   start from what the vendor already debugged. **Downloaded 2026-08-27:
   revision 2 lives at `vendor/cm5io-rev2/` (see its `PROVENANCE.md`);
   treat it read-only — copy what board 5 uses into the Kestrel local
   library, don't edit the vendor files.**
3. **Project-local libraries for everything else** — `lib/` at
   `hardware/kicad/lib/` (a `kestrel.kicad_sym` and
   `kestrel.pretty/`) holds anything drawn or imported, committed to git
   so the project builds on a clean machine with no global library
   dependencies. Nothing references a personal global library table.

## Board 5 — sheet contracts

### 01 — Power & Point-of-Load
`+13V8_DIG` (the protected, supervisor-gated battery branch) arrives
from board 8 on the harness; this sheet makes everything local,
**single-stage** (part selection 2026-08-27,
`docs/internal/design/power-part-selection.md`). Two identical **TI
TPS54560B** bucks (60 V, 5 A, HSOIC-8 — the board's one exposed-pad
exception; back-side-via iron technique goes in the assembly
instructions), both resistor-set to the E3 scan's **840 kHz** window:
rail A `+5V_CM5` feeds the CM5 alone; rail B `+5V_PERIPH` feeds
everything else — `+5V_USB_HOST` through the current-limited linear
load switch (the CM5 IO Board's AP2553W6 in `vendor/cm5io-rev2/` is
the debugged candidate), the M.2 3.3 V sub-regulator per the CM5 IO
reference, and the `+3V3`/`+1V8` LDOs, including the isolated 3V3 feed
for board 4's digital side (Chapter 6 §2.4). Each buck needs its catch
Schottky and RT resistor per the TPS54560B datasheet design procedure.
**Drawable now — parts selected.**

### 02 — CM5 Module
The two 100-pin high-density connectors (footprint from the CM5 IO Board
design files), the 5 V/5 A feed with local bulk capacitance, boot-mode
and eMMC straps per the CM5 datasheet, and the two display paths: HDMI
routed to the rear jack **on this board** (the board 6 decision — no
video crosses a harness), DSI + touch I²C to the board 6 FFC. The
vendor reference is in hand (`vendor/cm5io-rev2/`: the
`ComputeModule5-CM5` symbol and `Raspberry-Pi-5-Compute-Module`
footprint). **Drawable now** — copy those two into the Kestrel local
library first.

### 03 — Pico 2 / RP2350 Real-Time
The Pico 2 as a castellated-module footprint (solderable flat, header
sockets as the fallback option — Q5). SPI link to the CM5 (the Chapter 6
§3.1 62.5 MHz I/Q frame link), UART control link, `DRDY` GPIO, the
front-panel I²C trunk, and the supervisor handshake lines to board 8.
**Drawable now.**

### 04 — Interface A (to Board 4)
The shielded FFC that carries the codec streams: slaved clocks out
(`BCLK`, `FSYNC`), `SD_RX`/`SD_TX`, `RESET_n`, isolated I²C, `+3V3_ISO`,
with the ground-signal-ground interleave per the interface question Q1
resolution, `SD_RX2` pins reserved. This sheet is mostly a connector and
its discipline. **Drawable now.**

### 05 — Rear I/O
USB-C gadget port (CAT), USB-C host port (current-limited from sheet 01),
Gigabit Ethernet magjack, the HDMI jack with its ESD array and
common-mode choke, M.2 2280 socket on the PCIe lane, the DATA mini-DIN
(pinout Q12), and the amplifier-key RCA (Q10 — now with a named future
customer: the homebuilt W6PQL-class amplifier). Blocked by: Q12 pinout
choice; everything else drawable from reference circuits.

### 06 — Timing: GPS + RTC
GPS module, rear bulkhead SMA with bias-tee injection and the
1575.42 MHz band-pass filter (Q11), `PPS` into a CM5 GPIO, and the
DS3231-class real-time clock with its CR2032 holder placed serviceable
(Q13). Blocked by: Q11 filter part selection.

## Board 8 — sheet contracts

### 01 — Input & Protection
Anderson Powerpole entry, MOSFET reverse-polarity protection (not a
series diode — not at 23 A), over-voltage crowbar/disconnect (Q4),
the supervisor-controlled soft-start FETs, and the voltage/current sense
points that feed telemetry. **Drawable now** except Q4 topology.

### 02 — PA Feed — the 23 A Star
The shortest sheet and the least touchable: protected raw `+13V8_PA`
to board 1 alone, heavy copper, no other loads, per Chapter 7 §6 and
Chapter 9 §2. The single `GND`/`AGND` tie point lives here and gets a
schematic note saying so. **Drawable now.**

### 03 — Rails
**The intermediate buck is deleted** (part selection 2026-08-27 —
board 5 converts single-stage from `+13V8_DIG`, which is made on
sheet 01, not here). What remains: the analog pre-regulator + LDO
chain for boards 3/4, the display rail for board 6, the front-panel
rail sized for 192 addressable LEDs at the capped brightness
(Chapter 9 §3), and the board 9 relay rail (`+12V_RELAY`,
RP2350-gated). Every switcher here gets the same scan-at-selection
treatment the 840 kHz decision got. PIN reverse-bias generation is
**held** — Q7 decides board 8 central vs. board 2 local; leave a sheet
region reserved. Blocked by: remaining converter part selections, Q7.

### 04 — Supervisor MCU
The always-on supervisor — **ATtiny1626-SU** (SOIC-20, Q6 closed
2026-08-27) on its **MCP1804T-3302I/OT** standby LDO (SOT-23-5, 28 V
in, 50 µA quiescent; ~51 µA whole-supervisor standby): power button
in, soft-start enable out, CM5 halt-request line, RP2350 notify line,
the halt-acknowledge timeout (Q3) in firmware, UPDI programming
header. This sheet is the power-authority half of the
supervisor-identity resolution. **Drawable now — parts selected.**

### 05 — Telemetry & Fan
Sense conditioning from sheet 01's shunts into the supervisor's ADC
(volts, amps, integrated watt-hours for the battery page), and the fan
drive — supervisor-owned (E4 ownership closed), drive scheme (E4:
two-wire PWM vs. four-wire) still open. Fan leads leave through the
Chapter 7 §4 feedthrough treatment. Blocked by: E4 scheme.

## What blocks what — the honest gate list

**All eleven sheets are drawn (2026-08-27), ERC zero errors on both
projects.** The blocking decisions were made on recommendation during
the pass and are recorded in Strategy Rev 1.47: Q7 (PIN bias → board 2
local), E4 (4-wire PWM fan + L7812), Q11 narrowed (GPS breakout as
daughterboard), Q12's pinout (standard 6-pin data), Q13's part
(DS3231M — the CM5-internal RTC rejected, no TCXO).

**Detail pass executed 2026-08-27 (plan Rev 0.6):**

- [x] 23 A reverse protection **drawn**: LM5050-1 + IRLB3034 (Q5
      closed) — 0.74 W at 23 A, body diode conducts at first power.
- [x] Over-voltage **drawn**: SCR crowbar (2N6504 + BZX85C15, ~16 V
      trip, blows F1) — Q4 closed.
- [x] ESD **drawn** per the CM5IO reference: three TPD4EUSB30 arrays
      (both USB ports' D+CC, HDMI slow lines); TMDS direct, as the
      vendor does. (The vendor uses no CM chokes on these — none added;
      revisit only if the V3 test says so.)
- [x] B5-01's regulators **drawn**: third TPS54560B makes +3V3
      (840 kHz; 1V8 deleted as needless), second AP2553W6 gates
      +3V3_M2 via `M2_PWR_EN`, and the isolated supply is SN6505B +
      Würth 750313638 + SS14 pair + MCP1804 (420 kHz registered in E3).
- [x] Compensation **recomputed by the TI datasheet method at
      840 kHz** for every rail (5 V: 16.2 k/4.7 n/22 p; 3.3 V:
      10.7 k/10 n/33 p; board 8 copies: 8.25 k/18 n/47 p). Bench
      transient test at Phase 5 confirms.
- [x] Interface A corrected: pins 19/22 are **GND_ISO** returns
      bracketing the 3V3_ISO pair.

Pre-layout gate — **all cleared 2026-08-28** (the ratification pass;
results in `docs/internal/design/layout-ratification-memo.md`, approved
by the owner the same day):

- [x] Magjack VC-pin termination checked against the CM5IO vendor
      netlist — matches exactly; VC = PoE-only, NC correct. The same
      netlist check found and fixed the VBUS_EN mis-wire (enable
      output, now NC) and added the Ethernet MDI ESD arrays the vendor
      uses (U23/U24).
- [x] The PROPOSED maps ratified: CM5 GPIO + RP2350 pin maps
      cross-checked pin-by-pin (UART2 naming fixed); Interface A FFC
      map closed into interface-spec Q1. DSI FFC map ratified as the
      contract board 6 will be drawn to match.
- [x] Rail-regulator copies on B8-03 audited — architecture stands;
      the Eco-mode light-load caveat stays a V1-survey listening item
      (that half waits for hardware, as intended).
- [x] AP2553 R_ILIM computed: R41 13.0 kΩ (~1.6 A), R43 10.5 kΩ
      (~2.0 A), on the sheets and in the BOM.

**Layout (F8) is unblocked.**

## Layout status (started 2026-08-28)

Both boards now have `.kicad_pcb` files, generated headlessly and
verified node-by-node (every netlist pin maps to a real pad with the
right net — the check that caught the HDMI footprint mix-up, the
G/D/S-vs-1/2/3 FET pin mismatch, and the 2-pad shunt under a 4-pin
symbol before any copper existed):

- **Board setup:** 100 × 100 mm outline (module grid), 4 copper layers
  (board 8 orders as 2 oz for the 23 A path — a fab-order note), M3
  mounting holes at (5,5)/(95,5)/(5,95)/(95,95).
- **Every footprint imported with nets**, clustered by schematic sheet
  in labeled parking rows below the outline. Interactive placement is
  the next work: drag each sheet's cluster into its zone (board 5:
  CM5 center, M.2 beside it, the seven rear connectors on the rear
  edge, isolated supply at the Interface-A edge; board 8: 23 A path
  entry→protection→bolt terminals along one edge, supervisor in a
  quiet corner).
- **Footprint pass complete** — zero blank-footprint lines; five
  custom footprints in `kestrel.pretty` drawn from fetched datasheet
  drawings (Würth 750313638, MD-60SM mini-DIN, RCJ-014 RCA, M4
  bolt-terminal pair, socketed Pico 2) plus the vendor-proven EDAC
  HDMI jack copied from the CM5IO design files.
- **Working rule learned the hard way (2026-08-28):** a KiCad GUI
  window left open with pre-edit buffers silently overwrote six
  ratified sheets on save — recovered from git. **Close KiCad before
  running scripted edits, and never leave stale windows open.**

## Placement pass 0 (2026-08-28) — both boards fully placed

Scripted zone placement (`place.py` in the session scratchpad),
iterated against a physically-accurate obstacle model (a part's body
blocks its own side; every through-hole pad's tail blocks a spot on
the opposite side — the rule that caught the M.2-under-the-Pico-pins
class of error that bbox-per-side checking cannot see). Final state:
**every part placed on both boards, zero overlaps, zero DRC courtyard
violations.** Board 5: rear jack row edge-to-edge (rear-right
mounting hole moved to the right edge — the jacks need 92 of the
100 mm), CM5 center-left, power zone right, Pico socketed across the
front, M.2 on the back at x 63–85, isolated-supply cluster
consolidated on the back-left, ~45 passives on the back. Board 8:
23 A path across the rear (J10 → F1 → RVP → shunt → soft-start →
TVS → J2 bolt pads), three rail columns mid-board, supervisor
bottom-left, fan right.

**Consequences and part changes recorded during the pass:**
- **M.2 2280 unsupported** — the 2280 standoff position lands in the
  rear-jack pin fields; the pad was deleted (footprint + board), the
  outline shortened, and the symbol's M4 pin is deliberately
  unmapped (whitelisted in the node verifier). 2230/2242/2260 fit.
  Drive guidance updated in the parts ledger (1 TB 2242/2230).
- **BT1 → Keystone 3034** SMD-only retainer (vendor-proven footprint
  harvested from the CM5IO files) — the TH holder's pins had no legal
  home under the CM5 or the card zone.
- **C3/C23 → SMD electrolytics** (CP_Elec 8×10.5) for the same
  pin-tail reason.
- **Draft-flagged for the interactive pass:** the 3V3-rail converter
  pair (U4/U9) sits in the left-edge pocket away from L4/L9; D9 above
  the timing zone; status LEDs D55/D56 packed to the back; iso-supply
  SN6505 (back) drives T1 across a via hop.
- **Board identity silk** on both boards: KE4CON + board name +
  REV 0.1 + "OPEN HARDWARE — TAPR OHL v1.0" (license text at
  `hardware/LICENSE.TAPR-OHL-1.0.txt`, fetched unaltered from TAPR).

Next: the interactive placement review (nudge the flagged items,
orient passives for routing flow), then design-rules setup (0.2 mm
thermal-via minimum, edge-connector overhang allowances) and routing
— board 8's 23 A star first.

## Open items

- [x] ~~Download Raspberry Pi's official CM5 IO Board KiCad design
      files~~ — done 2026-08-27, revision 2, at `vendor/cm5io-rev2/`
      with `PROVENANCE.md`.
- [x] ~~Part-select the bucks and supervisor MCU~~ — done 2026-08-27
      (`docs/internal/design/power-part-selection.md`): TPS54560B ×2 at
      840 kHz single-stage on board 5 (board 8's intermediate buck
      deleted); ATtiny1626-SU + MCP1804T-3302I/OT.
- [x] ~~Copy the CM5 symbol + footprint into `hardware/kicad/lib/`~~ —
      done 2026-08-27: `lib/kestrel.kicad_sym` holds `ComputeModule5-CM5`
      and `AP2553W6` (whose GND pin type the vendor had wrong —
      corrected to power-in in our copy), `lib/kestrel.pretty/` holds the
      CM5 connector footprint; both projects' `sym-lib-table` /
      `fp-lib-table` register `kestrel` plus a read-only `cm5io-vendor`.
- [ ] Remaining selections: board 8's analog pre-reg, display,
      front-panel, and relay-rail regulators (scan each against E3);
      GPS filter (Q11); then Q7, Q12, E4 decisions.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-27 | Initial plan; both project scaffolds generated, ERC-clean in KiCad 10.0.5, sheet contracts written from Strategy Ch8/Ch9 Rev 0.2. |
| 0.2 | 2026-08-27 | Official CM5 IO Board rev 2 KiCad files downloaded (owner-approved) into `vendor/cm5io-rev2/`; B5-02 unblocked; sourcing and gate list updated. |
| 0.3 | 2026-08-27 | Power part selection recorded (owner-approved): single-stage TPS54560B ×2 at 840 kHz on B5-01 (`+5V_CM5`/`+5V_PERIPH` split), B8-03's intermediate buck deleted, B8-04's supervisor named (ATtiny1626-SU + MCP1804). Net list updated (`+VINT` → `+13V8_DIG`). |
| 0.4 | 2026-08-27 | **First three sheets drawn**: B8-04 Supervisor (full ATtiny1626 circuit — LDO, button, LED, UPDI, battery divider), B8-02 PA Star (feed + the net-tie ground junction), B5-01 Power (both TPS54560B channels with TI-example values rescaled to 840 kHz, plus the AP2553W6 USB switch with default-off EN pull-down). ERC: **zero errors** both projects; remaining warnings are single-pin global labels awaiting their partner sheets, and two lib-cache notes on flattened derived symbols. Inter-sheet nets use global labels. `lib/kestrel` created. |
| 0.7 | 2026-08-28 | **Ratification pass complete and owner-approved** — pre-layout gate cleared (see the reworked "Pre-layout gate" list): VBUS_EN → NC, Ethernet ESD added (U23/U24), R_ILIM values in (13.0k/10.5k), maps ratified and PROPOSED flags struck from B5-02/03/04, interface Q1 closed. ERC zero errors. Layout begins. |
| 0.6 | 2026-08-27 | **Detail pass drawn in** (ERC still zero errors): Q4/Q5 protection circuits real (crowbar; LM5050-1 + IRLB3034), third buck + M.2 switch + SN6505B isolated supply on B5-01, TPD4EUSB30 ×3 on B5-05, GND_ISO on Interface A, TI-method compensation on every rail. Kestrel lib gained XFMR_CT_CT, SCR, TPD4EUSB30. |
| 0.5 | 2026-08-27 | **All eleven sheets drawn, ERC zero errors both projects.** B8-01 (entry/fuse/TVS/shunt/star net-tie/soft-start FET/harness J11), B8-03 (three more 840 kHz TPS54560B rails: +9V_ANA, +5V_DISP, +5V_PANEL; fused +13V8_RELAY), B8-05 (INA180A1 telemetry + L7812 + 4-wire fan header), B5-02 (the CM5, all 200 pins wired or deliberately NC; DSI FFC; flash jumper; LEDs), B5-03 (Pico 2 on a new kestrel-lib symbol; proposed GPIO map; front-panel I²C trunk), B5-04 (Interface A FFC, proposed G-S-G map), B5-05 (both USB-C, magjack, HDMI, M.2, DATA mini-DIN, amp-key RCA + keying FET), B5-06 (GPS breakout header + DS3231M + serviceable CR2032). Kestrel lib gained Pico2, MagJack, HDMI_A, M.2 socket + four footprints. Gate list replaced by the pre-layout detail-pass list. |
