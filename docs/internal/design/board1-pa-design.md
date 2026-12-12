# Board 1 — 100 W Power Amplifier Design

*The design that existed only as "evaluate Bill's board first" — drafted
now that the K9HZ 100 W module's availability is in doubt. Topology,
transformers, bias, protection integration with the RP2350, the thermal
tie-in, and the honest 6 m question; device selection explicitly gated
on a live availability verification. Rev 0.1 draft. August 2026.*

## In a nutshell

Kestrel had no PA design of its own on purpose: the build strategy said
evaluate the K9HZ 100 W module before designing from scratch, and the
board order rode on that plan. With that module's availability now in
doubt, this document starts the from-scratch half — as an
**architecture**, not a schematic: a 13.8 V push-pull class AB final
with a two-stage driver lineup, conventional broadband transmission-line
transformers, RP2350-owned bias and protection (the same determinism
argument as everything else on that side of the boundary), and the
thermal interface the engineering analyses just sized. Rev 0.1 deliberately left the final
transistor unnamed pending a live sourcing verification — memory and
forum lore are not sources, and the obvious part carried years of
end-of-life and counterfeit questions. **Rev 0.2 folds the verified
results in and selects a push-pull pair of Mitsubishi RD70HVF1C**:
officially Active, genuinely stocked, in-spec at 50 MHz — which closes
the 6 m question in the best direction (full power, 160 m–6 m, no
derate) — and carrying the strongest service precedent available: it is
the device the IC-7300 uses for precisely this job. The RD100HHF1C
stays documented as the HF-only alternate.

## 1. What board 1 is, and is not

Per the architecture study's board set: board 1 is the **100 W power
amplifier module** — RF in from the exciter at low level, RF out to
board 2 (LPF/SWR/T/R), DC in at 13.8 V/23 A, bias and telemetry to the
RP2350. It lives in Zone P (the shielded power compartment) bolted to
the chassis heatsink per the EMC design, now made literal by the
engineering analyses' thermal section: device flanges to the panel,
bought extrusion outside it.

Not in scope here: the LPF bank, SWR bridge, and T/R switching (board
2's job — the PA sees only its own output port), and the exciter (board
4 generates the transmit signal; board 1 only amplifies).

### The power level, reaffirmed — and the growth path named (2026-08-26)

The owner asked directly whether the amplifier should be 200 or 400 W
instead. Dissected and answered: **100 W internal stands.** The gain on
offer is +3 dB (half an S-unit) at 200 W or +6 dB at 400 W, against: a
supply architecture that breaks past 30 A at 13.8 V (and the portable
premise with it), device physics that turns exotic below one ohm of
load impedance (there is a reason no mainstream 200 W mobile-voltage
radio exists), every downstream rating re-opened (board 2's filter
cores and relays, board 9's tuner lineage, the PIN-diode stack, the
bench power tap), doubled dissipation, and three decibels shaved off
every electromagnetic-compatibility margin in the enclosure. At 400 W,
13.8 V is simply not buildable — it forces the 50 V-plus-boost-converter
architecture the architecture study rejected on day one.

**The recorded growth path is external: a future homebuilt high-power
amplifier** — a W6PQL-class LDMOS kit build in its own enclosure with
its own supply, keyed through the radio's rear amplifier key jack and
sequenced by the RP2350, exactly what that jack was provisioned for.
That path keeps the kilowatt-class RF *outside* the receiver's box,
preserves the field radio, honors the buildability ethos (W6PQL kits
are the ham-homebrew standard), and is on the roadmap as a
post-first-light project of its own.

## 2. Requirements

