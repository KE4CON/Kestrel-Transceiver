# Board 5 Architecture Review: Custom CM5 Carrier vs. the Official IO Board

*Adversarial review of whether board 5 should remain a from-scratch CM5
carrier board or be replaced by Raspberry Pi's official CM5 IO Board,
with board 5 redefined as a smaller interconnect board. Four
independent real routing attempts, real connector geometry, and the
official IO Board's own real production data, all gathered the same
night. August 2026.*

## In a nutshell

Four independent FreeRouting attempts at routing board 5's CM5
connector — original 100×100mm/4-layer, 120×120mm/6-layer, 100×100mm/
8-layer, and a via-size correction to match Raspberry Pi's own proven
values — all converged on the same 43–46% pin-escape wall in the
fanout stage, the very first and simplest step of routing. Direct
inspection of the connector footprint found why: the CM5 module's 200
real signal pins sit on a 0.4mm pitch with only a 0.2mm gap between
adjacent pads — smaller than any via this project's fab floor, or even
Raspberry Pi's own board, actually uses. Raspberry Pi's own official
IO Board routes this same connector successfully, but needs 60% more
board area to do it — confirming the constraint is real, not a
Kestrel layout mistake, and that "more area" alone (tested tonight)
does not reproduce their result by itself. **Verdict: adopt the
official CM5 IO Board as the permanent compute carrier. Board 5 is
redefined as a smaller interconnect board that plugs into the IO
Board's 40-pin GPIO header and DSI connector and fans those signals
out to the rest of the radio.**

## 1. What prompted this

`board5-layout-sizing-review.md` (2026-08-28) recommended 6 layers at
100×100mm and flagged "bigger" as a separate, unresolved question,
citing Raspberry Pi's own IO Board needing 62% more area for the same
connector as circumstantial evidence that more area might fix
routability. This review tests that assumption directly, rather than
continuing to infer it from the vendor board's existence alone.

## 2. The steelman: keep building board 5 as a full CM5 carrier

The case for the original approach is real and was taken seriously:

- **Full mechanical control.** Board 5's outline, mounting holes, and
  connector placement are entirely Kestrel's choice, sized and shaped
  to fit the enclosure's own module-grid plan.
- **No dependency on a second purchased subassembly.** One fewer
  vendor product in the BOM, one fewer thing that could go end-of-life
  or change revision under the project.
- **Precedent exists that it's possible.** Raspberry Pi's own board
  proves the same connector *can* be routed on 4 layers — it isn't a
  fundamentally unroutable connector, only a tight one.
- **Avoids "vendor board inside a kit" awkwardness** — every other
  Kestrel board is Kestrel's own design; the IO Board would be the one
  exception (matching the CM5 module itself, which already is exactly
  this kind of exception).

This is a genuine, non-strawman case. It is also the case that has now
been given four real, independent attempts to prove out — not
dismissed on paper.

## 3. The numbers — four real routing attempts, one real connector

All runs used FreeRouting 2.3.0, single-threaded (the multithreaded
optimizer is self-documented as broken), fanout stage only compared
first since it's the simplest, earliest routing step and the one every
later stage depends on:

| Configuration | Board size | Layers | Via size | Pins escaped (fanout) |
|---|---|---|---|---|
| Original | 100×100mm | 4 | 0.5mm dia / 0.3mm drill (project default) | 45.0% |
| Bigger | 120×120mm | 6 | 0.5mm dia / 0.3mm drill | 44.0% |
| More layers | 100×100mm | 8 | 0.5mm dia / 0.3mm drill | 45.8% |
| Via size corrected | 100×100mm | 4 | **0.45mm dia / 0.2mm drill** (Raspberry Pi's own proven value) | 42.6% |

The 120×120mm/6-layer configuration was carried through a full
auto-route attempt (not just fanout) for a complete picture: 109 of
244 nets remained unrouted after three optimizer passes, with the
optimizer itself reporting 0.00% further improvement — a genuine
plateau, not a "just needs more time" result.

None of the three independent levers pulled — board area, layer
count, via size — moved the needle outside a roughly 4-point band. All
four numbers land in the same place because they're all hitting the
same wall: the connector's own pad geometry.

## 4. The real constraint, confirmed by direct inspection

U7 (CM5016064, the CM5 module itself) uses Raspberry Pi's own official
footprint (imported from their KiCad design files, not redrawn by
Kestrel):

- 200 of 204 pins: **0.2mm × 0.7mm pads on a 0.4mm pitch** — a 0.2mm
  gap between adjacent pads.
- This project's fab floor (`verify_board.py`, JLCPCB standard
  service) puts the minimum via diameter this board has ever used at
  0.5mm — more than double the available gap.
