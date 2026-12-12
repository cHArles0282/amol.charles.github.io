"""Next QC round in the team format (QC_Summary, Fix_Tracking, Pivot_By_Error, Pivot_By_Pole, OCalc_Fix_List,
Midspan_PWR_COMM, Sheet1 + QC FINDINGS, QC_Findings): re-checks every comment of the previous *_QC_checked.xlsx
against the new Vital + O-Calc extract and copies the previous file's styling."""
import sys, re, math, json, collections, copy, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pole_qc.vital import load_vital, _pre_existing_violations
from pole_qc.ocalc import run_ocalc_checks, load_ocalc
from pole_qc.units import fmt, parse_ft_in

if len(sys.argv) not in (5, 6):
    sys.exit("usage: python team_round.py PREVIOUS_QC_checked.xlsx NEW_VITAL.xlsx OCALC_EXTRACT.xlsx OUT.xlsx [PREVIOUS_VITAL.xlsx]")
PRIOR, VITAL, OCALC, OUT = sys.argv[1:5]
PREV_VITAL = sys.argv[5] if len(sys.argv) == 6 else None
rules = json.load(open(os.path.join(HERE, "rules", "mge.json")))
T = rules["thresholds"]
k = lambda x: str(x if x is not None else "").strip().lstrip("0")
S = lambda x: str(x if x is not None else "")
tpl = openpyxl.load_workbook(PRIOR)

# ---------------------------------------------------------------- inputs
poles = load_vital(VITAL)
opoles, oatts, owires = load_ocalc(OCALC)
ofind, _, _ = run_ocalc_checks(poles, OCALC, rules)
from pole_qc.vital import run_vital_checks
vfind = run_vital_checks(poles, rules)
mine = vfind + ofind

def ll(txt):
    m = re.findall(r"-?\d+\.\d+", S(txt)); return (float(m[0]), float(m[1])) if len(m) >= 2 else None
def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 111000 * math.cos(math.radians(a[0])))
OLL = {pid: (float(o["latitude"]), float(o["longitude"])) for pid, o in opoles.items() if o.get("latitude") and o.get("longitude")}
tags = collections.Counter(p.pole.strip().upper() for p in poles)
match, near = {}, {}
for p in poles:
    t = p.pole.strip().upper(); vl = ll(p.v["latlon"])
    cands = sorted((dist(vl, ol), pid) for pid, ol in OLL.items()) if vl else []
    near[p.row] = cands[0] if cands else None
    if t in {x.upper(): x for x in opoles} and tags[t] == 1:
        match[p.row] = {x.upper(): x for x in opoles}[t]
    elif cands and cands[0][0] < 10:
        match[p.row] = cands[0][1]
unmatched = [pid for pid in opoles if pid not in set(match.values())]

# ---------------------------------------------------------------- current findings in the team's vocabulary
cur = collections.defaultdict(list)   # (row) -> [(cat, text)]
def add(p, cat, text): cur[p.row].append((cat, text))
DROP_DATA = ("Owner name differs", "TDS bolts", "Height format uses '-'")
MAPCAT = {"NEW GUY/ANCHOR NOT IN MR": "TDS GUY VITAL vs O-CALC", "POLE OVERLOADED (>100%)": "POLE FAILS LOADING"}
KEEP = {"POLE SIZE MISMATCH", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING",
        "CLEARANCE IN LOADING (MG&E 4b/4c)", 'PWR-COMM < 40" (MG&E 4c)', 'COMM-COMM < 12"', "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
        "MR ITEM NOT IN EXISTING", "MR MATH ERROR", "SINGLE-SPAN RESAG (MG&E A5)", "MG&E GUY TYPE", "Y FLAG", "DATA",
        "NEW GUY/ANCHOR NOT IN MR", "POLE OVERLOADED (>100%)", "FLAG X/Z vs MAKE READY", "NO TDS ATTACHMENT"}
