# Kestrel Purchasing Guide

*Every item this project currently knows it needs to buy, in one place —
bare boards from Bill K9HZ, the components Kestrel designs into its own
new boards, bench and test equipment, enclosure hardware, and the
recently-decided front-panel switches. Consolidates and supersedes
nothing: `hardware/k9hz-board-order.md` and `hardware/kestrel-new-parts.md`
remain the living decision ledgers this guide draws from — when those
change, this guide is due for a refresh. Pricing verified against real
vendor pages where marked; the component market is genuinely volatile
right now, so treat anything dated more than a few weeks old as due for
a recheck before ordering. August 2026.*

## How to use this guide

Five sections, roughly in the order Phase 0–5 needs them:

1. **K9HZ / T41 bare boards** — what to buy from Bill, current Tier
   1/2/3 status after the AI6YM-kit correction that trimmed this order
   substantially on 2026-08-19.
2. **Kestrel's own new-design components** — the parts that go on
   boards 1, 4, 5, 6, and 8, which Kestrel is designing itself.
3. **Bench and test equipment** — what's needed to actually verify the
   thing once it's built.
4. **Enclosure and mechanical hardware** — Front Panel Express and the
   parts that go with it.
5. **Front panel switches** — the recently-decided decoupled switches
   for board 7.

Every line is flagged one of three ways: **buy now** (no layout
dependency, safe to order today), **wait** (needs a layout that doesn't
exist yet — do not buy ahead of it), or **quote-based** (price depends
on real dimensions this project doesn't have yet). Nothing marked *wait*
or *quote-based* should be ordered from this guide alone.

> **CAUTION:** This is a purchasing reference, not a picking list to
> execute today. Most of Section 2 explicitly should not be bought yet —
> see each item's status. Buying ahead of an unfinished layout is how a
> project accumulates parts that don't fit.

> **UPDATE (2026-08-26): the shortage cleared — via the 64 GB sibling.**
> The exact 32 GB config (CM5016032) stayed scarce, but **CM5016064 —
> same 16 GB RAM, same no-wireless, 64 GB eMMC — is in stock at
> PiShop.us at $370.00, the same price the 32 GB variant listed at**
> (verified 2026-08-26, non-wireless confirmed on the product page).
> Accepted as the purchased config: the two parameters that matter
> (soldered RAM tier, no radio) match the decision exactly, and the
> doubled eMMC is a strict superset at zero cost delta. Buy while the
> window is open. The 2026-08-20
> stock-out at DigiKey, PiShop.us, and Amazon/Waveshare — three
> independent vendors out on the same config with no backorder ETA —
> looked like a real, broad shortage, and the module is board 5's whole
> compute foundation with soldered, unchangeable RAM. **The
> supply-volatility lesson stands: when the exact config is in stock,
> buy it**, even though board 5's layout doesn't need it in hand yet —
> this specific part is the one item on this list exempt from the
> "don't buy ahead of the layout" rule, precisely because it
> demonstrated it can vanish everywhere at once. Order alongside it: the
> **CM5 IO Board** (still the buy-now flashing jig below) and the
> **official Raspberry Pi Cooler for CM5** (~$5, passive, clips to the
> module) — the cooler is the *bench* cooling for IO-Board development
> work; the in-radio thermal path is conduction through the shield can
> (Strategy Chapter 8, Q15), not a finned cooler in dead air. The
> fallback recorded during the shortage (a Wi-Fi-equipped CM5116032
> with the radio disabled) is no longer needed but stays on record in
> case supply closes again.

## 1. K9HZ / T41 bare board order

The full reasoning for what's on this list (and what got dropped once
the AI6YM kit was confirmed as the reference radio) lives in
`k9hz-board-order.md` — this section is that list's current state,
for purchasing purposes only. Bare T41 PCBs have historically run
**under $5 each**; the larger K9HZ modules (LPF, PA) price differently —
Bill confirms exact totals when the order email goes out. Full
component-level BOMs (every resistor, every Mouser/DigiKey part number)
for every board on this list are already compiled and printed
separately: `docs/published/Kestrel_V12.6_Component_BOMs.pdf` — this
guide references board-level totals where they're known, not every line
item.

### Tier 1 — must order

