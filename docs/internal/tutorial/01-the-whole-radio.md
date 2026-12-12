# Chapter 1 — The Whole Radio in One Pass

*How Kestrel Works, Part I. The complete receive path from antenna to speaker and the complete transmit path from microphone to antenna, the nine boards and two computers that carry them, the one rule that decides where every job lives, and the handful of ideas every later chapter builds on. First edition, September 2026 — a living document; open design decisions are marked where they occur.*

## In a nutshell

Kestrel is a 100-watt amateur radio transceiver covering 160 meters through 6 meters (1.8 to 54 MHz). It is built from **nine circuit boards and two computers**.

**On receive**, the antenna's tiny signal passes through a protection chain and two sets of filters, then is **turned directly into numbers** by a high-speed <mark class="acro">analog-to-digital converter (ADC)</mark> running at 122.88 million samples per second. A programmable logic chip, a <mark class="acro">field-programmable gate array (FPGA)</mark>, picks out the part of the spectrum you're tuned to and reduces the data 640-fold. The numbers cross an electrical wall called the **isolation barrier**, pass through a small real-time processor (the RP2350), and reach the main computer, the <mark class="acro">Raspberry Pi Compute Module 5 (CM5)</mark>. The CM5 does all the listening mathematics (filtering, demodulating, noise reduction), and sends audio back across the wall to a codec chip and amplifier that drive the speaker.

**On transmit**, the path runs backward. The microphone's voltage is digitized, the CM5 turns your voice into a radio signal made of numbers, the FPGA shifts those numbers up to the operating frequency, and a <mark class="acro">digital-to-analog converter (DAC)</mark> turns them back into a real radio wave. The <mark class="acro">power amplifier (PA)</mark> raises it to 100 watts, <mark class="acro">low-pass filters (LPFs)</mark> strip the harmonics, a coupler measures what is leaving, the <mark class="acro">antenna tuning unit (ATU)</mark> matches the antenna, and the signal leaves.

**One rule decides where every job lives.** Anything whose timing must never slip, like <mark class="acro">transmit/receive (T/R)</mark> switching, keying Morse code, or tripping the protection, belongs to the RP2350. Everything that only has to be *fast on average*, like the mathematics, the display, and control, belongs to the CM5. Samples cross that boundary. **Transmit timing never does.**

## What this chapter is for

This chapter is the map. Every later chapter zooms in on one stretch of road; this one shows the whole road at once, so that when you're deep inside Chapter 9's decimation filters you still know what feeds them and what they feed.

It also introduces the **five ideas the rest of the book depends on**, just deeply enough to follow the tour:

1. **The scale of signals** — why a receiver must handle signals a trillion trillion times weaker than its own transmitter.
2. **Direct sampling** — turning the antenna's voltage into numbers almost immediately, and the one law (Nyquist) that makes it possible.
3. **Aliasing** — the trap direct sampling sets, and why filters come first.
4. **I and Q** — why the radio carries every signal as *two* numbers.
5. **The determinism boundary** — why there are two computers, not one.

Chapters 2 and 3 treat each of these fully. Here, the goal is enough to see the whole machine.

> **TIP:** This chapter uses logarithms, decibels, and math symbols from its fourth section on. **If any of those have ever confused you, read Part 0 first:** M1 *Reading the Math*, M2 *Logarithms From Zero*, and M3 *Decibels*. Every symbol below is also explained in words where it first appears, and highlighted there so you can find it again.

### How to read the reference codes

Kestrel's design record gives every feature, decision, and step a short code, so documents can point at them precisely. You'll meet codes like **T19**, **item 27**, and **B3** throughout this book. On their own they mean nothing, so here is the whole system. Every time a chapter first mentions a specific code, it also says in words what that code is.

**<mark class="ref">Feature codes: one letter plus a number, like T19</mark>.** Each committed feature of the radio has one, listed in the *Kestrel Master Feature Inventory*. **The letter tells you which part of the radio the feature belongs to; the number just counts within that part.** T19 is simply the nineteenth transmit feature on the list.

| Letter | Part of the radio | Example |
|---|---|---|
| **R** | Receive chain | R7, the second receiver |
| **T** | Transmit chain | T19, transmit predistortion |
| **A** | Antenna system and tuning | A1, the internal antenna tuner |
| **C** | Timing, frequency reference, and clocking | C1, the frequency synthesizers |
| **P** | Compute, real-time timing, and interconnect | P17, signed firmware updates |
| **D** | Digital modes and software | D1, digital-mode programs running on the radio |
| **N** | Computer control of the radio, and connectivity | N9, secure remote operation |
| **U** | User interface and display | U14, voice control |
| **F** | Front panel and physical controls | F3, the illuminated encoders |
| **W** | Power, protection, and field operation | W18, the fault black box |
| **E** | Interference control, enclosure, and mechanical | E11, how the boards stack |
| **V** | Compliance and verification | the tests that prove the radio legal |

**<mark class="ref">Gap codes: G plus a number, like G17</mark>.** A *gap* is a known hole in the design, something that must be designed but has no parts or connection yet. They're listed in the same inventory.

**<mark class="ref">Decision numbers: "decision-audit item" plus a number, like item 27</mark>.** Every major design decision is logged in the *decision audit* with how it was examined and why it was made. "Item 27" is the decision to sample the antenna signal directly.

**<mark class="ref">Work order stages and steps: Stage A through G, and steps like B3</mark>.** The *work order* is the project's plan for what gets done in what order. Stages run from A (proving the computer is fast enough) to G (powering up and testing the finished radio). A step code is its stage letter plus a number: **B3** is the third step of Stage B. A trailing letter marks a piece of a step: **B1a** is part of B1.

**<mark class="ref">Test-equipment items in the compliance test plan, like E4</mark>.** The compliance test plan numbers its bench equipment E1, E2, and so on. **This is a different list that happens to share the letter E** with the enclosure feature codes. The book always says "test-equipment item" when it means this list.

## The radio as nine boards and two computers

<figure class="diagram">
<svg viewBox="0 0 760 360" xmlns="http://www.w3.org/2000/svg" width="100%" font-family="Lato, Calibri, sans-serif">
<defs>
<marker id="rx" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2E6DB4"/></marker>
<marker id="tx" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#B8860B"/></marker>
<marker id="dg" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#6B7A8F"/></marker>
</defs>
<rect x="8" y="22" width="462" height="258" rx="8" fill="#FFFBF0" stroke="#E8D9A8"/>
<rect x="476" y="22" width="276" height="258" rx="8" fill="#F3F7FC" stroke="#C9D8EA"/>
<text x="16" y="40" font-size="11" fill="#8A6A10" font-weight="bold">ANALOG SIDE — signals are voltages</text>
<text x="484" y="40" font-size="11" fill="#2E5A8C" font-weight="bold">DIGITAL SIDE — signals are numbers</text>
<line x1="473" y1="24" x2="473" y2="280" stroke="#0F2A4A" stroke-width="2.5" stroke-dasharray="7,4"/>
<text x="473" y="296" font-size="10" fill="#0F2A4A" text-anchor="middle" font-weight="bold">ISOLATION BARRIER</text>
<path d="M24,58 L24,78 M14,58 L34,58 M18,64 L30,64" stroke="#0F2A4A" stroke-width="2" fill="none"/>
<text x="24" y="92" font-size="9" text-anchor="middle" fill="#0F2A4A">Antenna</text>
<rect x="48" y="52" width="104" height="44" rx="6" fill="#FFF4D6" stroke="#B8860B"/>
<text x="100" y="70" font-size="11" text-anchor="middle" font-weight="bold">Board 9</text>
<text x="100" y="85" font-size="9.5" text-anchor="middle">Antenna tuner</text>
<rect x="186" y="52" width="130" height="44" rx="6" fill="#FFF4D6" stroke="#B8860B"/>
<text x="251" y="70" font-size="11" text-anchor="middle" font-weight="bold">Board 2</text>
<text x="251" y="85" font-size="9.5" text-anchor="middle">LPFs · SWR · T/R switch</text>
<rect x="186" y="136" width="130" height="44" rx="6" fill="#FFF4D6" stroke="#B8860B"/>
<text x="251" y="154" font-size="11" text-anchor="middle" font-weight="bold">Board 3</text>
<text x="251" y="169" font-size="9.5" text-anchor="middle">Band-pass preselector</text>
<rect x="48" y="136" width="104" height="44" rx="6" fill="#FFF4D6" stroke="#B8860B"/>
<text x="100" y="154" font-size="11" text-anchor="middle" font-weight="bold">Board 1</text>
<text x="100" y="169" font-size="9.5" text-anchor="middle">100 W power amp</text>
<rect x="340" y="92" width="122" height="96" rx="6" fill="#FFF4D6" stroke="#B8860B"/>
<text x="401" y="112" font-size="11" text-anchor="middle" font-weight="bold">Board 4</text>
<text x="401" y="128" font-size="9.5" text-anchor="middle">ADC · FPGA · DAC</text>
<text x="401" y="142" font-size="9.5" text-anchor="middle">audio codec</text>
<text x="401" y="156" font-size="9.5" text-anchor="middle">+ isolators at</text>
<text x="401" y="170" font-size="9.5" text-anchor="middle">its edge</text>
<rect x="490" y="92" width="112" height="96" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/>
<text x="546" y="118" font-size="11" text-anchor="middle" font-weight="bold">Board 5</text>
<text x="546" y="134" font-size="9.5" text-anchor="middle">RP2350</text>
<text x="546" y="148" font-size="9.5" text-anchor="middle">hard real time</text>
<rect x="630" y="92" width="112" height="96" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/>
<text x="686" y="118" font-size="11" text-anchor="middle" font-weight="bold">CM5</text>
<text x="686" y="134" font-size="9.5" text-anchor="middle">on its IO Board</text>
<text x="686" y="148" font-size="9.5" text-anchor="middle">DSP · UI · control</text>
<rect x="490" y="216" width="112" height="44" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/>
<text x="546" y="234" font-size="11" text-anchor="middle" font-weight="bold">Board 7</text>
<text x="546" y="249" font-size="9.5" text-anchor="middle">Front panel</text>
<rect x="630" y="216" width="112" height="44" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/>
<text x="686" y="234" font-size="11" text-anchor="middle" font-weight="bold">Board 6</text>
<text x="686" y="249" font-size="9.5" text-anchor="middle">Display adapter</text>
<rect x="8" y="310" width="744" height="38" rx="6" fill="#EEF0F3" stroke="#6B7A8F"/>
<text x="380" y="334" font-size="11" text-anchor="middle"><tspan font-weight="bold">Board 8</tspan> — power entry, protection, supervisor, rails and fans · feeds every board</text>
<line x1="34" y1="68" x2="46" y2="68" stroke="#2E6DB4" stroke-width="2"/>
<line x1="152" y1="68" x2="184" y2="68" stroke="#2E6DB4" stroke-width="2"/>
<line x1="251" y1="96" x2="251" y2="134" stroke="#2E6DB4" stroke-width="2" marker-end="url(#rx)"/>
<line x1="316" y1="158" x2="338" y2="158" stroke="#2E6DB4" stroke-width="2" marker-end="url(#rx)"/>
<path d="M370,188 L370,206 L100,206 L100,182" stroke="#B8860B" stroke-width="2" fill="none" marker-end="url(#tx)"/>
<path d="M152,150 L170,150 L170,82 L184,82" stroke="#B8860B" stroke-width="2" fill="none" marker-end="url(#tx)"/>
<path d="M316,62 L330,62 L330,104 L338,104" stroke="#B8860B" stroke-width="1.6" stroke-dasharray="4,3" fill="none" marker-end="url(#tx)"/>
<text x="322" y="48" font-size="8.5" fill="#8A6A10">T19 sample</text>
<line x1="462" y1="140" x2="488" y2="140" stroke="#6B7A8F" stroke-width="2.2"/>
<line x1="602" y1="140" x2="628" y2="140" stroke="#6B7A8F" stroke-width="2.2"/>
<line x1="546" y1="214" x2="546" y2="190" stroke="#6B7A8F" stroke-width="2" marker-end="url(#dg)"/>
<line x1="686" y1="188" x2="686" y2="214" stroke="#6B7A8F" stroke-width="2" marker-end="url(#dg)"/>
<line x1="560" y1="296" x2="590" y2="296" stroke="#2E6DB4" stroke-width="2"/><text x="594" y="299" font-size="9">receive</text>
<line x1="640" y1="296" x2="670" y2="296" stroke="#B8860B" stroke-width="2"/><text x="674" y="299" font-size="9">transmit</text>
</svg>
<figcaption>Figure 1.1 — The nine boards and two computers. Warm is the analog side of the isolation barrier; cool is the digital side. Board 8 feeds everything. The dashed gold line is transmit predistortion's sample path (feature T19).</figcaption>
</figure>

