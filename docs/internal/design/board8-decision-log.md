# Board 8 Decision Log

*Every genuinely open question standing between the board 8 requirements review and drawing a fresh schematic, worked one at a time, top-down, with each decision recorded here permanently. Companion to `board5-decision-log.md`. August 2026.*

## In a nutshell

This log has one entry per open question raised by the board 8 requirements review (compiled from `kestrel-strategy.md` Ch. 7 and Ch. 9, `engineering-analyses.md`, `schematic-review-checklist.md`, `kestrel-board-book.md` Ch. 8, and the real build log — never from the old schematic files being discarded). Each entry starts **Status: OPEN**. As we resolve one, its status flips to **DECIDED**, with the decision, the reasoning, and the date filled in — never edited away afterward, so this becomes the permanent record of *why* the fresh schematic looks the way it does. Work top-down; don't skip ahead.

Cross-references to `kestrel-master-feature-inventory.md`'s Gap list (G1–G23) are noted where the same underlying issue appears there.

---

## B8-A — Missing output connectors — the biggest gap

**Status:** OPEN

**The question:** The rail plan requires board 8 to deliver `+9V_ANA` to boards 3/4, `+5V_DISP` to board 6, `+5V_PANEL` to board 7, and `+13V8_RELAY` to board 9. No connectors for any of these exist in the documented design — the connection report shows `+5V_DISP` terminating at C77/C78/L7/R75 and `+13V8_RELAY` at F2 pin 2 alone, both dead ends. This directly violates the standing rule (Strategy Ch. 7 §4, Rev 1.28): "every inter-board and board-to-panel connection is a defined, keyed connector with a documented pinout — never a bare point-to-point soldered wire." Connector type, pin count, and pinout for all four rails need deciding.

**Why it matters:** This is Gap G7 in the master inventory, and the single biggest hole in board 8.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-B — `GNDA` goes nowhere

**Status:** OPEN

**The question:** The analog ground net connects only to NT1 pin 2. With no analog-rail connector, there is no documented path for AGND to actually reach boards 3/4.

**Why it matters:** Resolves together with B8-A — the analog output connector(s) need a GNDA pin, not just the rail voltage.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-C — Powerpole entry vs. what's drawn

**Status:** OPEN

**The question:** Strategy Ch. 9 §1 and the architecture study both require "13.8 V in on Anderson Powerpoles." The drawn J10 is a 2×M4 bolt-terminal pair labeled "13.8 V battery entry." The Powerpoles are presumably chassis-mounted at the rear panel with a short wire run to J10 — but this relationship is nowhere stated.

**Why it matters:** Decide and document whether J10 stays a bolt terminal (fed from chassis-mounted Powerpoles by a short harness) or whether the requirement should instead be read as "Powerpoles are the external interface, J10 is the board-level terminal" — and write down which, explicitly, so it isn't rediscovered as a contradiction again.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-D — The input filter is missing

**Status:** OPEN

**The question:** The chassis penetration schedule (Strategy Ch. 7 §4) requires at the 13.8 V/23 A entry: "Brute-force filter on board 8 at the connector: feedthrough or pi-filter (CM choke rated 25 A + bypass), reverse/over-voltage protection behind it. The DC lead is the best HF antenna attached to the radio." No common-mode choke or pi-filter appears anywhere in board 8's BOM. This is a stated requirement with no implementation at all — not in the master inventory's Gap list, newly surfaced here.

**Why it matters:** A real, specified EMC requirement with zero parts behind it. Needs a real 25 A-rated CM choke (or feedthrough capacitor pair) selected before the input stage can be drawn.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-E — Bulk holdup capacitance is unspecified

**Status:** OPEN

**The question:** `engineering-analyses.md` §4.3 calls for holdup capacitance sized so a 100 ms sag never reaches the CM5 — "a computed board 8 line item, not a hope." No such capacitor is in the BOM and no value is computed anywhere.

