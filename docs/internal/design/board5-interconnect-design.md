# Board 5 Interconnect: Verified Connector Pinouts and Signal Allocation

> **IMPORTANT:** **Superseded in part, 2026-09-15.** This document describes board 5 built around a **Raspberry Pi Pico 2 module**. Decision-audit **item 4** was closed that day: board 5 now carries a **bare RP2350B, placed by the fab house**, for its 48 GPIO. Every Pico 2 part, footprint, pin number, and mounting detail below is historical; the RP2350's intended *signals* (SPI and UART to the CM5, the front-panel I²C bus, sequencer and protection lines) carry forward into the redraw, which is allocated against the RP2350B at work order step **B2**.

*The technical foundation for board 5's rework from CM5 carrier to
GPIO/DSI interconnect (decision-audit item 25). Every pinout below is
extracted directly from Raspberry Pi's own official CM5 IO Board
netlist (`hardware/kicad/vendor/cm5io-rev2/`), not assumed from
general Raspberry Pi knowledge — this project's own hard-learned rule
about verifying against real sources, applied here specifically
because a wrong guess on a 40-pin header is exactly the kind of error
that isn't obvious until hardware doesn't boot. August 2026.*

## In a nutshell

Board 5 needs to connect to the IO Board through **three** of its
connectors, not one: the 40-pin GPIO header (J8) for the SPI sample
link, control UART, and general control signals; the small 2×7 header
(J2) for boot-strap and power-sequencing signals the old CM5-carrier
design had direct access to that the 40-pin header does not expose;
and one of the two D-PHY connectors (J5 or J16) for the display. This
document records the real, verified pin-outs of all three, and
proposes the signal allocation for board 5's own GPIO usage.

## 1. The 40-pin GPIO header (IO Board ref J8)

Extracted from the real netlist, all 40 pins:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +3.3V | 2 | +5V |
| 3 | GPIO2 | 4 | +5V |
| 5 | GPIO3 | 6 | GND |
| 7 | GPIO4 | 8 | GPIO14 |
| 9 | GND | 10 | GPIO15 |
| 11 | GPIO17 | 12 | GPIO18 |
| 13 | GPIO27 | 14 | GND |
| 15 | GPIO22 | 16 | GPIO23 |
| 17 | +3.3V | 18 | GPIO24 |
| 19 | GPIO10 | 20 | GND |
| 21 | GPIO9 | 22 | GPIO25 |
| 23 | GPIO11 | 24 | GPIO8 |
| 25 | GND | 26 | GPIO7 |
| 27 | ID_SD | 28 | ID_SC |
| 29 | GPIO5 | 30 | GND |
| 31 | GPIO6 | 32 | GPIO12 |
| 33 | GPIO13 | 34 | GND |
| 35 | GPIO19 | 36 | GPIO16 |
| 37 | GPIO26 | 38 | GPIO20 |
| 39 | GND | 40 | GPIO21 |