| Board | Name | Its job in one sentence | Whose design |
|---|---|---|---|
| **1** | Power amplifier | Raises the transmit signal from about 1 W to 100 W | Kestrel's own (a Mitsubishi RD70HVF1C push-pull pair) |
| **2** | Low-pass filters, <mark class="acro">standing-wave ratio (SWR)</mark>, T/R switch | Strips transmit harmonics, measures forward and reflected power, and switches the antenna between transmitter and receiver | Bought LPF module designed by Bill Schmidt, K9HZ, plus a Kestrel-drawn **annex** carrying the <mark class="acro">PIN (p-type, intrinsic, n-type)</mark> diode switch and the tap for transmit predistortion (feature T19) |
| **3** | Band-pass preselector | Lets only the band you're on reach the receiver | Bought board from the T41 transceiver project |
| **4** | <mark class="acro">Radio frequency (RF)</mark> and conversion | Digitizes the antenna signal, tunes it in the FPGA, converts transmit numbers back to a radio wave, and handles microphone and speaker audio | Kestrel's own |
| **5** | Compute interconnect | Carries the RP2350 real-time processor and joins it to the CM5 | Kestrel's own |
| **6** | Display adapter | Connects the 7-inch 1280 by 800 touchscreen | Kestrel's own |
| **7** | Front panel | Eighteen keys and four illuminated encoders | Bought T41 switch-matrix board, plus DuPPa encoders |
| **8** | Power and supervisor | Takes in 13.8 V, protects against reverse polarity and over-voltage, and runs the always-on supervisor | Kestrel's own |
| **9** | Antenna tuner | Matches an imperfect antenna so the amplifier sees a load it likes | Kestrel's own, in the ATU-100 lineage |

**The two computers:**

- **The CM5** is a Raspberry Pi Compute Module 5 (part CM5016064: 16 GB of memory, 64 GB of storage, no wireless), built on Broadcom's BCM2712, a quad-core Arm Cortex-A76 processor. It runs Linux and a C++ application. It sits on Raspberry Pi's official <mark class="acro">input/output (IO)</mark> Board.
- **The RP2350** is Raspberry Pi's microcontroller: an Arm Cortex-M33 core pair at 150 MHz with three <mark class="acro">**programmable input/output (PIO)**</mark> blocks that can clock data streams in hardware. It runs plain C with no operating system at all.

Board 5 carries the RP2350 as a bare **RP2350B** chip, the 80-pin version, **placed by the fab house** (decision-audit item 4, decided 2026-09-15). It brings **48** <mark class="acro">general-purpose input/output (GPIO)</mark> pins, against 26 on the Pico 2 module it replaced, so the real-time processor has room for every signal it owns.

> **NOTE:** One small choice is still open, at work order step **B2**, the RP2350 pin-allocation step: the **RP2350B** with a separate flash memory chip, or the **RP2354B**, the same chip with 2 MB of flash stacked inside its package. Nothing in this chapter changes either way.

## The rule that shapes everything: the determinism boundary

A radio must do two very different kinds of computing.

Some jobs must happen **on time, every time, with no exceptions**. When you press the key, the transmit/receive relay must switch *before* power appears, or the relay contacts arc and the receiver's front end sees 100 W. When the antenna fails and the SWR soars, the protection must trip *now*, not after the operating system finishes whatever it was doing. For these jobs, being fast on average is worthless. What matters is the **worst case**.

Other jobs are enormous but forgiving. Filtering and demodulating a signal, painting a waterfall, and running digital-mode software need a great deal of arithmetic, and they're fine as long as each chunk of work finishes before the next is due.

No single processor is good at both. A general-purpose computer running Linux has enormous arithmetic power, but Linux can, rarely, pause any program for an unpredictable moment. A microcontroller with no operating system is tiny, but its timing is exact to the microsecond.

So Kestrel **splits at the determinism boundary**:

| | **RP2350 — hard real time** | **CM5 — soft real time** |
|---|---|---|
| Language | Plain C, no operating system | C++20 on Linux |
| Owns | T/R sequencing, PA bias, the iambic keyer, SWR/over-current/over-temperature trips, front-panel key debounce, and clocking the sample streams through PIO | All signal mathematics, <mark class="acro">digital signal processing (DSP)</mark>; the state machines, the user interface, <mark class="acro">computer-aided transceiver (CAT)</mark> control, calibration, storage |
| Timing budget | **Microseconds**, worst case | **10.67 ms per block** of 2048 samples at 192 kHz, on average with a guaranteed margin |
| If it's late | Hardware damage or a protection failure | A dropped block: a click in the audio |

Where did 10.67 ms come from? It's the time between blocks:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>T</i><sub>block</sub> = <i>N</i> / <i>f</i><sub>s</sub> = 2048 / 192 000 = 0.010 67 s = 10.67 ms</p>

**In plain words:** <mark class="sym">*T*<sub>block</sub>, said "T-block," the time one block takes to arrive</mark>, equals <mark class="sym">*N*, the number of samples in one block</mark> (2048), divided by <mark class="sym">*f*<sub>s</sub>, said "f-sub-s," the sample rate</mark>, meaning how many samples arrive each second (192 000). The slash means divide. The small lowered words after a letter, called **subscripts**, are only labels: they tell you *which* time or *which* frequency is meant, and are never multiplied in. Dividing the count by the rate gives how long it takes for a full block to arrive, which is also how long the CM5 has to finish processing one block before the next is waiting.

**The rule in one line, and the most important sentence in the design:** *samples cross the boundary; transmit timing never does.* If any design proposal puts a protection or sequencing path through the CM5, Linux, or the network, it is wrong, however convenient it looks.

> **IMPORTANT:** The architecture rests on an assumption that hasn't been measured yet: that the CM5, under Linux with real-time scheduling, finishes its blocks reliably. The work order's **Stage A** jitter gate tests exactly that. The CM5 must keep its 99.9th-percentile block time **under 5 ms across 24 hours**, or the architecture goes back to the drawing board. Chapter 12 explains the test in full.

## The scale of the problem: from −140 dBm to +50 dBm

The hardest thing about a transceiver isn't any one circuit. It's the **range of signal strengths** the same box must survive and resolve. Radio engineers handle that range with <mark class="acro">**decibels (dB)**</mark>.

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>P</i><sub>dBm</sub> = 10 · log<sub>10</sub>( <i>P</i> / 1 mW )</p>

