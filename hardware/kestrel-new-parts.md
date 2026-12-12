# Kestrel new-board parts list

*The running purchase list for the boards Kestrel designs itself — boards 4,
5, 6, and 8 — as distinct from the bare PCBs bought from K9HZ and their
vendor BOMs. Every design decision that names a physical part lands here so
it is not rediscovered at ordering time. This list is deliberately
incomplete: it grows as each board's detail pass happens, and it is not an
order until the board it belongs to has a layout. August 2026.*

## How to read this list

The vendor BOMs in `vendor-boms/` are complete, ordered lists for boards
someone else designed. **This is not that.** It is a decision ledger: when a
chapter of [The Kestrel Strategy](../docs/published/kestrel-strategy.pdf)
commits to a part, the part appears here with the decision that put it there,
so nothing has to be re-derived from prose later.

Two columns matter most:

- **Status** — whether the part can be bought now or has to wait. Most parts
  wait for a layout, because footprint and placement are what make a part
  orderable. A few can be bought early, and those are worth buying early.
- **Decided** — where the choice is recorded, so the reasoning is one click
  away rather than reconstructed.

> **CAUTION:** Nothing on this list should be ordered as a batch "to have on
> hand" except where Status says *buy now*. The boards these belong to do not
> exist yet, and package/footprint choices are still open — buying early
> against an unfinished design is how you accumulate parts that do not fit.

## Board 5 — compute carrier

The board that has accumulated the most committed parts, because its I/O had
to be settled before layout (a rear-panel hole or a routed lane cannot be
patched in afterwards).

| Part | For | Status | Decided |
|---|---|---|---|
| CM5 module — **CM5016064: 16 GB RAM / 64 GB eMMC / no Wi-Fi** (RAM raised 2026-08-19; the 64 GB eMMC sibling accepted at restock) | The application processor | **BOUGHT 2026-08-26** (PiShop bundle, receipt-verified) | Build log 2026-08-17 (c), amended 2026-08-19 (c); Strategy §8.2 |
| **DS3231M** (selected and drawn 2026-08-27, schematic B5-06) + **CR2032 mechanical holder** | Field timekeeping with no satellites and no network — Q13 closed 2026-08-19; GPS disciplines it, it carries through cold starts | Part selected; buy with the board 5 order. **Requirements: primary cell, no trickle-charge path, holder reachable on removing the top cover, away from the heatsink end** — the IC-7300's soldered ML414H beside the CPU is the anti-pattern | Strategy §8 Q13 + the clock-battery note (Rev 1.19) |
| CM5 IO Board (flashing jig) | Writing the eMMC before board 5 exists | **BOUGHT 2026-08-26** (PiShop bundle) | Build log 2026-08-17 (c) |
| Raspberry Pi Pico 2 module (RP2350) | **Firmware development units only** since 2026-09-15 — the production board carries a bare, fab-placed **RP2350B** (decision-audit item 4) | **2× BOUGHT 2026-08-26** as dev units (PiShop) | Strategy §8.3 |
| Gigabit Ethernet magjack, shielded, integrated magnetics, EMC-grade | Rear-panel network | Wait for layout; part selection is the open half of Q8 | Build log 2026-08-18; Strategy §8.9 |
| USB-C receptacle ×2 (one gadget, one host) | CAT/data gadget port + host port | Wait for layout | Strategy §8.9 |
| M.2 / NVMe socket (drawn 2026-08-27 as Socket M; **layout 2026-08-28: 2230/2242/2260 lengths only — the 2280 standoff was deleted**, its position collides with the rear-jack pin fields on the 100×100 board) | Optional bulk I/Q recording; **ships empty** — the radio runs from eMMC. Drive guidance (2026-08-28, post software-roadmap + layout): I/Q recording costs ~5.5 GB/hr at 192 kHz → **1 TB NVMe in 2242 or 2230** is the buy (both exist at 1 TB — WD SN740-class 2242, Steam-Deck-class 2230 — at a modest premium over 2280 value tier; that premium is the recorded cost of the 100×100 board size). PCIe Gen 2 ×1 (~450 MB/s) saturates with the cheapest tier — never buy the performance tier. Buy with the board 5 order; socket-swappable forever | Wait for board 5 order | Build log 2026-08-18/28; Strategy §8.9; layout pass 2026-08-28 |
| SMT shield can, stock catalog part (fence + snap-on lid) | Board-level shielding over the module | Wait for layout — size selection is Q4 | Strategy §8, EMC §2 |
| **6-pin mini-DIN jack** | Rear DATA port: fixed-level audio in/out, PTT in, squelch out | Wait for layout — **and this jack itself is provisional, per Q12** | Decided 2026-08-18 (b); Strategy §8.9 |
| **RCA jack + amplifier-key switching element** (relay or rated solid-state device, flyback clamp, TVS) | Keying an external amplifier — wired to the RP2350's sequencer, never the CM5 | Wait for layout; the switching element's voltage/current/polarity envelope is Q10 | Decided 2026-08-18 (b); Strategy §8.9, §12.2.1 |
| **SparkFun NEO-M9N breakout** (mounts as a daughterboard — schematic B5-06) | Field time synchronization for FT8/FT4/JS8; grid square; position | **BOUGHT 2026-08-26** ($70.95 Amazon, receipt-verified) | Decided 2026-08-18 (b); Strategy §8.9 |
| **Active GPS patch antenna + bulkhead SMA + bias injection** | The antenna has to be outside the shielded enclosure to see satellites | **Antenna: buy now** with the module. SMA/bias: wait for layout (placement is Q11) | Decided 2026-08-18 (b); Strategy §8.9 |
| **GPS bandpass filter (1575.42 MHz)** | Protecting a fragile GPS front end sitting beside a 100 W transmitter | Wait for layout | Strategy §7 penetration schedule, §8.9 |

