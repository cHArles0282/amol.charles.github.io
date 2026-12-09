import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

V, O, M = "Script (validated)", "Script (O-Calc, not yet validated)", "Manual"
JCR, WLP, MGR = "MG&E Joint Construction Review", "MG&E Wireline Procedure", "Manager QC V1-V4"
# phase, check, rule, source, how, category in findings, fix in
R = [
("0 Intake", "Agreement with MG&E in place; application (Exhibit B) and $500 fee submitted; max 100 poles per application", "Completeness is checked by MG&E in 10 days (+5 per resubmittal)", WLP, M, "", "Applicant"),
("0 Intake", "Vital sheet received in the MG&E template (Sheet1, header row has 'Pole #')", "Same column layout as MGE-APP-01", MGR, V, "", "Vital"),
("0 Intake", "O-Calc Analysis Report (PDF) received for every pole in the Vital sheet", "No O-Calc data = no Vital-vs-O-Calc checks for that pole", MGR, V, "", "Applicant"),
("0 Intake", "O-Calc Pro .pplx files supplied for all structures and guying (A7)", "PDF alone is not enough", JCR, M, "Application-level A7", "Applicant"),
("0 Intake", "Previous round's QC workbook loaded so findings can be closed out", "Run with --prior", MGR, V, "", "QC"),

("1 Vital: data quality", "Pole # matches tag format (e.g. 18G2-J3); no 'NT', stray spaces", "Regex ^\\d{2}[A-Z]\\d{1,2}-[A-Z]\\d{1,2}$", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "Pole owner reads exactly 'MG&E' (not 'MG & G')", "", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "Item # unique and equals 'Repeat Item #'; pole # not duplicated", "", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "Pole height (col D) is a real height (35', 40' ...) and class (col E) 1-7; no longitude/latitude pasted in", "Pole 285 had a longitude in the height cell", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "All heights written as 16' 2\" (no 16'-2\")", "", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "Lat/Long readable; attachment type, max grade, overlash fields not blank", "", MGR, V, "DATA", "Vital"),
("1 Vital: data quality", "'TDS TO ATTACH AT' note equals column I", "", "Added in script", V, "TDS HEIGHT NOTE vs COLUMN I", "Vital"),

("2 Vital: make-ready", "Each make-ready line: existing height -/+ move = stated height", "Skip when a label appears more than once (two street lights etc.)", MGR, V, "MR MATH ERROR", "Vital"),
("2 Vital: make-ready", "Every make-ready attacher/item exists in the existing-attachment columns", "Pole 110: AT&T lowered but not listed", MGR, V, "MR ITEM NOT IN EXISTING", "Vital"),
("2 Vital: make-ready", "No make-ready lines outside the 'MAKE READY:' list", "", MGR, V, "MR NOTE DUPLICATED", "Vital"),
("2 Vital: make-ready", "No make-ready that re-sags or re-tensions a single span", "Tensions must be the same along the whole cable (Analysis 5)", JCR, V, "SINGLE-SPAN RESAG (MG&E A5)", "Design"),
("2 Vital: make-ready", "Col X (MG&E make-ready) = Y if power items move; col Z (other attacher work) = Y if comm items move", "", "Added in script", V, "FLAG X/Z vs MAKE READY", "Vital"),
("2 Vital: make-ready", "Every pre-existing violation is flagged Y in col Y (power-comm at pole, midspan, comm-comm, comm midspan < 9'6\")", "All existing code violations must be identified (Field 4)", JCR, V, "Y FLAG", "Vital"),

("3 Vital: clearances", "TDS to power at the pole >= 40\" (secondary, riser, drip loop, down guy, street light), using heights after make-ready", "Field 4c; ungrounded streetlight 40\", grounded 12\" (Field 4b)", JCR, V, 'PWR-COMM < 40" (MG&E 4c)', "Design"),
("3 Vital: clearances", "TDS to each other attacher >= 12\" (ignore two bolts of the same company)", "", MGR, V, 'COMM-COMM < 12"', "Design"),
("3 Vital: clearances", "Midspan: power to highest comm >= 30\" anywhere in the span", "Field 4d / NESC 235C; needs TDS midspan heights (A4)", JCR, V, 'MIDSPAN PWR-COMM < 30"', "Design"),
("3 Vital: clearances", "Existing comm midspan >= 9' 6\"", "NESC 232 per Field 4a", JCR, V, "COMM MIDSPAN < 9'6\"", "Design"),
("3 Vital: clearances", "Streetlight grounded or ungrounded stated in the submittal", "Needed to choose 12\" vs 40\"", JCR, M, "Application-level 4b", "Applicant"),

("4 Vital vs O-Calc: pole", "Pole height and class equal in Vital and O-Calc and match MG&E GIS (check GIS, not just Vital vs O-Calc)", "V4 pole 061: Vital was changed to O-Calc's 45/3 but GIS says 40/3", "V3 vs V4 closure", O, "POLE SIZE MISMATCH", "Vital + O-Calc"),
("4 Vital vs O-Calc: pole", "O-Calc species, height and class correct; setting depth = 10% + 2' for new/replacement poles; existing poles only flagged if >2' deeper or >1' shallower", "Analysis 8", JCR, O, "VERIFY SETTING DEPTH / AGL HEIGHT", "O-Calc / field"),
("4 Vital vs O-Calc: pole", "Soil class 4 used", "General notes", JCR, M, "", "O-Calc"),
("4 Vital vs O-Calc: pole", "Grade B only for railroad, rail-trail, state/US highway, navigable water; otherwise Grade C", "A10", JCR, M, "Application-level A10", "O-Calc"),
("4 Vital vs O-Calc: pole", "Pole loading <= 100%; overloaded poles listed with cause and who caused it", "A6", JCR, O, "POLE OVERLOADED (>100%)", "Design"),
("4 Vital vs O-Calc: pole", "Buckling constant: heavy angle 0.8, light/medium 0.9, in-line dead end 1.0, tangent 2.0", "A3", JCR, O, "BUCKLING CONSTANT (MG&E A3)", "O-Calc"),
("4 Vital vs O-Calc: pole", "Tangent poles with <25% reserve use actual heights for every attachment", "General notes", JCR, O, "TANGENT <25% RESERVE", "O-Calc / field"),

("5 Vital vs O-Calc: heights", "TDS height equal in Vital col I and O-Calc (tolerance 1\")", "", MGR, O, "TDS HOA MISMATCH WITH LOADING", "Vital / O-Calc"),
("5 Vital vs O-Calc: heights", "TDS cable is modeled in O-Calc for every pole", "", MGR, O, "TDS NOT IN LOADING", "O-Calc"),
("5 Vital vs O-Calc: heights", "Each comm attacher's final height equal in Vital and O-Calc; no attacher in one and missing from the other", "Real heights, not estimates (Field 2)", MGR, O, "COMM HOA MISMATCH WITH LOADING", "Vital / O-Calc"),
("5 Vital vs O-Calc: heights", "Lowest power height equal in Vital and O-Calc", "", MGR, O, "PWR HOA MISMATCH WITH LOADING", "Vital / O-Calc"),
("5 Vital vs O-Calc: heights", "Clearances re-checked on the O-Calc model values (TDS to MG&E items 40\")", "", MGR, O, "CLEARANCE IN LOADING (MG&E 4b/4c)", "Design"),

("6 Vital vs O-Calc: bolts and guys", "Bolt holes: >= 8\" between parallel, >= 4\" between perpendicular", "", JCR, O, 'BOLT HOLE SPACING (MG&E 8"/4")', "Design"),
("6 Vital vs O-Calc: bolts and guys", "All comm attachments and risers on the same side of the pole", "A9", JCR, O, "COMMS NOT SAME SIDE (MG&E A9)", "O-Calc"),
("6 Vital vs O-Calc: bolts and guys", "New TDS guys, anchors and risers are listed in the Vital notes", "A9", MGR, O, "NEW GUY/ANCHOR NOT IN MR", "Vital sheet"),
("6 Vital vs O-Calc: bolts and guys", "Guys are MG&E standard: 1/4 HS span; 3/8 EHS span or down; 1/2 EHS down", "General notes", JCR, O, "MG&E GUY TYPE / TDS GUY SIZE", "O-Calc"),
("6 Vital vs O-Calc: bolts and guys", "No foreign guy on an MG&E anchor; anchor type per MG&E list", "Field 5", JCR, O, "FOREIGN GUY ON MG&E ANCHOR (MG&E F5)", "Design"),
("6 Vital vs O-Calc: bolts and guys", "Down guys have insulators; guying/anchoring issues of other utilities noted", "Field 3, 5", JCR, M, "Application-level Field 3/5", "Vital / field"),

("7 O-Calc: tensions and spans", "MG&E conductor tension = NESC heavy table value (not the 300 lb default); conductor in the table", "A1; service drops 500/1000 lb", JCR, O, "CONDUCTOR TENSION (MG&E A1 / NESC TABLE)", "O-Calc"),
("7 O-Calc: tensions and spans", "Third-party cable size, weight, tension are real data, not estimates; spans field-measured", "Analysis 1, 2", JCR, M, "", "Applicant"),
("7 O-Calc: tensions and spans", "TDS tension and sag-tension charts (NESC Heavy and 120 F) supplied; same tension on the whole cable", "A4, A5", JCR, M, "TDS TENSION (MG&E A5)", "O-Calc"),

("8 Application level", "Mid-span summary report with TDS midspan heights (A4)", "", JCR, M, "Application-level A4", "Applicant"),
("8 Application level", "Summary sheet of overloaded poles / guying issues (A6)", "", JCR, M, "Application-level A6", "Applicant"),
("8 Application level", "Photos of every pole with its pole number", "Field 6", JCR, M, "", "Applicant"),
("8 Application level", "Drawings match a wireline job (not the small-cell template)", "Procedure still mentions small cells; confirm in writing", "Requirements review", M, "", "Applicant"),

("9 Re-review (each resubmittal)", "Every prior finding gets a status: Fixed / Still open / Changed / New / Reopened / Closed the wrong way", "Script covers first four; last two by hand", MGR, "Script + manual", "", "QC"),
("9 Re-review (each resubmittal)", "Agreed Vital fixes from last round actually carried into this version", "V4 missed pole 285 height, 059 midspans, 113 heights", "V3 vs V4 closure", M, "", "Vital"),
("9 Re-review (each resubmittal)", "A fix did not move the problem (e.g. changing Vital to match O-Calc when O-Calc was the wrong one)", "Check direction against GIS / field", "V3 vs V4 closure", M, "", "QC"),
("9 Re-review (each resubmittal)", "Check for new issues introduced in the new version, not only old ones", "V4 added 12 new COMM HOA mismatches", "V3 vs V4 closure", V, "", "QC"),
("9 Re-review (each resubmittal)", "Deliver: Vital sheet with findings column, QC_Summary, Pivot_By_Error, Pivot_By_Pole, OCalc_Fix_List, Pending Corrections by priority", "", MGR, V, "", "QC"),
]

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "QC Checklist"
hdr = ["#", "Phase", "Check", "Rule / note", "Source", "How checked", "Finding category", "Fix in", "Done", "Notes"]
ws.append(hdr)
for i, r in enumerate(R, 1):
    ws.append([i, *r[:3], r[3], r[4], r[5], r[6], "", ""])
