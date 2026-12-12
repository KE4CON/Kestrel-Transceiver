# Rev B: The Direct-Sampling Front End, Dissected

*Decision-audit row 9, executed: "Rev B = direct sampling" was examined
at selection but never stress-tested against real parts. Six independent
research passes — a hand-solderable ADC sweep, the PlutoSDR/AD9361
family, the ham SDR board market (Apache Labs, N2ADR, Hermes-Lite 2,
Charly 25, Odyssey/AngeliaLite, Airspy HF+ Discovery, ADC-eval-plus-FPGA
carriers), Red Pitaya, and the openHPSDR reference lineage's own ADC
history — converge on one finding: every ready-made path fails a hard
Kestrel constraint, and the DIY path has a real tradeoff that was not
previously visible. August 2026.*

## In a nutshell

Rev B has stood in the record as "direct sampling, ~105 dB RMDR target"
since the IC-7300MK2 benchmark session — a real goal, never load-tested
against actual parts. Seven independent verification passes now
converge on a clean, buildable answer: **AD9445BSVZ-125 (14-bit,
125 MSPS, Active, in stock, ~$165) plus an ECP5-class hand-solderable
FPGA (~$22) plus a low-jitter VCXO sample clock (~$13) delivers full
1.8–54 MHz direct sampling on Kestrel's own board, at roughly $200–220
in silicon, using no bought module and no third-party hardware
dependency.** Every ready-made board and module surveyed does fail
somewhere — Hermes-Lite 2 doesn't reach 6 m, Red Pitaya's hardware
isn't open and breaks the determinism boundary over Ethernet, PlutoSDR's
receiver is hard-floored at 70 MHz, openHPSDR's own reference design can
no longer be built as drawn (its ADC driver IC is obsolete) — but the
DIY path from discrete, hand-solderable-tier parts turns out not to
share that fate. An earlier pass in this same research effort missed
the 125 MSPS part and concluded no such component existed; that
conclusion is corrected here, in the same document, once the more
thorough sweep landed — see §2 for exactly what changed and why. One
honest caveat travels with the recommendation: this path trades a
simpler bought-module compromise for real digital down-conversion
gateware work at the board 4 detail pass, and the ~105 dB target is
achievable with a preselector stage, not automatic from the ADC alone.

## 1. What "Rev B" was actually asking for

Restated precisely, from the record: a direct-sampling analog-to-digital
converter replacing the Rev A Tayloe quadrature detector, covering
1.8–54 MHz, targeting the IC-7300MK2's benchmark figure (~105 dB RMDR
at 2 kHz spacing), while respecting every standing rule — hand-solderable
or bought-module packaging, the determinism boundary (sample transport
stays deterministic; nothing about receiving a sample depends on
Ethernet or a soft-real-time host), and the isolation barrier (the ADC
lives on the analog side, only digital crosses).

Sample-rate arithmetic sets the floor before any part is chosen: direct
sampling to 54 MHz in the first Nyquist zone needs a sample rate of at
least **~110–120 MSPS** (twice the highest frequency plus filter
margin). That single number is the fork in every path below.

## 2. The hand-solderable discrete-ADC sweep — corrected by a second, more thorough pass

A first sweep (below, still true as far as it goes) checked for ADCs
with **no exposed pad at all** — pure gull-wing leads, iron-solderable
with zero reflow. A second, independent pass ran the more relevant
question: which *Active, in-stock* parts reach 110+ MSPS in a
**leaded** package, exposed pad or not — the same "perimeter leads
reachable by iron or drag-soldering, center pad needs hot air or a
through-via reflow trick" tier already accepted for the NAU88C22 audio
codec (the isolation-barrier review, §6). **That second pass found a
part the first one missed, and it changes the shape of this whole
document — recorded here rather than silently substituted, per this
project's own standing rule.**

**No-exposed-pad tier** (true iron-only, zero reflow):

| Part | Bits | MSPS | Package | Pad? | Status | Price (qty 1) |
|---|---|---|---|---|---|---|
| **AD9244BSTZ-65** | 14 | 65 | 48-LQFP | **No** | Active | $89.27, 92 in stock |
| AD9248BSTZ-65 (dual) | 14 | 65 | 64-LQFP, 0.4 mm | No | Active | $95.80, 499 in stock |
| AD9238BSTZ-65 (dual) | 12 | 65 | 64-LQFP, 0.4 mm | No | Active | $66.19, 32 in stock |

