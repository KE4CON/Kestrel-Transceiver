# Decibels and Spurious Emissions, From the Ground Up

*Why radio is measured in decibels, what "43 dB below mean power"
physically means, where spurious emissions come from in the first place,
and why a signal twenty-thousand times weaker than your transmitter can
still be heard across a continent. Rigorous throughout, but written in
plain language — the goal is that the numbers in the compliance test plan
stop being ritual and start being obvious. August 2026.*

## In a nutshell

A decibel (dB) is not an amount of anything — it is a **ratio between
two powers, written as a count of tenfold steps**. Ten decibels means
"ten times." Twenty means "ten times ten — a hundred times." Forty-three
means "twenty thousand times." The entire reason radio engineering runs
on decibels is that radio spans ranges no ordinary number line can hold:
between Kestrel's 100 W transmitter and the weakest signal its receiver
can hear lies a factor of about a **million million million** — 
10¹⁸, eighteen zeros — and in decibels that unmanageable number becomes
simply "180 dB." Spurious emissions are the unwanted frequencies every
real transmitter creates alongside the one you asked for — mostly exact
multiples of it, for a beautiful mathematical reason — and the FCC's
limits (−43 dB on HF, −60 dB on 6 m) are ratios: your garbage must be at
least twenty thousand (or a million) times weaker than your signal. The
sobering punchline, worked out below with real numbers: even after being
cut twenty-thousand-fold, a 100 W transmitter's legal-limit spur is
still strong enough to be heard a thousand kilometers away. That is why
the limits exist, and why they are ratios rather than absolute amounts.

## 1. The problem decibels solve

Radio quantities are absurdly mismatched in size. Kestrel transmits
100 watts. Its receiver can detect a signal of about
0.000 000 000 000 000 1 watts — a tenth of a femtowatt. Write those on
the same page and one of them is unreadable; try to do arithmetic with
them and the zeros swallow you.

There are two classic escapes from numbers like this, and radio uses
the second:

1. **Scientific notation** (10⁻¹⁶ W) — compact, but multiplying and
   dividing still means juggling exponents.
2. **Logarithms** — instead of writing the number, write *how many
   tenfold steps* it takes to get there. One hundred is two tenfold
   steps: log(100) = 2. A million is six steps: log(1,000,000) = 6.

A **bel** (after Alexander Graham Bell) is one tenfold step of power.
It turned out to be inconveniently coarse — real engineering constantly
deals in fractions of a step — so the working unit is the **decibel**,
one *tenth* of a bel. Hence the defining formula, stated once and then
never needed again if you internalize the tables below:

> dB = 10 × log₁₀ (P₁ ÷ P₂)

Read it as: *count the tenfold steps between two powers, then multiply
by ten so the steps come in convenient sizes.*

## 2. The only table you need to memorize

Because decibels are logarithms, **multiplying ratios becomes adding
decibels** — that is their entire magic. And because of one numerical
coincidence (10^0.3 ≈ 2), the whole system reduces to two memorized
facts and their combinations:

| Decibels | Power ratio | The way to think of it |
|---|---|---|
| 0 dB | 1× | "the same" |
| 3 dB | 2× | **doubling** — the coincidence that makes everything easy |
| 6 dB | 4× | two doublings |
| 10 dB | 10× | **one tenfold step** |
| 13 dB | 20× | a tenfold step plus a doubling (10 + 3) |
| 20 dB | 100× | two tenfold steps |
| 30 dB | 1,000× | three |
| 43 dB | 20,000× | **the HF spurious limit**: four tenfold steps (10,000×) plus a doubling (43 = 40 + 3) |
| 60 dB | 1,000,000× | **the 6 m spurious limit**: six tenfold steps — a million |
| 90 dB | 10⁹ | a billion |
| 180 dB | 10¹⁸ | transmit-to-receive span of an HF station |

Negative decibels are the same ratios, downward: −3 dB is *half*,
−43 dB is *one twenty-thousandth*.

> **TIP:** Decompose any decibel figure into tens and threes and it
> reads itself. 43 = 10+10+10+10+3 → 10×10×10×10×2 = 20,000. 
> 26 = 10+10+3+3 → 10×10×2×2 = 400. After a week of this, dB values
> stop being numbers and become sizes you can feel.

