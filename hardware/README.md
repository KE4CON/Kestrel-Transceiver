# Hardware

KiCad 9 projects for the Kestrel board set. **Nothing has been designed yet** —
this file records the plan from the architecture study so the layout is settled
before work starts.

Boards 2–8 sit on the T41-EP's 100 × 100 mm module grid, which keeps every
panel inside the cheapest fab tier and preserves the experimenter's-platform
idea: swap one board without touching the rest. Board 1 is the exception —
100 W of finals dissipating ~100 W of heat does not fit on a 100 mm square, so
the PA becomes a chassis module bolted to the heatsink.

**Sourcing note:** Bill K9HZ sells the bare **V12.8** PCBs (corrected
2026-08-19 from an unverified "V12.6" carried since this project's founding —
see `hardware/k9hz-board-order.md`'s header note for the primary source and
what actually changed) for under $5 each via the
[SoftwareControlledHamRadio](https://groups.io/g/SoftwareControlledHamRadio)
forum (you populate them). Boards marked *buy* below are candidates to purchase
rather than re-lay out; see the build strategy for the evaluation criteria.

| # | Board | Layers | Notes |
|---|---|---|---|
| 1 | PA module — 100 W | 4, 2 oz | *Evaluate buy:* K9HZ 100 W amp board (verify devices, rail, thermal fit); else RD100HHF1 push-pull on 13.8 V, heatsink-mounted |
| 2 | LPF + SWR | 4, 2 oz | *Evaluate buy:* K9HZ LPF module (verify 100 W continuous rating); topology: six filters, T94-2 / T106-2 cores, directional coupler |
| 3 | BPF preselector | 2 | **Buy:** T41 BPF board from K9HZ, driven over isolated I²C |
| 4 | RF + codec | 4 | New design: Tayloe QSD/QSE, 2× Si5351A on a 0.5 ppm TCXO, PCM1804 / PCM1794 on-board. (A purchased V12.8 RF board serves as the development mule meanwhile — its attenuators now ship as plug-in daughterboard modules rather than hand-soldered QFN, and its oscillator is an 8-output Si5351A-B-GM, both worth considering as precedent for this board's own design) |
| 5 | Compute carrier | 6 | New design: CM5 socket, eMMC, RP2350, shield can, USB-C gadget port |
| 6 | Display adapter | 2 | New design (trivial): DSI breakout + backlight boost, 7″ 1024 × 600 |
| 7 | Front panel | 2 | **Buy:** K9HZ switch + encoder boards (MCP23017) — wired to the RP2350, not the CM5 |
| 8 | Power + supervisor | 4, 2 oz | New design: 13.8 V in, 23 A PA path, LDO analog rails, soft-start, halt handshake |

## The rule that governs the partitioning

**The ADC and DAC live on the analog side of the isolation barrier.** Samples
are digitized within centimeters of the Tayloe detector, and only digital I²S
crosses to the compute board, through ADuM-class isolators. The receiver front
end never shares a ground with a 2.4 GHz quad-core SoC.

Get this backwards and the receiver hears the compute module. It is the single
biggest risk in the project and the reason the board split looks the way it does.

## Build order

1. **Boards 5 and 8**, with a signal generator standing in for the RF chain —
   proves the CM5 boots, the SPI sample link runs at rate, and the shutdown
   handshake works.
2. **Board 4**, receive-only. Signals are audible here, and the EMC problem
   becomes measurable while it is still cheap to fix.
3. **Boards 3, 7, 6** — a usable receiver. Operate it for a month.
4. **Board 2, then board 1.** Drive the PA from a bench generator into a dummy
   load first. Never build the transmitter before the T/R sequencer has been on
   a scope.

## Interface contract

The connector between board 4 and board 5 is a **written specification**, not
an implementation detail: I/Q frames over SPI, control over UART, defined power
pinout. Two things depend on it — swapping the Tayloe front end for a direct
sampling ADC + FPGA in Rev B, and swapping the CM5 for a lower-power SoC in the
QRP variant. Both become one-board changes only if this interface stays honest.