- Raspberry Pi's own official IO Board, direct inspection of the real
  file (`hardware/kicad/vendor/cm5io-rev2/CM5IO.kicad_pcb`): 705 vias,
  **all** ordinary through-hole vias (`VIATYPE_THROUGH`), **all**
  0.2mm drill / 0.45mm outer diameter — no blind, buried, or
  microvias anywhere. Confirmed this is not an HDI board.
- Raspberry Pi's board: **160.05mm × 90.05mm**, 4 layers — roughly 60%
  more area than Kestrel's 100×100mm target, at the *same* layer count
  and an *ordinary*, ungated via technology.

Correcting Kestrel's via size to match Raspberry Pi's exact proven
value (test 4 above) did not reproduce their success — escape rate
went slightly down, within noise. This rules out via size alone as the
missing variable. The most likely remaining explanation is Raspberry
Pi's specific *placement* around the connector — how much locally
open, uncommitted board area sits immediately adjacent to it, not
simply the board's total area — which a from-scratch Kestrel layout
would have to independently rediscover with no guarantee of success,
and no way to verify success short of another full layout-and-route
cycle.

## 5. The buildability argument, independent of routability

Even setting the routing wall aside, the official IO Board wins on
this project's own standing rule (CLAUDE.md, "Buildable on a ham's
bench"): QFN/BGA and fine-pitch parts are only acceptable
pre-assembled onto a module the builder plugs in, never hand-soldered
directly — the CM5 module itself is already treated this way. The IO
Board's HDMI connector, USB controller ecosystem, Ethernet magjack,
and ESD arrays are exactly this class of part, and the IO Board
arrives factory-populated. Adopting it doesn't just dodge a routing
problem — it removes real hand-assembly difficulty from the kit,
consistent with a rule this project already applies one level up the
stack.

Cost: the IO Board runs about $20 (already purchased for this project,
per the build log). Board 5 sheds the component cost of the HDMI
connector, USB parts, Ethernet magjack, and ESD components it would
otherwise carry — close to a wash on parts cost, with the assembly-
difficulty reduction as the real win.

## 6. What changes

- **Board 5 is redefined**, not deleted: a smaller interconnect board
  that plugs into the IO Board's 40-pin GPIO header (standard Pi
  pinout — I²S, SPI, UART all available as alternate GPIO functions,
  confirmed present in the vendor schematic) and the DSI connector for
  the display, fanning those signals out to the rest of Kestrel's
  boards.
- **M.2 storage moves to the IO Board's own M.2 Socket M** — already
  present there, one less connector for board 5 to carry.
- **The enclosure's compute-deck floor plan is now sized around the IO
  Board's real, fixed 160.05mm × 90.05mm outline and its own mounting
  hole positions**, not a Kestrel-controlled footprint — this is now
  the actual size driver for that tier of the case, and needs its own
  pass before the enclosure design proceeds further.
- Board 5's schematic sheets for HDMI, USB, Ethernet, and M.2 are
  replaced by a GPIO/DSI interconnect sheet.

## 7. The new noise-isolation question this creates

The project's standing EMC rule — codec stays on the analog side of
the isolation barrier, only digital I²S crosses, "getting this
backwards means the receiver hears the SoC" — governs the board4↔
board5 boundary. That boundary is unchanged by this decision: the
RP2350 still sits on the interconnect board exactly where it always
did, and the SPI/UART link to the CM5 was already a same-side,
digital-to-digital link before this change (board5-carried RP2350 to
board5-carried CM5); it still is now, just crossing a connector
instead of a PCB trace. **No new isolation barrier is needed for that
link.**

