# The Determinism Boundary, Explained

*What "determinism" actually means, why a fast computer cannot promise
what a slow microcontroller can, exactly where Kestrel draws the line
between them, and — the part that matters for anyone adding a feature —
how to decide which side of that line new work belongs on. Rigorous, but
written for anyone: the term governs nearly every design decision in this
project, and a reader who half-understands it will put things in the
wrong place. August 2026.*

## In a nutshell

**Determinism is a promise about the worst case, not the average.** A
deterministic system can state a hard ceiling — "never more than 38
microseconds" — that holds every single time, including the worst moment
of the worst day. That is a different property from speed, and the two
are almost unrelated: Kestrel's Linux computer is roughly a thousand
times faster than the small microcontroller beside it, and completely
incapable of making that promise. So Kestrel is split in two. Everything
whose lateness would damage hardware or corrupt the transmitted signal
lives on the microcontroller, where the ceiling can be guaranteed;
everything that merely needs to be quick and capable lives on Linux,
where a few milliseconds of jitter is invisible. The line between them
is the **determinism boundary**, and it is a *decision rule* rather than
a hardware fact — its job is to answer, without debate, where any new
feature goes. One sentence carries it: **samples cross the boundary;
transmit timing never does.**

## 1. Determinism is about the ceiling, not the speed

Ask two questions about any timed operation:

- *How long does it usually take?* — average-case latency.
- *What is the longest it could ever take?* — worst-case latency.

Most computing cares about the first. Real-time control cares only about
the second. A system that responds in 5 microseconds 999,999 times and
40 milliseconds once has an average that looks superb and a worst case
that will, eventually, weld a relay contact or put a click on the air.

> **IMPORTANT:** "Real time" does not mean "fast." It means "on time,
> guaranteed." A system that always responds within a full second is
> hard real time if that second is truly guaranteed. A system that
> usually responds in a microsecond but occasionally takes ten
> milliseconds is not real time at all — it is merely quick.

Two more words worth having, because they get muddled:

- **Latency** — how long from cause to effect.
- **Jitter** — how much that latency *varies* from one occurrence to
  the next. For a Morse keyer, jitter is what an experienced operator
  hears as bad sending, even when average latency is excellent.

## 2. Why a general-purpose computer cannot promise

Every mechanism that makes a modern processor and operating system fast
on average does so by trading away worst-case predictability. This is
good engineering — it just isn't the kind of good this job needs:

| Mechanism | What it buys | What it costs |
|---|---|---|
| Preemptive scheduling | Many programs share one machine | Something else may run first |
| Caches | Enormous average speedup | A miss costs hundreds of cycles, unpredictably |
| Virtual memory | Isolation, more memory than exists | A page fault can go to storage |
| Device interrupts | Responsive peripherals | They arrive whenever they arrive |
| Frequency scaling and thermal throttling | Power saving, heat safety | The processor may simply slow down |

You can push all of this back, and Kestrel's plan does: pin the signal
processing to a core no one else may use (`isolcpus`), give it real-time
scheduling priority (`SCHED_FIFO`), lock its memory so it can never be
paged out (`mlockall`), and move device interrupts off that core. This
is genuinely excellent — it buys *typical* latency in the tens of
microseconds and makes the 10.67 ms signal-processing budget comfortable
(the ported receive chain uses about 1.1 ms of it).

What it does not buy is a ceiling. The distribution has a tail, and the
tail is unbounded: one system-management interrupt from the firmware,
one thermal event, one misbehaving driver, and the response is late. For
displaying a waterfall, "late once an hour" is invisible. For dropping
the power amplifier's bias before a relay opens, "late once an hour" is
a destroyed amplifier.

A small microcontroller can promise precisely because it has none of
that machinery: no operating system, no scheduler, no cache hierarchy to
miss, no virtual memory, no throttling. One core, one job. You can count
the instructions between an input changing and an output responding, and
the count is the same every time.

## 3. The analogy

Your car's infotainment system runs a general-purpose operating system
on a powerful processor. It sometimes stutters, redraws a map slowly, or
hangs for a second when a phone is plugged in. Nobody minds.

Your car also has an airbag controller: a small, cheap, comparatively
feeble microcontroller. **Nobody would put airbag deployment on the
infotainment processor** — not because that processor is slow (it is
vastly faster), but because it cannot promise to act within a bounded
time, and "usually within 15 milliseconds" is not a specification you
can build a safety system on.

That is the entire argument, applied to a radio.

## 4. Where Kestrel draws the line

| Side | Runs | Why it must be there |
|---|---|---|
| **RP2350** — hard real time, plain C, no operating system | Transmit/receive sequencing, power-amplifier bias, the protection trip latch, the iambic keyer, QSK switching, external amplifier keying, front-panel debounce, sample transport | Late by 2 ms and the Morse sounds wrong; late *in the wrong order* and relay contacts weld or the amplifier dies |
| **CM5** — soft real time, C++ on Linux | Signal processing, the state machines, the user interface, CAT control, calibration, logging, networking, digital modes | A frame arriving 5 ms late is invisible; buffers absorb it |

The concrete guarantee this buys: **38 microseconds, worst case, from
key-down to radio-frequency output** — and it holds because core 1 of
the RP2350 runs the keyer and the sequencer *and nothing else*. Not the
telemetry formatter, not the link protocol, nothing. The isolation is
physical rather than a discipline someone has to maintain.

