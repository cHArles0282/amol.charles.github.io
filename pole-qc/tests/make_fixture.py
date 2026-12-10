"""Builds a tiny synthetic O-Calc workbook that trips each Vital-vs-O-Calc check once (item 037)."""
import openpyxl
from pole_qc.ocalc import SHEETS


def build(path):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    rows = {
        "poles": [["01_037", 40, 3, "SYP", 9.0, "tangent", 0.9, 80.0]],
        "attachments": [
            ["01_037", "TDS", "tds", "cable", "", "TDS fiber", 190, 0, "Y", "", "", "", ""],          # 15' 10" vs Vital 18' 4"
            ["01_037", "SPECTRUM", "comm", "cable", "", "catv", 195, 180, "N", "", "", "", ""],        # opposite side; bolt 5" from TDS bolt
            ["01_037", "TDS", "tds", "guy", "down", "TDS guy", 190, "", "Y", "EHS1/4", "", "", ""],     # not std
            ["01_037", "SPECTRUM", "comm", "guy", "down", "guy", 200, "", "N", "EHS1/2", "MG&E", 8, 90],  # foreign guy on MG&E anchor
            ["01_037", "MG&E", "power", "riser", "", "riser", 220, "", "N", "", "", "", ""],          # 30" above TDS
            ["01_037", "AT&T", "comm", "cable", "", "telco", 250, 180, "N", "", "", "", ""],             # in O-Calc, not in Vital
        ],
        "wires": [
            ["01_037", "MG&E", "secondary", "TRIPLEX2/0", 300, 6, 290],
            ["01_037", "MG&E", "neutral", "#4COPPERSOLID", 1135, 2, ""],
            ["01_037", "MG&E", "primary", "WEIRDWIRE", 500, 1, ""],
        ],
    }
    for n, cols in SHEETS.items():
        ws = wb.create_sheet(n)
        ws.append(cols)
        for r in rows[n]:
            ws.append(r)
    wb.save(path)