| Requirement | Value | Source |
|---|---|---|
| Output power | 100 W PEP/CW, 160–10 m; 6 m per §7 | Architecture study |
| Supply | 13.8 V nominal; full performance 11.5–15.0 V; survives §4.1 of the engineering analyses | Power-environment spec |
| Input drive | Exciter-level (order of 0 dBm class from board 4; final number is an interface item with board 4's detail pass) | Interface allocation |
| Gain lineup | ~50 dB total in two or three stages | Follows from drive level |
| Linearity | SSB/digital clean per V6's two-tone ledger; digital-mode drive discipline per the noise analysis | V6 protocol |
| Efficiency | ≥ ~50% at rated output, class AB | Thermal budget assumes it |
| Duty | 100 W key-down within the 0.25 °C/W sink budget; three-step foldback above thresholds | Engineering analyses §1 |
| Protection | SWR/current/temperature into the RP2350 trip latch; bias kill as the actuator | Architecture study, firmware design |
| Buildability | Hand-winding toroid/binocular transformers is expected ham skill; no fine-pitch semiconductors; flanged or TO-247-class packages only | CLAUDE.md buildability rule |

## 3. Topology

**Push-pull class AB final, transformer-coupled, conventional in every
choice** — this is deliberately the most-trodden road in ham homebrew,
the same broad architecture as the K9HZ module, the Communication
Concepts kits, and forty years of handbook designs, because a kit
builder debugging a PA wants literature on their side.

```
board 4 exciter ──► pre-driver (class A) ──► driver (push-pull AB)
                                                  │ 1:4 step-down
                                                  ▼
                                       final pair, push-pull AB
                                       1:1 input balun + 4:1 (Z) output
                                                  │
                                                  ▼
                              board 2: SWR bridge → LPF bank → T/R → antenna
```

- **Final load line:** for a push-pull pair at 13.8 V delivering 100 W,
  the drain-to-drain load is R = 2(Vcc − Vsat)²/P ≈ 2 × (12.8)²/100 ≈
  **3.3 Ω**, transformed from 50 Ω by a **4:1 turns (16:1 impedance is
  not needed — 3.9:1 nominal) conventional binocular output
  transformer** on stacked ferrite cores. This is the classic
  1:4-turns-ratio arrangement every 12 V/100 W handbook design uses;
  core material and cross-section follow from the 1.8 MHz flux-density
  corner at full power (the low-band end sizes the core, not the high
  end).
- **Input:** 1:1 balun into a resistive-loaded gate network — gate
  impedance flattening across 1.8–30 MHz costs a little gain and buys
  unconditional stability; the drive budget absorbs it.
- **Negative feedback** (drain-to-gate RC per side) flattens the gain
  slope across the range; target ≤ ±1.5 dB flatness 160–10 m before
  the board-4-side drive-leveling table takes out the rest (the
  calibration system already contemplates per-band power calibration —
  `PowerCalSm` ports from Phoenix).
- **Driver lineup:** a class A pre-driver and a smaller push-pull AB
  driver stage. Candidate devices for these stages are abundant and
  uncontroversial (small RD-series parts if available, else 2SC/MRF
  class bipolars or small LDMOS); the driver's own dissipation (~5–8 W
  total) rides the same heatsink panel.
- **Stability:** the two classic sins are addressed by construction —
  low-Q gate loading against VHF parasitics, and the star ground/23 A
  return discipline the EMC design already mandates for Zone P.

## 4. The device: verified 2026-08-18, and the answer is not the obvious part

The selection criteria were set before the data came back: genuine
distributor stock today; 12.5–13.8 V at 100 W; hand-solderable flanged
package; current production preferred over new-old-stock. A live
sourcing verification (checked against Mitsubishi US's own product
pages, DigiKey's live catalog, RF Parts, Minikits, and vendor kit
pages — every claim cited in the build log) returned this landscape:

| Device | Vdd | Status (verified) | Stock today | 50 MHz |
|---|---|---|---|---|
| **RD70HVF1C** (Mitsubishi) | 12.5 V | **Active** — Mitsubishi US page live | RF Parts, $39.91 | **In-spec** (175 MHz part) |
| RD100HHF1C (Mitsubishi) | 12.5 V | **Active** — current-gen suffix of the classic part | RF Parts $54.91; Minikits (genuine, Japan) | Off-datasheet (30 MHz part) |
| RD70HHF1 / RD16HHF1 / RD06HHF1 | 12.5 V | **EOL** (2017 / 2022 / export-restricted NOS) — the rest of the HF RD line is being pruned | NOS only | — |
| NXP AFT05MP075 (land-mobile LDMOS) | 12.5 V | **Last Time Buy** — NXP has moved its whole RF-power line to "Legacy," not recommended for new designs | DigiKey, LTB | Yes |
| NXP MRF101AN | 50 V | Last Time Buy **9/30/2026** | DigiKey, 348 pcs | Yes |

Two structural facts fall out. First, **the entire NXP path is closed**
— every 12.5 V land-mobile part and even the 50 V MRF101 carries a
last-time-buy date, which fails criterion 4 by definition. Second,
within Mitsubishi's pruned-but-alive RD line, exactly two parts are
Active — and one of them dissolves this document's hardest open
question.

**Selected: a push-pull pair of RD70HVF1C.** The reasoning:

