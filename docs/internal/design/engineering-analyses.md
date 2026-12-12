# Engineering Analyses: Heat, Cleanliness, Survival, Power, and Compliance

*Six analyses the noise work surfaced as missing: the thermal design and
its collision with the enclosure recommendation, a transmit-cleanliness
test the V-protocol lacks, the antenna port's survival story, the real
power environment of a field radio, the field-update failure mode, and
the radio-frequency exposure evaluation the license requires. August 2026.*

## In a nutshell

The thermal analysis is the load-bearing one: it reconciles a
contradiction today's own decisions created (a recommended enclosure
with no heatsink, on a radio that must shed ~100 W), and its output —
real dimensions with heat accounted for — is exactly what the enclosure
quote was already waiting on. The answer is a **bought extruded
heatsink bolted to the rear or side of the Par-Metal box, with the fan
and fins outside the shielded volume**, sized here with worked numbers,
plus a **graceful three-step power foldback** policy on the RP2350 to
replace "hard trip mid-transmission" as the only thermal response. The
other five analyses each close a gap in one page or three: a **V6
transmit-cleanliness test** (the existing V-tests measure the radio
annoying itself; nothing measured it annoying the neighbors), an
**antenna-port protection chain** (static bleed → gas-discharge tube →
receive-path limiter, each at a stated place in the chain), a **power
environment specification** (11.0–15.0 V operating, load-dump survival,
brownout behavior, and a computed receive-power budget: roughly 14
hours on a common 20 Ah field battery), an **A/B field-update scheme**
(a design decision that is nearly free now and miserable to retrofit),
and the **FCC station-evaluation note** the operating manual owes its
reader at 100 W.

## 1. Thermal design: where 100 watts actually goes

### 1.1 The heat inventory

Worst case, key-down at full power:

| Source | Dissipation | Basis |
|---|---|---|
| PA at 100 W out, ~50% drain efficiency | ~100 W | The architecture study's own figure; class AB push-pull at 13.8 V |
| Driver stages | ~5–8 W | Typical two-stage lineup ahead of a 100 W final |
| CM5 + display + digital island | ~8–15 W | Continuous, transmit or receive |
| Board 8 conversion losses | ~3–5 W | Switchers at ~90% over ~25 W of digital load, plus LDO drop on analog rails |
| **Total, transmit** | **~115–130 W** | |
| Total, receive | ~12–20 W | Digital island + analog rails only |

Two immediate structural facts. First, **the PA is ~85% of the problem**
— the digital island's heat is real but an order smaller, and air
moving for the PA removes it incidentally. Second, the receive-side
15-ish watts is *continuous* and lives inside the sealed shielded
volume — it sets the enclosure's convection floor, not the fan's size.

### 1.2 The junction budget, worked

For a push-pull pair sharing ~100 W of PA dissipation (~50 W per
device), using RD100HHF1-class limits (150 °C max channel; the analysis
holds for any similar flanged device — the specific part is board 1's
question):

- Junction-to-case for a flanged 100 W-class part: ~1.0 °C/W →
  50 °C rise at 50 W per device.
- Case-to-sink through a properly mounted flange (thermal compound,
  correct torque): ~0.2 °C/W → 10 °C.
- Targeting channels at ≤ 125 °C (a 25 °C engineering margin below
  max) in 40 °C ambient — a closed vehicle in summer, the honest field
  case: the **sink-to-ambient allowance is (125 − 50 − 10 − 40) = 25 °C
  at 100 W, i.e. ≤ 0.25 °C/W** for the heatsink with airflow.

That number decides the architecture. 0.25 °C/W is **not achievable
with natural convection at hobby size** (a natural-convection extrusion
at that rating is the size of the whole radio); it is **routinely
achievable with a modest extrusion plus forced air**. Conclusion: the
fan is structural, not optional — which the architecture study already
assumed ("needs a real heatsink, forced air, and duty-cycle derating"),
now with the number that proves it.

### 1.3 Airflow, worked

Moving 130 W with a 20 °C air temperature rise needs roughly
1.76 × 130 / 20 ≈ **11–12 CFM of air actually through the fins** —
comfortably inside one quiet 60–80 mm fan's territory (rated 20–40 CFM,
derated by back-pressure). Design consequences:

- **One fan suffices**, mounted on the heatsink outside the shielded
  volume (already the EMC design's plan — only DC and tach penetrate).
- Specify the fan for **static pressure**, not just CFM — fins are a
  restriction, and a high-CFM/low-pressure fan stalls against them.
- **Temperature-controlled, off at receive.** The receive-side ~15 W
  moves by convection through the chassis skin; the fan exists for
  transmit. This matters doubly here because fan PWM noise is already
  on the EMC watch list (E4) — a fan that is off during receive is a
  fan that cannot put birdies in the receiver.

### 1.4 Reconciling the enclosure recommendation

The Par-Metal Create-A-Size box has flat panels and no fins. The
resolution is the classic one, and it is buildability-clean:

**Bolt a stock extruded heatsink to the box's rear (or side) exterior,
with the PA's sub-enclosure floor forming the thermal interface through
the panel.** The PA compartment (Zone P) already bolts to "the chassis
heatsink" in the EMC design's language — this analysis makes it
literal: the PA devices' flanges bolt through (or to a spreader plate
against) the enclosure panel, and the finned extrusion rides the other
side of that same panel, fan on the fins, everything outside the
shield. Stock extrusions in the 0.2–0.3 °C/W-with-air class are
catalog items (Heatsink USA, Wakefield, Aavid profiles) sold cut to
length — a bought part, no fabrication beyond drilled holes.

> **IMPORTANT:** This adds a requirement to the Par-Metal order that
> did not exist this morning: the panel carrying the heatsink must be
> specified thick enough to take tapped mounting holes and flat enough
> for a thermal interface — or the design uses through-bolts and a
> spreader plate, which any panel tolerates. Either way, the enclosure
> quote now includes the heatsink's mounting geometry, which is exactly
> why the thermal analysis had to precede the quote.

The Modushop fallback resolves the same requirement differently — its
integral side heatsinks *are* the extrusion — at the cost of the
anodized-seam discipline already documented. Both paths are open; the
thermal requirement is now stated so either quote can be checked
against it.

### 1.5 Duty cycle: the derate curve, proposed

Key-down at 100 W is bounded by the 0.25 °C/W budget above. The modes
differ enormously in what they actually ask:

| Mode | Duty | Effective continuous dissipation at 100 W nominal |
|---|---|---|
| CW | ~40–50% keyed | ~50 W — easy |
| SSB voice | ~20–30% average | ~30 W — easy |
| FT8 | 12.6 s of every 15 s ≈ 84% | ~85 W, for hours — the sizing case |
| RTTY/JS8/digital voice | up to 100% keyed | 100 W continuous — the limit case |

The proposal, replacing "hard over-temperature trip" as the only
response:

- **Rated: 100 W key-down**, any mode, within the thermal budget above
  — the radio is *designed* for its nameplate, not derated on paper.
- **Graceful foldback, owned by the RP2350** (it already owns the
  temperature telemetry and the trip latch): at a sink-temperature
  threshold, output folds to 50 W; at a second threshold, to 25 W; the
  existing hard trip remains as the final backstop. Foldback is
  telemetry-visible and logged, never silent.
- **No mode-based derating table for the operator to remember.** The
  radio measures; the operator sees a temperature bar and a foldback
  indicator. A published "50 W on FT8" number in the manual is a
  *courtesy expectation*, not a rule the operator enforces — the
  firmware enforces reality.

This is the "graceful power foldback rather than a hard trip
mid-transmission" item from the digital-modes assessment (build log
entry (f)), now specified.

## 2. V6: transmit cleanliness — measuring the radio's manners

V1–V5 all measure self-interference. Nothing in the protocol measures
what the radio puts on the air, and the license makes that the
operator's problem: FCC Part 97 requires spurious emissions from an HF
transmitter at or below −43 dB relative to mean power (for equipment
of this power class). The T41-lineage LPFs are designed to meet this —
*designed* is not *measured*, and this project's whole verification
ethos is that the difference matters.

**V6 — Transmit spectral survey.** Per band, at rated power into the
dummy load, through a proper power tap:

