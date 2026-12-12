# FCC Compliance Test Plan

*Step-by-step instructions for testing a completed Kestrel against every
Federal Communications Commission (FCC) requirement that applies to a
home-built amateur transceiver — spurious emissions, occupied bandwidth,
power, and the required radio-frequency exposure evaluation — using
equipment within the well-equipped ham shack this project caps its test
gear at. August 2026.*

## In a nutshell

A home-built amateur radio needs **no FCC certification** — the
requirements that apply are Part 97's *emission standards*, and they are
testable on a ham bench. The two numbers that govern everything: spurious
emissions must be at least **43 dB below mean power on the HF bands**
(below 30 MHz), and at least **60 dB below on 6 m** — the 6 m limit is 17
dB harder and drives both the equipment list and the one specialized
technique in this plan (the coax-stub notch). Every test below is written
as numbered steps with its own equipment list, acceptance criterion, and
record format; results go in the project's audit ledger. Test T10 (the
exposure evaluation) is not optional paperwork: since 2021 the FCC
requires every amateur station to perform and retain it.

> **IMPORTANT:** Rule numbers and limits quoted here were written against
> Part 97 as known at drafting time (2026). Before running the plan on
> the completed radio, verify the current text of §97.307 and §97.13(c)
> at ecfr.gov — this project's own standing rule is that a claim to meet
> an external standard is checked against the standard's live text, not a
> memory of it.

## 1. What applies and what does not

| Requirement | Applies? | Where tested |
|---|---|---|
| Equipment certification / type acceptance | **No** — amateur stations may use home-built equipment; no authorization is required for gear a licensee builds and uses (Part 97). Kit-marketing rules for external amplifiers are not in scope for a builder's own radio | — |
| §97.307(d): spurious ≥ 43 dB below mean power, transmitters below 30 MHz | **Yes** — all nine HF bands | T3 |
| §97.307(e): spurious ≥ 60 dB below mean power, 30–225 MHz, transmitter power > 25 W | **Yes** — 6 m | T4 |
| §97.307(a)/(b): occupied bandwidth no greater than necessary; good engineering practice | Yes | T5, T6, T7 |
| §97.313: power limits (1.5 kW PEP ceiling; use minimum necessary) | Yes — verify the radio's power claims are true and measurable | T2 |
| §97.13(c): RF exposure evaluation per FCC OET Bulletin 65 | **Yes — mandatory since 2021**, retained by the operator | T10 |
| Part 15 (unintentional radiators — the CM5/digital side) | Home-built exemption (§15.23, personal use); the non-interference duty still applies. The V1/V5 surveys are the practice tests | Cross-ref |
| Operating rules (station ID, band edges, license class) | Operational, not equipment — out of scope for this plan | — |

## 2. Required equipment — the complete list

Everything below fits the project's ham-shack cap. "Owned" assumes the
EMC bench kit (build log item 9) was purchased.

