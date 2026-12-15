"""Write the QC workbook: findings column on the Vital sheet + the manager's sheet set."""
import re
from collections import Counter, defaultdict

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

BOLD = Font(bold=True)
HDR = PatternFill("solid", fgColor="D9E1F2")


def _sheet(wb, name, header, rows, widths=None):
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = BOLD, HDR
    for r in rows:
        ws.append(r)
    ws.freeze_panes = "A2"
    for i, w in enumerate(widths or [], 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    return ws


def write_report(src_xlsx, out_xlsx, poles, findings, rules, vital_sheet="Sheet1", status=None, missing_ocalc=(), fixed=()):
    wb = openpyxl.load_workbook(src_xlsx)
    cats = rules["categories"]
    findings = sorted(findings, key=lambda f: (f.row, list(cats).index(f.category) if f.category in cats else 99))

    # 1 findings column AC on the Vital sheet
    ws = wb[vital_sheet] if vital_sheet in wb.sheetnames else wb.worksheets[0]
    per = defaultdict(list)
    for f in findings:
        per[f.row].append(f)
    hdr_row = next(r for r in range(1, 12) if str(ws[f"B{r}"].value or "").lower().startswith("pole #"))
    # never overwrite the client's / MG&E's columns: use AC only if that column is completely empty
    from openpyxl.utils import get_column_letter
    col = "AC"
    if any(ws[f"AC{r}"].value not in (None, "") for r in range(1, ws.max_row + 1) if ws[f"AC{r}"].value != "QC FINDINGS"):
        col = get_column_letter(ws.max_column + 1)
    ws[f"{col}{hdr_row}"] = "QC FINDINGS"
    ws[f"{col}{hdr_row}"].font = BOLD
    ws.column_dimensions[col].width = 90
    fixed_by = defaultdict(int)
    for i, _c, _t in fixed:
        fixed_by[str(i)] += 1
    for p in poles:
        fs = per.get(p.row)
        tag = {"Still open": "[OPEN] ", "Changed (still open)": "[CHANGED] ", "New": "[NEW] "}
        lines = [(tag.get(status.get((f.item, f.category, f.text)), "") if status else "") + f"{f.category}: {f.text}" for f in (fs or [])]
        nfix = fixed_by.get(str(p.item), 0)
        if nfix:
            lines.append(f"[FIXED since last round: {nfix} finding{'s' if nfix > 1 else ''} - see QC_Findings_Fixed]")
        ws[f"{col}{p.row}"] = "\n".join(lines) if fs else "\n".join(["QC OK - NO VIOLATIONS FOUND"] + lines)
        ws[f"{col}{p.row}"].alignment = Alignment(wrap_text=True, vertical="top")

    # 2 QC_Findings
    _sheet(wb, "QC_Findings", ["Row", "Item", "Pole #", "Category", "Finding", "Source", "Priority", "Fix in"] +
           (["Status"] if status else []),
           [[f.row, f.item, f.pole, f.category, f.text, f.source,
             cats.get(f.category, {}).get("priority", "Medium"), cats.get(f.category, {}).get("fix_in", "")] +
            ([status.get((f.item, f.category, f.text), "")] if status else []) for f in findings],
           [6, 7, 12, 42, 90, 8, 9, 22])
    if fixed:
        _sheet(wb, "QC_Findings_Fixed", ["Item", "Category", "Prior finding (no longer found)"],
               [[i, c, t] for i, c, t in sorted(fixed, key=lambda x: (len(x[0]), x[0], x[1]))], [7, 42, 100])

    # 3 QC_Summary
    cnt = Counter()
    for f in findings:
        cnt[f.category] += 0
    pole_sets = defaultdict(set)
    for f in findings:
        pole_sets[f.category].add(f.item)
    rows = [[f"Poles checked: {len(poles)}   Poles with findings: {len({f.item for f in findings})}", None], ["Category", "Poles"]]
    order = [c for c in cats if c in pole_sets] + [c for c in pole_sets if c not in cats]
    rows += [[c, len(pole_sets[c])] for c in order]
    if missing_ocalc:
        rows.append([f"O-Calc data missing for {len(missing_ocalc)} poles: {', '.join(missing_ocalc)}", None])
    rows.append(["Application-level items (MG&E Joint Construction Make-Ready Review)", None])
    rows += [[t, None] for t in rules["application_level_items"]]
    _sheet(wb, "QC_Summary", ["Item", "Value"], rows, [110, 10])

    # 4 Pivot_By_Error
    by = defaultdict(list)
    for f in findings:
        by[f.category].append(f)
    _sheet(wb, "Pivot_By_Error", ["Error", "Priority", "Fix in", "# Poles", "# Findings", "Vital items"],
           [[c, cats.get(c, {}).get("priority", "Medium"), cats.get(c, {}).get("fix_in", ""),
             len({f.item for f in by[c]}), len(by[c]), ", ".join(sorted({f.item for f in by[c]}))] for c in order],
           [48, 9, 24, 8, 10, 100])

    # 5 Pivot_By_Pole
    allc = order
    pole_rows = []
    for p in poles:
        c = Counter(f.category for f in findings if f.row == p.row)
        pole_rows.append([p.row, p.item, p.pole, sum(c.values())] + [c.get(k) or None for k in allc])
    _sheet(wb, "Pivot_By_Pole", ["Vital Row", "Item", "Pole #", "Total"] + allc, pole_rows, [8, 7, 12, 7])

    # 6 Fix list for the O-Calc vendor
    fix_rows = [[f"01_{f.item}", f.item, f.pole, f.row, f.category, f.text, ""] for f in findings
                if "O-Calc" in cats.get(f.category, {}).get("fix_in", "") or f.source == "ocalc"]
    _sheet(wb, "OCalc_Fix_List", ["O-Calc PoleID", "Item", "Pole #", "Vital Row", "Error", "What to change / verify", "Done"],
           fix_rows, [10, 7, 12, 8, 42, 90, 6])
    wb.move_sheet("QC_Summary", offset=-wb.index(wb["QC_Summary"]))
    wb.save(out_xlsx)
