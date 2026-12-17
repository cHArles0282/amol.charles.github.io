"""Make a clean team template from any earlier team QC file (*_QC_checked.xlsx).

    python tools/make_template.py SOME_TEAM_QC_checked.xlsx templates/team_template.xlsx

Keeps every sheet, column width, freeze pane and cell style the QC tool copies, and only the structural text
(headers, error categories and their Fix-in, statuses, TOTAL / DETAIL / Legend rows, midspan span-type labels,
application-level checklist lines, the Vital sheet's header rows). All pole, item, height, finding, name and date
values are blanked, and the Vital sheet keeps only its header rows and one styled empty row.
"""
import re
import sys

import openpyxl
from openpyxl.cell.cell import MergedCell

STATUS = {"FIXED", "STILL OPEN", "CHANGED", "NEW", "NOT RE-CHECKED"}
SPAN = {"Not labeled", "Not labeled - confirm", "D/W"}
FIXIN = {"O-Calc", "O-Calc / Vital", "Design (MR) / O-Calc", "Design (MR)", "Design", "Vital", "Vital (pre-existing)"}
PREFIX = ("TOTAL", "DETAIL", "Legend:", "Application-level", "A4", "A6", "A7", "A8", "A9", "A10", "Field ",
          "MG&E pole attachment QC")
CATEGORY = re.compile(r"^[A-Z0-9&/ \-\"'<>.()]+(MG&E[^)]*\)|NESC[^)]*\))?[A-Z0-9&/ \-\"'<>.()]*$")
POLE_ID = re.compile(r"\b\d{2}G\d+-[A-Z]+\d+")


def _is_vital(ws):
    return any(str(c.value or "").strip() == "QC FINDINGS" for r in ws.iter_rows(max_row=5) for c in r)


def _keep(ws, c, pe_cats):
    v = c.value
    if v is None or not isinstance(v, str):
        return False
    s = v.strip()
    if POLE_ID.search(s):
        return False
    if c.row == 1 or s in STATUS or s in SPAN or s in FIXIN or s.startswith(PREFIX) or s in pe_cats:
        return True
    if c.column > 1 and str(ws.cell(c.row, c.column - 1).value or "").strip() == "Legend:":
        return True
    return s in ("Category", "Poles", "Item", "Pole #", "Error", "Status", "Previous finding", "Current finding",
                 "DETAIL BY ERROR")


def _vital_keep(c):
    s = str(c.value or "").strip()
    if c.row == 3:
        return True
    if c.row > 3 or not isinstance(c.value, str):
        return False
    return s.endswith((":", "#", "Sheet", "Surveyor")) or s.startswith("Applicant") or "MG&E /" in s


def main(src, dst):
    wb = openpyxl.load_workbook(src)
    pe_cats = set()
    if "Pivot_By_Error" in wb.sheetnames:
        pe = wb["Pivot_By_Error"]
        pe_cats = {str(r[0]).strip() for r in pe.iter_rows(min_row=2, values_only=True)
                   if r[0] and isinstance(r[0], str) and CATEGORY.match(r[0].strip()) and not POLE_ID.search(r[0])}
    for ws in wb.worksheets:
        if _is_vital(ws):
            for row in ws.iter_rows():
                for c in row:
                    if not isinstance(c, MergedCell) and not _vital_keep(c):
                        c.value = None
            if ws.max_row > 4:
                ws.delete_rows(5, ws.max_row - 4)
            ws.title = "Sheet1"
            continue
        for row in ws.iter_rows():
            for c in row:
                if not isinstance(c, MergedCell) and c.value is not None and not _keep(ws, c, pe_cats):
                    c.value = None
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.comment:
                    c.comment = None
    wb.properties.creator = None
    wb.properties.lastModifiedBy = None
    wb.save(dst)
    print("template:", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
