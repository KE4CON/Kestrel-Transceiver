# The Kestrel Feature Set

*Every committed feature of the radio in one place, organized by
category, each traceable to a decision in the design record — followed
by honest comparisons against the IC-7300MK2 (the benchmark) and the
IC-7610 (the next rung up, and Kestrel's closest architectural cousin),
with the IC-7760 flagship as context — all built from spec
verifications against live sources. August 2026.*

## In a nutshell

This document is the radio in table form: what Kestrel is committed to
being, as of Strategy Rev 1.17, with the feature set formally closed
(build log 2026-08-19 (e)). One honesty rule governs the comparison
tables and is worth stating before any row is read: **Kestrel is a
design; the Icoms are shipping products with measured numbers.** Where
Kestrel's cell says a number, it is a design target or an architectural
capability, not a measurement — the FCC test plan and the V-protocol
exist to turn these cells into measured facts. Where Kestrel genuinely
does not compete, the table says so plainly. Where Kestrel
structurally exceeds both radios (open compute, network API, GPS time,
storage, price class), the table says that plainly too.

## 1. The feature set

### General

| Feature | Kestrel commitment |
|---|---|
| Class | 100 W HF + 6 m software-defined transceiver — the owner's own radio, designed and published openly (item 19, 2026-08-31), not a kit product |
| Bands | 160 m through 6 m, including 60 m |
| Modes | SSB, CW, digital (three routes); AM/FM per the ported Phoenix chain |
| Supply | 13.8 V nominal; full performance 11.5–15.0 V; survives 40 V transients |
| Build model | Hand-assembled from bare boards and a Mouser/DigiKey bill of materials, with **fine-pitch parts placed by fab assembly** (item 19). Others are welcome to build it; the design is not bent to guarantee a hand-only path |
| License | GPLv3 (code), TAPR OHL (hardware), CC BY-SA 4.0 (docs) |
| Compute | Raspberry Pi CM5, 16 GB RAM, 32 GB eMMC + RP2350 real-time coprocessor |
| Boards | Nine, split at the determinism boundary |

### Receiver

| Feature | Kestrel commitment |
|---|---|
| Front end | **Direct sampling in, direct up-conversion out, built that way from the start** (item 27, 2026-08-31): an AD9445-class ADC at 122.88 MSPS, an ECP5 FPGA doing both conversions, an AD9744 DAC. No detector, no exciter mixer, no local oscillators. *(The earlier two-step plan — a Tayloe "Rev A" first, direct sampling as a later "Rev B" — was dropped under Rule #1: the board is drawn once.)* |
| Receiver target | ~105 dB reciprocal mixing dynamic range, the IC-7300 MK2's number — achievable with a preselector stage, not automatic from the converter alone |
| Second receiver | **Planned** (promoted from provisioned 2026-08-19) — diversity, noise-cancelling, split/pileup monitoring; interface reserved (channel + pin), reference-T41 adapter experiments inform the build |
| RX antenna loop | In/out BNC pair with bypass relay — external preamps, filters, RX-only antennas |
| "Time machine" | ~90 min continuous I/Q ring in RAM (un-gated by 16 GB) — scroll back and decode what you missed |
| Attenuation | Dual PE4312 step attenuators (V12.6 RF board) |

### Transmitter

| Feature | Kestrel commitment |
|---|---|
| Power | 100 W, RD70HVF1C push-pull pair — 6 m at full power, in-spec |
| Thermal | Three-step graceful foldback (100→50→25 W), never a silent hard trip |
| Duty | FT8-class continuous duty within the 0.25 °C/W sink budget |
| Break-in | **Full QSK (PIN-diode, silent) and semi break-in** — vs. the benchmark's relay clatter |
| Amplifier keying | Sequenced RCA line — asserted first, released last, un-mute delayed |
| Spurious | −43 dB HF / −60 dB 6 m verified per the FCC test plan (V6/T3/T4) |

### Antenna system

| Feature | Kestrel commitment |
|---|---|
| Internal ATU | Board 9, L-network, 3:1 at 100 W guaranteed (stated honestly), per-frequency memories |
| Port protection | Static bleed + gas-discharge tube + Field-Day-rated RX limiter |
| Transverter | Reserved IF port; 2 m / 70 cm by transverter with sequenced keying |

### Display and control

| Feature | Kestrel commitment |
|---|---|
| Built-in | 7″ 1280×800 IPS, capacitive touch (optional — every function reachable by key/encoder) |
| Console mode | Rear HDMI: full re-layout on any monitor, both displays simultaneous |
| Physical controls | 18 keys (one TUNE), 4 encoders, RP2350-debounced |
| Front panel | Front Panel Express machined + engraved control legends |
| CAT | Kenwood TS-480 emulation, USB and network |
| Network API | TCP/JSON control + binary streams (spectrum, I/Q, **and audio**) + **KISS-TCP** (native packet/APRS; APRS-Command connects directly) — unlimited clients |

### Connectivity and I/O

| Feature | Kestrel commitment |
|---|---|
| Network | Gigabit Ethernet (no Wi-Fi, deliberately — cable unplugs in the field) |
| USB | USB-C gadget: **2–3 virtual serial ports** + sound card, to one computer; USB-C host (keyboard, flash drive). A second computer is served over the network, not USB — the CM5 has one device controller |
| Storage | M.2/NVMe socket (~90 h of I/Q per 500 GB) |
| Time/position | GPS receiver + battery-backed RTC — FT8-grade time everywhere, grid square automatic |
| Audio I/O | Mic (front), headphones (front), internal speaker (class-AB amp), 6-pin DATA jack (fixed-level, PTT, squelch) |
| CW | Key/paddle jack, RP2350 keyer — **straight key, iambic A, iambic B**, one jack, selectable mode (38 µs key-to-RF) |

### Power and field operation

| Feature | Kestrel commitment |
|---|---|
| Receive draw | ~13–20 W → ~13–18 h on a 20 Ah LiFePO4 (computed, to be measured) |
| Battery page | Live volts / amps / session watt-hours in the UI |
| Brownout | Clean state-save and shutdown below 10.5 V; protection rides through anything |
| Updates | A/B tryboot — a failed field update can never brick the radio |

### Software (committed backlog, post-first-light)

| Feature | Status |
|---|---|
| Self-hosted digital modes (WSJT-X on the radio itself) | Committed — route 1 |
| **FreeDV RADE digital voice as a native mode** — ML+DSP voice at −2 dB SNR in ~1.5 kHz, on the mode button like SSB (the FlexRadio integration model, via the open-source `rade_c` library). Runs on Pi 4/5-class compute — which is the CM5 by design; zero hardware impact. The T41 cannot run this; Kestrel can — the compute bet paying off (added 2026-08-28, build log item 14) | Committed backlog |
| Voice keyer + CW memory keyer | Committed backlog |
| RX/TX audio + I/Q recording | Committed backlog |
| Waterfall persistence/recall | Committed backlog |
| Spectral-subtraction noise reduction, CW decoder | Planned (CM5 headroom reserved) |

## 2. Kestrel vs. IC-7300MK2

Specs verified against live sources 2026-08-19 (Icom's own pages plus
DX Engineering and GigaParts; full citations in build log entry (g)).
The MK2 is the natural comparison: same power class, same supply
voltage, same street-price neighborhood as a well-equipped Kestrel
build. **Kestrel cells are design commitments; MK2 cells are a shipping,
measured product** — that asymmetry is real and stated per row where it
bites.

| Dimension | Kestrel (design) | IC-7300MK2 (shipping, $1,499.95) |
|---|---|---|
| Power / bands | 100 W, 160–6 m | 100 W, HF + 50 MHz |
| Supply | 13.8 V (11.5–15.0 V) | 13.8 V ±15% |
| Receiver | **Direct sampling from the start, ~105 dB RMDR target** (item 27, 2026-08-31 — the old "Rev A Tayloe doesn't compete on numbers, by plan" caveat no longer applies; there is no Tayloe stage) | Direct sampling, ~105 dB RMDR (dealer-published; Icom states "+12 dB vs 7300"), −139 dBc/Hz phase noise — **measured, shipping** |
| Second receiver | **Planned** (channel + pin reserved; board 4 design pending) | None |
| Display | 7″ 1280×800 IPS touch | 4.3″ touch (resolution unpublished) |
| External display | HDMI, **full console re-layout** | HDMI, mirror of the 4.3″ UI |
| ATU | Internal, 3:1 at 100 W, frequency-keyed memories | Internal, 3:1 (16.7–150 Ω) |
| CW break-in | Full QSK **(PIN-diode, silent)** + semi | Full QSK (relay — the audible-clatter complaint) + semi |
| CW decoder | Planned (CM5 headroom) | **Built in, shipping** |
| Network | Gigabit Ethernet, **open API + KISS-TCP** | Ethernet, RS-BA1 v2 (proprietary, no server PC needed) |
| USB | USB-C serial + audio gadget, USB-C host | USB-C dual COM + audio |
| GPS / RTC | **Both — FT8-grade time off-grid, auto grid square** | Neither |
| RX antenna loop | In/out, BNC | In/out, SMA — same feature |
| Transverter port | Reserved IF port, sequenced keying | None |
| Storage / recording | NVMe socket (~90 h I/Q per 500 GB) + **90-min RAM time machine** | SD card, QSO audio |
| Digital modes | Three routes incl. **self-hosted WSJT-X — no PC at all** | USB sound card + FT8 preset (PC required) |
| Field power story | Battery page, brownout handshake, ~13–18 h RX on 20 Ah | 0.7 A RX standby — **leaner than Kestrel's compute-rich draw** |
| Openness | GPLv3 + TAPR OHL, every schematic published, **not sold** — the owner's own radio, shared openly (item 19, 2026-08-31; ~~kit~~) | Closed commercial product |
| Maturity | Design (Rev 1.17); nothing measured yet | 100,000+-unit lineage, warranty, reviews |

**The honest summary:** the MK2 ships today with a *measured* receiver, where
Kestrel has a design target and no measurement yet — that gap is real and stays
real until the bench says otherwise. Kestrel's
case is structural: open compute with 16 GB of RAM, a real display,
GPS time, storage, a network API instead of a licensed Windows
application, silent QSK where the MK2 clatters, and a second-receiver
path the MK2's architecture simply does not have. Different theories
of what a 100 W radio is.

## 3. Kestrel vs. IC-7610

The IC-7610 is the actual next rung above the MK2 — verified in current
production as the **IC-7610-32** revision (August 2025: internal
updates, DPD clean-transmit), **$3,999.95** at DX Engineering, sitting
exactly where expected in Icom's ladder: $1,500 MK2 → $4,000 7610 →
$7,000 7760. It is also **Kestrel's closest architectural cousin** in
the entire lineup: dual independent receivers, an RX antenna loop, a
transverter port, and first-class I/Q access — read the table and the
resemblance to Kestrel's committed set is striking.

| Dimension | Kestrel (design) | IC-7610-32 (shipping, $3,999.95) |
|---|---|---|
| Power / bands | 100 W, 160–6 m | 100 W, 160–6 m |
| Supply | 13.8 V | 13.8 V, 23 A TX |
| Receiver | **Direct sampling from the start**, ~105 dB RMDR target (item 27, 2026-08-31) | Dual independent direct sampling, per-receiver DIGI-SEL, **110 dB RMDR — measured, shipping** |
| Second receiver | **Planned** — closing this specific gap is a stated project goal (channel + pin reserved; board 4 design pending) | **Shipping, fully independent, with its own scope — the feature Kestrel's plan now targets directly** |
| Display | 7″ **1280×800** IPS touch | 7″ 800×480 touch |
| External display | HDMI, full console re-layout | DVI-D, mirror |
| ATU | 3:1 at 100 W, frequency memories | 3:1 (16.7–150 Ω) |
| CW break-in | Full QSK (**PIN, silent**) + semi | Full + semi (T/R technology unpublished) |
| CW decoder | Planned | **None** — RTTY/PSK decode only, CW needs a PC |
| Network | Gigabit Ethernet, open API + KISS-TCP | LAN with the RS-BA1 server **built into the radio** (controlling PC still runs Icom's licensed client) |
| USB | USB-C gadget + USB-C host | 2× USB-B + front USB-A; **dedicated USB 3.0 I/Q output** |
| GPS / RTC | Both | Neither |
| I/Q access | **Radio records itself**: NVMe (~90 h/500 GB) + 90-min RAM ring | Streams I/Q out; a PC does the recording |
| Digital modes | Self-hosted — no PC at all | USB sound card, PC required; **no FT8 preset** (never reached the 7610) |
| Antenna ports | 1× SO-239 + RX loop + transverter IF | 2× SO-239 + BNC RX loop + BNC transverter — **the closest port-set match in the lineup** |
| Scope | GPU-rendered, budget essentially free | Dual scopes, 100 dB — excellent, fixed-function |
| Receive draw | ~13–20 W (~1.1–1.6 A) | **3.0 A standby ≈ 41 W** — the dual-receiver FPGA is thirsty |
| Weight | Luggable target, not yet built | 8.5 kg |
| Openness | GPLv3 + TAPR OHL | Closed |

**The honest summary:** the 7610 ships today with dual *measured*
receivers — that remains the $4,000 argument, since Kestrel's second
receiver is now **planned rather than merely provisioned** (2026-08-19)
but is still a design on paper, not silicon on a bench. Closing that
gap — matching the MK2, approaching the 7610 — is now stated project
policy rather than an aspiration read between the lines. Everything
else cuts the other way, and one row
cuts surprisingly: **the 7610 draws roughly 41 W on receive standby —
two to three times Kestrel's computed budget** — so the radio Kestrel
most resembles architecturally is *less* field-viable than the
compute-rich Kestrel, not more. Add the sharper display driving a real
console instead of a DVI-D mirror, GPS time, self-contained digital
modes and recording, silent QSK, and the price class, and the shape of
Kestrel's bet is clearest against exactly this radio: **the 7610 is
Kestrel's committed feature set, shipped as a sealed appliance, minus
the computer.**

> **NOTE:** Verification flags for this section: the 7610's T/R
> switching technology is unpublished (as with the 7760); its phase
> noise figure and the USB 3.0 designation of the I/Q port rest on
> Icom's technical-report PDF via secondary sources; the absence of
> the FT8 preset rests on era discussions plus an unreadable firmware
> changelog. The 110 dB RMDR and all prices are from Icom's and the
> dealers' live pages.

## 4. The flagship, for context: IC-7760

The IC-7760 ($6,999.95, verified) is Icom's current flagship — above
the IC-7610, far above the MK2 — and it is a genuinely different class
of machine: 200 W at 100% duty from a 65 V LDMOS deck running on **AC
mains**, dual fully-independent direct-sampling receivers, and a
separated control head linked to the RF deck over ordinary Ethernet
(up to 100 m, or across a home LAN). The comparison is worth making
precisely because Kestrel keeps arriving at the same *architectural*
answers by different means.

| Dimension | Kestrel (design) | IC-7760 (shipping, $6,999.95) |
|---|---|---|
| Power | 100 W, thermal foldback | **200 W at 100% duty**, DPD-cleaned transmit |
| Supply | 13.8 V — **a field radio** | **AC mains only** (90–264 V) — a base station, structurally |
| Receivers | One + second provisioned | **Two, fully independent, shipping** — 110 dB RMDR (compiled spec), DIGI-SEL preselector |
| Control surface | 7″ panel on the radio + HDMI console + network API | Separated head (7″ 800×480 + 2.4″ sub) over LAN; DVI-D out; up to 5 heads |
| Remote operation | Ethernet + open API, any client | Head-to-deck over LAN/Internet, no PC — **the same idea, proprietary** |
| ATU | 3:1 internal | 3:1 internal (relay) |
| CW break-in | Full (PIN, silent) + semi | Full + semi (T/R mechanism unpublished — flagged in verification) |
| CW decoder | Planned | None mentioned |
| I/Q access | NVMe recording + network streams + RAM ring | **USB 3.0 I/Q output, shipping** |
| Antenna ports | 1 + RX loop + transverter IF | **4× SO-239** + transverter + RX loop (BNC ×2) |
| GPS / RTC | Both | Neither |
| Native packet/APRS | KISS-TCP committed | None |
| Weight | Luggable target, not yet built | 15.8 kg deck + 2.3 kg head |
| Openness | Fully open | Closed |
| Price | Parts cost — no verified total yet; plausibly ~⅕ the 7760 | $6,999.95 |

**The honest summary:** the 7760 is the better radio by most measured
axes — that is what $7,000 of shipping flagship buys. What the
comparison actually shows is convergence: the 7760's marquee ideas —
the control surface separated from the RF deck over Ethernet, remote
operation without a PC, I/Q as a first-class output, an RX antenna
loop, a transverter port, full-and-semi break-in — **are all in
Kestrel's committed feature set**, arrived at independently from a
$6 microcontroller and an open compute module. And two things the
flagship cannot do at any price: run from a battery on a summit (the
7760's deck is mains-only), and show you its schematics.

> **NOTE:** Verification flags carried forward honestly: the MK2's
> 105 dB RMDR is dealer-published (Icom states only "+12 dB"; one
> European dealer claims 113 dB — unconfirmed); the 7760's 110 dB is
> a spec-compilation figure, its Sherwood close-spaced measurement
> circulates secondhand at ~99 dB, and its T/R switching technology is
> published nowhere we could reach. None of these change any row's
> conclusion.

## 5. The software growth roadmap (post-first-light)

*Added 2026-08-28, prompted by the FreeDV RADE announcement. The
founding compute bet — a Linux computer with the signal path inside it,
instead of a microcontroller — means every piece of open-source amateur
software is a candidate capability. None of the items below changes a
schematic; all of them wait for a working SSB radio first; every
transmit mode falls under the FT8-class duty-cycle derating policy.
The shared enabler is the build-log item 14 plumbing (virtual audio
routing between the radio application and Linux programs, plus the
DATA entry in the mode state machine): build that once, and most of
this list becomes an installation rather than a project.*

### Self-hosted modes (the RADE lane)

| Capability | What it gives the operator | Software (all open source) |
|---|---|---|
| **FreeDV RADE** (committed, §1) | Digital voice at −2 dB SNR in ~1.5 kHz — clean 8 kHz-quality audio where SSB is unreadable; a mode-button mode via the FlexRadio integration model | `rade_c` library |
| JS8Call | Keyboard-to-keyboard conversation and relaying at FT8-class weak-signal levels | JS8Call |
| Classic digital suite | PSK31, RTTY, Olivia, and dozens more | fldigi |
| WSPR, both directions | Transmit as a propagation beacon *and* receive/report to wsprnet — the GPS-disciplined clock makes Kestrel unusually well suited | wsprd |
| SSTV | Picture modes on the touchscreen | QSSTV |
| Winlink email over HF | Real email with no internet — the emergency-communications flagship | Pat client + ARDOP modem |
| Open HF data | Winlink-adjacent open data transfer | FreeDATA |
| HF APRS | 300-baud packet on 30 m; Kestrel as an HF APRS gateway talking to the owner's own APRS-Command software | Direwolf |
| **PACTOR 3/4 Winlink via the owner's SCS P4dragon DR-7800 modems** | The modem's audio/PTT plug into the rear DATA jack (its designed purpose), control via the USB host port, Pat drives it natively — fully self-hosted high-performance Winlink with hardware already owned, zero schematic impact | Pat (SCS PACTOR transport) |

**VARA, honestly, in three tiers (2026-08-28):** (a) works today via an
attached PC on the USB audio gadget + CAT — fully supported; (b)
self-hosted under Wine + Box64 emulation on the CM5 — community-proven
on Pi-class hardware, experimental, post-first-light; (c) never as a
native mode — closed source. The owner's SCS PACTOR modems cover the
high-performance Winlink role natively, easing the VARA pressure. The
open path remains ARDOP/FreeDATA.

### Network capabilities (the Ethernet jack's second life)

| Capability | What it gives the operator |
|---|---|
| Full remote operation | Panadapter, audio, and control in a web browser from anywhere — a headline feature of $4,000-class rigs, as a server process here |
| Reverse Beacon / PSK Reporter feeding | The idle radio decodes and reports what it hears — contributes to the worldwide propagation picture and measures the owner's own antenna |
| On-radio logging + cluster | Log, DX cluster, and POTA/SOTA spots on the 7″ screen, no shack PC |

### Receive-quality upgrades (the machine-learning lane RADE opened)

| Capability | What it gives the operator |
|---|---|
| Neural noise reduction (RNNoise / DeepFilterNet class) | Better-than-classical-DSP noise reduction on SSB, running on the CM5 — competing with the DSP of rigs ten times the price, delivered as a software update |
| ML-assisted CW decoding (further out) | Multi-signal, band-wide decode as an evolution of the ported Phoenix decoder |

### Why this section exists

The T41 the project descends from can run none of this — not for lack
of cleverness but for lack of compute and an operating system. Every
row above is the founding analysis paying out: the radio was designed
so that capabilities invented *after* it ships can still land on it.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.4 | 2026-09-20 | Brought current with the decisions since: the Rev A / Rev B two-step is gone (item 27 — the front end is direct sampling and direct up-conversion from the start), and the "kit" framing is replaced by item 19's position (the owner's own radio, shared openly, fine-pitch parts placed by fab assembly). |
| 0.3 | 2026-08-19 | Second receiver moved from *provisioned* to *planned* throughout, reflecting the user's direct commitment to close that gap against the IC-7610 — the general feature table and both comparison tables' rows and honest-summary paragraphs updated. |
| 0.3 | 2026-08-28 | FreeDV RADE added to the committed backlog (§1) and the new §5 software growth roadmap added: self-hosted modes, network capabilities, and ML receive upgrades, with the shared item-14 plumbing named as the one enabling investment and the VARA-is-proprietary caveat recorded. |
| 0.2 | 2026-08-19 | The user corrected the lineup: the IC-7610 is the next rung above the MK2 (the 7760 is the flagship two rungs up). Section 3 is now the verified IC-7610-32 comparison ($3,999.95, current production) — Kestrel's closest architectural cousin, and the source of the day's best finding: the 7610 draws ~41 W on receive standby, two to three times Kestrel's computed budget, making the kit the more field-viable of the two. The 7760 material moves to §4 as flagship context. |
| 0.1 | 2026-08-19 | First edition: the complete committed feature set at Strategy Rev 1.17, plus verified comparisons against the IC-7300MK2 and IC-7760. |
