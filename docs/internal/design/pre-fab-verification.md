# Pre-Fab Verification: The Gate Before Ordering Any Board

*What must pass, why, and the tool that checks it — written after a
real session where a custom layout script produced electrical shorts
that its own success count didn't catch, twice. August 2026.*

**In a nutshell:** run `hardware/kicad/verify_board.py <board>` after
every layout change and before every fab order, and do not order until
it prints **ALL CLEAR**. It runs the schematic's electrical check, the
board's own manufacturability check, and confirms every net is fully
connected — using KiCad's own engines, not a script of ours, because
tonight is proof that scripts of ours can be wrong.

## Why this exists

During board 5 and board 8's layout session, a custom Python routing
script reported "27 of 46 nets routed, DRC-clean." It was not clean —
a later, unrelated check (KiCad's real Design Rule Check, run for a
different reason) found 11 real electrical shorts and 57 clearance
violations sitting in that "clean" result, some of them vias drilled
directly on top of an unrelated pad. A second, hand-corrected version
of the same script was written to fix the bug — and it *also* produced
new shorts, just fewer of them.

The lesson is not "the third version of the script will be right." It
is: **never trust the tool that produced the board as the tool that
verifies it.** A script's self-reported success count is a claim, not
a fact, exactly like every other claim this project's house rule
already distrusts by default. The fact came from running KiCad's own
DRC afterward and reading every violation category, not from the
router's own printout.

## What the gate checks, and why each part is there

1. **Electrical Rules Check (ERC) on the schematic.** Catches wiring
   mistakes — a mis-assigned pin, a missing power flag — before they
   ever become copper. Cheap, fast, first line of defense.
2. **Netlist-to-board synchronization.** Every net in the schematic
   must land on a real pad on the physical board. This catches the
   specific failure mode of a PCB edit drifting out of sync with the
   schematic — a part moved, replaced, or re-numbered on one side
   without the matching change on the other.
3. **KiCad's own Design Rule Check (DRC) — the authoritative source.**
   Split into two tiers:
   - **Hard violations (must be zero):** anything that means the
     board won't work or won't manufacture correctly — shorts,
     clearance violations, hole-to-pad clearance, drill sizes out of
     the fab's range, overlapping courtyards, dangling vias. These
     are physics and manufacturing limits, not style choices.
   - **Soft/cosmetic violations (reported, not blocking):**
     silkscreen legibility issues — text overlapping a part, silk
     printed over copper. These affect how easy the board is to read
     at the bench, not whether it works. Worth cleaning up before
     final Gerbers, but not a reason to hold an order.
4. **Zero unconnected items.** A board is not ready to fab while any
   net is still missing a connection — this is checked directly
   against the connectivity engine's own ratsnest count, not inferred
   from a routing script's exit message.
5. **The project's configured design rules meet JLCPCB's real
   capability floor** (0.09 mm minimum clearance/track, 0.15 mm
   minimum hole — their published standard-service numbers), so a
   board that passes KiCad's DRC is also guaranteed physically
   manufacturable by the fab actually building it, not just internally
   consistent.

## What this does *not* replace

- **A human visual pass.** Render the top and bottom of the board and
  look at it. DRC does not know that a part is in a functionally silly
  place (this session found resistors placed nowhere near the circuit
  they belonged to, which is not a rule violation, just bad practice)
  — only a human glance catches that class of mistake.
- **The schematic ratification process** (`layout-ratification-memo.md`
  and its kind) — that verifies the *design* is right. This gate
  verifies the *board* correctly implements whatever design was
  ratified. Both are needed; neither substitutes for the other.
- **Bench bring-up at Phase 5.** DRC proves the board is
  electrically self-consistent and manufacturable. It cannot prove a
  component value is right, that a filter tunes where intended, or
  that a thermal budget holds — those are the bench's job.

## How to run it

```bash
"C:/Program Files/KiCad/10.0/bin/python.exe" hardware/kicad/verify_board.py board5
"C:/Program Files/KiCad/10.0/bin/python.exe" hardware/kicad/verify_board.py board8
```

Exit code 0 and the **ALL CLEAR** banner means safe to generate
Gerbers and order. Anything else means read the printed violations and
fix them — the tool names the exact nets/pads/tracks involved, not
just a count.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-29 | First edition, written the same session the gate caught real defects: board 8's previously-committed auto-routed signal nets had 11 real shorts and 57 clearance violations from an earlier, buggier version of the project's own routing script; a "corrected" second version of that script *also* produced new shorts before FreeRouting (an independent, mature tool) replaced it for board 8's re-route. |