The real new risk is different: **the CM5 and its DDR memory now live
on a board Kestrel does not control the layout of, connected back by
an external cable or header run, inside the same enclosure as the
receiver.** Previously, the CM5's high-speed switching noise was
contained by a Kestrel-controlled ground plane directly under the
module and a stock shield can wrapping it on board 5. Neither exists
for a vendor board sitting elsewhere in the chassis. Three concrete
consequences, to be addressed in the enclosure/interconnect detail
pass this decision already calls for:

1. **The IO Board needs its own RF containment**, the same principle
   already applied to the digital/analog split, now needing its own
   compartment boundary — it can no longer rely on board 5's shield
   can, since the CM5 is no longer on board 5.
2. **The GPIO/DSI interconnect run itself is a new radiating path** if
   left as a bare, unshielded ribbon — it carries the RP2350 link
   right past a board doing multi-gigahertz-class switching. Keep the
   run as short as the enclosure allows. **Standing rule (owner
   direction, 2026-08-29): shielded cable on every link, not just
   DSI** — `board5-interconnect-design.md` §6 specifies real, sourced
   shielded parts for all three connectors (3M HF365/40SF for the GPIO
   header, Belden 9534 for the boot/power header, a Molex Premo-Flex-
   class shielded FFC for the display run); a twisted-but-unshielded
   alternative was considered for the GPIO link and dropped in favor
   of the shielded part.
3. **Single-point grounding must extend to the IO Board.** The
   project's existing rule for the board4/board8 tie point (GND and
   AGND joined at exactly one point) needs a matching rule for the
   interconnect board and the IO Board — two separately-grounded PCBs
   with a cable between them is exactly the recipe for a ground loop
   if grounded carelessly at both ends.
4. **Cable management, per the owner's explicit request (2026-08-29):**
   with three shielded cables now running to the IO Board (GPIO,
   boot/power, display) plus whatever reaches the IO Board's own
   native USB-C, USB-A, and Ethernet ports (see §6a — those ports are
   populated on the IO Board itself, not routed through board 5), this
   is a real rat's-nest risk inside an enclosure that already has an
   RF-sensitive receiver in it. Fold into the enclosure/interconnect
   detail pass: group and orient board 5's three connectors so cable
   runs to the IO Board don't cross the receiver's own signal paths;
   plan strain relief and a cable channel or tie-down points rather
   than loose runs; and decide early whether the IO Board's native
   USB/Ethernet ports are reached directly at a rear panel cutout
   (shortest, fewest cables) or extended with additional cabling
   (worse for both clutter and noise) — the shortest-path answer is
   preferred unless enclosure geometry forces otherwise.

### 6a. Feature parity check: does the new design lose anything the
old CM5-direct design had?

Checked directly against the old design's own sheet contents and the
IO Board's real schematic, not assumed — including, critically,
reading the old CM5-direct sheet's real 204-pad footprint pad-by-pad
during the PCB removal pass (§7), not just its global-label list.
That check caught something the earlier schematic-only pass had
missed: the old design also wired a **GPS UART link** (`GPS_TX`,
`GPS_RX`, `GPS_PPS`) straight to CM5 GPIO5/GPIO4/GPIO18 — a real
feature that isn't part of the RP2350 SPI/UART/I2C bundle and would
have been silently dropped had the pad list not been checked. Worse,
`GPS_TX`'s GPIO5 collided with the already-ratified `CM5_HALT_REQ`
pin — a real conflict, not just a missing feature, caught and fixed by
moving `CM5_HALT_REQ` to GPIO7 (`board5-interconnect-design.md` §1,
corrected 2026-08-29). The same pad-list check also turned up an **M.2
Socket-M** the old design carried directly off the CM5's PCIe lanes
(`Bus_M.2_Socket_M`, 2280 form factor) — the IO Board has its own
populated M.2 Socket-M (`PCIe-M2.kicad_sch`), so this one is redundant
rather than lost.