| # | Item | Spec that matters | Typical source / cost | Status |
|---|---|---|---|---|
| E1 | **Dummy load**, 50 Ω, ≥ 100 W for the plan's longest key-down (10–30 s, cooling between) | Non-radiating termination for every transmit test | — | **Owned (confirmed)** — an MFJ unit, model to be read off the label: verify its power/duty rating covers 100 W at the plan's key-down lengths, and check it at 50 MHz too (some dry loads degrade above HF). T1 plus the wattmeter's SWR needle effectively verify it in use |
| E2 | **Through-line wattmeter with peak (PEP) reading**, 1.8–54 MHz, 100 W scale | Power verification; SWR sanity | Diamond/Daiwa cross-needle class, ~$90–150 (used Bird acceptable) | Buy |
| E3 | **Spectrum analyzer**, tinySA **Ultra** specifically | Spurious/harmonic measurement; the Ultra's dynamic range and frequency reach (the 6 m harmonics at 100/150 MHz) matter — see §2.1 | ~$120 | **Owned** (EMC kit) |
| E4 | **RF power tap / directional coupler**, −40 dB nominal, 100 W rated, 1.8–54 MHz | Safely samples the transmit signal for E3 | Purchased (~$50–90) or homebrew tandem-match — a wound-toroid project inside the buildability rule | Buy or build |
| E5 | **Fixed attenuators**: 30 dB (≥ 5 W rated) + 20 dB + 10 dB, SMA | Chains with E4 so E3's input never sees more than −20 dBm | ~$40–60 the set | Buy |
| E6 | **Coax stock + tee for notch stubs**: ~3 m RG-58, one BNC/SMA tee | The 6 m −60 dB measurement (T4) and margin-tight HF harmonics: a shorted quarter-wave stub notches the fundamental ~30 dB so the analyzer can see deeper | ~$15 | Buy |
| E7 | **RTL-SDR dongle** (TCXO version) + any PC | Independent second observer: occupied bandwidth, key clicks, frequency spot-check | ~$35–40 | Buy |
| E8 | **Audio two-tone source** — free software (700 Hz + 1900 Hz) into the DATA jack or microphone input | IMD and PEP tests | $0 | Software |
| E9 | **Digital multimeter** | Supply voltage at the radio's terminals under load | — | **Owned (confirmed)** |
| E10 | **Oscilloscope**, ≥ 50 MHz, with 10:1 probe | CW keying envelope; two-tone envelope sanity | — | **Owned (confirmed)** — verify bandwidth ≥ 50 MHz; if it is a lower-bandwidth scope, T6's envelope measurements still work (the RF *envelope* is kHz-scale) but note the model in the T1 record |
| E11 | **13.8 V / ≥ 25 A supply** and 12 AWG Powerpole cabling | All tests run at the rated, measured supply voltage | Station equipment | Owned |
| E12 | **WWV/WWVH receive capability** (the radio itself) | Frequency accuracy reference at 5/10/15 MHz | $0 | The radio |
| E13 | Log sheets / the audit ledger (`docs/internal/audit/`) | Every test records into the regression ledger | $0 | Repo |
| E14 | *(Optional)* **NanoVNA** | Fixture characterization only — see §2.1: stub verification, coupler calibration, attenuator and dummy-load checks. **No required step depends on it**, per the project's no-VNA-assumed rule | ~$60–100 | Optional |

New spend if starting from the EMC kit: roughly **$260–380** ($320–480
with the optional NanoVNA). Nothing requires a lab: no calibrated power
meter, no bench analyzer.

### 2.1 The two instruments people ask about

**Can a tinySA do this? Yes — this plan is designed around it**, with
its limits engineered in rather than ignored. Its ±2–3 dB amplitude
accuracy is the reason for the 6 dB margin policy below. Its dynamic
range makes the HF −43 dB test (T3) comfortable; the 6 m −60 dB test
(T4) sits at its edge, which is why the stub-notch method is mandatory
there — notching the fundamental 25–35 dB moves the measurement back
into the instrument's comfortable range. Use the **Ultra** variant: the
6 m harmonics at ~100 and ~150 MHz land inside its well-specified
range, and its resolution-bandwidth options reach deeper floors. Two
handling rules: never present more than −20 dBm to its input (the §3
attenuation arithmetic exists for this), and let it warm up with the
radio.

**Can a NanoVNA do this? Not the emission tests — it measures
components, not transmissions.** A vector network analyzer
characterizes networks with its own stimulus; it cannot observe the
transmitter's output spectrum at all, so it substitutes for nothing in
T2–T9. Where it genuinely helps, and why it is listed as optional E14:

1. **Stub verification** (T3.5, T4.1): measure each notch stub's actual
   notch frequency and depth instead of cut-and-hope — the single
   biggest time-saver in the plan.
2. **Coupler calibration**: sweep the homebrew tap's coupling factor
   across 1.8–54 MHz; that curve *is* T1's calibration constant, per
   band instead of assumed flat.
3. **Attenuator truth**: verify E5's pads are what their labels claim
   (surplus attenuators drift).
4. **Dummy-load check**: confirm E1 holds 50 Ω across all bands.

Every one of these has a tinySA-based fallback written into the test
steps (insertion-loss comparisons and the T1 arithmetic), so the
NanoVNA accelerates the plan without being load-bearing — consistent
with the project's rule that no bring-up step assumes a VNA.

> **NOTE:** The tinySA-class analyzer is accurate to roughly ±2–3 dB.
> Every acceptance criterion in this plan therefore demands a **6 dB
> margin** to the legal limit: a measurement that passes by less than
> 6 dB is recorded as "marginal — retest with better instrumentation or
> improve the radio," never as a clean pass.

## 3. Global test conditions (apply to every test)

1. Supply at 13.8 V ± 0.2 V **measured at the radio's power connector**
   under transmit load (E9, E11) — record the actual value.
2. Radio warmed up 15 minutes; fan operating normally; no foldback
   active at test start (check the temperature telemetry).
