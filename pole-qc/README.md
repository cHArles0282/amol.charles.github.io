# Pole attachment QC (MG&E / TDS template)

```bash
pip install openpyxl pytest
python run_qc.py VITAL.xlsx                          # Vital-sheet checks
python run_qc.py VITAL.xlsx --ocalc OCALC.xlsx       # + Vital vs O-Calc
python run_qc.py VITAL.xlsx --prior PREV_QC.xlsx     # + Fixed / Still open / Changed / New
python run_qc.py --make-ocalc-template ocalc.xlsx    # blank normalized O-Calc workbook
```
Output `<vital>_QC.xlsx`: Vital sheet with column AC filled, plus QC_Summary, QC_Findings, Pivot_By_Error,
Pivot_By_Pole, OCalc_Fix_List.

All thresholds, the MG&E tension table, standard guys, buckling constants and category priority/owner live in
`rules/mge.json`. A new client = a new rules file (`--rules`).

## Vital-only checks (validated)
Run on the V3 Vital sheet, results match the manager's V3 findings for these categories: COMM-COMM <12", PWR-COMM <40",
midspan PWR-COMM <30", comm midspan <9'6", MR math, MR item not in existing, MR note duplicated, single-span resag,
Y flag (19/19 poles). DATA: all 6 of the manager's plus a few extra legitimate hits (`'-'` height format in other
columns, unreadable lat/long). New checks the manager's files did not have: TDS note vs column I, X/Z flag vs make-ready
text, duplicate item/pole #.

## O-Calc checks (NOT yet validated on a real report)
Run on a normalized workbook (sheets `poles`, `attachments`, `wires`, columns in `pole_qc/ocalc.py: SHEETS`).
Logic is unit-tested on a synthetic fixture only. The step that fills that workbook from the O-Calc Analysis Report
PDF (`extract_ocalc.py`) is not written: it needs a sample report.

## Not automated
TDS tension (MG&E A5), A4/A6/A7/A10 application-level items (listed on QC_Summary for manual confirmation),
pole size vs MG&E GIS (needs the GIS export), streetlight grounded/ungrounded.