| Qty | Board | Build | Bare-board cost | Component cost |
|---|---|---|---|---|
| 1 | T41-RF-board-V012.8 | Development mule (Pi 5 spike rig) | Under $5 | **~$92.61** (compiled from Bill's own BOM, `T41_RF_Board_BOM_V012.8.xlsx`) |
| 1 | T41 BPF filter board | Kestrel board 3 | Under $5 | See companion BOM PDF |
| 1 | K9HZ_LPF_Module (3 boards: filter, control, TR carrier) | Kestrel board 2 candidate; AI6YM radio's 100 W TX path if wanted | Confirm with Bill | See companion BOM PDF |
| 1 set | Switch matrix + dual encoder boards | Kestrel board 7 | Under $5 each | See companion BOM PDF |
| 1 | T41-Dual-PE4312-Attenuator-daughterboard | Mule RF board's RX/TX attenuators | Confirm with Bill | — |
| 1 | T41-si5351A-B-GM-Oscillator-daughterboard | Downgraded to optional 2026-08-19 — only needed if dual-VFO testing happens on the mule board | Confirm with Bill | — |

### Tier 2 — strongly recommended

| Qty | Board | Purpose |
|---|---|---|
| 1 | K9HZ_20W_PA | AI6YM radio's own low-power TX path, if wanted. **Sold only as a 20 W semi-kit**, not a bare board (Bill, 2026-09-17) |
| ~~1~~ | ~~T41-si5340-Oscillator-daughterboard~~ | **NOT AVAILABLE (2026-09-17)** — ordered and crossed off. No loss: gap **G17** asks whether Kestrel needs synthesizers at all now that neither receive nor transmit has a local oscillator |
| ~~1~~ | ~~K9HZ_PIN_Diode_TR_Switch~~ | **NOT AVAILABLE (2026-09-17)** — ordered and crossed off. **The one loss that matters:** it was to be the reference article for board 2's Kestrel-drawn PIN annex, which now also carries feature T19's tap. The annex gets designed with no reference on the bench; its Gerbers are in the K9HZ repo if fabricating one ever proves worthwhile |

### Tier 3 — optional

| Qty | Board | Purpose |
|---|---|---|
| 1 | T41-Second-receiver-adapter_V12.6 | Future diversity/second-RX experiments |
| 1 | T41-Single-PE4312-Attenuator-daughterboard | Spare, or extra socket-fill |
| 1 | K9HZ_Digital_Attenuator | Standalone bench attenuator |

**Not ordered, deliberately**: the reference-radio duplicates (main
board, second RF board, front panel/encoders, display driver) that the
AI6YM kit the owner already owns now covers — see `k9hz-board-order.md`'s
2026-08-19 correction for the full reasoning. **Also dropped, 2026-08-20:
Bill K9HZ's own 100 W PA board (K9HZ_100W_PA_RD100HHF1_Vers).** The user
confirmed directly with Bill that it still isn't ready, after a long run
of "getting closer" with no firm date, and board 1 was never dependent on
it — Kestrel's own RD70HVF1C push-pull design (`board1-pa-design.md`,
decided 2026-08-18) is and remains the project's PA. See
`k9hz-board-order.md`'s note above Tier 1 for the full reasoning.

### Components for the bare boards — the one worth buying ahead

Bill's boards arrive **bare**; every chip on them is ours to buy. The
full component BOMs live in `docs/published/Kestrel_V12.6_Component_BOMs.pdf`
and most of it can wait for the boards. **One part is worth ordering
early**, because four of them are spread across three different boards
and one part number covers all of it.

| Part | Where it goes | Qty | Vendor | Price | Status |
|---|---|---|---|---|---|
| **MCP23017-E/SO** (16-bit I²C I/O expander, 28-SOIC) | Board 3 BPF (U35) ×1 · Board 2 LPF control (U15) ×1 · Board 7 front panel (U1, U2) ×2 | **4** (5 if the mule stays — the V12.8 RF board carries one at U21) | DigiKey `MCP23017-E/SO-ND` | **$1.62 @1 · $1.35 @25 · $1.32 @100** | **Buy now.** Verified 2026-09-08: **Active**, **6,432 in stock**, 4-week factory lead time |