3. All transmit tests into the dummy load (E1) through the wattmeter
   (E2) and tap (E4) unless a step says otherwise. **Never transmit
   into the tap chain without the dummy load terminating it.**
4. Attenuation arithmetic before every analyzer connection: 100 W =
   +50 dBm; through the −40 dB tap = +10 dBm; through the 30 dB pad =
   −20 dBm at the analyzer. **Verify the chain with a calculator every
   time it changes** — one missing pad is a dead analyzer.
5. Record everything in the per-test tables (§5) into the audit ledger,
   including instrument, date, supply voltage, and temperature.

## 4. The tests, step by step

### T1 — Test-station verification (run once, before everything)

**Purpose:** prove the measurement chain itself before trusting it.
**Equipment:** E1–E5, E9, E11.

1. Connect: radio → E2 wattmeter → E4 tap → E1 dummy load. Tap output →
   E5 attenuator chain (30 + 20 dB) → E3 analyzer.
2. Set the radio to 14.1 MHz, CW mode, 25 W (a low-stress starting
   point).
3. Key down 5 seconds. Read the wattmeter: expect ~25 W. Read the
   analyzer's fundamental level: expect −45 dBm ± 4 dB (25 W = +44 dBm,
   minus 40 dB tap, minus 50 dB pads = −46 dBm nominal).
4. If the analyzer reading disagrees with the arithmetic by more than
   ±4 dB, **stop** — find the error (tap orientation, a pad not seated,
   analyzer reference level) before any compliance measurement.
5. Record the chain's measured offset; it is the calibration constant
   every later test uses.

### T2 — Power output verification (§97.313)

**Purpose:** the radio's power claims are true; nothing exceeds them.
**Equipment:** E1, E2, E8, E9, E11.

1. For each of the eleven bands (160/80/60/40/30/20/17/15/12/10/6 m),
   CW mode: key down 10 s at the 100 W setting. Record wattmeter power
   and supply voltage. Acceptance: 100 W +0/−1.5 dB (i.e., 70–100 W)
   on every band, no foldback triggered.
2. On 20 m, SSB mode: feed the two-tone audio (E8), advance to the
   100 W-PEP setting, record the **peak** reading. Acceptance: PEP
   within the same window; envelope on the scope (E10, across the
   dummy load through a 10:1 probe at the tap output — never directly)
   shows the classic un-flattened two-tone pattern.
3. On 60 m specifically: verify the power setting respects the band's
   effective-radiated-power rule as an *operating* limit noted in the
   manual (the radio itself only needs to be settable below it).
4. Record per band: watts, volts, amps if available, foldback state.

### T3 — Spurious emissions, HF bands (§97.307(d): ≥ 43 dB down)

**Purpose:** the legal emission test for the nine bands below 30 MHz.
**Equipment:** E1–E5; E6 if margins run thin.

1. Chain as in T1. Analyzer span: start 0–120 MHz to see everything;
   resolution bandwidth as narrow as sweep time tolerates.
2. Band by band, key down in CW at 100 W (mean power for a keyed
   carrier = carrier power — this is the honest worst case for
   harmonics).
3. For each band record: fundamental level (dBm at analyzer), then the
   level of **every visible spur** — 2nd harmonic, 3rd harmonic, and
   anything else above the floor — as dBc (dB below the fundamental).
4. **Acceptance: every spur ≤ −49 dBc** (the −43 dB limit plus the 6 dB
   instrument margin). At 100 W mean power, −43 dB is an absolute
   spurious power of 5 mW.
5. Where a spur sits within 10 dB of the analyzer's noise floor, insert
   the shorted quarter-wave stub (E6, cut for that band's fundamental:
   length ≈ 49.5 m ÷ f(MHz) × velocity factor, in metres) at the tee
   ahead of the analyzer. The stub notches the fundamental ~25–35 dB;
   remove that much pad attenuation, re-measure the spur against the
   *unstubbed* fundamental reading from step 3, and note "stub method"
   in the record.
6. Repeat the full sweep once at 50 W and once at 25 W on 40 m and
   10 m — reduced drive must not *worsen* relative spurious (a
   misbiased PA can).
7. Record: per band, a table of every spur ≥ −70 dBc with frequency,
   dBc, method, pass/fail.

### T4 — Spurious emissions, 6 m (§97.307(e): ≥ 60 dB down)

**Purpose:** the strictest emission test the radio faces; run it as its
own test, not a row of T3.
**Equipment:** E1–E6 — the stub (E6) is **mandatory** here.

