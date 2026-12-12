# Archived vendor Gerbers

> **Not in the public repository (2026-12-12).** Kestrel became public as `KE4CON/Kestrel-Transceiver`, a fresh copy
> without history. Other people's files are not republished here: download them from the source below into
> this folder on your own computer (they are git-ignored, so they stay local). The project's full history,
> including the copies it kept, is preserved in the owner's private `Kestrel-Archive` repository.

Sources are listed under "Sources" below; `SHA256SUMS` lets you check a download is the same file archived on 2026-09-06.


*Local copies of the published Gerber sets for every board Kestrel buys rather than draws, retrieved 2026-09-06. This directory exists so the project's fabrication fallback is real: if K9HZ stops stocking these boards or the T41 refreshes past this generation, these files go to a fab house. See `hardware/k9hz-board-order.md` and decision-audit item 18.*

> **IMPORTANT:** These are **other people's designs**, archived for this project's own build. They are not Kestrel's work, they are not relicensed by being stored here, and they are not redistributed. Provenance and permission are recorded per board in `hardware/k9hz-board-order.md` — read that before fabricating anything from these files.

## Manifest

| File | Kestrel board | Copper layers | Board size / thickness | SHA-256 (first 16) |
|---|---|---|---|---|
| `K9HZ_LPF-Control_Board_V1.10_02-14-24.zip` | Kestrel board 2 | 4 | not specified in the files | `cc23a6470f80b2e2` |
| `K9HZ_LPF-Filter_Board_V1.00_02-04-24.zip` | Kestrel board 2 | 4 | not specified in the files | `e158edfc234e8186` |
| `K9HZ_LPF-TR_Relay_Carrier_Board_V1.00_01-18-24.zip` | Kestrel board 2 | 2 | not specified in the files | `85cb06a85301254a` |
| `T41_BPF_filter_V12.6_20240420_gerber.zip` | Kestrel board 3 | 2 | not specified in the files | `f6251ef55af59477` |
| `T41_Front_Panel_Switch_Matrix_V011_07-11-22_gerber.zip` | Kestrel board 7 | 2 | not specified in the files | `7dd334d1c13f301b` |
| `T41_RF_board_V012.8-080926_gerber_4_layer.zip` | Mule only — not a Kestrel board | 4 | 1.6458 mm, 100.1 x 100.1 mm | `20cc26ed123ae952` |

## Provenance

| File | Whose design |
|---|---|
| `K9HZ_LPF-Control_Board_V1.10_02-14-24.zip` | K9HZ (Bill's own design) |
| `K9HZ_LPF-Filter_Board_V1.00_02-04-24.zip` | K9HZ (Bill's own design) |
| `K9HZ_LPF-TR_Relay_Carrier_Board_V1.00_01-18-24.zip` | K9HZ (Bill's own design) |
| `T41_BPF_filter_V12.6_20240420_gerber.zip` | T41 project (AE0AM / Alain / K9HZ design files) |
| `T41_Front_Panel_Switch_Matrix_V011_07-11-22_gerber.zip` | T41-EP original (V011, 2022) — carryover, not K9HZ |
| `T41_RF_board_V012.8-080926_gerber_4_layer.zip` | T41 project (V12 generation) |

## Sources

- `k9hz-lpf-module/` — https://github.com/DRWJSCHMIDT/K9HZ/tree/main/K9HZ_LPF_Module/K9HZ_LPF_Gerbers
- `t41-v012/` — https://github.com/DRWJSCHMIDT/T41/tree/main/T41_V012_Files/T41_V012_Gerbers

Retrieved **2026-09-06**. Every archive was integrity-checked (`zipfile.testzip()`) on retrieval and all seven passed. Full SHA-256 digests are in `SHA256SUMS`.

## Three things to resolve before fabricating

**1. The T/R relay carrier may be the wrong revision.** The published Gerber is `K9HZ_LPF-TR_Relay_Carrier_Board_**V1.00**_01-18-24` — but Bill's own V12.8 document says the LPF/TR carrier board *was modified for V12.8* specifically to insert an antenna tuner ahead of the antenna-selection switch. **This file predates that change** (January 2024). Either the modification lives only in boards he stocks, or a newer Gerber exists somewhere this archive did not look. Resolve before ordering; ask Bill if it stays unclear. Note that Kestrel has its own board 9 ATU and may not want his insertion topology anyway — in which case V1.00 could be the *preferable* revision.

**2. The BPF zip's internal project name is `T41-exciter-filter-board`.** Every file inside `T41_BPF_filter_V12.6_20240420_gerber.zip` is named `T41-exciter-filter-board-*`, and the KiCad `ProjectId` in the Gerber headers says the same (KiCad 8.0.1, created 2024-04-21). The board is **150 × 150 mm, 2 layers**. The most likely explanation is that the BPF was laid out by reusing the exciter/transmit filter project and the project was never renamed — a separate, older `T41_xmit_Filter_V011_07-13-22_gerber.zip` exists in the same upstream folder, so this is probably not a mixed-up upload. **But it was not confirmed**, and fabricating the wrong filter board is an expensive way to find out. Verify against the BPF BOM's part count (21× MASWSS0179, 11× 74LVC1G04GW, 1× MCP23017-E/SO — an I²C expander a transmit filter would have no use for) or ask Bill before ordering.

**3. `report.txt` is empty (0 bytes) upstream.** Archived as-is so the record shows it was checked rather than missed.

## Stackup notes

Only the T41 RF board ships a Gerber job file (`.gbrjob`) carrying real stackup data: **4 layers, 100.1 × 100.1 mm, 1.6458 mm thick**. The other six sets specify **no thickness and no material** — layer counts above were derived by reading the actual copper layers present in each archive, not from any vendor statement. For a fab order, 1.6 mm FR-4 is the safe default and matches the one board that does declare itself; confirm with Bill for the LPF module, whose filter and control boards are **4-layer** and therefore the ones where getting it wrong costs the most.
