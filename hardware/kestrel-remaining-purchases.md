# What's Left to Buy

*A dated snapshot — 2026-08-26, the evening the pre-board-5 silicon
order went in — of everything the Kestrel project still needs to
purchase, organized by what each item is waiting on. Derived from the
purchasing guide (Rev 0.6) and the new-parts ledger, which remain the
living sources; when they change, this snapshot is superseded, not
edited. August 2026.*

## In a nutshell

Everything buyable-today that retires risk has now been bought — the
Phase 0 kit (2026-08-17) and today's compute/GPS orders ($571.08,
receipt-verified across PiShop and two Amazon orders). What
remains falls into four buckets: **~$810 buyable now** whenever the
budget says go (bench equipment, front-panel switches, encoders — no
technical gate, one time-sensitive item); **the K9HZ bare-board order**,
waiting on Bill's restock ("a few weeks" as of 2026-08-20); **the
board-gated components**, which must *not* be bought until each board
has a layout — that's most of the part count but it's deliberately
frozen; and **the enclosure**, which is quote-based and waits on real
board dimensions. Nothing in the frozen buckets is forgotten: every
part is already named, priced where possible, and tied to the decision
that put it there in the ledgers this snapshot is drawn from.

## 1. Buyable now — no technical gate, ~$810 total

These have no layout dependency. The only reasons to wait are budget
and pacing.

### Bench and test equipment (~$405–420) — needed in two waves

**ORDERED 2026-08-27: the entire Amazon half of this table** — probes,
probe cable, BECEN 50 dB tap, both tap adapters, SMA pads, RTL-SDR,
ferrite sheet, and the stub kit (**$309.00, receipt-confirmed**). And **ORDERED 2026-08-27, same session: the DigiKey ferrite order**
(10× 2631803802 toroids + 5× 0443167251 + 5× 0443164251 snap-ons,
**$115.00 receipt-confirmed**). With the wattmeter inbound from R&L, **every line of
the bench and test-equipment list is now bought or inbound — this
section is CLOSED.**

The EMC half is needed **before board 4 bring-up**; the
test-plan half **by first-light transmit testing**. All verified
against live vendor pages 2026-08-18/20 (recheck anything older than a
few weeks — this market is volatile):

| Item | Pick | Vendor | Price |
|---|---|---|---|
| ~~PEP wattmeter~~ | ~~CN-501H2~~ — **ORDERED 2026-08-27** from R&L Electronics ($143.95 + shipping); the one time-sensitive line is retired | — | — |
| Near-field probe set | Thincol-class 5-pc kit, 1 MHz–7 GHz, SMA (candidate URL vetted 2026-08-26 — NOT yet ordered) | Amazon | ~$15–19 |
| Mix-31 toroids ×10 | Fair-Rite 2631803802 (FT240-31 equivalent; FT140-31 is unobtainable) | DigiKey | $63 |
| Mix-43 snap-ons ×10 | Fair-Rite 0443-series hinged (avoid DigiKey kit 0199000033 — mix 61, wrong for HF) | DigiKey | ~$25–30 |
| Flexible ferrite sheet | 200×300×0.2 mm adhesive | Amazon | ~$13 |
| Power tap | **BECEN 100 W / 50 dB** N-type fixed attenuator, ASIN B0F383396C (revised from 40 dB 2026-08-27 — the 40 dB variant vanished, and 50 dB is safer: 0 dBm out at full power, tinySA-safe even with pads forgotten). Unidirectional — mark the N-male input side | Amazon | ~$70–90 |
| SMA attenuator pads | AURSINC 10/20/30 dB kit, 2 W | Amazon | $33 |
| RTL-SDR | Nooelec NESDR SMArt v5 (0.5 ppm TCXO) | Amazon | $44.95 |
| RG-58 bulk spool (DEFERRED — first-light consumable) | 100 ft unterminated spool for cutting quarter-wave stubs 20 m and down (20 m needs ~11.4 ft, 40 m ~23 ft, 160 m ~85 ft at VF 0.66; only the tee end needs a connector — splice onto a cut jumper half). Buy when band-by-band transmit testing starts | Amazon / DX Engineering | ~$25–40 |
| Stub coax + tee (picks pinned 2026-08-27) | uxcell RG58 BNC M-M 10 ft **2-pack** (ASIN B07T3BKDZ7 — one jumper, one cut for stubs; low-band stubs need bulk RG-58 later) + Eightwood BNC tee 1M/2F (ASIN B00WFZRNMQ) + 2× SMA-male→BNC-female adapters (ASIN B0CLYVBT3C-class) | Amazon | ~$25–30 |
| SMA extension cable | 3 ft RG316, SMA male → SMA female (2-pack; the probe hangs on the cable, tinySA stays on the bench) | Amazon | ~$10 |
| Tap input adapter | XRDS-RF **N-female → SO-239** 2-pack (ASIN B0DKNJXTW6) — screws onto the tap's N-male input; the radio's PL-259 jumper plugs in. Carries the full 100 W | Amazon | ~$8–10 |
| Tap output adapter | DGZZI **N-male → SMA-female** 2-pack (ASIN B071L2C1ZK) — screws into the tap's N-female output; SMA pads chain on | Amazon | ~$7–9 |

