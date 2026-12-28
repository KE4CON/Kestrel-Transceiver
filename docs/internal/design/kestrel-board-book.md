# The Kestrel Board Book

*What every board in the radio does, how it does it, and how a builder
assembles it — the engineering companion to The Kestrel Strategy,
written one board at a time so each chapter stands alone at the bench.
Grounded in the Strategy's design record, the T41 project's own
schematics and assembly manuals, and the Phoenix firmware source. First
edition. August 2026.*

## How to read this book

Kestrel is nine boards. This book gives each one a chapter with the
same four questions answered in the same order: **what it does** (its
job in the radio, in plain language), **how it works** (the signal path
and the circuits, deep enough to troubleshoot by), **how it is
assembled** (the build approach — what is hand-soldered, what is wound,
what arrives pre-built, and in what order), and **where it stands**
(decided versus still open, so nobody builds against a stale
assumption). A final chapter collects the practices that apply to every
board — soldering standards, toroid winding, testing before
integration, and the assembly order.

**This book describes; it does not yet instruct.** The step-by-step
assembly instructions — "solder R1, check this voltage, then proceed" —
are the next document, built one board at a time on top of this one,
following the precedent of the T41 community's own per-board assembly
manuals. Read this book to *understand* a board; the instructions will
exist to *build* it without needing to.

**A note on acronyms:** every acronym is spelled out in full the first
time it appears in this book, then used abbreviated afterward. The
expansions live where they first occur, not in a glossary.

**Sources.** Three, used throughout and cited per chapter: the
[Kestrel Strategy](../../published/kestrel-strategy.pdf) (the design
record this book restates board-by-board — where they disagree, the
Strategy is newer law until this book is revised); the **T41 repository**
(`C:\Dev\T41`, the T41-EP community's own files — schematics, bills of
materials, mechanical drawings, and real per-board assembly manuals
including `T41_Order_Of_Assembly_V1.00`, the BPF manual V1.10 with its
inductor-winding tables, the Main Board and Display Driver manuals, and
a dedicated cables manual); and the **Phoenix firmware source**
(`C:\Dev\Phoenix`), whose `code/src/BoardTest/` sketches are the working
precedent for testing each board alone before integration.

## The radio in one pass, so the boards have context

On **receive**: the antenna signal enters at the rear jack, passes
through board 9 (the antenna tuner, usually bypassed on receive),
board 2 (where the transmit low-pass filters and the
transmit/receive switch live), and board 3 (the band-pass preselector
that keeps out-of-band energy away from the mixer). Board 4 then does
the radio's defining act: a high-speed analog-to-digital converter
**digitizes the radio spectrum directly**, and an FPGA tunes and
decimates it down to a stream of in-phase and quadrature (I/Q) samples
— digital down-conversion (DDC). *(Corrected 2026-08-31, decision-audit
item 27; this previously described a Tayloe detector mixing against a
local oscillator into an audio-rate converter.)* The digitized samples cross the isolation
barrier to board 5, where the RP2350 microcontroller streams them to
the Compute Module 5 (CM5), which does all the mathematics — filtering,
demodulation, noise reduction — and paints the spectrum on board 6's
display while the recovered audio returns across the same path to
board 4's codec and the speaker. Board 7 is your hands on all of it;
board 8 powers all of it.

On **transmit**, the path runs in reverse: microphone (or keyer) into
board 4's codec, mathematics on the CM5, transmit I/Q into
board 4's FPGA, which **up-converts it directly to the operating
frequency** (DUC) and drives a high-speed digital-to-analog converter
— no analog exciter mixer at all *(item 27)* — then board 1 turns
roughly a watt into a hundred,
board 2 strips the harmonics and measures what's actually leaving,
board 9 matches the antenna if it needs matching, and the RP2350 — not
the CM5, never the CM5 — sequences every relay and bias line that
makes the changeover safe.

---

## Chapter 1 — Board 1: The 100-Watt Power Amplifier

*Kestrel's own design (the Strategy's board1-pa-design record, Rev 0.2)
— a chassis module, not a card in the stack.*

### In a nutshell

Board 1 turns the exciter's small signal into 100 watts using a
push-pull pair of Mitsubishi **RD70HVF1C** transistors running from the
raw 13.8 V supply, with its bias set digitally per-side by the RP2350,
its temperature and current watched continuously, and its physical form
dictated by heat: it bolts flat to the chassis heatsink rather than
standing in the board stack. It is the last board built and the last
board powered, by deliberate plan.

### What it does

- **Amplifies** the transmit signal from exciter level to 100 W
  peak-envelope-power (PEP — the power at the peaks of a voice
  waveform, the number that matters for single-sideband) across
  160 m–6 m.
- **Dissipates** roughly 100 W of heat at ~50% efficiency — which is
  why it is a heatsink-mounted module with forced air and duty-cycle
  derating on high-duty digital modes, exactly as commercial radios do.
- **Obeys the sequencer.** Its bias is enabled only after the
  transmit/receive (T/R) relay has settled and dropped before the relay
  releases — orderings owned by the RP2350's dedicated core, never by
  Linux.

### How it works

**The topology** is a two-stage lineup: a driver stage (device
selection still open — the classic small parts are end-of-life) feeding
the **push-pull final pair**. Push-pull means the two transistors take
turns amplifying opposite halves of the waveform into a shared output
transformer — the arrangement cancels even-order harmonics before the
low-pass filters ever see them and doubles the power a single device
could deliver. The output transformer is a builder-wound broadband
transmission-line type on ferrite, converting the low impedance the
transistors want to the 50 Ω the antenna system expects.