**In plain words:** take <mark class="sym">*P*, a power</mark>, divide it by one milliwatt (the reference), and take <mark class="sym">log<sub>10</sub>, the base-10 logarithm</mark>, which counts powers of ten (Chapter M2 builds this from zero). Multiply by 10: <mark class="sym">the raised dot (·) means multiply</mark>. The result is <mark class="sym">*P*<sub>dBm</sub>, the power in dBm</mark>, decibels relative to a milliwatt. One milliwatt is 0 dBm. Every factor of 10 in power adds 10 dB, and every factor of 2 adds about 3 dB. Logarithms turn multiplication into addition, which is why a chain of amplifiers and filters can be added up stage by stage. Chapter M3 teaches decibels in full.

Four reference points, each computed from that equation:

| Level | Power | dBm | Where it appears |
|---|---|---|---|
| Kestrel's transmit output | 100 W | **+50** | The antenna connector on transmit |
| The PA's drive level | 1 W | **+30** | Board 1's input |
| An <mark class="acro">**S9** signal, a reading of 9 on the signal-strength meter (S-meter)</mark> | 50 µV into 50 Ω | **−73** | A solid, easy-copy signal (<mark class="acro">International Amateur Radio Union (IARU)</mark> Region 1 Technical Recommendation R.1; each S-unit below is 6 dB less) |
| The thermal noise floor in a <mark class="acro">single-sideband (SSB)</mark> channel | Thermal noise at 290 K in 2.4 kHz | **−140.2** | The physical limit — the noise every resistor makes just by being warm |

That last row comes from a law of physics:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>P</i><sub>noise</sub> = <i>k</i> · <i>T</i> · <i>B</i> &nbsp;&nbsp;⇒&nbsp;&nbsp; −174 dBm/Hz + 10 · log<sub>10</sub>(2400) = −140.2 dBm</p>

**In plain words:** <mark class="sym">*P*<sub>noise</sub>, the noise power</mark>, is <mark class="sym">*k*, Boltzmann's constant, a fixed number from physics: 1.38 × 10<sup>−23</sup> joules per kelvin</mark>, where <mark class="sym">× also means multiply</mark> and <mark class="sym">10<sup>−23</sup>, said "ten to the minus twenty-three," means a decimal point, then 22 zeros, then a 1</mark> — times <mark class="sym">*T*, the temperature in kelvins</mark> (290 K, about 17 °C, is the standard), times <mark class="sym">*B*, the bandwidth you're listening through, in hertz</mark>. Multiplied together, they give the noise power a perfect resistor delivers. <mark class="sym">The double arrow (⇒) means "which works out to"</mark>: the right-hand side is the same thing in decibels. Per hertz of bandwidth, that's −174 dBm. An SSB filter 2400 Hz wide lets in 2400 hertz' worth, which adds 10 · log<sub>10</sub>(2400) = 33.8 dB, for −140.2 dBm. **No receiver can hear below this floor.** A real receiver adds its own noise on top, and Chapter 2's *noise figure* measures how much.

Now the scale:

- From the noise floor to 100 W is **190 dB**, a power ratio of 10<sup>19</sup>. That's ten million million million to one.
- From an S9 signal to Kestrel's own transmitter is **123 dB**.

**Why this matters for everything that follows:** the transmitter makes 100 W a few centimeters from a receiver built to resolve signals a million million times weaker than its own drive level. The T/R switch, the isolation barrier, the shielding, and the sequencing rules all exist because of this ratio. When you debug, remember that a leakage path that is tiny in absolute terms, say 60 dB of isolation, still pushes **−10 dBm** into a receiver on transmit. That's 63 dB stronger than an S9 signal.

## The one idea that makes Kestrel modern: sampling the antenna directly

Older radios, including the T41 that Kestrel descends from, **mix** the antenna signal down to audio frequencies with an analog circuit first, then digitize the result slowly. Kestrel **digitizes the whole <mark class="acro">high-frequency (HF)</mark> spectrum at once**, straight after its filters, and does all the tuning as mathematics. This is called **direct sampling**, and it was decided in decision-audit item 27.

### The law that makes it possible: Nyquist

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>f</i><sub>s</sub> &gt; 2 · <i>f</i><sub>max</sub></p>

**In plain words:** <mark class="sym">the &gt; sign means "is greater than"</mark>. To capture a signal faithfully as samples, you must sample more than twice as often as the highest frequency present. Kestrel's highest frequency is the top of 6 meters, so <mark class="sym">*f*<sub>max</sub>, the highest frequency present</mark>, is 54 MHz, so it must sample faster than 108 million times per second. Half the sample rate is called the **Nyquist frequency**. It's the highest frequency the samples can represent.

Kestrel's sample clock runs at **122.88 MHz**:

| Quantity | Value | How it's derived |
|---|---|---|
| Sample rate *f*<sub>s</sub> | 122.88 <mark class="acro">MSPS (million samples per second)</mark> | Set by a low-jitter Abracon ABLNO-V-122.880MHZ-T voltage-controlled crystal oscillator |
| Nyquist frequency | **61.44 MHz** | 122.88 ÷ 2 |
| Margin above 54 MHz | **7.44 MHz** | 61.44 − 54, the room the anti-alias filter has to roll off in |
| Relationship to the 192 kHz stream | **exactly 640×** | 122 880 000 ÷ 192 000 = 640, so the decimation divides cleanly |
| Relationship to 48 kHz audio | exactly 2560× | 122 880 000 ÷ 48 000 = 2560 |

The 122.88 MHz figure wasn't picked at random. It's a whole-number multiple of both the 192 kHz I/Q rate and the 48 kHz audio rate, so every rate in the radio can be derived from one clock with simple integer division, and no rate ever drifts against another.

### The trap: aliasing

The Nyquist law has a hidden edge. Samples can't tell a frequency *below* the Nyquist frequency from its mirror image *above* it. A signal whose <mark class="sym">frequency we'll call *f*</mark> lies between 61.44 and 122.88 MHz produces **exactly the same samples** as a signal at:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>f</i><sub>alias</sub> = <i>f</i><sub>s</sub> − <i>f</i></p>

**In plain words:** <mark class="sym">*f*<sub>alias</sub>, the false frequency where the signal shows up</mark>, is the sample rate minus the signal's real frequency. Anything that reaches the converter above the Nyquist frequency doesn't disappear. It **folds back** and lands on top of a real frequency, where no later filter or mathematics can tell it apart from a genuine signal. Once aliased, it's permanent.

A worked example, computed for Kestrel's clock, shows how serious this is. The <mark class="acro">frequency modulation (FM)</mark> broadcast band, 88 to 108 MHz, holds some of the strongest signals in any town:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">122.88 − 108 = 14.88 MHz &nbsp;&nbsp;…&nbsp;&nbsp; 122.88 − 88 = 34.88 MHz</p>

Unfiltered, **every FM station would fold onto 14.88–34.88 MHz, directly on top of the 17, 15, 12, and 10 meter amateur bands.** A local station at 98.1 MHz would appear as a carrier at 24.78 MHz, just below 12 meters.

<figure class="diagram">
<svg viewBox="0 0 760 290" xmlns="http://www.w3.org/2000/svg" width="100%" font-family="Lato, Calibri, sans-serif">
<line x1="40" y1="190" x2="730" y2="190" stroke="#0F2A4A" stroke-width="1.5"/>
<rect x="50.1" y="90" width="293.1" height="100" fill="#E7F0FA" stroke="#2E6DB4"/>
<text x="197" y="112" font-size="12" text-anchor="middle" fill="#2E5A8C" font-weight="bold">Kestrel's bands: 1.8–54 MHz</text>
<text x="197" y="128" font-size="10" text-anchor="middle" fill="#2E5A8C">first Nyquist zone — captured faithfully</text>
<path d="M50.1,70 L343.2,70 C359.2,70 367.0,120 385.0,190" stroke="#B8860B" stroke-width="2.5" fill="none"/>
<text x="56.1" y="62" font-size="10" fill="#8A6A10">anti-alias filter response (idealized)</text>
<line x1="385.0" y1="40" x2="385.0" y2="200" stroke="#C0392B" stroke-width="1.8" stroke-dasharray="6,4"/>
<text x="385.0" y="34" font-size="10.5" text-anchor="middle" fill="#C0392B" font-weight="bold">Nyquist 61.44 MHz</text>
<rect x="534.1" y="110" width="112.3" height="80" fill="#FBE3E0" stroke="#C0392B"/>
<text x="590" y="140" font-size="11" text-anchor="middle" fill="#8E2A1E" font-weight="bold">FM broadcast</text>
<text x="590" y="156" font-size="10" text-anchor="middle" fill="#8E2A1E">88–108 MHz</text>
<rect x="123.6" y="150" width="112.3" height="40" fill="#FBE3E0" fill-opacity="0.9" stroke="#C0392B" stroke-dasharray="4,3"/>
<text x="180" y="167" font-size="9.5" text-anchor="middle" fill="#8E2A1E">folds onto</text>
<text x="180" y="181" font-size="9.5" text-anchor="middle" fill="#8E2A1E">14.88–34.88 MHz</text>
<path d="M590,192 C590,248 180,248 180,194" stroke="#C0392B" stroke-width="1.5" fill="none" stroke-dasharray="3,3"/>
<text x="385" y="244" font-size="9.5" text-anchor="middle" fill="#8E2A1E">aliasing: f → 122.88 − f</text>
<line x1="730" y1="185" x2="730" y2="195" stroke="#0F2A4A"/>
<text x="40" y="206" font-size="10" text-anchor="middle">0</text>
<text x="343.2" y="206" font-size="10" text-anchor="middle">54</text>
<text x="389.0" y="218" font-size="10" text-anchor="start">61.44</text>
<text x="534.1" y="206" font-size="10" text-anchor="middle">88</text>
<text x="646.4" y="206" font-size="10" text-anchor="middle">108</text>
<text x="730" y="206" font-size="10" text-anchor="middle">122.88</text>
<text x="385" y="280" font-size="10.5" text-anchor="middle">frequency, MHz (to scale) — sample rate 122.88 MHz</text>
</svg>
<figcaption>Figure 1.2 — Sampling and aliasing, to scale. Everything below the Nyquist frequency is captured faithfully. Anything above it that reaches the converter folds back. Unfiltered FM broadcast would land across four amateur bands. The anti-alias filter must fall from full passage at 54 MHz to deep rejection within 7.44 MHz.</figcaption>
</figure>