## Board 1 — power amplifier (design now Kestrel's own; see board1-pa-design.md)

| Part | For | Status | Decided |
|---|---|---|---|
| **RD70HVF1C ×2 (final pair) + 2 lifetime spares** | The 100 W push-pull final — Active production, in-spec at 6 m, IC-7300 service precedent | Wait for board 1 layout, then **buy from RF Parts or Minikits only** (~$40 ea; counterfeits rampant elsewhere) — spares in the same order, since the RD line prunes without notice | Build log 2026-08-18 (m); PA design Rev 0.2 §4 |
| Driver-stage devices | Two-stage lineup ahead of the final | Wait for the driver selection pass — the classic small RD parts are EOL, so this needs its own current-production choice (PA Q4) | PA design Q4 |
| Output/input transformer cores, bias DAC, sensors | Wound components (builder-wound per the buildability rule), per-side bias, flange temperature + current sense | Wait for board 1 detail | PA design §3, §5, §6 |

## Boards 2/3 — receive-path additions

| Part | For | Status | Decided |
|---|---|---|---|
| PIN-diode T/R network + reverse-bias supply | Full QSK (committed 2026-08-19): element-rate receive-path switching; relays hold band/antenna. A first-class board 2 requirement — the K9HZ carrier is relay-only | Wait for the board 2 detail pass (PIN stack, bias voltage, RX insertion loss) | Strategy Ch. 4 (Rev 1.16); build log (e) |
| 2× bulkhead BNC + bypass relay (receive-grade) | The RX antenna in/out loop — receive-only antennas, external preamps/filters, and the second receiver's diversity antenna entry | Wait for the board 2/3 receive-path detail pass (insertion point vs. attenuator and RX limiter) | Strategy Ch. 3 benchmark section (Rev 1.13); build log 2026-08-19 (b) |

## Board 9 — internal antenna tuner (committed 2026-08-19)

| Part | For | Status | Decided |
|---|---|---|---|
| Relay bank (100 W-rated, hand-solderable), binary L/C toroid set, bypass relay | The ATU-100-lineage L-network — 3:1 guaranteed at 100 W, 160 m–6 m | Wait for the board 9 detail pass — **and for evaluation of K9HZ's in-progress ATU first**, per the board 1 courtesy | Strategy Ch. 4 (Rev 1.12); build log (w) |

## Board 4 — Rev B direct-sampling front end (Path C, recommended)

| Part | For | Status | Decided |
|---|---|---|---|
| **AD9445BSVZ-125** (14-bit, 125 MSPS, 100-TQFP-EP) | The direct-sampling ADC — first Nyquist zone to 62.5 MHz, clears 6 m | Wait for the board 4 detail pass (device selection vs. AD9446/ADS5500) | Rev-B review §2/§8; build log (o) |
| **Abracon ABLNO-V-122.880MHZ-T VCXO** ($12.57) | The sample clock — ~40 dB cleaner than the Si5351 at this rate, steerable by the GPS receiver for a future disciplined reference | Wait for board 4 detail pass | Rev-B review §2b |
| **ECP5-class FPGA** (LFE5U-25F-7TG144C or similar, $22.33, 144-pin QFP, fully open toolchain) | Digital down-conversion — sized against openHPSDR's own proven working envelope | Wait for board 4 detail pass | Rev-B review §2a |

## Board 8 — power and supervisor (Chapter 9 Rev 0.2, 2026-08-26; parts selected 2026-08-27)