**The device choice is the chapter's quiet story.** The obvious part —
the RD100HHF1 the T41 world discusses — was verified in decline; the
**RD70HVF1C** pair was selected instead (Strategy, verified 2026-08-18):
active production, in-spec gain at 6 m (closing the "does 6 m get full
power" question at 100 W), and an Icom service-part precedent that
means the device will be purchasable for years. Counterfeits are
rampant for RF power parts, so the record restricts purchase to
RF Parts or Minikits-class vendors, with lifetime spares bought in the
same order.

**Bias is a number, not a trimmer.** Each side's gate bias comes from a
digital-to-analog converter (DAC) channel owned by the RP2350, with the
flange temperature sensed and compensated in firmware — replacing the
classic thermistor-in-the-bias-loop analog arrangement with the same
values as data. Over-current and over-temperature trips latch in the
RP2350's hardware path and do not consult the CM5.

### How it is assembled

- **Form factor:** a chassis module bolted to the heatsink with thermal
  interface material under the transistor flanges — not a 100 × 100 mm
  card. Mounting flatness and screw torque are real assembly steps
  here, not afterthoughts.
- **The transformers are wound by the builder** — per the buildability
  rule, wound components are bought cores plus published winding
  instructions, the same skill the T41's band-pass filter manual
  already teaches.
- Everything else is hand-solderable through-hole and large
  surface-mount device (SMD) parts on 2 oz copper.
- **Bring-up is bench-first, always:** the PA is driven from a signal
  generator into a dummy load — bias set, current confirmed, two-tone
  checked — before it ever meets the exciter. It is the final board in
  the assembly order, after the receiver has been operating for a
  month.

### Where it stands

Design record Rev 0.2; device pair selected and sourced; driver-stage
selection, transformer details, and exact bias/protection values open
until the board 1 detail pass. Kestrel-only — the reference T41 radio
keeps its own 20 W path.

## Chapter 2 — Board 2: Low-Pass Filters, Power Measurement, and the T/R Switch

*The K9HZ LPF module (three boards: filter, control, and T/R carrier)
is the starting candidate; Kestrel adds full break-in keying.*

### In a nutshell

Board 2 is the transmitter's exit checkpoint: six relay-selected
low-pass filters (LPFs) strip transmit harmonics per band, a
directional coupler measures forward and reflected power for both the
operator's meter and the protection trip, and the transmit/receive
switch lives here — upgraded in Kestrel from relays alone to a
PIN-diode network fast enough for full break-in Morse keying.

### What it does

- **Filters the transmitter.** Every transmitter makes harmonics; the
  law and the neighbors both bound them. Six switched filter sections
  cover 160 m–6 m, each passing its band and attenuating the
  harmonics above it.
- **Measures what's really leaving.** A directional coupler samples
  forward and reflected power; from their ratio comes the
  standing-wave ratio (SWR — the measure of how well the antenna
  accepts power), feeding the display, the automatic level control,
  and the RP2350's protection trip.
- **Switches transmit and receive.** The antenna must connect to
  exactly one of: the PA's output or the receiver's input. Getting
  that changeover wrong at 100 W destroys the receiver's front end;
  getting it slow ruins full break-in keying.

### How it works

**The filters** are classic LC low-pass sections: series inductors
wound on iron-powder toroids (T94-2 and T106-2 cores — sizes chosen for
100 W of circulating current), shunt capacitors rated 500 V in C0G
dielectric (the capacitor class that doesn't change value with voltage
or temperature), and relays whose contacts genuinely carry the 2 A of
radio-frequency (RF) current a 100 W signal represents. One filter is
in-circuit at a time, selected by band data.

**The measurement bridge** follows the T41 heritage design: the
coupler's two sampled voltages are rectified and read by a small
analog-to-digital converter (the AD7991 in the T41 lineage — Phoenix's
SWR calibration code already speaks to it), giving the RP2350 numbers
fast enough to trip on a fault mid-syllable.

**The T/R switch is Kestrel's upgrade.** The K9HZ carrier switches with
relays — milliseconds, fine for voice, too slow for full break-in
keying (QSK — hearing the band *between* your own Morse elements). The
Strategy commits a **PIN-diode network** for the receive-path
switching: PIN diodes are RF switches with no moving parts that switch
in microseconds, biased on to conduct and reverse-biased hard to
isolate during transmit. Relays remain for band and antenna selection,
where speed doesn't matter. The **receive antenna in/out loop** — two
rear-panel BNC jacks and a bypass relay that let a receive-only
antenna, external preamplifier, or filter be inserted into the receive
path — also lives in this board's territory, an idea borrowed from the
IC-7300MK2 benchmark.

### How it is assembled

- **Toroid winding is the main labor**: the filter inductors are
  builder-wound to published turn counts, the same documented skill as
  the T41's band-pass boards (which ship with winding tables in the
  repository this book cites).
- The K9HZ module arrives as **three bare boards** (filter, control,
  T/R carrier) purchased from Bill and hand-populated from their
  compiled bills of materials (BOMs) — through-hole relays, toroids,
  and hand-solderable SMD.
- The PIN-diode network and its reverse-bias supply are Kestrel
  additions, designed at the board 2 detail pass and built on or
  beside the carrier.
- **Bring-up:** filters are individually swept with the tinySA-class
  analyzer and the tracking source before power ever flows — each
  section's cutoff visible on screen, wound inductors adjusted by
  spreading or compressing turns.

### Where it stands

