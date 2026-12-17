# Pole attachment QC (MG&E / TDS template)

## One command: `qc.py` (Windows: `setup_windows.bat` once, then `QC.bat ...`)
```bash
python qc.py first   VITAL.xlsx ANALYSIS.pdf                       # first round, team format (templates/team_template.xlsx)
python qc.py round   PREV_QC_checked.xlsx VITAL.xlsx ANALYSIS.pdf  # FIXED / STILL OPEN / CHANGED / NEW
python qc.py midspan VITAL.xlsx ANALYSIS.pdf                       # power-comm midspan < 30" fix list (groups A-D)
python qc.py guys    ANALYSIS.pdf [POLE_ID ...]                    # why a pole / guy / anchor / strut fails + fixes
python qc.py feedback "..."                                        # log a correction (feedback/FEEDBACK_LOG.md)
python tools/make_template.py TEAM_QC_checked.xlsx templates/team_template.xlsx   # client-free style template
```
pdftotext is looked up in $PDFTOTEXT, `bin/`, then the PATH. `templates/`, `knowledge/`, `feedback/` and `bin/`
are kept out of this public repo (they ship in the private kit).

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

## O-Calc checks
```bash
python -m pole_qc.extract_ocalc ANALYSIS_REPORT.pdf ocalc.xlsx     # needs pdftotext (poppler-utils)
python run_qc.py VITAL.xlsx --ocalc ocalc.xlsx
```
The extractor reads O-Calc Pro 8.00 *Analysis Reports* (pole header, capacity, power/comm wires with tension,
bolts with angle, risers/equipment/streetlights, guys and anchors, buckling constant). Built and spot-checked on
MGE-APP-02 (78 poles); the Summary Report agrees with it pole-for-pole. Unit-tested on a synthetic fixture.

Vital template revision POLE-DATA-003 (App 02) uses AC/AD for MG&E; findings then go to the first free column.
The parser also reads the App 02 make-ready wording ("LOWER CATV TO 19'5\""), PLA % in notes, decommissioned
(.A / -OLD) rows, inaccessible poles and 0'-0" power heights.

## Not automated
A4/A6/A7/A10 application-level items (listed on QC_Summary for manual confirmation),
pole size vs MG&E GIS (needs the GIS export), streetlight grounded/ungrounded.