excluded = collections.Counter()
byrow = {p.row: p for p in poles}
for f in mine:
    p = byrow[f.row]
    if f.category not in KEEP or (f.category == "DATA" and any(d in f.text for d in DROP_DATA)) or f.category == "MIDSPAN PWR-COMM < 30\" (MG&E 4d / NESC 235C)":
        excluded[f.category] += 1; continue
    cat, text = MAPCAT.get(f.category, f.category), f.text
    if f.category == "FLAG X/Z vs MAKE READY":
        if "column Z" in text: cat, text = "Z FLAG", "Other-attacher make-ready listed but Z = N"
        else: cat = "X FLAG"
    if f.category == "POLE OVERLOADED (>100%)":
        m = re.search(r"([\d.]+)%", text); text = f"O-Calc max utilization {m.group(1)}% > 100% (pole fails)"
    if f.category == "NEW GUY/ANCHOR NOT IN MR":
        text = text.replace(" - not listed in Vital notes (MG&E A9)", " not listed in Vital notes")
    add(p, cat, text)
OWN = [("AT&T", ("AT&T", "ATT", "TELCO")), ("SPECTRUM", ("SPECTRUM", "SPECTURM", "CATV")), ("FIBER", ("FIBER", "EXTENT", "EXTENET")), ("EXTENET", ())]
def owner(label):
    L = label.upper()
    for o, keys in OWN:
        if any(L.startswith(x) or (" " + x) in L for x in keys): return o
    return L.split()[0] if L.split() else L
mid_rows = []
for p in poles:
    v = p.v; notes = S(v["notes"]).upper(); pw = S(v["power"]).upper()
    attach = p.kind == "attach"
    # DATA checks in the team's wording
    if re.search(r"LOWEST PWR\s*0'\s*-?\s*0\"", pw):
        add(p, "DATA", "Power column (N) line 'LOWEST PWR 0'-0\" = PRIMARY' - use 'LOWEST PWR <TYPE> = <height>' with a real height")
    if re.search(r"MIDSPAN\s*=\s*NO ACCESS", pw):
        add(p, "DATA", "PWR MIDSPAN = NO ACCESS - midspan not measured; power-comm midspan clearance cannot be checked")
    if attach:
        at_pole = {owner(a.label) for a in p.comm("pole")}
        at_mid = {owner(a.label) for a in p.comm("midspan")}
        for o in sorted(at_pole - at_mid):
            add(p, "DATA", f"{o} midspan height not shown")
        m = re.search(r"TDS TO ATTACH AT\s*([0-9'\" -]+)", notes)
        ci, nt = parse_ft_in(S(v["tds_h"]).strip()), parse_ft_in(m.group(1).strip()) if m else None
        if ci and nt and abs(ci - nt) > 0.5:
            add(p, "DATA", f"Column I proposed {fmt(ci)} differs from notes attach {fmt(nt)}")
    if attach and any(S(v[c]).strip() in ("", "None", "\xa0") for c in ("mr_flag", "pre_flag", "other_flag")):
        add(p, "DATA", "X/Y/Z flag column(s) blank - enter Y or N")
    nr = near.get(p.row)
    t = p.pole.strip()
    if nr and nr[0] < 10 and nr[1].upper() != t.upper() and not nr[1].startswith("02_"):
        add(p, "DATA", f"Pole # {t} matches O-Calc {nr[1]} by location - Vital pole # should read {nr[1]}" if nr[1].upper() == (t + "-OLD").upper()
            else f"Pole # {t} but the O-Calc model at this location is {nr[1]} - make the Vital pole # and the O-Calc pole name agree")
    pid = match.get(p.row)
    vl = ll(v["latlon"])
    if pid and vl and pid in OLL and dist(vl, OLL[pid]) > 25:
        add(p, "LOADING LOCATION", f"O-Calc {pid} lat/long is {dist(vl, OLL[pid]):.0f} m from Vital lat/long")
    # Y = Y without a violation
    if S(v["pre_flag"]).strip().upper() == "Y" and not _pre_existing_violations(p, T):
        add(p, "Y FLAG", "Y (pre-existing violation) = Y but no existing violation found in data")
    # X = Y without power make-ready
    if S(v["mr_flag"]).strip().upper() == "Y" and not re.search(r"PWR|POWER|SECONDARY|PRIMARY|NEUTRAL|DRIP|RISER|STREET|ST LT|MG&E|REPLACE|TRANSFER|RAISE", notes):
        add(p, "X FLAG", "X (MG&E MR required) = Y but no power make-ready in notes")
    # midspan power-comm in the team's wording + Midspan sheet
    mp = p.power("midspan"); mc = p.comm("midspan")
    if mp and mc:
        pwm = min(a.inches for a in mp); top = max(mc, key=lambda a: a.inches)
        gap = int(round(pwm - top.inches)); ow = owner(top.label)
        dw = "D/W" in S(v["power"]).upper() or "D/W" in top.raw.upper()
        if gap < 0:
            add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', f"PWR midspan {fmt(pwm)} is {-gap}\" BELOW comm midspan {fmt(top.inches)} - check the midspan heights entered (likely data error)")
            mid_rows.append([p.row, p.item, p.pole, fmt(pwm), fmt(top.inches), ow, gap, 30 - gap, "Not labeled", "PWR midspan entered below comm midspan - re-measure / correct column N or O/P", "grey"])
        elif gap < T.get("pwr_comm_midspan_in", 30):
            add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', f"PWR midspan {fmt(pwm)} only {gap}\" above {ow} midspan {fmt(top.inches)} (MG&E min 30\" anywhere in span)" + ("" if dw else " - span type not labeled; confirm if D/W"))
            mid_rows.append([p.row, p.item, p.pole, fmt(pwm), fmt(top.inches), ow, gap, 30 - gap, "D/W" if dw else "Not labeled - confirm",
                             "D/W span - add D/W midspan note" if dw else f"Confirm whether this span is a D/W. If D/W, add D/W midspan note; otherwise make-ready needed to obtain 30\" ({30 - gap}\" short)", "orange" if dw else "yellow"])
