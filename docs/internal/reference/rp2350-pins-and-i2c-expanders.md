# RP2350 Pin Map and I²C Expander Reference

*The same treatment given to the CM5's 40-pin header, now for the RP2350 (Pico 2 module): every pin, its real alternate functions, what Kestrel currently uses it for, and what's still free. Followed by a detailed look at what the project's I²C GPIO-expander chips are doing today and what else they could do. Verified against Raspberry Pi's own official RP2350 and Pico 2 datasheets and Microchip's own MCP23017 datasheet. August 2026.*

> **IMPORTANT:** **Decision changed after this document was written.** On 2026-09-15 the owner closed decision-audit item 4: board 5 carries a **bare RP2350B, placed by the fab house**, not the Pico 2 module this reference maps. What still holds: the **chip-level GPIO function table** (§2, from the RP2350 datasheet's Bank 0 table) and the whole I²C section. What no longer holds: the Pico 2's 40-pin header mapping, the "26 usable GPIO" count, and the pin-budget alarm — the RP2350B brings **48 GPIO** (`GPIO0`–`GPIO47`) to its QFN-80 pads, 8 of them analog-capable (Raspberry Pi microcontroller documentation, verified 2026-09-15). The pin allocation is redone against the RP2350B at work order step **B2**; treat Pico 2 physical pin numbers below as historical.

## In a nutshell

Two real, official sources ground the pin table:

1. **Raspberry Pi's own RP2350 datasheet** (`datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf`), Table 3 ("GPIO Bank 0 Functions") — the chip's real function-select table, downloaded and read directly.
2. **Raspberry Pi's own Pico 2 datasheet** (`datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf`), Figure 2 (the board's real pinout diagram) — read directly off the rendered page to get the physical pin-to-GPIO mapping for the actual module Kestrel uses (U6 on board 5).

**A pin-budget finding worth reading first:** the RP2350 only exposes 26 general-purpose GPIOs on the Pico 2's 40-pin header (of the chip's 30 total — four are consumed internally by the module itself). Once every currently-open Kestrel gap that needs an RP2350 pin is actually assigned one — Interface A's ~8 signals, the T/R sequencer, the amp-key driver, the CW key/paddle jack, protection telemetry, and board 2's relay/ADC control — the real count of pins needed is close to the real count available. This is a genuine, load-bearing finding: RP2350 pin planning is not busywork, it's a real constraint the fresh schematic has to solve deliberately, not late.

The I²C section that follows answers the second half of your question: Kestrel doesn't have one I²C bus, it has (at least) three separate ones, with different masters and different purposes, and getting them straight matters for the same reason the CM5-vs-RP2350 "GPIO domain" distinction mattered in the earlier document.

## 1. The Raspberry Pi Pico 2 module — physical facts

Kestrel's board 5 uses a genuine **Raspberry Pi Pico 2** module (U6), not a bare RP2350 chip — confirmed in `board5-bom.csv` and the project's own decision to avoid hand-soldering a QFN-only part (feature P2). **Caveat added 2026-09-06: that decision is REOPENED.** The hand-solder premise behind it was reversed on 2026-08-31 (decision-audit item 19), and decision-audit **item 4** now re-decides Pico 2 vs. a bare **RP2350B** at the work order's B2 pin-allocation pass — where QFN-80's **48 GPIO against the Pico 2's 26** is the live argument, and directly relevant to the pin budget this very document maps. Everything below describes the Pico 2 as currently fitted; treat it as the incumbent, not a settled answer. The Pico 2 carries the RP2350A variant (the QFN-60 package, 30 GPIOs total) and brings most — not all — of those GPIOs to its 40-pin, 0.1″-pitch header.

**Four of the RP2350's 30 GPIOs never reach the header at all** — they're wired inside the Pico 2 module to the module's own support circuitry, and Kestrel cannot repurpose them for anything:

| RP2350 GPIO | What the Pico 2 module uses it for |
|---|---|
| GPIO23 | Controls the on-board buck-boost power supply's Power Save pin |
| GPIO24 | Senses whether USB VBUS is present |
| GPIO25 | Drives the Pico 2's own on-board LED |
| GPIO29 | Measures VSYS/3 in ADC mode (board self-monitoring) |

That leaves **26 real, usable GPIOs** (GPIO0–22, 26, 27, 28) plus the **RUN** pin (a dedicated hardware reset input, not a general-purpose pin) on the header Kestrel actually has to work with.