**Why buy ahead rather than with the boards:** a 25-piece tube is about
**$34**, it covers every MCP23017 in the radio with spares, and it removes
a shared dependency from three separate boards at once. There may be more
demand later — an I²C expander on the RP2350 side is a live fallback for
the pin-budget problem at Stage B's B2 (build log open item 27b), and the
same part serves.

> **CAUTION — a broker "shortage" that isn't one (2026-09-08).** A cold
> offer circulated to K9HZ from a Shenzhen trading company advertised
> `MCP23017-E/SO` at **"US lead time 22+ weeks, 6.5k+ in stock, ships in
> 2 days,"** alongside `TSL2561T`, `TPS54302DDCR` and `MCP2515-I/SO`.
> **Checked against DigiKey's live page the same day: 6,432 in stock,
> 4-week manufacturer lead time, Active, $1.62 single-quantity.** The
> scarcity claim is contradicted by the authorized distributor's own
> listing. **None of the other three parts appear anywhere in Kestrel's
> BOMs**, and `TPS54302DDCR` in particular is not a substitute for
> anything here — board 5's 5 V conversion is **two TI TPS54560B**
> (60 V, 5 A), chosen for transient headroom on the 13.8 V rail; the
> TPS54302 is a 28 V, 3 A part.
>
> Brokers are a legitimate tool when a part is genuinely unobtainable —
> that is a real lesson and it is worth keeping. But the project's
> standing rule (*every board's BOM orderable from Mouser/DigiKey*)
> exists for exactly this case, and at $1.35 from an authorized
> distributor there is no upside that justifies gray-market risk on a
> commonly-counterfeited part.

## 2. Kestrel's own new-design components

Everything below is a decision ledger entry, not an order — most rows
explicitly **wait** for a board layout that doesn't exist yet. The two
exceptions are marked **buy now**.

### Board 5 — compute carrier

| Part | Status | Notes |
|---|---|---|
| CM5 module — 16 GB RAM / **64 GB eMMC** / no Wi-Fi, **SKU CM5016064** | **ORDERED 2026-08-26** | **Bought as PiShop.us bundle 5450-SC1578, $416.75** — module + CM5 IO Board REV 2 + passive Cooler + 27 W USB-C PSU in one SKU (receipt-verified). Accepted substitution for the scarce CM5016032: same RAM, same no-wireless, double the eMMC. The bundled PSU is a bonus second bench supply alongside the Phase 0 kit's |
| DS3231-class RTC + CR2032 holder | Wait | Requirements: primary cell, no trickle-charge, reachable without removing the top cover |
| **CM5 IO Board** | **ORDERED 2026-08-26** | **Included in the PiShop bundle above (IO Board REV 2)** — the planned separate DigiKey purchase ($20, SC1608) became unnecessary. Flashing jig + CM5 datasheet questions |
| **RP2350B** (or **RP2354B**, with 2 MB stacked flash) — production MCU for board 5, **fab-placed** | Wait | Decided 2026-09-15 (item 4); variant and support parts chosen at B2, then ordered through JLCPCB assembly with the board. ~~Pico 2 module production unit~~ |
| Raspberry Pi Pico 2 ×2 — Phase 4 firmware dev units | **ORDERED 2026-08-26** ($6.00 each, with-header version, PiShop.us) | ~$5 each. The build strategy's Phase 4 plan develops the RP2350 firmware on "loopback fixtures on a Pico 2 dev board" before board 5 exists — keyer, T/R sequencer, PIO transport, logic-analyzer timing checks. Two units: dev + loopback partner/spare. **Plain Pico 2, not Pico 2 W** (the W adds a wireless module; the radio's target is the non-wireless part) |
| Gigabit Ethernet magjack, shielded | Wait | Part selection open |
| USB-C receptacle ×2 | Wait | — |
| M.2/NVMe socket | Wait | 2230 vs. 2280 open |
| SMT shield can (fence + snap-on lid) | Wait | Size selection open (Q4) |
| 6-pin mini-DIN jack | Wait | Provisional pending Q12 |
| RCA jack + amplifier-key switching element | Wait | Voltage/current/polarity envelope open (Q10) |
| **u-blox NEO-M8N/M9N-class GPS module** | **ORDERED 2026-08-26** — SparkFun NEO-M9N breakout (U.FL, Qwiic), genuine SparkFun via Amazon, PPS pin verified against SparkFun's hookup guide | ~$25–40 with antenna — proves the time-sync path on the Phase 0 Pi 5 months before board 5 exists |
| **Active GPS patch antenna + bulkhead SMA + bias injection** | Antenna: **ORDERED 2026-08-26** — Bingfu waterproof active GPS antenna, SMA male, adhesive mount, plus 4× U.FL-to-SMA-female RG178 pigtails (Ahoaepy) to mate the SparkFun board's U.FL. Bulkhead SMA/bias injection for the radio itself: wait | — |
| GPS bandpass filter (1575.42 MHz) | Wait | — |

