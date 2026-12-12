# Board 8: Fixing the Last Four Zone Islands by Hand

*A step-by-step KiCad guide for the four copper-pour connections that scripted routing could not close on the power-supervisor board. August 2026.*

## In a nutshell

Board 8's `+13V8_PROT`, `+13V8_PA`, and `RVP_OUT` copper pours each filled
as two or three separate, disconnected pieces instead of one connected
shape, and a fourth pour (`dig_escape`) never got a via down to the
digital power plane. All four need one short hand-drawn track or via to
bridge them. This guide gives the exact clicks. Budget about 15 minutes.

## Before you start

1. Open the project and double-click `board8-power-supervisor.kicad_pcb`
   to open it in KiCad's PCB Editor (or open the Kestrel project window
   and click **PCB Editor**).
2. Make sure filled zones are visible: look at the **left-hand toolbar**
   (the vertical strip of icons on the left edge of the window). Two of
   its icons control this — one shows a solid filled square ("Show zone
   filled areas"), the other shows a square outline only ("Show zone
   outlines only"). Copper pours are shown filled by default; if yours
   look like empty outlines instead of solid color, click the "Show zone
   filled areas" icon.
3. To find a part fast: press **Ctrl+F**, type the reference designator
   (for example `D12`), and press Enter. KiCad jumps to it and highlights
   it in the layout.
4. To draw a track: click the **Route Tracks** tool in the left-hand
   toolbar (it looks like a jagged line), or press the **X** key. Click
   once to start a segment, move the mouse, click again to end it, then
   press **Esc** to stop drawing.
5. To place a via instead of a track: press the **V** key.

> **IMPORTANT:** Always start a new track or via by clicking directly on
> a spot KiCad already recognizes as the right net — an existing pad, an
> existing via, or a net-tie's own body — never on bare, unclicked zone
> fill. If KiCad pops up a dialog asking which net to use, press Esc and
> click on a component pad instead.

6. After each fix below, run **Inspect → Design Rules Checker**, click
   **Run DRC**, and confirm the specific error you were fixing is gone
   before moving to the next one.

## Fix 1 — `23A_prot` zone (three disconnected pieces)

This is the `+13V8_PROT` protected-rail copper pour near the top-right
corner of the board. It filled as three separate islands:

| Piece | Landmarks nearby |
|---|---|
| A | **NT2** (a net-tie part), **D12** |
| B | **Q10**, **R20** |
| C | **C11**, **C10** |

1. Ctrl+F to **D12**, zoom in with the scroll wheel until its pads and
   the copper around it are clearly visible.
2. Press **X**, click on **D12's pin 1 pad** (the left pin — it is on
   `+13V8_PROT`).
3. Draw a line toward **Q10**/**R20** (Piece B). Click to end the track
   on `+13V8_PROT` copper near there — landing on **R20's `+13V8_PROT`
   pad** is a safe, unambiguous target. Press Esc.
4. Press **X** again, start a new track near **Q10**/**R20**, and draw a
   second bridge over to **C11** or **C10** (Piece C). Press Esc.
5. Run DRC.

> **CAUTION:** NT2 is a *net-tie* — a part deliberately placed to join
> `+13V8_PROT` and `+13V8_PA` into one electrical point. If a track you
> draw very close to NT2 seems to change which net it belongs to, route
> your bridge a few millimeters further from NT2's body instead.

## Fix 2 — `23A_pa_feed` zone (two pieces, close together)

The two pieces of this `+13V8_PA` pour are both near **NT2**, one small
and one larger reaching toward **J2**.

1. Ctrl+F to **NT2**, zoom in close.
2. Look for two copper shapes that almost — but don't quite — touch.
3. Press **X**, click on the small piece near NT2, draw a short track
   (a few millimeters) into the larger piece, click to end, Esc.
4. Run DRC.

## Fix 3 — `23A_rvp_out` zone (two pieces)

| Piece | Landmarks nearby |
|---|---|
| A | **Q12**, **D12** |
| B | **R20** |

1. Ctrl+F to **Q12**, zoom in.
2. Press **X**, start on **Q12's middle pin** (pin 2, wired to
   `RVP_OUT`), draw toward R20's area, click to end on R20's `RVP_OUT`
   pad or the nearby pour, Esc.
3. Run DRC.

## Fix 4 — `dig_escape` needs a via down to the digital power plane

This one is different from the other three: it is a small pour on the
**top copper layer** near **NT1** / **Q10** / **J2** that never got a
via connecting it down to the `+13V8_DIG` plane on an inner layer.

1. Ctrl+F to **NT1**, zoom in on the copper pour to its right, toward
   the board edge.
2. Press **V** for the via tool.
3. Click once well inside that pour — not near NT1 itself, more toward
   the lower-right corner of the pour shape (roughly two-thirds of the
   way toward the board's right edge, in the lower part of the shape).
4. Right-click the new via → **Properties**, and confirm its net reads
   `+13V8_DIG`. If it shows something else, you clicked outside the
   pour — undo (**Ctrl+Z**) and try again slightly to the left.
5. Run DRC.

> **NOTE:** If DRC still reports the via as not connected on both
> layers, nudge it a millimeter or two. There is likely a thermal-relief
> gap exactly where you first clicked, and moving slightly usually
> clears it.

## Wrapping up

After all four fixes, run **Inspect → Design Rules Checker** one more
time and confirm **0 unconnected items**. Save the file
(**Ctrl+S**), then let the assistant know so `verify_board.py board8`
can give the official all-clear before this board goes to the fab
house.