K9HZ module confirmed as the candidate carrier (verify its 100 W
continuous rating with Bill — on the order list); PIN stack, bias
voltage, and receive-loop insertion point wait for the board 2 detail
pass.

## Chapter 3 — Board 3: The Band-Pass Preselector

*The closest thing in the project to a pure T41 adoption — bought,
built, and used as-is.*

### In a nutshell

Board 3 is a bank of relay-selected band-pass filters between the
antenna path and the converter. **Its reason changed with decision-audit
item 27, and is now stronger, not weaker.** Under the old Tayloe front
end it existed because a mixer responds to strong signals far from the
tuned frequency. Under **direct sampling** it does two jobs no software
can do afterward: it keeps broadcast giants from consuming the ADC's
finite full scale (every dB of out-of-band energy is dynamic range the
wanted signal does not get), and it stops energy above Nyquist from
**aliasing** down on top of the band in use — an irreversible
corruption. The board itself is unchanged: it is still the T41's board,
adopted outright, and the analysis still found nothing to fix.

### What it does

On receive, only signals near the band you're tuned to should reach the
detector. The preselector passes the selected amateur band and
attenuates everything else, protecting the receiver's dynamic range
from strong out-of-band signals (a nearby broadcast transmitter, your
neighbor's contest station on another band) that would otherwise
generate false responses. It is receive-side and small-signal only — no
transmit power crosses it.

### How it works

One band-pass LC filter per band group, each a wound-toroid-and-
capacitor section, selected by relays. Control arrives over an
Inter-Integrated Circuit (I²C) bus driving MCP23017 I/O-expander chips
that operate the relays — in Kestrel, that I²C comes across the
isolation barrier from the CM5's control channel, so band switching is
a configuration act, never a timing-critical one. The filters' shapes
were designed and documented by the T41 project; the book the T41
community learns from derives them.

### How it is assembled

This is the board with the most complete assembly heritage in the whole
radio: the T41 repository carries a current **BPF Assembly Manual
(V1.10)** with companion **inductor-winding and capacitor-selection
tables** — turns counts, core types, and measured target values per
filter. Kestrel builders follow it nearly verbatim: buy the bare board
from Bill, wind the toroids to the table, populate the relays and
capacitors, and verify each filter's passband with the tinySA before
installation. The only Kestrel deviation is at the control connector,
where the isolated I²C arrives.

### Where it stands

Adopted as-is; on the board order. The only open item is shared with
board 2: exactly where the receive in/out loop and any receive
protection sit relative to it, settled at the receive-path detail pass.

## Chapter 4 — Board 4: The RF Front End and Conversion

> **NOTE:** **Rewritten 2026-09-20** for decision-audit item 27 (2026-08-31),
> which replaced the Tayloe detector and its converters with direct sampling and
> direct up-conversion. The parts named here are the current plan; several are
> still class-level choices that finalize at the board 4 detail pass, and those
> are marked. The old Tayloe description is gone from this chapter — the
> reasoning that replaced it lives in `decision-audit.md` item 27 and
> `rev-b-front-end-review.md`.

*The board that decides how the radio sounds — direct sampling in, direct
up-conversion out, the clock system, the audio codec, and the isolation
barrier, all on the analog side of the wall.*

### In a nutshell

Board 4 is where radio becomes numbers and numbers become radio. A fast
analog-to-digital converter (ADC) **digitizes the whole high-frequency
spectrum directly**, and a field-programmable gate array (FPGA) tunes and
decimates it into the I/Q stream the computer listens to. Transmit runs the
same road backward: the FPGA builds the signal numerically at the operating
frequency and hands it to a fast digital-to-analog converter (DAC). **There is
no mixer and no local oscillator on either path.** One small codec chip handles
microphone, speaker, and the data jack's audio, and the board's edge carries the
project's single most important wall — the galvanic isolation barrier, across
which only digital signals pass to the compute side.

This is not the T41's RF board re-laid-out; it is a different front end, and the
one board in the set that owes the T41 nothing but its connector positions.

### What it does

- **Receives:** digitizes the preselected antenna signal at **122.88 million
  samples per second**, covering everything from 1.8 to 54 MHz in one capture,
  then tunes and decimates it in the FPGA down to the I/Q stream that crosses
  the barrier. Because the whole band is captured, **several receivers can be
  run from one capture** (features R11 and R13).
- **Transmits:** takes the computed transmit I/Q, interpolates and shifts it up
  to the operating frequency **inside the FPGA**, and converts it with the DAC —
  direct up-conversion. This retires two calibrations the T41 needs (transmit
  I/Q and carrier balance), because the errors they corrected are analog-mixer
  errors that no longer exist.
- **Clocks itself:** a low-jitter **122.88 MHz voltage-controlled crystal
  oscillator** sets the sampling instants, and clock steadiness — not bit depth
  — is what sets the receiver's real dynamic range. Every other rate in the
  radio divides down from it by whole numbers.
- **Handles the human audio:** one Nuvoton NAU88C22 codec digitizes the
  microphone, drives the speaker amplifier and headphones, and serves
  the rear data jack's fixed-level audio pair.
- **Holds the wall:** the isolation barrier — digital isolator chips in
  a ten-channel plan — is the only place receive-side ground and
  compute-side ground come near each other, and nothing analog crosses
  it, ever.

### How it works

**Direct sampling** replaces the detector entirely. The antenna signal, after
the preselector on board 3 and an anti-alias filter here, goes straight into the
ADC — **AD9445BSVZ-125** (14-bit, 125 MSPS) is the named candidate, with 16-bit
parts (LTC2208-class, AD9467-class) now competing on merit since fine-pitch
packages go to the fab house. Sampling at 122.88 MSPS puts the Nyquist limit at
61.44 MHz, which covers 6 meters with 7.44 MHz of room for the anti-alias filter
to roll off in. **That filter and the preselector are not refinements; they are
what makes direct sampling work**, because anything above the Nyquist limit
folds back on top of a real signal and can never be separated again.

**The FPGA** — a Lattice **ECP5 LFE5U-45F** in the plan — does in arithmetic
what the mixer and filters used to do in analog: a numerically controlled
oscillator shifts the wanted frequency to zero, and decimating filters throw away
everything else, reducing the data roughly 187-fold before it crosses the
barrier. The gateware is **ported, not written from scratch**, from the
openHPSDR firmware published by TAPR, which runs the Hermes transceiver — a
condition attached to the decision, not an afterthought.

**Transmit** reverses it: interpolation and a numerically controlled oscillator
inside the same FPGA, then an **AD9744** (14-bit, 210 MSPS) DAC and a
reconstruction filter to remove the DAC's image frequencies.

**The clock** is a low-jitter 122.88 MHz VCXO (Abracon ABLNO-class, under
50 femtoseconds of typical jitter). The Si5351 was explicitly disqualified for
this job on phase noise. **Open question G17:** with no local oscillator on
either path, whether the two Si5351 synthesizers are still needed *at all* is
undecided — the FPGA can derive the DAC clock, the codec's master clock, and the
barrier's clocks from this one oscillator, which is what Hermes does.

**A second receive data channel (`SD_RX2`)** is reserved in the barrier plan.
Three committed features now want it — the second receiver (R7), the
noise-cancelling reference antenna (R12), and transmit predistortion (T19) —
and which of them share it is settled at work order step B3.

**The codec** decision closed in the isolation-barrier review: one
NAU88C22 covers microphone, speaker/headphone, and the data-jack pair
— with the class-AB speaker amplifier (LM4871 class, deliberately not
a switching amplifier in the analog compartment) beside it.

**The barrier** is the reviewed, adversarially-tested wall: ADuM- and
Si86xx-class digital isolators — two quad-channel parts plus a
dedicated I²C isolator — carrying the audio streams, clocks, and
control across; powered on its compute-facing side by board 5's
isolated rail; with the one deliberate transformer-driver switcher at
the boundary entered by name into the clock plan so its frequency is
chosen, not discovered.

### How it is assembled

- **No heritage board to copy.** The T41 V12.8 RF board on the order is a
  *different architecture* now, useful as a signal source and a comparison
  mule, not as a schematic to re-enter. The references for this board are the
  converter and FPGA datasheets, the openHPSDR gateware, and
  `rev-b-front-end-review.md`.
- **Hand assembly throughout**, with one flagged exception: the
  NAU88C22 is a QFN (quad flat no-lead) package — solderable with an
  iron via the underside thermal-via technique, sane with hot air, and
  covered by the fab-assembly option; the record keeps an
  easier-package fallback codec named (ES8388) in case a builder's
  bench says no. **BOM trap, recorded twice now: order the NAU88C22YG,
  not the near-identical elder NAU8822.**
- **The ADC and the FPGA go to fab assembly** (item 19, 2026-08-31): fine-pitch
  parts are chosen on merit and placed by JLCPCB partial assembly, while the
  ordinary tier — through-hole, SOIC, TSSOP, 0805 and larger — is hand-soldered.
  The analog guard ring and ground partitioning come from the layout, not from
  builder skill.
- **A shield fence on the board (planned, 2026-12-28).** The fast converter
  and the FPGA share this board with the antenna signal, so the receive input
  side gets a stock stamped fence with a snap-on lid (the lid needs no
  soldering), with the FPGA kept outside it. Parts and layout are not chosen
  yet; see the Strategy, Chapter 7, open question E8.
- **Bring-up is receive-only and early:** board 4 is the third board
  alive (after 5 and 8), and the radio operates as a receiver for a
  month before any transmitter exists — with the birdie survey
  watching the whole time.

### Where it stands

Architecture decided and drawn once, by decision (item 27): direct sampling in,
direct up-conversion out. Codec chosen; barrier reviewed and surviving at full
adversarial strength; sample clock chosen.

**Open at the board 4 detail pass (Stage C):** the exact ADC part; the gain or
attenuation stage ahead of it, and whether a further preselector stage lives on
this board; the DAC's clock rate; whether the Si5351s survive at all (G17); the
second receiver's hardware; the **shield fence arrangement** (Strategy
Chapter 7, question E8); and the **receive power budget**, since a 125 MSPS
converter plus an FPGA draws materially more than the parts they replaced, and
this is also a field radio. **Interface A's channel list** (work order B3) is
the contract this board is drawn against, and it is written first.