### Board 1 — power amplifier (Kestrel's own design)

| Part | Status | Notes |
|---|---|---|
| RD70HVF1C ×2 (final pair) + 2 lifetime spares | Wait for board 1 layout, then **buy from RF Parts or Minikits only** | Counterfeits rampant elsewhere. **RF Parts: $39.91/ea, $37.91/ea at 10+ (no 4-unit break), in stock. Minikits (AU): AUD $46.50/ea (~AUD $42.27 export), only 4 in stock — zero spare margin if any fail QC.** For 4 units, RF Parts is both cheaper and has real stock depth |
| Driver-stage devices | Wait | Classic small RD parts are EOL — needs its own current-production choice (PA Q4) |
| Output/input transformer cores, bias DAC, sensors | Wait | Builder-wound per the buildability rule |

### Boards 2/3 — receive-path additions

| Part | Status | Notes |
|---|---|---|
| PIN-diode T/R network + reverse-bias supply | Wait | Full QSK, element-rate receive-path switching |
| 2× bulkhead BNC + bypass relay (receive-grade) | Wait | RX antenna in/out loop |

### Board 9 — internal antenna tuner

| Part | Status | Notes |
|---|---|---|
| Relay bank (100 W-rated), binary L/C toroid set, bypass relay | Wait — and evaluate K9HZ's in-progress ATU first | — |

### Board 4 — Rev B direct-sampling front end (Path C)

| Part | Status | Notes |
|---|---|---|
| AD9445BSVZ-125 (14-bit, 125 MSPS ADC) | Wait for board 4 detail pass | — |
| Abracon ABLNO-V-122.880MHZ-T VCXO | Wait | ~$12.57 (Rev-B review §2b) |
| ECP5-class FPGA (LFE5U-25F-7TG144C or similar) | Wait | ~$22.33, 144-pin QFP |
| PCM1804-class ADC, PCM1794-class DAC, 2× Si5351A, 0.5 ppm TCXO | Wait | — |
| Speaker amplifier, class-AB (LM4871-class) | Wait | ~1–3 W BTL |
| Digital isolators, ADuM/Si86xx class (2 quads + 1 I²C) | Wait | ~$10–14, part numbers finalize at layout |
| Nuvoton NAU88C22YG codec | Wait | ~$2.41 — **not NAU8822**, the elder part is NRND |

## 3. Bench and test equipment

*Verified against live vendor pages 2026-08-18 — spot-check anything
here that's ham-radio-specific (the wattmeter especially) before
ordering, since that market segment has genuine current supply
volatility. Already owned and off this list: tinySA Ultra, NanoVNA, MFJ dry
dummy load, oscilloscope, multimeters, 13.8 V supply.*

| Item | Pick | Vendor | Price | Notes |
|---|---|---|---|---|
**2026-08-27: every Amazon line below is ORDERED** (probes, probe
cable, 50 dB tap, tap adapters, pads, SDR, ferrite sheet, stub kit;
**$309.00 receipt-confirmed**). And the DigiKey ferrite order went in the
same session (10× 2631803802, 5× 0443167251, 5× 0443164251, **$115.00
receipt-confirmed**). **The bench list is fully bought or inbound — closed 2026-08-27.**

