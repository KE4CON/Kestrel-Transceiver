# Board 3 Assembly: The Band-Pass Filter Board

*Step-by-step assembly of the T41 V12 band-pass filter board — Kestrel's
board 3, and the reference radio's preselector — adapted from and
crediting Bill Schmidt K9HZ's own T41 BPF Assembly Manual V1.10
(2025-02-16), with Kestrel's bench, test equipment, and integration
notes added. First document in the per-board assembly series. August
2026.*

## In a nutshell

You will populate a bare printed circuit board (PCB) purchased from
Bill K9HZ with about 32 small radio-frequency switch and inverter
chips, a handful of support parts, 45 filter capacitors (some stacked
two-high to hit exact values), and roughly 40 hand-wound toroid
inductors — **in a specific order, with a mandatory stop-and-test in
the middle** before the filter parts go on. Done right, you get nine
selectable band-pass filters plus a bypass path, each switchable over a
two-wire control bus, with better than 50 dB of harmonic rejection.
Expect several relaxed bench sessions: the winding alone is an
evening or two, and it is honest, pleasant radio work.

**Credit and authority:** this document is derived from K9HZ's manual
and the T41 repository's companion files, and they remain the
authoritative upstream — keep them open beside this document:
`T41_V012_Files/T41_V012_Assembly_Manuals/T41_BPF_Assembly_Manual_V1.10_021625.pdf`,
the Building Table and inductor/capacitor spreadsheets beside it, the
schematic PDF, and the bill of materials (BOM). Where this document and
the manual disagree, check the spreadsheets — and see the two
transcription flags in the winding tables below.

## What you are building, in one paragraph

The board carries ten filter sections — 160 m, 80 m, 60 m, 40 m, 30 m,
20 m, 17/15 m, 12/10 m, 6 m, and a straight-through bypass — each a
five-section Chebyshev band-pass design (a filter shape chosen for
steep skirts at the cost of small passband ripple), 50 Ω in and out.
Selection is electronic: an MCP23017 input/output expander chip listens
on a two-wire I²C (Inter-Integrated Circuit) bus and drives
MASWSS0179 single-pole-double-throw RF switch chips that route the
signal through exactly one filter at a time; small SN74LVC1G04 inverter
chips give each switch pair its opposite-polarity control. One control
pin (J4 pin 1) flips the whole board between the receive path and the
transmit path. Power is 12 V DC at a trivial ~12 mA, regulated to
3.3 V on board. **You do not have to build every band** — populate only
the filter sections you intend to use; the switching works regardless.

## Tools and materials

| Item | Notes |
|---|---|
| Bare BPF board (V12.6) | From Bill K9HZ — on the Kestrel order |
| All BOM parts | Print the BOM and check every line off before starting — inventory first is the manual's own rule |
| Toroid cores + magnet wire | Per the winding tables below; the KitsAndParts-style kits use low-melt enamel wire that tins straight through with a hot iron blob |
| Fine-tip soldering iron, thin solder, flux, solder wick | The whole board is iron-buildable; solder paste + hot air is how Jack built his and is genuinely convenient for the small switch chips — allowed, never required |
| Magnifier or microscope | The switch chips' pin-1 marking is genuinely hard to see; you will also inspect for bridges |
| Digital multimeter (DVM) | Continuity checks are built into the procedure |
| NanoVNA (recommended — see note) or spectrum analyzer with tracking source | For the mid-build filter sweep test |
| Isopropyl alcohol, dish detergent, toothbrush, hair dryer | The cleaning step |
| Optional: double-sided carpet tape, hot glue, crochet hook, fine sandpaper | Toroid handling tricks from the manual, all worth having |

> **NOTE on the VNA:** the manual's verification procedure sweeps each
> filter with a NanoVNA (vector network analyzer — an instrument that
> measures how much signal a circuit passes and reflects across
> frequency). A hobbyist-class NanoVNA is the T41 community's own
> standard tool for exactly this step — and the owner's bench already
> has one (confirmed 2026-08-26). For other builders following this
> document: ~$60–90, shack-standard equipment, not the laboratory-VNA
> class the project's buildability rule bars.

## The build order, and why it is not negotiable

