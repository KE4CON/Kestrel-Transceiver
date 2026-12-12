# Board 5 Decision Log

*Every genuinely open question standing between the board 5 requirements review and drawing a fresh schematic, worked one at a time, top-down, with each decision recorded here permanently. Companion to `board8-decision-log.md`. August 2026.*

## In a nutshell

This log has one entry per open question raised by the board 5 requirements review (compiled from `board5-interconnect-design.md`, `kestrel-strategy.md`, `power-part-selection.md`, `kicad-schematic-plan.md`, `schematic-review-checklist.md`, and the real build log — never from the old schematic files being discarded). Each entry starts **Status: OPEN**. As we resolve one, its status flips to **DECIDED**, with the decision, the reasoning, and the date filled in — never edited away afterward, so this becomes the permanent record of *why* the fresh schematic looks the way it does. Work top-down; don't skip ahead.

Cross-references to `kestrel-master-feature-inventory.md`'s Gap list (G1–G23) are noted where the same underlying issue appears there.

---

## B5-1 — The J56 signal list is incomplete

**Status:** OPEN

**The question:** `board5-interconnect-design.md` §1 tabulates 14 signals for J56, but build-log 2026-08-30 (i) says J56 carries 17 real single-ended signals, and rev 0.7 says the 24-pin count is "19 real signals + 3 GND + 2 spare" (19 = 17 signals + `+5V_CM5` + `+3V3_CM5`). The doc's prose names `I2C1` (SDA/SCL) and `RP_RUN` as also allocated on the header but never gives their GPIO numbers or header pins. The pre-pivot map in `schematic-review-checklist.md` §2 had `GPIO27 = RP2350 reset`, and I²C1 is conventionally GPIO2/GPIO3 (header pins 3/5) — but neither is stated in a post-pivot document, and this is not to be asserted without confirming it.

**Why it matters:** J56 can't be drawn until every signal on it has a ratified GPIO number and header pin.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-2 — Does the PD circuit actually deliver 5 V, or 13.8 V?

**Status:** OPEN

**The question:** The biggest open item on board 5. Per `board5-interconnect-design.md` §7: the IO Board needs 5 V @ 5 A; `PP5V` is described as feeding "the internal 3 A path"; the 5 A path is `PPHV`, which is a switch; and `VBUS_IN`/`PPHV` are fed from `+13V8_DIG`. A pass switch does not step down — as drawn, the 5 A path would present ~13.8 V on VBUS, which is not a valid PD fixed voltage (5/9/15/20 V) and is not what the IO Board asks for, while the path that *is* 5 V is only rated 3 A. The document itself flags the `VBUS_IN`/`PPHV` tie as "this design's own judgment call, not a copied answer," to be confirmed against TI support or the TPS25751EVM at bring-up.

**Why it matters:** Must be resolved before redrawing sheet 10 — it may change which rail feeds `VBUS_IN`, or require the PD profile to advertise a different voltage. See also feature P12 in the master inventory.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-3 — Two TPS54560B or three?

**Status:** OPEN

**The question:** `board5-interconnect-design.md` §7 and `power-part-selection.md` both say two converters (10 A combined). `kestrel-strategy.md` Ch. 8 §7, `kicad-schematic-plan.md` (detail pass), and build-log 2026-08-27 (f) say a third was added for the 3.3 V rail — and build-log 2026-08-28 (f) names U3/U4/U9 as three converters on the real PCB. Three is almost certainly correct; §7's "two" reads as a stale count carried into the PD reasoning, but this needs an explicit ratification, not an inference.

**Why it matters:** Must be confirmed before drawing sheet 01. See also feature W10.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-4 — Rail sizing was done for a load that no longer exists

**Status:** OPEN

**The question:** `power-part-selection.md` §4 sizes rail A (`+5V_CM5`) for "the CM5 alone, 2.5–3.5 A sustained" and rail B (`+5V_PERIPH`) for "USB host + M.2 + LDOs." The CM5, the M.2 slot, and the USB host port are all now on the IO Board. Rail A's only documented load is now the TPS25751's `PP5V`; rail B has no clearly documented remaining load.

**Why it matters:** The whole rail split needs re-derivation against real post-pivot loads — nowhere in the docs has this been done. Related to Gap G8 (stale rear-I/O content) and feature W10.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-5 — Rail net-name inconsistency