# MG&E equipment deleted from the Vital since the previous round (a "fix" that removes field data instead of modeling it)
if PREV_VITAL:
    prevp = {k(p.item): p for p in load_vital(PREV_VITAL)}
    for p in poles:
        q = prevp.get(k(p.item))
        if not q: continue
        now_ = {(a.label, int(a.inches)) for a in p.power("pole")}
        for a in q.power("pole"):
            if any(x in a.label for x in ("STREET LIGHT", "RISER")) and not any(l == a.label for l, _ in now_):
                kind_ = "streetlight" if "STREET" in a.label else "riser"
                add(p, "DATA", f"MG&E {kind_} ({a.label} {fmt(a.inches)}) removed from the Vital this round while O-Calc has no MG&E {kind_} - confirm from the field photo that it does not exist; if it does, keep it in the Vital and model it in O-Calc")
for r in cur: cur[r] = list(dict.fromkeys(cur[r]))

# ---------------------------------------------------------------- previous comments
prior = collections.defaultdict(list)
pmeta = {}
for r in tpl["QC_Findings"].iter_rows(min_row=2, values_only=True):
    if r[3] and r[1] not in (None, ""):
        prior[(k(r[1]), r[3])].append(S(r[4])); pmeta[k(r[1])] = r[2]
itemrow = {k(p.item): p for p in poles}
# reuse the previous wording where the values are the same (so a re-worded but unchanged finding stays STILL OPEN)
vals = lambda t: tuple(re.findall(r"\d+' \d+\"|\d+(?:\.\d+)?%|\d+/\d+|\d+ m", t))  # keep order: Vital/O-Calc values swapping sides is a change, not the same finding
for (it, cat), lines in prior.items():
    p = itemrow.get(it)
    if not p: continue
    for i, (c, t) in enumerate(cur[p.row]):
        if c != cat or t in lines: continue
        same = [l for l in lines if vals(l) and vals(l) == vals(t)]
        if same: cur[p.row][i] = (c, same[0])

curk = collections.defaultdict(list)
for p in poles:
    for c, t in cur[p.row]: curk[(k(p.item), c)].append(t)