The manual's construction sequence exists because of a documented
mistake: Jack (W8TEE) populated the small bypass capacitors *before*
the RF switch chips, and the capacitors — sitting close beside the
switch pads — slid out of position while the switch pads were being
heated. **Chips first, then support parts, then a control test, then
filter capacitors, then toroids.** Each step below says what to do and
what you should see before moving on.

### Step 1 — RF switches and inverters (board top)

Place all 21 MASWSS0179 switch chips (U1, U3, U4, U6, U7, U9, U10,
U12, U13, U15, U16, U18, U19, U21, U24, U25, U27, U28, U30, U31, U36)
and all 11 SN74LVC1G04 inverters (U2, U5, U8, U11, U14, U17, U20, U23,
U26, U29, U37) on the top side.

**The pin-1 problem, and the manual's trick:** the switch chips'
orientation dot is nearly invisible. If you can read the part number
printed on the chip normally, **pin 1 is at the lower-left as you read
it**. After placing each chip, verify orientation with a DVM
continuity check from the chip's pin 2 to ground (any SMA connector
ground post or a mounting hole) — pin 2 should show continuity to
ground when the chip is oriented correctly.

*What you should see when done:* 32 small chips, no bridges under
magnification, every switch passing the pin-2-to-ground check.

### Step 2 — Diodes, resistors, and the address jumper (top)

Place diodes D1–D4 and resistors R1–R3. **Diode polarity:** the white
band is hard to see — with the board oriented so its two mounting
holes are at the bottom, the band faces **left**.