**Why it matters:** Relates to feature W15 (brownout handshake). Needs an actual capacitance calculation against the CM5's real transient current draw, not an assumed value.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-F — Brownout thresholds are not implemented in hardware

**Status:** OPEN

**The question:** `engineering-analyses.md` §4.3 specifies 11.0 V (warn) / 10.5 V (shut down). The supervisor has `VBAT_SENSE`, so this is firmware-implementable — but nothing states whether a hardware comparator is also required, or whether firmware polling the ADC suffices.

**Why it matters:** Directly gates feature W15. A hardware comparator adds parts but removes firmware-timing risk from a safety-adjacent threshold; firmware-only is simpler but ties the threshold to ADC sample timing.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-G — Does soft-start actually gate the PA rail?

**Status:** OPEN

**The question:** Strategy Ch. 9 §4 says soft-start "holds the PA rail (and the rest of the board's outputs) back until the supply has stabilized." But in the drawn design `+13V8_PA` is joined to `+13V8_PROT` through net-tie NT2 — i.e. upstream of the soft-start P-FET Q10, which gates only `+13V8_DIG`. The stated requirement and the drawn implementation disagree.

**Why it matters:** Must be resolved before redrawing the power tree — either the requirement is wrong (the PA rail is deliberately NOT soft-started, since the PA has its own bias sequencing per feature T3/T8) or the implementation needs Q10 moved downstream of NT2.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-H — Where is the analog LDO post-regulation?

**Status:** OPEN

**The question:** Strategy Ch. 7 §5 and Ch. 9 §3 both say "LDO post-regulation on every analog rail (board 8)." The drawn design provides `+9V_ANA` as a switcher "pre-reg feed" with no LDOs on board 8. Whether the LDOs belong on board 8 or on boards 3/4 is never stated.

**Why it matters:** This is Gap G12 in the master inventory. Needs a real decision on which board owns the LDO, plus a part selection once that's settled.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-I — Open question E3 is still open (clock-plan spreadsheet)

**Status:** OPEN

**The question:** "Switching-frequency spreadsheet: every regulator on this board plus the backlight boost, against every amateur band" — Strategy Ch. 9 §8 says it closes at "board 8 detail layout." 840 kHz is chosen for the three TPS54560B copies, but E3 as a whole is not closed. Also open: the eco-mode caveat — the TPS54560B pulse-skips at light load, where its spectrum is no longer the planned fixed 840 kHz.

**Why it matters:** Relates to feature C8 (the placed-birdie clock plan). The eco-mode caveat in particular means a real receive-mode (light-load) birdie sweep is needed, not just a full-load one.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-J — The B8-03 rail-copy audit is recorded as passed, but weakly

**Status:** OPEN

**The question:** `schematic-review-checklist.md` §5 asked for an adversarial pass on "right part? right rail voltages? one converter shareable?"; build log 2026-08-28 (b) records only "jellybean commonality is the right call, per-domain converters are the isolation point, no sharing," plus a watch item: "board 4 confirms its 9 V analog need at its own detail pass." So `+9V_ANA`'s voltage is unconfirmed by its actual consumer.

**Why it matters:** Before re-drawing board 8's `+9V_ANA` rail, get board 4's real confirmation that 9 V (not some other value) is what its analog stages need.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-K — Q3 is open: soft-start hold-off and halt-acknowledge timeout values

**Status:** OPEN

**The question:** Strategy Ch. 9 §8: soft-start hold-off duration and the shutdown-handshake halt-acknowledge timeout are both undetermined, deliberately deferred to "closes at bench measurement during Phase 5 bring-up."

**Why it matters:** Confirmed as an intentional bench-measurement deferral, not an oversight — relates to feature W8. Recorded here so the values get written back into this log once bring-up happens, rather than living only in a lab notebook.

**Decision:** _(deliberately deferred to Phase 5 bench bring-up — not a schematic-drawing blocker)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-L — Q2 is open in part: the board 7 side of the shutdown connector pinout

**Status:** OPEN