**This is why filters come before the converter**, and why Kestrel keeps two of them: board 3's band-pass preselector and board 4's anti-alias filter. They're not refinements. They're what makes direct sampling work at all. Chapters 6 through 8 go deep on them.

### Throwing away 99.5% of the data, on purpose

Sampling the whole spectrum produces a torrent of data. The FPGA reduces it to only what you're listening to:

| Stream | Arithmetic | Rate |
|---|---|---|
| Raw ADC output | 14 bits × 122 880 000 samples/s | **1.72 gigabits per second** |
| After <mark class="acro">digital down-conversion (DDC)</mark> | 2 channels (<mark class="acro">in-phase (I) and quadrature (Q)</mark>) × 24 bits × 192 000 samples/s | **9.22 megabits per second** |
| Reduction | 1.72 Gbit/s ÷ 9.22 Mbit/s | **about 187×** fewer bits |

The 1.72-gigabit stream never leaves board 4. Only the 9.22-megabit stream crosses the barrier. That's why an FPGA sits next to the converter: nothing else in the radio could even accept the raw data, let alone process it.

> **CAUTION:** **OPEN DECISION —** the width and rate of the stream that crosses the barrier are set by the **Interface A** contract, work order step **B3**, which hasn't been written yet. The table uses 24 bits at 192 kHz, the width and rate the interface was originally sized for. **Sample rate is a runtime value in Kestrel's software, never a constant,** so the software survives any outcome. The 9.22 Mbit/s figure would change.

### Why 14 bits can hear more than 86 dB

An ideal converter with <mark class="sym">*b* bits of resolution</mark> (textbooks usually call this *N*; this chapter already uses *N* for the samples in a block) has a <mark class="acro">signal-to-noise ratio (SNR)</mark> set by its quantization, the rounding of each sample to the nearest level:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">SNR<sub>ideal</sub> = 6.02 · <i>b</i> + 1.76 dB &nbsp;&nbsp;⇒&nbsp;&nbsp; 6.02 × 14 + 1.76 = 86.0 dB</p>

**In plain words:** <mark class="sym">SNR<sub>ideal</sub>, the best signal-to-noise ratio a perfect converter could reach</mark>, grows with the bit count. Each extra bit doubles the number of levels, which halves the rounding error and gains about 6 dB. The 1.76 dB is a constant that falls out of the math for a full-scale sine wave. That 86 dB is the ratio of the loudest signal to the rounding noise, **spread across the whole 61.44 MHz** the converter captures.

But you never listen to 61 MHz at once. You listen through a 2.4 kHz filter, and the noise outside that filter is thrown away. The benefit is called **processing gain**:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>G</i><sub>p</sub> = 10 · log<sub>10</sub>( (<i>f</i><sub>s</sub>/2) / <i>B</i> ) = 10 · log<sub>10</sub>( 61 440 000 / 2400 ) = 44.1 dB</p>

**In plain words:** <mark class="sym">*G*<sub>p</sub>, the processing gain</mark>, is how much noise a narrow filter throws away. The quantization noise is spread evenly across the whole captured band, *f*<sub>s</sub>/2 wide. A narrow filter of width *B* collects only the fraction *B* ÷ (*f*<sub>s</sub>/2) of it, here one part in 25 600. In decibels that's 44.1 dB less noise. So in an SSB channel, an ideal 14-bit converter would offer about 86 + 44 = **130 dB**.

> **NOTE:** That 130 dB is an **ideal ceiling, not Kestrel's performance.** Real converters fall short of the ideal formula; the part's datasheet gives its measured value, which Chapter 8 uses. And the true limits of a direct-sampling receiver are usually elsewhere: sample-clock jitter, converter spurs, front-end overload, and phase noise that spreads a strong nearby signal onto a weak one. Kestrel's design target is **~105 dB** of <mark class="acro">reciprocal mixing dynamic range (RMDR)</mark>, matching the Icom IC-7300 Mk2. Decision-audit item 27 records honestly that this is "achievable, not automatic." Chapter 8 explains every one of those limits.

## I and Q in one page

Every signal inside Kestrel's digital side travels as **two** streams of numbers, called **I** (in-phase) and **Q** (quadrature). Here's why.

A single stream of samples can tell you how strong a signal is at each instant, but it can't tell a signal 1 kHz **above** your tuned frequency from one 1 kHz **below** it. Both look identical. That's fatal for single-sideband, where the upper and lower sidebands are different stations.

The fix is to describe the signal the way you'd describe a point going round a circle: by **two** coordinates at once. Any radio signal near <mark class="sym">a center frequency, written *f*<sub>c</sub></mark>, can be written exactly as:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>s</i>(<i>t</i>) = <i>I</i>(<i>t</i>) · cos(2π<i>f</i><sub>c</sub><i>t</i>) − <i>Q</i>(<i>t</i>) · sin(2π<i>f</i><sub>c</sub><i>t</i>)</p>

**In plain words:** <mark class="sym">*s*(*t*), said "s of t," the actual radio voltage at each moment</mark>, where <mark class="sym">*t* is time</mark>. The parentheses mean "depends on": *s*(*t*) is the voltage *at* time *t*, not *s* times *t*. It's made of two copies of the carrier, <mark class="sym">cos, the cosine wave</mark>, and <mark class="sym">sin, the sine wave</mark>, which are the same wave shifted by a quarter cycle (90°, which is what "quadrature" means). <mark class="sym">*I*(*t*), how much of the cosine copy is present at each moment</mark>, and <mark class="sym">*Q*(*t*), how much of the sine copy</mark>, scale them. Inside each wave, <mark class="sym">π, said "pi," about 3.14159</mark>, appears in 2π*f*<sub>c</sub>*t*, which is just how far round its cycle the carrier has turned by time *t*, measured the way mathematicians measure angles. Those two slowly varying amounts carry **all** the information: amplitude, phase, and whether the signal sits above or below *f*<sub>c</sub>. A signal slightly above the center makes the point (*I*, *Q*) turn one way round the circle. A signal slightly below makes it turn the other way. One stream can't show direction of rotation; two can.

That's the whole trick of software-defined radio. Once a signal is expressed as I and Q around your tuned frequency (the **baseband**), filtering, demodulating, and shifting frequency are all arithmetic. Chapter 3 develops this properly, including why it's natural to talk about *negative* frequencies.

## The receive path, antenna to speaker

