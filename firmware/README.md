# Firmware — RP2350 real-time coprocessor

Plain C, built with the Pico SDK. **Not written yet.**

This is the half of Kestrel that cannot tolerate a garbage collector, a page
fault, or the Linux scheduler. It is deliberately small and deliberately dull:
if a feature can live on the CM5, it should.

## Responsibilities

**Core 0 — sample transport**

- Four simultaneous I²S/TDM streams via PIO: RX I/Q in, TX I/Q out, mic,
  speaker. PIO is the reason this chip was chosen; a Pi's single I²S peripheral
  cannot do it.
- DMA the streams into 2048-sample blocks and hand them to the CM5 over SPI at
  62.5 MHz.

**Core 1 — protection and timing**

- T/R sequencing. Bias comes up *after* the relay settles and drops *before* it
  releases.
- Iambic keyer, 1 ms resolution.
- SWR foldback, over-current and over-temperature trips, with a hardware latch
  behind them.
- Front panel encoder and button debounce, forwarded to the CM5 as clean
  ordered events.

## Non-negotiable

**No protection or sequencing path may depend on the CM5.** The RP2350 must
hold the radio safe on its own — during Linux boot, during a kernel panic, and
if the SPI link goes silent mid-transmission. A link timeout drops to receive.

Worst-case key-down to RF is budgeted at 38 µs. Nothing on this path may
acquire a lock held by anything on the CM5 side.

## Also

The RP2350 is alive milliseconds after power-on while Linux takes ~4 seconds.
It holds the radio in a safe receive state and paints a splash on the display
during that window.