**The question:** The shutdown-request architecture itself is closed (board 8 ↔ board 5 via J11/J50 is settled), but "the actual connector pinout across boards 5/7/8" remains partly open. Board 5's side is now settled; board 7's side is not — the power button currently arrives on board 8 via a 2-pin JST-XH (SW1) direct from the panel, with no documented relationship to board 7's own harness.

**Why it matters:** Relates to Gap G6 (the front-panel harness is incomplete at both ends). Needs a real decision on whether SW1 is truly a direct-wired panel switch (bypassing board 7 entirely) or whether it should ride board 7's own harness connector instead.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-M — Board 8's EMC zone is unassigned

**Status:** OPEN

**The question:** Strategy Ch. 7 §2's zone table lists board 8 as "(unzoned)" — "Not yet assigned — formally flagged to the partitioning review (audit queue item (b)) on 2026-08-26" — with the recorded prior that it "likely warrants its own designation near the rear power entry with the shortest possible 23 A path." That review has not happened.

**Why it matters:** Relates to feature E1 (four-zone architecture). Needed before the enclosure pass can place board 8 with confidence.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-N — Outline dimension: 100 × 100 vs 100.1 × 100.1 mm

**Status:** OPEN

**The question:** The schematic plan says the generator drew a 100 × 100 mm outline; a later direct measurement reports 100.1 × 100.1 mm.

**Why it matters:** Trivial in itself, but pick one deliberately for the rebuild rather than letting the discrepancy carry forward silently — matches the project's "never guess a technical value" standard even for something this small.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-O — Tallest-component height is unverified

**Status:** OPEN

**The question:** Build log 2026-08-30 (f) confirmed the Schurter fuse holder's height (11.5 mm) by citation, but explicitly flagged the TO-220 package height (~15–16 mm) as asserted, not verified against a real datasheet.

**Why it matters:** Feeds directly into the parked board5/board8 standoff-stacking estimate (~20–25 mm, master inventory Gap-adjacent item E11). Needs a real datasheet-sourced TO-220 height before that estimate can be trusted.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-P — Shield-can question shared with board 5

**Status:** OPEN

**The question:** `kestrel-board-book.md` Ch. 8 "Where it stands" lists as still open "the shield-can question this board shares with board 5." No decision exists for board 8 specifically.

