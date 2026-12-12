# CM5 IO Board 40-Pin GPIO Reference

*Every pin on the CM5 IO Board's 40-pin GPIO header (J8): what it physically is, every function the RP1 chip can switch it to, what Kestrel currently uses it for, and what's still free for future use. Verified against Raspberry Pi's own vendor files and the official RP1 datasheet — not reconstructed from memory. August 2026.*

## In a nutshell

Two real, independent sources feed this table, and neither is a guess:

1. **The physical pin layout** (which header pin is which GPIO, ground, or power rail) was extracted directly from Raspberry Pi's own CM5 IO Board KiCad schematic — the vendor reference files already in this repo at `hardware/kicad/vendor/cm5io-rev2/`, downloaded from Raspberry Pi's official Product Information Portal. It matches the well-known standard Raspberry Pi 40-pin layout, confirmed rather than assumed.
2. **What each GPIO can be switched to** comes from Raspberry Pi's official **RP1 Peripherals datasheet** (`datasheets.raspberrypi.com/rp1/rp1-peripherals.pdf`), Table 4 ("GPIO function selection"). The CM5 (like the Raspberry Pi 5) routes its 40-pin header through the **RP1 southbridge chip**, not directly through the main BCM2712 SoC — RP1 is a different chip with its own function-select table, and the datasheet states its function map was deliberately chosen "to match user-facing functions on the 40-pin header of a Raspberry Pi 4 Model B," so pin behavior is compatible with older Pi boards even though the underlying silicon is new.

**What Kestrel currently uses** is pulled from the ratified table in `board5-interconnect-design.md` §1 (rev. 2026-08-29). **What's still free** lists the pin's real RP1 capabilities so a future decision (in `board5-decision-log.md`) has the real menu of options in front of it, not a guess about what the silicon can do.

> **NOTE:** RP1 exposes 28 GPIOs (0–27) but the 40-pin header only carries 26 of them as general-purpose pins. GPIO0 and GPIO1 are dedicated by hard convention across every Raspberry Pi board to the HAT ID EEPROM (they appear on the header as `ID_SD`/`ID_SC`, pins 27/28) and should not be repurposed for anything else — every HAT and every piece of Pi-ecosystem tooling assumes this.

## How to read each row