The second thing it buys is independence. If the link between the two
chips goes silent for three block periods (about 32 ms) — because Linux
crashed, is rebooting, or the ribbon cable fell out mid-transmission —
**the RP2350 completes its shutdown sequence correctly, alone**, and
stays in receive. The protection layer never depended on the computer.

## 5. The rule, in one sentence

> **Samples cross the boundary. Transmit timing never does.**

Audio and I/Q data flow across freely in both directions — that is just
data, and buffers absorb jitter. But the *decision* to transmit, and the
ordered sequence of relay → settle → bias → radio frequency, never
depends on the Linux side being responsive.

## 6. How to use it — deciding where a new feature goes

This is the practical payoff. For anything new, ask in order:

1. **Would being late damage hardware?** (relay contacts, the power
   amplifier, someone else's amplifier) → **RP2350.**
2. **Would being late put a wrong signal on the air?** (keying, envelope
   shaping, sequencing) → **RP2350.**
3. **Must it work while the computer is crashed, rebooting, or
   updating?** → **RP2350.**
4. **Is it complex, stateful, or does it need libraries, files, or the
   network?** → **CM5.**
5. **Does it look like both?** → Split it using the **advisory
   pattern**: the CM5 *requests*, the RP2350 *decides*. The computer may
   configure timing values and ask for things; it may never command the
   hardware directly.

Three worked examples from this project's own history:

- **External amplifier keying.** Contact closure must lead the radio
  frequency by milliseconds and release after it, or the amplifier's
  relays switch under power and burn. Test 1 says RP2350 — and that is
  why the rear-panel amplifier key jack is wired to the microcontroller
  rather than to a convenient spare output on the computer.
- **The antenna tuner.** The tuning *search* is seconds long, involves
  an algorithm and stored memories: test 4 says CM5. But relay
  *actuation* can weld contacts if it happens at full power: test 1 says
  RP2350. So it splits by the advisory pattern — the computer runs the
  search and requests switch positions; the microcontroller refuses to
  actuate above a power threshold it enforces itself.
- **GPS time synchronization.** This *looks* like a timing feature, and
  it is not: time-of-day is not a control loop, and nothing about
  transmit sequencing depends on what the wall clock says. Test 4 sends
  it to the CM5, where the standard Linux tools do the job. The
  microcontroller's 38 µs guarantee is a property of its *own* clock and
  is unaffected.

> **NOTE:** The third example is the one that catches people. "Real
> time" in the sense of *what time is it* has nothing to do with "real
> time" in the sense of *guaranteed response*. The words collide; the
> concepts do not touch.

## 7. Two boundaries, not one

Kestrel has two things called boundaries, and conflating them is the
most common misreading of the architecture:

| | Determinism boundary | Isolation barrier |
|---|---|---|
| What it separates | Hard-real-time work from soft-real-time work | The analog/radio domain from the digital/computer domain |
| What kind of thing it is | **Logical** — an architectural rule about where code runs | **Physical and electrical** — galvanic separation, no shared ground |
| Where it lives | Between two chips that sit on the *same* circuit board | Between board 4 and board 5, through isolator components and its own power supply |
| Problem it solves | Timing guarantees | Electromagnetic noise — keeping the computer out of the receiver |
| Failure if ignored | Welded relays, bad Morse, dead amplifier | The receiver hears the computer |

Different problems, different solutions, unfortunately similar names.

## 8. What the boundary is really protecting against

The lineage matters here. Kestrel descends from firmware that runs
everything — signal processing, display, user interface, keying — in a
single loop on a single processor. In that architecture, drawing the
display measured at roughly **half of the entire processor's time**, and
every feature's timing is coupled to every other feature's. Adding
something makes something unrelated worse, and no one can promise
anything about any of it.

The determinism boundary exists so that Kestrel can grow — more signal
processing, a second receiver, spectrum streaming, whatever comes — with
the 38 µs guarantee untouched, because none of that growth happens on
the core that makes the promise. **The boundary is what lets the
software side be ambitious without the radio becoming unreliable.**

## 9. Anti-patterns — how it would get broken

Each of these has a plausible-sounding justification, and each is
forbidden:

- "It's easier to toggle this output from Linux — it's only a relay."
  *(A relay in a protection path is a protection path.)*
- "We'll just give that thread real-time priority; it'll be fine."
  *(Priority improves the average; it does not create a ceiling.)*
- "The network round trip is only a few milliseconds."
  *(A protection or sequencing path through a network is unbounded.)*
- "Let's move the keyer to the computer so it can share the state
  machine." *(Sharing is exactly what destroys the guarantee.)*
- "Core 1 is idle most of the time — we should put something on it."
  *(Its emptiness is the feature.)*

The project's standing instruction states the consequence plainly: if a
proposed change puts a protection or sequencing path through the
computer, Linux, or the network, **it is wrong regardless of how
convenient it looks.**

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-19 | First edition: determinism as a worst-case guarantee rather than speed; why general-purpose operating systems cannot promise a ceiling and why that is not a criticism; the airbag analogy; Kestrel's actual split and the 38 µs figure; the samples-cross rule; a five-question decision procedure with three worked examples from project history including the GPS case that catches people; the determinism-boundary vs. isolation-barrier disambiguation; the single-loop lineage the boundary protects against; and the anti-pattern list. |