## 2. The full 40 pins

Column meanings match the CM5 document: **RP2350 real alternate functions** is the chip's own function-select table (every function that GPIO can be switched to — `SIO`, `PIO0`, `PIO1`, and `PIO2` are omitted from the prose discussion below where they'd just repeat, since they're available on essentially every pin as plain software-driven or PIO-driven digital I/O). **Kestrel: current use** comes from `hardware/kicad/connection-report.md`, generated from the schematics currently being rebuilt — real precedent, not yet re-ratified in the fresh design (same caveat as the board 5/8 decision logs). **Candidate future uses** are real technical options tied to specific open Gaps, not decisions.

| Pin | GPIO / rail | RP2350 real alternate functions | Kestrel: current use | Candidate future uses |
|---|---|---|---|---|
| 1 | GP0 | SPI0 RX, **UART0 TX**, I2C0 SDA, PWM0 A, SIO, PIO0/1/2, QMI CS1n, USB OVCUR DET | **`UART_RP_TX`** — the RP2350's UART0 TX, talking to the CM5's UART0 RX on header pin 8 | — (assigned) |
| 2 | GP1 | SPI0 CSn, **UART0 RX**, I2C0 SCL, PWM0 B, SIO, PIO0/1/2, TRACECLK, USB VBUS DET | **`UART_RP_RX`** — UART0 RX, from the CM5's UART0 TX on header pin 10 | — (assigned) |
| 3 | GND | — | Ground return | — |
| 4 | GP2 | SPI0 SCK, UART0 CTS, I2C1 SDA, PWM1 A, SIO, PIO0/1/2, TRACEDATA0, USB VBUS EN, UART0 TX | **Unassigned** | `PWM1 A` — a real candidate for sidetone generation (Gap G13) if the RP2350-side option is chosen |
| 5 | GP3 | SPI0 TX, UART0 RTS, I2C1 SCL, PWM1 B, SIO, PIO0/1/2, TRACEDATA1, USB OVCUR DET, UART0 RX | **Unassigned** | `PWM1 B` — pairs with pin 4 for a second sidetone/filtered-output channel |
| 6 | GP4 | SPI0 RX, UART1 TX, I2C0 SDA, PWM2 A, SIO, PIO0/1/2, TRACEDATA2, USB VBUS DET | **`FP_SDA`** — front-panel I²C data (real precedent: `connection-report.md`, board 7's key-scan and encoder bus) | — (assigned) |
| 7 | GP5 | SPI0 CSn, UART1 RX, I2C0 SCL, PWM2 B, SIO, PIO0/1/2, TRACEDATA3, USB VBUS EN | **`FP_SCL`** — front-panel I²C clock, same bus as pin 6 | — (assigned) |
| 8 | GND | — | Ground return | — |
| 9 | GP6 | SPI0 SCK, UART1 CTS, I2C1 SDA, PWM3 A, SIO, PIO0/1/2, USB OVCUR DET, UART1 TX | **Unassigned** | `I2C1 SDA` — a real second I²C bus, distinct from the front-panel one, if board 2's real-time relay/telemetry control (part of Gap G5) needs its own bus rather than sharing pins 4/5 |
| 10 | GP7 | SPI0 TX, UART1 RTS, I2C1 SCL, PWM3 B, SIO, PIO0/1/2, USB VBUS DET, UART1 RX | **Unassigned** | `I2C1 SCL` — pairs with pin 9 for the same board-2 bus candidate |
| 11 | GP8 | SPI1 RX, UART1 TX, I2C0 SDA, PWM4 A, SIO, PIO0/1/2, QMI CS1n, USB VBUS EN | **Unassigned** | Plain GPIO for the CW key/paddle jack (Gap G2) — first contact |
| 12 | GP9 | SPI1 CSn, UART1 RX, I2C0 SCL, PWM4 B, SIO, PIO0/1/2, USB OVCUR DET | **Unassigned** | Plain GPIO for the CW jack's second contact (paddle dit/dah, Gap G2) |
| 13 | GND | — | Ground return | — |
| 14 | GP10 | SPI1 SCK, UART1 CTS, I2C1 SDA, PWM5 A, SIO, PIO0/1/2, USB VBUS DET, UART1 TX | **Unassigned** | Amp-key driver output (Gap G3) — `RP_AMP_KEY` currently has no RP2350 pin at all; this or any nearby free pin closes that gap |
| 15 | GP11 | SPI1 TX, UART1 RTS, I2C1 SCL, PWM5 B, SIO, PIO0/1/2, USB VBUS EN, UART1 RX | **Unassigned** | If suggestion 3.2 (digital amp-control protocol) from the world-class roadmap is adopted: `UART1 TX` pairs with pin 14's partner for a real serial link to the amplifier |
| 16 | GP12 | HSTX, SPI1 RX, UART0 TX, I2C0 SDA, PWM6 A, SIO, PIO0/1/2, CLOCK GPIN0, USB OVCUR DET | **Unassigned** | T/R sequencer output (Gap G5) — e.g. the T/R relay drive line |
| 17 | GP13 | HSTX, SPI1 CSn, UART0 RX, I2C0 SCL, PWM6 B, SIO, PIO0/1/2, CLOCK GPOUT0, USB VBUS DET | **Unassigned** | T/R sequencer output — e.g. PA bias enable/gate |
| 18 | GND | — | Ground return | — |
| 19 | GP14 | HSTX, SPI1 SCK, UART0 CTS, I2C1 SDA, PWM7 A, SIO, PIO0/1/2, CLOCK GPIN1, USB VBUS EN, UART0 TX | **Unassigned** | Front-panel interrupt line (Gap G6) — the DuPPa encoders' open-drain INT and the MCP23017s' INT outputs both need a home; this is a real candidate |
| 20 | GP15 | HSTX, SPI1 TX, UART0 RTS, I2C1 SCL, PWM7 B, SIO, PIO0/1/2, CLOCK GPOUT1, USB OVCUR DET, UART0 RX | **Unassigned** | Interface A candidate — `RESET_n` (the isolation-barrier reset line listed among Gap G1's undrawn signals) |
| 21 | GP16 | HSTX, SPI0 RX, UART0 TX, I2C0 SDA, PWM0 A, SIO, PIO0/1/2, USB VBUS DET | **`SPI_MOSI`** — but note: implemented as a **PIO1 SPI-slave program**, not the hardware SPI0 peripheral (Strategy Ch. 8 §3: PIO1's fractional clock divider hits exactly 62.5 MHz; the hardware SPI peripheral's coarser divider may not) | — (assigned) |
| 22 | GP17 | HSTX, SPI0 CSn, UART0 RX, I2C0 SCL, PWM0 B, SIO, PIO0/1/2, USB VBUS EN | **`SPI_CE0`** — same PIO1 program as pin 21 | — (assigned) |
| 23 | GND | — | Ground return (SPI bus return path) | — |
| 24 | GP18 | HSTX, SPI0 SCK, UART0 CTS, I2C1 SDA, PWM1 A, SIO, PIO0/1/2, USB OVCUR DET, UART0 TX | **`SPI_SCLK`** — same PIO1 program | — (assigned) |
| 25 | GP19 | HSTX, SPI0 TX, UART0 RTS, I2C1 SCL, PWM1 B, SIO, PIO0/1/2, QMI CS1n, USB VBUS DET, UART0 RX | **`SPI_MISO`** — same PIO1 program | — (assigned) |
| 26 | GP20 | SPI0 RX, UART1 TX, I2C0 SDA, PWM2 A, SIO, PIO0/1/2, CLOCK GPIN0, USB VBUS EN | **`SPI_DRDY`** — data-ready interrupt, plain GPIO/PIO input rather than a bus signal | — (assigned) |
| 27 | GP21 | SPI0 CSn, UART1 RX, I2C0 SCL, PWM2 B, SIO, PIO0/1/2, CLOCK GPOUT0, USB OVCUR DET | **Unassigned** | Interface A candidate — `SD_RX2` (the reserved second-receiver data line, feature R7) or `BCLK`/`FSYNC` if the PIO0 I²S pin group lands here |
| 28 | GND | — | Ground return | — |
| 29 | GP22 | SPI0 SCK, UART1 CTS, I2C1 SDA, PWM3 A, SIO, PIO0/1/2, CLOCK GPIN1, USB VBUS DET, UART1 TX | **Unassigned** | Interface A candidate — the remaining PIO0 I²S/TDM signal(s), or `SCL_ISO`/`SDA_ISO` (the isolated I²C pair) |
| 30 | RUN | — (dedicated hardware reset input, not a FUNCSEL pin) | **Unassigned** — likely target of the CM5 header's still-unratified `RP_RUN` candidate (open question B5-1) | If B5-1 resolves to "yes, RP_RUN drives the RP2350's reset": this is the physical destination pin |
| 31 | GP26 | SPI1 SCK, UART1 CTS, I2C1 SDA, **PWM5 A**, SIO, PIO0/1/2, USB VBUS EN, UART1 TX — **also ADC0** (one of the RP2350's 4 analog inputs) | **Unassigned** | Real ADC input candidate for protection telemetry (Gap G5) — e.g. PA temperature or supply current sense |
| 32 | GP27 | SPI1 TX, UART1 RTS, I2C1 SCL, **PWM5 B**, SIO, PIO0/1/2, USB OVCUR DET, UART1 RX — **also ADC1** | **Unassigned** | Second real ADC candidate for protection telemetry — e.g. SWR bridge readback if it needs to reach the RP2350 directly rather than through board 2's own AD7991 |
| 33 | GND | — | Ground return | — |
| 34 | GP28 | SPI1 RX, UART0 TX, I2C0 SDA, **PWM6 A**, SIO, PIO0/1/2, USB VBUS DET — **also ADC2** | **Unassigned** | Third real ADC candidate — e.g. PA bias feedback, closing feature T3's "bias is a digital value, verified" loop with an actual readback path |
| 35 | ADC_VREF | — (analog reference voltage input) | Reference for whichever GPIO26–28 ADC inputs get used | — |
| 36 | 3V3(OUT) | — (power rail, Pico 2's own regulator output) | Available 3.3 V for small external circuitry directly off the Pico 2 | — |
| 37 | 3V3_EN | — (pull low to disable the Pico 2's onboard regulator) | Normally left floating/high | — |
| 38 | GND | — | Ground return | — |
| 39 | VSYS | — (power rail, 1.8–5.5 V input to the Pico 2's onboard buck-boost regulator) | Board 5 supplies this from its own point-of-load rail | — |
| 40 | VBUS | — (5 V, only present if the Pico 2's own micro-USB port is connected) | Not used — Kestrel doesn't connect anything to the Pico 2's own USB port | — |

> **NOTE:** Every "Unassigned" row above is real, free capacity — but the candidate uses listed are *options the silicon supports*, cross-referenced against real open Gaps, not decisions. Every one still needs to go through `board5-decision-log.md` before it's real, the same as the CM5 header's open pins.

## 3. The pin-budget reality check

Counting what's genuinely still needed against what's genuinely still free:

**Still needed, real and cited:**
- Interface A's ~8 undrawn signals (Gap G1): `BCLK`, `FSYNC`, `SD_RX`, `SD_TX`, `SD_RX2`, `RESET_n`, `SCL_ISO`, `SDA_ISO`
- T/R sequencer + PA bias (Gap G5): at minimum a T/R relay drive, a PA bias enable, and likely a bias DAC value or PWM line — 2–4 pins
- Protection telemetry (Gap G5, feature T11): SWR/temperature/current sensing — up to 3 real ADC inputs (GPIO26–28 are the only candidates)
- Amp-key driver (Gap G3): 1 pin minimum, 2 if the digital amp-control protocol (world-class roadmap suggestion 3.2) is adopted
- CW key/paddle jack (Gap G2): 1 pin (straight key) or 2 (iambic paddle)
- Front-panel interrupt line (Gap G6): 1 pin
- `RP_RUN` target (open question B5-1): the dedicated RUN pin, not a general GPIO — doesn't compete with the budget below, but still needs a decision

**Total real, currently-cited demand: roughly 16–20 pins**, against **17 genuinely free general-purpose GPIOs** (pins 4/5/9/10/11/12/14/15/16/17/19/20/27/29, plus the 3 ADC-capable pins 31/32/34 already counted above within that demand). This is close enough that the fresh schematic should treat RP2350 pin allocation as a single, real, first-class design pass — done once, deliberately, and recorded — rather than assigned gap-by-gap as each one happens to get resolved.

## 4. The I²C GPIO expanders — what MCP23017 actually offers

Every I²C expander named anywhere in Kestrel's design (`k9hz-board-order.md`, `kestrel-board-book.md` Ch. 2/3/7, feature R3/T5/F2 in the master inventory) is the same real part family: **Microchip's MCP23017** (or its SPI-bus sibling MCP23S17, not used here). Verified directly against Microchip's own datasheet (DS21952B):

- **16 bidirectional I/O lines per chip**, split into two independently-configurable 8-bit ports, `GPA0–7` and `GPB0–7`.
- **I²C up to 1.7 MHz** (Kestrel's use is almost certainly the standard 100 kHz or 400 kHz mode — nothing in the project's documented control traffic needs more).
- **Three hardware address pins (A0–A2)**, each tied to ground or the supply rail, giving addresses `0x20`–`0x27` — **up to eight MCP23017 chips can share one I²C bus** without conflict, simply by wiring their address pins differently.
- **Two interrupt outputs, INTA and INTB**, independently configurable as active-high, active-low, or open-drain, and configurable to either operate independently (INTA for port A, INTB for port B) or be mirrored together onto a single line — meaning a whole board's worth of key/relay changes can be flagged by ONE wire back to whichever controller masters that bus, instead of that controller having to poll.
- **Interrupt-on-change** can trigger either from any pin transition, or from comparison against a configured default value per pin — useful for "did this input move at all" (a key press) versus "did this input leave its expected safe state" (a relay that didn't land where commanded).
- **A polarity-inversion register** lets an active-low input (a switch that pulls to ground when pressed) be read back as logical "1 when pressed" in software, without extra hardware.
- **Configurable weak pull-ups** on every input pin — relevant for the key-scan and relay-sense use cases here, since it removes the need for discrete pull-up resistors on every contact.
- **1 µA maximum standby current** — negligible against Kestrel's own power budgets even with several chips populated.

### 4.1 — What's actually happening today, board by board

Kestrel doesn't have one I²C bus — it has (at minimum) **three separate ones**, with different masters, and getting them right matters exactly the way distinguishing the CM5's 40-pin header from the RP2350's own pins mattered in the earlier document.

**Bus 1 — the front-panel bus, RP2350-mastered.** Board 7's key-scan MCP23017s and the four DuPPa I²C rotary-encoder modules all sit on this bus, and the board book is explicit about why: *"Everything lands at the RP2350 — never the CM5 — so a button press or a knob detent is debounced and ordered by the same deterministic authority that runs the keyer"* (Board Book Ch. 7). Real, current wiring: `FP_SDA`/`FP_SCL` on RP2350 pins 6/7 (GP4/GP5, per `connection-report.md`), through connector J53. Eighteen key contacts need two MCP23017 chips (16 lines max per chip) — matching the board book's own count exactly. The DuPPa encoders "daisy-chained on I²C with addresses set by solder jumper" (Board Book Ch. 7) — using the same address-pin mechanism described above.

**Bus 2 — board 2's relay and telemetry control, RP2350-bound but not yet drawn.** Board 2's LPF band-select relays and the AD7991 SWR/power-measurement ADC are described as reporting to the RP2350 — *"giving the RP2350 numbers fast enough to trip on a fault mid-syllable"* (Board Book Ch. 2) — because T/R sequencing and the protection trip are real-time, safety-adjacent functions that the determinism-boundary rule keeps off the CM5. **However, no document specifies which physical bus or pins carry this control** — it is real, cited, intended RP2350 territory, but genuinely undrawn, which is exactly why it appears in this document's candidate-use column (pins 9/10) and in Gap G5. Feature T5 confirms the real parts: MCP23017-E/SO, plus ULN2803A relay drivers, 74HC237 and CD74HC4514M96 decoders, and MASWSS0179 RF switches.

**Bus 3 — the isolated bus crossing Interface A, CM5-mastered.** Board 3's BPF preselector relays are explicitly on the *other* side of the determinism boundary: *"Control arrives over an I²C bus driving MCP23017 I/O-expander chips that operate the relays — in Kestrel, that I²C comes across the isolation barrier from the CM5's control channel, so band switching is a configuration act, never a timing-critical one"* (Board Book Ch. 3). This is a real, separate, dedicated I²C isolator at the barrier (`isolation-barrier-review.md` §4: "two quad-channel parts plus a dedicated I²C isolator"), listed among Interface A's undrawn signals as `SCL_ISO`/`SDA_ISO` (Gap G1). This same bus almost certainly also reaches board 4's own Si5351 synthesizers and PE4312 attenuators, since those are also non-time-critical configuration, not real-time control — though no document states this explicitly, so it's flagged here as a well-grounded inference, not a fact.

**A fourth, separate bus already exists in real precedent: the RTC/supervisor telemetry bus.** `connection-report.md` shows `I2C1_SCL`/`I2C1_SDA` wired directly from the old CM5 module's GPIO3/GPIO2 pins to the DS3231M RTC (U8) on board 5, continuing over the J50 harness to board 8's ATtiny1626 supervisor (`I2C_SUP_SCL`/`I2C_SUP_SDA` on the supervisor's PB0/PB1 pins). **This is very likely the real, concrete reason `I2C1` shows up in `board5-interconnect-design.md` §1's prose as "already allocated" without a ratified pin number** (open question B5-1) — it isn't the front-panel bus, and it isn't the isolated barrier bus; it's the CM5's own bus for reading the time-of-day clock and battery telemetry (feature U12). This connects the dots on B5-1 with real, cited evidence, though the pin number itself (candidate: CM5 header pins 3/5, GPIO2/GPIO3) still needs formal re-ratification post-pivot, same as everything else in that decision log.

### 4.2 — What else these chips could do (real spare capacity)

- **Board 7's two MCP23017s are fully committed** — eighteen key contacts already use nearly all 32 available lines across the two chips (16 + 16), leaving only a handful of lines free per chip depending on whether Bill's board scans a true matrix (fewer lines needed, more decode logic) or wires every key individually (more lines, simpler logic) — explicitly still an open item in Board Book Ch. 7's "Where it stands." Real spare capacity here can't be quoted precisely until that's resolved.
- **Board 2's and board 3's real per-pin (`GPA`/`GPB`) wiring is not documented anywhere in this project's own files** — only the functional role (which relays, which bands) is described in prose. This means their exact spare capacity is genuinely unknown rather than merely uncounted; if K9HZ's own board documentation (outside this repository) specifies the exact GPA/GPB-to-relay map, that would be the real source to check before assuming any spare lines exist.
- **The interrupt-mirroring feature (INTA/INTB) is not mentioned as used anywhere in Kestrel's own documents.** Given board 7's front panel already needs an interrupt line back to the RP2350 (Gap G6, candidate pin 19/GP14 above), wiring the two MCP23017s' interrupt outputs together (mirrored) onto that one line — rather than needing two separate interrupt pins — is a real, datasheet-supported option worth considering when G6 is resolved.
- **Every MCP23017's address pins support up to 8 devices per bus.** If board 2's relay/telemetry bus (Bus 2 above) ever needs more I/O than one chip provides — for example if the world-class roadmap's digital amp-control suggestion or additional relay-sensed feedback lines are added — adding a second MCP23017 on the same physical bus is a real, supported, zero-new-wire option, not a redesign.

## Sources

- Raspberry Pi RP2350 Datasheet, Section 1.2.3 "GPIO functions (Bank 0)," Table 3 — `datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf`, downloaded and read directly 2026-08-30.
- Raspberry Pi Pico 2 Datasheet, Section 3.1 "Raspberry Pi Pico 2 pinout," Figure 2 — `datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf`, downloaded and read directly (the pinout diagram, an image, was rendered and read visually since it isn't extractable as text) 2026-08-30.
- Microchip MCP23017/MCP23S17 Datasheet (DS21952B) — real feature list, address range, and interrupt behavior confirmed directly against the manufacturer's document.
- `hardware/kicad/connection-report.md` — real current RP2350-side pin assignments, generated from the schematics being rebuilt; treated as precedent per the board 5/8 decision logs, not unquestionable final fact.
- `docs/internal/design/kestrel-board-book.md` Ch. 2, 3, 7 — real descriptions of which I²C bus masters which board's relay/key control, and why.
- `docs/internal/design/isolation-barrier-review.md` §4 — the dedicated I²C isolator crossing Interface A.
- `docs/internal/reference/kestrel-master-feature-inventory.md` and `docs/internal/design/board5-decision-log.md` — the Gap numbers and open questions this document's candidate uses are cross-referenced against.
- `docs/internal/reference/kestrel-worldclass-feature-roadmap.md` — suggestion 3.2 (digital amplifier-control protocol), referenced in the pin table's candidate-use column.