- **It makes 6 m in-spec instead of off-datasheet.** The RD70HVF1C is
  a 175 MHz-rated device; 50 MHz is comfortably inside its
  characterized range, where the RD100HHF1C is a 30 MHz part whose 6 m
  behavior is vendor-folklore ("usable by adjusting the bias").
  Question Q1 — the 6 m product decision — closes in the best possible
  direction: **100 W, 160 m–6 m, one device, no published derate.**
- **It has the best possible service precedent:** the verification
  confirmed (RF Parts' own product annotation) it is the device used
  in the IC-7300 — a 100 W, 160 m–6 m, 13.8 V radio, i.e. *exactly
  Kestrel's electrical job*, in a rig produced in the hundreds of
  thousands. The pair-at-HF operating point is not an experiment.
- **Officially Active and genuinely stocked** at $39.91 (RF Parts) —
  cheaper than the RD100HHF1C, from the trusted channel.

**The costs, stated honestly:** a VHF-rated part at HF has *more* gain
than an HF-rated one, which makes stability discipline (the gate
loading and feedback in §3) load-bearing rather than customary — the
IC-7300 precedent says it is a solved problem, but it is solved by
doing the layout right, not automatically. And 70 W-rated devices in a
100 W pair run closer to their limits than 100 W devices would; the
thermal budget of §6 and the SWR foldback already in the trip system
are the compensating controls, and the same trade ships in the
IC-7300.

**RD100HHF1C remains the documented alternate** for an HF-only builder
variant: Active, genuine, $54.91, rugged, and the K9HZ module's own
device — if 6 m transmit is sacrificed. Both parts are single-source
Mitsubishi through hobby-trusted channels (neither is in DigiKey/Mouser
catalog distribution), so the build guide inherits two standing rules
from the verification: **buy only from RF Parts / Minikits-class
vendors** (RD-series counterfeits on marketplace sites are rampant and
documented), and **buy a lifetime spare set with the original order**
— the RD line's history is pruning without notice.

> **NOTE:** Buyable-kit alternatives were verified as plan C: the
> HARDROCK-50 kit ($425, in stock, 160–6 m at 13.8 V) exists but is
> 50 W and built on the EOL'd RD16HHF1; its 100 W upgrade is sold out
> and MRF101-based (a last-time-buy device); Communication Concepts'
> EB63A/AN762 kits ($255–267) are orderable but 2–30 MHz on
> 1970s-era NOS bipolars. Nothing shipping today does Kestrel's job —
> which is itself a data point confirming board 1 is worth designing.

## 5. Bias: owned by the RP2350, like everything else that can hurt the PA

Class AB bias is a set-and-track function with three jobs: set the idle
current per side, track the thermal drift so idle current stays put as
the flange heats, and **die instantly when the trip latch says so** —
bias kill is the trip system's actuator (dropping gate bias unkeys a
MOSFET PA faster and more safely than opening any relay).

- A **DAC-per-side from the RP2350** (or a dual DAC) drives the gate
  bias through an RC-filtered rail; per-side setting absorbs device
  pairing tolerance without matched-pair sourcing (a kit-friendliness
  point: builders buy two devices, not a graded pair).
- **Temperature tracking in firmware**, from the same flange sensor the
  foldback policy reads — the RP2350 already owns that telemetry; a
  lookup table beats an analog tracking network for a device pair whose
  tempco the calibration pass measures once.
- **Idle-current calibration** is a `PowerCalSm`-adjacent procedure:
  key the radio at zero drive, step the DAC, read the current sensor —
  fully automated, per side, stored with the calibration data. Phoenix
  precedent applies.
- Sequencing is already specified (Chapter 12): bias after relay
  settle, dropped before release, amplifier key outermost, receive
  un-mute last.

## 6. Protection, telemetry, and the thermal interface

All three protection inputs already exist in the trip-latch design;
board 1 supplies the sensors:

| Sensor | Element on board 1 | Consumer |
|---|---|---|
| Flange/sink temperature | NTC or digital sensor at the hottest flange bolt | Foldback thresholds + trip + bias tracking (RP2350) |
| Drain current | Low-side shunt + amplifier on the 23 A feed | Over-current trip; idle-bias calibration |
| Forward/reflected power | **Lives on board 2** (SWR bridge) — board 1 consumes the trip, not the measurement | SWR foldback/trip |