| Part | For | Status | Decided |
|---|---|---|---|
| **Microchip ATtiny1626-SU** (SOIC-20, ~$1.17) + **MCP1804T-3302I/OT** standby LDO (SOT-23-5, 28 V in, 50 µA quiescent) | The always-on power authority: button, soft-start, halt timeout, battery telemetry ADC (12-bit differential), fan drive. Whole-supervisor standby ≈ 51 µA | **Selected** (Q6 closed); buy with the board 8 order — both stocked at DigiKey/Mouser | `power-part-selection.md`, 2026-08-27 |
| ~~Intermediate-rail buck~~ — **deleted 2026-08-27**: the selected 60 V converters on board 5 take the protected 13.8 V branch directly; single-stage won on efficiency, part count, and one fewer E3 switcher | ~~The digital feed to board 5~~ (now just protection + the supervisor-gated soft-start FET) | Deleted | `power-part-selection.md`, 2026-08-27 |
| **TI TPS54560B ×2** (60 V, 5 A, HSOIC-8; each with a catch Schottky + RT resistor for **840 kHz**) — lives on **board 5**, beside the CM5 | Rail A: the CM5 alone. Rail B: peripherals — USB host source, M.2 3.3 V sub-reg, 3V3/1V8 LDOs. Split so USB/NVMe transients never touch the CM5 rail | **Selected**; buy with the board 5 order. The one exposed-pad exception in the digital chain — back-side-via iron technique goes in the assembly instructions. (Murata OKR-T/10-W12-C is the named through-hole fallback, carrying its fixed-600 kHz 3rd harmonic in 160 m) | `power-part-selection.md`, 2026-08-27 |

## Boards 4, 6, and 8

Not yet detailed. Board 4's codec selection (interface-spec Q2, now widened to
cover the DATA jack's converter channels) is the first thing that will add
rows here; board 8's rail and protection parts follow its detail pass; board 6
is a trivial DSI breakout plus backlight boost.

| Part | For | Status | Decided |
|---|---|---|---|
| PCM1804-class ADC, PCM1794-class DAC, 2× Si5351A, 0.5 ppm TCXO | Board 4 receive/transmit conversion and local oscillator | Wait for board 4 detail pass | Strategy §3, hardware README |
| Speaker amplifier, **class-AB** (LM4871-class, ~1–3 W BTL) | The internal speaker — assigned a home 2026-08-19; class-D excluded (a switching amp on an unshielded coil in the analog compartment); muted on TX and headphone insert | Wait for board 4 detail pass | Strategy Ch. 4 (Rev 1.16); build log (e) |
| Digital isolators, ADuM/Si86xx class: two quads + one I²C isolator (~$10–14), wide-body SOIC | The isolation barrier — ten channels + reserved SD_RX2, per the barrier review's channel plan | Wait for the Q1 pin map at layout (part numbers finalize there) | Barrier review §4 (Q2 closed 2026-08-18) |
| **Nuvoton NAU88C22YG codec** ($2.41, DigiKey/Mouser) — mic + speaker/headphone + the DATA jack's fixed-level pair, all from one chip (line-in mux for data-in; independent AUXOUT gain for fixed data-out) | The board 4 audio path — Q2 closed by the isolation-barrier review 2026-08-18 | Wait for board 4 layout. **BOM trap: NAU88C22YG, not NAU8822** (the elder part is NRND, one typo away). QFN-32: iron path via underside thermal vias, hot air sane, fab-assembly option covers it; ES8388/LQFP daughterboard is the named fallback | Barrier review §6; build log (v) |

## What to buy early, and why only these

Most of this list waits for a layout. Two things do not, and both earn it by
retiring risk before the board that carries them exists:

**The GPS module and an active antenna.** The Phase 0 spike kit is already a
Raspberry Pi 5 running Linux — exactly the software environment board 5 will
have. A GPS module on that spike proves the whole time-synchronization path
(`gpsd`, `chrony`, the pulse-per-second discipline, and how accurate the
resulting clock actually is) months before board 5 has a footprint for it,
and it does so on hardware already ordered. If the approach has a problem,
finding it during Phase 0 costs nothing; finding it at board 5 bring-up costs
a respin. A module and antenna together are roughly $25–40.

**The CM5 IO Board.** It is the flashing jig for the eMMC and the most direct
way to answer the CM5 datasheet questions blocking Q1 and Q9 (the module's
exact input rail, and which USB interface the second USB-C should map to).
Both are currently listed as closing at "CM5 datasheet review," and having
the hardware in hand makes that review conclusive rather than a reading
exercise. Roughly $20, and it is needed at Phase 5 regardless.

**The ferrite kit** (added 2026-08-18, per the Strategy §7.4 cable choke
plan): 4–6× FT240-31 toroids, 6–8× FT140-31 toroids, ~10 mix-43
clip-ons sized to the actual cables, and one sheet of adhesive flexible
ferrite as fallback stock for ribbons too tight for a core — roughly
$70–95 total. Specified by mix and form factor, not "assorted" — mix 31
winds onto the DC lead, Ethernet, and audio/key cables; mix 43 clips
onto USB, HDMI, and the GPS coax. Generic parts with no layout
dependency, so they ride along with the EMC bench kit purchase (build
log open item 9) and are on the bench before the first board powers
up — the reference T41 build benefits from the same kit immediately.