track = []
for key in sorted(set(prior) | set(curk), key=lambda x: (len(x[0].split(".")[0]), x[0], x[1])):
    a, b = prior.get(key, []), curk.get(key, [])
    st = "NEW" if not a else "FIXED" if not b else "STILL OPEN" if set(a) == set(b) else "CHANGED"
    p = itemrow.get(key[0])
    track.append([key[0], p.pole if p else pmeta.get(key[0]), key[1], st, "\n".join(a) or None, "\n".join(b) or None])

# ---------------------------------------------------------------- write
wb = openpyxl.load_workbook(VITAL)
def style(dst, src):
    dst.font, dst.fill, dst.border, dst.alignment, dst.number_format = copy.copy(src.font), copy.copy(src.fill), copy.copy(src.border), copy.copy(src.alignment), src.number_format
def sheet(name, idx=None):
    ws = wb.create_sheet(name, idx); t = tpl[name]
    for c, d in t.column_dimensions.items(): ws.column_dimensions[c].width = d.width
    ws.freeze_panes = t.freeze_panes
    return ws, t
order = ["POLE SIZE MISMATCH", "LOADING LOCATION", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING",
         "POLE FAILS LOADING", "TDS GUY VITAL vs O-CALC", "MG&E GUY TYPE", 'PWR-COMM < 40" (MG&E 4c)', "CLEARANCE IN LOADING (MG&E 4b/4c)",
         'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', 'COMM-COMM < 12"', "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)", "SINGLE-SPAN RESAG (MG&E A5)",
         "MR MATH ERROR", "MR ITEM NOT IN EXISTING", "NO TDS ATTACHMENT", "X FLAG", "Y FLAG", "Z FLAG", "DATA"]
FIXIN = {r[0]: r[1] for r in tpl["Pivot_By_Error"].iter_rows(min_row=2, max_row=17, values_only=True) if r[0]}
FIXIN.update({'COMM-COMM < 12"': "Design (MR)", "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)": "Design (MR)", "SINGLE-SPAN RESAG (MG&E A5)": "Design (MR)",
              "MR MATH ERROR": "Vital", "NO TDS ATTACHMENT": "Vital"})
cats_used = [c for c in order if any(c == cc for r in cur.values() for cc, _ in r)]
allf = [(p, c, t) for p in sorted(poles, key=lambda p: p.row) for c, t in sorted(cur[p.row], key=lambda x: order.index(x[0]) if x[0] in order else 99)]

# Sheet1 findings column AC
ws = wb["Sheet1"]; t1 = tpl["Sheet1"]
ws["AC3"] = "QC FINDINGS"; style(ws["AC3"], t1["AC3"]); ws.column_dimensions["AC"].width = t1.column_dimensions["AC"].width
for p in poles:
    lines = [f"{c}: {t}" for pp, c, t in allf if pp is p]
    if lines:
        ws[f"AC{p.row}"] = "\n".join(lines); style(ws[f"AC{p.row}"], t1["AC4"])

# QC_Summary
sm, t = sheet("QC_Summary", 0)
sm.append([t["A1"].value]); style(sm["A1"], t["A1"])
withf = {p.row for p, c, _ in allf}
sm.append([f"Poles checked: {len(poles)}   Poles with findings: {len(withf)}"]); style(sm["A2"], t["A2"])
sm.append([]); sm.append(["Category", "Poles"]); style(sm["A4"], t["A4"]); style(sm["B4"], t["B4"])
for c in cats_used:
    sm.append([c, len({p.row for p, cc, _ in allf if cc == c})]); style(sm.cell(sm.max_row, 1), t["A5"]); style(sm.cell(sm.max_row, 2), t["B5"])
sm.append([])
app = [r for r in t.iter_rows(min_row=1, values_only=False) if r[0].value and str(r[0].value).startswith(("Application-level", "A4", "A7", "A6", "A9", "Field", "A10", "A8"))]
for r in app:
    sm.append([r[0].value]); style(sm.cell(sm.max_row, 1), r[0])