fill = PatternFill("solid", fgColor="D9E1F2")
for c in ws[1]: c.font, c.fill = Font(bold=True), fill
for col, w in zip("ABCDEFGHIJ", [5, 28, 70, 48, 26, 24, 38, 16, 8, 30]): ws.column_dimensions[col].width = w
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
dv = DataValidation(type="list", formula1='"Yes,No,N/A"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"I2:I{len(R)+1}")
ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions

q = wb.create_sheet("Thresholds")
q.append(["Item", "Value", "Source"])
for t in [("Power / street light / guy / riser to comm at pole", '40"', "Field 4c"), ("Ungrounded streetlight to comm / grounded / drip loop", '40" / 12" / 12"', "Field 4b"),
 ("Comm to comm", '12"', "MG&E / NESC 235H"), ("Midspan power to comm", '30"', "Field 4d, NESC 235C"), ("Comm midspan minimum", "9' 6\"", "NESC 232"),
 ("Bolt holes parallel / perpendicular", '8" / 4"', "General notes"), ("Pole setting depth", "10% + 2'", "Analysis 8"), ("Tangent minimum reserve", "25%", "General notes"),
 ("Buckling constants", "0.8 heavy angle / 0.9 light-medium / 1.0 in-line dead end / 2.0 tangent", "Analysis 3"), ("Soil class", "4", "General notes"),
 ("Service drop generic loads", "MG&E 2 AL & smaller 500 lb; 2/0 & larger 1,000 lb; others <0.5\" 100 lb, >0.5\" 500 lb", "Analysis 1"),
 ("Default service span", "75 ft if not measured", "Analysis 1"), ("MG&E timing", "10 days completeness (+5), 45 days review, 14 days make-ready estimate, 90 days power make-ready", "Wireline Procedure")]:
    q.append(list(t))
for c in q[1]: c.font, c.fill = Font(bold=True), fill
for col, w in zip("ABC", [55, 70, 24]): q.column_dimensions[col].width = w
wb.save("MGE_QC_Checklist.xlsx"); print(len(R), "checks")
