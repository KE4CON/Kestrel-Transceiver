# Noise Analysis of the Committed I/O Additions

*What the 2026-08-18 design commitments — Ethernet, the second USB-C, the
NVMe socket, the USB audio function, the DATA jack, the amplifier key
line, the GPS receiver, and the enclosure finish choice — do to the noise
the radio hears, analyzed one aggressor at a time and then together.
August 2026.*

## In a nutshell

The additions split cleanly into three groups. **Two are genuinely new
noise sources living inside the box** — the Gigabit Ethernet link (which
never goes quiet, even idle) and the GPS receiver (whose reference-clock
harmonics land squarely in the 6 m band) — and both were committed *with*
their containment (shielded magjack, own shield can, birdie-survey rows)
rather than before it. **Three add no source at all but add coupling
paths** — the DATA jack, the amplifier key line, and the second USB-C are
new cable antennas through the shield, each already in the penetration
schedule. **One changes *when* existing noise happens rather than whether
it exists** — the USB audio function makes the USB link continuously
active precisely during weak-signal receive, which is the worst possible
correlation. The deepest finding is aggregate, not per-device: the digital
island's fixed-frequency clock population has grown enough that the
placed-birdie strategy (Chapter 7 §5 of the Strategy) must widen from
"every switcher" to **every oscillator in the box** — because the new
crystals' harmonics cluster exactly at the edges of the 6 m band
(2 × 25 MHz = 50.000 MHz, 2 × 26 MHz = 52 MHz, 54 MHz itself), and one
sits *in* it. External-amplifier operation is the one change that
tightens every existing margin at once: a kilowatt at the antenna is
roughly 10 dB more ingress field than the 100 W the V-tests were sized
against.

## 1. Method: aggressor, victim, path

Every entry below is analyzed the same way the EMC design (Strategy
Chapter 7) frames the whole radio:

- **Aggressor** — what noise the addition generates, its spectrum, and
  its duty cycle (continuous, bursty, or transition-only).
- **Victim** — whether the addition itself can be *hurt* by the radio's
  own 100 W, since a damaged or desensed subsystem generates support
  calls even when it generates no noise.
- **Path** — how the noise reaches the receiver: radiated inside the box,
  conducted on a rail, or — dominating everything at high frequency (HF,
  the 1.8–54 MHz range this radio receives) — **common-mode current on an
  attached cable**, which turns any lead through the shield into a
  transmitting antenna re-radiating into the station's receive antenna.
- **Existing treatment** — what the design already commits to, so this
  analysis adds only what is genuinely missing rather than restating the
  penetration schedule.

One framing fact drives most conclusions: a modern direct-sampling or
direct-conversion receiver's noise floor at a quiet site is on the order
of −130 dBm in a CW bandwidth. Digital noise does not need to be *strong*
to matter — it needs to be *placed wrong*. That is why the analysis cares
more about **which exact frequencies** each clock produces than about
gross energy, and why the placed-birdie strategy is the right lens for
every fixed-frequency source below.

## 2. Gigabit Ethernet: the loudest addition, and the only one that never sleeps

**Aggressor.** 1000BASE-T signals on all four pairs simultaneously with
five-level pulse-amplitude modulation at 125 Mbaud. Two consequences
matter here:

1. **Spectral shape:** the transmit spectrum is broadband, with
   significant energy from below 1 MHz to roughly 100 MHz — it overlaps
   *every* band this radio receives, not a slice of them. This is unlike
   USB or PCIe, whose fundamentals sit above HF.
2. **Duty cycle:** a 1000BASE-T link transmits **continuously — idle
   symbols fill every gap**. "No traffic" does not mean "no emission."
   The only quiet Ethernet is an unplugged one, which the design already
   embraces (the no-Wi-Fi decision's counterpart: network access through
   a cable that unplugs in the field).

Two discrete-frequency components ride on top of the broadband hash: the
PHY's (physical-layer transceiver's) reference crystal — typically
25 MHz, whose **second harmonic is 50.000 MHz, the exact lower edge of
the 6 m band** — and, if the link partner negotiates Energy-Efficient
Ethernet (EEE), periodic refresh bursts that convert steady hash into a
ticking comb, which is *worse* for a listener than steady hash.

