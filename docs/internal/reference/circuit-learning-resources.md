# Kestrel Circuit Learning Guide — Simulators and Resources for Understanding the Design

*A hands-on guide to the free tools and resources for seeing Kestrel's
circuits work — written for the owner-builder, not for an electrical
engineer. Every resource here is free (or already owned), and every one
is explained click by click. August 2026.*

## In a nutshell

Three browser/desktop tools will teach you the most, in this order:
**Falstad CircuitJS** (a website — watch animated electricity flow
through the same circuit blocks Kestrel uses), **TI WEBENCH** (a website
that designs and simulates Kestrel's actual buck converter chip), and
**LTspice** (a free program for the analog boards still to come). Along
the way, the project's own documents — the blue notes on the
schematics, the Connection Report, and the Board Book — tell you what
each circuit is *for*. Start with Falstad; one evening there will make
the Kestrel sheets feel familiar instead of foreign.

**What no tool can do:** simulate boards 5 and 8 as complete boards.
The big digital chips (the Compute Module, the RP2350B microcontroller, USB, Ethernet)
have no simulation models — that is true for professionals too. Digital
boards are verified the way this project already does it: copying
proven reference circuits, machine checks, the Connection Report, and
careful staged power-up on the bench. The simulators below are for the
*analog corners* — and above all for building your own understanding.

---

## 1. Falstad CircuitJS — watch electricity move (start here)

**What it is:** a free circuit simulator that runs in your web browser.
No download, no account, nothing to install. Its claim to fame is
*animation*: current flows as moving yellow dots, voltage shows as
color (green positive, red negative), and you can drag sliders while
the circuit runs. It is the single best tool ever made for building
circuit intuition.

**What it is for in Kestrel terms:** every important building block in
boards 5 and 8 exists as a ready-made example you can watch — buck
converters (the six TPS54560B rails), MOSFET switches (the soft-start
and the ideal-diode FET), zener diodes and SCRs (the crowbar), and
voltage dividers (the battery sense). You are not testing Kestrel's
exact parts here; you are learning what each *kind* of circuit does, so
the real sheets make sense.

### 1.1 Opening it

1. In your browser, go to **falstad.com/circuit**
2. Click the link that says **"Full Screen version"** (or the large
   circuit image). A page opens showing a simple example circuit
   already running — moving yellow dots and all. That page is the whole
   program.
3. If the animation seems frozen, look at the right-hand side for the
   **RUN / Stopped** checkbox and the **Simulation Speed** slider —
   make sure RUN is checked and the slider is near the middle.

### 1.2 The five things to know about the screen

- **Yellow moving dots** = conventional current flow. Faster dots =
  more current.
- **Wire color** = voltage. Green is positive, gray is zero (ground),
  red is negative. Brighter = higher.
- **Hover the mouse over any part** and a readout appears in the lower
  right: its value, the voltage across it, the current through it.
- **Right-click any part → Edit** to change its value. Many examples
  also show **sliders** on the right side — drag them while the
  circuit runs.
- The **Circuits menu** (top of the screen) holds dozens of ready-made
  examples sorted by category. That menu is where all the learning
  lives.

### 1.3 Guided tour — four examples that ARE Kestrel circuits

Work these in order; each maps directly to sheets you have printed.

**A. Voltage divider → Kestrel's battery sense (sheet B8-04).**
1. Open **Circuits → Basics → Voltage Divider**.
2. Watch the dots: current flows through two resistors in series; the
   midpoint sits at a fraction of the input voltage.
3. Right-click each resistor → **Edit**, and set them to Kestrel's real
   values: **100 kΩ** on top, **17.8 kΩ** on the bottom. Set the source
   to 14 volts (right-click it → Edit).
4. Hover over the midpoint wire: about **2.1 volts** — exactly what the
   supervisor's analog-to-digital converter (ADC) pin sees when your
   battery reads 14 V. Change the source to 16 V and watch the midpoint
   go to ~2.42 V. That *is* sheet B8-04's divider, live.

**B. Zener diode → the crowbar's trip reference (sheet B8-01).**
1. Open **Circuits → Diodes → Zener** (the basic zener example).
2. Slowly raise the source voltage (slider or Edit). Below the zener
   voltage almost nothing flows; at the zener voltage the diode
   "breaks over" and conducts hard, clamping the voltage.
3. That sudden conduction is exactly what fires Kestrel's crowbar: the
   BZX85C15 zener stays silent until the supply climbs past ~15 V,
   then conducts into the SCR's gate.

**C. SCR → the crowbar's hammer (sheet B8-01).**
1. In the **Circuits** menu, find the **SCR** example (look in the
   thyristor / "Misc Devices" group — category names shift slightly
   between versions; the example is simply called SCR).
2. Watch what makes an SCR special: a small gate pulse turns it on,
   and then **it stays on** even after the gate signal goes away — it
   only stops when the main current is removed.
3. That latching is the crowbar's whole trick: one over-voltage blip
   fires it, it slams the rail to ground *and stays there*, and the
   fuse blows. The radio turns off instead of cooking.

**D. Buck converter → six of Kestrel's power rails.**
1. In the **Circuits** menu, find the **Buck Converter** example (in
   the power / switching group).
2. Let it run and study the three personalities: the **switch node**
   slams between the input voltage and zero thousands of times a
   second; the **inductor** current ramps up and down like a saw; the
   **output** is smooth, steady, and lower than the input.
3. Slow the simulation speed slider way down to watch a single
   switching cycle. Then hover the inductor and watch its current.
4. This is precisely what all six TPS54560B rails in Kestrel do at
   840 kHz — chop 13.8 V, average it through an inductor, and serve
   smooth 5 V or 3.3 V or 9 V. The extra parts on Kestrel's sheets
   (the feedback divider, the compensation parts on the COMP pin, the
   catch diode) are the steering and stability around this core.

### 1.4 Building your own first circuit (ten minutes)

1. **File → New Blank Circuit.**
2. Right-click empty space → **Draw → Add Voltage Source (2-terminal)**
   and drag to place it.
3. Right-click empty space → **Draw → Passive Components → Add
   Resistor**, drag from the source's top terminal outward.
4. Add a second resistor in series, then right-click → **Draw → Add
   Wire** to close the loop back to the source's bottom terminal.
5. Right-click the bottom node → **Draw → Add Ground.**
6. It runs the instant the loop is complete. Congratulations — you
   built the battery divider from scratch. Edit the values to match
   B8-04 and check the midpoint.

**Troubleshooting Falstad:** if you see "singular matrix" in red, some
part isn't connected — look for a gap and re-drag a wire between the
exact endpoints. If everything freezes, press the **Reset** button on
the right. Nothing you do here can break anything; the worst case is
File → New and start again.

---

## 2. TI WEBENCH — simulate Kestrel's actual buck chip

**What it is:** Texas Instruments' free, in-browser power-supply design
tool. Unlike Falstad's generic parts, WEBENCH knows the **real
TPS54560B** — the exact chip used six times across boards 5 and 8 — and
will design and simulate a supply with it.

**What it is for:** cross-checking. You give it Kestrel's requirements;
it produces its own component values; you compare them against the
Kestrel sheets. Where they agree (they largely will — our values came
from TI's own datasheet method), you have independent confirmation.

### 2.1 Step by step

1. Go to **ti.com** and type **TPS54560B** in the search box; open the
   product page.
2. On the product page find the **"Design & development"** section with
   the **WEBENCH Power Designer** panel (a small form with input
   voltage / output voltage boxes).
3. Enter Kestrel rail A's numbers: **Vin min 11**, **Vin max 15**,
   **Vout 5**, **Iout 5** (amps). Click **Open Design**.
4. A free **myTI account** is required at some point (email + password,
   no cost) — create it when prompted.
5. The designer opens with a complete schematic: input capacitors, the
   chip, catch diode, inductor, output capacitors, feedback divider.
   **Compare it to your printed sheet B5-01, rail A** — same circuit
   shape, similar values.
6. Explore the tabs: **Charts** shows efficiency versus load;
   **Op Vals** lists every calculated number (ripple, losses, junction
   temperature). Click **Sim** (electrical simulation) and run the
   **start-up** or **load-transient** simulation to watch the real
   chip's modeled behavior settle to 5 V.
7. Note: WEBENCH picks its own switching frequency by default —
   Kestrel deliberately runs 840 kHz for radio-interference planning
   (the E3 clock plan), which you can set under the design's frequency
   control if you want an exact match.

---

## 3. LTspice — the workhorse for the analog boards to come

**What it is:** a free, professional-grade SPICE simulator for Windows
and Mac from Analog Devices (**analog.com/ltspice** → Download). SPICE
("Simulation Program with Integrated Circuit Emphasis") is the industry
family of circuit-math engines; LTspice is its most-loved free member,
and the amateur-radio community's standard.

**What it is for in Kestrel:** the boards still to be drawn — the
band-pass and low-pass filters (boards 2 and 3), the power amplifier's
bias arrangements (board 1), the audio/analog chain (board 4). Those
are pure analog circuits, exactly what SPICE excels at. **When those
schematics get drawn, simulation results (filter response curves
checked against the amateur bands) will be delivered as part of the
drawing pass** — the same way ERC reports and the Connection Report
came with boards 5 and 8. You don't need to learn LTspice today; it's
listed so you know it's coming and can install it when curiosity
strikes.

**A five-minute first taste, if you do install it:** File → New
Schematic; press **R** to place resistors, **C** for capacitors, **G**
for ground; wire with **F3**; place a voltage source from the component
menu (press **F2**, type "voltage"); right-click parts to set values;
then Simulate → Run and answer the prompt with an AC Analysis to see a
filter's frequency response as a graph.

---

## 4. KiCad's built-in simulator — know it exists, skip it for now

KiCad includes the ngspice engine (**Inspect → Simulator** inside the
Schematic Editor). Honesty about our project: **the Kestrel schematics
are not set up for it.** Simulation requires every part to carry a
SPICE model assignment, and the big parts (CM5, RP2350B, connectors)
have no models at all — so pressing simulate on our sheets produces
errors, not insight. For learning, Falstad does everything KiCad's
simulator could and does it more visually. Revisit this only if you
someday want to simulate a small sub-circuit in place.

---

## 5. Kestrel's own documents as learning tools

These already exist in your repo and pair with everything above:

- **The blue notes on every sheet** — each schematic page explains its
  own decisions in plain language. When a Falstad example clicks,
  reread the matching sheet's notes; they'll land differently.
- **The Connection Report**
  (`docs/published/Kestrel-Connection-Report.pdf`) — every net as one
  readable row. The "where does this go?" answer machine.
- **The Board Book**
  (`docs/published/` — Kestrel board book) — what each of the nine
  boards is *for*, how it works, and how it gets assembled, written
  before any of this was drawn.
- **The net highlighter in KiCad** — click any label, press the
  **backtick key (`)**, and the whole net lights up across all sheets.
  The interactive version of the Connection Report.
- **The vendor reference design**
  (`hardware/kicad/vendor/cm5io-rev2/CM5IO.kicad_pro`) — Raspberry
  Pi's own carrier board, openable in KiCad. When you wonder "is
  Kestrel's USB circuit sane?", open theirs beside ours.

---

## 6. People who teach this well (free, video)

- **w2aew (Alan Wolke, YouTube)** — a ham and retired Tektronix
  engineer with hundreds of short whiteboard-and-bench videos: how
  transistor circuits work, how to use a scope, RF measurement basics.
  The single best channel for exactly where you are. Search "w2aew"
  plus any topic on this page.
- **The ARRL Handbook** (the current annual edition) — the amateur
  radio reference book; the Power Supplies and Test Equipment chapters
  map directly onto boards 8 and your new bench gear.
- **EEVblog and GreatScott (YouTube)** — general electronics teardown
  and tutorial channels; good for tool skills (soldering, scopes,
  bench practice).
- **TinySA and NanoVNA videos** — search YouTube for "tinySA Ultra
  tutorial" and "NanoVNA tutorial"; you own both instruments, and an
  hour of video each turns them from mystery boxes into the two most
  used tools of the bring-up phase.

---

## 7. A suggested path (one relaxed week)

| Evening | Do | Connects to |
|---|---|---|
| 1 | Falstad: divider + zener examples (§1.3 A–B) | B8-04 sense divider, B8-01 crowbar |
| 2 | Falstad: SCR + buck examples (§1.3 C–D) | B8-01 crowbar, all six power rails |
| 3 | Build the divider yourself in Falstad (§1.4); reread sheets B8-01/B8-04 with their blue notes | Board 8 front to back |
| 4 | WEBENCH the TPS54560B (§2) and compare against printed sheet B5-01 | The most repeated circuit in the radio |
| 5 | One hour of w2aew (pick "how a MOSFET works" and "zener diode basics") | Everything above, reinforced |
| 6 | Reread the Board Book chapters 5 and 8, then the Connection Report's power nets | The whole system view |
| 7 | Your review checklist, sections 1–2 — now with working intuition | The gate to layout |

## Glossary of the acronyms used here

- **SPICE** — Simulation Program with Integrated Circuit Emphasis: the
  family of circuit-simulation engines (ngspice, LTspice, PSpice).
- **MOSFET** — Metal-Oxide-Semiconductor Field-Effect Transistor: the
  voltage-controlled switch used all through Kestrel's power circuits.
- **SCR** — Silicon-Controlled Rectifier (a thyristor): the latching
  switch in the crowbar.
- **ADC** — Analog-to-Digital Converter: turns a voltage into a number
  (the supervisor reads the battery through one).
- **ERC / DRC** — Electrical / Design Rules Check: KiCad's automated
  consistency checkers for schematics / layouts.
- **Buck converter** — a switching circuit that efficiently steps a
  higher DC voltage down to a lower one.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-28 | First edition, written at the owner's request while reviewing the boards 5/8 schematics. |