Now set the I²C address: the expander answers at an address set by
three solder-jumper pads. For the radio's **primary receiver BPF**,
bridge **JP4 (address line A2) only**, leaving the others open — that
puts the chip at hex address **0x24**, which is what the T41 firmware
(and Kestrel's port of it) expects. The repository's
`T41_V12.6_I2C_Assignments.xlsx` is the master address list — consult
it before bridging anything else (a second-receiver BPF would get a
different address).

### Step 3 — Decoupling capacitors (top)

Place the 0.1 µF decoupling capacitors — three per RF switch — plus
C41 near the solder jumpers. **Do not place any filter capacitors
yet**: the mid-build test comes first, and you want the RF paths
empty for it.

### Step 4 — Bottom-side parts

Flip the board. Place the bottom parts, orienting connector **J3 so
its wires enter from the top**; test point TP15 can go on either side.
The 12 V power connector mounts on the back side.

### Step 5 — SMA connectors (top)

Kestrel and the AI6YM reference radio are both V12-generation: populate
**J1 and J2**, and **solder the jumpers JP10 and JP11 closed**. (The
J5/J6 alternate positions are for V11 radios only — leave them empty.)

### Step 6 — STOP AND TEST: the control bus

Do not pass this point without testing. This checks the I²C link and
every RF switch before the filter parts bury them.

1. Load the community's BPF test sketch onto the reference radio's
   Teensy: `T41_V012_Files/T41_V012_Software/T41_V12_Software_For_Board_Testing/V12_BPF_Board_Test/BPFTest/BPFTest.ino`
   (in the T41 repository on GitHub — fetch it if your local clone
   lacks the software folder).
2. Cable the main board's BANDS connector to the BPF's J4, open the
   serial monitor, power the BPF board.
3. **What you should see:** a menu reporting `Current state: BPF Band:
   BYPASS` and offering every band as a selection. That means the I²C
   link works.
4. **If instead you see** `BPF MCP23017 not found at 0x24`: check (in
   order) the A2/JP4 jumper is actually bridged, the board is powered,
   the cable is good — and if all pass, inspect U35 for a solder
   bridge under magnification; the manual names that as the likely
   culprit.

### Step 7 — STOP AND TEST: sweep the empty RF paths

With filter capacitors and inductors still absent, each filter's
switch path can be verified end-to-end using the through-holes where
the inductors will go. Make the manual's probe: an SMA connector with
two short wires soldered on — one to center, one to a ground leg.

1. Connect your NanoVNA (or analyzer + tracking source): one port to
   **J2**, the probe wires into the through-holes of the *first*
   inductor of the band under test (L91 for 160 m).
2. Select that band from the serial menu. **What you should see:** the
   swept response snaps from nothing to a clean through-path the
   moment the band is selected — transmission (S21) around **−0.6 dB**
   and reflection (S11) around **−25 dB**.
3. **If a band reads much worse than −0.6 dB / −25 dB**, that band's
   switch or inverter chip has a soldering fault — find it now, while
   it is still easy.
4. Repeat for every band from J2; then move the cable to **J1** and
   repeat from the other side (each filter has switches at both ends).
5. Finally connect J1-to-J2 directly and select **BYPASS** — expect
   roughly **−0.8 dB** through.

### Step 8 — Filter capacitors, and the stacking technique

Now the 45 filter capacitors (for a full build). The values are exact
by design — substituting "close" values degrades the filters, which is
why some positions are **stacked pairs**: two standard-value parts
soldered one atop the other, their values adding, to hit a value no
manufacturer sells (the BOM lists these as e.g. C93a + C93b rather
than C93). Technique: solder the first capacitor to the board
normally; add small dabs of solder to its top ends; place the second
on top and reflow so it sits soldered end-to-end on the first.

**Three ways a stack goes wrong, and the check for all three** (do it
per stack, now, while access is easy): the bottom capacitor may not
actually connect to the board; the top may not connect to the bottom;
or excess solder may bridge the two ends together into a short. DVM
checks: **(a)** continuity *across* the stack's two ends — there must
be **none** (a short means too much solder — wick it and redo);
**(b)** continuity from each stack end to wherever the schematic says
that node goes (one end usually grounds — probe end-to-ground; the
other lands on an adjacent pad — probe end-to-pad). Both must show
continuity.

### Step 9 — Wind and mount the toroids

Wind them all first, then place them — printing the board layout on
paper and parking each finished toroid on its printed position keeps
them sorted. Per toroid: cut the listed wire length, pull it gently
straight between pliers, and wind the listed turns spread evenly
around the core — every pass *through* the core counts as one turn,
and there is no wrong direction. If you lose count, photograph the
core and count turns in the picture. Low-melt enamel wire tins
straight through with a generous hot solder blob; conventional enamel
gets scraped or sanded back ~½ inch first. Mount each toroid
(carpet-tape strips inside the outline hold them still, or just fish
the leads through and pull snug), solder, then **DVM-check the two
leads: a wound inductor must read as a dead short** — anything else is
a broken wire or un-stripped enamel. After all are mounted and
checked, a dab of hot glue where each toroid meets the board keeps
them from moving in transport (a heat gun releases the glue if service
is ever needed).

## The winding and capacitor tables, per band

Transcribed from the manual V1.10's construction tables — **verify
against the Building Table spreadsheet before winding**, especially the
two flagged rows. Core colors are the industry paint code for the
powdered-iron mix (T37-6 yellow, T37-2 red, T37-10 black, T37-0 tan,
T37-1 blue; FT37-61 is a ferrite core, unpainted).

### 160 m

| Position | L91 | L92 | L93 | L94 | L95 |
|---|---|---|---|---|---|
| Value | 2 µH | 11 µH | 1 µH | 11 µH | 2 µH |
| Core | T37-6 yellow | FT37-61 | T37-10 black | FT37-61 | T37-6 yellow |
| Wire | 14″ | 14″ | 11″ | 14″ | 14″ |
| Turns | 26 | 15 | 20 | 15 | 26 |

| Capacitor | C92 | C93 | C94 | C95 | C96 |
|---|---|---|---|---|---|
| Value | 3.2 nF | 580 pF | 5.7 nF | 580 pF | 3.2 nF |
| Stack | 1.6 nF + 1.6 nF | 330 pF + 250 pF | 5.6 nF + 100 pF | 330 pF + 250 pF | 1.6 nF + 1.6 nF |

### 80 m

| Position | L101 | L102 | L103 | L104 | L105 |
|---|---|---|---|---|---|
| Value | 810 nH | 5.6 µH | 440 nH | 5.6 µH | 810 nH |
| Core | T37-10 black | T37-1 blue | T37-0 tan | T37-1 blue | T37-10 black |
| Wire | 11″ | 14″ | 18″ | 14″ | 11″ |
| Turns | 20 | 26 | 34 | 26 | 20 |

Capacitors (no stacks): C102 1.8 nF · C103 300 pF · C104 3.0 nF ·
C105 300 pF · C106 1.8 nF.

### 60 m

| Position | L191 | L192 | L193 | L194 | L195 |
|---|---|---|---|---|---|
| Value | 840 nH | 5.2 µH | 400 nH | 5.2 µH | 840 nH |
| Core | T37-10 black | T37-1 blue | T37-2 red | T37-1 blue | T37-10 black |
| Wire | 10″ | 13″ | 6″ | 13″ | 10″ |
| Turns | 17 | 26 | 9 | 26 | 17 |

Capacitors: C192 1.2 nF · C193 195 pF (75 + 120 stacked) · C194 2.5 nF
(2.4 nF + 100 pF stacked) · C195 195 pF (75 + 120 stacked) · C196
1.2 nF. (The manual's table has a designator typo in this band's stack
rows — values are as given here; sanity-check against the BOM.)

### 40 m

| Position | L201 | L202 | L203 | L204 | L205 |
|---|---|---|---|---|---|
| Value | 560 nH | 3.9 µH | 330 nH | 3.9 µH | 560 nH |
| Core | T37-0 tan | T37-1 blue | T37-0 tan | T37-1 blue | T37-0 tan |
| Wire | 18″ | 12″ | 14″ | 12″ | 18″ |
| Turns | 32 | 22 | 23 | 22 | 32 |

Capacitors (no stacks): C202 1.2 nF · C203 180 pF · C204 2.0 nF ·
C205 180 pF · C206 1.2 nF.

### 30 m

| Position | L291 | L292 | L293 | L294 | L295 |
|---|---|---|---|---|---|
| Value | 245 nH | 3.6 µH | 132 nH | 3.6 µH | 245 nH |
| Core | T37-0 tan | T37-10 black | T37-0 tan | T37-10 black | T37-0 tan |
| Wire | 12″ | 20″ | 9″ | 20″ | 12″ |
| Turns | 19 | 38 ⚠ | 13 | 28 ⚠ | 19 |

> **⚠ TRANSCRIPTION FLAG:** the manual prints **38 turns for L292 but
> 28 for L294** — yet they are the same 3.6 µH value on the same core
> in a symmetric filter. One of the two is almost certainly a typo.
> **Check the Building Table spreadsheet before winding this band**,
> and wind both to whichever count the spreadsheet confirms.

Capacitors: C292 1.0 nF · C293 68 pF · C294 1.9 nF (1.8 nF + 100 pF
stacked) · C295 68 pF · C296 1.0 nF.

### 20 m

| Position | L301 | L302 | L303 | L304 | L305 |
|---|---|---|---|---|---|
| Value | 220 nH | 2.2 µH | 120 nH | 2.2 µH | 220 nH |
| Core | T37-0 tan | T37-6 yellow | T37-0 tan | T37-6 yellow | T37-0 tan |
| Wire | 11″ | 14″ | 9″ | 14″ | 11″ |
| Turns | 17 | 25 | 12 | 25 | 17 |

Capacitors (no stacks): C302 750 pF · C303 75 pF · C304 1.3 nF ·
C305 75 pF · C306 750 pF.

### 17/15 m

| Position | L401 | L402 | L403 | L404 | L405 |
|---|---|---|---|---|---|
| Value | 150 nH | 1.2 µH | 82 nH | 1.2 µH | 150 nH |
| Core | T37-0 tan | T37-10 black | T37-0 tan | T37-10 black | T37-0 tan |
| Wire | 9″ | 12″ | 7″ | 12″ | 9″ |
| Turns | 14 | 21 | 10 | 21 | 14 |

Capacitors (no stacks): C402 390 pF · C403 51 pF · C404 680 pF ·
C405 51 pF · C406 390 pF.

### 12/10 m

| Position | L501 | L502 | L503 | L504 | L505 |
|---|---|---|---|---|---|
| Value | 120 nH | 820 nH | 82 nH | 820 nH | 120 nH |
| Core | T37-0 tan | T37-10 black | T37-0 tan | T37-10 black | T37-0 tan |
| Wire | 9″ | 10″ | 7″ | 10″ | 9″ |
| Turns | 12 | 17 | 10 | 17 | 12 |

Capacitors (no stacks): C502 300 pF · C503 43 pF · C504 510 pF ·
C505 43 pF · C506 300 pF.

### 6 m

| Position | L601 | L602 | L603 | L604 | L605 |
|---|---|---|---|---|---|
| Value | 39 nH | 720 nH | 24 nH ⚠ | 720 nH | 39 nH |
| Core | air, wound on a 1/8″ drill bit | T37-10 black | air, 1/8″ drill | T37-10 black | air, 1/8″ drill |
| Wire | 5″ | 11″ | 4″ | 11″ | 5″ |
| Turns | 5 | 16 | 7 ⚠ | 16 | 5 |

> **⚠ TRANSCRIPTION FLAG:** as printed, L603 is a *smaller* inductance
> (24 nH) than L601/L605 (39 nH) yet with *more* turns (7 vs. 5) on
> the same 1/8″ air form — possible but worth doubting. Check the
> Building Table spreadsheet before winding.

Capacitors: C602 240 pF · C603 13 pF · C604 380 pF (180 + 200 stacked)
· C605 13 pF · C606 240 pF.

## Step 10 — Inspect, clean, and re-sweep

Inspect the whole board under magnification against the BOM — every
intended part present, no bridges. Clean with isopropyl alcohol, then
dish detergent and a toothbrush (flux hides failures and attracts
dust), and dry thoroughly with a hair dryer on **low** heat. Then
repeat the Step-7 sweep on each *completed* filter, J1 to J2 this time
through the real filter: you should now see each band's actual
passband shape — steep-skirted, centered on its band — instead of a
flat through-path. Keep a screenshot or photo of each band's sweep;
that record is this board's birth certificate, and the Kestrel
project's audit ledger will want it at integration time.

## Kestrel integration notes (for later — nothing to do now)

- The board joins the Kestrel radio as **board 3**, controlled over the
  **isolated** I²C that crosses the interface barrier — same bus
  protocol, same 0x24 address, different galvanic domain. Nothing
  about the assembly changes.
- The transmit/receive select line (J4 pin 1, high = transmit path)
  will be driven from the sequencer side at integration — it is a
  timing-relevant line and will be treated as such.
- A second BPF board for the provisioned second receiver would repeat
  this entire document with a **different address jumper** — consult
  the I²C assignments spreadsheet before bridging.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `BPF MCP23017 not found at 0x24` | A2/JP4 jumper not bridged; board unpowered; bad cable; solder bridge on U35 — check in that order |
| One band never appears in the sweep | That band's switch or inverter chip is bridged, misoriented, or unsoldered — re-check its pin-1 orientation with the pin-2-to-ground continuity trick |
| S21 well below −0.6 dB on the empty-path test | Soldering fault on that path's switch chips — reflow and re-sweep before proceeding |
| Bypass path worse than about −0.8 dB | Same as above, on the bypass switch pair |
| A stacked capacitor position reads as a short | Excess solder bridging the stack's ends — wick and restack |
| A mounted toroid doesn't read as a dead short | Enamel not stripped/tinned at a lead, or a nicked/broken wire — rework the leads or rewind |
| Completed filter's passband is offset or misshapen | A wrong capacitor value (check the exact-value/stacked positions first) or a wrong turn count — this is why the tables get verified against the spreadsheet before winding |

## Sources and revision history

**Primary:** K9HZ, *T41 BPF Assembly Manual* V1.10 (2025-02-16) — the
authoritative upstream, including its photographs, which this text
deliberately does not replace: keep it open. **Companions:** the BPF
Building Table, inductor and capacitor spreadsheets, BOM, and schematic
PDF in `T41_V012_Files`; the `BPFTest.ino` sketch in the T41
repository's board-testing software; the Kestrel Board Book (Chapter 3)
for what this board does and why; The Kestrel Strategy for the
integration contracts.

| Rev | Date | Change |
|---|---|---|
| 1.0 | 2026-08-26 | First edition, derived from K9HZ's manual V1.10 with Kestrel bench adaptations: the NanoVNA addition to the bench list, per-step "what you should see" checks, the two transcription flags (30 m L292/L294 turn-count asymmetry; 6 m L603 value/turns oddity) referred to the Building Table, the stacked-capacitor verification written as an explicit per-stack procedure, and the Kestrel integration notes. |