1. Cut a fresh shorted stub for 50.1 MHz (≈ 0.98 m of RG-58 at 0.66
   velocity factor). Verify its notch depth with the analyzer's
   generator side (tinySA Ultra can) or by the fundamental's drop when
   inserted: expect ≥ 25 dB.
2. Chain as in T1, stub at the tee. Key down CW, 100 W, 50.1 MHz.
3. Without the stub, record the fundamental (this is the reference).
   With the stub, record every spur 30–500 MHz — especially the 2nd
   harmonic at ~100 MHz (the FM broadcast band: an emission there is
   how a neighbor becomes an FCC complaint) and 3rd at ~150 MHz.
4. **Acceptance: every spur ≤ −66 dBc** (−60 dB limit + 6 dB margin) —
   absolute 100 µW at 100 W mean. If the analyzer floor prevents
   proving −66 dBc even with the stub, reduce to 50 W (the limit is
   relative; a pass at 50 W with clean margins plus a T3-style scaled
   check at 100 W is recorded as the compliance basis — with the note
   that a one-time verification on a deeper analyzer is desirable).
5. Also record the CM5-clock region explicitly: check 54.0 MHz (the
   in-band edge the clock plan flagged) with the radio keyed *and*
   receiving — a spur there is a clock-plan finding, not only a PA one.
6. Record as T3's format, one table.

### T5 — Occupied bandwidth per mode (§97.307(a)/(b))