## 3. The three flavors: dB, dBm, and dBc

This is where most confusion lives, because the same-looking unit is
used three different ways. The suffix tells you **what the ratio is
measured against**.

**Plain dB — a pure ratio, no reference.** "The attenuator has 30 dB of
loss" means output is 1/1,000th of input. It says nothing about how
many watts either side is — only the relationship. Amplifier gain,
filter loss, antenna gain (dBi — relative to an idealized *isotropic*
radiator), and every "X dB below Y" statement are plain ratios.

**dBm — an absolute power, expressed as a ratio to one milliwatt.**
Attach a fixed reference and suddenly the ratio *is* a power level:
0 dBm = 1 mW exactly. Then:

| dBm | Power | In Kestrel's world |
|---|---|---|
| +50 dBm | 100 W | the transmitter (100 W = 100,000 mW = 10⁵ mW → 50 dB above 1 mW) |
| +7 dBm | 5 mW | the HF legal-limit spur (worked in §6) |
| −10 dBm | 100 µW | the 6 m legal-limit spur |
| −20 dBm | 10 µW | the most the tinySA's input should ever see |
| −73 dBm | 50 pW | "S9," the classic strong-signal meter reading |
| −130 dBm | 10⁻¹⁶ W | a weak but perfectly usable CW/FT8 signal |

The huge convenience: chain arithmetic becomes addition. A +50 dBm
transmitter into a −40 dB tap into −50 dB of pads arrives at the
analyzer as 50 − 40 − 50 = **−40 dBm**, done in your head — which is
exactly the calculation the test plan's §3 makes you verify before
every connection.

**dBc — a ratio to *your own carrier*.** The "c" means carrier: −43 dBc
means "43 dB below whatever my transmitter's main output is right now."
This is the natural language of spurious limits, because the rule
scales with you: at 100 W, −43 dBc permits 5 mW of spur; if you ran
1 W, the same −43 dBc would permit only 50 µW. The regulation cares
about the *cleanliness ratio* of your transmitter, not a fixed garbage
allowance.

> **NOTE:** One refinement for completeness: decibels are defined on
> **power**. When a formula uses *voltage* instead, the factor becomes
> 20 × log₁₀ (because power goes as voltage squared, and the square
> comes out of the logarithm as a factor of two). This is why "the
> voltage doubled" is 6 dB, not 3 dB. Every figure in this document and
> the test plan is a power ratio unless it says otherwise.

## 4. Where spurious emissions come from

A transmitter is asked to produce one pure frequency (or one clean,
narrow band of them). Physics declines. The unwanted products fall
into families, and the first family has a genuinely beautiful
explanation.

### 4.1 Harmonics: the price of touching a sine wave