<figure class="diagram">
<svg viewBox="0 0 760 330" xmlns="http://www.w3.org/2000/svg" width="100%" font-family="Lato, Calibri, sans-serif">
<defs><marker id="a2" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2E6DB4"/></marker></defs>
<text x="10" y="18" font-size="10.5" fill="#8A6A10" font-weight="bold">ANALOG — voltages</text>
<g font-size="9.5" text-anchor="middle">
<rect x="10" y="28" width="92" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="56" y="50" font-weight="bold">① Antenna</text><text x="56" y="64">jack</text>
<rect x="132" y="28" width="92" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="178" y="50" font-weight="bold">② Board 9</text><text x="178" y="64">tuner, bypassed</text>
<rect x="254" y="28" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="306" y="46" font-weight="bold">③ Board 2</text><text x="306" y="60">survival chain</text><text x="306" y="73">+ T/R switch</text>
<rect x="388" y="28" width="92" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="434" y="50" font-weight="bold">④ Board 3</text><text x="434" y="64">band-pass filter</text>
<rect x="510" y="28" width="116" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="568" y="46" font-weight="bold">⑤ Board 4</text><text x="568" y="60">gain / driver /</text><text x="568" y="73">anti-alias filter</text>
<rect x="656" y="28" width="94" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="703" y="50" font-weight="bold">⑥ ADC</text><text x="703" y="64">122.88 MSPS</text>
</g>
<g stroke="#2E6DB4" stroke-width="2" marker-end="url(#a2)"><line x1="102" y1="57" x2="130" y2="57"/><line x1="224" y1="57" x2="252" y2="57"/><line x1="358" y1="57" x2="386" y2="57"/><line x1="480" y1="57" x2="508" y2="57"/><line x1="626" y1="57" x2="654" y2="57"/></g>
<path d="M703,86 L703,118" stroke="#2E6DB4" stroke-width="2" marker-end="url(#a2)"/>
<text x="10" y="132" font-size="10.5" fill="#2E5A8C" font-weight="bold">DIGITAL — numbers</text>
<g font-size="9.5" text-anchor="middle">
<rect x="626" y="122" width="124" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="688" y="140" font-weight="bold">⑦ FPGA</text><text x="688" y="154">digital down-</text><text x="688" y="167">conversion ÷ 640</text>
<rect x="476" y="122" width="104" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="528" y="144" font-weight="bold">⑧ Isolators</text><text x="528" y="158">cross the wall</text>
<rect x="332" y="122" width="104" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="384" y="144" font-weight="bold">⑨ RP2350</text><text x="384" y="158">PIO → SPI</text>
<rect x="150" y="122" width="142" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="221" y="140" font-weight="bold">⑩ CM5 DSP</text><text x="221" y="154">filter · demodulate</text><text x="221" y="167">AGC · noise reduction</text>
<rect x="10" y="122" width="104" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="62" y="144" font-weight="bold">Board 6</text><text x="62" y="158">spectrum, waterfall</text>
</g>
<line x1="604" y1="112" x2="604" y2="190" stroke="#0F2A4A" stroke-width="2.5" stroke-dasharray="7,4"/>
<g stroke="#2E6DB4" stroke-width="2" marker-end="url(#a2)"><line x1="626" y1="151" x2="582" y2="151"/><line x1="476" y1="151" x2="438" y2="151"/><line x1="332" y1="151" x2="294" y2="151"/><line x1="150" y1="151" x2="116" y2="151"/></g>
<path d="M221,180 L221,226" stroke="#2E6DB4" stroke-width="2" marker-end="url(#a2)"/>
<text x="10" y="222" font-size="10.5" fill="#2E5A8C" font-weight="bold">AUDIO — back across the wall</text>
<g font-size="9.5" text-anchor="middle">
<rect x="150" y="228" width="142" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="221" y="250" font-weight="bold">⑪ RP2350</text><text x="221" y="264">audio samples out</text>
<rect x="332" y="228" width="104" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="384" y="250" font-weight="bold">⑫ Isolators</text><text x="384" y="264">cross back</text>
<rect x="476" y="228" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="528" y="246" font-weight="bold">⑬ Codec DAC</text><text x="528" y="260">NAU88C22</text><text x="528" y="273">48 kHz</text>
<rect x="620" y="228" width="130" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="685" y="246" font-weight="bold">⑭ Class-AB amp</text><text x="685" y="260">speaker or</text><text x="685" y="273">headphones</text>
</g>
<line x1="456" y1="218" x2="456" y2="296" stroke="#0F2A4A" stroke-width="2.5" stroke-dasharray="7,4"/>
<g stroke="#2E6DB4" stroke-width="2" marker-end="url(#a2)"><line x1="292" y1="257" x2="330" y2="257"/><line x1="436" y1="257" x2="474" y2="257"/><line x1="580" y1="257" x2="618" y2="257"/></g>
<text x="380" y="318" font-size="10" text-anchor="middle" fill="#0F2A4A">dashed lines = the isolation barrier</text>
</svg>
<figcaption>Figure 1.3 — The receive path. The signal is analog through step ⑥, numbers from step ⑦ to step ⑪, and analog again from step ⑬. It crosses the isolation barrier twice: once inbound as I/Q, once outbound as audio.</figcaption>
</figure>

Follow a real signal, a station on 14.200 MHz (20 meters) arriving at S9, −73 dBm, through each step.

**① The antenna jack.** The signal arrives as a voltage of about 50 µV across 50 ohms. Everything connected to this jack must also survive what an antenna can deliver that *isn't* a signal: static charge from wind and snow, and nearby lightning. → *Chapter 4.*

**② Board 9, the antenna tuner, in bypass.** Board 9 sits between board 2 and the antenna jack. On receive it's normally **bypassed** by a relay, which is also its fail-safe state, so the signal passes straight through. The tuner does its real work on transmit (see ⑩ on the transmit path below). → *Chapter 21.*

**③ Board 2, the survival chain and the T/R switch.** Before anything delicate, the signal passes the **antenna-port survival chain** (feature R6): a high-value bleed resistor that drains static charge, a gas-discharge tube that fires on lightning-level surges, and a diode limiter that clamps anything above about +10 dBm so it can't reach the receiver. Then the **transmit/receive switch** routes the antenna to the receive path. Kestrel's switch is a hybrid (feature T6): relays handle band and antenna selection, while **PIN diodes**, semiconductor RF switches with no moving parts, switch the receive path in microseconds. That speed is what allows <mark class="acro">full break-in Morse operation (QSK)</mark> — QSK is its Q-code, not an abbreviation — hearing the band between your own dots and dashes. → *Chapter 5.*

> **CAUTION:** **OPEN DECISION —** the survival chain's topology is specified but not final (feature R6, "topology open"). And one board 2 fact needs verifying against Bill's own schematic: the Board Book describes **six** low-pass filter sections, but Bill's published Gerber files for the filter board are named **"11band."** Chapter 5 resolves both from the source documents before explaining them.

**④ Board 3, the band-pass preselector.** A bank of band-pass filters, each passing one band group, selected electronically by an MCP23017 input/output expander switching MASWSS0179 RF switches. For our 14.2 MHz signal, the 20-meter filter passes it with little loss, while strong signals on other bands, and FM broadcast above, are attenuated. For a direct-sampling receiver this does two jobs: it keeps the converter from being overloaded by the total power of every signal on the air, and it's the first line of defense against aliasing. → *Chapter 6.*

**⑤ Board 4's analog front end.** Before the converter, the signal passes whatever gain or attenuation board 4 uses to place the signal level correctly for the converter, a driver circuit that turns the single-ended signal into the balanced (differential) form the ADC's input wants, and the **anti-alias filter**, which must pass 54 MHz and reject everything above 61.44 MHz (Figure 1.2). → *Chapter 7.*

> **CAUTION:** **OPEN DECISION —** the gain/attenuation stage ahead of the converter, and whether an additional preselector stage lives on board 4, are settled at the **board 4 detail pass (Stage C)**. Decision-audit item 27 notes that a preselector stage "buys more dynamic range than bit depth does."

**⑥ The ADC.** The analog-to-digital converter measures the voltage 122.88 million times a second, turning the **entire** 0–61.44 MHz spectrum into a stream of 14-bit numbers, clocked by the Abracon 122.88 MHz oscillator. The clock's steadiness matters enormously: timing jitter in the sample instants turns directly into noise, worst at the highest frequencies. The ABLNO part was chosen for under 50 femtoseconds of typical jitter. Our 14.2 MHz station is now one component of a 1.72-gigabit-per-second stream. → *Chapter 8.*

> **CAUTION:** **OPEN DECISION —** the converter part. The **AD9445BSVZ-125** (14-bit, 125 MSPS) is the currently named part. Since the owner accepted fab-house assembly, the AD9255 and 16-bit parts such as the LTC2208 and AD9467 are live candidates on merit (decision-audit item 27, amended). The LTC2208's lifecycle status still needs a direct check. Settled at the **board 4 detail pass**.

**⑦ The FPGA: digital down-conversion.** The FPGA (a Lattice ECP5 LFE5U-45F is the planned device) does what an analog mixer and filters used to do, as arithmetic, 122.88 million times a second. A **numerically controlled oscillator** generates a perfect digital sine and cosine at exactly 14.200 000 MHz. Multiplying the samples by them shifts the station down to **zero hertz**, producing I and Q. Chains of decimating filters then remove everything outside the wanted bandwidth and keep only one sample in 640, bringing the rate down to 192 kHz. The gateware is **ported, not authored**, from the <mark class="acro">Open High Performance Software Defined Radio (OpenHPSDR)</mark> firmware published by <mark class="acro">Tucson Amateur Packet Radio (TAPR)</mark> (decision-audit item 27, condition (a)), the design that runs the openHPSDR Hermes transceiver. Because it's all arithmetic, the FPGA can run **several** down-converters on the same capture at once, which is how multi-slice reception (R11) works. → *Chapter 9.*

**⑧ The isolators: crossing the wall.** The I/Q numbers now cross the **isolation barrier** through digital isolator chips. These carry digital signals across a gap using magnetic or capacitive coupling, with **no electrical connection**. The receive side's ground and the computer's ground never touch, so the CM5's electrical noise can't flow back into the antenna circuits. Only digital signals cross; nothing analog ever does. This is the project's single biggest <mark class="acro">electromagnetic compatibility (EMC)</mark> protection. → *Chapter 10.*

> **CAUTION:** **OPEN DECISION —** the barrier's channel plan and clock framing were designed when board 4 carried a PCM1804 audio-class converter. With the FPGA now sourcing the stream, the isolator channels, their clocks, and the handling of the reserved second-receiver channel (`SD_RX2`, now wanted by three features: the second receiver (R7), the noise-reference antenna (R12), and transmit predistortion (T19)) are re-derived at work order steps **B1**, the whole-radio interconnect map, and **B3**, the Interface A contract.

**⑨ The RP2350.** On board 5, the RP2350's PIO blocks clock the incoming stream in hardware, frame it into blocks, and pass it to the CM5 over **Interface B**, a <mark class="acro">serial peripheral interface (SPI)</mark> link, with control messages on a separate <mark class="acro">universal asynchronous receiver-transmitter (UART)</mark>, a simple serial port. → *Chapter 11.*

> **NOTE:** Interface B's numbers, **SPI at 62.5 MHz, 2048-sample blocks, and UART at 921 600 baud**, are *proposed* rather than ratified (decision-audit item 12). Stage A's measurements turn them into fixed layout constraints.