| Near-field probe set | Thincol-class 5-pc kit, 1 MHz–7 GHz, SMA (candidate URL vetted 2026-08-26 — NOT yet ordered) | Amazon | ~$15–19 | — |
| SMA extension cable for the probes | 3 ft RG316, SMA male → SMA female, 2-pack (probes are SMA male, tinySA input is SMA female — the cable makes the probe a wand instead of waving the analyzer) | Amazon | ~$10 | — |
| Tap adapters (two specific picks 2026-08-27) | Input: XRDS-RF **N-female→SO-239** 2-pack, ASIN B0DKNJXTW6 (carries the full 100 W). Output: DGZZI **N-male→SMA-female** 2-pack, ASIN B071L2C1ZK (10 mW side). Ferrite sheet pick: self-adhesive 0.2 mm 200×300, ASIN B0H1XW8Z59 | Amazon | ~$15–19 total | — |
| Mix-31 toroids | 10× Fair-Rite 2631803802 (FT240-31 equivalent) | DigiKey | $6.30 ea = $63 | FT140-31 is effectively unobtainable at mainstream distributors |
| Mix-43 snap-ons | ~10× Fair-Rite 0443-series hinged | DigiKey | ~$25–30 | Avoid DigiKey's snap-on kit 0199000033 — mix 61, wrong for HF |
| Flexible ferrite sheet | 200×300×0.2 mm adhesive | Amazon | ~$13 | Würth WE-FSFS tiles are the characterized alternative (~$45) |
| ~~PEP wattmeter~~ | CN-501H2 — **ORDERED 2026-08-27** from R&L ($143.95 + shipping) | R&L Electronics | Bought | Needs external 12 V DC for PEP mode. **Confirm the H2 (2 kW) model** — R&L also lists the cheaper CN501H ($139.95), a different, lower-rated meter. **Cross-needle is not a requirement** (recorded 2026-08-26): the plan needs coverage, 100 W handling with headroom, PEP, and SWR — the meter is a monitor, the tap/tinySA path is the standard. A digital Nissei RS-70-class (200 W version, ~$90–108, not the 150 W MAX) is an acceptable substitute; the cross-needle keeps the nod for needle-flutter diagnostics at first light and 2 kW headroom |
| Power tap | **BECEN 100 W / 50 dB** N-type, ASIN B0F383396C (revised 2026-08-27: the 40 dB variant is unavailable, and 50 dB is safer — 100 W in = 0 dBm out, analyzer-safe even with pads forgotten; test-plan math uses 50 + pads) | Amazon | ~$70–90 | Unidirectional — mark the N-male input side |
| SMA pads | AURSINC 10/20/30 dB kit (2 W) | Amazon | $33 | — |
| RTL-SDR | Nooelec NESDR SMArt v5 (0.5 ppm TCXO) | Amazon | $44.95 | — |
| RG-58 bulk spool (DEFERRED) | 100 ft unterminated, for quarter-wave stubs 20 m and down; buy at first-light transmit testing | Amazon / DX Engineering | ~$25–40 | Stub math: 246/f(MHz)×0.66 ft; splice bulk onto a cut jumper half so no BNC install is ever needed |
| Stub coax + tee (picks pinned 2026-08-27) | uxcell RG58 BNC M-M 10 ft **2-pack** ASIN B07T3BKDZ7 + Eightwood BNC tee 1M/2F ASIN B00WFZRNMQ + 2× SMA-male→BNC-female adapters (B0CLYVBT3C-class) | Amazon | ~$25–30 | The quarter-wave stub kit for harmonic measurements: tee inline before the tinySA, stub on the side port notches the fundamental. 10 ft covers 20 m-and-up stubs; low bands cut from bulk RG-58 when needed |
| ~~NanoVNA~~ | — | — | — | **Already owned** (confirmed 2026-08-26, same day it was added) — the board 3 filter-verification sweeps are covered. Struck from the buy list; noted in the owned-equipment line above |

**Subtotal (excluding the wattmeter, pending): ~$260–275**

## 4. Enclosure and mechanical hardware

| Item | Vendor | Price | Notes |
|---|---|---|---|
| Front panel + enclosure (Housing Profile 1/2 mix, engraved legends) | Front Panel Express | **Quote-based** | Waits on real board 4/5/8/9 depths — not orderable yet |
| Stabilizing corner bracket — order as **GG WS 0111** (4-pack) | Front Panel Express | **$13.78/4-pack, verified 2026-08-20** | Recommended by FPE's own manual once width/height exceeds 150 mm — this box does. **Correction:** "GZ WI 10 01" is the bracket's description in FPE's manual, not an orderable SKU — their current shop only lists the GG WS 0111-family order numbers (4/8/12/25-packs) |
| Ferrite kit (4–6× FT240-31, 6–8× FT140-31/substitute, ~10 mix-43 clip-ons, 1 flexible sheet) | DigiKey/Amazon | ~$70–95 | Same kit as Section 3's toroids — one combined order |
| Flat-cable ferrite cores (DSI + board 6 ribbons) | Fair-Rite/Laird/Würth/Kitagawa | ~$10–20 | **Do not buy early** — aperture is sized to the actual ribbon width at board 6's detail pass |
| Conductive braided EMI shielding sleeve (board 7 harness) | TBD | Not sized/priced | Waits on Q5 (matrix vs. direct-wired) settling the real conductor count |

