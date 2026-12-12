# The Isolation Barrier, Dissected

*Decision-audit queue item 1: the record's self-declared "single biggest
EMC risk in the project" — the galvanic isolation barrier between the
analog and compute domains — argued against its null hypothesis, its
channel plan derived from what the actual converters can do rather than
what a TDM diagram wished, the second-receiver reservation restated
honestly, and the codec selected from a live sourcing verification.
Closes interface-spec Q2. August 2026.*

## In a nutshell

The barrier **survives its review, strengthened** — the null hypothesis
(one ground, careful zoning, no isolation — which is how both the T41
and the IC-7300 are built) loses not on general principle but on one
specific fact about Kestrel: this radio deliberately hosts
computer-grade I/O (a tethered PC on USB, an HDMI monitor, Ethernet, a
mains-powered station ground) whose **external ground loops terminate
inside the receiver** unless something breaks them, and the barrier is
the only structural break available. But the dissection also caught the
design believing something false: the TDM-slot framing that Q2 has
carried since the interface spec was written — "mic rides SD_RX as a
spare slot" — **is impossible with the actual Rev A converters**, which
are plain stereo parts with no slot capability. The honest architecture
is per-converter data lines with one shared bit clock, ten logic
channels plus the isolated rail across the barrier, and the
second-receiver reservation restated as a reserved isolator channel and
connector pin rather than a free-of-charge slot. The isolated supply is
itself a switcher standing at the most sensitive boundary in the radio
— it joins the E3 clock plan by name. The codec selection (§6) closes
Q2's remaining half from a live availability verification.

## 1. The decision under review

From the record (CLAUDE.md, interface spec §2): *"The codec lives on
the analog side of the isolation barrier. Only digital I²S crosses to
the compute board. Getting this backwards means the receiver hears the
SoC — this is the single biggest EMC risk in the project."* Interface A
carries four audio streams, board-4-mastered clocks, isolated 400 kHz
I²C, one isolated 3.3 V rail, nothing else.

What was never written down: why a barrier at all, which isolator
technology, how many channels it actually costs, and what the audio
codec on the analog side actually is. Q2 has held the codec and framing
questions open since the spec's first revision; this review closes it.

## 2. The null hypothesis, at full strength

**The case for no barrier is strong enough that it deserves respect:**

1. **The T41 itself has no isolation barrier.** Teensy, converters, and
   RF share a ground system, and a thousand of them decode weak signals
   nightly. Phoenix — the exact firmware Kestrel ports — has never run
   on isolated hardware.
2. **Neither does the IC-7300**, or any mainstream rig: a direct-
   sampling ADC and a fixed-function DSP share a board. Commercial
   practice at this price is zoning, plane discipline, and filtering —
   not galvanic isolation.
3. **The barrier's own costs are real and ironic:** the isolated 3.3 V
   rail requires a transformer-coupled DC-DC converter — *a switching
   power supply physically standing at the analog boundary*, exactly
   the class of part the placed-birdie strategy exists to police. Plus
   ~$12–18 of isolator silicon, ten-plus FFC conductors' worth of
   channel budget, a new single point of failure, and a subtlety most
   isolated designs get wrong at RF (§5).