- **Setup:** a directional coupler or resistive tap (−40 dB class)
  followed by fixed attenuators sized so the spectrum analyzer input
  sees ≤ −20 dBm. The tinySA-class analyzer already in the bench kit
  (open item 9) covers this with one honest caveat: its own dynamic
  range (~70 dB usable) sits close to the −43 dBc requirement, so
  **measuring near the limit requires the harmonic-notch trick**
  (a coax-stub notch on the fundamental ahead of the analyzer to lift
  the harmonics out of the analyzer's floor) — a $5 length of coax and
  a documented procedure, not new equipment.
- **Measured per band:** 2nd and 3rd harmonic (the LPF's report card),
  worst other spur, and the noise floor ±100 kHz around the carrier
  (composite noise skirts — this is where the Rev B phase-noise story
  will eventually show up, so baseline it in Rev A).
- **Two-tone IMD on SSB** (audio two-tone into the microphone path,
  which needs no extra RF hardware): third-order products relative to
  PEP, recorded per band. Not a legal limit at this power — a quality
  ledger, and the *regression test for the digital-modes linearity
  discipline* (entry (f)): the same measurement at the FT8 drive
  setting proves the "no ALC overshoot" rule is being met.
- **CW key-click check:** transmit a string of dits, record the
  occupied bandwidth on a waterfall (the radio's own second receiver, or
  any SDR dongle, suffices). Acceptance: energy 500 Hz off the carrier
  falls at least 40 dB — the practical "no clicks" bar. This closes the
  loop on the RP2350 keyer's envelope shaping, which no current test
  exercises.
- **When:** first light on each band, after any LPF or PA change, and
  once at the derated FT8 setting. Results ledger joins V1's in
  `docs/internal/audit/`.

## 3. The antenna port: survival before performance

The port faces three distinct threats, each with its own protection
element, in order from the connector inward:

1. **Static accumulation** (a portable antenna in wind, charged
   precipitation): a **bleed resistor** (100 kΩ, 2 W, from center to
   chassis) permanently across the port. Costs nothing, drains the
   slow charge that otherwise builds until something snaps. The radio
   currently has no DC path to ground at the port when the T/R relay
   sits in receive — this fixes that.
2. **Fast high-energy events** (nearby strike ingress — not a direct
   hit, which no radio survives): a **gas-discharge tube** (GDT,
   ~350 V class for a 100 W transmitter — it must not fire on the
   radio's own ~200 V peak envelope at mismatch) from center to
   chassis at the connector, before anything else. GDTs are slow
   (hundreds of ns) and crude; their job is dumping the bulk energy so
   downstream stages only see the leakage.
3. **Strong-signal and residual-transient protection for the receive
   path**: after the T/R relay, ahead of the attenuator and band-pass
   filters, a **receive limiter** — back-to-back PIN or switching
   diodes with a series resistance sized so the limiter engages around
   +10 dBm and survives the worst case: **the Field Day scenario**. A
   companion station's 100 W transmitter 30 m away delivers on the
   order of +10 to +20 dBm into a resonant antenna on the same band —
   arithmetic any multi-transmitter operation lives with. The limiter
   must absorb that continuously without damage, and the design must
   accept the intermodulation cost of a limiter only when driven —
   silent below its threshold.

Two explicit non-goals keep this honest: a direct strike is a
disconnect-the-feedline problem, stated as such in the manual; and the
transmit path is *not* protected by any of this — the PA's own SWR
foldback (already in the trip system) is its protection. The chain
above rides the receive side only, plus the always-connected bleed and
GDT.

The parts land on **board 2's territory** (LPF/SWR/T/R, where the port
already lives). Added to the parts-list ledger; the limiter's exact
topology (PIN vs. switching diodes, threshold) is a board 2 detail-pass
question, opened as such rather than decided here.

## 4. The power environment: what "13.8 V" actually means in the field

### 4.1 The specification the design was missing

Proposed operating envelope, to be adopted as board 8 requirements:

| Parameter | Value | Why |
|---|---|---|
| Full-performance range | **11.5–15.0 V** | LiFePO4 field battery from ~20% charge through absorption-charging voltage; regulated 13.8 V supplies ±5% |
| Reduced-performance range | 10.5–11.5 V | Radio stays alive, PA folds back (output ∝ V², a 12 V sag alone costs ~1.5 dB); clean CM5 shutdown threshold at 10.5 V |
| Survive without damage | 0–18 V continuous, **40 V transient** | Reverse polarity already handled by the FET; 18 V covers a misadjusted linear supply; 40 V covers vehicle load dump |
| Transmit current, worst case | ~23 A at 100 W (already on record) | Sets wiring, Powerpole, and sag arithmetic below |

### 4.2 Vehicle electrics, specifically

A "vehicle dash" radio (the display design's own words) lives with
alternator whine (conducted ripple at rotation harmonics — the V5
conducted-emissions test now runs *both directions*: the existing
emission measurement, plus an immunity check with ripple injected),
voltage sag during 23 A transmit peaks (2 m of 12 AWG round trip is
~65 mΩ → **1.5 V lost at peak current** — the manual owes the operator
the wire-gauge table that makes this arithmetic visible), and **load
dump** (the 40 V transient above): board 8's protection gains a
requirement that the over-voltage path absorb or crowbar a 40 V/400 ms
class event, which at this current level means a properly rated TVS
plus the existing over-voltage cutoff, not just a small clamp.

### 4.3 The brownout story

What happens when the rail sags below spec mid-transmit is currently
undefined. Proposed, consistent with the determinism boundary:

- **The RP2350 and the protection layer ride through anything above
  6 V** (its own regulator's floor is low; specify and verify) — trips
  and sequencing never depend on the rail being healthy.
- **The supervisor (board 8) signals the CM5 at 11.0 V falling**, and
  the CM5 begins a clean state-save; at 10.5 V the supervisor executes
  the existing shutdown handshake. This reuses the already-designed
  button-initiated shutdown path — the trigger is a voltage comparator
  instead of a button, and the sequencing already exists.
- **Bulk holdup on the digital rail** sized so a 100 ms sag (the
  transmit-onset case with a weak battery) does not reach the CM5 at
  all: a computed board 8 line item, not a hope.

### 4.4 The receive-power budget — the field number nobody computed

Receive draw, from the thermal inventory's continuous loads: digital
island ~8–15 W, analog rails ~3–4 W, display ~3–5 W at field
brightness → call it **13–20 W, ~1.1–1.6 A at 12.8 V**. Against the
common field battery (20 Ah LiFePO4, ~256 Wh usable):

- **Receive only: ~13–18 hours.** A full field day of listening on one
  battery, with margin.
- **FT8 at 50 W (folded per §1.5), typical 50% TX slot ratio:** TX
  slots draw ~11 A; averaged with receive slots ≈ 6 A → **~3.5–4
  hours of continuous operating.** A 100 Ah battery quintuples that.
- The honest comparison: a commercial rig receives at ~0.8–1 A. The
  CM5 architecture pays roughly 0.5 A extra for its compute — that is
  the price of the platform, it should be *stated* in the manual
  rather than discovered, and the display-off/backlight-down receive
  mode (the UI already contemplates field ergonomics) is worth a
  measured line item in the eventual power ledger: the display is
  ~25% of receive draw.

## 5. Field updates: the radio must be unbrickable

A field radio loses power mid-everything, including mid-update. The
scheme, adopted as a software-architecture decision now (implementation
is post-first-light, but the partition layout is day-one):

- **A/B root filesystems with boot-attempt fallback.** The Pi 5
  family's firmware supports a tryboot mechanism natively: an update
  writes the *inactive* partition, marks it for one trial boot, and
  only a successful boot commits it. A failed update — power loss,
  corrupt image, bad kernel — falls back to the untouched partition
  automatically. No JTAG, no reflash jig, no bricked radio in a field
  where the flashing workstation is 200 miles away.
- **Configuration and calibration live outside both roots** in a
  separate small partition, journaled writes only — an update never
  touches calibration, and a rollback never loses the operator's
  settings.
- **The RP2350's firmware updates through the CM5** with the same
  discipline: dual-bank flash layout, checksum before switch, the old
  image retained. The RP2350 must remain able to run the protection
  layer on the old image if the new one fails its checksum — the
  determinism boundary applies to updates too.
- **Recovery floor:** the eMMC-flash-jig path (CM5 IO Board, already
  on the buy list) remains the bench-recovery route of last resort;
  the design goal is that no field failure ever requires it.

## 6. RF exposure: the evaluation the license already requires

Since 2021, FCC rules require every amateur station to *perform* an RF
exposure evaluation (the old categorical exemptions are gone). A 100 W
HF radio sold as a kit owes its builder the worksheet: the operating
manual gets a page with the standard FCC OET Bulletin 65 method —
frequency, power, mode duty cycle, antenna gain and distance → minimum
safe distances for controlled/uncontrolled environments — pre-computed
for typical wire and vertical antennas at this power class. Worst case
on HF lands at 10 m (highest HF frequency = lowest MPE threshold):
compliance distances are single-digit meters at 100 W with typical
antennas — easily met, but *documented*, which is the legal
requirement. One table, one page, written once. Flagged for the
documentation inventory as an operating-manual section; no hardware
consequence.

## 7. What changes in the design record

1. **Thermal**: the bolted-extrusion architecture and 0.25 °C/W budget
   join Chapter 7's enclosure section and the Par-Metal quote
   requirements; the three-step foldback policy joins the RP2350
   firmware chapter; E4 (fan) gains the off-at-receive requirement.
2. **V6** joins the verification protocol; its ledger joins V1's.
3. **Antenna-port protection chain** (bleed, GDT, receive limiter)
   joins board 2's scope with a new open question for limiter detail.
4. **Power environment spec** (§4.1 table, load dump, brownout
   thresholds, holdup) joins board 8's chapter; V5 gains the immunity
   direction; the receive-power budget joins the manual's obligations.
5. **A/B update scheme** joins the software chapter as a decided
   partition-layout constraint.
6. **RF exposure page** joins the documentation inventory.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-18 | First edition: thermal design (reconciling the enclosure recommendation with the 100 W dissipation requirement), V6 transmit-cleanliness protocol, antenna-port protection chain, power-environment specification with the computed receive budget, A/B field-update scheme, RF exposure note. |