With those two additions, everything the interconnect sheet now
carries — SPI sample-data bus, UART, I2C1, `RP_RUN`, the halt
handshake, boot-strap signals, the GPS UART/PPS link, and the DSI
display link — is verified reaching the CM5 through the new path (§1
of `board5-interconnect-design.md`, ERC-clean). The one board5-level
feature from the old plan that doesn't carry over unchanged is the old
design's own **USB-C gadget/host pair with custom current limiting**
— the IO Board already has its own populated USB-C receptacle
(`USB_C_Receptacle_USB2.0_16P`, OTG-capable — the direct equivalent of
the old gadget/CAT port) and a stacked dual-port USB 3.0 Type-A
connector (`MTCONN_UBAF30-D2011`, 22 pads — two ~11-pin SuperSpeed
ports in one shell, matching the CM5 datasheet's stated 2×USB3+1×USB2
capability exactly) with Raspberry Pi's own ESD protection
(`TPD4EUSB30`) already designed in, plus a populated Gigabit Ethernet
magjack (`MagJack-A70-112-331N126` — the *same* part number board 5's
old design had independently selected) that board 5's old rear-I/O
sheet would otherwise have had to implement from scratch. **Net
effect: no lost function** — Kestrel gets USB (3 ports total: 2×USB3
Type-A, 1×USB-C OTG) and Ethernet for free, pre-protected,
instead of designing them — but the host port changes from USB-C to
USB-A, and reaching these IO-Board-native ports from the enclosure's
rear panel is now a mechanical/cable-routing question (folded into
item 4 above) rather than a board5 layout question.
4. **Screen the CM5's own clock frequencies against the 1.8–54 MHz
   receive passband** before finalizing shielding and enclosure
   placement — see §7a.

None of this is a reason to reverse the decision — it is real,
addressable interconnect and enclosure engineering, the same category
of problem the isolation-barrier review already solved once for the
board4/board5 boundary. It is called out here so it doesn't get
silently dropped between "decided" and "laid out."

### 7a. Clock-frequency screening against the receive passband

Prompted by the HF Signals zBitx precedent in §7's research (a real
shipped Pi-based transceiver whose only in-band interference turned
out to be a clock harmonic, not general digital hash — found by
measurement, fixed by frequency planning, not shielding). The question
asked here: does any CM5 clock or a plausible sub-multiple of one land
inside 1.8–54 MHz? Checked against Raspberry Pi's own official CM5
datasheet (`RP-008180-DS-7-cm5-datasheet.pdf`, fetched from
`pip-assets.raspberrypi.com`), not assumed from general Pi knowledge.

**Confirmed, explicit clock values in the datasheet:**

| Source | Frequency | Where documented |
|---|---|---|
| BCM2712 CPU (quad Cortex-A76) | 2.4 GHz | §1 feature summary |
| LPDDR4x SDRAM | 4267 MT/s effective | §1 feature summary |
| PCIe Gen 2 reference clock (`PCIe_CLK_P`/`PCIe_CLK_N`) | 100 MHz | Pin table, p.21 |
| Gigabit Ethernet PHY | integrated, IEEE 1588; no frequency stated | §1 feature summary |
| HDMI0/HDMI1 pixel clocks | video-mode-dependent, no fixed value | Pin table, p.22–23 |

None of the CPU, DDR, or PCIe fundamentals fall in-band — they're all
far above 54 MHz, and a fundamental's harmonics only go *up*, so
reaching the HF range from any of them requires a *division*, not a
multiplication. That makes the 100 MHz PCIe reference the one worth
flagging: a common, unremarkable board-design pattern is to derive a
slower clock for some other peripheral by dividing a reference that's
already on the board, and a divide-by-2 (50 MHz) or divide-by-4
(25 MHz) tap would land right at the top edge of the 6 m band or in
the middle of the 10 m/6 m region. **This is a plausible risk, not a
documented one** — nothing in the public datasheet says such a divided
tap exists on the CM5 or the IO Board, and a real Gigabit Ethernet PHY
commonly runs its own reference near 25 MHz or 125 MHz by industry
convention, which would independently point at the same 50 MHz
neighborhood if it does. Both are inferences from common practice, not
confirmed facts.