4. **Isolation is not filtration.** The barrier stops *conducted,
   ground-referenced* noise. It does nothing for radiated coupling
   (that is the shield can's job) and nothing for noise the analog
   side's own switchers make.

## 3. Why the barrier survives anyway — Kestrel is not a T41 or a 7300

The null hypothesis loses on three facts specific to this design:

1. **The noise source is a different species.** A Teensy at 600 MHz or
   a fixed-function DSP is a modest, narrow aggressor. The CM5 is a
   multi-gigahertz SoC with DDR4 traffic, a GPU, gigabit Ethernet PHY
   activity that never stops (noise analysis §2), USB microframe
   combs, and NVMe bursts — broadband, high-amplitude, and *always
   changing with software load*, which is what makes conducted digital
   noise maddening to chase. The T41's own community history — noted
   in the T41 analysis — is a running fight with digital birdies on a
   shared ground, at a *fraction* of Kestrel's digital-side violence.
2. **The external ground loops are the decisive argument.** Kestrel by
   design invites the station onto its chassis: a tethered PC (USB), a
   monitor (HDMI), a network (Ethernet magnetics isolate that one by
   construction), a mains supply, and an antenna system rooted in
   actual earth. Without a barrier, every one of those loops closes
   *through the radio's analog ground* — the classic hum/buzz/birdie
   path that ham operators bolt ferrites onto after the fact (the
   cable choke plan) and that commercial rigs simply suffer (USB audio
   hum on a 7300 with a desktop PC is a support-forum staple). The
   barrier moves all of that to the digital island, where it belongs:
   **the loop still exists, but it no longer includes the microvolt
   side of the radio.** Chokes then reduce what circulates; the
   barrier decides *where* it circulates. They are complements, not
   alternatives.
3. **The asymmetry of regret.** If the barrier proves unnecessary, the
   cost was ~$15 and ten channels — annoying, recoverable, invisible
   to the operator. If its absence proves necessary, the fix is a
   respin of the two most intertwined boards in the radio after
   bring-up has already demonstrated the birdies. The record's own
   language ("single biggest EMC risk") priced this correctly.

**Verdict: keep the barrier.** With two conditions now recorded: the
isolated supply enters the E3 clock plan by name (§5), and the barrier
gets the RF-stitching treatment (§5) so galvanic isolation at DC does
not become a slot antenna at RF.

## 4. The channel plan — derived from what the converters can actually do

**The discovery that reframes Q2:** the interface spec's TDM framing
("mic and speaker as extra TDM slots on the two I/Q data lines") assumed
slot-capable converters. The Rev A converters are the T41 lineage's
**PCM1804 (ADC) and PCM1794 (DAC): plain stereo parts with no TDM slot
mode** — they drive and read their serial-data lines continuously, with
no way to tri-state mid-frame so another device can share the line. A
mic sample physically cannot "ride SD_RX." The choice Q2 has been
holding open — TDM slots versus separate lines — **was never actually
open for the I/Q paths.** It is open only for the audio codec, whose
own two data pins are its natural answer.

The architecture that falls out:

> **READ WITH decision-audit items 27 and 19 (2026-08-31).** This is a **dated
> review** and its reasoning is preserved as written. Two of its premises have
> since changed, and only these two:
>
> 1. **The I/Q converters.** Wherever this document says PCM1804 / PCM1794, board 4
>    now has a **direct-sampling ADC and an AD9744, both behind an FPGA** (item 27).
>    The TDM argument that killed the shared-data-line idea is **unaffected** — it
>    turned on those parts having no TDM slot mode, and the conclusion (separate
>    data lines per stream) is what an FPGA wants anyway. The channel table below is
>    annotated; **B3 supersedes it** as the live contract.
> 2. **The hand-solderable package filter** used in the codec sweep is **lifted**
>    (item 19). The selection is unaffected: the NAU88C22YG won on function.
>
> **Everything else in this review stands**, including its central result — the
> barrier topology itself, argued against its own null hypothesis and kept.

| Barrier channel | Direction | Rate | Carries |
|---|---|---|---|
| BCLK | 4 → 5 | 12.288 MHz | **One bit clock serves both domains**: 192 kHz × 64 (I/Q) and 48 kHz × 256 (codec) are the same 12.288 MHz — a genuinely happy coincidence of the standard rates |
| FSYNC_IQ | 4 → 5 | 192 kHz | Frame sync, I/Q converters |
| FSYNC_AUD | 4 → 5 | 48 kHz | Frame sync, codec (derived on board 4 from the same divider chain) |
| SD_RXIQ | 4 → 5 | — | ~~PCM1804~~ receive I/Q — **now DDC output from board 4's FPGA** (item 27) |
| SD_TXIQ | 5 → 4 | — | ~~PCM1794~~ transmit I/Q — **now DUC input to that same FPGA** (item 27) |
| SD_AUD_IN | 4 → 5 | — | Codec ADC: mic **or** DATA-jack line-in (input mux, §6) |
| SD_AUD_OUT | 5 → 4 | — | Codec DAC: speaker/headphone + fixed DATA-jack line-out (§6) |
| SD_RX2 | 4 → 5 | — | **Reserved, unpopulated** — the second receiver (below) |
| RESET_n | 5 → 4 | — | Converter/synthesizer reset |
| SCL/SDA | bidir | 400 kHz | I²C, dedicated bidirectional isolator |

Ten active logic channels plus the reserved one and the isolated rail.
Isolator budget: two quad digital isolators in the required direction
mixes plus one I²C isolator — **ADuM-class (magnetic) or Si86xx-class
(capacitive), ~$10–14 total**; both families are multi-sourced,
150 Mbps-capable (BCLK needs 12.288 MHz — margin ×10), and available
in hand-solderable wide-body SOIC, which the buildability rule notes
with approval. Timing: isolator jitter (tens of picoseconds) lands on
the RP2350's *capture* margins, not on conversion quality — the
converters clock from the TCXO domain directly, which is precisely why
the sample-clock-lives-on-board-4 decision (build log (c)) was right,
and this review re-confirms it from a new direction.

**The second-receiver reservation, restated honestly.** Build log (q)
reserved "a spare RX-side TDM slot — zero new pins, zero new isolator
channels." That framing died with the TDM assumption: a second PCM1804
needs **its own data line**. The reservation becomes: one reserved
isolator channel position (footprint populated or not, per cost) and
one reserved FFC conductor — SD_RX2 in the table above. Cost: one pin
and roughly $1.50 of silicon when populated. Still cheap; no longer
free; now *true*. Strategy §2.2 and Q7 are corrected in the same
commit as this review, per the audit's standing rules.

## 5. The two conditions attached to the verdict

**The isolated supply is a switcher at the worst address in the radio.**
A transformer-driver class part (SN6505-family push-pull at a fixed
frequency, or equivalent) with LDO post-regulation on the analog side
is the standard, quiet way to make an isolated rail — but it is still
an oscillator, and it stands closer to the codec than any other
switcher in the box. It enters the **E3 clock plan by part number and
frequency at selection time** (`clock_plan.py` re-run; the scan's
existing 840 kHz window is a natural target — a 420 kHz-class driver's
even harmonics land on the already-analyzed grid). Spread spectrum
off, per the standing rule.

**Galvanic isolation at DC must not become a slot at RF.** A barrier
with no high-frequency return path lets the FFC's crossing signals
drive the two ground domains against each other — the gap itself
radiates, and transmit-ingress current finds its way around via
whatever stray path exists. Standard practice, adopted here: a
**controlled RF stitch across the barrier** — small Y-class-style
capacitors (safety-rated not for mains reasons but for the dV/dt
discipline) or an overlapping-plane capacitance, sized to be a low
impedance at HF while preserving isolation at DC and audio
frequencies where the ground-loop argument (§3) lives. The loop the
barrier breaks is a *low-frequency* loop; the stitch closes the *RF*
path deliberately, on the designer's terms, at one point. This detail
is exactly the kind of thing that separates isolated designs that
work from isolated designs that mysteriously fail V3 — it goes in the
interface spec's barrier section, not in folklore.

## 6. The codec — selected from live verification

*(Results folded in from the 2026-08-18 sourcing verification; full
citations in build log entry (v).)*

Selection criteria, fixed before the data came back: active production
(the WM8731's death stranded a generation of ham projects — lifecycle
status is a hard gate, not a preference); hand-solderable package
[**filter lifted 2026-08-31, item 19** — fine-pitch now goes to fab PCBA. The
selection below is *unaffected*: the NAU88C22YG was chosen on function and won
on function. What changed is that the agonizing in the next subsection is no
longer necessary];
stocked at DigiKey/Mouser today; 48 kHz/24-bit I²S slave; microphone
input with bias and programmable gain **plus a line-level input on an
internal mux** (the DATA jack's receive-audio feed, selected in
software instead of an external analog switch); and — the requirement
that does real work — **a fixed-level line output usable simultaneously
with a volume-controlled headphone/speaker output from the same DAC**,
which lets one chip serve speaker, headphones, and the DATA jack's
fixed-level output with no extra converter channels, exactly as the
data-path design (Strategy Ch. 8 §9) hoped.

**Selected: Nuvoton NAU88C22YG** — $2.41, Active, 13,500 at DigiKey
plus 2,700 at Mouser, and the only part verified to hit every
functional requirement at once: programmable microphone bias
(0.50–0.90 × VDDA) with a differential mic PGA, a genuine line-input
mux (LLIN/RLIN and a second aux pair — the DATA jack's receive feed,
selected by register write), and — verified against the datasheet's
register map, not the marketing page — **simultaneous independent
outputs**: volume-controlled headphones (−57…+6 dB in 1 dB steps,
zero-cross) and a *separately-gained* AUXOUT line pair fed from the
same DAC — the fixed-level DATA-jack output, free. One chip serves
mic, speaker, headphones, and the data path with no extra converter
channels, exactly as Chapter 8 §9 hoped. Runner-up, recorded: **TI
TLV320AIC3104** ($3.82, Active, arguably more capable — 96 kHz, TDM,
AGC — but thin same-day DigiKey stock and no functional advantage
Kestrel uses).

**The verification's uncomfortable truth, stated rather than buried:
the hand-solderable codec is extinct.** *(Moot as of 2026-08-31 — item 19
reversed the rule this subsection strains against. The conclusion below cost
nothing, because the part it selected is the part still selected; kept as the
record of how the QFN clause was reasoned about while it still bound.)* The TLV320AIC23B — the last
mainstream TSSOP codec, and a T41-community staple — **went obsolete**
("no longer in production," per TI's own page); the Cirrus/Wolfson
line (WM8731, WM8960, CS42448) is confirmed dead; the SGTL5000
survives on one fragile QFN package with a 26-week lead. Every active,
distributor-stocked codec meeting the requirements is **QFN-only**.
The one LQFP escape (Everest ES8388, hand-solderable, ~$0.56) fails
the Mouser/DigiKey BOM rule — it is LCSC-only in bare-chip form. The
buildability rule's QFN clause is therefore **invoked, not waived**,
with the assembly story made explicit for board 4's build guide:

1. **An iron-only path is preserved** — QFN-32 at 0.5 mm pitch with
   perimeter pads is drag-solderable, and the exposed pad is soldered
   from the board's underside through thermal vias (a documented,
   standard iron technique) — so the rule's "never *require* hot air"
   holds, narrowly.
2. **Hot air remains the sane path** and may be assumed available per
   the rule.
3. **The fab-house partial-assembly option** (the M.2/CM5-connector
   pattern) explicitly covers the codec.
4. **The named fallback** if field experience says even that is too
   much: an ES8388-based codec daughterboard in the Pico-2 castellated
   pattern — LQFP, fab-assembled as a bought module, LCSC sourcing
   confined to a module the builder never opens. Recorded as an
   option, not designed.

One BOM trap recorded from the verification: **specify NAU88C22YG, not
NAU8822** — the near-identical elder part is NRND, and the two are one
typo apart.

## 7. What closes, what changes, what opens

- **Q2 closes**: per-converter lines (forced by silicon), codec per §6,
  channel plan per §4. The FFC pin count and isolator BOM follow
  mechanically.
- **Strategy §2.2** stream/line tables update to the §4 plan; the
  second-RX provisioning language corrected; **Q7's** reservation
  restated as channel + pin.
- **E3** gains the isolated-supply row.
- **Interface spec barrier section** gains the RF-stitch requirement.
- **Decision audit row 11** moves to *survived review*; this document
  is its evidence.
- **Opens**: the stitch's value/placement is a board 4/5 layout detail
  (small, but named); isolator part numbers finalize with the FFC pin
  map at layout (Q1's existing scope).

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-18 | First edition: null hypothesis argued at full strength and rejected on Kestrel-specific grounds (CM5-class aggressor, external ground loops, asymmetry of regret); the TDM framing discovered impossible with the actual PCM1804/PCM1794 converters and the channel plan rederived (ten channels + reserved SD_RX2 + isolated rail, one shared 12.288 MHz BCLK); second-receiver reservation restated honestly as channel + pin; isolated supply ordered into the E3 clock plan; RF-stitch condition attached; codec selection §6 from live verification. Closes interface-spec Q2. |