A pure radio signal is a **sine wave** — the one waveform in nature
that contains exactly one frequency. A foundational result of
mathematics (Fourier's theorem) says: *any* periodic waveform that is
**not** a perfect sine wave is exactly equivalent to a sum of sine
waves at **integer multiples** of the original frequency — 2×, 3×, 4×,
and so on. Not approximately: exactly.

Now consider what an efficient power amplifier does. Kestrel's class
AB final (like every 100 W radio's) deliberately lets each transistor
rest during part of every cycle — that is where the ~50% efficiency
comes from, and why the radio doesn't need a 400 W heatsink. But a
transistor that rests part-cycle is *reshaping the wave*. A reshaped
wave is no longer a perfect sine. And by Fourier's theorem, "no longer
a perfect sine" **is the same statement as** "now contains harmonics."

So harmonics are not a defect a sufficiently careful builder could
eliminate at the source — they are the mathematical shadow of
efficiency itself. A 7.1 MHz transmission unavoidably generates energy
at 14.2, 21.3, 28.4 MHz… — which happen to land in *other amateur
bands* and, beyond them, in broadcast and aviation bands. This is why
every transmitter ends in a **low-pass filter** (Kestrel's board 2):
the harmonics are created inescapably, then removed deliberately. The
−43 dBc measurement in test T3 is, concretely, **the low-pass filter's
report card**.

### 4.2 Intermodulation: when two tones make children

Feed an amplifier *two* frequencies at once — which is what a
single-sideband (SSB) voice signal is, thousands of tones — and
nonlinearity does something worse than harmonics: it multiplies the
tones against each other, producing sums and differences like
2f₁ − f₂ that land **just next to** your signal, where no filter can
remove them (they are inside the passband). That is "splatter," the
thing that makes a poorly adjusted station wide. It is governed not by
filters but by *how gently you drive the amplifier* — which is why the
test plan measures two-tone intermodulation (T7) and why the digital
modes discipline (never overdrive, no automatic-level-control
overshoot) exists. The FT8 bands are a shared parking lot fifty hertz
wide per car; intermodulation is opening your door into the next car.

### 4.3 Everything else

- **Mixing products**: a modern radio contains oscillators (Kestrel:
  two Si5351s, a GPS clock, Ethernet clocks…); any nonlinearity
  anywhere can mix them into new frequencies. The clock-plan
  simulation exists precisely to predict where those land.
- **Parasitic oscillations**: an amplifier with high gain and an
  unlucky layout can become an oscillator at some frequency nobody
  chose — often VHF, often intermittent. (This is PA design Q5: the
  RD70HVF1C's generous VHF gain makes stability discipline
  load-bearing.)
- **Broadband noise**: every active device generates a floor of random
  noise across all frequencies; transmitted, it slightly raises the
  noise for everyone nearby. Phase noise — the oscillator's own
  short-term jitter smeared into a skirt around the carrier — is its
  most important species, and is measured in **dBc/Hz**: dB below
  carrier, *normalized to a one-hertz slice of bandwidth* (because the
  skirt is spread out, you quote its density, not a total — the same
  way rainfall is quoted per hour, not per storm). The IC-7300MK2
  benchmark figure in Chapter 3 of the Strategy (−139 dBc/Hz at 1 kHz
  offset) reads: "in each 1 Hz sliver, 1 kHz away from the carrier,
  the oscillator's noise is 10¹³·⁹ — about eight trillion — times
  weaker than the carrier."

## 5. What the FCC limits actually say, and why two numbers

The amateur rules (Part 97, §97.307) set spurious limits as **ratios
to mean power**:

- **Below 30 MHz (the HF bands): every spur ≥ 43 dB below mean
  power** — one twenty-thousandth.
- **30–225 MHz (Kestrel's 6 m band), transmitters over 25 W: ≥ 60 dB
  below** — one millionth. Fifty times stricter.

Why the step change at 30 MHz? Two physical reasons worth
understanding rather than memorizing:

1. **Who lives next door.** The 2nd harmonic of the 6 m band
   (2 × 50–54 MHz = 100–108 MHz) lands squarely in the **FM broadcast
   band**; the neighborhood above that holds aviation and
   public-safety systems. VHF spectrum neighbors are consumer-facing
   and safety-critical, and interference there is immediately noticed
   and reported.
2. **How propagation works up there.** HF signals — and HF harmonics —
   bounce off the ionosphere and disperse over continents, so a spur
   competes with noise from an entire hemisphere. VHF propagation is
   mostly line-of-sight: a spur is a *local* problem, delivered at
   full strength to a nearby victim with very little natural loss. The
   protection has to come from the transmitter, because the path
   won't provide any.

The historical mechanics (these figures harmonize with international
allocations dating to the land-mobile era) matter less than the
takeaway: **the rules are ratios because a dirtier big signal does
proportionally more damage, and the VHF rule is stricter because the
victims are closer and the services touchier.**

## 6. Making the ratios physical: the two worked examples

**Example 1 — what −43 dBc permits, and why it still matters.**
Kestrel at 100 W is +50 dBm. The HF limit allows spurs up to
50 − 43 = **+7 dBm = 5 milliwatts.** Five milliwatts sounds like
nothing — a hearing-aid battery's worth of RF. Now follow it to a
victim. Suppose the 2nd harmonic of your 40 m transmission (5 mW at
14.2 MHz, legally clean) leaves your antenna toward a station
1,000 km away. Path loss for a single ionospheric hop of that length
is on the order of 110–120 dB (using the free-space figure of
~115 dB at this frequency and distance as the round number; real
ionospheric paths vary around it). Then:

> +7 dBm − 115 dB ≈ **−108 dBm at the distant receiver.**

A −108 dBm signal is roughly "S4" on a receiver's meter — a plainly
audible CW signal, twenty-plus dB above the −130 dBm floor of a quiet
band. **A legal-limit spur from a single 100 W station is a readable
signal a thousand kilometers away.** That is the visceral answer to
"why do the limits bother with such tiny residues" — because radio
receivers are seventeen orders of magnitude more sensitive than
transmitters are powerful, *tiny* is nowhere near tiny enough, and
the −43 dB figure is a negotiated floor of politeness, not a level at
which the garbage becomes harmless.

**Example 2 — what −60 dBc means on the bench.** At 100 W on 6 m, the
limit is 50 − 60 = **−10 dBm = 100 microwatts** — a millionth of the
transmitter. To *measure* a millionth, the instrument must see both
the giant and the whisper without the giant deafening it: a span of
more than 60 dB plus margin, inside one screen. That is precisely the
tinySA's hard case from the test plan, and why test T4 notches the
fundamental out with a quarter-wave stub first — you remove the giant
from the room, *then* listen for the whisper, keeping careful notes
about how big the giant was before it left.

> **IMPORTANT:** Notice what the two examples share: nothing about
> decibels was hard once each figure was converted to a story —
> "twenty thousand times weaker," "a millionth," "S4 across a
> continent." That conversion is always available. A dB value you
> can't yet feel is just a multiplication you haven't done.

## 7. Decibels in daily bench life

Three habits make the unit disappear into the background:

1. **Chains add.** Transmitter +50 dBm, tap −40, pads −50, cable −1:
   analyzer sees −41 dBm. Any link you forget is a factor of
   thousands, which is why the test plan makes the arithmetic a
   written step.
2. **Uncertainty is a ratio too.** The tinySA's ±3 dB is "somewhere
   between half and double." That sounds terrible until you remember
   the quantities span eighteen orders of magnitude — knowing a spur
   to within a factor of two is genuinely knowing it. The 6 dB pass
   margin in the test plan is "prove it with headroom of at least
   4×."
3. **S-units are 6 dB.** The receiver's signal meter moves one S-unit
   per fourfold power change. A station that doubles its power buys
   half an S-unit — barely a needle's width. This single fact
   recalibrates most intuitions about power, amplifiers, and why
   cleanliness (which is measured in tens of dB) matters more than
   brute force (which operators buy 3 dB at a time, expensively).

## 8. The vocabulary, collected

| Term | Reference point | Used for | One-line meaning |
|---|---|---|---|
| dB | none — pure ratio | gain, loss, suppression | "how many times, in tenfold-step counting" |
| dBm | 1 milliwatt | absolute power levels | "how strong, on the milliwatt yardstick" |
| dBW | 1 watt | absolute power (large) | same idea, watt yardstick; +20 dBW = 100 W |
| dBc | your own carrier | spurious, harmonics, IMD | "how far below my signal my garbage sits" |
| dBc/Hz | carrier, per 1 Hz slice | phase noise | "garbage *density* next to the carrier" |
| dBi | isotropic radiator | antenna gain | "how much my antenna focuses vs. a perfect sphere" |
| dBd | half-wave dipole | antenna gain | same, vs. a dipole; dBd = dBi − 2.15 |

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-18 | First edition: the decibel from first principles (ratio, tenfold steps, the 3 dB coincidence, the memorization table), the three flavors (dB/dBm/dBc) and the voltage-vs-power footnote, the physical origin of spurious emissions (Fourier's theorem as the reason harmonics are the shadow of efficiency; intermodulation; mixing, parasitics, and phase noise with dBc/Hz), why the FCC's two limits differ at 30 MHz, and the two worked examples — the legal-limit 5 mW spur audible at 1,000 km, and what measuring one part in a million demands of a bench instrument. |
