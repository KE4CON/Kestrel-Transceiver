# Kestrel BOM state — boards 5 and 8

> **IMPORTANT:** **Superseded in part, 2026-09-15.** This document describes board 5 built around a **Raspberry Pi Pico 2 module**. Decision-audit **item 4** was closed that day: board 5 now carries a **bare RP2350B, placed by the fab house**, for its 48 GPIO. Every Pico 2 part, footprint, pin number, and mounting detail below is historical; the RP2350's intended *signals* (SPI and UART to the CM5, the front-panel I²C bus, sequencer and protection lines) carry forward into the redraw, which is allocated against the RP2350B at work order step **B2**.

*Generated 2026-08-27 from the rev 0.1 schematics (ERC zero errors).
These CSVs are **machine-derived from the schematics** — regenerate
after any schematic change; never hand-edit them:*

```bash
"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export bom \
  --output bom/board5-bom.csv \
  --fields "Reference,Value,Footprint,${QUANTITY}" \
  --group-by "Value,Footprint" --labels "Refs,Value,Footprint,Qty" \
  board5-compute-carrier/board5-compute-carrier.kicad_sch
```

## Counts and the SMD / through-hole split

| | Board 5 | Board 8 | Notes |
|---|---|---|---|
| Total placements | 108 | 92 | plus the CM5, Pico 2, and GPS breakout modules |
| Hand-solderable SMD | 87 | 76 | 0805 passives, 1210 ceramics, SMA/SMC diodes, SOT-23-x, SOIC, the SRV05-4 arrays, 10×10 mm inductors, 1812 polyfuse, 2512 shunt, SOD-123 |
| Through-hole | 15 | 16 | jacks, headers, terminal blocks, fuse holders, axial diodes, radial electrolytics, TO-220s, the socketed Pico 2 |
| Footprint-at-layout | 0 | 0 | **none — every line now carries a real footprint (layout pass, 2026-08-28)** |
| Fine-pitch (fab or drag-solder) | 6 | 0 | CM5 connector pair (fab-assembled per Ch8 §6), magjack, HDMI, M.2 socket, 2× FFC |

**The honest character of the build:** by placement count it is ~75–80 %
SMD — but every SMD line is in the buildability rule's hand-solderable
classes (0805 and larger, SOIC, SOT-23). The deliberate exceptions:

- **6× TPS54560B** (HSOIC-8 PowerPAD) — the one exposed-pad part class;
  the assigned footprint is the `_ThermalVias` variant, which *is* the
  back-side-via iron technique. Hot air is easier if owned, never
  required.
- **Fine-pitch connectors** (M.2 socket, FFCs at 0.5 mm, HDMI, magjack
  pins): drag-solderable with flux and braid — standard builder skill —
  and the CM5's two 100-pin connectors are **fab-assembled by rule** and
  never touched by the builder. **Verified 2026-08-29 against the real
  part**: Amphenol 10164227-1001A1RLF (BergStak 0.4 mm pitch, 100
  position, the 1.5 mm/no-clearance stack height — confirmed against
  the official CM5 datasheet and matching the vendor schematics this
  design was harvested from). 0.4 mm across 100 positions is genuinely
  outside hand-iron or hot-air rework; the existing rule is correct,
  not just cautious. **The path is standard PCBA, not a special
  service**: the part is already in JLCPCB's own stock library
  (C6782225, $1.77 ea, 4,990 in stock, Economic/Standard PCBA tier —
  no "Advanced" surcharge), so a normal assembly order whose BOM/CPL
  lists *only* these two connectors — nothing else — gets them
  factory-placed while every other part ships unpopulated for hand
  soldering, exactly the split this project has always intended.
  **Costed 2026-08-29** against JLCPCB's published Economic-PCBA fee
  schedule (setup $8.18, feeder-loading $3.07/unique extended part,
  pre-reflow $0.016/joint, SMT $0.0016/joint, X-ray $1.64–0.82/pc by
  quantity tier) and the real pad count read off the board file (U7's
  connector footprint = 200 SMT joints/board, confirming 2× the
  100-pin part). At qty 5: **~$64 for the batch (~$13/board)** to get
  just the two CM5 connectors factory-placed on board 5.
  **Also verified and costed: adding the 6× TPS54560B bucks to the
  same treatment** (TPS54560BDDAR, JLCPCB part C1850354, $1.06 ea,
  77,629 in stock, Extended/Economic+Standard-compatible; 3 per board
  on each of board 5 and board 8, ~9 joints each incl. the exposed
  pad). Adding them to board 5's order brings it to **~$98 for 5
  boards (~$20/board)**; board 8's bucks alone (separate order, no
  connector) run **~$43 for 5 boards (~$9/board)**. **Combined for
  both boards, qty 5 each: ~$141.** These are real computed numbers
  from the published rate card and measured geometry, not a guess —
  but still short of an exact quote, which needs the finished
  Gerbers/BOM/CPL run through JLCPCB's own calculator once routing is
  done. A rough, much less certain figure for **full turnkey assembly
  of every SMD on both boards** (~180 SMD placements combined, 40–60
  unique part numbers by BOM diversity) lands somewhere in the
  **$300–500 range for a 5-board batch** on typical JLCPCB Economic
  pricing at this complexity — flagged as an order-of-magnitude
  estimate only, dominated by the per-unique-part feeder fee across
  that many distinct passive values, not a computed figure like the
  two above.