This is the standard Raspberry Pi 40-pin layout (confirmed, not
assumed — matches the well-known convention, and now independently
verified from the vendor's own file).

### Proposed allocation against board 5's existing signal names

Sheet `03_pico2_rt.kicad_sch` already defines these global labels for
the RP2350 side of the link: `SPI_MOSI`, `SPI_MISO`, `SPI_SCLK`,
`SPI_CE0`, `SPI_DRDY`, `UART_RP_TX`, `UART_RP_RX`. Standard Pi GPIO
alternate functions place the hardware SPI0 bus and UART0 at fixed
pins, so the allocation is mostly forced, not chosen:

| Board 5 signal | GPIO | Header pin |
|---|---|---|
| `SPI_MOSI` | GPIO10 | 19 |
| `SPI_MISO` | GPIO9 | 21 |
| `SPI_SCLK` | GPIO11 | 23 |
| `SPI_CE0` | GPIO8 | 24 |
| `UART_RP_TX` | GPIO14 | 8 |
| `UART_RP_RX` | GPIO15 | 10 |
| `SPI_DRDY` (interrupt, not a bus wire) | GPIO25 | 22 |
| `DISP_BL_EN` (backlight enable, output) | GPIO16 | 36 |
| `DISP_TOUCH_INT` (touch controller interrupt, input) | GPIO26 | 37 |
| `CM5_HALT_REQ` (input — request to halt) | GPIO7 | 26 |
| `CM5_HALTED_n` (output — halt-complete, active low) | GPIO6 | 31 |
| `GPS_TX` (input — GPS module's transmit) | GPIO5 | 29 |
| `GPS_RX` (output — GPS module's receive) | GPIO4 | 7 |
| `GPS_PPS` (input — pulse-per-second) | GPIO18 | 12 |

**Ratified 2026-08-29, corrected 2026-08-29 (h).** `SPI_DRDY` has no
fixed standard-function pin; GPIO25/16/26/7/6/5/4/18 were checked
against every other signal already allocated on this header (I2C1,
UART, SPI, `RP_RUN`) and against the 40-pin header's standard reserved
functions (ID_EEPROM on 27/28 only) — none conflict. **A real conflict
was caught and fixed during PCB layout, not before**: `CM5_HALT_REQ`
was first ratified onto GPIO5, but inspecting the old CM5-direct
sheet's actual pad list (necessary for the PCB removal pass, §7)
turned up a GPS link — `GPS_TX`/`GPS_RX`/`GPS_PPS` — wired straight to
CM5 GPIO5/GPIO4/GPIO18 in the old design, a link this document's
earlier revisions had missed entirely because it isn't part of the
RP2350 SPI/UART/I2C bundle. `CM5_HALT_REQ` was moved to GPIO7 to make
room; GPIO4/5/6/18 now carry the GPS link, kept away from the SPI
cluster (pins 19–24) to keep the sample-data bus's electrical
neighbors clean. Ground pins 6/9/14/20/25/30/34/39 provide the return
path; use more than one for the SPI bus specifically to keep its
return path short.

**`CM5_HALT_REQ`/`CM5_HALTED_n`'s source, resolved:** traced directly
from board 8's power-supervisor schematic
(`board8-power-supervisor/04_supervisor.kicad_sch`) — the ATtiny1626
supervisor drives `CM5_HALT_REQ` (output) and reads `CM5_HALTED_n`
(input). They cross from board 8 to board 5 through harness connector
J50, land on board 5's `01_power_pol.kicad_sch` as pass-through global
labels, and now continue onto the 40-pin header above instead of a
direct module pin. A separate, distinct signal in the same J50 bundle,
`RP2350_NOTIFY`, gives the RP2350 its own independent heads-up before
power drops (it owns PA bias/T-R sequencing) — not the same wire as
the CM5 halt handshake, and not affected by this change.

## 2. The 2×7 boot/power header (IO Board ref J2)

This is the connector that carries the signals the old CM5-carrier
design had direct, same-board access to, which the 40-pin GPIO header
does **not** expose:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | GND | 2 | nRPIBOOT |
| 3 | GND | 4 | EEPROM_nWP |
| 5 | GND | 6 | SYNC_OUT |
| 7 | GND | 8 | *(unconnected)* |
| 9 | GND | 10 | USBOTG |
| 11 | GND | 12 | PMIC_ENABLE |
| 13 | GND | 14 | PWR_BUT |

The old sheet's `CM5_nRPIBOOT`, `CM5_PWR_BTN`, `CM5_HALT_REQ` /
`CM5_HALTED_n`-class signals map onto `nRPIBOOT` and `PWR_BUT` here
directly. `CM5_HALT_REQ`/`CM5_HALTED_n` don't appear on this header by
those names — **open question, needs its own check**: whether those
were board5-local signals derived from `PWR_BUT` in the old design
(in which case they still work, just generated on board 5's own side
now) or whether they need a different source. Flagging rather than
guessing.

**Board 5 needs a physical connection to J2, not just J8** — a second,
smaller header pair — to reach these signals at all.

## 3. The display connector — D-PHY, not "DSI" by name (IO Board ref J5 or J16)

Correcting an assumption made earlier in this same investigation: the
connector initially guessed to be DSI/CSI (part number
`690-019-298-412`, refs J10/J22) is actually **HDMI** — verified from
the real netlist (`HDMI1_D0..D2_P/N`, `HDMI1_CK_P/N`, `HDMI1_CEC`,
etc.). The real display connectors are **J5 and J16**, both 22-pin,
carrying a standard 4-lane MIPI D-PHY interface (shared physical layer
between DSI output and CSI camera input — the IO Board exposes two
identical connectors, one wired as DSI-capable, one as CSI-capable, in
Raspberry Pi's usual convention):

| Pin | Signal (J5, shown; J16 identical with DPHY1/SCL1/SDA1) | Pin | Signal |
|---|---|---|---|
| 1 | GND | 2 | DPHY0_D0_N |
| 3 | DPHY0_D0_P | 4 | GND |
| 5 | DPHY0_D1_N | 6 | DPHY0_D1_P |
| 7 | GND | 8 | DPHY0_C_N |
| 9 | DPHY0_C_P | 10 | GND |
| 11 | DPHY0_D2_N | 12 | DPHY0_D2_P |
| 13 | GND | 14 | DPHY0_D3_N |
| 15 | DPHY0_D3_P | 16 | GND |
| 17 | CAM_GPIO0 | 18 | CAM_GPIO1 |
| 19 | GND | 20 | SCL0 |
| 21 | SDA0 | 22 | +3.3V |

**Resolved 2026-08-29, from the IO Board's own PCB silkscreen**
(`CM5IO.kicad_pcb`, not inferred): J5 sits at board coordinates
(90.5, 75) directly under a silkscreen label reading **"CAM/DISP 0"**;
J16 sits at (126.5, 75) under **"CAM/DISP 1"**, with a second nearby
note reading "Fit two jumpers for CAM/DISP 1." **Both connectors are
display-capable** — the original either/or premise was wrong. J16
additionally needs two jumpers populated to select its CAM-vs-DISP
mode (matching the CM5 datasheet's own note that CAM1/DSI1 "became
dual-purpose" on CM5); J5 needs none, making it the simpler choice for
Kestrel's kit-buildability standard. **`07_cm5_io_interconnect.kicad_sch`
already wired J58 to J5/DPHY0 — confirmed correct, no schematic change
needed.** The old sheet's
`DSI_C_N/P`, `DSI_D0_N/P` through `D3`, `DISP_SCL`/`DISP_SDA` map onto
whichever connector's `DPHY*_C_N/P`, `DPHY*_D0..D3_N/P`, `SCL*`/`SDA*`
that turns out to be. `DISP_BL_EN` and `DISP_TOUCH_INT` are not on
this connector at all — they're simple GPIO/I²C signals; ratified onto
the 40-pin header as GPIO16/GPIO26 respectively (§1).

## 4. Fan control header (IO Board ref J14) — noted, not yet needed

Exposes `PWM` (pin 2) and `TACHO` (pin 4) for fan control. Not
currently in board 5's signal list; noted here in case the radio's own
cooling design wants to piggyback on the IO Board's fan header rather
than running a separate one.

## 5. What's still open before schematic capture starts

1. ~~Ratify `SPI_DRDY`'s GPIO25 assignment~~ — **closed 2026-08-29**:
   GPIO25/16/26/5/6 ratified for `SPI_DRDY`/`DISP_BL_EN`/
   `DISP_TOUCH_INT`/`CM5_HALT_REQ`/`CM5_HALTED_n` (§1), checked against
   every other allocated signal on the header.
2. ~~Resolve `CM5_HALT_REQ`/`CM5_HALTED_n`'s real source~~ — **closed
   2026-08-29**: traced to board 8's power supervisor via harness
   connector J50 (§1).
3. ~~Confirm which of J5/J16 is display vs. camera-capable~~ — **closed
   2026-08-29**: both are, per the IO Board's own silkscreen (§3); J5
   needs no jumpers and is the connector already wired in the
   schematic.
4. ~~Decide the physical connector Kestrel uses on board 5's own side
   to mate with J8, J2, and J5~~ — **closed 2026-08-29, see §6.**
5. Address the enclosure/noise-isolation follow-ups already named in
   `cm5-carrier-architecture-review.md` §7 before finalizing physical
   placement.
6. **New, found during PCB layout 2026-08-30**: design the USB-PD
   source circuit that actually powers the IO Board — see §7. The
   40-pin header's `+5V`/`+3V3` pins are not the real power path.

## 6. Board 5's physical mating connectors

Checked each IO Board connector's real footprint directly in
`CM5_GPIO.kicad_sch`/`CM5_HighSpeed.kicad_sch` rather than assuming
from general Pi knowledge — J8 and J2 turned out to be ordinary
0.1" pin headers, not anything Pi-specific:

| IO Board connector | Real part/footprint | Type |
|---|---|---|
| J8 (40-pin GPIO) | Toby THD-20-R, `PinHeader_2x20_P2.54mm_Vertical` | 2×20, 2.54mm pitch, **male** |
| J2 (2×7 boot/power) | `PinHeader_2x07_P2.54mm_Vertical` | 2×7, 2.54mm pitch, **male** |
| J5 (D-PHY display) | Hirose FH12-22S-0.5SH(55) | 22-pos, 0.5mm pitch **FFC/FPC ZIF socket** |
| J11 (USB-C, power/CAT data) | GCT USB4105-xx-A, `USB_C_Receptacle_..._16P` | USB-C receptacle |
| J12 (stacked dual USB3-A) | MTCONN_UBAF30-D2011 | 2× USB3 Type-A |

Board 5's own connectors, and the cable joining them, follow directly
from that plus the noise-isolation steer in
`cm5-carrier-architecture-review.md` §7 ("shielded FFC for DSI;
twisted or shielded wiring for the GPIO-carried SPI/UART... over a
plain ribbon cable"). **Standing rule, per the owner's explicit
direction (2026-08-29, restated and strengthened 2026-08-30): shielded
cable on every link in this design, not just where §7 originally
called it out for DSI — "everything shielded unless it is impossible
to do."** Twisted-pair without shielding is not treated as
equivalent; it is not carried anywhere in this design as a co-equal
option, only ever considered and dropped in favor of a real shielded
part.

**J8 mate:** a standard female 2×20, 2.54mm IDC box header on board 5.
A *plain* 40-conductor ribbon is exactly what §7 warns against — it
runs the SPI sample-data bus right past whatever switching noise the
IO Board's own layout radiates. Real, DigiKey-listed cable: **3M
HF365/40SF** (40-conductor, foil-shielded flat cable), standard IDC
termination — no custom crimping skill beyond what a plain ribbon
already needs. (3M 1700/40TB, a twisted-pair-only flat cable, was
considered and dropped in favor of the shielded part per the standing
rule above.) Only ~12 of the 40 conductors carry a real signal (§1);
board 5 only needs to populate those pins on its own PCB and can leave
the rest as no-connects.

**J2 mate:** only two real signals live here (`CM5_nRPIBOOT`,
`CM5_PWR_BTN`) plus ground returns — carrying a full 14-conductor
ribbon for two signals is unnecessary conductor count sitting near the
receiver for no benefit, so this uses a small 4-way locking header
(schematic: `07_cm5_io_interconnect.kicad_sch`'s J57, a
`Connector_Generic:Conn_01x04` symbol — pin1 `CM5_nRPIBOOT`, pin2 GND,
pin3 `CM5_PWR_BTN`, pin4 GND) instead of matching J8's ribbon family.
Cable: **Belden 9534** (24 AWG, 4-conductor, foil-shielded computer
cable) — a real, ordinary, widely-stocked DigiKey/Mouser part, small
enough for a short hand-terminated jumper onto the 4-way header, no
crimp tool needed beyond soldering.

**J5 mate:** a matching Hirose FH12-family 22-pos, 0.5mm-pitch FFC
socket on board 5, joined by a **shielded** FFC cable — confirmed a
real product class, not a hopeful guess: Hirose's own FH12 datasheet
states the connector "support[s]... shielded FFC applications," and
Molex's Premo-Flex FFC line ships EMI-protected FFC jumpers built
specifically for connectors in this family (foil/braid shielding plus
first/last-pin grounding). FFC cables are inherently custom-length by
nature — ordering one to the enclosure's actual display run length is
normal practice, not a special case. Keep the run as short as the
enclosure allows, per §7.

**J11 mate (power + CAT gadget data):** J11 is one physical USB-C
socket that has to do two jobs — receive power from board 5's
TPS25751D circuit (§7), and carry the CM5's USB-OTG data out to a
panel-facing jack for CAT access (`cm5-carrier-architecture-review.md`
§6a has the full reasoning). Board 5's own connector lives on
`09_usb_cat_gadget.kicad_sch`'s `J61`, a real **8-pin JST-PH**
(`Connector_Generic:Conn_01x08`, footprint `JST_PH_S8B-PH-K_1x08_
P2.00mm_Horizontal`) carrying 7 real signals (`VBUS`, `GND`, `CC1`,
`CC2`, `GND`, `D+`, `D-`) plus one spare — merged 2026-08-30 from two
separate 4-pin parts once PCB placement showed their combined
courtyard overhead didn't fit board 5, even though the total board
area was available (one 8-pin connector's overhead beats two 4-pin
connectors' combined overhead). Cable: **Belden 9538** (24 AWG,
8-conductor, foil-screened industrial multicore cable) — a real,
DigiKey/Mouser-stocked part sized to carry all 7 real conductors
shielded, matching the panel-facing `J62` gadget jack at the other
end.

**J12 mate (host port data):** taps J12's port-0 pins (`VBUS`, `GND`,
`D+`, `D-` — USB2 speed only, not the SuperSpeed pairs, to avoid a
signal-integrity risk on a cable run) via `08_usb_host.kicad_sch`'s
`J59`, a 4-pin `Connector_Generic:Conn_01x04` (same JST-PH family as
the rest of board 5). Cable: **Belden 9534** (24 AWG, 4-conductor,
foil-shielded computer cable) — the same real part already specified
for J2's link, reused here since both carry exactly 4 real
conductors; no reason to source a second part for the same job.

Sourcing note: exact DigiKey/Mouser cable-assembly SKUs (length,
connector-end orientation) depend on the enclosure's real cable run,
which isn't fixed yet — pick those once placement is set, not now.

## 7. Power delivery to the IO Board — the 40-pin header is not the path

Found while starting the PCB layout pass (removing the old CM5-direct
footprint required understanding the new power architecture, not just
copying the old one). Checked directly against the IO Board's real
schematic rather than assuming the 40-pin header's `+5V`/`+3.3V` pins
work the way they did on the old direct-attach design.

**The real requirement, from Raspberry Pi's own published spec:** the
CM5 IO Board wants **5 V at 5 A (25 W) via USB-C Power Delivery** —
confirmed both by RPi's own documentation and by inspecting the real
schematic: connector J11 (the board's USB-C port) has `CC1`/`CC2`
actively wired for PD negotiation. **There is no other power-input
connector anywhere on the IO Board** — checked all four of its
schematic sheets and its full PCB footprint list.

**Why the 40-pin header can't carry this instead:** its `+5V`/`+3.3V`
pins (J8 pins 1/2/4/17) are the ordinary low-current HAT-power
breakout every Pi-family header has — a couple of small-gauge
conductors, not sized for the board's full 5 A. Pushing 5 A through a
shielded ribbon cable's power conductors would reproduce exactly the
"harness arithmetic" failure `kestrel-strategy.md` already identified
and solved once, by keeping the TPS54560B converters immediately
beside the CM5 rather than feeding 5 V over any real cable length.
Genuine 5 A delivery over USB-C additionally **requires actual USB-PD
protocol** — Type-C's resistor-only (non-PD) signaling tops out at
3 A, confirmed against the USB-C specification.

**The regulators already on board 5 are not the problem.** Two TI
TPS54560B converters at 5 A each (10 A combined, `power-part-
selection.md`) already exceed the IO Board's 5 A need with margin —
they were sized before this pivot for a comparable load and need no
resizing. What's missing is the **delivery path**: a real USB-PD
source circuit between board 5's existing 5 V rail and the IO Board's
USB-C port, instead of routing power through the GPIO/DSI signal
cable.

**Superseded 2026-08-30: the TPS25740B pick below was replaced.** The
first version of this circuit specified TI's TPS25740B, fully
pin-strap configured with no external EEPROM or MCU (see rev 0.9 in
the history table for the original design, kept there rather than
deleted). Checking TI's own product page — prompted by researching
where to get a KiCad symbol for it — found it marked **Not Recommended
for New Designs (NRND)**, and the same is true of its whole immediate
family (TPS25740, TPS25740A) and even TI's own named successor
(TPS25750). Shipping an NRND part in a kit other people build for
years is a real defect, not a cosmetic one, so the circuit is
redesigned below around TI's actual current, Active part for this
role — **TPS25751** — rather than locking in a part TI is already
winding down.

**Proposed circuit, checked against the real datasheet (SLVSH93A,
Oct 2023, rev'd March 2024):** **TI TPS25751D.** Confirmed **Active**
directly on TI's own product page (not inferred) — and it's TI's own
designated migration target: the discontinued TPS25750's product page
carries a "Compare alternates" link that points straight to it.
Unlike TPS25740B, it supports Source, Sink, or DRP roles (confirmed
source-mode operation directly from the datasheet's CC-pin behavior
description in the Technical Reference Manual, not assumed from the
compact spec table's "DRP, Sink" summary tag) at up to 100 W/20 V/5 A
through its internal `PPHV` high-voltage switch — a clean, distinct
5 A path with no HIPWR-style ambiguity like TPS25740B had. It also
integrates the VBUS power-path FET itself (Table 9-1/Device Comparison
Table, confirmed from the real datasheet), removing the external
N-FET (CSD17579Q3A) the TPS25740B design needed — a real BOM
simplification, not just a part swap.

**Package:** 38-pin QFN, 4 mm × 6 mm (device code `TPS25751D`, package
`RJK`) — read directly from the real datasheet's Table 5-1 pin table
and package section, not assumed. This is comparable fine-pitch QFN to
the 24-pin VQFN already used elsewhere in this design (§ hardware
constraints in the top-level CLAUDE.md) — not a step backward on
hand-solderability, but not an improvement either; flagging rather
than glossing over it.

**Pin configuration, worked out from the real datasheet's own tables
and rendered table images (2026-08-30), not from scrambled
copy-pasted text — Table 8-2 and Table 8-6 were re-verified by
rendering the actual PDF pages to images and reading them directly,
after the first text-extraction pass produced a column order that
didn't match the real table:**

| Pin | Tie | Why |
|---|---|---|
| `VIN_3V3` | Board 5's regulated 3.3 V rail | Core/IO supply (Table 5-1) — a fixed requirement, no configuration choice. |
| `PP5V` | Board 5's regulated 5 V rail | 5 V system supply for the internal 3 A path and for VCONN on the CC pins (Table 5-1). |
| `VBUS_IN` | Board 5's existing pre-regulated bulk supply — **needs the same real-schematic check §7's opening paragraphs already did for the 40-pin header, not assumed carried over from the TPS25740B design** | Real, distinct 5–20 V bulk input (Table 5-1) feeding the internal `PPHV` 5 A switch — this is not the same net as `PP5V`, and which of board 5's existing rails actually feeds it is still to be confirmed against the real schematic, not guessed. |
| `ADCIN1` | Direct to `LDO_3V3`, no resistor | Table 8-2 (verified by rendering the real table, not trusting scrambled text extraction): decoded value 7 is a direct tie, no divider needed. |
| `ADCIN2` | Direct to `GND`, no resistor | Table 8-2: decoded value 0 is a direct tie, no divider needed. Together, `ADCIN1`=7/`ADCIN2`=0 selects **SafeMode + I2C Address Index #1** (Table 8-6): PD stays disabled until the EEPROM configuration loads, and the mode "can put the device into a source-only mode" — the documented, TI-recommended choice for an EEPROM-loaded, non-battery-charger application, which is exactly Kestrel's case here. |
| `I2Cc_SDA`/`I2Cc_SCL` | Wired to an external I2C EEPROM (below), pulled up to `LDO_3V3` through resistors | Table 5-1's own guidance for these pins. This is the "I2C controller" bus — the TPS25751 is the bus master, the EEPROM is the target. |
| `I2Cc_IRQ` | Pulled up to an external voltage through a resistor | Table 5-1 explicitly warns: "Do NOT tie to GND when unused" — a real, checked pin note, not a guess. |
| `I2Ct_SDA`/`I2Ct_SCL`/`I2Ct_IRQ` | Grounded | Table 5-1: "may be grounded if unused" — no external host/embedded controller in this design. |
| `GPIO4`/`USB_P`, `GPIO5`/`USB_N` | Wired to J61's existing `D+`/`D-` pair | Table 5-1 confirms these are dual-purpose pins — the same BC1.2 D+/D- signals board 5 already routes to the gadget-port connector. |
| `CC1`/`CC2` | Wired to the IO Board's USB-C cable pair, each with the datasheet's recommended `C(CCy)` filter capacitor to GND | As before — real Type-C CC signaling, now handled entirely inside the TPS25751. |

**The one real added step versus TPS25740B — an external EEPROM,
not a live microcontroller.** TPS25751's actual PD profile (voltage
set, current, power role) is **not** pin-configured. It's authored
once, offline, using TI's web-based Application Customization Tool,
and that configuration bundle is programmed into an **external I2C
EEPROM** — a real, checked datasheet requirement: at least 36
kilobytes, at the fixed 7-bit target address `0x50`, on the `I2Cc`
bus. Once programmed, the TPS25751 loads it at every boot and runs
standalone from then on — no live microcontroller or firmware
execution at runtime, preserving the same "no MCU" property the
TPS25740B design offered. The complexity moves from "two resistor
ties" to "one EEPROM chip, programmed once during bring-up/production"
— a real, disclosed trade-off, not a wash.

Real candidate EEPROM part (checked, not guessed): **Microchip
24LC512** — 512 Kbit / 64 KB, comfortably over the 36 KB minimum,
SOIC-8 and hand-solderable, defaulting to I2C address `0x50` when its
three address pins (`A0`/`A1`/`A2`) are grounded — matching the
TPS25751's fixed expected EEPROM address exactly (confirmed via
Microchip's own datasheet). Exact SKU/qualification is a remaining
sourcing detail, the same open status the `ISNS` resistor had in the
previous design.

**Real bypass capacitor values, from the datasheet's own Recommended
Capacitance table (§6.4, verified by rendering the real table page):**

| Net | Min | Nom | Max |
|---|---|---|---|
| `C(VIN_3V3)` | 5 µF | 10 µF | — |
| `C(LDO_3V3)` | 5 µF | 10 µF | 25 µF |
| `C(LDO_1V5)` | 4.5 µF | — | 12 µF |
| `C(VBUS)` | 1 µF | 4.7 µF | 10 µF |
| `C(PP5V)` | 120 µF minimum (USB-PD `cSrcBulkShared` requirement — datasheet: "keep at least 10 µF tied directly to PP5V") | — | — |
| `C(CCy)`, per CC pin | 200 pF | 400 pF | 480 pF |

**Schematic capture is done** (2026-08-30, `10_usb_pd_source.kicad_sch`).
SnapEDA's own download stayed blocked behind a mandatory phone-
verification gate on a new account, but Ultra Librarian carries a
second listing for the same physical chip (`PTPS25751DREFR`, an
Ultra-Librarian-built model) with a real, ready symbol and footprint —
downloaded, then checked pin-for-pin against the real datasheet's
Table 5-1 before being trusted, including the unusual detail of two
separate thermal pads (GND-tied and DRAIN-tied) matching the
datasheet's own "Thermal Pad (GND)" / "Thermal Pad (DRAIN)" note.
Added to the shared `kestrel.kicad_sym`/`kestrel.pretty` library as
`TPS25751DREFR`, confirmed by rendering it with `kicad-cli` before
using it in a schematic.

**`VBUS_IN`'s open question is resolved:** it's tied together with
`PPHV` and fed from board 5's real `+13V8_DIG` rail (confirmed present
and routable on board 5 by grep against `01_power_pol.kicad_sch`, not
assumed) — TI's own Table 9-1 names `PPHV` as the real path for
high-power PD sourcing, and `VBUS_IN`'s own pin description ("5 V to
20 V input") matches `+13V8_DIG` exactly. This is still flagged for
confirmation against TI support or the TPS25751EVM at bring-up, the
same "flag genuine ambiguity, don't silently assert it" precedent as
the old TPS25740B HIPWR discrepancy — TI's own generic reference
schematic leaves both pins undriven, so this is this design's own
judgment call, not a copied answer. `PP5V` and `VIN_3V3` are wired to
board 5's real, existing `+5V_CM5` and `+3V3_CM5` global labels.

**A real, multi-bug verification story worth recording in full in the
build log:** getting this schematic to actually be correct — not just
look correct — took three rounds of catching and fixing genuine bugs
via KiCad's own ERC and netlist-export tools, not by trusting the
generated file on sight. See the build log's 2026-08-30 (h) entry for
the complete account (a wrong symbol unit index, reference-designator
collisions with existing board 5 components, and a stub-wire-direction
bug that shorted several nets together — caught only because the real
exported netlist was checked pin-by-pin, not assumed correct from a
clean-looking source file).

**A real schematic bug found by the PCB placement pass, not by
inspection:** `VBUS_IN`/`PPHV` were tied together with a local label
(`TPS_PPHV_VBUSIN`), not the global `+13V8_DIG` label this section's
own prose already claimed — the schematic never actually made the
connection its text described. Found while assigning the PCB pads to
the real `+13V8_DIG` net forced a check of which label was actually
global. Fixed in the schematic (the source of truth) and re-verified
via ERC/netlist before touching the PCB side — see build log
2026-08-30 (i).

**PCB placement is done** for all 20 real footprints (`U10`, `U11`,
15 caps, 3 resistors), DRC-clean except one accepted class: the
downloaded footprint's own small no-net corner-copper polygons near
the VBUS/PPHV/VBUS_IN pins, the same kind of real, vendor-fixed
geometry already accepted for the CM5/USB-C/M.2 connectors elsewhere
on this board (see the new `board5-compute-carrier.kicad_dru`).
`PPHV`/`VBUS_IN`'s tie into the real `+13V8_DIG` copper plane
(`In2.Cu`) is routed and DRC-clean.

**Copper routing for everything else is not done, and hit this
project's own already-documented scripted-routing limit.** A simple
2-trace I2C bus between the two adjacent chips failed three
independent ways in a row (each fix introduced a new collision) before
being reverted to honestly unrouted rather than left broken. J56's 17
single-ended signals, J58's 2 single-ended signals plus 6 real
differential pairs (the DSI lines), and the PD circuit's remaining
external connections (bypass caps to their real, board-density-forced
locations; `USBGADGET_*` to J61; `PP5V`/`VIN_3V3` to `+5V_CM5`/
`+3V3_CM5`) were not attempted, matching the same "needs KiCad's
interactive router or a dedicated autorouter, not more scripted
attempts" conclusion this project already reached once for board 5/8's
general routing.

**Still open:** the EEPROM's exact SKU (Microchip 24LC512 is the real,
checked candidate — see the capacitance table above and the earlier
sourcing note — but not yet locked to a specific stocked part number);
all copper routing described above; `+5V_CM5`/`+3V3_CM5` on J56 (§1)
should still be treated as optional low-current reference rails only,
not the power-delivery path.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-29 | First edition. Verified 40-pin GPIO, 2x7 boot header, and D-PHY display/camera connector pinouts directly from the IO Board's real netlist; corrected an earlier in-session assumption that J10/J22 were DSI (they're HDMI); proposed SPI/UART GPIO allocation; five open items named before schematic capture begins. |
| 0.2 | 2026-08-29 | Ratified `SPI_DRDY`=GPIO25, `DISP_BL_EN`=GPIO16, `DISP_TOUCH_INT`=GPIO26 (checked against every other allocated header signal, no conflicts). Traced `CM5_HALT_REQ`/`CM5_HALTED_n` to their real source — board 8's ATtiny1626 power supervisor, crossing to board 5 via harness connector J50 — and assigned them GPIO5/GPIO6; distinguished them from the separate `RP2350_NOTIFY` signal in the same J50 bundle. Regenerated `07_cm5_io_interconnect.kicad_sch` with the two new signals; ERC re-verified clean (3 expected `pin_not_connected` warnings only, no isolated nets). Resolved the J5-vs-J16 display question directly from the IO Board's own PCB silkscreen: both are display-capable ("CAM/DISP 0"/"CAM/DISP 1"), J5 needs no jumpers, and the schematic's existing choice of J5 is confirmed correct. Three of five §5 open items closed. |
| 0.3 | 2026-08-29 | Added §6: board 5's physical mating connectors, closing item 4. Confirmed J8/J2 are ordinary male 0.1" pin headers (not Pi-specific parts) directly from the vendor schematic. Recommended a female 2×20 IDC box header for J8 with a shielded or twisted-pair 40-conductor cable (real DigiKey parts: 3M HF365/40SF, 3M 1700/40TB) instead of a plain ribbon, per §7's noise-isolation steer; a small 4-way locking header for J2 instead of a full ribbon, since only two of its signals are real; and a matching Hirose FH12-family FFC socket for J5 with a shielded FFC cable (confirmed a real product class via Hirose's own datasheet and Molex's Premo-Flex EMI-protected FFC line). Four of five §5 open items now closed. |
| 0.4 | 2026-08-29 | Per explicit owner direction, made shielded cable the standard for all three links instead of an either/or with twisted-pair: dropped 3M 1700/40TB as a co-equal option for J8, specified Belden 9534 (shielded) instead of plain twisted-pair for J2. Shrank J57 in the schematic from a 14-pin `Conn_02x07_Odd_Even` to a real 4-pin `Conn_01x04`, matching what §6 actually recommended — the schematic had been left carrying 10 unused conductors it didn't need. |
| 0.5 | 2026-08-30 | **Caught and fixed a real GPIO conflict while removing the old CM5-direct footprint from the PCB**: inspecting U7's actual 204-pad list (necessary for the PCB layout pass) turned up a GPS UART link (`GPS_TX`/`GPS_RX`/`GPS_PPS` on CM5 GPIO5/GPIO4/GPIO18) that no earlier schematic-only pass had found, because it isn't part of the RP2350 SPI/UART/I2C bundle. `GPS_TX`'s GPIO5 collided with the already-ratified `CM5_HALT_REQ` pin. Moved `CM5_HALT_REQ` to GPIO7 and added the GPS link to §1's table; ERC re-verified clean and confirmed the GPS names correctly join the existing `06_timing_gps_rtc.kicad_sch` sheet. This is the concrete case that justifies checking a real pad list instead of trusting a schematic-only survey — see `cm5-carrier-architecture-review.md` §6a. |
| 0.6 | 2026-08-30 | Added §7: found that the 40-pin header's `+5V`/`+3.3V` pins are not the IO Board's real power path — it wants 5V/5A via USB-C PD at connector J11 (confirmed from the real schematic's CC1/CC2 wiring and Raspberry Pi's own published spec), and genuine 5A delivery requires actual PD negotiation, not resistor-only signaling. Board 5's existing two-TPS54560B supply (10A combined) already has ample margin and needs no resizing; proposed TI TPS25740B as the USB-PD source controller to bridge that rail to the IO Board's USB-C port, checked against the real datasheet (PD 2.0/3.0 compliant, pin-strap configurable 15-93W, no microcontroller needed). Exact pin-strap and current-sense resistor values left for schematic capture. |
| 0.7 | 2026-08-30 | **J56 resized and placed, closing out the connector layout.** Owner weighed the option of two connectors for all 40 pins against a single sized-up connector, asked whether future features would likely need more GPIOs (checked the Rear I/O sheet for anything unaccounted for — found nothing beyond what was already removed), and chose a single 24-pin connector: the 19 real signals from §1 plus 3 GND returns bracketing the SPI cluster and 2 genuinely spare pins, over either the bare-minimum 19 or doubling the cable count for full 40-pin access. Schematic's J56 changed from a generic 40-pin symbol to a real 24-pin one (`Connector_Generic:Conn_02x12_Odd_Even`, matching JST PHD `S24B-PHDSS_2x12`); ERC re-verified clean. Placed on the PCB with real net assignments matching the schematic exactly; first placement attempt collided with J25 (DATA mini-DIN) because the connector's real bounding box was wider than an earlier coarse search accounted for — re-searched at full grid resolution and moved to genuinely clear space. Final DRC: zero violations from any of the three new connectors, matching the same 29 pre-existing cosmetic/drill issues this board already had. All three interconnect connectors (J56/J57/J58) are now placed and wired; copper routing is next. |
| 0.8 | 2026-08-30 | Added §6 entries for J11 and J12's own mating connectors (J61, J59), which had been built in schematic but never documented here. Merged J61 from two 4-pin `Conn_01x04` parts into one real 8-pin `Conn_01x08` (JST-PH `S8B-PH-K`) after PCB placement showed the two small connectors' combined courtyard didn't fit board 5 even though total board area was available — verified the real Conn_01x08 pin geometry directly from the library file rather than extrapolating the 4-pin formula (the two families' start offsets don't scale the way a linear guess would produce). Placed all remaining USB port footprints on the PCB; the last one (the merged J61) didn't fit anywhere on the 120×120mm outline even at a 0.2mm margin — a real, calculated capacity limit, not a search-algorithm gap. Owner's call: grow the board rather than keep fighting placement. Calculated the real minimum growth needed (tested increments rather than guessing a new size) and grew board 5 to 120.1×130.1mm, confirmed via JLCPCB's own published capability range (3×3mm to 400×500mm) to be an entirely ordinary size to fabricate. Closed a real shielding gap: J12's host-port cable (J59) had never been given a specific shielded cable in this document — assigned Belden 9534 (same real part already used for J2's link, since both carry exactly 4 conductors); J11's merged link gets Belden 9538 (8-conductor, foil-screened), sized to its real 7-conductor need. Standing rule restated and strengthened per explicit owner direction: shielded cable everywhere in this design unless genuinely impossible, not merely preferred. |
| 0.9 | 2026-08-30 | **§7's TPS25740B circuit fully specified, closing the last placeholder.** Worked the pin configuration directly from the real datasheet's own tables: `PSEL` and `PCTRL` both tie directly to GND/DVDD respectively with no resistors needed at all (Table 2's 36W tier already covers the 25W need; PCTRL high advertises the full tier); `CTL1-3` are no-connects since board 5's rail is 5V-only (Table 4). Found and resolved a real discrepancy in the datasheet itself: its prose says "HIPWR pulled high → 3A", but its own Electrical Characteristics table labels a test condition "HIPWR = DVDD (5A enabled)" — the opposite pairing. Trusted the numeric table over the prose paraphrase and tied HIPWR to DVDD, flagged for empirical confirmation at bring-up rather than assumed settled. Calculated the real `ISNS` sense-resistor target (~5.3mΩ) from the datasheet's own worst-case trip-voltage spec for a 5.5A trip point. Cited the datasheet's own reference MOSFET (CSD17579Q3A) rather than picking one arbitrarily. Deliberately deferred actual schematic capture of the IC symbol itself, since no real TPS25740B symbol exists in KiCad's library and hand-building one risks the same pin-transcription error already caught and fixed elsewhere tonight. |
| 0.12 | 2026-08-30 | **PD circuit placed on the real PCB; a real schematic bug (the unmade `+13V8_DIG` connection) found and fixed by the placement work; copper routing hits this project's own already-documented scripted-router limit.** All 20 real footprints placed and net-verified against the schematic; DRC-clean except an accepted vendor-corner-copper class matching the CM5/USB-C/M.2 precedent (new `board5-compute-carrier.kicad_dru`). `PPHV`/`VBUS_IN`'s tie into the real `+13V8_DIG` plane routed and verified. The I2C bus and everything else deliberately left unrouted after three straight failed attempts at just two traces — see build log 2026-08-30 (i) for the full account. |
| 0.11 | 2026-08-30 | **§7's TPS25751D circuit actually schematic-captured** (`10_usb_pd_source.kicad_sch`), closing the last real placeholder. Sourced a real, verified symbol+footprint from Ultra Librarian's `PTPS25751DREFR` listing (SnapEDA stayed blocked behind a phone-verification gate) and added it to the shared `kestrel.kicad_sym` library. Resolved `VBUS_IN`'s open question: tied to `PPHV`, fed from the real, confirmed `+13V8_DIG` rail. Found and fixed three real bugs via KiCad's own ERC and netlist-export tools rather than trusting the generated file on sight: a wrong symbol unit index (`_0_1` instead of `_1_1`, silently breaking ERC connectivity while still rendering fine visually), reference-designator collisions with existing board 5 parts, and a stub-wire-direction bug that shorted several nets together (caught by finding EVERY U10 pin dumped into one net named `+3V3_CM5`, traced to two colliding wire endpoints, root-caused, and fixed — then re-verified pin-by-pin against the real exported netlist, not just re-rendered). Full account in the build log's 2026-08-30 (h) entry. |
| 0.10 | 2026-08-30 | **§7's power-source part replaced: TPS25740B → TPS25751D, after discovering the former (and its whole family, including TI's own named successor TPS25750) is Not Recommended for New Designs.** Found while researching where to source a KiCad symbol for the original part — checked TI's own product page directly rather than assuming NRND status from a memory of the part family. Confirmed TPS25751 is TI's actual current, Active part for this role (it's the literal "Compare alternates" target linked from TPS25750's own discontinued product page) and that it supports Source mode (checked the Technical Reference Manual's CC-pin description, not just the compact spec table's ambiguous "DRP, Sink" tag). Downloaded and text-extracted the real 87-page datasheet and 97-page Technical Reference Manual via PyMuPDF; re-verified Table 8-2 and Table 8-6 by rendering the actual PDF pages to images after the first text-extraction pass scrambled their column order — a real, caught near-miss of exactly the kind the project's "never guess" rule exists to prevent. Worked out the boot-config pin strap (`ADCIN1`→`LDO_3V3`, `ADCIN2`→GND, both direct ties, no resistors — SafeMode + I2C Address Index #1) and identified the one genuine added complexity versus TPS25740B: the PD profile itself now loads from an external I2C EEPROM (≥36KB, address 0x50) programmed once via TI's web tool, rather than from pin straps — proposed a real candidate part (Microchip 24LC512) rather than leaving it unspecified. Pulled real bypass-capacitance values from the datasheet's own table. Left the original TPS25740B design in place under a "superseded" heading rather than deleted, per this project's practice of keeping decision history visible. |