**Victim.** The magjack's transformer withstands common-mode events by
construction; 100 W ingress is a V3 concern for link *stability* (watch
the link-drop counters during key-down), not damage.

**Path.** The plugged cable is the radio's second-largest antenna after
the DC lead. The magnetics provide tens of dB of common-mode rejection
and the shielded, bonded jack is specified — both already in the
penetration schedule.

**What this analysis adds:**

- **Disable EEE in the operating system's network configuration, and
  record that as configuration, not folklore.** A periodic refresh burst
  is a distinctive, hard-to-diagnose ticking birdie; steady idle emission
  is at least stationary and easy to catalog in V1.
- **Keep a documented 100 Mb fallback.** 100BASE-TX uses one pair each
  way with a spectrum concentrated near 31 and 62.5 MHz — dramatically
  less HF-band overlap than 1000BASE-T's four-pair broadband. If V1
  shows the gigabit link raising the floor on the low bands with the
  cable attached, forcing the port to 100 Mb (a one-line configuration
  change, and ample bandwidth for CAT, spectrum streaming, and remote
  audio) is the cheapest mitigation that exists. It costs nothing to
  document now and turns a potential bring-up crisis into a checkbox.
- The PHY crystal joins the all-oscillator inventory (§9 below).

## 3. Second USB-C (host) and the USB audio function: same wires, worse timing

**Aggressor.** USB 2.0 high speed signals at 480 Mb/s; the fundamental
sits at 240 MHz, far above HF, so the direct differential spectrum is not
the problem. The HF-relevant emissions are second-order:

- **The 8 kHz microframe structure.** Every high-speed USB link carries
  start-of-frame packets every 125 µs. Any rectification or common-mode
  leakage of the envelope produces an 8 kHz-spaced comb — audible as a
  buzz with 8 kHz periodicity when it lands in a passband.
- **Common-mode current on the attached cable** — the dominant path, as
  with every cable. Chokes on the data pairs and VBUS ferrites are
  already specified per port.
- **The host port's sourced 5 V rail** — specified as current-limited
  from the board 8 digital rail. Provided that limit is a load switch
  and not an additional switching converter, this adds no new switching
  frequency to the spreadsheet. Worth one explicit line in board 5's
  requirements so a converter doesn't sneak in at layout: **the 5 V
  current limiter shall be a linear load switch.**

**The USB audio function changes correlation, not spectrum.** The gadget
port already existed; adding the audio-class function adds no hardware.
What it changes is *when* the port is busy: isochronous audio transfers
run **continuously for the entire duration of a digital-mode session** —
which is precisely when the operator is trying to decode signals at and
below the noise floor. The port's worst emission case and the receiver's
most sensitive use case are now the *same moment*, by design. The
existing per-port treatment (chokes, ferrites, bonded shells) is exactly
the right countermeasure; this analysis flags the correlation so V1's
state list tests it explicitly (§10) rather than testing USB "active"
with a flash-drive copy that never resembles an 8-hour FT8 session.

**Ground loop, tethered case.** A laptop on mains power plugged into the
gadget port closes a loop: radio → USB shield → laptop → mains earth →
station ground → radio. At HF this is less a hum problem than a
common-mode-antenna-area problem — the whole loop radiates and receives.
The chokes address it; operating guidance (battery-powered laptop, or a
common-mode choke on the laptop's supply) belongs in the eventual
operating manual, not the hardware.

## 4. NVMe drive: an uncharacterized switching supply the builder installs

**Aggressor.** The PCIe link itself is benign at HF: 100 MHz reference
clock (its harmonics all land above the receive range), multi-GHz lane
rates, and PCIe's own spread-spectrum clocking — which, unlike on the
radio's power switchers, is *acceptable* here because the energy sits far
above HF where "smeared" cannot land in a band. The genuine concern is
different: **every M.2 drive carries its own onboard switching
regulators, at frequencies the drive vendor does not publish, with spread
spectrum in an unknown state.** Installing a drive means installing a
small, uncharacterized switch-mode power supply inside Zone D — the
one category of part the placed-birdie strategy exists to forbid.

**Duty cycle** partially redeems this: the drive's converters work
hardest during sustained writes, and sustained writes happen during I/Q
recording — a use case where the operator has *chosen* recording over
minimum noise floor. The empty-socket case (the shipping default) is
silent.

**What this analysis adds:**

- The V1 survey already includes "NVMe writing" as a state; keep the
  **drive-installed vs. socket-empty comparison** as the explicit A/B —
  it isolates the drive's contribution in one measurement.
- **The build guide should name a validated drive model** once V1 has
  been run with one: "any NVMe drive" invites a lottery on an
  unpublished switcher; "this drive measured clean" is the same
  placed-birdie philosophy applied to a part the project doesn't design.
  The socket stays standard M.2 — nothing constrains the *connector* to
  one drive; the *recommendation* does the work.
- Local bulk and high-frequency bypass on the socket's 3.3 V feed,
  already implied by ordinary layout practice, earns an explicit
  requirement line: the drive's load transients (hundreds of mA in
  bursts) must not modulate the shared digital rail.

