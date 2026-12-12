# How Printed Circuit Boards Are Actually Made

*A layers-and-manufacturing primer, written from the real work done on Kestrel's board 8. August 2026.*

## In a nutshell

A printed circuit board (PCB) is a stack of thin copper sheets and thin
insulating sheets, glued together under heat and pressure into one
solid slab, then drilled and plated so that holes through the stack
become the electrical connections between layers. Everything you did
tonight — laying a track, dropping a via, fighting a zone-fill
"island," picking a track width — is a direct consequence of that one
physical fact: a PCB is not drawn, it is built like a very precise,
very thin sandwich.

## Jargon, in plain words

Before anything else, here are the words used constantly below, defined
once so the rest of this document doesn't have to keep stopping.

| Term | Plain meaning |
|---|---|
| **Copper layer** | One thin sheet of copper foil, later etched into the traces and pours you see in KiCad. Board 8 has four: `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`. |
| **Dielectric** | The fiberglass-and-resin insulating material between copper layers. It's what keeps two different copper layers from touching. |
| **Core** | A dielectric sheet that already has copper bonded to *both* faces before the board is built — a small, finished 2-layer board in its own right, used as a building block for a bigger stack. |
| **Prepreg** | A dielectric sheet that is soft/uncured going in — it only becomes rigid *during* the lamination press, which is also how it glues neighboring copper layers together. |
| **Trace / track** | A single strip of copper carrying one signal or one supply rail from point A to point B. Same thing, two names. |
| **Pour / zone / plane** | A large filled area of copper on one layer, usually one whole net (commonly `GND` or a power rail), rather than a single point-to-point trace. |
| **Via** | A small plated hole that carries copper connection from one layer to another. |
| **Netclass** | A rule set (track width, via size, clearance) applied automatically to every net matching a name pattern — this is what set Q10's default track width to 8mm tonight. |
| **DRC** | Design Rule Check — KiCad's automated pass that verifies every clearance, connection, and manufacturing rule before a board is trusted to fab. |
| **Gerber files** | The actual files sent to the fab house — one file per layer, in a format fab equipment has read since the 1980s. |

## Why a board needs more than one layer at all

A single sheet of copper on a single sheet of insulator (a "1-layer"
or "2-layer" board) can only carry so many wires before they run out
of room and start needing to cross each other — which copper on the
*same* layer physically cannot do without touching. Two-layer boards
solve *some* of that by using the top and bottom as two independent
tracks-only surfaces, connected by vias where a signal needs to hop
from one side to the other.

Kestrel's board 8 needed more than two layers for two different
reasons, both real:

1. **Not enough room to route everything on just two surfaces** —
   dozens of signals need to cross paths without touching.
2. **A clean, low-resistance return path for power and ground.** A
   trace only a few tenths of a millimeter wide struggles to carry
   real current or to give a clean, low-inductance return path for
   fast switching currents. A whole *layer* dedicated to nothing but
   ground, or nothing but one power rail, solves both problems at
   once — which is exactly what `In1.Cu` (`GND_plane_In1`) and
   `In2.Cu` (`DIG_plane_In2`) are on board 8.

> **NOTE:** This is also why board 5 moved from 4 layers to 6 during
> this project's design phase — more signal density needed more
> dedicated plane layers to keep noise under control, a decision
> already tracked in this project's own
> `docs/internal/design/board5-layout-sizing-review.md`.

## How a multi-layer board is actually built

Here is the real manufacturing sequence a fab house runs — not a
metaphor, the literal steps:

1. **Start with a core** — a thin rigid sheet with copper foil already
   bonded to both faces (this becomes two of your inner layers, e.g.
   `In1.Cu` and `In2.Cu`).
2. **Etch the core's copper** into whatever shape those two inner
   layers need (the ground pour, the digital-power pour, and so on) —
   done with the core on its own, before it's buried inside anything.
3. **Stack the sandwich**: a sheet of prepreg, then a sheet of raw
   copper foil (this will become `F.Cu`), on one side of the core; the
   same on the other side (this becomes `B.Cu`).