## Chapter 5 — Board 5: The Compute Interconnect

*The most new-design board in the radio, until 2026-08-29's
architecture reversal — see "Where it stands" below. The Strategy's
Chapter 8 predates the reversal and needs its own rewrite pass; this
chapter reflects the current, correct direction.*

### In a nutshell

Board 5 no longer carries the CM5 module itself — it hosts the RP2350
(as a **bare RP2350B chip placed by the fab house** — decided by the owner
2026-09-15, decision-audit item 4, for its 48 GPIO against the Pico 2 module's
26; the module had been chosen only because the bare chip failed a hand-solder
rule that was reversed 2026-08-31), which runs the
hard-real-time firmware no operating system is allowed to delay, and
interconnects to the CM5 by plugging into the official **Raspberry Pi
CM5 IO Board**'s 40-pin GPIO header and DSI display connector. Between
the RP2350 and the CM5 (now living on the IO Board, off-board from
Kestrel's perspective): a 62.5 MHz Serial Peripheral Interface (SPI)
sample link and a control UART (universal asynchronous
receiver-transmitter), carried over the GPIO header. The IO Board
itself carries the rear I/O world (USB, Ethernet, HDMI, M.2) that this
chapter used to describe board 5 as owning directly.

### What it does

- **Hosts the real-time computer** — the RP2350's two cores split
  sample transport (core 0) from keying and transmit/receive
  sequencing (core 1, which does nothing else — which is *why* the
  38-microsecond worst-case key-down figure holds).
- **Interconnects to the application computer** — the CM5 itself now
  lives off-board, on Raspberry Pi's official CM5 IO Board; this board
  plugs into its 40-pin GPIO header (carrying the SPI sample link and
  control UART) and its DSI connector (carrying the display).
- **No longer carries the rear I/O directly.** The two USB-C ports,
  Gigabit Ethernet, HDMI console jack, and M.2 socket all now live on
  the IO Board itself, factory-populated — this board no longer owns
  those circuits or their connectors.
- **Still carries:** the GPS antenna feed, the data jack, the
  amplifier keying jack, and the battery-backed real-time clock and
  GPS receiver headroom, none of which depend on the CM5's own board.

### How it works

Samples arrive from board 4's barrier as slaved audio-format streams
into the RP2350's programmable input/output (PIO) blocks, are
assembled by direct memory access into 2048-sample blocks, and cross
to the CM5 — now over the GPIO header connector rather than a
same-board PCB trace, but still the same SPI link with sequence
numbers, checksums, and a status word riding in every block, so the
mathematics always knows the radio's true state without asking.
Everything the CM5 sends back is advisory; a dead link drops the radio
safely to receive on a timer. The full protocol, core-by-core firmware
design, and link-loss behavior are the Strategy's Chapters 6 and 11 —
unaffected by which physical connector the link crosses.

### How it is assembled

- **The CM5 itself is no longer soldered to or socketed on this board
  at all** — it ships pre-installed on the IO Board, which plugs into
  this board's GPIO header like any Raspberry Pi HAT.
- The **RP2350B is placed by the fab house** (JLCPCB partial assembly),
  together with its flash, crystal, and core-supply parts — decided
  2026-09-15 (item 4). ~~The Pico 2 solders down by its castellated edges~~
  no longer applies; the two Pico 2 modules in hand serve as firmware
  development boards.
- **No shield can on this board for the CM5** — it isn't here anymore.
  The IO Board needs its own RF containment strategy in the enclosure
  design instead (open item, see "Where it stands").
- **Bring-up is first**, together with board 8: does it boot, does the
  link run at rate, does the shutdown handshake work — proven on the
  bench with a signal generator standing in for the entire RF side,
  months before that side exists.

### Where it stands

**Architecture reversed 2026-08-29** — see
`docs/internal/design/cm5-carrier-architecture-review.md` (Rev 0.2)
and decision-audit item 25 for the full case. Four independent real
routing attempts (varying board size, layer count, and via size) all
hit the same ~43-46% pin-escape wall trying to route the CM5's own
connector directly on this board; direct inspection found a genuine
0.2mm gap between adjacent connector pads, smaller than any via this
project has ever used, and confirmed Raspberry Pi's own official IO
Board needs 60% more board area (not HDI, not more layers) to route
the identical connector. Verdict: adopt the official IO Board; this
board is redefined as a GPIO/DSI interconnect rather than a full CM5
carrier. The six-layer, 100mm-and-up sizing work done under the old
architecture is now moot for this board specifically (though the
noise-isolation reasoning behind going to 6 layers may still apply to
whatever this board's own signals need).

**New open items from the reversal, not yet resolved:**
- This board's own schematic and layout need a full rework — the CM5
  module sheet becomes a GPIO/DSI interconnect sheet; the rear-I/O
  sheet's USB/Ethernet/HDMI content moves off this board entirely.
- **A new noise-isolation question**, distinct from the existing
  board4/board5 barrier (which is unaffected): the CM5 now lives on a
  vendor board Kestrel doesn't control the layout of, connected back
  by an external cable, inside the same enclosure as the receiver.
  Three concrete follow-ups named in the architecture review: the IO
  Board needs its own RF containment (it can no longer rely on this
  board's shield can, since the CM5 isn't on this board anymore), the
  GPIO/DSI interconnect run should be shielded and kept short rather
  than a bare ribbon cable, and single-point grounding needs to extend
  to the IO Board the same way it already does at the board4/board8 GND/AGND tie point.
- The enclosure's compute-deck floor plan is now sized around the IO
  Board's real, fixed 160.05mm × 90.05mm outline and its own mounting
  hole positions, not a Kestrel-controlled footprint — needs its own
  pass before the enclosure design proceeds further.

## Chapter 6 — Board 6: The Display Adapter

*Deliberately the most boring board in the radio — and recently made
more boring, which was the goal.*

### In a nutshell

Board 6 connects the CM5's display engine to the 7-inch panel behind
the front glass: a Display Serial Interface (DSI) ribbon pass-through
with matched pairs, the panel's backlight supply with its switching
frequency planned like every other oscillator in the box, a dimming
input driven by the RP2350 so brightness works even before Linux has
booted, and the touch controller's I²C routed — like every human
input — to the RP2350. As of the 2026-08-26 decisions it carries **no
HDMI**; following board 5's 2026-08-29 architecture reversal (decision-
audit item 25), HDMI now lives on the official CM5 IO Board rather
than board 5's rear edge, and the DSI signal this board passes through
now originates from the IO Board's own DSI connector via board 5 (now
a GPIO/DSI interconnect) rather than a same-board CM5 connection — the
ribbon-pass-through job this chapter describes is unchanged, only
where its DSI signal enters the chain moved. It pairs with a
Waveshare-class 1280 × 800 in-plane-switching panel, with the official
Raspberry Pi 7″ Touch Display 2 documented as the supply-chain
fallback.