## 5. Front panel switches and encoders

*Decided 2026-08-20: Bill's on-board switch footprints go unpopulated;
real panel-mount switches are wired remotely instead, extending the
same pattern the encoders already use.*

| Option | Part | Vendor | Price (1–25 pcs) | Notes |
|---|---|---|---|---|
| **Recommended: non-illuminated** | NKK LB15CKW01 | DigiKey (1046410) | **$19.23/ea @ qty 18 = $346.14 ext., verified 2026-08-20** (936 in factory stock) | 22 mm round, SPDT momentary, no LED driver needed |
| Illuminated, broadcast/pro-audio precedent | NKK LB15SKW01-5C-JC | DigiKey (360-2026-ND) | ~$24–30 ea | Real trade-press precedent in broadcast/pro-audio panels |
| Illuminated, stainless | E-Switch PV6F240SS-341 | DigiKey (EG4732-ND) | ~$15.60 ea | IP65, 16 mm round |

**Quantity needed: 18. Non-illuminated default: $346.14, confirmed
current price.** Illuminated adds real cost (~$280–540 total on top)
and needs a driver stage the MCP23017 can't provide alone — a genuine
nice-to-have, not a default.

### Encoders — DuPPa I2C RGB system (replaces K9HZ's dual-encoder boards)

*Decided 2026-08-20: checked against duppa.net's real product pages and
published datasheet, not memory. Closes Chapter 10's Q3 (encoder decode
method) by moving quadrature decode onto each encoder board's own
onboard microcontroller — the RP2350 just reads a position register over
I²C. See `kestrel-strategy.md` Chapter 10 for the full reasoning.*

| Part | Vendor | Price (ex VAT) | Notes |
|---|---|---|---|
| RGB Encoder | duppa.net | €4.00 | 24 PPR, integrated pushbutton, transparent shaft |
| I2CEncoder V2.1 | duppa.net | €5.50 | Onboard decode/debounce/RGB drive; I²C, address by solder jumper, open-drain interrupt, 3.3–5 V |
| RGB LED Ring v1.1 | duppa.net | €14.90 | 48 individually addressable RGB LEDs, 40 mm ring, 9 mm center hole — confirmed compatible with the RGB Encoder shaft |

**Quantity needed: 4. €24.40 ex VAT each, €97.60 ex VAT total** —
roughly **$105–110** at typical EUR/USD rates, **before shipping and the
US import duty that now applies to all inbound packages regardless of
value** (rule change effective August 2025). DuPPa ships from Italy;
exact landed cost (shipping method, duty) only resolves at their own
checkout — no US distributor found for this line, so this stays a
direct-import purchase, not a domestic-distributor one like everything
else in this guide.

## Pricing verification — 2026-08-20, and 2026-09-08

All six items flagged for fresh verification (CM5 module, CM5 IO Board,
RD70HVF1C, the FPE housing bracket, the R&L wattmeter, and the NKK
LB15CKW01) were checked against live vendor pages on 2026-08-20 and are
now reflected in the tables above with their real current price and stock
level. **The one finding worth repeating here:** board 5's exact CM5
module (SKU CM5016032, 16 GB/32 GB/no-Wi-Fi) was out of stock at every
vendor checked on 2026-08-20 with no backorder ETA — **resolved
2026-08-26 by substituting the in-stock 64 GB sibling, CM5016064, at
the same price** (see the UPDATE box near the top). Everything else
verified as in-stock and buyable at the listed price.