**⑩ The CM5: the receive DSP chain.** The CM5 does the listening mathematics, ported from Phoenix, the T41's firmware (feature R10): filtering to your chosen bandwidth, **demodulating** (turning the I/Q signal back into audio, for SSB, <mark class="acro">continuous wave (CW)</mark> Morse, <mark class="acro">amplitude modulation (AM)</mark>, or FM), <mark class="acro">**automatic gain control (AGC)**</mark> so loud and soft stations come out at similar volume, noise reduction, and notch filters (including the multi-tone auto-notch, feature D17). In parallel, a <mark class="acro">fast Fourier transform (FFT)</mark> turns blocks of samples into the spectrum and waterfall painted on board 6's display. If a transform spans one 2048-sample block at 192 kHz, each FFT bin is 192 000 ÷ 2048 = **93.75 Hz** wide; the display's actual transform size is a Chapter 13 detail. All of this runs on a <mark class="acro">central processing unit (CPU)</mark> core isolated from everything else, with real-time scheduling and memory locked so it can never be swapped out. → *Chapters 12 and 13.*

**⑪–⑫ Audio back across the wall.** The finished audio, resampled to the codec's 48 kHz, returns to the RP2350 and crosses the isolators back to the analog side. → *Chapter 14.*

**⑬ The codec's DAC.** A Nuvoton **NAU88C22** codec on board 4 converts the audio numbers to voltages. The same chip handles the microphone on transmit and the rear DATA jack's audio pair, so one part covers every analog audio function (isolation-barrier review). → *Chapter 14.*

**⑭ The speaker amplifier.** A **class-AB** amplifier (LM4871 class) drives the internal speaker, and the codec drives the headphones directly. Class-AB was chosen over the more efficient class-D **on purpose**. A class-D amplifier is a switching power converter, and a switching converter feeding an unshielded speaker coil inside a receiver is "a birdie generator with a wire antenna" (Strategy). The speaker is muted during transmit and when headphones are plugged in. The station on 14.200 MHz is now sound. → *Chapter 14.*

## The transmit path, microphone to antenna

<figure class="diagram">
<svg viewBox="0 0 760 330" xmlns="http://www.w3.org/2000/svg" width="100%" font-family="Lato, Calibri, sans-serif">
<defs><marker id="a3" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#B8860B"/></marker></defs>
<text x="10" y="18" font-size="10.5" fill="#8A6A10" font-weight="bold">VOICE IN</text>
<g font-size="9.5" text-anchor="middle">
<rect x="10" y="28" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="62" y="50" font-weight="bold">① Microphone</text><text x="62" y="64">or keyer paddle</text>
<rect x="144" y="28" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="196" y="50" font-weight="bold">② Codec ADC</text><text x="196" y="64">NAU88C22</text>
<rect x="298" y="28" width="104" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="350" y="50" font-weight="bold">③ Isolators</text><text x="350" y="64">+ RP2350</text>
<rect x="432" y="28" width="156" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="510" y="46" font-weight="bold">④ CM5</text><text x="510" y="60">speech processing</text><text x="510" y="73">modulation → I/Q</text>
</g>
<line x1="273" y1="20" x2="273" y2="96" stroke="#0F2A4A" stroke-width="2.5" stroke-dasharray="7,4"/>
<g stroke="#B8860B" stroke-width="2" marker-end="url(#a3)"><line x1="114" y1="57" x2="142" y2="57"/><line x1="248" y1="57" x2="296" y2="57"/><line x1="402" y1="57" x2="430" y2="57"/></g>
<path d="M588,57 L700,57 L700,118" stroke="#B8860B" stroke-width="2" fill="none" marker-end="url(#a3)"/>
<text x="10" y="132" font-size="10.5" fill="#8A6A10" font-weight="bold">BACK TO RADIO FREQUENCY</text>
<g font-size="9.5" text-anchor="middle">
<rect x="636" y="122" width="114" height="58" rx="6" fill="#E7F0FA" stroke="#2E6DB4"/><text x="693" y="144" font-weight="bold">⑤ RP2350</text><text x="693" y="158">+ isolators</text>
<rect x="470" y="122" width="126" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="533" y="140" font-weight="bold">⑥ FPGA</text><text x="533" y="154">digital up-</text><text x="533" y="167">conversion</text>
<rect x="320" y="122" width="110" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="375" y="144" font-weight="bold">⑦ DAC</text><text x="375" y="158">AD9744</text>
<rect x="160" y="122" width="120" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="220" y="140" font-weight="bold">⑧ Filter +</text><text x="220" y="154">exciter gain</text><text x="220" y="167">≈ 1 W</text>
</g>
<line x1="615" y1="112" x2="615" y2="190" stroke="#0F2A4A" stroke-width="2.5" stroke-dasharray="7,4"/>
<g stroke="#B8860B" stroke-width="2" marker-end="url(#a3)"><line x1="636" y1="151" x2="598" y2="151"/><line x1="470" y1="151" x2="432" y2="151"/><line x1="320" y1="151" x2="282" y2="151"/></g>
<path d="M160,151 L62,151 L62,226" stroke="#B8860B" stroke-width="2" fill="none" marker-end="url(#a3)"/>
<text x="84" y="222" font-size="10.5" fill="#8A6A10" font-weight="bold">POWER, FILTERING, MATCHING</text>
<g font-size="9.5" text-anchor="middle">
<rect x="10" y="228" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="62" y="246" font-weight="bold">⑨ Board 1</text><text x="62" y="260">PA: 1 W →</text><text x="62" y="273">100 W</text>
<rect x="150" y="228" width="140" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="220" y="246" font-weight="bold">⑩ Board 2</text><text x="220" y="260">LPF · coupler · SWR</text><text x="220" y="273">T/R · T19 tap</text>
<rect x="326" y="228" width="110" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="381" y="250" font-weight="bold">⑪ Board 9</text><text x="381" y="264">matches antenna</text>
<rect x="472" y="228" width="104" height="58" rx="6" fill="#FFF4D6" stroke="#B8860B"/><text x="524" y="250" font-weight="bold">⑫ Antenna</text><text x="524" y="264">+50 dBm leaves</text>
</g>
<g stroke="#B8860B" stroke-width="2" marker-end="url(#a3)"><line x1="114" y1="257" x2="148" y2="257"/><line x1="290" y1="257" x2="324" y2="257"/><line x1="436" y1="257" x2="470" y2="257"/></g>
<path d="M220,288 L220,310 L560,310 L560,186" stroke="#B8860B" stroke-width="1.5" stroke-dasharray="4,3" fill="none" marker-end="url(#a3)"/>
<text x="390" y="304" font-size="9.5" text-anchor="middle" fill="#8A6A10">T19 predistortion: PA output sampled, fed back to board 4</text>
</svg>
<figcaption>Figure 1.4 — The transmit path. Voice becomes numbers at step ②, crosses to the CM5, returns across the barrier as I/Q, becomes a radio wave again at step ⑦, and is amplified, filtered, measured, and matched on its way out. The dashed path is transmit predistortion (T19).</figcaption>
</figure>

Now follow your voice out, on the same 14.200 MHz frequency, upper sideband.

**① The microphone, or the keyer.** Your voice is a voltage of a few millivolts. For Morse code the input is instead a paddle, and here the determinism boundary shows itself immediately: the **iambic keyer runs on the RP2350**, not the CM5, because the timing of dots and dashes is exactly the kind of worst-case-sensitive job Linux can't guarantee. → *Chapters 16 and 17.*

**② The codec's ADC.** The same NAU88C22 that drove the speaker now digitizes the microphone, supplying the microphone's bias voltage and programmable gain, at 48 kHz. A software-selected input switch inside the codec lets the rear DATA jack's audio feed in instead, for digital modes run from an external computer. → *Chapter 16.*

**③ Across the wall to the RP2350.** The audio samples cross the isolators to the RP2350 and on to the CM5.

**④ The CM5: speech processing and modulation.** The CM5 shapes the audio, with equalization and compression so your average power is higher without distortion, and then **generates the modulated signal as I/Q numbers**. For single sideband, it produces I and Q streams whose rotation contains only the upper sideband, so the lower sideband is **never created**, rather than filtered away afterward. For digital modes the software on the CM5 can generate the audio itself (feature D1, WSJT-X, fldigi, and others running on the radio), or a computer can supply it over <mark class="acro">Universal Serial Bus (USB)</mark> audio (feature D2). → *Chapter 17.*

**⑤ Back to the RP2350 and across the wall.** The transmit I/Q crosses back to the analog side toward board 4.

**⑥ The FPGA: digital up-conversion.** The inverse of receive. Interpolating filters raise the sample rate back up, inserting new samples smoothly, and a numerically controlled oscillator shifts the baseband I/Q up to exactly 14.200 000 MHz, **as numbers**. There's no analog mixer, and so none of the analog mixer's classic errors: no carrier leak from an imperfectly balanced mixer, and no unwanted opposite sideband from mismatched analog I and Q paths. This is <mark class="acro">**direct up-conversion (DUC)**</mark>, decided with direct sampling in decision-audit item 27. It retires two calibrations Phoenix needs, `TransmitIQCalSm` and `TransmitCarrierCalSm`. → *Chapter 18.*

**⑦ The DAC.** An Analog Devices **AD9744** (14-bit, rated to 210 MSPS) turns those numbers into a real radio-frequency voltage. A DAC's output isn't only the wanted signal: it also contains **images**, mirror copies of the signal around multiples of its sample rate, the transmit-side twin of receive aliasing. → *Chapter 18.*

> **CAUTION:** **OPEN DECISION —** the DAC's clock rate, and whether the two Si5351 synthesizers are still needed at all now that there is no analog local oscillator on receive *or* transmit (gap G17, the open question of whether the synthesizers are still needed). The FPGA can derive the DAC clock, codec master clock, and interface clocks from the same 122.88 MHz domain, as Hermes does. Settled at the **board 4 detail pass**.