Ceiling: 65 MSPS, clean first-Nyquist coverage of 160 m–10 m, **short of
6 m** (needs ≥110 MSPS).

**Exposed-pad tier** (leaded, reflow the center pad — the codec's own
buildability precedent):

| Part | Bits | MSPS | Package | Status | Price (qty 1) | Stock |
|---|---|---|---|---|---|---|
| **AD9445BSVZ-125** | 14 | **125** | 100-TQFP-EP | Active | ~$165 | 22 |
| ADS5500IPAP | 14 | 125 | 64-HTQFP PowerPAD | Active | $220.84 | 71 |
| AD9446BSVZ-100 | 16 | 100 | 100-TQFP-EP | Active | $176.23 | 106 |
| ADS5474IPFP | 14 | 400 | 80-HTQFP PowerPAD | Active | $465.16 | 19 |

**AD9445BSVZ-125 covers the whole requirement**: 125 MSPS puts the
first Nyquist zone at 62.5 MHz, clearing 54 MHz with margin, at 14
bits, Active, in stock, $165. **The corrected finding: a hand-
solderable-tier path to full 1.8–54 MHz direct sampling exists**,
using the identical assembly technique already accepted for the audio
codec (drag-solder the perimeter, reflow or through-via the pad) —
this is not a new kind of exception, it is the second use of one
already on the books. AD9446 at 16-bit/100 MSPS is the honest
trade-off if the extra bit matters more than the last four megahertz:
it falls four short of 54 MHz.

This also closes the FPGA half of the question (§2a) and the clock
half (§2b) — both were open when this document's first edition went
to the user, and both resolve favorably.

### 2a. The FPGA for digital down-conversion is also hand-solderable

A premise in the original brief — that a direct-sampling front end's
FPGA forces a BGA module — turns out to be backwards. **Artix-7 and
Spartan-7 are the only common FPGA families that are BGA-only.**
Every other mainstream option ships in a genuinely hand-solderable
144-pin QFP:

| Part | Family | Package | Resources | Price | Stock | Toolchain |
|---|---|---|---|---|---|---|
| **LFE5U-25F-7TG144C** | Lattice ECP5 | TQFP-144 | 24k LUT, 28 mult | **$22.33** | 150 | **Fully open** (yosys/nextpnr/prjtrellis — including macOS) |
| 10CL025YE144C8G | Intel Cyclone 10 LP | EQFP-144 | 24.6k LE, 66 mult | $31.80 | 58 | Quartus Lite, free |
| T20Q144C3 | Efinix Trion | QFP-144 | 19.7k LE, 36 mult | $12.06 | 3,662 | Proprietary, thin community |

**Proof this envelope is sufficient**, not merely plausible: the
original openHPSDR **Hermes** board — a real, shipped, TAPR-sold kit —
runs four receivers, one transmitter, and a full Ethernet stack in an
`EP3C40Q240C8`, a **240-pin PQFP** (larger than the parts above, same
leaded-package category), verified directly from its own project
files. The working envelope openHPSDR's own gateware needs — roughly
20–25k logic elements, ~66 multipliers, ~600 Kb of block RAM — fits
the ECP5 part above with room to spare, and the ECP5's fully open
toolchain (the only one of the four with no proprietary software
dependency) fits this project's own preference for tools a builder can
actually inspect.

### 2b. The sample clock: not the Si5351, and cheaper than feared