Already owned and off the list: tinySA Ultra, MFJ dry dummy load,
oscilloscope, multimeters, 13.8 V supply.

### Front-panel switches (~$346)

**18× NKK LB15CKW01** (22 mm round, SPDT momentary, non-illuminated) —
DigiKey part 1046410, $19.23 each at qty 18 = **$346.14**, 936 in
factory stock at last check. The decision (2026-08-19/20): Bill's
switch-board footprints go unpopulated; real panel-mount switches wire
remotely. The switch part is decided and panel-independent — buyable
any time. (Illuminated NKK/E-Switch alternatives exist at +$280–540 and
need a driver stage; recorded as a nice-to-have, not the default.)

### Front-panel encoders (~$105–110 + shipping/import duty)

**4× DuPPa I2C RGB encoder system** (RGB Encoder €4.00 + I2CEncoder
V2.1 €5.50 + RGB LED Ring v1.1 €14.90 = €24.40 each, €97.60 ex VAT
total), direct from duppa.net (Italy — no US distributor; landed cost
resolves at their checkout, and US import duty now applies to all
inbound packages). Decided 2026-08-20, replacing K9HZ's dual-encoder
boards; quadrature decode happens on each encoder's own microcontroller,
so the RP2350 just reads I²C. No layout gate — but overseas lead time
argues for ordering ahead of board 7 integration work.

## 2. Waiting on Bill — the K9HZ bare-board order

Bill confirmed (2026-08-20) his boards are **out of stock, a few weeks
out**. When he restocks, the order per `k9hz-board-order.md` (bare
T41 PCBs historically under $5 each; Bill confirms module totals):