# Fix_Tracking
ft, t = sheet("Fix_Tracking", 1)
ft.append([c.value for c in t[1]])
for i, c in enumerate(ft[1], 1): style(c, t.cell(1, i))
cnt = collections.defaultdict(collections.Counter); items = collections.defaultdict(lambda: collections.defaultdict(list))
for r in track: cnt[r[2]][r[3]] += 1; items[r[2]][r[3]].append(r[0])
uk = lambda l: ", ".join(sorted(dict.fromkeys(l), key=lambda x: (len(x.split(".")[0]), x)))
for c in sorted(cnt):
    n = cnt[c]
    ft.append([c, n["FIXED"], n["STILL OPEN"], n["CHANGED"], n["NEW"], 0, uk(items[c]["FIXED"]) or None, uk(items[c]["STILL OPEN"] + items[c]["CHANGED"] + items[c]["NEW"]) or None, None])
    for i in range(1, 10): style(ft.cell(ft.max_row, i), t.cell(2, i))
tot = collections.Counter(r[3] for r in track)
ft.append(["TOTAL (item x error)", tot["FIXED"], tot["STILL OPEN"], tot["CHANGED"], tot["NEW"], 0])
trow = next(r for r in range(1, t.max_row + 1) if S(t.cell(r, 1).value).startswith("TOTAL"))
for i in range(1, 10): style(ft.cell(ft.max_row, i), t.cell(trow, i))
ft.append([]); ft.append(["DETAIL"]); style(ft.cell(ft.max_row, 1), t.cell(trow + 2, 1))
ft.append(["Item", "Pole #", "Error", "Status", "Previous finding", "Current finding"])
for i in range(1, 7): style(ft.cell(ft.max_row, i), t.cell(trow + 3, i))
SFILL = {}
for r in range(trow + 4, t.max_row + 1):
    s_ = t.cell(r, 4).value
    if s_ and s_ not in SFILL: SFILL[s_] = r
STATUS_ORDER = {"STILL OPEN": 0, "CHANGED": 1, "NEW": 2, "FIXED": 3}
for r in sorted(track, key=lambda r: ((len(r[0].split(".")[0]), r[0]), STATUS_ORDER[r[3]])):
    ft.append(r)
    src = SFILL.get(r[3], trow + 4)
    for i in range(1, 7): style(ft.cell(ft.max_row, i), t.cell(src, i))

# Pivot_By_Error
pe, t = sheet("Pivot_By_Error", 2)
pe.append([c.value for c in t[1]])
for i, c in enumerate(pe[1], 1): style(c, t.cell(1, i))
fixrow = {}
for r in range(2, 18):
    if t.cell(r, 2).value and t.cell(r, 2).value not in fixrow: fixrow[t.cell(r, 2).value] = r
for c in cats_used:
    rows_ = [(p, tt) for p, cc, tt in allf if cc == c]
    pe.append([c, FIXIN.get(c, "Vital"), len({p.row for p, _ in rows_}), len(rows_), uk([k(p.item) for p, _ in rows_])])
    src = fixrow.get(FIXIN.get(c), 2)
    for i in range(1, 6): style(pe.cell(pe.max_row, i), t.cell(src, i))
pe.append([]); pe.append(["DETAIL BY ERROR"]); style(pe.cell(pe.max_row, 1), t["A19"])
for c in cats_used:
    pe.append([c, FIXIN.get(c, "Vital")]); style(pe.cell(pe.max_row, 1), t["A20"]); style(pe.cell(pe.max_row, 2), t["B20"])
    for p, cc, tt in allf:
        if cc == c:
            pe.append([None, f"Item {k(p.item)}", match.get(p.row) or "", p.pole, tt])
            for i in range(2, 6): style(pe.cell(pe.max_row, i), t.cell(21, i))

# Pivot_By_Pole
pp, t = sheet("Pivot_By_Pole", 3)
hdr = ["Vital Row", "Item", "O-Calc PoleID", "Pole #", "Total"] + cats_used
pp.append(hdr)
for i in range(1, len(hdr) + 1): style(pp.cell(1, i), t.cell(1, min(i, t.max_column)))
for p in sorted(poles, key=lambda p: (len(k(p.item).split(".")[0]), k(p.item))):
    c_ = collections.Counter(cc for cc, _ in cur[p.row])
    pp.append([p.row, int(p.item) if p.item.isdigit() else p.item, match.get(p.row), p.pole, sum(c_.values())] + [c_.get(c) or None for c in cats_used])
    for i in range(1, len(hdr) + 1): style(pp.cell(pp.max_row, i), t.cell(2, min(i, t.max_column)))
