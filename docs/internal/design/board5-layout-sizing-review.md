# Board 5 Sizing and Layer-Count Review

*Adversarial review of two related, load-bearing questions raised
during the layout session: should board 5 grow past the 100 × 100 mm
module grid, and should it move from 4 to 6 copper layers. Real fab
quotes gathered live from JLCPCB and PCBWay (2026-08-28), qty 5, both
vendors' standard (non-express) turnaround. August 2026.*

**In a nutshell:** going to 6 layers at the *same* 100 × 100 mm size is
a clear, low-cost, high-value change — a few dollars per board, real
noise-isolation benefit, zero impact on the enclosure's module grid.
Going *bigger* is a different, more consequential decision: it doesn't
fix the actual routing bottleneck (the CM5 connector's pin count is
fixed regardless of board size — Raspberry Pi's own reference IO board
proves 4 layers routes it fine, they just used 62% more board area to
do it) and it breaks the documented 100 × 100 mm grid shared by boards
2–8, which the architecture study ties to enclosure stacking. **Recommendation: adopt 6 layers now; treat "bigger" as a separate
question that needs an enclosure-impact pass before deciding, not a
reflex response to a hard routing session.**

## 1. What prompted this

Board 5's general signal routing (attempted 2026-08-28) succeeded on
only 42 of ~124 remaining nets, including outright failures on major
power rails, before being reverted to a clean pre-routing state. Two
questions followed: would more board area fix it, and would more
layers help the noise-isolation goals that are this project's founding
motivation, independent of routability.

## 2. The vendor precedent (checked, not assumed)

Raspberry Pi's own CM5 IO Board design files (already in this repo at
`hardware/kicad/vendor/cm5io-rev2/`, downloaded for board 5's schematic
work) were checked directly:

| | Kestrel board 5 | Raspberry Pi CM5 IO Board (official) |
|---|---|---|
| Layers | 4 | **4** (F.Cu / In1.Cu / In2.Cu / B.Cu — confirmed from the file) |
| Board size | 100 × 100 mm | **162.5 × 92.5 mm** (confirmed from the file) — ~62% more area |
| Same connector? | Yes | Yes — the same two 100-pin CM5 connectors |
| Extra circuitry sharing the board | Isolated supply, RP2350 link, GPS/RTC, front-panel + DSI FFCs, data/amp-key jacks | None — it's just the base IO board |

This is the load-bearing fact: **4 layers is proven sufficient for
this exact connector's full signal load** (USB3, Gigabit Ethernet,
HDMI, PCIe) by the people who designed the chip. They didn't need 6
layers — they used more room, and they didn't have to fit everything
Kestrel adds on top. That points the *routability* fix toward area,
not layer count — but says nothing about noise, which is a separate
question answered in §4.

## 3. Real fab quotes (2026-08-28, qty 5, standard turnaround, both vendors' base FR-4/1oz/ENIG-class defaults)

| Scenario | JLCPCB | PCBWay |
|---|---|---|
| 100×100 mm, 4 layers (current) | **$7.00** | **$25.97** |
| 100×100 mm, 6 layers | **$31.00** (+$24) | **$99.04** (+$73) |
| 120×120 mm, 4 layers | **$33.90** (+$27, mostly a flat $25 over-size engineering fee) | **$81.61** (+$56) |
| 120×120 mm, 6 layers | **$42.30** (+$35) | **$174.69** (+$149) |

(Shipping is a near-fixed ~$26–29 per order regardless of scenario, so
excluded from the deltas above; a fresh quote should be pulled at
order time since these are indicative, not locked.)