- Through-hole is concentrated exactly where power and mechanical stress
  live: TO-220s, axial TVS/zeners, fuse holders, every off-board
  connector, the CR2032 holder.

## The layout footprint pass (2026-08-28) — every blank line closed

All 31 formerly blank lines were resolved with verified parts and
footprints; the USON ESD flag is **resolved by substitution**:

- **ESD: all five arrays are now SRV05-4** (SOT-23-6, hand-solderable,
  multi-sourced jellybean; pinout verified — I/O on 1/3/4/6, GND 2,
  VCC 5). The vendor's USON-10 parts fail the kit buildability rule.
  VCC pins ride the domain rails; C101/C102 (100n) added. Recorded
  caveat: ~1.5 pF/line vs the USON part's ~0.5 pF on the GbE pairs —
  accepted, listed for the V1 bench check.
- **Inductors: Bourns SRP1038CC-3R3M** (3.3 µH, Isat 22 A, 14 A RMS,
  10×10 mm — the C-series predecessor has an obsolescence memo, so the
  active CC suffix is the buy; land pattern shared with the KiCad
  SRP1038C footprint, confirm at order).
- **23 A terminals (J2/J10): M4 bolt-through ring-lug pads** (custom
  footprint, 15 mm pitch) — ring lugs and bolts, standard ham-amplifier
  practice; no screw-terminal current-rating gamble.
- **Soft-start P-FET: IRF4905** (−55 V, 20 mΩ, TO-220 — jellybean).
- **Jacks from datasheet drawings** (custom footprints in
  `kestrel.pretty`): DATA = Same Sky **MD-60SM** shielded mini-DIN-6;
  AMP KEY = Same Sky **RCJ-014** RCA; Würth **750313638** transformer
  land per its datasheet; **Pico 2 socketed** on two 1×20 strips.
- Standard-library picks: GCT **USB4105** USB-C ×2, Molex Mini-Fit Jr
  2×4 harness pair, JST-XH (front-panel trunk 3-pin, power button
  2-pin), Molex KK fan header, Keystone 103 CR2032 holder, ATO blade
  + 5×20 fuse holders, 5KP/DO-41 axial diodes, 8 mm radial
  electrolytics, 2512 hand-solder shunt.

The `R_ILIM` values are computed and on the sheet: R41 = 13.0 kΩ
(~1.6 A USB host), R43 = 10.5 kΩ (~2.0 A M.2), from the AP2552/53
datasheet best-fit equations.

## What this BOM is for right now

**Budgeting and availability checks — not ordering.** The recorded
purchasing discipline (remaining-purchases ledger): board-gated
components are not bought until the board has a layout, because layout
and design review can still move values (the R_ILIMs, the P-FET, comp
values pending bench verification) and packages (the ESD arrays).
Exception already in hand: the module-class parts (CM5, Pico 2, GPS
breakout) are bought.

## The other boards

- **Boards 2, 3, 7** (K9HZ-lineage): BOMs are Bill's compiled BOMs plus
  the consolidated `hardware/Kestrel_V12.6_Component_BOM.xlsx`
  workbook — they don't derive from Kestrel schematics.
- **Boards 1, 4, 6, 9**: no schematics yet, so no BOMs yet — each
  board's schematic pass will produce its CSV here the same way.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-27 | First export from the rev 0.1 schematics. The export itself caught a duplicate-refdes bug on board 8 (fan-section C60–C62 colliding with rail-converter refs C61/C62) — renumbered C90–C92, ERC re-verified. |
| 0.2 | 2026-08-28 | Ratification pass: board 5 re-exported at 106 placements (+2 Ethernet ESD arrays U23/U24 per the CM5IO reference); R_ILIM values computed and filled in (R41 13.0k, R43 10.5k). |