### What it does, and how

Passes DSI video through with pair-length matching (the DSI clock is a
genuine radiator — flat-cable ferrite cores clamp the ribbon at the
IO-Board/interconnect boundary, superseding the old shield-can-boundary
detail now that the CM5 no longer lives on board 5); powers the
backlight from board 8's display rail
through the panel's boost converter (fixed frequency, entered in the
clock plan); accepts pulse-width-modulated (PWM) dimming from the
RP2350 — meaning a crashed CM5 can never trap the operator behind a
blinding or black screen; and forwards panel touch to the RP2350's
single input authority. That is the whole board, on purpose.

### How it is assembled

A small two-layer board of entirely ordinary hand soldering, whose
real assembly content is mechanical: panel mounting bosses, bezel
geometry, and ribbon dressing — the front panel inherits its geometry
from the panel module, and the T41 repository's display-driver
assembly manuals are the direct precedent for documenting exactly this
kind of board. The ribbon ferrites are bought last, sized to the
actual ribbon width.

### Where it stands

Scope settled and shrinking — the HDMI move took its hardest signal
away. Open: the specific panel module (the class is decided), ribbon
ferrite apertures, the backlight converter's frequency entering the
clock scan, and the mounting geometry that feeds the enclosure
drawing.

## Chapter 7 — Board 7: The Front Panel