## 5. The DATA jack: no source, four new rectification paths, one loop

The jack itself is passive — line-level audio, a contact-closure PTT, an
open-collector squelch line. It adds **zero** active emission. Its noise
significance is entirely as a *path*:

- **Audio rectification inward** during transmit: four conductors ending
  in external equipment of unknown quality, each treated per-pin at the
  jack (series R, shunt C, ferrite — the microphone-jack treatment, per
  the penetration schedule). Nothing further needed.
- **Ground loop with the attached device**, same topology as the USB
  tether (§3): radio → audio common → soundcard interface → PC → mains.
  Commercial soundcard interfaces (SignaLink class) transformer-isolate
  their audio path for exactly this reason, so the loop is usually
  broken at the accessory. The jack's fixed-level design helps here too:
  no AGC or mic-gain stage between the tap point and the connector means
  no gain stage for loop-induced hum to modulate.
- **Internal routing**: the fixed-level tap runs from the codec's analog
  domain (Zone A side of the barrier) to a rear-panel jack that lives in
  the chassis wall — a run that must not cross Zone D or parallel the
  DSI ribbon. This is a layout-review item for whichever board carries
  the jack, stated here so it lands on the checklist rather than being
  discovered at the V2 sniff.

When nothing is plugged in, the jack is four short stubs behind a
ferrite — electrically negligible. This is the one addition whose
worst case requires the operator's participation.

## 6. The amplifier key line: transition noise, and one sequencing subtlety

**Steady state is silent** — a closed (or open) DC contact emits nothing.
All the action is at transitions, which is why this line's noise story is
really a *timing* story:

- **Key-down edge:** the switching element closes into an inductive load
  (the external amplifier's relay coil, up to the legacy 150 V / 100 mA
  case). The flyback clamp and TVS at the jack (penetration schedule)
  absorb the inductive kick. The residual is a single broadband click —
  which lands during the transmit transition, when the receiver is
  muted anyway. Harmless.
- **Key-up edge is the subtle one.** The sequencer releases the
  amplifier key *last of all* (Chapter 12 §2.1, this same day's
  commitment) — after the radio's own bias drop and relay release. The
  external amplifier's relay then releases with *its* inductive kick and
  contact break, radiating a click from its coil, its wiring, and the
  key cable — **at the exact moment the receive path is coming back to
  life.** If the receiver un-mutes before the external relay has
  finished settling, every single transmission ends with an audible
  thump in the operator's ears — the classic "relay click in the
  headphones" complaint on radios that get this wrong.

  **Recommendation, folded into the firmware design:** the receive-path
  un-mute waits for the amplifier-key release settle time (a
  configurable delay, like the key-down settle already specified),
  not merely for the radio's own relay. Zero hardware cost; one state in
  a sequencer that already exists; eliminates a whole class of operator
  complaint. When no amplifier is configured the delay is zero and
  nothing changes.

- **The cable**, as always: a shielded or ferrite-treated run to the
  amplifier is in the schedule. A key line daisy-chained across the desk
  is an antenna during transmit; the RC-at-the-jack treatment bounds
  what comes back in.

## 7. The external amplifier itself: not a noise source — a margin eraser

The question "what does adding amplifier support do to noise?" has a
second half beyond the key line: what does *operating* a kilowatt
amplifier next to Kestrel do?