**What is genuinely unknown, and stays unknown from a datasheet
alone:** the SoC's own internal reference crystal/PLL frequency is not
published anywhere in the 38-page document — a keyword sweep for
"crystal," "oscillator," and "reference clock" across every page
returned zero hits. That is expected for a sealed module (Raspberry Pi
doesn't need to tell a carrier-board designer this, and normally
wouldn't), but it means Kestrel cannot rule anything in or out from
paper alone.

**The resolution path is the same one this project already committed
to for RF verification generally**: a real spectrum sweep from 1.8 to
54 MHz with a tinySA-class analyzer, once board 5 and the IO Board
exist, comparing the CM5 idle against the CM5 under DDR/PCIe/Ethernet
load — exactly the empirical method that found HF Signals' real spur
(they did not find it in a datasheet either). Add this sweep to the
bring-up test plan; do not treat the absence of a documented in-band
clock as clearance.

## 8. Verdict

**Adopt the official CM5 IO Board.** The alternative was not dismissed
on paper — it was given four independent, real routing attempts across
board size, layer count, and via size, all converging on the same
wall, root-caused to real, immovable connector geometry that Raspberry
Pi's own engineers needed 60% more board area (not more layers, not
smaller vias) to solve. Re-deriving their specific solution from
scratch, with no guarantee of success and no way to verify success
short of another full layout cycle, was judged not worth the risk
against a $20, already-purchased, factory-tested part that also
improves kit buildability.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-29 | First edition. Four-configuration routing comparison, real connector/via geometry from direct file inspection, buildability argument, verdict: adopt the official CM5 IO Board. |
| 0.2 | 2026-08-29 | Added §7: the new noise-isolation question this decision creates (the existing board4/board5 barrier is unaffected, but the CM5 now lives on a vendor board Kestrel doesn't control the layout of, connected by an external cable, inside the same enclosure as the receiver) — IO Board RF containment, shielded interconnect, and single-point grounding to the IO Board named as the three concrete follow-ups for the enclosure/interconnect detail pass. |
| 0.3 | 2026-08-29 | Added §7a: checked the CM5's real, documented clock frequencies (2.4 GHz CPU, LPDDR4x-4267, 100 MHz PCIe reference — all confirmed from the official Raspberry Pi CM5 datasheet) against Kestrel's 1.8-54 MHz passband. No documented fundamental lands in-band; flagged a plausible (not confirmed) risk that a divided PCIe-clock tap or the Gigabit Ethernet PHY's own reference could land near 50 MHz. The SoC's internal reference crystal is not published anywhere in the datasheet — genuinely unknown from paper, resolvable only by a real spectrum sweep once hardware exists, per the HF Signals zBitx precedent (their in-band spur was found by measurement, not documentation). |
| 0.4 | 2026-08-29 | Made shielded cable the standing rule for all three board5-to-IO-Board links, not just DSI, per explicit owner direction — updated §7 item 2. Added §7 item 4 (cable management) per explicit owner request. Added §6a: a direct feature-parity check against the old CM5-direct design, confirmed from both schematics — no lost function; the IO Board's own populated USB-C, USB-A, and Gigabit Ethernet ports (with Raspberry Pi's own ESD protection already designed in) replace what board 5's old rear-I/O sheet would have had to build from scratch, at the cost of USB-C host becoming USB-A host. |
| 0.5 | 2026-08-30 | Updated §6a with two findings from actually inspecting the old CM5-direct sheet's real 204-pad list during PCB layout (not just its schematic labels): a GPS UART link (`GPS_TX`/`GPS_RX`/`GPS_PPS`) that no earlier pass had found and that collided with an already-ratified GPIO — caught and fixed, see `board5-interconnect-design.md` §1 rev 0.5 — and a redundant M.2 Socket-M the IO Board already provides natively. Also confirmed the exact USB port count from the IO Board's real footprint (`MTCONN_UBAF30-D2011`, a stacked dual-port USB3 Type-A shell — 2×USB3 + 1×USB-C OTG, matching the CM5 datasheet exactly) rather than estimating it. |
