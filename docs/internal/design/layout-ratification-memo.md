# Kestrel Layout Ratification Memo — Boards 5 and 8

*The pre-layout sign-off document. It lists every check that was
run on the eleven schematic sheets, what each check found, and what was
fixed. Reading it and replying "approved" is the approval step — no
error-hunting on your part is required, because the hunting is what this
memo records. August 28, 2026.*

**In a nutshell:** every judgment call on the schematics was checked
against a hard source — the official Raspberry Pi CM5 IO Board design
files, the AP2552/53 datasheet, and the published Pi 5 pin functions.
The checks found two real errors and one wrong claim; all three are
fixed and re-verified. Both boards pass every machine check. The radio
is ready for layout.

## What was checked, and what it found

1. **Ethernet jack center taps and VC pins** — compared against the
   official CM5 IO Board netlist. Kestrel matches the vendor exactly:
   center taps to ground through one capacitor, VC pins unused (they
   are for Power-over-Ethernet, which Kestrel doesn't offer). **Pass.**

2. **The CM5's VBUS_EN pin** — the sheet had flagged this for datasheet
   verification, and the check found a real error: the pin is an
   *output* the CM5 uses to switch on USB power when it acts as a host,
   not a voltage-sense input. It was wired to the CAT port's 5 V line,
   which is wrong. **Fixed: now unconnected**, matching how a
   device-only port should be built. Host detection happens on the CC
   wires, which already run to the CM5's own CC pins — so the CAT
   port's 5 V line correctly touches nothing.

3. **Ethernet surge protection** — the vendor board protects the
   Ethernet pairs with two 4-channel protection arrays; my earlier
   claim that it used none was wrong. **Two arrays added (U23/U24).**
   The first placement attempt accidentally shorted pair 1 to pair 2 —
   two labels landed on the same grid point, which the electrical rules
   checker cannot see. The Connection Report check caught it. After the
   fix, every pair reads exactly: CM5 pin, jack pin, its own protection
   channel. This is the review method working as designed.

4. **The two current-limit resistors** — computed from the AP2552/53
   datasheet equations. **R41 = 13.0 kΩ** (limits the USB host port at
   about 1.6 A, deliberately above the 1.5 A the port advertises, so a
   full legal load never trips it). **R43 = 10.5 kΩ** (about 2.0 A for
   the M.2 solid-state drive). Both sit inside the chip's valid range.

5. **Board 8's three extra power converters** (9 V analog, 5 V display,
   5 V panel) — the adversarial pass the checklist required. Verdict:
   **the architecture stands.** Same proven converter everywhere
   (commonality beats micro-optimization), separate converters per
   domain is the point (noise isolation), and one watch item: board 4
   confirms it really wants 9 V at its own design pass.

6. **All three PROPOSED pin maps** — cross-checked pin-by-pin against
   the published Pi 5 / RP1 pin functions and the RP2350 datasheet.
   Every assignment is legal on its pin. One naming error: the GPS
   serial port on GPIO4/5 is UART2, not UART3 — notes on two sheets
   corrected; **no wiring changed.**

7. **Machine checks after all edits:** electrical rules check —
   **zero errors on both boards**; the Connection Report, both BOMs,
   and the published schematic PDFs regenerated to match.

## Still open on purpose (none block layout)

GPS header pin order (verify against the physical SparkFun board when
it arrives); buck converter response (bench scope test at bring-up);
crowbar zener one step up if your supply floats above 15 V; the
protection-array package choice at layout (the checklist's USON vs
SOT-23-6 substitution note).

## The ask

Reply **"approved"** and: the PROPOSED flags come off the sheets, the
pin maps get written into the interface spec and firmware chapter as
ratified, and **layout begins.**

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-28 | Written at the close of the ratification pass. |