Two things stand out:
- **JLCPCB is dramatically cheaper across the board** for this stackup
  (already the one board 5's design rules target — JLC04161H-7628) —
  3 to 4× cheaper at every tier. There's no reason to consider PCBWay
  for this build unless a JLCPCB-specific problem shows up later.
- **In absolute terms, none of this is real money at qty 5.** Even the
  most expensive JLCPCB cell ($42.30 for 5 boards, $8.46/board) is
  trivial next to a single CM5 module. The fab-cost delta should not
  be the deciding factor here — the engineering outcome should.

## 4. US-based fab option (checked on request)

Real US-manufactured houses exist: **OSH Park** (Oregon), **Advanced
Circuits** (Colorado), **Sunstone Circuits** (Oregon), **Bay Area
Circuits** (California) — the last three are full production houses
(ITAR-registered, configurable instant quotes) serving a different
market than hobbyist prototyping, generally priced at or above OSH
Park for small runs. OSH Park's pricing is transparent and unambiguous
(published per-square-inch rate, no config maze, no surprise fees):

| Scenario | OSH Park (3 copies, always) |
|---|---|
| 100×100 mm (15.5 in²), 4 layer | 15.5 × $10 = **$155.00** (~$51.67/board) |
| 100×100 mm (15.5 in²), 6 layer | 15.5 × $15 = **$232.50** (~$77.50/board) |
| 120×120 mm (22.3 in²), 4 layer | 22.3 × $10 = **$223.20** (~$74.40/board) |
| 120×120 mm (22.3 in²), 6 layer | 22.3 × $15 = **$334.80** (~$111.60/board) |

Boards ship "Made in the USA," 9–14 days, no import/customs step. The
honest read: OSH Park is roughly **5–10× JLCPCB's price** at these
sizes, and it comes bundled in fixed lots of 3 rather than a
choosable quantity. It's a legitimate option if US manufacturing,
simplicity, or avoiding an overseas shipment matters enough to pay
for it — not if minimizing prototype cost does. Given qty 5 of a
$7–42 JLCPCB order is already a rounding error against the rest of
this board's BOM, "US-made" is a values choice available at a known,
bounded premium, not a cost-driven one.

## 5. Does 6 layers help noise isolation? (yes, and it's the more relevant lever)

A signal trace's radiated emission and susceptibility scale with how
good its return-current path is. On a 4-layer board where an outer
layer carries a mix of signal traces and switching-regulator copper
(as board 8's F.Cu already does for the 23 A path, and as board 5's
outer layers would for its own power distribution), a nearby signal
trace does not always have a solid, unbroken reference plane directly
adjacent to it — the return current has to detour, and that detour is
exactly what turns a trace into a small antenna and a coupling path.

Six layers let every signal layer sit directly next to a dedicated,
continuous ground or power plane, shrinking that loop area at the
source. This is a bigger deal for a receiver-sensitive design than for
a typical digital board, and it is squarely aligned with Kestrel's
founding motivation — the T41's own compute-side noise bleeding into
the receiver is the failure mode this addresses. It is **additive** to
the star-ground, shield-can, and isolation-barrier work already
designed in; it does not replace any of it.

This benefit is independent of board size — it would apply whether
board 5 stays 100×100 or grows.

## 6. What "bigger" costs beyond dollars

100 × 100 mm is not arbitrary: it's the documented module grid for
boards 2 through 8 (`kestrel-strategy.md`, the Chapter 7 floor-plan
estimate), tied to how the boards physically stack inside the
enclosure. Resizing board 5 alone:

- Breaks that grid for one board only, with unassessed knock-on
  effects on the enclosure's floor plan and inter-board stacking.
- Does not, by itself, fix the CM5 connector's pin density (§2) — the
  vendor precedent shows the *combination* of more area is what let
  them stay at 4 layers, not a magic property of bigger boards.
- Has not been checked against the enclosure design, which per the
  project's own decision-audit discipline should happen *before*
  changing a shared mechanical convention, not after.

Going to 6 layers has none of these costs — it is a board-5-local
decision (board 8 already carries its own independent layer/copper
spec, so there's no cross-board coupling to worry about there either).

## 7. Recommendation

1. **Adopt 6 layers for board 5 now.** Low cost ($24 for 5 boards at
   JLCPCB), real and relevant noise-isolation benefit, no mechanical
   side effects, no grid violation. This should also meaningfully help
   routability on its own, independent of area, since more layers mean
   the outer layers no longer have to double as both signal and
   ground-stitching real estate.
2. **Treat "bigger than 100×100" as a separate, still-open question**
   that needs an enclosure-impact pass (does the floor plan tolerate
   one oversized board? does inter-board stacking still work?) before
   deciding — not a decision to make under routing-session pressure.
   If the enclosure review clears it, 120×120 stays a live option
   layered on top of the 6-layer decision, not instead of it.
3. **Re-attempt board 5's routing at 6 layers before spending more
   effort on the sizing question** — it may turn out that the extra
   reference planes alone resolve enough of the congestion that "bigger"
   never needs deciding at all.

## 8. Decision (2026-08-29)

**The owner adopted the 6-layer recommendation** ("i like the extra
noise isolation and think it's worth it"), leaving the size question
to be answered empirically by re-attempting the routing at 6 layers.
Implementation facts recorded at conversion time:

- Target stackup: **JLC06161H-7628** (JLCPCB's 6-layer 1.6 mm
  default), verified from their published stackup table. Its outer
  prepreg is the same 0.2104 mm 7628 as the 4-layer JLC04161H-7628
  the design rules were derived against — so the computed
  differential-pair geometry (90 Ω 0.268/0.15, 100 Ω 0.245/0.20,
  85 Ω 0.300/0.15) carries over unchanged.
- Layer assignment, following JLCPCB's own recommended
  SIG/GND/PWR/SIG/GND/SIG topology: F.Cu signal (existing GND pour
  retained), In1 solid GND plane, In2 +13V8_DIG power plane (the
  board-8 precedent), In3 free routing layer, In4 second solid GND
  plane, B.Cu signal. The GND/GND_ISO isolation split and its moat
  are mirrored onto both new ground planes, so the galvanic barrier
  survives on every copper layer.
- A checked side-benefit: JLCPCB includes **free via-in-pad** on
  6-layer orders.
- Material choice was checked as a possible third lever and ruled
  out: FR-4 TG grades don't change routability or noise; Rogers/PTFE
  serves tuned GHz RF (boards 3/4 territory), not a digital carrier;
  aluminum/copper-core aren't 6-layer options at all.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-28 | First edition. Vendor CM5IO board layer count and size verified directly from its design files; JLCPCB and PCBWay quotes gathered live for all four scenarios at qty 5; OSH Park added as the US-manufactured option, computed from its published per-square-inch rates. |
| 0.2 | 2026-08-29 | Decision recorded: 6 layers adopted by the owner. Conversion facts added (JLC06161H-7628 stackup verified — same outer prepreg, impedance geometry unchanged; plane assignment; moat mirrored to inner planes; material-choice lever checked and ruled out). Size question deferred to the empirical 6-layer routing attempt. |
