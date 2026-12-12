# Kestrel Schematic Review Checklist — Boards 5 and 8

*The owner's review list for the eleven schematic sheets drawn 2026-08-27
(`hardware/kicad/`, plan Rev 0.6, Strategy Rev 1.48). Both projects pass
Electrical Rules Check with zero errors — this list is what a machine
check cannot verify: the judgment calls, the datasheet cross-checks, and
the items that wait for hardware in hand. August 2026.*

**In a nutshell:** open both KiCad projects and read each sheet against
its own blue notes (every decision is written on the sheet it affects);
sign off or amend the three PROPOSED pin maps before layout starts;
spend one datasheet evening on the CM5 straps, the magjack termination,
and the two current-limit resistors; and leave the compensation and
noise checks for the bench, where they belong.

## 0. The easier way to check connectivity (added 2026-08-28)

The drawn sheets turned out hard to review by eye — label-connected
nets mean a lot of "invisible wires." So the connectivity review now
has a better artifact: **the Connection Report**
(`docs/published/Kestrel-Connection-Report.pdf`), generated straight
from the netlists. One row per net, every pin listed with its part,
pin name, and sheet. Read each row and ask the one question that
matters: *should these pins be joined?* Use the drawn sheets for
circuit-level sense (is this buck right?) and the report for
what-connects-to-what. In KiCad, clicking any label and pressing the
backtick key highlights the whole net across sheets.

## 1. Read the sheets (tonight, 30–60 minutes, no datasheets needed)

- [ ] Open `hardware/kicad/board5-compute-carrier/board5-compute-carrier.kicad_pro`
      in KiCad. Page through all 7 sheets.
- [ ] Open `hardware/kicad/board8-power-supervisor/board8-power-supervisor.kicad_pro`.
      Page through all 6 sheets.
- [ ] When KiCad offers to **update symbols from the library** (a
      cache-mismatch note on the ATtiny1626 and MCP1804 — an artifact of
      how the symbols were embedded), accept it. Safe; clears the warning.
- [ ] Read every blue note. The schematic is self-auditing: each decision
      made during drawing is written on the sheet it affects. **If a note
      surprises you, that is the thing to question.**

## 2. The judgment calls — your sign-off matters most here

These were drawn as PROPOSED. They follow the recorded rules, but the
specific assignments are the drafter's proposal, and changing them after
layout starts gets expensive.

- [ ] **CM5 GPIO map** (sheet B5-02). I2C1 = supervisor + RTC bus;
      UART3 (GPIO4/5) = GPS; SPI0 (GPIO8-11) = the I/Q frame link with
      GPIO25 as DRDY; UART0 (GPIO14/15) = RP2350 control; GPIO17 = USB
      host power; GPIO18 = PPS; GPIO22/23 = halt handshake; GPIO24/26/27
      = backlight / touch interrupt / RP2350 reset.
- [ ] **RP2350 pin map** (sheet B5-03). SPI0 slave on GP16-19, DRDY on
      GP20, UART0 on GP0/1, front-panel I²C on GP4/5, supervisor notify
      on GP21; everything else reserved for the sequencer/keyer map.
- [ ] **The board 5 ↔ board 8 harness pinout** (J11 on B8-01 / J50 on
      B5-01, 8 conductors): power, two grounds, halt handshake pair,
      RP2350 notify, supervisor I²C pair.
- [ ] **Interface A FFC map** (B5-04, 22 pins): ground-signal-ground
      interleave per interface Q1; pins 19/22 are GND_ISO bracketing the
      doubled 3V3_ISO pair; pins 20/21 spare. Should be formally adopted
      (or amended) into the interface spec's Q1.
- [ ] **Supervisor pin assignments** (B8-04): button, soft-start, senses,
      fan, handshake lines. Arbitrary but frozen once boards exist.
- [ ] **DSI FFC map to board 6** (B5-02, J52) — Kestrel-internal order;
      board 6's adapter will be drawn to match it. Confirm you're happy
      committing to it.

## 3. Datasheet evening (coffee, CM5 datasheet, two vendor PDFs)

- [ ] **CM5 straps and no-connects** (B5-02): the sheet flags `VBUS_EN`
      — verify its sense/drive polarity against the CM5 datasheet. Skim
      the datasheet's minimal-design section and confirm the deliberate
      no-connects (PMIC_ENABLE, EEPROM_nWP, SD_* pins, 1.8 V outputs,
      WiFi/BT straps) need no pull-ups we didn't give them.
- [ ] **Magjack VC pins** (B5-05): left unconnected with a note. The CM5
      IO Board's own schematic — open
      `hardware/kicad/vendor/cm5io-rev2/CM5IO.kicad_pro` in KiCad — shows
      the exact center-tap termination. Ten-minute compare; copy what the
      vendor does.
- [ ] **AP2553 current-limit resistors**: two resistors carry the note
      "set per AP2553 datasheet eq." — compute R_ILIM for **1.5 A** (USB
      host, B5-01 R41) and **2 A** (M.2, B5-01 R43) and write the values
      in.
- [ ] **Crowbar trip point** (B8-01): BZX85C15 + gate drop trips the SCR
      near 16 V. If your supply floats higher than 15 V in equalize,
      raise the zener a step.

## 4. Waits for hardware in hand

- [ ] **GPS breakout header pin order** (B5-06): the sheet says it in
      ink — verify against the physical SparkFun NEO-M9N board when the
      order arrives (it is inbound). Header J55's pin functions were
      drawn from the product description, not the board.
- [ ] **Buck compensation** (all rails): computed by TI's datasheet
      method at 840 kHz and annotated per rail. The real check is a
      load-step scope test at Phase 5 bring-up.
- [ ] **Eco-mode listening item** (registered in E3): the TPS54560B
      pulse-skips at light load, where its spectrum is no longer the
      planned fixed 840 kHz. The lightly-loaded 3.3 V rail is the one
      to listen to in the V1 noise survey.
- [ ] **SN6505B's 420 kHz** (isolated supply, B5-01): 9th harmonic lands
      in 80 m — accepted for a 1 W driver, listed in E3 for the V1
      survey. If the survey hears it, containment carries it.

## 5. Process items before layout money

- [ ] **Board 8 rail-copy audit**: the three extra TPS54560B copies on
      B8-03 (+9V_ANA, +5V_DISP, +5V_PANEL) were a jellybean draft choice.
      Per the decision-audit discipline, give them one adversarial pass
      (right part? right rail voltages? one converter shareable?) before
      fabrication.
- [ ] **Ratify the maps**: once item 2 is signed off, the interface spec
      and the firmware chapter get updated to match, and the PROPOSED
      flags come off the sheets.
- [ ] Then: **layout begins.**

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-27 | First edition, written at the owner's request after the detail pass (plan Rev 0.6). |
| 0.3 | 2026-08-28 | **Owner approved the ratification memo — section 2's sign-off is complete.** All three PROPOSED pin maps, the harness pinout, the supervisor pin assignments, and the DSI FFC order are ratified; flags struck from the sheets; interface-spec Q1 closed (strategy Rev 1.49). Only section 4 (waits for hardware) remains live. |
| 0.2 | 2026-08-28 | Ratification pass executed sections 3 and 5's pre-layout items (magjack VC compare, VBUS_EN verify — found wired wrong, now NC; R_ILIM arithmetic — R41 13.0k / R43 10.5k; rail-copy audit — stands; pin maps cross-checked, UART2 naming fixed; Ethernet ESD added per vendor). Results in `layout-ratification-memo.md`. Sections 2 (sign-off) and 4 (waits for hardware) remain. |