- **Header pin** — the physical pin number on J8 (1–40), silkscreened on the IO Board itself.
- **GPIO / rail** — the RP1 GPIO number, or the power/ground rail, wired to that pin.
- **RP1 real alternate functions** — every function RP1's FUNCSEL register can switch that GPIO to, verbatim from the datasheet's Table 4, in the order the table lists them. `SYS_RIO`/`PROC_RIO`/`PIO` (plain software-driven digital I/O in three different flavors) and `GPCLK` (general-purpose clock in/out) are available on essentially every pin and are omitted from the prose discussion below where they'd just repeat — they're still listed in the table for completeness.
- **Kestrel: current use** — what's ratified in `board5-interconnect-design.md` today, or "unassigned."
- **Candidate future uses** — for unassigned pins, which of that pin's *real* alternate functions could plausibly serve one of Kestrel's own still-open needs (from `kestrel-master-feature-inventory.md`'s Gap list). These are **options the silicon supports, not decisions** — every one still needs to go through the decision-log process before it's real.

## The full 40 pins

| Pin | GPIO / rail | RP1 real alternate functions | Kestrel: current use | Candidate future uses |
|---|---|---|---|---|
| 1 | +3.3V | — (power rail) | Header power | — |
| 2 | +5V | — (power rail) | Header power | — |
| 3 | GPIO2 | SPI0_CSn[3], DPI_VSYNC, UART1_CTS, **I2C1_SDA**, UART0_IR_RX, SYS_RIO[2], PROC_RIO[2], PIO[2], SPI2_SIO[0] | **Unassigned** — likely `I2C1` (see open question B5-1: mentioned as "already allocated" in the design doc's prose, but never given a ratified pin number) | If not I2C1: UART1_CTS, or a plain GPIO for something like the CW key/paddle jack (Gap G2) |
| 4 | +5V | — (power rail) | Header power | — |
| 5 | GPIO3 | SPI0_CSn[2], DPI_HSYNC, UART1_RTS, **I2C1_SCL**, UART0_IR_TX, SYS_RIO[3], PROC_RIO[3], PIO[3], SPI2_SCLK | **Unassigned** — likely `I2C1` partner to pin 3 (same open question B5-1) | If not I2C1: UART1_RTS, or a second plain GPIO for the CW jack's second contact (Gap G2 — e.g. paddle dit/dah needs two inputs) |
| 6 | GND | — | Ground return | — |
| 7 | GPIO4 | GPCLK[0], DPI_D[0], UART2_TX, I2C2_SDA, UART0_RI, SYS_RIO[4], PROC_RIO[4], PIO[4], SPI3_CSn[0] | **`GPS_RX`** (RP2350/RP1 side receiving the GPS module's transmit line) | — (assigned) |
| 8 | GPIO14 | PWM0[2], DPI_D[10], UART4_CTS, I2C3_SDA, **UART0_TX**, SYS_RIO[14], PROC_RIO[14], PIO[14], SPI5_SIO[0] | **`UART_RP_TX`** (hardware UART0 — this is the fixed, conventional Pi UART0 TX pin) | — (assigned) |
| 9 | GND | — | Ground return | — |
| 10 | GPIO15 | PWM0[3], DPI_D[11], UART4_RTS, I2C3_SCL, **UART0_RX**, SYS_RIO[15], PROC_RIO[15], PIO[15], SPI5_SCLK | **`UART_RP_RX`** (hardware UART0 RX, the fixed conventional pin) | — (assigned) |
| 11 | GPIO17 | SPI1_CSn[1], DPI_D[13], MIPI1_DSI_TE, UART0_RTS, SYS_RIO[17], PROC_RIO[17], PIO[17] | **Unassigned** | Sidetone PWM is not available here (no PWM0 alt on this pin) — but a plain GPIO output/input works for a sidetone request line to the CM5 (Gap G13), or as the second CW-jack contact if pins 3/5 go to I2C1 |
| 12 | GPIO18 | SPI1_CSn[0], DPI_D[14], I2S0_SCLK, PWM0[2], I2S1_SCLK, SYS_RIO[18], PROC_RIO[18], PIO[18], GPCLK[1] | **`GPS_PPS`** (GPS pulse-per-second input) | — (assigned). Note: this pin also supports `PWM0[2]` and I2S clock functions, unused since it's committed to GPS_PPS |
| 13 | GPIO27 | SDIO0_DAT[3], DPI_D[23], I2S0_SDO[3], AUDIO_IN_DAT1, I2S1_SDO[3], SYS_RIO[27], PROC_RIO[27], PIO[27], SPI1_CSn[1] | **Unassigned** — the pre-pivot `schematic-review-checklist.md` proposed `RP_RUN` (RP2350 reset) here, but this is never ratified post-pivot (open question B5-1) | If not RP_RUN: a plain GPIO reset/control line, or `AUDIO_IN_DAT1`/`I2S1_SDO[3]` if a second I2S consumer ever appears |
| 14 | GND | — | Ground return | — |
| 15 | GPIO22 | SDIO0_CLK, DPI_D[18], I2S0_SDI[1], I2C3_SDA, I2S1_SDI[1], SYS_RIO[22], PROC_RIO[22], PIO[22] | **Unassigned** | `I2C3_SDA` if a third I2C bus is ever needed (e.g. isolating the front-panel bus from a future peripheral); plain GPIO for the CW key jack (Gap G2) or amp-key driver logic (Gap G3) |
| 16 | GPIO23 | SDIO0_CMD, DPI_D[19], I2S0_SDO[1], I2C3_SCL, I2S1_SDO[1], SYS_RIO[23], PROC_RIO[23], PIO[23] | **Unassigned** | `I2C3_SCL` (pairs with pin 15); otherwise plain GPIO for any of the still-open front-panel interrupt line (Gap G6) needs |
| 17 | +3.3V | — (power rail) | Header power | — |
| 18 | GPIO24 | SDIO0_DAT[0], DPI_D[20], I2S0_SDI[2], I2S1_SDI[2], SYS_RIO[24], PROC_RIO[24], PIO[24], SPI2_CSn[1] | **Unassigned** | Plain GPIO for CW key/paddle (Gap G2), amp-key driver feedback (Gap G3), or a DATA-jack PTT input if J25 survives (Gap G4) |
| 19 | GPIO10 | **SPI0_SIO[0]** (MOSI), DPI_D[6], UART3_CTS, I2C1_SDA, SYS_RIO[10], PROC_RIO[10], PIO[10], SPI4_SIO[1] | **`SPI_MOSI`** (hardware SPI0, fixed conventional pin) | — (assigned) |
| 20 | GND | — | Ground return (SPI bus return path) | — |
| 21 | GPIO9 | **SPI0_SIO[1]** (MISO), DPI_D[5], UART3_RX, I2C0_SCL, SYS_RIO[9], PROC_RIO[9], PIO[9], SPI4_SIO[0] | **`SPI_MISO`** (hardware SPI0, fixed conventional pin) | — (assigned) |
| 22 | GPIO25 | SDIO0_DAT[1], DPI_D[21], I2S0_SDO[2], AUDIO_IN_CLK, I2S1_SDO[2], SYS_RIO[25], PROC_RIO[25], PIO[25], SPI3_CSn[1] | **`SPI_DRDY`** (data-ready interrupt line — this GPIO has no fixed standard SPI function; it was picked deliberately since it isn't needed for anything else) | — (assigned) |
| 23 | GPIO11 | **SPI0_SCLK**, DPI_D[7], UART3_RTS, I2C1_SCL, SYS_RIO[11], PROC_RIO[11], PIO[11], SPI4_SCLK | **`SPI_SCLK`** (hardware SPI0, fixed conventional pin) | — (assigned) |
| 24 | GPIO8 | **SPI0_CSn[0]** (CE0), DPI_D[4], UART3_TX, I2C0_SDA, SYS_RIO[8], PROC_RIO[8], PIO[8], SPI4_CSn[0] | **`SPI_CE0`** (hardware SPI0 chip-select, fixed conventional pin) | — (assigned) |
| 25 | GND | — | Ground return | — |
| 26 | GPIO7 | SPI0_CSn[1], DPI_D[3], UART2_RTS, I2C3_SCL, UART0_DSR, SYS_RIO[7], PROC_RIO[7], PIO[7], SPI3_SCLK | **`CM5_HALT_REQ`** (input — board 8 supervisor requesting a graceful halt; moved here 2026-08-29 after a real conflict was caught against the GPS link on GPIO5) | — (assigned) |
| 27 | ID_SD | I2C0_SDA (GPIO0's function, fixed) | **Reserved — HAT ID EEPROM.** Not a general-purpose pin on any Pi-ecosystem board; do not reassign. | — |
| 28 | ID_SC | I2C0_SCL (GPIO1's function, fixed) | **Reserved — HAT ID EEPROM.** Same as pin 27. | — |
| 29 | GPIO5 | GPCLK[1], DPI_D[1], UART2_RX, I2C2_SCL, UART0_DTR, SYS_RIO[5], PROC_RIO[5], PIO[5], SPI3_SIO[1] | **`GPS_TX`** (GPS module's transmit line into the RP1 side; note this pin was the *first* home of `CM5_HALT_REQ` before the 2026-08-29 conflict was caught and it was moved to pin 26) | — (assigned) |
| 30 | GND | — | Ground return | — |
| 31 | GPIO6 | GPCLK[2], DPI_D[2], UART2_CTS, I2C3_SDA, UART0_DCD, SYS_RIO[6], PROC_RIO[6], PIO[6], SPI3_SIO[0] | **`CM5_HALTED_n`** (output — halt-complete acknowledgement, active low, read by board 8's supervisor) | — (assigned) |
| 32 | GPIO12 | **PWM0[0]**, DPI_D[8], UART4_TX, I2C2_SDA, AUDIO_OUT_L, SYS_RIO[12], PROC_RIO[12], PIO[12], SPI5_CSn[0] | **Unassigned** | `PWM0[0]` is a real, direct candidate for sidetone generation (Gap G13's "PWM-filtered analog out" option) if that path is chosen over routing sidetone through the CM5's own audio stack |
| 33 | GPIO13 | **PWM0[1]**, DPI_D[9], UART4_RX, I2C2_SCL, AUDIO_OUT_R, SYS_RIO[13], PROC_RIO[13], PIO[13], SPI5_SIO[1] | **Unassigned** | Second PWM channel — pairs with pin 32 if sidetone (or any other RP2350-generated analog signal) wants stereo or a filtered two-tone output |
| 34 | GND | — | Ground return | — |
| 35 | GPIO19 | SPI1_SIO[1], DPI_D[15], I2S0_WS, PWM0[3], I2S1_WS, SYS_RIO[19], PROC_RIO[19], PIO[19] | **Unassigned** | `PWM0[3]` (third PWM channel) or a full second SPI bus (SPI1) partner to pins 38/40 below, if a future peripheral needs its own bus separate from the sample-data SPI0 link |
| 36 | GPIO16 | SPI1_CSn[2], DPI_D[12], MIPI0_DSI_TE, UART0_CTS, SYS_RIO[16], PROC_RIO[16], PIO[16] | **`DISP_BL_EN`** (backlight PWM/enable) — **see caution below** | — (assigned, but see Gap G10) |
| 37 | GPIO26 | SDIO0_DAT[2], DPI_D[22], I2S0_SDI[3], AUDIO_IN_DAT0, I2S1_SDI[3], SYS_RIO[26], PROC_RIO[26], PIO[26], SPI5_CSn[1] | **`DISP_TOUCH_INT`** (touch controller interrupt) — **see caution below** | — (assigned, but see Gap G10) |
| 38 | GPIO20 | SPI1_SIO[0], DPI_D[16], I2S0_SDI[0], GPCLK[0], I2S1_SDI[0], SYS_RIO[20], PROC_RIO[20], PIO[20] | **Unassigned** | SPI1 data line (pairs with pins 35/40 for a second full SPI bus), or `GPCLK[0]` if a future board ever needs a clock output referenced to the RP1 side instead of board 4's TCXO domain |
| 39 | GND | — | Ground return | — |
| 40 | GPIO21 | SPI1_SCLK, DPI_D[17], I2S0_SDO[0], GPCLK[1], I2S1_SDO[0], SYS_RIO[21], PROC_RIO[21], PIO[21] | **Unassigned** | SPI1 clock line (completes the second-SPI-bus option with pins 35/38), or `I2S0_SDO[0]`/`I2S1_SDO[0]` if a second, RP1-side digital audio path is ever wanted independent of board 4's isolated I²S link |

> **CAUTION:** Pins 36 (`DISP_BL_EN`) and 37 (`DISP_TOUCH_INT`) are the subject of **Gap G10** in the master feature inventory and open question equivalent in the strategy documents: `kestrel-strategy.md` Ch. 13 and `kestrel-board-book.md` Ch. 6 both say the backlight PWM and touch controller I²C should be owned by the **RP2350** ("so brightness works before Linux is up and during a CM5 crash"), but this table's assignment — taken directly from the ratified `board5-interconnect-design.md` §1 — puts both signals on the **CM5/RP1 side** of the 40-pin header instead. This table reports what is currently *drawn*, not which side of that contradiction is correct. Resolve via the decision-log process before treating either as final.

## Why some pins look "wasted" and can't just be reassigned freely

Four of Kestrel's current assignments (pins 19/21/23/24 for `SPI_MOSI`/`SPI_MISO`/`SPI_SCLK`/`SPI_CE0`, and pins 8/10 for `UART_RP_TX`/`UART_RP_RX`) are on the pins they're on **because RP1's hardware SPI0 and UART0 blocks are only available at those specific physical locations** — moving them would mean bit-banging the protocol in software instead of using RP1's dedicated hardware peripheral, which the project's real-time budget doesn't allow for the 62.5 MHz sample link. The GPS and halt-handshake signals, by contrast, don't need a hardware peripheral (they're either a plain UART-speed serial link the RP2350 side handles, or simple digital I/O), which is why they were free to move during the 2026-08-29 conflict fix.

## Sources

- **Physical pin layout:** `hardware/kicad/vendor/cm5io-rev2/CM5_GPIO.kicad_sch` — Raspberry Pi's own KiCad design files for the CM5 IO Board, revision 2 (RP-008099-DD-1), downloaded 2026-08-27 from the Raspberry Pi Product Information Portal. Extracted via `kicad-cli sch export netlist` and cross-checked pin-by-pin against connector J8's real net list — not read off a printed diagram.
- **RP1 alternate-function table:** Raspberry Pi RP1 Peripherals datasheet, Chapter 3.1.1 "Function select," Table 4 — official document at `datasheets.raspberrypi.com/rp1/rp1-peripherals.pdf`, downloaded and read directly (not summarized from a third party) 2026-08-30.
- **Kestrel's current ratified assignments:** `docs/internal/design/board5-interconnect-design.md` §1, rev. 2026-08-29 (h).
- **Candidate future uses:** cross-referenced against the open Gaps in `docs/internal/reference/kestrel-master-feature-inventory.md` and the open questions in `docs/internal/design/board5-decision-log.md` — offered as real technical options, not decisions.