- **During receive, an idle amplifier is essentially silent** — its
  standby draw is a fan and a control board, and its input relay bypasses
  the radio's signal straight through. Amplifiers with always-on
  switching supplies exist, but that noise is the station's problem in
  general, not a Kestrel design input.
- **During transmit, everything scales.** The V-test protocol sized
  ingress against the radio's own 100 W (+50 dBm). A legal-limit
  amplifier puts roughly **10 dB more field** on every cable, seam, and
  penetration at the same antenna distance. Every treatment in the
  penetration schedule keeps working — ferrites and feedthroughs don't
  have a cliff at +10 dB — but every *margin* shrinks by that amount,
  and a treatment that barely passed V3 at 100 W can fail it at a
  kilowatt.

**Recommendation:** V3 (transmit ingress torture) gains an explicit
variant — **V3a: repeat the real-antenna case with the station amplifier
keyed by Kestrel's own key line at full station power.** This tests the
true worst case the radio will actually live in: its own emissions plus
the amplified field plus the key-line cable in the loop, all
simultaneously. It costs nothing but test time and it is the difference
between "works barefoot" and "works in the station it was designed for."

## 8. The enclosure finish: the one change that removes noise paths instead of adding them

The Par-Metal alodine recommendation (Chapter 7 §3, this same day) is
the single noise-*positive* change in the batch. An alodine
(chromate-conversion) surface is conductive; every panel-to-panel seam,
every gasket landing, and every screw boss bonds metal-to-metal as
placed, with no dependence on which spots a builder remembered to
scrape. Quantitatively: anodize is a 5–25 µm insulating oxide — a
capacitive, not conductive, joint at HF — while a conversion coating
conducts at any contact point. The fallback (Modushop, anodized) keeps
the shield's *walls* intact but turns every *seam* into a
workmanship-dependent bond: functional with the star-washer and
scraped-strip discipline, but each seam is now an assembly-quality
variable instead of a property of the part as shipped. The
recommendation already reflects this; this analysis just states the
noise consequence plainly: **with alodine, the chassis's seam bonding is
a purchased property; with anodize, it is a builder skill.** On a kit
radio, purchased properties win — that is the buildability rule applied
to electrons.

## 9. The aggregate finding: widen the placed-birdie strategy from switchers to every oscillator

The placed-birdie strategy (Strategy Chapter 7 §5) currently governs
**switching regulators**: fixed frequency, spread spectrum off,
harmonics planned out of every band on a spreadsheet (open question E3).
The additions quietly grew a second population the same logic must
cover: **fixed-frequency crystal oscillators**, each producing a comb of
harmonics at exactly-predictable frequencies. The box now contains at
least:

| Oscillator | Typical frequency | Harmonics near or in amateur bands |
|---|---|---|
| Ethernet PHY reference | 25 MHz | **2nd = 50.000 MHz — the exact lower edge of 6 m** |
| GPS module TCXO | typically 26 MHz (confirm per module) | **2nd = 52 MHz — inside 6 m** |
| CM5 main oscillator | 54 MHz (Pi 5 family reference design; confirm at the Q1 datasheet review) | **Fundamental = 54 MHz — the exact upper edge of 6 m** |
| RP2350 crystal (on board 5 directly since item 4, 2026-09-15; was on the Pico 2 — confirm frequency at B2) | 12 MHz | 2nd = 24 MHz (below the 12 m band's 24.89 MHz — clear, but close enough to list) |
| Codec master clock (board 4, analog side) | 24.576 or 49.152 MHz (Q2 selection) | 49.152 MHz sits between 12 m and 6 m — clear; deliberate, and already on the analog side by design |
| Si5351 references (board 4) | 25–27 MHz TCXO | Same neighborhood as the PHY/GPS crystals — plan together |
| Every switcher (boards 5, 6, 8) + NVMe drive's own converters | Various | Already E3's subject |

Three of the new clocks bracket or hit the 6 m band — the band this
radio explicitly extends to, and the one the T41 lineage never had to
protect. None of this is cause for alarm: **crystal harmonics are the
best-behaved noise that exists** — narrow, stationary, and predictable to
the hertz, which is precisely what the placed-birdie strategy is built
to handle. But they must be *on the spreadsheet* to be placed. A 50.000
MHz birdie discovered at bring-up looks like a mystery; the same birdie
predicted on a spreadsheet row is a checkmark.

**Recommendation:** E3's spreadsheet widens from "every regulator +
backlight boost" to **"every oscillator in the box — switchers and
crystals — versus all band harmonics,"** with the table above as its
seed. Where a crystal harmonic lands in-band and measurement shows it
matters, the mitigations are the usual ones in escalating order:
containment (the can it already lives in), layout distance, and — only
if measurement demands — choosing an alternate crystal frequency for
the offending part (GPS modules and PHYs both exist with different
references).

## 10. The V1 state list, updated for the new worst case

V1's receive-time birdie survey enumerates digital-island states. The
additions change the honest worst case to:

> idle · DSP under load · display animating · HDMI monitor attached ·
> USB flash-drive copy · **USB audio streaming to a tethered host
> (digital-mode session profile)** · Ethernet plugged, gigabit, passing
> traffic · **Ethernet plugged, idle** (1000BASE-T idles are not silent —
> §2) · **Ethernet forced to 100 Mb (the documented fallback, measured
> so its benefit is known before it is needed)** · NVMe installed and
> writing · **NVMe socket empty (A/B baseline)** · **GPS powered and
> tracking** · **amplifier key line connected to a dummy relay load,
> radio cycling T/R** (exercises the key-up click path of §6)

Each bolded state exists because a specific mechanism in this analysis
predicts it will differ from its neighbor. A state that never differs
can be dropped from the *routine* regression run after two clean
surveys — the ledger in `docs/internal/audit/` will show when that
point is reached.

## 11. Summary table

| Addition | New emission? | Spectrum vs. HF bands | Duty cycle | Dominant path | Verdict |
|---|---|---|---|---|---|
| Gigabit Ethernet | Yes — broadband + PHY crystal comb | Overlaps everything below ~100 MHz; 2nd harmonic of the PHY crystal at 50.000 MHz | **Continuous even when idle** | Cable common-mode | Loudest addition; magjack + bonding specified; EEE off; 100 Mb fallback documented; field use = unplugged |
| USB audio function | No new hardware | 8 kHz microframe comb, VHF fundamentals | Continuous **during weak-signal operation** — worst correlation | Cable common-mode | Existing per-port treatment correct; V1 must test the streaming profile explicitly |
| Second USB-C (host) | Only if its 5 V limiter were a switcher | As above | Bursty | Cable + VBUS | Require a linear load switch; otherwise nothing new |
| M.2 / NVMe | Yes — the *drive's* own unpublished switchers | Unknown until measured | Write-correlated; empty socket silent | Radiated in-zone + 3.3 V rail | A/B in V1; validated-drive recommendation in the build guide |
| DATA jack | No | — | Passive | Ground loop + rectification via attached gear | Per-pin treatment already specified; internal tap routing is a layout-review item |
| Amplifier key line | Transition clicks only | Broadband, microseconds | T/R edges only | Key cable + external relay | Un-mute must wait for amp-release settle — firmware sequencing item |
| External amplifier operation | Not during receive | — | TX only | Field strength on every existing path | **~10 dB margin erosion at legal limit — add V3a full-power ingress test** |
| Alodine enclosure | **Removes** paths | — | — | — | Seam bonding becomes a purchased property, not builder skill |

## 12. What changes in the design record

Folded back into the Strategy as part of this analysis (same revision):

1. **E3 widened** to every oscillator in the box, seeded with §9's table.
2. **V1 state list** updated per §10.
3. **V3a** (full-station-power ingress with the amplifier keyed by the
   radio's own key line) added to the verification protocol.
4. **Receive un-mute after amplifier-key release settle** added to the
   Chapter 12 sequencer description.
5. **Board 5 requirement**: the host port's 5 V current limiter is a
   linear load switch, not a converter.

Nothing in this analysis reverses a committed decision. Every addition
was committed alongside its containment; what this analysis contributes
is the correlation cases (USB audio during weak-signal work, key-up
clicks at un-mute, kilowatt-scale ingress), the aggregate clock
inventory, and the measurement states that turn each predicted mechanism
into a pass/fail row in the V1 ledger.

## Appendix: the computed clock plan

The frequency-planning half of this analysis is arithmetic, so it was
computed rather than eyeballed: [clock_plan.py](clock_plan.py) (this
directory, standard library only) checks every oscillator's harmonic
comb against every band edge with realistic tolerances (±100 ppm
crystals, ±3% switchers), and scans candidate switching fundamentals
for the one whose low-order harmonics stay out of every band. Re-run it
whenever a clock is added or changed; its output is E3's seed.

**Scope honesty:** this simulates *placement* — where spurs can land —
which is the half of the problem that is pure arithmetic. It cannot
simulate *amplitude*: how strong any spur is depends on layout,
coupling, and shielding, which no computation without board geometry
can provide. That is what the V1/V2 measurements are for. A "hit" below
means "needs a containment plan," not "will be audible."

### Crystal harmonics vs. bands (computed, tolerance-widened)

| Oscillator | Harmonic | Frequency (MHz) | Result |
|---|---|---|---|
| Ethernet PHY reference (25 MHz) | 1× | 25.0000 | near miss: 10 kHz above 12 m's top edge |
| Ethernet PHY reference | 2× | 50.0000 | **IN 6 m** (exact lower edge) |
| GPS module TCXO (26 MHz typ.) | 2× | 52.0000 | **IN 6 m** |
| CM5 main oscillator (54 MHz) | 1× | 54.0000 | **IN 6 m** (exact upper edge) |
| RP2350 crystal (12 MHz; on board 5 since item 4) | — | — | **all harmonics clear** |
| Codec MCLK 24.576 MHz | — | — | **all harmonics clear** |
| Codec MCLK 49.152 MHz | — | — | **all harmonics clear** |
| Si5351 TCXO, 25 MHz option | 2× | 50.0000 | **IN 6 m** |
| Si5351 TCXO, 26 MHz option | 2× | 52.0000 | **IN 6 m** |
| Si5351 TCXO, 27 MHz option | 2× | 54.0000 | **IN 6 m** |
| USB HS microframe comb (8 kHz) | comb | — | in every band by construction (25 lines across 160 m alone) — treated as §3's envelope problem, not a placement problem |

Three conclusions the table forces:

1. **6 m cannot be protected by frequency choice.** All three common
   reference-crystal frequencies (25, 26, 27 MHz) put a 2nd harmonic in
   or at the edge of 6 m, and the CM5's own 54 MHz oscillator sits at
   its top edge. Containment — cans, layout, zoning — carries the 6 m
   band, period. This retroactively strengthens the GPS own-can
   decision and the board-5 shield can's job description.
2. **The audio-domain clocks are the clean ones.** Both codec master
   clock options and the RP2350's 12 MHz crystal miss every band with
   every harmonic — the clocks physically nearest the analog signal
   path are the best-placed. No action needed; worth knowing it is
   already right.
3. **The 25 MHz PHY fundamental sits 10 kHz above 12 m's top edge** —
   within TCXO drift plus doppler of nothing, but a spot-check
   frequency for V1 on 12 m nonetheless.

### Switching-frequency scan (computed, ±3% tolerance)

Best candidates by "lowest harmonic order that can land in any band"
(higher = better, since amplitude falls with order):

| Fundamental | First in-band harmonic | Band it eventually hits |
|---|---|---|
| **840–845 kHz** | 12× | 30 m |
| 1510 kHz | 12× | 17 m |
| 345 kHz | 10× | 80 m |
| 2115–2165 kHz | 10× | 15 m |

No fundamental keeps *every* harmonic out of every band through 54 MHz —
±3% tolerance windows close the gaps above roughly the 10th order — so
the plan is: **placement carries the strong low-order harmonics
(≤ 10×), containment carries the weak high orders.** The 840 kHz window
is the current best seed for board 8's switcher selection; E3 re-runs
the scan against the actual converter's programmable-frequency options
when the part is chosen.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-18 | First edition, analyzing the same day's committed additions: Ethernet, second USB-C + USB audio, NVMe, DATA jack, amplifier key + external-amplifier operation, GPS, and the alodine finish recommendation. |