**Why it matters:** Should likely be decided alongside B5-9.4 (board 5's own shield-can question) and Gap G11, since they're the same underlying "what, if anything, in the digital island still needs a can post-pivot" question.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-Q — Provenance caveat on reference-designator and pin-level data

**Status:** OPEN

**The question:** Everything cataloged about board 8's real net names, reference designators, and connector pin orders comes from `board8-bom.csv` and `connection-report.md`, both generated 2026-08-28 from the schematics that are about to be discarded. They're internally consistent with the narrative docs everywhere cross-checked, and the connection report calls itself "the authoritative connectivity record" — but if reference designators and pin orders (e.g. J11's pin order) are meant to be *requirements* the fresh schematic must match, rather than just *precedent* it's free to improve on, that should be an explicit choice. The schematic review checklist itself flags the supervisor pin map specifically as "arbitrary but frozen once boards exist."

**Why it matters:** Sets the ground rule for how literally the fresh board 8 schematic should copy reference designators/pin orders from the discarded one vs. treating them as free to renumber.

**Decision:** _(not yet decided)_

**Reasoning:** _(not yet decided)_

**Date decided:** _(not yet decided)_

---

## B8-R — Board 8 gains a second fan channel, for the CM5's cooler

**Status:** DECIDED 2026-08-31 (decided in `board5-decision-log.md` B5-12; recorded here because the work lands on board 8)

**The decision:** board 8's ATtiny1626 supervisor owns the **CM5's cooling fan**, in addition to the chassis fan it already drives. The CM5 advises by reporting its SoC temperature over the existing `I2C_SUP` link; the supervisor runs the curve, reads the tachometer, and fails safe to full speed if the CM5 stops reporting.

**Why it lands on board 8:** the power-authority rule (Strategy Ch. 9 §6) — cooling must work during boot, during a CM5 crash, and through shutdown. The alternative (the CM5 driving the fan itself through the IO Board's J14) is free and vendor-supported but leaves the fan holding its last commanded duty cycle, possibly 0%, whenever Linux hangs. Full reasoning, the rejected alternatives, and the accepted EMC cost are in B5-12.

**What board 8 has to grow:**

1. **A second 4-wire fan circuit** — connector, tach pull-up, and drive — mirroring the chassis-fan circuit already on the board (`FAN_PWM` on PA2, `FAN_TACH` on PB5, connector J12, 10 k pull-up on the tach). This is a second instance of an existing circuit, not a new design.
2. **Two supervisor GPIO.** Verified available: PC0, PC1, PC2, PC3 and PA1 are all unconnected today, so five are free and two are needed. Which timer drives the PWM and which pin captures the tachometer is a datasheet detail-pass item.
3. **A 5 V supply for the fan** at 0.75 W / 0.15 A, from a **supervisor-gated** rail so the supervisor genuinely controls whether it spins.
4. **A cable and connector to the CM5's cooler.** The EDATEC cooler terminates in JST-SH 1.0 mm to mate the IO Board's J14; that pitch is too fine to hand-crimp under the buildability rule, so the intended approach is a **bought JST-SH pigtail adapted to a hand-friendly connector** (JST-XH or Molex KK class) at the board 8 end. Exact parts open.
5. **Firmware:** a second PWM channel and tach counter, sharing code with the chassis fan, plus the I²C temperature-report handler and the fail-safe.

**Interactions with other open items:**

- **B8-A** (missing output connectors) — this adds one more board 8 output to specify, and it should be settled in the same pass rather than separately.
- **EMC** — a ~25 kHz switching line now crosses the enclosure into the digital island. Three mitigations are required, not optional: shielded cable (feature P11), a ferrite at the zone boundary (feature E5), and the PWM frequency entered by name into the placed-birdie clock plan (feature C8) and the V1 birdie survey. This is also relevant to **B8-I**, which already flags the clock-plan spreadsheet as unfinished.
- **B8-M** (board 8's unassigned EMC zone) — board 8 now drives a cable into the digital island, which is one more input to that zoning decision.

**A documented fallback:** if the V1 birdie survey finds the board-8-driven PWM line problematic, four-wire fans conventionally run full speed with PWM undriven, which would allow board 8 to own only the switched 5 V while the CM5 drives PWM locally. That trade costs the supervisor its tachometer visibility. It is a two-minute bench test on the real cooler once it arrives.

**Date decided:** 2026-08-31

---

## Process facts carried into the rebuild (not decisions — just don't relitigate these)

- **`hardware/kicad/verify_board.py`** is the standing pre-fab gate (ERC + netlist-to-board sync + KiCad's own DRC, split hard/cosmetic, plus zero unconnected items), created 2026-08-29 after a project-written router reported "DRC-clean" on a board with 11 real shorts. Standing rule: "never trust the tool that produced a board as the tool that verifies it — not even a 'corrected' version of the same tool."
- The last recorded board 8 layout state was `verify_board.py board8` = ALL CLEAR (2026-08-29 (e)) — zero hard DRC violations, zero unconnected items, confirmed a second independent way via KiCad's connectivity engine, with 58 non-blocking cosmetic silkscreen violations outstanding. That result belongs to the PCB being discarded, but it means the *electrical* design was closed out, not abandoned mid-flight — a real, meaningful precedent for the fresh layout to match or beat.
- No board-8-specific vendor reference material exists in `hardware/kicad/board8-power-supervisor/`. Its `fp-lib-table`/`sym-lib-table` register only the shared `kestrel` project library and a read-only `cm5io-vendor` pointer (board-5 material). Nothing there documents an external interface — board 8's interfaces are defined entirely by the narrative docs and the connection report, not by any vendor datasheet.
