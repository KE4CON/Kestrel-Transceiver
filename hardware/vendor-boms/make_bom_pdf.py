"""Generate a printable consolidated BOM document from the vendor BOM files.

Reads the same source files as the workbook build, emits markdown, then hands
off to docs/internal/design/md_to_pdf.py. Columns that are empty in a whole
table are omitted for printability; cell text is otherwise verbatim.

Usage: python make_bom_pdf.py
"""
import csv
import pathlib
import re
import subprocess
import sys

import openpyxl

HERE = pathlib.Path(__file__).parent          # hardware/vendor-boms
REPO = HERE.parents[1]
MD = HERE / "consolidated-boms.md"
PDF = REPO / "docs" / "published" / "Kestrel_V12.6_Component_BOMs.pdf"

SOURCES = [
    ("Main Board V12.6", "T41_Main_Board_BOM_V12.6.xlsx", 1,
     "Reference radio host board. Option sheets included."),
    ("RF Board V012.8", "T41_RF_Board_BOM_V012.8.xlsx", 2,
     "BOM dated 06-16-26. Order 2 boards: reference radio + development mule."),
    ("BPF Board V12.6", "T41_BPF_Board_BOM_V12.6.xlsx", 2,
     "Kestrel adopts this board outright (board 3)."),
    ("BPF Inductor Winding Table", "T41_BPF_Inductor_Winding_Table.xlsx", 0,
     "Build aid: toroid winding lengths, turns, cores. Not a purchase list."),
    ("LPF Module - 100 W Filter Board", "K9HZ_LPF_100W_Filter_Board_BOM.xlsx", 1,
     "The dedicated 100 W filter variant."),
    ("LPF Module - Control Board", "K9HZ_LPF_Control_Board_BOM.xlsx", 1,
     "Read Me sheet explains the option groups."),
    ("LPF Module - T/R Carrier Board", "K9HZ_LPF_TR_Carrier_Board_BOM.xlsx", 1,
     "Third board of the LPF module."),
    ("Front Panel Electronics", "K9HZ_Front_Panel_Electronics_BOM_V012.6.xlsx", 2,
     "One set per radio: reference + Kestrel board 7."),
    ("Switch Matrix Board", "K9HZ_Switch_Matrix_Board_BOM_V012.6.xlsx", 2,
     "One set per radio."),
    ("Dual Encoder Board", "K9HZ_Dual_Encoder_Board_BOM.xlsx", 4,
     "Dual-encoder board: 2 per radio x 2 radios."),
    ("Si5351 Oscillator Daughterboard", "T41_si5351_Oscillator_Daughterboard_BOM.xlsx", 1,
     "Second VFO at I2C 0x61 - enables Phoenix dual-VFO features."),
    ("Dual PE4312 Attenuator Daughterboard", "T41_Dual_PE4312_Attenuator_BOM.csv", 1,
     "Confirm with Bill whether the V012.8 RF board still needs it."),
    ("Display Driver Adapter V2.00", "T41_Display_Driver_BOM_V2.00.xlsx", 1,
     "RA8875 display adapter - ask Bill to include this PCB."),
    ("100 W PA (RD100HHF1)", "K9HZ_100W_PA_RD100HHF1_BOM.csv", 1,
     "Kestrel board 1 candidate."),
    ("100 W PA Temperature Monitor", "K9HZ_100W_PA_TempMonitor_BOM.csv", 1,
     "Companion board to the 100 W PA."),
    ("20 W PA V2.4", "K9HZ_20W_PA_BOM_V2.4.xlsx", 1,
     "Makes the reference T41 transmit-capable."),
]


def esc(v):
    s = "" if v is None else str(v).strip()
    return s.replace("|", "\\|").replace("\n", " ")


def table_md(rows):
    """rows: list of tuples. Emit a markdown table, dropping all-empty columns."""
    rows = [r for r in rows if any(esc(c) for c in r)]
    if len(rows) < 2:
        return ""
    ncol = max(len(r) for r in rows)
    rows = [tuple(list(r) + [None] * (ncol - len(r))) for r in rows]
    keep = [i for i in range(ncol) if any(esc(r[i]) for r in rows)]
    if not keep:
        return ""
    out = []
    hdr = [esc(rows[0][i]) or " " for i in keep]
    out.append("| " + " | ".join(hdr) + " |")
    out.append("|" + "|".join(["---"] * len(keep)) + "|")
    for r in rows[1:]:
        out.append("| " + " | ".join(esc(r[i]) for i in keep) + " |")
    return "\n".join(out)


parts = [
    "# Kestrel V12.6 Component BOMs",
    "*Vendor-published bills of materials for the K9HZ board order, compiled "
    "verbatim from the DRWJSCHMIDT/T41 and DRWJSCHMIDT/K9HZ repositories, "
    "August 2026. Columns empty in the source are omitted for print. "
    "Quantities in each table are per ONE board; multiply by the board count "
    "in the order list.*",
]

for title, fname, qty, note in SOURCES:
    path = HERE / fname
    qtxt = f"Boards to order: **{qty}**. " if qty else ""
    parts.append(f"## {title}")
    parts.append(f"{qtxt}{note} *(source: `{fname}`)*")
    if fname.endswith(".csv"):
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
            rows = [tuple(r) for r in csv.reader(fh)]
        t = table_md(rows)
        if t:
            parts.append(t)
    else:
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        for ws in wb.worksheets:
            rows = list(ws.iter_rows(values_only=True))
            t = table_md(rows)
            if not t:
                continue
            if len(wb.worksheets) > 1:
                parts.append(f"### {ws.title}")
            parts.append(t)
        wb.close()

MD.write_text("\n\n".join(parts), encoding="utf-8")
print("wrote", MD)

r = subprocess.run(
    [sys.executable, str(REPO / "docs" / "internal" / "design" / "md_to_pdf.py"),
     str(MD), str(PDF)],
    capture_output=True, text=True)
print(r.stdout.strip() or r.stderr[-800:])