last = pp.max_row; L = openpyxl.utils.get_column_letter
pp.append([None, None, None, "TOTAL POLES", f'=COUNTIF(E2:E{last},">0")'] + [f"=COUNTA({L(i)}2:{L(i)}{last})" for i in range(6, len(hdr) + 1)])
for i in range(1, len(hdr) + 1): style(pp.cell(pp.max_row, i), t.cell(t.max_row, min(i, t.max_column)))

# OCalc_Fix_List
OC = {"POLE SIZE MISMATCH", "LOADING LOCATION", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING",
      "TDS GUY VITAL vs O-CALC", "MG&E GUY TYPE", "CLEARANCE IN LOADING (MG&E 4b/4c)", "POLE FAILS LOADING"}
of, t = sheet("OCalc_Fix_List", 4)
of.append([c.value for c in t[1]])
for i, c in enumerate(of[1], 1): style(c, t.cell(1, i))
rows_ = [(match.get(p.row) or "", p, c, tt) for p, c, tt in allf if c in OC]
nfx = collections.Counter(r[0] + "|" + str(r[1].row) for r in rows_); seen = set()
for oid, p, c, tt in sorted(rows_, key=lambda r: (r[0], r[1].row, order.index(r[2]))):
    kk = oid + "|" + str(p.row)
    of.append([oid, int(p.item) if p.item.isdigit() else p.item, p.pole, p.row, None if kk in seen else nfx[kk], c, tt, None]); seen.add(kk)
    for i in range(1, 9): style(of.cell(of.max_row, i), t.cell(2, i))

# Midspan_PWR_COMM
ms, t = sheet("Midspan_PWR_COMM", 5)
ms.append([c.value for c in t[1]])
for i, c in enumerate(ms[1], 1): style(c, t.cell(1, i))
FILLROW = {}
for r in range(2, t.max_row + 1):
    lab = S(t.cell(r, 9).value)
    key_ = "grey" if lab == "Not labeled" else "yellow" if "confirm" in lab else "orange" if lab else None
    if key_ and key_ not in FILLROW: FILLROW[key_] = r
for r in mid_rows:
    ms.append([r[0], int(r[1]) if str(r[1]).isdigit() else r[1]] + r[2:10])
    src = FILLROW.get(r[10], 2)
    for i in range(1, 11):
        style(ms.cell(ms.max_row, i), t.cell(src, i))
        if r[10] == "orange": ms.cell(ms.max_row, i).fill = PatternFill("solid", fgColor="F8CBAD")
ms.append([]); lg = next(r for r in range(1, t.max_row + 1) if t.cell(r, 3).value == "Legend:")
ms.append([None, None, "Legend:", t.cell(lg, 4).value]); style(ms.cell(ms.max_row, 3), t.cell(lg, 3)); style(ms.cell(ms.max_row, 4), t.cell(lg, 4))

# QC_Findings
qf, t = sheet("QC_Findings")
qf.append([c.value for c in t[1]])
for i, c in enumerate(qf[1], 1): style(c, t.cell(1, i))
for p, c, tt in allf:
    qf.append([p.row, int(p.item) if p.item.isdigit() else p.item, p.pole, c, tt])
    for i in range(1, 6): style(qf.cell(qf.max_row, i), t.cell(2, i))
qf.append([]); qf.append([None, None, None, "O-Calc poles not matched to Vital", ", ".join(unmatched) or "None"])
# sheet order as in the team's file
want = ["QC_Summary", "Fix_Tracking", "Pivot_By_Error", "Pivot_By_Pole", "OCalc_Fix_List", "Midspan_PWR_COMM", "Sheet1", "QC_Findings"]
wb._sheets = [wb[n] for n in want] + [s for s in wb._sheets if s.title not in want]
wb.save(OUT)
print("saved", OUT)
print("tracking:", dict(tot)); print("excluded (not in team scope):", dict(excluded)); print("unmatched O-Calc:", unmatched)
print("findings:", len(allf), "poles:", len(withf))