*Less a board than a small ecosystem: Bill's proven expander board, real
panel-mount switches, and Italian encoder modules, all reporting to one
timing authority.*

### In a nutshell

Board 7 is your hands on the radio: eighteen keys, four knobs, and the
power button. Kestrel builds it from three decided pieces — the K9HZ
switch-matrix board with its MCP23017 input/output expanders populated
but its on-board key footprints left empty; eighteen NKK panel-mount
switches wired to it from the real front panel; and four DuPPa I²C
rotary encoder modules with their 48-LED illuminated rings, each
carrying its own tiny microcontroller so knob movement arrives as a
clean position register, not raw contact chatter. Everything lands at
the RP2350 — never the CM5 — so a button press or a knob detent is
debounced and ordered by the same deterministic authority that runs the
keyer.

### What it does, and how

- **Keys:** the panel switches close to Bill's expander board, whose
  MCP23017 chips convert eighteen contacts into I²C events. Phoenix's
  ported firmware already speaks this arrangement — decoupling the
  switches from the board changed the mechanics, not the wiring logic.
- **Knobs:** each DuPPa module decodes its own encoder's quadrature on
  board and raises an interrupt with a position register ready to
  read — closing the old "who decodes the knobs" question by making it
  nobody-on-board-5's problem. The RGB rings give per-function
  illumination (a genuine departure from the T41's plain encoders, and
  the one place board 7 spends real money).
- **The power button** routes to board 8's supervisor and the RP2350 —
  it must work when everything else is off or crashed.
- **The harness is the EMC story:** twisted pairs, a ferrite at the
  digital island's entry, per-line connector filtering, and — if the
  decoupled-switch conductor count demands it — a grounded braided
  sleeve over the whole bundle. An addressable-LED ring's data stream
  is a fast serial waveform on an unshielded panel; the harness
  discipline exists for exactly that class of passenger.

### How it is assembled

Populating Bill's board is ordinary through-hole and large-SMD hand
work from its compiled BOM — minus every key switch, deliberately.
The panel-mount NKK switches install through the engraved Front Panel
Express face and wire back as a loomed harness; the encoder modules
arrive assembled from DuPPa and mount by their bushings, daisy-chained
on I²C with addresses set by solder jumper. The front-panel drawing —
key spacing, knob spacing, legends — is the real assembly document
here, and it feeds the enclosure order rather than following it.

### Where it stands

All three pieces decided and sourced (switch part number verified with
stock; encoders priced from the maker's own pages; Bill's board on the
order pending his restock). Open: whether Bill's board scans a true
matrix or wires keys individually (sizes the harness), the
key-to-softkey numbering convention shared with the display layout, and
the harness sleeve decision once the conductor count is real.

## Chapter 8 — Board 8: Power and the Supervisor

*Every electron enters here. The 23-ampere problem, the rails, and the
only part of the radio that is awake when the radio is off.*

### In a nutshell