| Tier | Boards |
|---|---|
| 1 — must order | T41-RF-board-V012.8 (development mule), T41 BPF board (board 3), K9HZ LPF module 3-board set (board 2 candidate), switch matrix board, dual-PE4312 attenuator daughterboard; si5351A oscillator daughterboard optional |
| 2 — recommended | 20 W PA (AI6YM radio's TX path), si5340 oscillator daughterboard (Rev B LO evaluation), PIN-diode T/R switch (100 W QSK evaluation) |
| 3 — optional | Second-receiver adapter, single-PE4312 daughterboard, digital attenuator |

**Components for those boards** come from the compiled BOM workbook
(`docs/published/Kestrel_V12.6_Component_BOMs.pdf`) once the board
order is confirmed — the RF board's set alone runs ~$92.61. Ordering
components after the boards are confirmed avoids stocking parts for
boards that change.

## 3. Frozen until each board has a layout — do not buy yet

Most of the project's remaining part count lives here, and it is
deliberately unbuyable today: footprint and placement decisions are
what make a part orderable, and buying ahead of them is how a project
accumulates parts that don't fit. Every row is already decided and
recorded in `kestrel-new-parts.md`; this is the summary, not the
authority:

| Board | Waiting parts (headline items) |
|---|---|
| 5 — compute carrier | Production **RP2350B / RP2354B, fab-placed** (item 4, 2026-09-15) plus its flash, crystal, and core-supply parts, DS3231-class RTC + CR2032 holder, shielded magjack, 2× USB-C receptacles, M.2 2280 socket, stock SMT shield can (Q4 size), 6-pin mini-DIN DATA jack (provisional, Q12), RCA + amplifier-key switching element (Q10), GPS bandpass filter, bulkhead SMA + bias injection |
| 1 — PA (Kestrel's own design) | **RD70HVF1C ×2 + 2 lifetime spares — RF Parts or Minikits only, ~$40 each** (counterfeits rampant elsewhere; buy spares in the same order, the RD line prunes without notice), driver devices (PA Q4), transformer cores, bias DAC, sensors |
| 2/3 — receive path | PIN-diode T/R network + reverse-bias supply (full-QSK commitment), 2× bulkhead BNC + bypass relay for the RX in/out loop |
| 4 — Rev A conversion | **NAU88C22YG codec, $2.41 — BOM trap: not NAU8822**, the near-identical elder part; PCM1804 ADC, PCM1794 DAC, 2× Si5351A, 0.5 ppm TCXO, ADuM/Si86xx isolators (~$10–14), LM4871-class class-AB speaker amp |
| 4 — Rev B (later) | AD9445BSVZ-125 ADC, Abracon ABLNO-V-122.880MHZ VCXO ($12.57), ECP5 FPGA (LFE5U-25F, $22.33) |
| 6 — display adapter | Flat-cable ferrite cores for the DSI/board 6 ribbons (~$10–20 — aperture sized to actual ribbon width; the one ferrite deliberately excluded from the early kit) |
| 7 — front panel | Conductive braided EMI sleeve for the harness (waits on Q5 settling the conductor count) |
| 9 — internal ATU | Relay bank, binary L/C toroid set, bypass relay — also gated on evaluating K9HZ's in-progress ATU first |

## 4. The enclosure — quote-based, waits on real dimensions

**Front Panel Express** (decided 2026-08-19): the enclosure and
engraved front panel can't be quoted until real board 4/5/8/9 depths
and board 7's control positions exist — that drawing is the gate (E1).
Riding along with that order when it happens:

| Item | Price | Notes |
|---|---|---|
| FPE enclosure + engraved front panel | Quote-based | Housing Profile 1/2 mix, bottom access panel on the slide-nut track |
| Stabilizing corner brackets — order as **GG WS 0111** 4-pack | $13.78 | Required past FPE's own 150 mm threshold ("GZ WI 10 01" is the manual's description, not the orderable SKU) |
| Conductive gasket tape, finger stock, feedthrough capacitors | ~$100–150 across the build | Bought parts, per the buildability rule — scissors-and-screwdriver installation |
| Honeycomb vent panel, sized to the fan cutout | ~$15–30 | Stock catalog EMI part, not hand-drilled |

## What this all adds up to

| Bucket | Rough total | Gate |
|---|---|---|
| Buyable now (bench + switches + encoders) | **~$810** | Budget only; wattmeter is time-sensitive |
| K9HZ boards + their components | ~$150–250 (est., Bill confirms) | Bill's restock, "a few weeks" from 2026-08-20 |
| Board-gated components | ~$300–500 (est., PA devices dominate) | Each board's layout |
| Enclosure + EMC hardware | Quote + ~$130–195 | The FPE drawing (E1) |

Add the ~$750 already spent (Phase 0 kit ~$180, 2026-08-17; compute and
GPS orders $571.08 receipt-verified, 2026-08-26; plus the AI6YM kit the
project already owns) and the complete-radio picture stays consistent
with what the Strategy has said all along: a premium, no-compromises
build — the cost story is tracked in the build log's money ledger, not
estimated here.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 1.0 | 2026-08-26 | First snapshot, taken the day the compute/GPS bundle was ordered. Supersede by regenerating from the purchasing guide and new-parts ledger — do not hand-edit this into a second living document. |