One deliberate exception stays out of the early buy: the **flat-cable
ferrite cores** for the DSI and board 6 ribbons (2–3×, ~$10–20, per the
§7.4 internal-ribbons table). Their rectangular aperture is sized to the
actual ribbon width, which board 6's detail pass decides — buying them
early is how you end up with cores that don't fit.

## Bench equipment — the verified shopping list (2026-08-18)

Sourced against live vendor pages (prices/stock as of this date; the
build log's entry (r) carries the full verification notes). Already
owned and off the list: **tinySA Ultra, MFJ dry dummy load (model being
confirmed), oscilloscope, multimeters, 13.8 V supply.**

| Item | Pick | Vendor | Price | Notes |
|---|---|---|---|---|
| Near-field probe set | Generic 5-pc kit (Thincol/EVTSCAN class), 1 MHz–7 GHz, SMA | Amazon | ~$15–17 | At HF/VHF the big H-loop does nearly all the work; the $229 Tekbox buys calibration Kestrel's relative measurements don't need |
| Mix-31 toroids | **10× Fair-Rite 2631803802 (FT240-31 equivalent)** | DigiKey | $6.30 ea @ 10 = $63 | **Substitution, verified:** FT140-31 is effectively unobtainable at mainstream distributors — the larger FT240-31 substitutes everywhere at a better per-piece price. 16k+ in stock |
| Mix-43 snap-ons | ~10× Fair-Rite 0443-series hinged, 2–3 cable IDs (e.g. 0443167251, 10 mm) | DigiKey | ~$25–30 | Add to the toroid order, one shipping charge. Avoid DigiKey's snap-on *kit* (0199000033) — it is mix 61, wrong for HF |
| Flexible ferrite sheet | 200×300×0.2 mm adhesive RFID sheet | Amazon | ~$13 | Budget pick; Würth WE-FSFS 60×60 tiles are the characterized alternative (~$45 for the same area) |
| PEP wattmeter | **CN-501H2** (1.8–150 MHz, 20/200/2000 W, 2 kW-rated through 60 MHz) — **listed as "Comet" at R&L, as "Daiwa" elsewhere; same meter** (NCG/NatCommGroup distributes Daiwa in the US under the Comet umbrella) | R&L Electronics | ~$145–160 | **Selected 2026-08-18** after the CN-501H went out of stock at R&L — and verified (DX Engineering spec block) as a mild upgrade: **PEP reading mode for SSB, needs external 12 V DC — power it or it reads average** (an Amazon listing's "AVG reading" title describes the unpowered default), and its 200 W scale reads 100 W at mid-scale. ±10%-of-full-scale accuracy is why T1's chain verification and the scope cross-check remain in the test plan |
| Power tap | **100 W / 40 dB N-type fixed attenuator** | Amazon (Xingchen class) | ~$70 | Replaces the directional-coupler tap for spectrum work: 100 W in → +10 dBm out, one 20 dB pad from tinySA-safe. Unidirectional — mark the input side; respect duty margin. W6PQL's 1.8–54 MHz dual coupler is the proper upgrade if forward/reverse monitoring is ever wanted |
| SMA pads | AURSINC 10/20/30 dB kit (2 W) | Amazon | $33 | Optionally add a Mini-Circuits VAT-30W2+ ($38, DigiKey) as the trusted 30 dB reference |
| RTL-SDR | **Nooelec NESDR SMArt v5** (0.5 ppm TCXO) | Amazon | $44.95 | In stock now. The RTL-SDR Blog V4 is end-of-line (final shipment); its V4L successor ships slowly from China |
| Stub coax + tee | ~3 m RG-58 + BNC/SMA tee | Anywhere | ~$15 | The T3/T4 notch stubs |

**Total: ~$405–420.** Time-sensitive items the verification flagged: the
RTL-SDR Blog V4 (final stock — but the Nooelec sidesteps it), Diamond
wattmeters (US supply drought), and MFJ dummy loads (production ceased
2024; MFJ's own store still sells — moot unless the owned unit's label
disappoints).

> **NOTE:** Buying the GPS module early is also the cheapest possible test of
> the claim in Strategy §8.9 that a GPS receiver is an *aggressor* as well as
> a victim — its own clock harmonics landing in the high-frequency bands. A
> near-field probe over a powered module, next to the reference T41, answers
> that long before it can contaminate a Kestrel board. That test needs the
> EMC bench kit (build log open item 9), which is a separate purchase.