Board 8 takes 13.8 volts at up to 23 amperes from the rear Anderson
Powerpole connectors and turns it into every voltage in the radio —
while keeping that 23 A transmit current from becoming a signal the
receiver can hear, which is the harder half of the job. The raw
protected rail feeds the power amplifier alone over a short, heavy,
untouchable path; switching regulators (every frequency chosen against
the amateur bands by the project's computed clock plan) make the
digital rails; low-dropout linear regulators scrub the switching
residue off every analog rail; and a supervisor circuit owns
soft-start, the power button, and the shutdown handshake that lets
Linux save its state before power disappears — behavior that must work
even when the CM5 has crashed.

### What it does, and how

- **The sacred path:** the PA feed and return run alone — one milliohm
  shared with anything else turns transmit current into millivolts of
  interference riding every signal ground. The star topology, the
  single deliberate analog-digital ground tie, and the 2-ounce copper
  are this rule made physical.
- **The rails:** raw 13.8 V to board 1; a switched digital rail toward
  board 5; linear-regulated analog rails to boards 3 and 4; the
  display rail to board 6; the front-panel rail to board 7 — each with
  its regulator's harmonics planned out of every band before the part
  is even ordered, because a fixed-frequency birdie you placed
  yourself is tunable-around forever, while spread-spectrum hash is
  noise floor everywhere.
- **Protection that asks no one:** soft-start inrush control, MOSFET
  (metal-oxide-semiconductor field-effect transistor) reverse-polarity
  protection — a diode would waste real watts at 23 A — and
  over-voltage protection, all hardware behaviors independent of any
  processor's health.
- **The handshake:** button pressed → supervisor asks the CM5 to save
  and halt → CM5 confirms (or a timeout expires — a crashed computer
  must never make the radio unkillable) → rails come down in order.
  The T41 solved this with a tiny always-on ATTiny microcontroller;
  Kestrel's build strategy forecast the same concept "grown up."
- **Supply telemetry:** input voltage and current sensing placed to
  serve *measurement*, not just protection — feeding the user
  interface's battery page with volts, amperes, and session watt-hours.

### How it is assembled

Deliberately the friendliest new board at the bench: through-hole
power parts, hand-solderable regulator packages, Powerpole connectors,
and heavy copper — nothing needing the fab-assembly exception. Its
bring-up partner is board 5, first among all boards: rails checked at
no load, then the handshake proven, then the pair left soaking. The
23 A path's assembly truth is mechanical — torque on the connector
hardware and real wire gauge — and belongs in the step-by-step
instructions with numbers, not adjectives.

### Where it stands

**The five pending items this chapter once flagged are all decided,**
the same day this chapter was drafted: the intermediate-voltage rail
with 5 V conversion moved next to the CM5 (board 8's Q1 closed); rail
rows added for the antenna tuner's relays and the PIN-diode bias
supply; the front-panel rail resized for the 192 ring LEDs; a named
always-on supervisor microcontroller (an ATtiny-class part) took
ownership of the button, telemetry, and fan; the electromagnetic-
compatibility zone question was formally handed to the partitioning
review rather than left informal. Since then the schematic was drawn,
ratified 2026-08-28 (the ratification pass also computed the
current-limit resistor values this chapter left as a placeholder), and
moved into layout: the 23-ampere star-ground path is real copper —
battery entry through reverse-protection through the current shunt to
the PA feed, with the return run as a physically separated, moated
corridor — and roughly half of the remaining low-current signal
routing is complete. Open: finishing that routing, and the shield-can
question this board shares with board 5.

## Chapter 9 — Board 9: The Internal Antenna Tuner

*The newest board — committed 2026-08-19 — and the reason the
eight-board radio is a nine-board radio.*

### In a nutshell

Board 9 sits between board 2's measurement bridge and the antenna jack
and does what an operator with a manual tuner does, automatically:
inserts inductance and capacitance until the transmitter sees a load it
likes. It follows the proven open-source ATU-100 lineage — a relay-
switched L-network — promises an honest 3-to-1 standing-wave-ratio
matching range at full power rather than a marketing number, and splits
its brain the Kestrel way: the CM5 runs the tuning algorithm and the
per-frequency memories, while the RP2350 gates the relay actuation,
because twelve more relays near the antenna port are twelve more things
that must never chatter because Linux scheduled something else.

### What it does, and how

An L-network is the simplest useful matching circuit: one series
inductor, one shunt capacitor, either side of the load. Board 9 builds
both as **binary-weighted banks** — inductors wound on toroids in
doubling values, capacitors likewise — so relays can compose any value
in the range like setting bits in a number. The tuning algorithm reads
forward and reflected power from board 2's bridge, walks the relay
combinations to minimize reflected power, and stores the winning
combination per frequency so the next band change is a memory recall,
not a search. A bypass relay takes the whole network out of the path
when the antenna is already matched — the default state, and the
fail-safe one.

That same bypass path is also how Kestrel supports an external
antenna tuner (an LDG-class unit, for instance) instead of board 9: a
persistent, operator-selected External Tuner mode holds the bypass
relay engaged and locks the tuning relays out entirely, so the front
panel's TUNE key can never wake this board by accident while an
external unit is doing the job. In that mode, the same key instead
fires the low-power test carrier this board's own algorithm already
needs — giving the external tuner a proper assisted-tune trigger
rather than requiring the operator to back off power and key
manually. No new hardware: the single rear antenna jack and the
existing bypass relay already provide the whole path.

### How it is assembled

Toroid winding (the doubling-value inductor set), 100-watt-rated
relays, and ordinary hand soldering — the same skills as board 2, on
the same iron. It shares the transmit path's mechanical neighborhood
near the rear antenna jack, and its zone assignment rides the same
pending partitioning review as board 8.

### Where it stands

Committed with its architecture named; detail pass not started — and
deliberately paused ahead of one courtesy check: Bill K9HZ has his own
tuner in progress, and evaluating his board before designing from
scratch is on record as the first step, the same courtesy the project
extended on the amplifier. **Added 2026-08-29:** the External Tuner
mode described above is now a stated requirement, at the owner's
request — firmware only, no hardware consequence, so it costs nothing
against the paused detail pass. One question it opens for that detail
pass: whether the transmitter's own mismatch protection needs to
relax, or be explicitly suppressed, during an assisted tune cycle,
since a deliberate mismatch is exactly what that protection watches
for.

## Chapter 10 — Practices That Apply to Every Board

### In a nutshell

Nine boards, one bench discipline. This chapter is the shared craft the
step-by-step instructions will assume: what "hand-buildable" means
concretely, how wound parts get made and verified, why every board is
tested alone before it meets another, and the order the whole radio
goes together.

### The buildability contract, at the bench

The Strategy's standing rule (its Chapter 5) cashes out here: every
board populates with an iron — through-hole and SOIC/TSSOP/0805-class
SMD — with hot air *allowed* but never *required*. Board 5's
2026-08-29 architecture reversal actually **removed** what had been
one of the project's two recorded fab-assembly exceptions: the CM5's
high-density connectors no longer need factory placement on a Kestrel
board at all, since the CM5 now arrives entirely pre-assembled on the
official IO Board — an even stronger version of the same buildability
win, not a weaker one. The one remaining recorded exception is
optional: the codec's QFN on board 4, factory-placed if the builder
prefers not to hand-solder it. No reflow oven, no plating chemistry,
no test gear beyond the well-equipped shack list the project already
bought. When a part would break this contract, the design changes,
not the builder.

### Wound components are a first-class skill

Boards 2, 3, and 9 (and board 1's transformers) run on toroids the
builder winds. The T41 community already documents this properly — the
repository's BPF manual ships with winding tables giving core type,
wire, turn count, and spacing per inductor — and Kestrel's instructions
will follow that exact pattern: wind to the table, then *verify* on the
bench (the tinySA-class analyzer sweep shows each filter's real shape;
spreading or compressing turns tunes it). A wound part is never
installed unverified.

### Every board proves itself alone

Phoenix's `BoardTest` sketches are the inherited precedent: stand-alone
test firmware that exercises one board with nothing else connected.
Kestrel keeps the doctrine across the determinism boundary — boards 5
and 8 prove boot, link, and handshake with a signal generator standing
in for the RF world; board 4 runs receive-only for a month; board 2's
filters are swept before power; board 1 meets a dummy load before it
ever meets the exciter. Integration debugging then shrinks to "the
connection between two proven things," which is the only kind of
debugging that stays fun.

### The order of assembly

The T41 project publishes its own `T41_Order_Of_Assembly` document; and
Kestrel's order is already encoded in the build strategy's Phase 5:
**boards 5 + 8 first** (the compute-and-power pair that invalidates
everything if wrong), **then 4** receive-only, **then 3, 7, 6** — a
complete working receiver, operated for a month — **then 2, then 1**,
transmitter last, and board 9 with the transmit path. The step-by-step
instructions will be written in this order, one document per board,
against this book's chapters.

### Cables and the harness

The T41 repository's dedicated cables assembly manual is the precedent
worth honoring: interconnects are built and documented as first-class
assemblies, not leftovers — which in Kestrel carries the extra weight
of the EMC rules (shielded flat cables with drain terminations, twisted
pairs, ferrites at zone boundaries, and the penetration schedule as the
audit list). The wiring chapter of the instructions inherits the
Strategy's cable-management rules directly.

## Sources and revision history

**Primary sources:** The Kestrel Strategy (Rev 1.43 at this writing) —
Chapters 3–13 for every design claim restated here; the T41 repository
(`C:\Dev\T41`) — `T41_V012_Files` schematics, BOMs, mechanical
drawings, and the assembly manuals named in-line (BPF V1.10 with
winding tables, Main Board, Display Driver, 2nd RX Adapter, Cables, and
`T41_Order_Of_Assembly_V1.00`); the Phoenix source (`C:\Dev\Phoenix`) —
`code/src/BoardTest/` per-board test sketches and the SWR/calibration
code referenced for board 2; and the project's own design reviews
(board 1 PA design Rev 0.2, the isolation-barrier review, the Rev B
front-end review) for their boards' chapters.

| Rev | Date | Change |
|---|---|---|
| 1.3 | 2026-12-28 | Board 4: added the planned on-board shield fence that keeps the FPGA away from the receive input (Strategy Ch. 7, open question E8). |
| 1.2 | 2026-08-29 | **Board 5's architecture reversed** (decision-audit item 25): the CM5 module moves off this board entirely onto the official Raspberry Pi CM5 IO Board; this board is redefined as a GPIO/DSI interconnect. Chapter rewritten throughout (title, "what it does," "how it is assembled," "where it stands") after four real routing attempts confirmed the CM5 connector's own pad geometry as the wall, not board size or layer count. New open items recorded: schematic/layout rework, a new IO-Board-specific noise-isolation question (RF containment, shielded interconnect, single-point grounding), and enclosure compute-deck sizing now following the IO Board's fixed outline. |
| 1.1 | 2026-08-29 | Updated three chapters that had gone stale against the book's own charter. Board 5: pin maps ratified 2026-08-28 (catching a real wiring error along the way), layout underway, moved to six copper layers. Board 8: the "five pending decisions" flagged at first edition were actually all decided the same day; schematic since drawn, ratified, and in layout with the 23 A star ground real in copper. Board 9: the owner's new External Tuner mode requirement added (bypass an LDG-class external unit — no new hardware, firmware only), with its open mismatch-protection question noted. |
| 1.0 | 2026-08-26 | First edition: nine board chapters plus the shared-practices chapter, written as the engineering companion the step-by-step assembly instructions will build on, one board at a time, in the Phase 5 order. Board 8's chapter honestly flags its five pending decisions rather than presenting a moving target as settled. |