**⑧ Reconstruction filter and exciter gain.** A **reconstruction filter** removes the DAC's images, and gain stages bring the clean signal up to the power amplifier's drive level, roughly a watt (+30 dBm). → *Chapter 18.*

**⑨ Board 1, the power amplifier.** Two Mitsubishi **RD70HVF1C** transistors in **push-pull**, running directly from 13.8 V, raise the signal by about 20 dB, from 1 W to 100 W. In push-pull, each transistor handles one half of the waveform, which cancels the even-order harmonics. Their bias, the small standing current that keeps them linear, is **a number set by the RP2350** per transistor and compensated for temperature (feature T3), not a trimmer turned by hand. At roughly 50% efficiency, 100 W out means about **200 W drawn from the supply and 100 W turned into heat**, around 14.5 A for the PA alone. That's why board 1 bolts flat to a heatsink with forced air, and why the RP2350 folds power back **100 → 50 → 25 W** as it heats (feature T10, thermal foldback). → *Chapter 19.*

**⑩ Board 2 on transmit: filters, measurement, and the tap.** Every amplifier produces **harmonics**, copies of the signal at 2×, 3×, and higher multiples of the frequency. At 14.2 MHz, the second harmonic lands at 28.4 MHz, in the 10-meter band. Board 2's relay-selected **low-pass filters** remove them to meet the legal spurious-emission limits (−43 dB on HF, −60 dB on 6 meters; `fcc-compliance-test-plan.md`). Then a **directional coupler** samples forward and reflected power separately, giving the SWR for the meter, the <mark class="acro">automatic level control (ALC)</mark>, and the RP2350's protection trip (feature T5, power and SWR measurement). On Kestrel's own **board 2 annex**, a separate fixed tap takes a precisely attenuated copy of the output for **transmit predistortion** (feature T19; its tap placement is decision-audit item 28, and its written contract is work order step B1a). → *Chapters 20 and 22.*

**⑪ Board 9, the antenna tuner.** If the antenna isn't a good 50-ohm load, board 9 inserts inductance and capacitance, as a **relay-switched L-network** with binary-weighted banks, until the reflected power falls. It guarantees a 3:1 matching range at full power (feature A1, the internal antenna tuner). The CM5 runs the tuning search and remembers the answer per frequency. The RP2350 **gates** the relay actuation: relays never switch above a power threshold the RP2350 enforces (feature A3, RP2350-gated relay switching). → *Chapter 21.*

**⑫ The antenna.** One hundred watts, +50 dBm, leaves the connector.

**The loop that closes it: predistortion.** No power amplifier is perfectly linear. Near its limits, it squashes peaks and creates distortion products right beside your signal, where no filter can remove them. **Transmit predistortion** (T19) measures what actually left the amplifier through the board 2 annex tap, digitizes it through the second receiver's front end, compares it with what the CM5 *meant* to send, and **pre-distorts the I/Q** in the opposite direction so the amplifier's own distortion cancels it. The technique, known as PureSignal in openHPSDR radios, has been independently measured at over 30 dB of intermodulation improvement (`rev-b-front-end-review.md` §5). → *Chapter 22.*

## Changing over: receive to transmit and back

Switching between receive and transmit is the single most dangerous moment in the radio's life, and it's owned entirely by the **RP2350's dedicated second core**, which runs nothing else (features T8, the transmit/receive sequencer, and T9, its 38-microsecond timing guarantee).

<figure class="diagram">
<svg viewBox="0 0 760 270" xmlns="http://www.w3.org/2000/svg" width="100%" font-family="Lato, Calibri, sans-serif">
<g font-size="10" text-anchor="end" fill="#0F2A4A">
<text x="150" y="44">Key (operator)</text><text x="150" y="84">External amp key</text><text x="150" y="124">T/R relay</text><text x="150" y="164">PA bias</text><text x="150" y="204">RF output</text></g>
<g stroke="#0F2A4A" stroke-width="2" fill="none">
<path d="M160,48 L220,48 L220,30 L560,30 L560,48 L740,48"/>
<path d="M160,88 L240,88 L240,70 L640,70 L640,88 L740,88"/>
<path d="M160,128 L280,128 L300,110 L610,110 L610,128 L740,128"/>
<path d="M160,168 L360,168 L360,150 L560,150 L580,168 L740,168"/>
</g>
<rect x="400" y="186" width="156" height="22" fill="#FFF4D6" stroke="#B8860B"/>
<line x1="160" y1="208" x2="400" y2="208" stroke="#0F2A4A" stroke-width="2"/><line x1="556" y1="208" x2="740" y2="208" stroke="#0F2A4A" stroke-width="2"/>
<text x="478" y="201" font-size="9.5" text-anchor="middle">RF present</text>
<rect x="280" y="104" width="22" height="30" fill="#E7F0FA" opacity="0.7"/>
<text x="291" y="100" font-size="8.5" text-anchor="middle" fill="#2E5A8C">settle</text>
<g stroke="#6B7A8F" stroke-dasharray="3,3"><line x1="220" y1="22" x2="220" y2="228"/><line x1="560" y1="22" x2="560" y2="228"/></g>
<text x="220" y="244" font-size="10" text-anchor="middle">key down</text><text x="560" y="244" font-size="10" text-anchor="middle">key up</text>
<text x="310" y="262" font-size="10" text-anchor="middle" fill="#0F2A4A">on: amp key → relay → settle → bias → RF</text>
<text x="620" y="262" font-size="10" text-anchor="middle" fill="#0F2A4A">off: RF → bias → relay → amp key</text>
</svg>
<figcaption>Figure 1.5 — The transmit/receive sequence (order only; not to time scale). Every step on the way in has a mirror step on the way out, in reverse order, so power is never present while a relay is moving. The external amplifier's key line is asserted first and released last (feature T16).</figcaption>
</figure>

The rule behind the diagram: **power is never applied to a path that's still switching.**

- **Key down:** the external amplifier's key line asserts first, then the T/R relay moves and **settles** (a relay's contacts bounce for a short time after moving), then the PA bias turns on, then RF is permitted.
- **Key up:** exactly the reverse. RF stops, bias drops, the relay returns to receive, and the amplifier key releases last.
- **In full break-in (QSK)**, the relays stay put and the PIN diodes mute and unmute the receive path between every Morse element, silently (feature T7, full and semi break-in).
- **The worst case from key down to RF is 38 µs**, and it's unaffected by anything Linux is doing (T9).

Protection runs on the same core. If the SWR, the amplifier current, or the temperature goes beyond its limit, the **hardware trip latch** removes drive and stays latched **even if the CM5 has crashed**, and it can be cleared only at the radio itself (feature T11, the hardware trip latch). The instant a trip fires, the **fault black box** (feature W18) freezes a rolling record of SWR, temperature, current, bias, and trip flags, so the cause can be read afterward instead of guessed.

## Where every planned feature lives

Every committed feature has a home on the signal path. This table is the index; later chapters explain each one in full.

| Where | Feature | What it does | Chapter |
|---|---|---|---|
| Board 4 → CM5 | **R9** Direct sampling | The receiver architecture itself | 8, 9 |
| CM5 | **R10** Receive DSP chain | Filtering, demodulation, AGC, noise reduction, notch | 13 |
| CM5 | **D17** Multi-tone auto-notch | Suppresses several interfering carriers at once | 13 |
| Board 4 → CM5 | **R11** Multi-slice reception | Several independent receivers from one wideband capture | 15 |
| Board 4 → CM5 | **R13** Contest SO2V | <mark class="acro">Single operator, two VFOs (SO2V)</mark>: two <mark class="acro">variable-frequency oscillators (VFOs)</mark> — independent tuning dials — on one antenna, built on multi-slice | 15 |
| Board 4 | **R7** Second receiver | A second antenna path for diversity and noise-cancelling | 15 |
| Board 4 → CM5 | **R12** Noise-reference antenna | A small "noise antenna" feeding an adaptive canceller | 15 |
| CM5 memory | **R8** Time machine | About 90 minutes of I/Q kept in <mark class="acro">random-access memory (RAM)</mark>: scroll back and decode | 15 |
| CM5 | **D18** Band-opening predictor | Learns local propagation patterns from the radio's own history | 15 |
| CM5 | **D1 / D2** Digital modes | WSJT-X, fldigi, and others on the radio; USB audio and serial to a computer | 17, 26 |
| Board 4 | **T14** Direct up-conversion | The exciter itself | 18 |
| Board 1 + RP2350 | **T3** Digital PA bias | Bias as a number, per transistor, temperature-compensated | 19 |
| RP2350 | **T10** Thermal foldback | 100 → 50 → 25 W as the PA heats | 19 |
| Board 2 | **T5** Power and SWR measurement | Forward and reflected power, feeding meter, ALC, and protection | 20 |
| Board 2 annex → board 4 | **T19** Transmit predistortion | Cancels PA distortion using a sample of its own output | 22 |
| Board 9 | **A1** Internal antenna tuner | Automatic 3:1 matching at 100 W | 21 |
| Firmware | **A4** External tuner mode | Locks out board 9; the TUNE key fires a low-power carrier for an external tuner | 21 |
| Board 2 + CM5 | **A8** Swept SWR analyzer | A full SWR-versus-frequency plot on the display | 21 |
| RP2350 core 1 | **T7, T8, T9** Break-in and sequencing | QSK and semi break-in; the safe changeover | 5, 23 |
| RP2350 | **T11** Hardware trip latch | Protection that works with the CM5 crashed | 23 |
| RP2350 | **W18** Fault black box | Records what led up to a trip | 23 |
| Board 5 + CM5 | **T17** Digital amplifier control | A real two-way link to an external amplifier, still compatible with a plain key line | 26 |
| Exciter + RP2350 | **T18** Engineering mode | Built-in low-power test signals for bring-up and self-check | 30 |
| CM5 | **T15** Power calibration | Per-band power calibration | 30 |
| CM5 | **N9** Secure remote operation | Encrypted, authenticated network control | 26 |
| CM5 | **U14** Voice control | Local wake-word voice commands, with a hardware mute switch | 26 |
| CM5 + RP2350 | **P17** Signed firmware updates | Updates that can't be forged or corrupted | 29 |
| Boards 7, 5, 8 | **F3, F5, F6** Front panel | Illuminated encoders; the RP2350 owns the panel bus; a power button that works when everything else is off | 25 |

