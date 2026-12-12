# K9HZ board order list

*One-pass purchase list for the **V12.8**-generation bare PCBs, ordered before
Bill K9HZ's extended absence. Bare boards only — all components are populated
by the builder. Contact: direct message to Bill K9HZ on the
[SoftwareControlledHamRadio](https://groups.io/g/SoftwareControlledHamRadio)
forum. Bare T41 PCBs have historically run under $5 each; the larger K9HZ
modules (LPF, PA) may price differently — confirm when ordering.*

> **IMPORTANT:** This document was written and the original order email sent
> under an unverified assumption — "V12.6" — carried since the project's
> founding commit and never checked against the actual current hardware.
> **Corrected 2026-08-19** against Bill's own primary source, ["The New T41
> V12.8 Boards" (April 25, 2026)](https://github.com/DRWJSCHMIDT/T41/blob/main/T41_V012_Files/T41_V012_Differences_in_Versions/Why%20The%20New%20T41%20V12.8%20boards.pdf),
> confirmed live against [DRWJSCHMIDT/T41](https://github.com/DRWJSCHMIDT/T41)'s
> own folder structure (`T41_V012_Assembled_PCBs_V12.8`). **V12.8 already
> existed months before this project began** — it is not a change that
> happened underneath the project, it was wrong from day one. Per Bill's own
> document: only the **RF board** and the **LPF/TR carrier board** actually
> changed between V12.6 and V12.8; "the rest of the boards in a V12.7 or
> V12.8 set are really V12.6 boards" — so most rows below are unaffected.
> What changed, and why it matters here:
> - **The RX/TX PE4312 step attenuators moved off the RF board and onto
>   small plug-in daughterboard modules** (IDC pin header + socket) —
>   specifically because builders found the bare QFN parts very difficult to
>   hand-solder. **This is a buildability win Kestrel inherits for free** on
>   the reference/mule RF board: the hardest hand-soldering task on that
>   board no longer exists: it is a socketed module instead.
> - **The oscillator changed to an 8-output Si5351A-B-GM** (from a
>   3-output part), specifically so the receiver and transmitter clocks can
>   run simultaneously and the calibration cycle can be fully automated —
>   directly relevant to the ported `PowerCalSm`/`ReceiveIQCalSm`/
>   `TransmitIQCalSm` state machines.
> - **The LPF/TR carrier board was modified specifically to insert an
>   automatic antenna tuner into the RF chain ahead of the antenna-selection
>   switch** — a real, shipping precedent for board 9's insertion topology,
>   from the same K9HZ catalog that lists a `K9HZ_Antenna_Tuner` folder.
>   Board 9's detail pass should look at this before inventing its own.

> **UPDATED 2026-09-06 — decision-audit item 27 changed what this order is for.**
> This list was last revised 2026-08-20, **eleven days before board 4 became a
> direct-sampling / direct-up-conversion design of Kestrel's own**. Nothing below
> reflected that until now. Two consequences, applied throughout:
>
> 1. **Kestrel's dependency on this catalog is down to three board types** — the
>    LPF module (board 2), the BPF board (board 3), and the front-panel switch
>    matrix (board 7). Everything else here is a *mule, evaluation, or bench*
>    item, and several of those lost their reason when item 27 landed.
> 2. **The mule cluster now needs a decision, not an assumption** — see the
>    re-justification note above Tier 1.
>
> **And the standing fallback, stated plainly (owner, 2026-09-06):** Bill's
> Gerbers are published. If he reduces what he stocks, stops selling, or the T41
> refreshes out from under this order, **we send the Gerbers to a fab house and
> order the boards ourselves.** That is the answer to the whole availability
> question, and it is why the "watch it" framing elsewhere in the project is now
> over-cautious. See the self-fabrication section at the end, rewritten to match.

## What Kestrel actually depends on (the short version)

| Kestrel board | From Bill? | Item |
|---|---|---|
| 1 — PA | No | Kestrel's own RD70HVF1C design (2026-08-18) |
| **2 — LPF / SWR / T-R** | **Yes** | `K9HZ_LPF_Module` — three boards (filter, control, T/R carrier) |
| **3 — BPF preselector** | **Yes** | T41 BPF filter board, adopted outright |
| 4 — RF + conversion | No | Kestrel's own direct-sampling / DUC design (item 27) |
| 5 — Compute interconnect | No | No T41 equivalent exists |
| 6 — Display adapter | No | DSI panel, not RA8875 |
| **7 — Front panel** | **Partly** | Bill's **switch matrix board** (MCP23017 ×2, key footprints deliberately unpopulated — feature F2). Encoders are **DuPPa**, not Bill's dual-encoder board |
| 8 — Power + supervisor | No | No T41 equivalent exists |
| 9 — Internal ATU | No | ATU-100 lineage, Kestrel's own |

**Three board types, on three of nine boards** — all of them passive RF plumbing
and switch wiring, which is exactly the low-risk tier the project set out to
reuse. Everything with a converter, a clock, or a processor on it is Kestrel's
own now.

Board names below match the folders in the
[DRWJSCHMIDT/T41](https://github.com/DRWJSCHMIDT/T41) and
[DRWJSCHMIDT/K9HZ](https://github.com/DRWJSCHMIDT/K9HZ) repositories.

## Why each board: the two builds

The order covers a **development mule** (a single V12.8 RF board wired to
the Pi 5 spike rig, giving the software a real front end early) and
**Kestrel Rev A** (which buys its BPF, front panel, LPF, and likely PA from
this same catalog).

> **RESOLVED (2026-08-19):** the reference/oracle-radio role — a stock T41
> running unmodified Phoenix, to verify Kestrel's ported code against real
> hardware — is filled by the **AI6YM T41 kit the user already owns**, not
> Bill's boards. Confirmed **V12.6 throughout**: the user's own physical
> check of the main board (marked V12.6) plus the AI6YM RF module assembly
> manual (dated 2024-12-20, over a year before Bill's V12.8 revision
> existed, with no mention of the PE4312 daughterboard, socket, or
> 8-output Si5351A-B-GM the V12.8 document introduces). The AI6YM "complete
> kit" covers **main board, RF board, display, front panel, BPF, and
> enclosure** (confirmed against AI6YM's own product/manual lineup) — so
> the duplicate purchases of those from Bill's catalog, below, are dropped.
> **Correction to the note above:** the "hand-solder the QFN attenuators"
> heads-up doesn't actually apply to this kit — AI6YM's own RF module
> manual lists "(1) RF Board **with SMD components pre-installed**" as the
> very first item in the parts list. AI6YM solders the SMD side (including
> the PE4312 attenuators) before shipping; the builder's job is only the
> through-hole parts (jumpers, test points, connectors, heatsink). So the
> V12.6-vs-V12.8 attenuator difference doesn't cost extra build effort
> here either way — it only would if the boards were bought bare from Bill.
>
> Still genuinely needed from Bill: the **development mule** (a single RF
> board, since there's no longer a second "pristine reference" copy to
> buy), and the LPF module in Tier 2 below.
>
> **Bill's 100 W PA dropped from the project entirely (2026-08-20).** The
> user asked Bill directly; he confirmed the RD100HHF1 100 W PA board is
> still not ready — "getting closer," a status he's given for a long
> while now with no firm date. Board 1 was never actually dependent on
> it (Kestrel's own RD70HVF1C push-pull design was selected for board 1
> back on 2026-08-18, see `board1-pa-design.md` Rev 0.2 and build-log
> entry (m)) — the only thing this board was still doing was an optional
> extra, giving the separately-purchased AI6YM reference radio its own
> full-power TX path. Given Bill's amp isn't materializing, that optional
> extra isn't worth carrying either: **the `K9HZ_100W_PA_RD100HHF1_Vers`
> row is removed below.** If the AI6YM radio ever needs to transmit at
> power, the answer is the same RD70HVF1C design already built for board
> 1, not a wait on Bill's board.

## The mule cluster needs a decision (added 2026-09-06)

Three Tier 1 lines exist only to serve the **development mule**: the
`T41-RF-board-V012.8`, its `T41-Dual-PE4312-Attenuator-daughterboard`, and the
`T41-si5351A-B-GM-Oscillator-daughterboard`. Their stated purpose was *"a
development mule wired to the Pi 5 spike rig, giving the software a real front
end early."* **That justification was written when Kestrel's own board 4 was
going to be the same architecture. It no longer is.**

- **The case against.** The mule presents **I²S from a PCM1804 behind a Tayloe
  detector**. Board 4 presents **DDC output from an FPGA**. Software written
  against the mule exercises a HAL path board 4 will never use — and the
  oracle/reference role, the reason a *second* copy was originally ordered, is
  already filled by the AI6YM kit.
- **The case for.** Real antenna signals through real hardware still beat golden
  vectors for shaking out the DSP chain, and `hal/` exists precisely so the
  sample source can differ. A mule architecturally *unlike* board 4 also proves
  the HAL boundary is real rather than assumed.
- **Not decided here.** Flagged so it stops riding along unexamined. If the mule
  goes, the PE4312 and Si5351 daughterboard lines go with it.

## Tier 1 — must order (the project stalls without these)

| Qty | Board (repo folder name) | Build | Purpose |
|---|---|---|---|
| 1 | **T41-RF-board-V012.8** | Spare/mule | The front end, **confirmed current at V12.8** (2026-08-19, against Bill's own document). Development mule wired to the Pi 5 spike rig. **Re-justification pending (2026-09-06)** — see the mule-cluster note above; this line is no longer self-evidently needed. **Qty dropped from 2 to 1 (2026-08-19)** — no longer buying a second, "pristine reference" copy now that the AI6YM kit fills that role |
| 1 | **T41 BPF filter board** | Kestrel board 3 | **Load-bearing — one of the three Kestrel actually depends on.** Kestrel adopts this board outright. **Reference-radio copy dropped (2026-08-19)** — the AI6YM kit includes its own BPF board. (Linked from the Phoenix README in the same KiCad tree; if Bill lists it under a slightly different name, it is the V12 band-pass preselector board) |
| 1 | **K9HZ_LPF_Module** | Kestrel board 2 — **load-bearing**; also gives the AI6YM radio 100 W TX if wanted | Relay-switched low-pass bank + SWR bridge. **Note 2026-09-06 (decision-audit item 28):** feature T19's predistortion tap does **not** touch this board — its coupler rectifies its samples on-board, so the tap lives on Kestrel's own board 2 annex instead. Nothing here needs modifying. **Ask Bill: is it rated for 100 W continuous?** Its TR carrier board is the V12.8-changed one — see the tuner-insertion note above |
| 1 | **Front panel switch matrix board** | Kestrel board 7 — **load-bearing** | **Named precisely 2026-09-06** — this row previously read "1 set (panel items)", which read as though it might still include the dropped encoder boards. It does not. This is the switch matrix board only: eighteen key positions with their footprints **deliberately left unpopulated** (keys wire back by harness, feature F2) and Bill's **MCP23017-E/SO ×2**, driven from Kestrel's RP2350. Encoders come from **DuPPa** (F3). *Also corrected: `kestrel-strategy.md` Ch. 10 still shows quantity 2 for this board; the reference-radio copy was dropped 2026-08-19, so the real quantity is 1.* **Reference-radio duplicate set dropped (2026-08-19)** — the AI6YM kit's own Front Panel Kit covers the reference radio (encoders assumed bundled with it; confirm when the kit is unpacked) |
| 1 | **T41-Dual-PE4312-Attenuator-daughterboard** | Mule RF board — **contingent on the mule decision above** | RX/TX step attenuators Phoenix's `RAtten`/`XAtten` calibration expects. **Qty dropped from 2 to 1 (2026-08-19)** — only one RF board (the mule) is being ordered now. Bill's document shows two socket positions per board (RX and TX); confirm with Bill whether one dual-chip module covers both or two single-chip modules are needed |
| 1 | **T41-si5351A-B-GM-Oscillator-daughterboard** | Downgraded to optional (2026-08-19) | Originally ordered as "the second-VFO oscillator (I²C 0x61)" for testing Phoenix's dual-VFO features on the reference radio. Now that the reference radio is the user's own AI6YM kit rather than a board bought here, this only matters if dual-VFO testing on real hardware still happens on the **mule** RF board — otherwise skip it. Separately unresolved: Bill's V12.8 document shows a same-part-numbered 8-output Si5351A-B-GM daughterboard as the V12.8 RF board's own primary clock module; since the mule *is* a V12.8 board, confirm with Bill whether this order line is the same physical item as that clock module or a genuinely separate second-VFO add-on |

## Tier 2 — strongly recommended (cheap now, painful to want later)

| Qty | Board | Build | Purpose |
|---|---|---|---|
| 1 | **K9HZ_20W_PA** | AI6YM radio's own TX path, if wanted | A lower-power option for making the AI6YM radio transmit-capable. **The 100 W version of this row (`K9HZ_100W_PA_RD100HHF1_Vers`) is dropped from the project as of 2026-08-20** — Bill confirmed his 100 W PA board still isn't ready, after a long string of "getting closer" with no firm date, and board 1 was never dependent on it (Kestrel's own RD70HVF1C design was already selected 2026-08-18). This 20 W board is a different, currently-available item; keep it only if the AI6YM radio needs to key up at low power — order or skip depending on whether that radio needs to transmit at all |
| 1 | **T41-si5340-Oscillator-daughterboard** | Kestrel evaluation — **likely moot (2026-09-06)** | A drop-in with a far better synthesizer than the Si5351, bought to evaluate the analysis's "fix the LO properly" path. **Item 27 may have removed the problem rather than improved it:** direct sampling removes the receive local oscillator and DUC removes the transmit one, which is why gap **G17** now carries the open question *"whether the Si5351s are still needed at all."* Answer G17 first; if the LOs are gone, so is this evaluation |
| 1 | **K9HZ_PIN_Diode_TR_Switch** | Kestrel evaluation — **more relevant now, not less** | PIN-diode T/R at 100 W vs. relays, for the sequencer work. **Upgraded in importance 2026-09-06:** board 2's PIN annex is Kestrel's own copper and is now also where feature **T19's predistortion tap** lives (item 28), so bench experience with this exact circuit feeds a board Kestrel is drawing itself |

## Tier 3 — optional, order only if cheap to add

| Qty | Board | Purpose |
|---|---|---|
| 1 | **T41-Second-receiver-adapter_V12.6** | ~~Future diversity/second-RX experiments~~ — **architecturally superseded 2026-08-31 (item 27).** This adapts a *T41* second receiver: another Tayloe front end into another PCM1804. Kestrel's second receiver (R7) is now a second direct-sampling ADC, or simply a second DDC channel where no second antenna is needed. Order as generic bench hardware if wanted, but not as second-RX groundwork |
| 1 | **T41-Single-PE4312-Attenuator-daughterboard** | Spare attenuator for bench work, or an extra socket-fill if the Tier 1 quantity above still comes up short |
| 1 | **K9HZ_Digital_Attenuator** | Standalone bench attenuator |

## Questions answered by the published BOMs (no need to ask)

- **LPF at 100 W:** a dedicated **100 W filter board** exists
  (`K9HZ_100W_LPF-Filter_Board_BOM_V1.00`). The LPF module is actually
  **three boards** — filter, control, and T/R carrier — order all three.
  Rated for board 1's own RD70HVF1C output now that Bill's 100 W PA
  board is no longer part of the project (see the note above Tier 1).
- **Encoder count:** the encoder board is a **dual-encoder** design
  (`T41_Dual_Encoder_Board_BOM`) → 2 boards per radio. **No longer
  load-bearing here at all (2026-08-19, then fully closed 2026-08-20)** —
  encoders for the reference radio come from the AI6YM kit's own Front
  Panel Kit, and Kestrel's own board 7 now uses DuPPa's I2C RGB encoder
  system instead of K9HZ's boards (see `kestrel-strategy.md` Chapter 10
  and `kestrel-purchasing-guide.md` §5). This row is dropped from the
  order entirely — zero needed from Bill.
- **Display driver:** a small **RA8875 display adapter board** exists
  (`T41_Display_Driver` V2.00). **No longer load-bearing here (2026-08-19)**
  — the AI6YM kit includes its own Display Kit.

## Questions still to ask Bill in the same message

1. ~~Does the V012.8 RF board include the PE4312 attenuators, or is the
   daughterboard required?~~ **Answered 2026-08-19 from Bill's own document,
   and confirmed by Bill directly 2026-09-17:** *"The latest RF board, V12.8
   have the PE4212 [sic] attenuators on small premade daughter cards that plug
   in for easy assembly."* The daughter cards are **premade** — the QFN
   attenuator parts are never hand-soldered by the builder. **Still not stated:
   how many cards a fully populated board takes** (see question 5).
2. ~~Is the **RD100HHF1 100 W PA** board current, and what supply rail does
   it assume?~~ **Answered again 2026-09-17, and the answer has not changed:**
   *"Supply is 12-15V but its not available quite yet."* So the rail would have
   suited Kestrel's 13.8 V, but the board still does not exist to buy — the
   third such answer since 2026-08-20. Board 1 remains Kestrel's own RD70HVF1C
   design (`board1-pa-design.md`), and this row stays dropped
3. ~~Anything else a V12.8 builder needs that is easy to forget?~~
   **Answered 2026-09-17:** *"I think you pretty much have everything you
   need… There is a tuner board set. When I release the 100W PA, the QSK
   package, and the VHF/UHF module… you might want that too."* Nothing
   missing from the order; three future products named (see the new section
   below).
4. **New (2026-08-19):** is the Si5351A-B-GM daughterboard on this order the
   same physical part as the V12.8 RF board's own clock module, or two
   different items — and if different, is a second one needed per RF board?
5. **New (2026-08-19), still open after 2026-09-17:** how many PE4312
   attenuator daughter cards a fully populated V12.8 RF board actually takes.
   Bill confirmed the *form* (premade plug-in cards) but not the *count*. The
   2026-09-17 order hedges it by buying one dual card and one single card.
6. ~~**New (2026-08-19):** is the `K9HZ_Antenna_Tuner` board available to
   order?~~ **Half answered 2026-09-17:** *"There is a tuner board set."* So it
   exists and can be had. **Still unanswered:** whether its RF-chain insertion
   point matches the LPF/TR carrier modification in the V12.8 document — the
   part that bears on Kestrel's own board 9. Worth asking as a follow-up, and
   worth a look regardless (see the new section below).

7. **New (2026-09-17):** which EastRising panel and which display-driver
   variant (3.3 V, or 3.3 V and 5 V) go together. Bill answered the panel half
   — *"The 5" and the 7" displays have the same interface. There is a help
   file on my github that tells what models work and which ones don't"* — and
   his repo's `T41_Displays_For_T41_Radios/` folder carries datasheets for
   exactly four panels: **5.0″ (ER-TFTM050A2-3), 7.0″ (ER-TFTM070-5V4), 8.0″
   (ER-TFTM080-2), and 9.0″ (ER-TFTM090-2)**, verified 2026-09-20. The
   driver-board variant question was not answered directly.

## What was actually ordered, 2026-09-17 — and how it differs from this list

The owner sent Bill a real order on **2026-09-17**, and Bill replied the same
week. **The order is deliberately larger than the list above**, for reasons this
document had not recorded: the AI6YM complete kit is already in hand, so several
lines are **spares and parts for a second, experimental build**, plus extras
against mistakes — in the owner's words, *"for when I mess up and not if I mess
up."*

| Ordered | Qty | Against this document |
|---|---|---|
| T41 RF board (V12.8) | 2 | **+1** — the list had dropped to a single mule board |
| T41 main board V12.6 | 1 | **New** — previously "not ordered, deliberately" (the Teensy architecture Kestrel leaves behind); bought as a spare for the AI6YM radio |
| T41 BPF filter board | 2 | **+1** — one is Kestrel's board 3, one a spare |
| Si5351A-B-GM oscillator daughterboard | 1 | As listed (had been downgraded to optional) |
| Dual PE4312 attenuator daughterboard | 1 | As listed |
| Single PE4312 attenuator daughterboard | 1 | Tier 3 item, taken |
| Display driver adapter board V2.00 | 2 | **New to this list** — the AI6YM kit covers the reference radio; these serve the spare/experimental build and the larger panel |
| ~~Si5340 oscillator daughterboard~~ | — | **NOT AVAILABLE** (crossed off from Bill's reply). Was already "likely moot" here: direct sampling and direct up-conversion may remove the synthesizers entirely (gap G17) |
| Second receiver adapter V12.6 | 1 | Tier 3 item, taken |
| K9HZ 100 W LPF filter board + LPF control board + LPF T/R carrier | 1 each | Kestrel's board 2, as listed |
| Front panel switch matrix board | 2 | **+1** — one is Kestrel's board 7, one a spare |
| Dual encoder board | 4 | **New** — this document had dropped these to zero when board 7 moved to DuPPa encoders. Bought anyway for the spare/experimental radio |
| ~~100 W PA board (RD100HHF1)~~ and ~~PA temperature monitor~~ | — | **NOT AVAILABLE** (crossed off, and confirmed in Bill's reply). Already dropped from the project 2026-08-20 |
| 20 W PA board | 1 | **Only sold as a 20 W semi-kit**, per Bill's reply |
| ~~PIN diode T/R switch board~~ | — | **NOT AVAILABLE** (crossed off). This one costs something real — see the note below |
| Digital attenuator board | 1 | Tier 3 item, taken |

> **NOTE:** Confirm the final shipped list against the invoice when it arrives
> and correct this table then — it is the purchase record.

**Four lines came back unavailable** and were crossed off by the owner: the
Si5340 oscillator daughterboard, the 100 W PA board, its temperature monitor,
and the **PIN-diode T/R switch board**.

**What this changes for Kestrel's own boards: almost nothing, with one real
loss.** Every extra ordered is a spare or for the second experimental radio, and
Kestrel still depends on the same three board types (2, 3, 7). But:

- **The PIN-diode T/R switch board mattered, and is gone.** On 2026-09-06 this
  document raised it in value: board 2's PIN annex is Kestrel-drawn copper and
  now also carries feature T19's predistortion tap, so a shipping K9HZ board was
  the one piece of **reference hardware to measure against** before drawing our
  own. **Consequence:** the annex (the PIN network, its reverse-bias supply, and
  the T19 tap) gets designed with no reference article on the bench, leaning
  harder on simulation (work-order verification layer 5), a subcircuit test
  board (layer 9), and human review (layer 8). **Its Gerbers are in the K9HZ
  repo**, so it can still be read — and fabricated if it proves worth having.
- **The Si5340 evaporating costs nothing.** Its purpose was to evaluate a better
  synthesizer than the Si5351, and gap **G17** already asks whether Kestrel needs
  synthesizers at all now that neither receive nor transmit has a local
  oscillator. This removes a purchase that was probably pointless.
- **The 100 W PA and its temperature monitor** were dropped from the project on
  2026-08-20. This is the third confirmation and changes nothing.

## Three future K9HZ products to watch (2026-09-17)

Bill named three products not yet released, all of which touch Kestrel's design:

| Product | Why it matters here |
|---|---|
| **Tuner board set** (available now) | Kestrel's board 9 is its own ATU-100-lineage design. Worth **buying one to study** before board 9's detail pass, and worth asking whether its insertion point matches the V12.8 LPF/TR carrier change (question 6) |
| **QSK package** (future) | Kestrel already commits to its own PIN-diode full-break-in design (feature T7) on the board 2 annex. A shipping K9HZ QSK package is a comparison point, not a replacement |
| **VHF/UHF module** (future) | Kestrel is 160 m–6 m by decision. Out of scope, but worth knowing it will exist |
| **100 W PA** (future) | Dropped from this project on 2026-08-20; Kestrel's board 1 is its own design. Noted only so the decision isn't revisited by surprise |

**One line NOT to read as a business statement.** Asked what builders should
grab while he is still reachable, Bill replied *"Well, I don't have any plans of
becomming [sic] unreachable!"* **That was tongue in cheek** (the owner's read,
2026-09-20) and says nothing about how long the catalog will be stocked. It does
not offset his 2026-08-19 group post about the T41 "nearing the end of this
project in its current form," and it is not evidence either way. **What actually
covers this project is the Gerber fallback** (decision-audit item 18), not a
joke in an email.

## Self-fabrication from the published Gerbers — the standing fallback

**Position set by the owner, 2026-09-06:** *"even though Bill may be reducing
what he orders and sells we will still have the gerber files for those boards.
So worst case we send the gerbers and order them ourselves."*

That is the whole availability answer, and it changes the project's risk posture
rather than merely softening it. **Kestrel cannot be stranded by this catalog.**
The three load-bearing boards are relay, toroid, capacitor and I/O-expander
designs on ordinary stackups — precisely the kind of board a commercial fab
house builds without special process, and precisely the kind Kestrel could
re-layout from schematics if it ever had to. It never has to, because the
Gerbers exist.

**The order of preference, unchanged in substance:**

1. **Buy from Bill while he sells them.** He prices near cost to a community he
   actively supports, this order already buys much of his catalog, and the
   boards are known-good. Nothing here is a reason to stop doing that.
2. **Wait, if the delay is weeks.** The critical path has never been a K9HZ
   board — it is Stage A, then the Stage B contracts. A restock delay costs
   nothing the project is actually spending.
3. **Send the Gerbers out ourselves** if he stops stocking them, the T41
   refreshes past this generation, or a wait turns open-ended. **All three
   files are verified present** — see the permission section below for the
   filenames and the one revision caveat.

**On permission — checked against Bill's own stated policy, 2026-09-06.** The
earlier version of this section hedged that personal fabrication was "not a
documented yes." That hedge was weaker than the record supports. Bill divided
his own catalog explicitly, in the group, on 2024-09-19
([message #30547](https://groups.io/g/SoftwareControlledHamRadio/message/30547)):

> *"Gerbers can be found for all non-copyright boards her[e] on the GITHUB site
> below. Those boards with my copyright on them you may purchase from me at a
> very small cost."*

So the presence of a Gerber **is** the permission signal, by his own division of
the catalog. **All three of Kestrel's load-bearing boards have published
Gerbers** — verified file by file on 2026-09-06.

**And provenance matters here, because only one of the three is actually Bill's
design.** Checked 2026-09-06 after the question was raised directly:

| Kestrel board | Gerber, verified present | Repository | Whose design |
|---|---|---|---|
| **2** — LPF module | `K9HZ_LPF-Filter_Board_V1.00_02-04-24.zip`, `K9HZ_LPF-Control_Board_V1.10_02-14-24.zip`, `K9HZ_LPF-TR_Relay_Carrier_Board_V1.00_01-18-24.zip` | **`DRWJSCHMIDT/K9HZ`** — his kits repo, the one `NOTE_ON_COPYRIGHT.pdf` sits in | **Bill's own.** Named for him, versioned on his own V1.x scheme, dated 2024 |
| **3** — BPF preselector | `T41_BPF_filter_V12.6_20240420_gerber.zip` | `DRWJSCHMIDT/T41` — the project repo | **Community, within the T41 project.** The repo's own `T41_V012_BPF_Design_Files` folder credits three contributors side by side: `AE0AM_T41_BPF_Design_Files`, `Alain_T41_BPF_Design_Files`, `K9HZ_T41_BPF_Design_Files` |
| **7** — Front panel switch matrix | `T41_Front_Panel_Switch_Matrix_V011_07-11-22_gerber.zip` | `DRWJSCHMIDT/T41` | **Original T41-EP — a straight carryover.** The identical V011 file also sits in `T41_V011_Files/T41_V011_Gerbers`, dated **2022-07-11**, predating the whole V12 generation. This is Purdum/Peter-lineage hardware that V12 inherited unchanged |

**What that means for permission, stated by board rather than in a lump:**

- **Board 2 is the one Bill's notice actually governs**, and it is also the one
  whose Gerbers he chose to publish in his own repository — which is the
  affirmative signal under his #30547 rule, not a gap in it.
- **Boards 3 and 7 are T41 *project* boards**, not K9HZ kit designs. They live in
  the T41 repository, whose README states its purpose in as many words:
  *"order boards, **make your own boards**, find build part lists (BOMs), order
  kits."* Board 7 in particular is original T41-EP work that Bill did not design;
  its licensing question is the **T41-EP** one already on record in
  `kestrel-strategy.md` Ch. 4 (informal "Freeware," non-commercial, unconfirmed
  TAPR OHL claim), not Bill's notice.

*(Also published, should the mule ever be fabricated rather than bought:
`T41_RF_board_V012.8-080926_gerber_4_layer.zip`.)*

**One revision gap to check before relying on it.** The published T/R relay
carrier Gerber is **V1.00, dated 2024-01-18** — but the V12.8 revision
*specifically modified the LPF/TR carrier board* to insert an antenna tuner
ahead of the antenna-selection switch (see the header note at the top of this
document). The published Gerber may therefore predate that change. Confirm the
revision before fabricating, or ask Bill for the current one. The BPF (V12.6)
and front panel (V011) files are fine as-is: per Bill's own V12.8 document, only
the RF board and the LPF/TR carrier changed, and "the rest of the boards in a
V12.7 or V12.8 set are really V12.6 boards."

**The owner's position, stated directly (2026-09-06): there is no intention of
taking Kestrel commercial.** It is his own radio, shared openly (decision-audit
item 19) — published for anyone who wants it, and not sold. The commercial
friction that has arisen in that community has been about *selling* products
built on this work; fabricating three filter and switch-matrix boards for one
personal build is a different activity entirely, and one Bill's own
Gerber-publishing policy already contemplates.

**Still ask him first if it comes to that** — not because permission is in real
doubt, but because it costs one message and the relationship is worth more than
the assumption. The ask is really only about **board 2**, the one he designed;
for boards 3 and 7 the courtesy is worth extending anyway, but the design credit
belongs to the T41 project and, for the front panel, to its original authors.

Publishing Kestrel's own design is a separate question, already handled in
`kestrel-strategy.md` Ch. 4: buying and populating a bare board redistributes
nothing, and licensing only becomes live if Kestrel ever republishes design
files *derived from* K9HZ's or T41-EP's work — which it does not.

**What this closes.** Decision-audit **item 18** asked the audit to "define the
tripwire — how much unavailability flips the decision." There is no tripwire to
define: unavailability changes *where the boards are ordered from*, not what
Kestrel is. Item 18 and the K9HZ half of item 8 are updated accordingly.

**Two things to actually do, since the fallback is only real if it is ready:**

- ~~Archive the Gerbers locally now~~ — **DONE 2026-09-06.** All seven sets are
  in [`hardware/vendor-gerbers/`](vendor-gerbers/README.md) with a manifest,
  per-file SHA-256 sums, provenance, and source URLs. Every archive was
  integrity-checked on retrieval.
- ~~Record the stackup and any fab notes~~ — **DONE, with a gap named rather
  than filled.** Layer counts were derived from the actual copper layers in each
  archive (LPF filter and control are **4-layer**; T/R carrier, BPF and front
  panel are **2-layer**). Only the T41 RF board ships a `.gbrjob` with real
  stackup data (**1.6458 mm, 100.1 × 100.1 mm**); the other six declare no
  thickness or material. 1.6 mm FR-4 is the working default — confirm with Bill
  for the two 4-layer boards.
- **Two verification items came out of doing it**, both in the archive's README
  and neither blocking today: the **T/R carrier Gerber may predate the V12.8
  ATU-insertion change** (though Kestrel's own board 9 may make V1.00 the
  *preferred* revision anyway), and the **BPF archive's internal project name is
  `T41-exciter-filter-board`** — probably a project-reuse leftover, but
  unconfirmed, and worth one check against the BPF BOM before fabricating.

## Component BOMs

The complete component BOMs for every board above are compiled in
`hardware/Kestrel_V12.6_Component_BOM.xlsx` (34 tabs, vendor data verbatim)
and printed in `docs/published/Kestrel_V12.6_Component_BOMs.pdf`. Sources are
archived under `hardware/vendor-boms/`.

## Not ordered, deliberately

- **Anything the compute carrier replaces** — Kestrel's board 5 is new-design;
  no T41 board covers it.
- **K9HZ_Audio_Board / HDMI shield / Teensy accessories** — tied to the
  Teensy architecture Kestrel leaves behind (the reference radio's main board
  already carries its audio).
- The non-T41 catalog items (weather station, SteppIR, rotator controller,
  etc.) — different projects.
