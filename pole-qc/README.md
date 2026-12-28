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

Checks added from manager feedback (App 08):
- **O-CALC STRESS INPUT**: G/L fiber stress above 8,000 psi (Southern Pine) or allowable stress above 6,800 psi. Reports the
  utilization re-scaled to the correct value (e.g. 74.5% at 12,000 psi is about 112% at 8,000).
- **CHECK OVERTURN**: groundline moment greater than the overturn capacity.
- **VERTICAL / BUCKLING FAILS**: vertical utilization over 100% or buckling factor of safety under 1.0.
- **ANCHOR SOIL CLASS**: the anchor is not soil class 4.
- **SPAN ANGLE vs COORDINATES**: span angles compared with the bearings between pole coordinates. O-Calc's angle
  convention is found from the data. Flags a difference of 2° or more, with the extra tension moment it adds.
- **RACK BOTTOM SPOOL < 40"**: the 40" is measured from the bottom spool of an MG&E secondary rack (rack height is
  its centre; 12" spool spacing). Says whether O-Calc shows a wire on that spool, else asks for a photo check.
- **COMM MIDSPAN < 9'6" after make-ready**: lowering one end drops the midspan by about half the lowering. A span
  shared with the next or previous pole and lowered at both ends drops by the average of the two lowerings.
- Midspan PWR-COMM under 30" now also says when column AC has no comment.
- Comm-to-comm 12" is checked for every TDS bolt, not only the top one.
- A cable lashed on another owner's strand (for example FIBER on the TDS strand) is reported.
- Setting depth is flagged when it is more than 3' deeper than 10% + 2' (was 2').

## Not automated
A4/A6/A7/A10 application-level items (listed on QC_Summary for manual confirmation),
pole size vs MG&E GIS (needs the GIS export), streetlight grounded/ungrounded.

### Reading rules for column O (App 10 round 3)
- `OHG` (overhead guy), `DOWNGUY` / `DOWN GUY` / `SPAN GUY` are MG&E guys, not power conductors: they are left out of the
  40" power-to-comm check, the pre-existing (Y flag) check and the lowest-power-conductor comparison. They are still compared
  with the MG&E guy heights in O-Calc.
- Drip loops (`DRIP LOOP`, `DRIPLOOP`, `DRILOOP`) are not compared with O-Calc (O-Calc does not model them), but they still
  count for the power-to-comm clearance at the pole.

### Katapult check (App 10) - `--katapult FILE`
`python qc.py round PREV_QC.xlsx VITAL.xlsx ANALYSIS.pdf --katapult KATAPULT.xlsx` (also works with `first`) compares the
Vital's existing comm attachments (P/Q) with Katapult, per attacher (AT&T, Spectrum, Extenet):

- `ATTACHMENT COUNT vs KATAPULT` - the Vital lists a different number of cables than Katapult shows. A second cable about
  1" from the first is reported as "(minor)" (two bolts, one listed).
- `COMM HEIGHT vs KATAPULT` - same count, height off by more than 6". When every comm on the pole is off by about the same
  amount (24"+), the note says to check the Katapult photo calibration or where the Vital heights came from.
- `OWNER vs KATAPULT` - same cable, different owner name (e.g. Vital EXTENET 19' 9" vs Katapult AT&T 19' 9").
- Katapult's generic names are mapped: Telephone Company = AT&T, Fiber Company = Extenet, CATV = Spectrum.
- Rows marked CANNOT VERIFY / "No Katapult data" (inaccessible, nothing measured) are skipped - field check, not a finding.
  A count seen only in span photos ('?' heights) is checked for count, not height.
- O-Calc lists each cable once per span, so O-Calc counts are unique bolt heights; O-Calc heights are after make-ready.

Input: a Katapult attachment export (one row per attachment: item / pole # / SCID, company, height) or the team's
"Attachment Count Check vs Katapult" / "Multiple AT&T and Extenet Katapult Check" workbook (one row per pole).

**Katapult login (to do):** the kit cannot sign in to Katapult yet. When it does, it must use a Katapult API key stored as
a secret in the environment (never typed into a chat, a file or this repository), read-only, to pull the attachment
export for the application's poles; until then, export from Katapult and pass the file with `--katapult`.