## What is still open

This chapter describes the radio as decided on 2026-09-15. These open decisions touch the signal path; each is settled at the step shown.

| Open decision | Affects | Settled at |
|---|---|---|
| ADC part: AD9445 named; AD9255, LTC2208, AD9467 candidates | Receive dynamic range, power draw | Board 4 detail pass (Stage C) |
| Gain/attenuation and any extra preselector ahead of the ADC | Receive overload and sensitivity | Board 4 detail pass |
| DAC clock rate; whether the Si5351s survive (G17) | Transmit spectral purity; clock plan | Board 4 detail pass |
| Interface A width, rate, and channel list; the `SD_RX2` contention among R7, R12, and T19 | What crosses the barrier | Work order B3 |
| Isolation barrier channel and clock plan | The barrier itself | Work order B1, B3 |
| Interface B numbers (proposed, not ratified) | CM5 ↔ RP2350 link | Stage A measurements |
| RP2350B with external flash, or RP2354B with flash inside | Board 5 | Work order B2 |
| Board 2's filter count and survival-chain topology | Board 2 | Verified from Bill's schematic before Chapter 5 |

## What to measure, and what it tells you

At the whole-radio level, you don't measure individual parts. You measure **whether the signal is right at the boundaries between stages**, and use that to find which stage is wrong. The exact test points and expected readings come from each board's **predicted-values bring-up sheet** (work order, verification layer 10). This chapter gives the method, and every later chapter adds that stage's specifics.

**End-to-end receive check: the S9 test.** Feed a known signal of −73 dBm (S9) at, say, 14.200 MHz into the antenna jack from a calibrated signal source, and read Kestrel's S-meter. It should read **S9**. Each 6 dB less should drop it one S-unit, per IARU Region 1 R.1. This single test exercises every receive stage from ① to ⑩ at once. If it's right, the receive chain is very likely healthy. If it's wrong, the fault is somewhere in the chain, and the method below finds it.

**Noise-floor check.** Replace the antenna with a 50-ohm terminator and watch the displayed noise floor. It should sit at a stable level, with no spikes or "birdies." Spikes that are present with the terminator attached are made **inside the radio**, usually by leakage of digital or switching noise across the barrier. Spikes that appear only with the antenna connected are **outside** signals.

**End-to-end transmit check.** Using the built-in engineering-mode test signal (T18) at low power, into a dummy load, observe the output **through a power tap and attenuator**, never directly, on the tinySA-class analyzer. Check the fundamental's level and that the harmonics are below the legal limits.

> **CAUTION:** **Never connect a spectrum analyzer or signal generator directly to the antenna jack when there is any possibility of transmitting.** Kestrel's transmitter delivers +50 dBm, far beyond what bench instruments survive. Always go through the power tap and attenuator described in `fcc-compliance-test-plan.md` (test-equipment item E4 in that plan, not feature E4), and treat every RF output as live until the radio is proven to be in receive.

## Troubleshooting

Kestrel's receive path has **fourteen** stages and its transmit path **twelve**. Testing them one at a time from the start is slow. Instead, **split the chain in half**: measure at the middle, which tells you which half holds the fault, then split that half, and so on. The number of measurements needed is:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">tests ≈ ⌈ log<sub>2</sub>(<i>m</i>) ⌉ &nbsp;&nbsp;⇒&nbsp;&nbsp; ⌈ log<sub>2</sub>(14) ⌉ = 4</p>

**In plain words:** <mark class="sym">≈ means "approximately equal to"</mark>, and <mark class="sym">*m* is the number of stages that could be at fault</mark> (14 here; the letter is *m* because *N* already means something else in this chapter). Each measurement halves that number. <mark class="sym">log<sub>2</sub>, the base-2 logarithm</mark>, counts how many halvings it takes to get down to one, and <mark class="sym">the corner brackets ⌈ ⌉ mean "round up"</mark>. Fourteen suspects need at most four well-chosen measurements, not fourteen. The natural halfway points in Kestrel are the **isolation barrier** (are the numbers arriving?) and the **ADC input** (is the analog signal right?).

| Symptom | Likely area | What to check first |
|---|---|---|
| No receive at all, display and controls normal | Anywhere from ① to ⑨ | Is the spectrum display alive? A live waterfall with no signals means the fault is **before** the ADC (antenna path, T/R switch, board 3 filter selection). A frozen or blank waterfall means the fault is **after** it (FPGA, barrier, RP2350, Interface B) |
| Waterfall shows signals but no audio | ⑩ to ⑭ | Headphones: if headphones work, the speaker amplifier or its mute is at fault. If neither works, the audio is not crossing back (⑪–⑬) |
| Signals present but weak on one band only | Board 3 or board 2 filter for that band | That band's filter selection, since all other bands share everything downstream |
| Strong unexplained signals on 17, 15, 12, or 10 m | Aliasing | FM broadcast folding through a missing or damaged anti-alias or preselector filter (Figure 1.2) |
| Spikes on the waterfall with a terminator on the antenna jack | Internal noise | Barrier integrity and switching-converter frequencies, not the antenna |
| Audio clicks at regular or random intervals | CM5 missing block deadlines | The real-time configuration from Stage A: core isolation, scheduling priority, memory locking |
| Low power out, all bands | ⑥ to ⑨ | Engineering-mode signal at the DAC output first. Present there → the fault is in gain stages or the PA. Absent → FPGA or the stream across the barrier |
| Power folds back quickly | Board 1 thermal | Heatsink contact and fan (T10 is doing its job; find why the PA is hot) |
| Trip latch fires | SWR, current, or temperature | Read the fault black box (W18) **before** clearing the latch; the record says which limit fired and what led up to it |
| Harmonics above the limit | Board 2 LPF | Filter selection for that band first, then the filter itself |

## Check yourself

1. Why does the T/R sequencer belong to the RP2350 and not the CM5, even though the CM5 is far more powerful? What would go wrong otherwise?
2. Kestrel samples at 122.88 MHz. What is the highest frequency it can represent, and why must a signal at 90 MHz never reach the converter? Where would it appear?
3. An S9 signal is −73 dBm and Kestrel transmits +50 dBm. How many decibels apart are they, and what does that number imply about the T/R switch?
4. A 14-bit converter's ideal signal-to-noise ratio is 86 dB, yet an SSB receiver built on it can exceed 100 dB. Explain where the extra comes from, and name two things that really limit it.
5. Why does the radio carry every signal as two streams, I and Q, instead of one?
6. On transmit, direct up-conversion retires two calibrations Phoenix needs. What analog errors did those calibrations correct, and why can't those errors occur when the up-conversion is done in the FPGA?
7. The waterfall shows signals but there is no audio, and headphones are also silent. Which stages are suspects, and which are cleared?
8. Why is the speaker amplifier class-AB instead of the more efficient class-D?

## Sources for this chapter

- `docs/internal/design/decision-audit.md` — items 4, 12, 19, 26, 27, 28
- `docs/internal/design/kestrel-work-order.md` — Stage A gate; B1, B1a, B2, B3; verification stack
- `docs/internal/reference/kestrel-master-feature-inventory.md` — every feature code cited
- `docs/internal/design/rev-b-front-end-review.md` — direct-sampling front end; 122.88 MHz sample clock (§2b); predistortion (§5)
- `docs/internal/design/isolation-barrier-review.md` — barrier topology; NAU88C22 selection
- `docs/internal/design/kestrel-strategy.md` — determinism boundary; class-AB speaker amplifier; buildability
- `docs/internal/design/kestrel-board-book.md` — board-level signal chain
- `docs/internal/design/board1-pa-design.md` — RD70HVF1C push-pull PA
- `docs/internal/design/power-part-selection.md` — power conversion
- `docs/internal/design/fcc-compliance-test-plan.md` — spurious-emission limits; power tap (E4)
- `hardware/k9hz-board-order.md`, `hardware/vendor-gerbers/README.md` — bought boards; filter-count discrepancy
- `CLAUDE.md` — the load-bearing architectural rule and its block budget
- IARU Region 1 Technical Recommendation R.1 — S-meter calibration (S9 on HF = −73 dBm; 6 dB per S-unit)
- Worked numbers in this chapter were computed and checked independently on 2026-09-15.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.4 | 2026-09-15 | Reference-code key added (feature, gap, decision, work-order, and test-equipment codes explained before first use); every specific code now named in words at first mention; test-equipment E4 disambiguated from feature E4. |
| 0.3 | 2026-09-15 | Symbol first definitions highlighted and every symbol said in words (new house rule); the letter *N*, which meant three different things, split into *N* (samples), *b* (bits), and *m* (stages); Part 0 pointer added. |
| 0.2 | 2026-09-15 | Acronym first definitions highlighted (new house rule) and missing definitions added; RP2350B decision (item 4) reflected. |
| 0.1 | 2026-09-15 | First edition. |