4. **Laminate**: the whole stack goes into a heated press. The
   prepreg's resin melts, flows slightly to fill any gaps, and cures
   into a solid, rigid insulator — permanently gluing every layer to
   its neighbors in one single operation. After this step, the board
   is one solid slab; there is no more separating the layers, ever.
5. **Drill.** Every via and every through-hole component pad gets a
   physical hole drilled mechanically (a real drill bit, spinning very
   fast) straight through the parts of the stack that hole needs to
   pass through.
6. **Plate the holes.** A thin layer of copper is chemically deposited
   onto the inside wall of every drilled hole, which is what makes a
   via a *via* — an electrically continuous barrel of copper
   connecting whichever layers its ends touch — instead of just an
   empty hole.
7. **Etch the outer copper** (`F.Cu` and `B.Cu`) into their final
   shape, the same way the inner layers were etched in step 2.
8. **Solder mask**: a thin, usually green, insulating coating is
   printed over both outer copper layers everywhere *except* where a
   pad needs exposed copper to accept solder later. This is what stops
   solder from bridging between two adjacent pads during assembly.
9. **Silkscreen**: the white (or other color) text and outlines you
   see labeling parts — `D12`, `+13V8_PROT`, and so on — printed on
   top of the solder mask. Purely a human-readability layer; it
   carries no electrical function at all.
10. **Surface finish**: a thin protective/solderable coating (commonly
    HASL, ENIG, or OSP) applied to whatever bare copper the solder
    mask left exposed, so it doesn't oxidize before assembly.

![4-layer stackup cross-section](pcb-stackup-diagram.svg)

> **IMPORTANT:** Steps 1–4 happen *once*, permanently. Every via
> you place in KiCad has to be drillable in step 5 and platable in
> step 6 — which is exactly why a via has a minimum size, and why a
> "blind" or "buried" via (below) is more expensive: it needs an
> *extra*, separate lamination-and-drill cycle before the rest of the
> board is finished.

## The layer names you actually saw tonight

KiCad's Layers panel lists a lot more than just copper. Here's what
each group in board 8's file actually is:

| Layer name | What it physically is |
|---|---|
| `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu` | The four real copper layers — the only ones that carry electricity. |
| `F.SilkScreen`, `B.SilkScreen` | The printed labels (part references, outlines). No copper, no function beyond readability. |
| `F.Mask`, `B.Mask` | Where solder mask is *removed* — i.e., this layer marks the pads that will be left bare for soldering. |
| `F.Paste`, `B.Paste` | Used only to generate the stencil for machine-applied solder paste during assembly — not present on the finished board at all. |
| `F.Courtyard`, `B.Courtyard` | An invisible "keep other parts out" boundary around each footprint, checked by DRC, never fabricated. |
| `Edge.Cuts` | The literal outline the board gets cut to — this is what tells the fab house the physical shape and size of the board. |
| `F.Fab`, `B.Fab` | Reference-only assembly drawing layer, not fabricated. |

`In1.Cu` and `In2.Cu` on this board aren't "signal layers that happen
to be inside" — they're *plane* layers, meaning almost their entire
area on that layer is one single pour (`GND_plane_In1`,
`DIG_plane_In2`), with only small clearance gaps cut out around
anything that needs to pass through without connecting. That's why
routing a `+13V8_PROT` trace *through* one of those layers tonight
didn't require avoiding the plane by hand — the zone refill
automatically cuts the clearance gap around your new trace.

## Copper pours, zones, and the thermal-relief problem you hit tonight

A "zone" or "pour" is one shape of copper, usually meant to be a
single electrically solid piece, covering a real area instead of a
thin line. Two reasons designs use them:

- **Current capacity and low resistance** — a big shape of copper
  simply carries more current with less voltage drop than a thin
  trace of the same net.
- **A clean return path** — especially for ground, having one big
  connected sheet gives every signal nearby the shortest, most direct
  path back to its return, which matters a great deal for noise and
  for keeping fast digital or RF signals well-behaved.

When something else (a via, a through-hole pad) needs to connect
*into* a pour, KiCad has two ways to make that joint:

