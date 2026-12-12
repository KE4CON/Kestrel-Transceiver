# CM5 IO Board reference design — provenance

> **Not in the public repository (2026-12-12).** Kestrel became public as `KE4CON/Kestrel-Transceiver`, a fresh copy
> without history. Other people's files are not republished here: download them from the source below into
> this folder on your own computer (they are git-ignored, so they stay local). The project's full history,
> including the copies it kept, is preserved in the owner's private `Kestrel-Archive` repository.

Source: Raspberry Pi Product Information Portal, "CM5 IO Board, revision 2, KiCAD files" (RP-008099-DD-1): <https://pip.raspberrypi.com/categories/1098-design-files>. Unzip it here. The `fp-lib-table`/`sym-lib-table` entries of boards 5 and 8 point at this folder; no part on either board uses it (they carry their own copies), so the boards open without it.


**What this is:** Raspberry Pi's official KiCad design files for the
Compute Module 5 IO Board, **revision 2** — kept here as the reference
for Kestrel board 5's CM5 sheet. It carries the exact symbol and
footprint for the CM5's two high-density connectors
(`ComputeModule5-CM5` in `CM5IO.kicad_sym`,
`Raspberry-Pi-5-Compute-Module.kicad_mod` in `CM5IO.pretty/`) plus
Raspberry Pi's own debugged circuits for HDMI, USB 3, Gigabit Ethernet
magnetics, and the M.2 Socket M slot.

**Where it came from:** downloaded 2026-08-27 from the Raspberry Pi
Product Information Portal, "CM5 IO Board, revision 2, KiCAD files"
(RP-008099-DD-1, 3.4 MB zip, portal date 2025-10-06):
<https://pip.raspberrypi.com/categories/1098-design-files>

**3D models (updated 2026-08-28):** the `CM5IO.3dshapes/` folder of
manufacturer STEP models was re-fetched at layout time and extracted to
`board5-compute-carrier/CM5IO.3dshapes/` so renders show the vendor
connector bodies. It stays **gitignored** — the vendor README says the
models' terms remain with the original manufacturers, so they are
local render assets only; re-download the zip below to restore them.
Originally the folder of manufacturer 3D
STEP models — the vendor README says their terms remain with the
original manufacturers, they are ~15 MB, and schematic reference work
doesn't need them. Re-download the original zip if layout-time 3D
models are ever wanted.

**How Kestrel uses it:** read-only reference. Symbols/footprints that
board 5 actually uses get **copied** into the project-local Kestrel
library (per `../../kicad-schematic-plan.md`), never edited in place
here — so a future re-download of a newer revision stays a clean drop-in.

The files are authored in KiCad 9 format; KiCad 10 opens them directly.