**2026-09-08 — MCP23017-E/SO.** Checked against DigiKey's live product
page after a broker offer claimed a 22+ week US lead time on this part:
**Active, 6,432 in stock, 4-week manufacturer lead time, $1.62/1 ·
$1.35/25 · $1.32/100.** The claimed shortage does not exist. Added to
§1 as a buy-now row — see the CAUTION box there. **The generalizable
finding, pairing with the AD9744 lesson (build log 2026-08-31):** an
"Active" status and an *actual* shortage are two separate questions, and
so are a *claimed* shortage and a real one. Check the authorized
distributor's own page before believing either direction.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.8 | 2026-09-20 | Bill's 2026-09-17 reply folded in: the **Si5340 daughterboard and the PIN-diode T/R switch board are not available** (both ordered, both crossed off), the 100 W PA is still unreleased (12–15 V rail when it lands), and the 20 W PA sells only as a semi-kit. The full order actually placed, larger than §1 because of spares and a second experimental build, is recorded in `k9hz-board-order.md`. |
| 0.7 | 2026-09-08 | §1 gains a **components-for-the-bare-boards** subsection with one buy-now row: **MCP23017-E/SO ×4** (board 3 U35, board 2 U15, board 7 U1/U2), ~$34 for a 25-tube, verified Active with 6,432 in DigiKey stock. Prompted by a broker offer claiming a 22+ week shortage that the distributor's own page contradicts — recorded as a CAUTION box, since the other three parts offered (`TSL2561T`, `TPS54302DDCR`, `MCP2515-I/SO`) appear nowhere in Kestrel's BOMs at all. |
| 0.6 | 2026-08-26 | Receipt reconciliation, same evening: the CM5 purchase was actually PiShop bundle **5450-SC1578 at $416.75** — module + IO Board REV 2 + passive Cooler + 27 W USB-C PSU in one SKU — so the planned DigiKey IO Board order is unnecessary and a second 27 W PSU arrives as a bonus. PiShop order total with 2× Pico 2: **$428.75 + $11.51 shipping + $33.02 tax = $473.28** (real figures, receipt-verified, replacing the ~$460 estimate). CM5 and IO Board rows updated to match. |
| 0.5 | 2026-08-26 | **The whole buy-now list ordered in one pass** (same day as Rev 0.4's restock finding): CM5016064 ($370.00, PiShop.us), CM5 IO Board ($20.00, DigiKey), passive Cooler for CM5 (~$5), 2× Pico 2 with headers ($6.00 each, PiShop.us), SparkFun NEO-M9N breakout (U.FL/Qwiic, ~$35, genuine SparkFun via Amazon, PPS pin verified against SparkFun's hookup guide), Bingfu SMA-male active GPS antenna, and 4× U.FL-to-SMA-female pigtails. Rows flipped from Buy now to ORDERED. Pico 2 dev row added same day (Phase 4 loopback fixtures — plain Pico 2, not the W). |
| 0.4 | 2026-08-26 | CM5 shortage resolved by substitution: the owner found the 64 GB sibling **CM5016064** in stock at PiShop.us at $370.00 — same 16 GB RAM, same no-wireless, same price as the scarce 32 GB variant. Verified against the live product page (non-wireless confirmed) and accepted as the purchased config; §2 caution box rewritten from shortage-warning to buy-now, CM5 row flipped to Buy now with the IO Board and passive Cooler for CM5 bundled into the order. §7 stock-out note updated to record the resolution. |
| 0.3 | 2026-08-20 | §5 renamed "Front panel switches and encoders" — added DuPPa I2C RGB encoder pricing (RGB Encoder + I2CEncoder V2.1 + RGB LED Ring v1.1, €97.60 ex VAT for 4), replacing K9HZ's dual-encoder boards. Confirmed the CM5016032 stock-out at a third vendor (Amazon/Waveshare) in the §2 caution box. |
| 0.2 | 2026-08-20 | Fresh pricing verification pass on all 6 flagged items — surfaced the CM5016032 stock-out risk (§2, callout box). Dropped Bill K9HZ's 100 W PA board (`K9HZ_100W_PA_RD100HHF1_Vers`) from §1 entirely — Bill confirmed directly it still isn't ready; board 1 remains Kestrel's own RD70HVF1C design, already decided 2026-08-18. |
| 0.1 | 2026-08-20 | First edition — consolidates `k9hz-board-order.md` and `kestrel-new-parts.md` into one purchasing-focused view, with fresh price verification on volatile/high-value items in progress. |