![Thermal relief vs. solid connection](pcb-thermal-relief-diagram.svg)

- **Thermal relief** — the pour connects through a small number of
  thin copper "spokes" instead of solid contact all the way around.
  This exists for a real, physical, hand-assembly reason: soldering a
  component lead into a hole surrounded by a *huge* solid copper pour
  is genuinely difficult, because that much copper wicks the soldering
  iron's heat away as fast as you can put it in, and the joint can
  fail to melt properly. Thin spokes limit how much copper touches the
  lead directly, so a hand-held iron can actually get the joint hot
  enough.
- **Solid ("flashed") connection** — full contact, no spokes. Better
  electrically (more current capacity, lower resistance), but harder
  to hand-solder, and it's what you'd want for something that's never
  hand-soldered anyway, like a machine-placed via with nothing to
  solder to it at all.

This is exactly what went wrong with the `dig_escape` zone tonight:
its overlap with the main digital-power plane was barely 1.5mm tall —
not enough physical room for a thermal-relief spoke to actually reach
solid copper on the other side, even though the via's *center point*
was geometrically inside both zones. Forcing a solid connection
(`ZLO_FORCE_FLASHED`, in KiCad's own terms) helped, but the real fix
was simpler: skip the tight spot entirely and connect through a real
component pad sitting somewhere the plane had plenty of open room.

> **CAUTION:** A geometrically "inside the zone" point is not the same
> claim as "electrically connected to the zone." Tonight is a working
> example of why: always confirm real connectivity (KiCad's own
> connectivity engine, or a fresh DRC pass) rather than trusting that a
> point lies inside a shape.

## Vias: through, blind, and buried

A via is a drilled, plated hole that connects copper on two or more
layers. There are three kinds, and the difference is entirely about
*which* layers the hole actually spans — which in turn is entirely
about *when in the manufacturing sequence* that hole gets drilled:

| Via type | Spans | When it's drilled | Cost |
|---|---|---|---|
| **Through** | Every layer, top to bottom | After the *entire* stack is laminated (step 5 above) | Cheapest — one drilling pass for the whole board |
| **Blind** | One outer layer to one (or more) inner layer, but not all the way through | Must be drilled *before* the final lamination step, on a partial sub-stack | More expensive — needs its own separate lamination-and-drill cycle |
| **Buried** | Inner layer to inner layer only — never visible from outside the finished board at all | Drilled on an even earlier sub-assembly, before that sub-assembly is itself laminated into the bigger stack | Most expensive |

Every via you placed by hand tonight near NT2, Q10, and R20 was a
**blind** via (`F.Cu` to one inner layer) — which is why the software
asked you to pick which inner layer to land on, and why it's a
genuinely more capable (and more expensive to manufacture) technique
than a plain through via. On a hobbyist-volume board like Kestrel's,
this cost difference is real but modest; it becomes a much bigger deal
at high production volumes, which is one more reason professional
designs try to route everything they reasonably can with cheap through
vias first, and reach for blind/buried only where the layout genuinely
needs it — exactly the situation board 8's crowded top layer put you
in tonight.

## Trace width, current, and the `Power_23A` lesson

Copper isn't a perfect conductor — a real current flowing through a
real trace generates real heat, and a trace that's too thin for the
current it carries will heat up, and in the worst case, burn open.
This is a well-understood, table-driven relationship (fabrication
houses and standards bodies like IPC publish current-vs-width-vs-
temperature-rise charts) — a wider trace tolerates more current for
the same temperature rise.

That's exactly why board 8's project settings define a **netclass**
called `Power_23A`, applied automatically to every net whose name
starts with `+13V8` — including `+13V8_PROT`. Its 8mm default track
width isn't an arbitrary KiCad setting; it's sized for the real 23-amp
current this board's protected rail is designed to carry. That default
is *correct* for the main bus — and exactly why it was *wrong*, and
produced that big red "can't start here" circle, the moment you tried
to use it for a short, low-current jumper squeezed between Q10's
2.54mm-pitch pins. The fix (overriding to 0.4mm for that one local
connection) didn't change what the *net* needs to be capable of
carrying overall — the wide pours and the main bus trace elsewhere on
that same net still do the heavy lifting. It only changed the width of
one short local hop where an 8mm-wide anything physically cannot fit.

## Design rules and why DRC exists

A fab house has real physical limits: a minimum trace width and
spacing their process can reliably etch without traces merging or
opening up, a minimum drill size their bits can hold precision on, a
minimum distance between two holes so the material between them
doesn't crack. KiCad's Design Rules Checker (DRC) is a simulation of
those limits, run *before* you ever pay to have a board made.

This project's `verify_board.py` gate goes one step further than
running KiCad's DRC once: it specifically checks that this *project's
own* configured minimum clearance, hole size, and track width are at
least as strict as JLCPCB's published real-world capability floor —
so a board that passes DRC with this project's rules is also
guaranteed physically buildable, not just internally consistent with
whatever numbers happened to be typed into KiCad's settings.

> **SEE ALSO:** `docs/internal/design/pre-fab-verification.md`
> documents the full rationale and the five checks `verify_board.py`
> runs, written after this same project discovered a previous board
> had been recorded as "DRC-clean" while actually carrying eleven
> real shorts.

## From finished layout to a real, physical board

Once a design passes DRC clean:

1. **Gerber export** — KiCad writes one file per copper layer, plus
   drill files, solder mask files, and silkscreen files, in the
   standard Gerber (RS-274X) format every fab house's equipment reads.
2. **The fab house's own DRC** — every reputable fab re-checks your
   Gerbers against their own process limits before accepting the
   order, as a second, independent safety net.
3. **Panelization** — for small boards, the fab often arrays several
   copies onto one larger production panel (sometimes with a small fee
   or free, depending on the house and quantity), then routs or
   v-scores them apart after etching and drilling.
4. **The build sequence above runs for real** — lamination, drilling,
   plating, outer-layer etch, solder mask, silkscreen, surface finish,
   in that order — followed by electrical testing (a "flying probe" or
   bed-of-nails test against your netlist) before the boards ship.
5. **Assembly** — components are placed and soldered, either by the
   builder by hand (this project's whole premise, per
   `docs/internal/design/kestrel-strategy.md`'s buildability
   constraints) or by a contract
   assembler if the SMT parts are ordered pre-populated.

## Glossary

| Term | Meaning |
|---|---|
| Annular ring | The ring of copper left around a drilled hole after drilling — needs to be wide enough that a slightly off-center drill doesn't break through it entirely. |
| Aspect ratio | A via's depth divided by its drilled diameter — a practical limit on how deep a hole can be reliably plated. |
| Clearance | The minimum required gap between two pieces of copper on different nets. |
| Copper weight | How thick a layer's copper foil is, measured in ounces per square foot (1oz ≈ 35 microns) — thicker copper carries more current per trace width. |
| Drill hit | One drilled hole, of any kind (via or component lead). |
| Fab house | The company that actually manufactures the bare board from your files. |
| Impedance-controlled trace | A trace whose width and the dielectric beneath it are deliberately calculated so a high-speed signal sees a consistent electrical impedance along its length — used for Kestrel's DSI/HDMI/PCIe differential pairs. |
| Keepout | A defined area where certain copper, vias, or parts are deliberately excluded by rule. |
| Layer stackup | The specific, ordered list of copper and dielectric layers and their thicknesses that make up one board design. |
| Netlist | The full list of every electrical connection the schematic requires — what DRC's "unconnected items" check is actually verifying against. |
| Panelization | Arranging multiple board copies on one larger manufacturing panel. |
| Prepreg / core | See the jargon table at the top. |
| Silkscreen | The printed reference labels and outlines — cosmetic, non-electrical. |
| Soldermask | The insulating coating that exposes only the pads meant to be soldered. |
| Surface finish | The final protective coating on exposed copper pads (HASL, ENIG, OSP, etc). |
| Via-in-pad | A via placed directly inside a component pad rather than beside it — space-saving, but needs extra process steps (typically filled and capped) so solder doesn't wick down the hole during assembly. |