The mechanical/thermal interface follows the engineering analyses §1.4:
device flanges bolt to the Zone P wall that carries the external
extrusion; the analyses' 0.25 °C/W budget is the acceptance number for
the assembled stack, and the V-series thermal soak (key-down at rated
power to thermal equilibrium, watching the foldback thresholds *not*
trigger) becomes part of board 1's bring-up.

## 7. The 6 m question — closed by the device selection

Rev 0.1 opened this as a three-way product decision (50 MHz-capable
device / published derate / Rev-B deferral), because the presumed
device was a 30 MHz part and the T41 lineage never covered 6 m. The
verification dissolved it: **the selected RD70HVF1C is a 175 MHz-rated
device, so 50 MHz is in-spec, and the IC-7300 precedent demonstrates
the full 100 W at 6 m from this exact part at this exact voltage.** No
derate is published because none is needed at the device level; the
LPF bank's 6 m section (board 2) and the V6 spectral survey on 6 m
remain the places where 6 m performance gets *proven* rather than
inherited. Q1 closes accordingly.

## 8. Buildability checklist

| Item | Status |
|---|---|
| Final + driver devices | Flanged/TO-247-class, hand-solderable or bolt-down. ~~No QFN/BGA anywhere on the board~~ — **that blanket prohibition lapsed 2026-08-31 (item 19)**; it survives here as an *outcome*, not a rule, because flanged and bolt-down packages win this row on thermal and RF merit regardless of who solders them |
| Transformers | Hand-wound on stock cores (binocular + toroid), turns counts in the build guide with photos — the same skill the BPF/LPF winding tables already assume |
| Board | 2-layer with heavy copper pours acceptable at HF; no controlled impedance required |
| Assembly order | Bias-up procedure per side at zero drive (automated, §5) before any RF is applied — the build guide's smoke-test-before-power pattern |
| Test equipment | Dummy load, wattmeter, the V6 tap, the bench multimeter — within the ham-shack cap; no network analyzer required for a Rev A build |

## 9. Open questions

| # | Question | Blocks | Closes when |
|---|---|---|---|
| ~~Q1~~ | ~~6 m transmit strategy~~ — **closed 2026-08-18 (Rev 0.2): full 100 W on 6 m, in-spec, via the RD70HVF1C selection (§7)** | — | Closed; 6 m *proof* remains with board 2's LPF and the V6 survey |
| ~~Q2~~ | ~~Final device selection~~ — **closed 2026-08-18 (Rev 0.2): push-pull RD70HVF1C pair; RD100HHF1C documented as the HF-only alternate (§4).** Standing rules: trusted-channel purchase only, lifetime spares with the first order | — | Closed |
| Q3 | Drive level and interface from board 4 (level, connector, leveling ownership) | Gain lineup detail; board 4 detail pass | Board 4 exciter detail |
| Q4 | Driver-stage devices — small RD parts are EOL/NOS, so the driver lineup needs its own current-production selection pass (the verification covered finals only) | Driver schematic | Driver selection pass |
| Q5 | Idle current, feedback values, and stability verification for the high-gain VHF part at HF (§4's honest cost) — bench-verified on the first prototype, not assumed from the IC-7300's existence | First board 1 prototype | Prototype measurements |

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.3 | 2026-08-26 | Power level dissected at the owner's prompt and 100 W reaffirmed; the growth path recorded as a future homebuilt external amplifier (W6PQL-class) keyed via the amplifier jack — new section above Requirements. |
| 0.2 | 2026-08-18 | Sourcing verification folded in (every claim checked against live vendor/manufacturer pages, citations in the build log). **Device selected: push-pull RD70HVF1C pair** — the only path that is simultaneously Active-production, genuinely stocked, 12.5 V, and in-spec at 50 MHz; IC-7300 service precedent. Q1 (6 m) closed at full power, no derate; Q2 closed with trusted-channel-only and lifetime-spares purchase rules; NXP's entire RF-power line verified as Last-Time-Buy and excluded; buyable kits verified and documented as not covering Kestrel's job (HARDROCK-50 is 50 W; EB63A is 2–30 MHz NOS). New Q4 (driver lineup needs current-production parts — small RD devices are EOL) and Q5 (HF stability of the high-gain VHF part, bench-verified not assumed). |
| 0.1 | 2026-08-18 | First draft, same day the K9HZ 100 W module's availability came into doubt. Architecture, transformers, RP2350-owned bias/protection, thermal interface per the engineering analyses, buildability checklist. Device selection explicitly gated on the running sourcing verification (Q2); 6 m strategy opened as Q1 rather than assumed. |