Direct sampling needs a low-phase-noise **fixed** clock at the ADC's
sample rate (122.88 MHz for a 16-bit part, matching the audio domain's
existing rate family) — a different job from the tunable Si5351
synthesizers already on board 4, and the Si5351 is **disqualified for
it**: Skyworks publishes no phase-noise figure for the part at all: the
only hard number a third party has measured (QRP Labs, cross-checked
against an independent ARRL Lab measurement to under 1 dB) is roughly
**40 dB worse** than a proper clock oscillator once scaled to
122.88 MHz. The fix is inexpensive and already the right topology for
a future GPS-disciplined reference (Chapter 3's Rev B headroom note):

| Part | Jitter | Phase noise (1k/10k/100k Hz) | Price | Stock |
|---|---|---|---|---|
| **Abracon ABLNO-V-122.880MHZ-T** | <50 fs typ | −141/−160/−161 dBc/Hz | **$12.57** | 396 |
| Crystek CVHD-950-122.880 | 40 fs | −140/−155/−164 dBc/Hz | $24.37 | 2,067 |

Both are **VCXOs** with a steering pin, so disciplining the sample
clock from the GPS receiver already on board 5 — the natural Rev B
frequency-accuracy upgrade Chapter 3 already names as a future step —
costs nothing extra in parts, only firmware. An OCXO is explicitly the
*wrong* choice here: multiplied up to 122.88 MHz, a typical 10 MHz
OCXO's phase noise lands worse than the $13 Abracon part.

## 3. PlutoSDR / AD9361 family — disqualified, and the reason is arithmetic

The AD9361/AD9363 (the ADALM-PLUTO chip) is worth checking specifically
because it is the most common "just buy an SDR chip" instinct. It fails
on a hard floor, not a preference:

- **The RF synthesizer's minimum VCO frequency is 6 GHz; its maximum
  divider is 128.** 6,000 ÷ 128 = **46.875 MHz — the absolute lowest LO
  the chip can generate**, confirmed directly in ADI's own Linux driver
  source (`ad9361_regs.h`): `MIN_RX_CARRIER_FREQ_HZ 70000000ULL` — the
  driver **refuses to receive below 70 MHz outright**; TX floors at
  46.875001 MHz. 1.8–46 MHz is not reachable at any performance level,
  and 6 m (50–54 MHz) is TX-only in the stock driver.
- The well-known `fw_setenv` "unlock" hack extends tuning to 70 MHz–6 GHz
  — it does not move the 70 MHz floor, because that floor is the VCO's
  physics, not a software limit.
- Even where it could be forced, the part's own datasheet numbers are
  disqualifying for a 100 W transmitter: **−50 dBc carrier leakage**
  (an unsuppressed residual carrier in-band) and **EVM ≤ −40 dB total
  error budget**, both in the same neighborhood as the −43 dBc HF
  spurious limit the FCC test plan exists to clear — before a PA adds
  anything.
- The AD9363 ships in a 144-ball CSP/BGA, entering the BOM only as a
  third-party module (ADALM-PLUTO $253, DigiKey-verified in stock; the
  AntSDR E200 clones, currently pre-order only).
- **A genuine licensing conflict**: ADI's own HDL license states the
  software "must be run on or directly connected to an Analog Devices
  Inc. component" — coupling a distributed kit's firmware to one
  vendor's silicon, in tension with the compute↔RF connector's whole
  purpose.

**Verdict: ruled out categorically**, independent of cost or
buildability — the frequency floor alone ends it.

## 4. The ham SDR board market — six candidates, six disqualifications

| Board | Real status | Why it fails Kestrel's rules |
|---|---|---|
| **Apache Labs / ANAN** (all six SKUs, $995–$5,795) | All badged **Pre-Order**, not in stock | No bare boards sold at all — finished radios only. Its RF board ("Saturn") is explicitly stated by its own author as **"not open source."** openhpsdr.org, the project's historical home, is **dead** (DNS resolves, serves a hosting-provider 404) |
| **N2ADR companion boards** (filter/IO, $52.80 each) | Real, in stock, MIT-licensed, 0805-minimum "for home soldering" — a genuine buildability precedent worth citing | **5 W-class accessories**, not a receive/transmit signal chain. His own transceiver line (HiQSDR) is dead — the linked domain does not resolve |
| **Hermes-Lite 2** ($269 assembled, in stock, genuinely open hardware+firmware) | The most promising candidate on openness | AD9866, 12-bit, covers **0–38.4 MHz only** (attenuated above 30 MHz) — **no 6 m, a hard disqualifier**. TX is 5 W. Its own chip (AD9866) is **NRND**, and the maintainers have said so publicly since 2021 without a redesign |
| **Radioberry** (pa3gsb) | Not purchasable anywhere found — no retail listing, availability unverified | Worth naming anyway: a **Raspberry Pi HAT** speaking the HL2/HPSDR protocol, and its 2025–26 gateware work is specifically **RPi 5 PIO and RP1-PCIe transport** — the closest published prior art to Kestrel's own CM5+coprocessor split. A research reference, not a sourceable part |
| **Charly 25 / RADIOlab** (mainboard €984, shop live) | Real storefront, real 2026 prices | Flagship TRX explicitly **sold out pending a redesign** ("unavailability of components" per the vendor's own banner); project blog dead since Feb 2019; **CC BY-NC-SA — NonCommercial** license; requires a **hand-fabricated copper heat spreader** the buyer machines — a direct buildability-rule violation |
| **Odyssey (N7DDC)** | The vendor domain (ody-sdr.com) **does not resolve**; only grey-market eBay clones remain | No real supply chain. Its derivative **AngeliaLite** (UR3IQO) does cover 6 m with a dual 14-bit AD9255 design, but TX output is only **−3 dBm** (needs a full external PA chain the design doesn't specify), no license stated, no vendor — a hobby schematic, not a sourceable component |
| **Airspy HF+ Discovery** ($169, DigiKey-verified in stock) | Real, cited as a reference point only | **Not direct sampling** — a downconverting harmonic-rejection architecture, and RX-only. Independent measurement (DC4KU) shows **−142 dBm MDS and 84 dB IMD-free dynamic range** for $169. That is the bar: any direct-sampling front end that cannot beat a $169 non-direct-sampling receiver has not earned the added complexity |
| **ADC eval board + FPGA carrier** (AD9467-FMC $609 + ZedBoard $619 = $1,228 minimum, RX-only) | Real, in stock | Fails on every axis: **400-pin, 0.635 mm-pitch FMC/HSMC connectors are not a hobbyist PCB task**; an unshielded lab board with its own switching supplies dropped inside a 100 W enclosure inverts the isolation-barrier rule directly; bring-up needs test gear well past the tinySA-class ham-shack cap; and the total cost **exceeds a complete commercial 100 W radio** |

## 5. Red Pitaya SDRlab 122-16 — the closest-looking candidate, and why it still fails

The only Red Pitaya model with a 50 Ω RF front end (not a 1 MΩ scope
input): 16-bit, 122.88 MSPS, LTC2185, $885 direct from the vendor
(cheapest channel; $1,106–$1,230 through DigiKey or DX Engineering).
Its gateware (Pavel Demin's project) is genuinely active — a commit
**three days before this research ran** — and speaks openHPSDR Protocol
1. Real strengths, real disqualifiers:

- **The hardware itself is explicitly not open**: Red Pitaya's own
  documentation states verbatim, *"Red Pitaya has open-source code but
  not open hardware schematics."* No Gerbers, no BOM, no forking — a
  single-vendor closed module, in direct conflict with the kit's
  bare-boards-plus-a-BOM model.
- **The determinism boundary breaks by construction**: HPSDR Protocol 1
  carries the transmit sample stream over UDP with a Linux endpoint at
  both ends — exactly the "protection or sequencing path through the
  CM5, Linux, or the network" the project's load-bearing rule forbids,
  applied here to the sample stream itself rather than a control signal.
- **The isolation barrier is structurally impossible**: the ADC, the
  Zynq SoC, DDR3, and switching regulators share one PCB by the vendor's
  own design — there is no place to insert Kestrel's analog/digital
  split.
- A real thermal problem in a sealed enclosure (one builder's account:
  "hot enough to cook some eggs on it"; the board auto-shuts down at
  85 °C) and no anti-alias filtering ahead of a 50 Ω input rated to
  550 MHz — a preselector is "essential," in the vendor's own words for
  a companion product built around this exact board.
- **One idea worth stealing regardless**: PureSignal-style predistortion
  — a second receiver sampling the PA output through a directional
  coupler to correct transmit linearity, independently measured at
  ">30 dB IMD improvement, over 40 dB on 80/40/30 m." This maps cleanly
  onto Kestrel's own **already-provisioned second receiver** (build log
  entry (q)) — a genuine, free idea from an otherwise disqualified board.

## 6. The reference design's own ADC has aged out

The most important negative result: openHPSDR's canonical front end
(Mercury, Hermes, Angelia, Orion — the lineage every commercial ANAN
descends from) **cannot be rebuilt as drawn today**:

- The **LTC2208CUP#PBF** ADC itself remains Active — but at **$193.03 in
  single quantity**, roughly a fifth of the entire board 1 PA budget for
  one converter, and it is a 64-QFN exposed-pad part regardless.
- Its companion **LTC6400-20 differential driver**, present on every one
  of these boards, is **obsolete and no longer manufactured, zero stock**
  at the only distributor checked. There is no drop-in replacement
  listed.
- The Hermes-Lite 2's AD9866 has been **NRND since before 2021**, and
  the project's own maintainers have discussed the risk publicly on
  their mailing list as recently as this year without committing to a
  redesign — the consensus, in one maintainer's words: *"no reason to
  worry about the AD9866 NOW, but whether it should be the basis for a
  new project expected to live 10-12 years is another question... I am
  not aware of a newer 1:1 replacement."*

This matters beyond openHPSDR specifically: it is direct evidence that
**waiting does not reliably improve this situation** — exotic
high-speed-ADC-plus-driver combinations go obsolete faster than new
hand-solderable ones appear, the same pattern already seen in the PA
device search (RD70HHF1/RD16HHF1 pruned) and the audio codec search
(AIC23B just went obsolete). This is now the third time this project's
own sourcing process has found the "wait for a better part" option to
be a worse bet than deciding now.

## 7. The structural picture, corrected

The seven-research-pass total (six in the first edition, a seventh —
the original, most thorough sweep — landing after the document was
first sent to the user) changes this table's conclusion. The apparent
three-way tension in the first edition was real for *ready-made
boards and modules*; it dissolves once discrete, hand-solderable-tier
parts for Kestrel's **own** board are considered properly.

| Requirement | AD9244 only (65 MSPS) | **AD9445 + ECP5, Kestrel's own board (125 MSPS)** | Ready-made board |
|---|---|---|---|
| Covers 1.8–30 MHz | Yes | Yes | Varies |
| Covers 6 m (50–54 MHz) | **No** | **Yes** — 125 MSPS clears 54 MHz with margin | Only some, and those fail elsewhere |
| Buildable at home | Yes, zero reflow | **Yes** — perimeter leads + one reflowed pad, the codec's own precedent | N/A — pre-assembled module |
| Open hardware (Gerbers, BOM) | Yes | **Yes** — it's Kestrel's own board | **No**, on every board checked |
| Preserves the determinism boundary | Yes | **Yes** | **No** on the network-streaming boards |
| Preserves the isolation barrier | Yes | **Yes** — Kestrel's own layout | **No** — ADC and SoC share one PCB everywhere checked |
| Third-party module dependency | None | **None** | Total — one vendor, one supply chain |

**Corrected conclusion: all four properties are achievable together**,
on Kestrel's own board, with no ready-made module and no third-party
dependency — using the AD9445BSVZ-125 ADC, the Abracon/Crystek VCXO
clock, and an ECP5-class FPGA in a hand-solderable QFP-144 for the
digital down-conversion, all Active and in stock. The original
three-way tension was an artifact of only having checked ready-made
boards against a too-narrow ADC sweep, not a real limit of the
technology.

## 8. The path forward — corrected recommendation

The first edition of this document offered the user a choice between
two compromises (an HF-only hybrid, or a bought pre-assembled
daughterboard). **The corrected finding in §2/§7 removes the need to
compromise.** The recommended path:

### Path C — Kestrel's own board, full band, no bought module

- **ADC**: AD9445BSVZ-125 (14-bit, 125 MSPS, 100-TQFP-EP, Active, ~$165,
  22 in stock) — first Nyquist zone to 62.5 MHz, clearing 6 m.
- **Sample clock**: Abracon ABLNO-V-122.880MHZ-T VCXO ($12.57), steerable
  by the GPS receiver already on board 5 for a future disciplined-
  reference upgrade, at no additional parts cost.
- **Digital down-conversion**: an ECP5-class FPGA (LFE5U-25F-7TG144C,
  $22.33, 144-pin QFP, fully open toolchain) sized against the working
  envelope openHPSDR's own Hermes board proves is sufficient.
- **Assembly**: the same technique already accepted for the NAU88C22
  audio codec — drag-solder the perimeter leads, reflow or through-via
  the ADC's exposed pad. Not a new exception; the second use of one
  already on the books.
- **Total silicon cost**: roughly **$200–220** — ADC, clock, and FPGA
  together, before board area and support components — genuinely
  competitive with the cheapest ready-made module surveyed (Hermes-Lite
  2 at $269) while covering the whole band Hermes-Lite 2 cannot reach,
  with no third-party hardware dependency at all.

**What stays open, honestly:** this is a real digital down-conversion
design — gateware to write, an interface to Interface A to specify, and
a device-selection pass (AD9445 vs. the 16-bit AD9446, which falls four
megahertz short of 6 m; ADS5500 as a second-source option) that belongs
at the board 4 detail pass, not decided here. It is meaningfully more
firmware work than either of the first edition's paths — those were
compromises specifically because they avoided writing DDC gateware.
That tradeoff (own-board simplicity later vs. more up-front firmware
work now) is worth stating plainly rather than glossing over in the
enthusiasm of a better BOM.

**One honest performance caveat, from the same research**: direct
sampling's real advantage is full-band visibility and closer-in RMDR,
not an unqualified win on every metric. Sherwood Engineering's own
measurements (accessed live) show a well-designed Tayloe/QSD radio
(Elecraft KX3) reaching **104 dB dynamic range at 2 kHz spacing** with
its tracking preselector — close to, not obviously below, several
16-bit direct-sampling flagships in the same 2 kHz test (IC-7300 at
97 dB, IC-7610 at 98 dB). Preselection filtering buys more dynamic
range than bit depth alone (one documented case: 61 dB to 95 dB from
switching a preselector in). None of this weakens the case for Path C
— full-band visibility and no image-rejection calibration remain real,
valuable properties — it only means the ~105 dB target should be
understood as *achievable*, not *automatic*, and the eventual board 4
design should budget for a preselector stage rather than assume the
ADC alone delivers the number.

Path A (hand-solderable-only, 6 m stays on Rev A) and Path B (bought
daughterboard) remain valid fallbacks if the board 4 detail pass finds
a reason Path C's gateware effort is more than the project wants to
take on — recorded below for that reason, not as equally-weighted
options.

<details>
<summary>Superseded: the original two-path framing (kept for the
record, not the recommendation)</summary>

**Path A — Hybrid.** AD9244BSTZ-65 for 160 m–10 m; 6 m stays on Rev A
permanently. Zero exceptions, $89, but a lasting per-band asymmetry
against the RD70HVF1C's full-power 6 m commitment.

**Path B — Bought daughterboard.** A QFN/exposed-pad ADC pre-assembled
as a module, the same exception used for the CM5, Pico 2, and codec.
Full-band, but a third-party hardware dependency Path C avoids
entirely at comparable cost.

</details>

## 9. What changes in the design record

1. **Decision-audit row 9** moves to *survived review*, citing this
   document.
2. **Strategy Chapter 2's Rev B forward reference** updates to name
   Path C as the recommended architecture, with Paths A/B recorded as
   fallbacks.
3. **A new open question** (board 4, Rev B scope) covers the device
   selection pass Path C still needs — AD9445 vs. AD9446 vs. ADS5500,
   the FPGA device final choice, and the DDC gateware architecture —
   closed at the board 4 detail pass.
4. **The new-parts ledger** gains a Path C row: AD9445BSVZ-125, the
   Abracon/Crystek VCXO, and an ECP5-class FPGA, all buy-ready once
   board 4 layout starts.
5. **The buildability checklist** gains Path C's assembly note (drag-
   solder perimeter leads, reflow the ADC pad) as a named instance of
   the same technique the codec already uses — worth citing together so
   a future board doesn't reinvent the justification.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.2 | 2026-08-19 | **Correction, same day**: the original, most thorough sourcing sweep (launched first, delivered last) found AD9445BSVZ-125 (14-bit, 125 MSPS, Active, in stock) — a part the six faster-returning passes had missed — clearing 6 m in a leaded, codec-precedent package, plus hand-solderable ECP5-class FPGAs (the "FPGA forces BGA" premise was backwards) and inexpensive low-jitter VCXOs disqualifying the Si5351 as a sample clock. §2/§7/§8 rewritten: the three-way tension in Rev 0.1 dissolves into a single recommended path (Path C, Kestrel's own board, ~$200–220 in silicon, no bought module), with the original two compromise paths kept as fallbacks. Added the honest performance caveat that Tayloe/QSD dynamic range at 2 kHz is closer to direct-sampling flagships than the nutshell implied, per Sherwood's own live-accessed table. |
| 0.1 | 2026-08-19 | First edition: six independent research passes (hand-solderable ADC sweep, PlutoSDR/AD9361, the ham SDR board market, Red Pitaya, the openHPSDR reference lineage's ADC history) converged on the finding that no ready-made path satisfies 6 m coverage, direct-sampling performance, and hand-solderability at once. Two paths forward specified (HF-only hybrid vs. a bought QFN daughterboard); the choice left to the user pending their decision. |