**Purpose:** each mode occupies no more spectrum than good practice
requires.
**Equipment:** E1, E7 (the SDR is the observer — its waterfall at close
range on the dummy load's leakage, or a wire probe near it, is ample).

1. SSB: transmit two-tone at 100 W PEP on 20 m. On the SDR waterfall
   measure the −26 dB occupied bandwidth. Acceptance: ≤ 3.0 kHz, and
   ≥ 40 dB down at ±4 kHz from center.
2. SSB voice: speak normally at full drive with the processor at its
   shipping setting; confirm no energy above the same mask.
3. CW: see T6 (keying).
4. Digital (the radio's own USB-audio path at the FT8 drive
   discipline): transmit a WSJT-X tune tone and a live FT8 cycle;
   acceptance: the transmitted signal occupies ~50 Hz for the tone,
   and the FT8 signal shows no visible intermodulation "bars"
   adjacent to it on the waterfall at −40 dB.
5. Record: screenshots into the ledger, bandwidth numbers per mode.

### T6 — CW keying envelope and clicks

**Purpose:** the keyed envelope is shaped, not clicky — §97.307(a)-(b)
good practice, and the direct test of the RP2350 keyer's shaping.
**Equipment:** E1, E7, E10.

1. Scope on the tap output (through the pads): key a string of dits at
   25 WPM, 100 W. Measure rise and fall times of the RF envelope.
   Acceptance: 4–6 ms, no overshoot spike at key-down (a bias/sequencer
   fault if present — cross-check the sequencer timing).
2. SDR waterfall, 2 kHz span centered on the carrier: same dit string.
   Acceptance: energy at ±500 Hz from the carrier ≥ 40 dB down;
   no discrete click sidebands.
3. Repeat at the keyer's fastest supported speed; shaping must not
   collapse at speed.
4. Record: rise/fall ms, click level, screenshots.

### T7 — Two-tone intermodulation and unwanted sideband

**Purpose:** transmit quality good-practice ledger; the linearity
regression for digital modes.
**Equipment:** E1–E5, E8.

1. Two-tone (E8) on 20 m USB at 100 W PEP; analyzer span 10 kHz around
   the signal, stub not needed (in-channel measurement).
2. Record 3rd- and 5th-order products in dB below PEP. Target (not a
   legal limit): ≥ 30 dB below PEP for 3rd order. Record whatever is
   measured — this is the baseline every later change regresses
   against.
3. Repeat at the FT8 drive setting: products must be no worse — this
   is the noise analysis's ALC-discipline check made into a number.
4. Unwanted sideband: single 1 kHz tone, USB, 14.2 MHz; measure the
   suppressed-sideband residual at −1 kHz on the analyzer/SDR.
   Target ≥ 40 dB. Record carrier residual at center likewise.

### T8 — Frequency accuracy and stability

**Purpose:** the radio transmits where its display says — good
practice, digital-mode interoperability, and band-edge safety margin.
**Equipment:** E12 (WWV), E7, the radio's own GPS.

1. Receive WWV at 10.000 000 MHz in CW mode with a 500 Hz offset;
   record the beat against the display after 15 min warm-up.
   Acceptance: within ±10 Hz (1 ppm) of nominal.
2. Cross-check with the GPS receiver locked: the radio's own
   time/frequency telemetry agrees with the WWV measurement within its
   stated uncertainty.
3. Stability: key 30 s at 100 W on 10 m, watch the SDR waterfall for
   drift during key-down (thermal pulling). Acceptance: ≤ 20 Hz
   movement.
4. Record: offset at 10 MHz, drift under load.

### T9 — Digital-path cleanliness (the USB-audio route end-to-end)

**Purpose:** the tethered/self-hosted digital paths meet the same
standards as the microphone path.
**Equipment:** E1, E7, a PC on the USB-audio gadget.

1. WSJT-X on the tethered PC (or self-hosted), FT8 tune at the
   documented drive setting, 50 W (the derated digital power): confirm
   on the SDR waterfall a single clean tone — no 8 kHz-spaced comb
   sidebands (the noise analysis's USB-comb mechanism made visible if
   present), no hum sidebands at 60/120 Hz.
2. Repeat on battery-floated laptop if hum sidebands appear — this
   isolates the ground loop before blaming the radio, per the noise
   analysis §3.
3. Acceptance: all products ≥ 40 dB down in-channel; T5.4's mask met.
4. Record: screenshots, drive settings used.

### T10 — RF exposure evaluation (§97.13(c) — mandatory, retained)

**Purpose:** the written evaluation the license requires the operator
to perform and keep. This is paperwork with arithmetic, not bench work.
**Equipment:** none — the FCC's own OET Bulletin 65 method/tables or
its online calculator.

1. List the station's real antennas: type, gain (dBi), height, feedline
   loss, distance to nearest controlled (household) and uncontrolled
   (property line) areas.
2. For each band the station will transmit on: take power at the
   antenna = 100 W minus feedline loss; apply the duty factor for the
   worst mode used (FT8 ≈ 50% transmit slots × 100% key-down = 0.5;
   SSB ≈ 0.2–0.4; CW ≈ 0.4).
3. Compute (or read from the OET-65 tables/calculator) the minimum
   compliance distances for controlled and uncontrolled exposure per
   band. The 10/12 m bands set the HF worst case; 6 m is stricter
   still — compute it explicitly.
4. Compare against the real distances from step 1. **Acceptance: real
   distance ≥ required distance on every band**; otherwise reduce
   power/duty for that band and record the operating restriction.
5. Date, sign, and file the worksheet — in the station records and a
   copy in the audit ledger. Re-run when the antenna or power
   changes. (The operating manual's pre-computed table from the
   engineering analyses §6 is the template.)

### T11 — Unintentional-radiator cross-check (Part 15 posture)

**Purpose:** document the digital side's non-interference posture.
**Equipment:** none new — this test *is* the V1 birdie survey and V5
conducted-emissions results, cited.

1. Confirm the V1 receive-time birdie survey (all states, including
   GPS tracking and USB streaming) and V5 conducted-emissions ledger
   entries exist and are current for the as-tested configuration.
2. Record in this plan's report: home-built §15.23 exemption claimed,
   personal use, with V1/V5 ledger references as the engineering
   evidence of non-interference practice.

## 5. The test report

One report per full run, filed in `docs/internal/audit/` as
`fcc-test-YYYY-MM-DD.md`:

| Field | Content |
|---|---|
| Header | Date, operator, radio serial/build state, firmware/software versions, supply voltage, instruments with the T1 offset |
| T2 table | Band × (power, volts, foldback state) |
| T3/T4 tables | Band × (spur freq, dBc, method, margin, pass/marginal/fail) |
| T5–T9 | Numbers + screenshot files per test |
| T10 | The signed worksheet (copy) |
| T11 | V1/V5 ledger references |
| Verdict | Pass / conditional (list every "marginal") / fail (list) |

A radio that changes (PA bias, LPF component, firmware touching the
keyer or drive) re-runs the affected tests, not the whole plan — T3/T4
after anything in the transmit chain, T6 after keyer changes, T9 after
digital-path changes. The ledger's history is the regression record.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-18 | First edition: applicability analysis (home-built = no certification; §97.307(d)/(e) emission standards govern, −43 dB HF / −60 dB 6 m), complete equipment list within the ham-shack cap (~$260–380 beyond the EMC kit), eleven step-by-step tests T1–T11 including the mandatory §97.13(c) exposure evaluation, stub-notch method for the 6 m −60 dB measurement, 6 dB instrument margin policy, and the report/regression format. |