**Status:** OPEN

**The question:** `kicad-schematic-plan.md` house conventions list `+3V3` and `+5V_CM5`. `board5-interconnect-design.md` §7 says the real, existing globals are `+5V_CM5` and `+3V3_CM5`, and build-log 2026-08-30 (c) uses `+3V3_CM5` for J60's pull-ups. The "..._CM5" suffix is now misleading since no CM5 is on this board.

**Why it matters:** Pick one canonical name for the 3.3 V (and 5 V) rail and use it everywhere in the fresh schematic.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-6 — `CM5_HALT_REQ`/`CM5_HALTED_n` on IO Board J2?

**Status:** OPEN

**The question:** §2 of the interconnect design states these signals don't appear on the IO Board's J2 by those names, and asks whether they were board-5-local signals derived from `PWR_BUT` in the old design. §1 later resolves their source (board 8's supervisor via J50) and puts them on J56/GPIO7/GPIO6 — which effectively answers it — but §2's flagged question was never formally struck through.

**Why it matters:** Confirm that GPIO7/GPIO6 on the 40-pin header is the whole answer and that nothing on the IO Board's J2 is needed for the halt handshake, before treating this as closed. Related to feature W8.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-7 — Six layers: still justified?

**Status:** OPEN

**The question:** The board really is 6 layers (In2.Cu `+13V8_DIG` plane confirmed live 2026-08-30 (i)), but `kestrel-board-book.md` Ch. 5 says "the six-layer, 100 mm-and-up sizing work done under the old architecture is now moot for this board specifically (though the noise-isolation reasoning ... may still apply)." No post-pivot decision reaffirms it.

**Why it matters:** Low risk either way — just needs an explicit ratify-or-change call rather than staying silently un-re-decided into the fresh layout.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-8 — Mounting-hole coordinates are not written down anywhere

**Status:** OPEN

**The question:** Only "moved H3/H4 to the real new 120.1×130.1 mm corners" is recorded (commit `125e521`). The original 100×100 positions were (5,5)/(95,5)/(5,95)/(95,95) with one hole later pushed to the right edge — no document states the real current H1–H4 coordinates.

**Why it matters:** Extract the real H1–H4 coordinates from the existing `.kicad_pcb` (which is being kept, unlike the schematics) rather than assuming a 5 mm corner inset. Relates to Gap G11/E11 (enclosure/standoff planning).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.1 — 24LC512 exact stocked SKU

**Status:** OPEN

**The question:** A candidate 24LC512 (for the USB-PD profile EEPROM) is confirmed as the right part class, but the exact stocked SKU/package variant is not locked.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.2 — Pico 2 mounting: solder-down or socketed?

**Status:** MOOT — closed 2026-09-15. Decision-audit item 4 replaced the Pico 2 module with a **bare RP2350B placed by the fab house**, so there is no module to solder or socket. The stacking-height input this blocked (Open Item 23) now uses the RP2350B's QFN-80 package height instead of an 8.5 mm socket.

**The question:** Strategy Q5 leaves open whether the Pico 2 (U6) is soldered down permanently or ships on header sockets so it can be swapped. This also blocks the board5/board8 stacking-height calculation (build log Open Item 23).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.3 — Amp-key switching element

**Status:** OPEN

**The question:** Strategy Q10: relay vs. a rated solid-state switch for Q10 (currently a bare 2N7002 marked "(see note)" in the old design), and the voltage/current/polarity envelope it must survive — legacy gear can key at up to 150 V / 100 mA, sometimes with reversed polarity.

**Why it matters:** Directly closes Gap G3 (the amp-key jack currently has no rated driver at all).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.4 — Shield-can catalog part

**Status:** OPEN

**The question:** Strategy Q4/Q15: the CM5 is gone from board 5, so the original justification for a board-level shield can (over the CM5 + Pico 2 + fast digital traces) is largely moot — but whether *anything* on board 5 still warrants a can (the RP2350/PIO fast digital traces, for instance) is unresolved.

**Why it matters:** Directly relates to Gap G11 (the CM5's shield can is gone and nothing replaces the RF containment it provided — though that containment need may now belong to the IO Board's own enclosure treatment, not board 5).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.5 — Does the GPS daughterboard get its own shield can?

**Status:** OPEN

**The question:** Strategy Q11 remainder: whether the NEO-M9N GPS breakout gets its own can, and where the SMA coax to the active antenna runs relative to it and the rest of the board.

**Why it matters:** Relates to feature C7 (GPS as an EMC aggressor as well as victim, mandatory V1 birdie-survey row).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.6 — GPS breakout header (J55) pin order

**Status:** OPEN

**The question:** J55's pin order was drawn from the SparkFun NEO-M9N's product description, not verified against the physical board.

**Why it matters:** Per the project's standing "never guess a technical value" rule — this must be checked against the real breakout board (or its datasheet pinout diagram) before J55 is drawn fresh.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.7 — Does the DATA jack (J25) survive to production?

**Status:** OPEN

**The question:** Strategy Q12: whether the rear 6-pin mini-DIN DATA jack is worth keeping at all, given Route 2 (USB Audio Class 2 gadget) may be sufficient. New weight on the "survive" side comes from the owner's already-owned SCS P4dragon DR-7800 PACTOR modems, which would use exactly this jack's audio/PTT pins.

**Why it matters:** Directly gates Gap G4 (the DATA jack's signals currently go nowhere) and Gap G20 (`ModeSm` has no DATA mode).

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.8 — Exact cable-assembly SKUs for every shielded link

**Status:** OPEN

**The question:** Length and connector-end orientation for every shielded cable (J56/J57/J58/J59/J60/J61 and their IO Board counterparts) — deliberately deferred until the enclosure's real cable runs are fixed.

**Why it matters:** Confirmed as intentionally deferred, not overlooked — do not resolve until the enclosure pass (Gap G21/E7 territory). Recorded here so it isn't lost.

**Decision:** _(deliberately deferred to the enclosure pass — not a rebuild blocker)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-9.9 — Board 7 front-panel harness connector has no reference designator

**Status:** OPEN

**The question:** No document assigns a reference designator to the connector on board 5's side of the front-panel harness beyond J53 (which is only a 3-pin SDA/SCL/GND trunk — see Gap G6 for why that's incomplete).

**Why it matters:** Needs a real connector spec (pin count, keying, mating part) once Gap G6's interrupt-line and `+5V_PANEL` questions are resolved.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-10 — Copper routing is essentially all still to do

**Status:** OPEN

**The question:** Only `PPHV`/`VBUS_IN`'s via-fanout into the `+13V8_DIG` In2.Cu plane was ever routed on the old (now-discarded) layout. J56's signals, J58's single-ended pair plus 6 real DSI differential pairs, the U10↔U11 I²C bus, and the PD circuit's external runs would all need routing on the fresh layout. J57 correctly needs no routing — its two signals are a pure cable-landing point with no other on-board endpoint. This is a known scripted-router failure mode (the project's own router has previously reported "DRC-clean" on boards with real shorts).

**Why it matters:** This is a Stage 4 (routing) task, not a schematic-drawing decision — recorded here so it isn't forgotten once the fresh schematic and layout exist. Directly Gap G23. Tooling is ready: FreeRouting 2.3.0 + portable Java 25, confirmed working in this environment 2026-08-30.

**Decision:** _(deferred to Stage 4 — not a schematic-drawing blocker)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B5-11 — How the IO Board's rear I/O cluster mounts against the chassis panel

**Status:** DECIDED (approach) — exact part numbers and clearances pending photo/dimensional review

**The question:** The real CM5 IO Board hardware arrived 2026-08-31. Direct inspection of the real board (confirmed against Raspberry Pi's own PCB file, `hardware/kicad/vendor/cm5io-rev2/CM5IO.kicad_pcb`) shows both HDMI jacks (J22, J10), the Ethernet magjack (U3), the USB-A port (J12), and the USB-C power port (J11) are all on the same physical edge of the board, spanning roughly 85 mm of the board's 160 mm length. This creates a real conflict: Ethernet and HDMI are supposed to use the IO Board's own physical jacks directly (feature N4/U2 — board 5's duplicate circuits for those were dropped as redundant post-pivot), which needs that edge flush against the rear panel. But the same edge carries J11, the *only* path for board 5's TPS25751 circuit to deliver 5 V/5 A into the IO Board (feature P12) — mounting that edge flush against the panel orients J11's socket outward, leaving no way for an internal power cable to reach it from inside the case.

**Why it matters:** This is a real mechanical/EMC integration question, not a board 5 schematic question by itself, but it directly constrains how the P12 power-delivery cable and the P13 panel-facing USB jacks (J59-J62) get built and routed. It also touches the chassis penetration schedule (feature E3) and the "shielded cable on every link" standing rule (feature P11).

**Decision:**
1. **Ethernet, HDMI, and USB-A** mount as panel pass-throughs, not by putting the IO Board's own edge flush against the panel: the board sits set back from the rear panel, and each of these three ports reaches the panel through a **shielded, metal-shelled keystone-style jack with full 360° shield termination bonded to the chassis at the panel**, fed by a **shielded pigtail cable (shield bonded at both ends)** running back to the IO Board's real connector. This is the same standing "shielded cable on every link" discipline already applied elsewhere in the design (feature P11), not a new exception — a plain unshielded consumer keystone jack is explicitly rejected; the part class must be the shielded/bonded kind used in rack and enclosure panel-penetration applications.
2. **J11 (the IO Board's own USB-C port) stays fully internal** — it never needs to be reachable from outside the case. Board 5's power-delivery connection to it (feature P12/P13's J61 cable) is made entirely inside the enclosure. Exact method (a short internal USB-C-to-USB-C cable vs. wires soldered directly to J11's own connector pads, bypassing the plug mechanism entirely) is not yet decided — pending the photo/dimensional review to see how much clearance exists behind J11's real position.
3. **The radio's user-facing "USB-C for data" need is already answered by a different, existing connector**, not by giving J11 external access: board 5's own planned CAT/gadget USB-C jack (feature N2, connector J62) presents the IO Board's OTG/data capability to the panel over its own separate internal cable. J62 lives on board 5 itself and is entirely independent of the IO Board's fixed connector layout — it is not affected by, and does not need to wait on, the J11 mounting question.

**Reasoning:** The owner's original instinct (panel pass-through pigtails for the whole I/O cluster) was correct in shape; the only real constraint on it is the EMC-bonding requirement `kestrel-strategy.md` already places on the Ethernet and HDMI jacks specifically ("a plugged-in Ethernet cable is an antenna, same as HDMI" — the shield/magnetics must bond to chassis at the point of entry). A shielded keystone jack with proper 360° chassis bonding, fed by a shielded pigtail, satisfies that requirement exactly the same way the IO Board's own magjack would if mounted flush — it does not compromise the EMC discipline, it just relocates the bonded boundary from "the IO Board's own edge" to "a dedicated panel-mount jack," which is a completely standard technique in rack/enclosure penetration hardware, not merely office patch-panel practice. Keeping J11 internal-only removes it from the panel-mounting problem entirely rather than trying to solve an unsolvable geometry (an internal cable cannot reach a connector whose mating face points outward through the panel). Recognizing that J62 already answers the "USB-C for data" need avoids inventing a second, redundant external USB-C port.

**Date decided:** 2026-08-31

---

## B5-12 — How the CM5 is cooled inside the enclosure, and who drives its fan

**Status:** **PARTLY DECIDED 2026-08-31** — fan *ownership* is decided (board 8's supervisor, option (b)); the cooling *topology* questions (1, 3, 4, 5, 6 below) remain open pending the enclosure pass. See "Decision" at the end of this entry.

**The question:** The pre-pivot board 5 design gave the CM5 a board-level shield can that doubled as its **thermal path** — gap pad → can lid → chassis (strategy Q15). The 2026-08-29 pivot to the official IO Board deleted that can, and **nothing has replaced it**. `cm5-carrier-architecture-review.md` §7 flags the EMC half of this loss (Gap G11); the *thermal* half has never been tracked at all. So: inside a sealed aluminum enclosure that also contains a 100 W power amplifier, how does the CM5 stay cool enough to hold its DSP deadline?

**A real new fact that opens up options (verified 2026-08-31 from Raspberry Pi's own schematic, not assumed):** the IO Board carries **J14, a 4-pin fan header** — JST `SHBM04B-SRSS-TB`, 1.0 mm pitch — wired **pin 1 `+5v`, pin 2 `PWM`, pin 3 `GND`, pin 4 `TACHO`**. That is a full four-wire fan interface with speed control *and* tachometer feedback, on the same connector and pinout as the Raspberry Pi 5's fan header. The IO Board can therefore drive and monitor a CM5-local fan entirely on its own, independent of board 8.

**Why it matters:** this is not a comfort question. A throttled CM5 misses DSP block deadlines, which is the exact failure the determinism boundary and the Phase 0 gate exist to prevent — thermal throttling would invalidate the architecture's central assumption *after* the boards are built. It also touches the enclosure design, the EMC plan, and the buildability rules simultaneously.

**The sub-questions that have to be answered together:**

1. **Is a CM5-local fan needed at all**, or does the chassis airflow already planned (feature W13, board 8's four-wire PWM fan) move enough air across the compute deck? Cannot be answered until the enclosure's internal airflow path exists.
2. **Who owns the CM5's fan if there is one** — the IO Board's own J14, or board 8's always-on ATtiny supervisor? The project's power-authority rule puts fan control on the supervisor precisely because it must work during boot, during a CM5 crash, and through shutdown (Strategy Ch. 9 §6). A fan on J14 is controlled by the CM5 itself, which is exactly the dependency the supervisor rule exists to avoid — but J14 is also already there, already PWM-capable, and already reads back RPM. Genuine trade-off, not an obvious call.

   **Verified 2026-08-31 — the CM5-owns-it option costs literally zero software effort.** Raspberry Pi OS drives this natively: `dtparam=cooling_fan=on` in `/boot/firmware/config.txt` enables a PWM channel and an automatic cooling curve, with four tunable trip points (`fan_tempN` in millidegrees, `fan_tempN_hyst`, `fan_tempN_speed` as PWM 0–255; stock behavior starts the fan near 50 °C and reaches full speed by 75 °C). No custom program is needed for that path. **This makes option (a) cheaper than previously assumed and correspondingly strengthens it against routing the fan to board 8** — but it does not resolve the conflict, because the objection to (a) was never effort, it was authority: a Linux-driven fan holds its last commanded duty cycle if Linux hangs, including 0%. A reported CM5 symptom of the fan going to 100% on shutdown suggests the firmware's transition states have edge cases worth understanding before relying on them. The four real options are: **(a)** CM5 owns it via J14 — free and vendor-supported, violates the power-authority rule; **(b)** route J14's PWM/TACH to board 8's supervisor — respects the rule, costs wiring, and puts board 8 in charge of a fan on a board it does not otherwise touch; **(c)** no CM5-local fan at all, chassis airflow only — simplest electrically, depends on enclosure airflow that does not yet exist to be measured; **(d)** hybrid — CM5 drives it normally, supervisor can override or detect a stall. Whichever is chosen, the *curve* is a separate policy question: a radio wants a gentler, earlier-starting ramp than a desktop, because a fan audibly spinning up mid-contact is a real operating annoyance and the appliance rule says the operator should never have to think about it.
3. **Active or passive on the module itself.** The bundle shipped a **passive** cooler. Raspberry Pi's own official active option is a fan built into the official CM5 IO Case, which reportedly cannot be used together with a module-mounted cooler (they physically interfere). **An EDATEC ED-CM5ACOOLER was ordered 2026-08-31** — see its real specifications below.
4. **Height.** Whatever cooler is chosen sets the compute deck's vertical clearance, which feeds the parked board5/board8 standoff-stacking question (build-log open item 23) and the enclosure height the owner has deliberately left unpinned.
5. **EMC cost.** A fan is a switching motor with a moving conductor sitting in the digital island, and it needs an opening in the shielded volume. Feature E8 already plans a honeycomb waveguide-below-cutoff vent for the chassis fan; a second fan means a second aperture to treat, and a second entry in the birdie survey (V1).
6. **Reliability.** A fan is one of the very few moving parts in the radio. If the CM5 depends on one to hold its deadline, its failure mode needs a defined behavior — most naturally a thermal-foldback path analogous to the PA's (feature T10), not a silent deadline miss.

**The ordered part's real specifications** (EDATEC ED-CM5ACOOLER, PiShop SKU 594-1, $8.95, ordered 2026-08-31). **Source: the vendor's own datasheet specification table**, supplied by the owner 2026-08-31. Every figure independently matches the Mouser and DigiKey catalog listings checked beforehand — three sources in agreement.

| Specification | Value |
|---|---|
| Dimensions (W × D × H) | 56.5 × 41 × 14.1 mm |
| **Installed height** | **14.1 mm** |
| Weight | ~31 g |
| Material | Aluminium profile |
| Input voltage | 5 V DC (3.5–5.5 V), **supplied via the four-pin fan header on the motherboard** |
| Start voltage | ≥ 3.5 V (power on/off) |
| **Fan speed control** | **Pulse-width modulation, with tachometer** |
| Maximum fan speed | 8000 RPM ±15% (at 25 °C, after 3–5 min) |
| Airflow | 1.09 CFM |
| **Noise** | **27.7 dB** |
| Power | 0.75 W; 0.15 ±0.02 A |

**Cooling performance, from the vendor's own test** (CPU on all 4 cores at full load via `sysbench`, 25 °C ambient, steady state):

| Configuration | Stable CPU temperature |
|---|---|
| CM5 + CM5 IO Board (**no cooler**) | **84.3 °C** |
| CM5 + CM5 IO Board + ED-CM5ACOOLER | **57.6 °C** |

The vendor's stated conclusion: a 27 °C reduction, "allowing the Raspberry Pi CM5 CPU [to] run continuously at its maximum main frequency (2400 MHz)" — which implies that without it, it does not.

> **NOTE on reading that baseline correctly:** the 84.3 °C column is **no cooler at all**, not *the passive cooler the bundle shipped*. It therefore does not directly predict what the passive cooler alone would do; that result would land somewhere between the two columns. What it does establish is that a CM5 under sustained full load at 25 °C ambient sits right at the throttle threshold without active cooling — which is exactly the risk the Stage A instructions already guard against, now with a real number behind it instead of an inference.

**What those numbers do to the sub-questions above:**

- **Height (4) looks comfortable.** 14.1 mm for the cooler itself sits well inside the ~20–25 mm standoff-stacking estimate — though the number that actually matters is the *total* stack (IO Board thickness + CM5 module + cooler), which still needs computing rather than assuming.
- **Noise (6, and the "you sit next to this radio" concern) deserves a real listen.** 27.7 dB is quiet in absolute terms, but it is a small high-RPM blower, and blower noise is tonal rather than broadband — tonal noise at a given level is considerably more irritating than broadband noise at the same level. For comparison, the official CM5 IO Case's fan is specified at **21.7 dB with 2.46 CFM** — quieter *and* moving more air, because it is a larger, slower fan with room to breathe. That comparison is the real argument for solving CM5 cooling at the enclosure level rather than on the module, if the airflow path allows it.
- **Sub-question 2 (who owns the fan) is NOT sidestepped — the conflict is real and stands.** An earlier reading of this entry speculated that because the vendor calls it a "temperature-controlled blower," it might self-regulate from its own sensing and thereby dodge the power-authority question. **The datasheet disproves that.** It specifies "5 V DC supplied via the four-pin fan header on a motherboard" and "pulse width modulation control with tachometer" — so the blower is driven and monitored by the host, exactly like any standard Raspberry Pi fan. "Temperature-controlled" describes the *system* behavior (the host varies PWM duty from the SoC's temperature), not autonomous regulation inside the fan. Consequence: whichever controller owns J14 owns this fan's speed **and** sees its tachometer, and board 8's always-on supervisor — which the project's power-authority rule says should own fan control precisely so it works during boot, a crash, and shutdown — **does not have that wire**. This has to be decided, not assumed away.

**Also evaluated and not recommended: the official Raspberry Pi CM5 IO Case REV 2** (PiShop SKU 3050-1, $15.00). Sheet metal — so genuinely more promising than a plastic case — and it includes a well-specified PWM+tachometer fan (8000 RPM, 2.46 CFM, 21.7 dB). It is nonetheless the wrong answer for Kestrel on four counts: (a) its shielding is dominated by its own apertures — side cutouts for HDMI, Ethernet, USB-A, USB-C and the SD slot, plus fan venting and a wireless-antenna hole — and the product makes **no EMI/RFI claim at all**; (b) those cutouts assume the case *is* the outer enclosure, directly contradicting B5-11's decision to set the board back and reach the panel through shielded, chassis-bonded pass-throughs; (c) at 170 × 94 × 28 mm it is both taller than the standoff budget and larger in footprint than the bare IO Board; (d) its case fan reportedly interferes with any module-mounted cooler, making it an either/or with the part already ordered. **The underlying idea — a bonded metal containment volume around the digital island — remains right, and is exactly what Gap G11 and the Zone D architecture still need; it is the product's shape, not its concept, that fails here.**

**Immediate, separate use:** for the Stage A jitter gate this is not blocking — any external fan aimed at the heat sink is sufficient to keep throttling out of the measurement, and the instructions already require added airflow plus a thermal log. This entry is about the *installed* radio, not the bench test.

**Decision (sub-question 2 only — fan ownership):** **Board 8's ATtiny1626 supervisor owns the CM5's cooling fan — option (b).** The fan's four wires (+5 V, PWM, GND, TACH) run to board 8, not to the IO Board's J14, which is left unused. The CM5 **advises** by reporting its SoC temperature to the supervisor over the `I2C_SUP` link that already exists between them; the supervisor **decides**, runs the fan curve, and reads the tachometer. If the CM5 stops reporting — hung, halted, or not yet booted — the supervisor's fail-safe is to run the fan at full speed rather than hold a stale duty cycle.

**Feasibility, checked against the real design before deciding rather than assumed:**

- **Supervisor pins: free.** Board 8's ATtiny1626 has **five unconnected GPIO** — PC0, PC1, PC2, PC3 and PA1 (verified from `connection-report.md`). Two are needed. The exact pin/peripheral mapping (which timer drives PWM, which pin captures tach) is an ordinary detail-pass item for the datasheet, not a risk.
- **The circuit already exists on this board.** Board 8 drives the chassis fan today as a 4-wire PWM-plus-tach load (`FAN_PWM` on PA2, `FAN_TACH` on PB5, connector J12, with a 10 k pull-up). The CM5 fan is a second instance of a circuit already drawn and already understood, not a new design.
- **Power is trivial** — 0.75 W, 0.15 A at 5 V, from a supervisor-gated rail, which is exactly the behavior wanted.
- **The firmware does not exist yet**, so a second fan channel costs nothing to add now. It shares its code with the chassis fan.
- **Also noted:** the CM5 module's own `FAN_PWM`/`FAN_TACHO` pins were left **unconnected** in the discarded board 5 design, so nothing is being undone; post-pivot those signals exist only on the IO Board's J14, which this decision bypasses.

**Reasoning:** The power-authority rule (Strategy Ch. 9 §6) exists precisely for this case — cooling must work during boot, during a CM5 crash, and through shutdown, and a Linux-driven fan holds its last commanded duty cycle when Linux hangs, including 0%. That the native Raspberry Pi fan control is free and vendor-supported was weighed and rejected as the wrong axis: the objection to CM5 ownership was never effort, it was authority. Supervisor ownership additionally gives the supervisor **thermal visibility it does not otherwise have**, which is what makes a graceful CM5-thermal-foldback possible later, in the same spirit as the PA's three-step foldback (feature T10) rather than a silent deadline miss. Deciding it now, before board 8 is drawn and before its firmware exists, is the difference between a specification line and a board respin — Rule #1 applied deliberately.

**The accepted cost, recorded honestly:** driving PWM from board 8 puts a ~25 kHz switching waveform on a cable crossing the enclosure into the digital island, rather than a few centimeters of trace on the IO Board. This is a real EMC regression in a receiver and is accepted with three required mitigations: shielded cable (the standing rule, feature P11), a ferrite at the zone boundary (the established pattern for internal runs, feature E5), and the fan PWM frequency entered by name into the placed-birdie clock plan (feature C8) and the V1 birdie survey.

**One cheap experiment that could improve on this, to run when the cooler arrives:** four-wire fans conventionally default to **full speed when their PWM input is left undriven**. If this cooler behaves that way, a hybrid becomes available in which board 8 owns only the switched +5 V — still able to force full cooling on a CM5 hang — while the CM5 drives PWM locally over J14, eliminating the long switching line entirely. The trade is that the supervisor loses tachometer visibility and so cannot detect a stalled fan. **This is a two-minute bench test on the real part** (disconnect PWM, observe whether it runs full speed) and is recorded as the documented fallback if the V1 survey later finds the board-8-driven PWM line problematic.

**Consequences to carry forward:** board 8 gains a fan connector, a tach pull-up, and two supervisor pins — logged as **B8-R** in `board8-decision-log.md`, and it joins B8-A's list of board 8 output connectors that must be specified.

**Date decided:** 2026-08-31 (sub-question 2 only; sub-questions 1, 3, 4, 5 and 6 remain OPEN)
