"""Next QC round in the team format (QC_Summary, Fix_Tracking, Pivot_By_Error, Pivot_By_Pole, OCalc_Fix_List,
Midspan_PWR_COMM, Sheet1 + QC FINDINGS, QC_Findings): re-checks every comment of the previous *_QC_checked.xlsx
against the new Vital + O-Calc extract and copies the previous file's styling."""
import sys, re, math, json, collections, copy, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pole_qc.vital import load_vital, _pre_existing_violations, COLS, comm_mr_owners, comm_owner, vital_sheet
_OWN_EQ = lambda own, mr_owner: comm_owner(own) == mr_owner
from pole_qc.ocalc import run_ocalc_checks, load_ocalc
from pole_qc.units import fmt, parse_ft_in

FIRST = "--first" in sys.argv          # first round of an application: the QC file given is only a style template
args = [a for a in sys.argv[1:] if a != "--first"]
KATAPULT = None                         # optional Katapult export / check sheet (comm attachment count + height)
if "--katapult" in args:
    _i = args.index("--katapult"); KATAPULT = args[_i + 1]; del args[_i:_i + 2]
if len(args) not in (4, 5):
    sys.exit("usage: python team_round.py PREVIOUS_QC_checked.xlsx NEW_VITAL.xlsx OCALC_EXTRACT.xlsx OUT.xlsx [PREVIOUS_VITAL.xlsx]\n"
             "       python team_round.py TEMPLATE_QC_checked.xlsx VITAL.xlsx OCALC_EXTRACT.xlsx OUT.xlsx --first")
PRIOR, VITAL, OCALC, OUT = args[:4]
PREV_VITAL = args[4] if len(args) == 5 else None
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
if KATAPULT:
    from pole_qc.katapult import load_katapult, katapult_checks
    from pole_qc.findings import Finding
    mine += [Finding(p.row, p.item, p.pole, c, t, "katapult") for p, c, t in katapult_checks(poles, load_katapult(KATAPULT))]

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
NEWLAYOUT = COLS["power"] == "O"      # 2026 template (App 03+): columns shifted one to the right
numeric_h = sum(isinstance(p.v["height"], (int, float)) for p in poles)
DROP_DATA = ("Owner name differs", "TDS bolts", "Height format uses '-'", "Application # ") + \
            (("Pole height typed as a number",) if numeric_h > len(poles) / 2 else ()) + ((" duplicated (also row",) if NEWLAYOUT else ())
MAPCAT = {"TDS HEIGHT NOTE vs COLUMN I": "DATA", "TDS NOT IN LOADING": "TDS HOA MISMATCH WITH LOADING", "NEW GUY/ANCHOR NOT IN MR": "TDS GUY VITAL vs O-CALC", "POLE OVERLOADED (>100%)": "POLE FAILS LOADING"}
if NEWLAYOUT:      # App 03 team rounds keep 'O-Calc has new TDS guy not listed' as its own category
    MAPCAT.pop("NEW GUY/ANCHOR NOT IN MR")
KEEP = {"POLE SIZE MISMATCH", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING", "PWR HOA MISMATCH WITH LOADING",
        "CLEARANCE IN LOADING (MG&E 4b/4c)", 'PWR-COMM < 40" (MG&E 4c)', 'COMM-COMM < 12"', "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
        "MR ITEM NOT IN EXISTING", "MR MATH ERROR", "SINGLE-SPAN RESAG (MG&E A5)", "MG&E GUY TYPE", "Y FLAG", "DATA",
        "NEW GUY/ANCHOR NOT IN MR", "POLE OVERLOADED (>100%)", "TDS HEIGHT NOTE vs COLUMN I", "TDS NOT IN LOADING", "FLAG X/Z vs MAKE READY", "NO TDS ATTACHMENT", "TDS TENSION (MG&E A5)",
        "GUY/ANCHOR OVER THRESHOLD", "O-CALC STRESS INPUT", "CHECK OVERTURN", "VERTICAL / BUCKLING FAILS", "ANCHOR SOIL CLASS",
        "SPAN ANGLE vs COORDINATES", "RACK BOTTOM SPOOL < 40\" (MG&E 4c)", "VERIFY SETTING DEPTH / AGL HEIGHT",
        "ATTACHMENT COUNT vs KATAPULT", "COMM HEIGHT vs KATAPULT", "OWNER vs KATAPULT", "NO O-CALC ANALYSIS"}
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
    if f.category == "TDS HEIGHT NOTE vs COLUMN I":
        text = text.replace("Note says TDS attaches at", f"Notes (col {COLS['notes']}) say TDS FIBER TO ATTACH AT").replace(" but column", " but TDS height in column")
    if f.category == "POLE OVERLOADED (>100%)":
        m = re.search(r"([\d.]+)%", text); text = f"O-Calc max utilization {m.group(1)}% > 100% (pole fails)"
    if f.category == "GUY/ANCHOR OVER THRESHOLD":     # App 06: guy / anchor / strut over 100% is a loading failure too
        cat = "POLE FAILS LOADING"
        text = text.replace(" - redesign guying (MG&E Analysis 7: flag structures and guying over threshold)", " - guy system fails (redesign guying)")
    if f.category == "NEW GUY/ANCHOR NOT IN MR":
        if NEWLAYOUT:
            text = text.replace(" - not listed in Vital notes (MG&E A9)", " - not listed in Vital notes")
            if not text.startswith("O-Calc has new TDS"): cat = "TDS GUY VITAL vs O-CALC"
        else:
            text = text.replace(" - not listed in Vital notes (MG&E A9)", " not listed in Vital notes")
    if f.category == "COMM HOA MISMATCH WITH LOADING" and NEWLAYOUT and " final " in text:
        # final = AB make-ready height when AB has an MRE for this attacher, else P/Q as listed
        own_ = text.split(" final ")[0].strip()
        mre = any(_OWN_EQ(own_, o) for o in comm_mr_owners(p))
        text = text.replace(" (O-Calc shows pre-make-ready height)", "")
        text = re.sub(r" final (.*?) vs O-Calc", lambda m: f" final {m.group(1)} " + ("(final per AB MRE)" if mre else f"(final per {COLS['att']}/{COLS['other']} - no MRE in AB)") + " vs O-Calc", text, count=1)
    add(p, cat, text)
OWN = [("TELEPHONE", ("TELEPHONE", "TELEPONE")), ("CATV", ("CATV COMPANY",)), ("AT&T", ("AT&T", "ATT", "TELCO")), ("SPECTRUM", ("SPECTRUM", "SPECTURM", "CATV")), ("FIBER", ("FIBER", "EXTENT", "EXTENET")), ("EXTENET", ())]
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
        add(p, "DATA", f"Power column ({COLS['power']}) line 'LOWEST PWR 0'-0\" = PRIMARY' - use 'LOWEST PWR <TYPE> = <height>' with a real height")
    if re.search(r"MIDSPAN\s*=\s*NO ACCESS", pw):
        add(p, "DATA", "PWR MIDSPAN = NO ACCESS - midspan not measured; power-comm midspan clearance cannot be checked")
    # height lines the parser cannot read are silently lost - report them (App 06: 'SPECTRUM CATV = 17 3"')
    for col_k in ("power", "att", "other"):
        for ln in S(v[col_k]).split("\n"):
            if "=" not in ln and re.search(r"[A-Z]\s+\d+\s*'", ln.upper()):
                add(p, "DATA", f"Column {COLS[col_k]} line '{ln.strip()}' has no '=' - write it as '<ATTACHER> <TYPE> = <height>' so it is read")
            if "=" in ln and "NO ACCESS" not in ln.upper() and not re.search(r"\d+\s*'", ln.split("=", 1)[1]):
                add(p, "DATA", f"Column {COLS[col_k]} line '{ln.strip()}' - height not readable (use ft' in\" e.g. 17' 3\")")
    if isinstance(v["pole"], str) and v["pole"] != v["pole"].strip():
        add(p, "DATA", f"Pole # '{v['pole'].strip()}' has a line break / extra space in column {COLS['pole']} - remove it")
    # a comm move smaller than MG&E's 8" bolt spacing cannot be built (new hole next to the old one) - App 07 V4 item 132
    for (lb, verb, n, to, raw) in (p.mr or []):
        if not lb.startswith("PWR") and verb in ("LOWER", "RAISE") and n is not None and 0 < n < 8:
            add(p, "DATA", f"Make-ready '{raw.strip()}' moves the attachment only {n:g}\" - less than MG&E's 8\" bolt spacing, so it cannot be built; if it only matches the O-Calc model (e.g. cable on an arm), correct O-Calc / the Vital height instead and drop the make-ready")
    if attach:
        at_pole = {owner(a.label) for a in p.comm("pole") if "RISER" not in a.label}
        at_mid = {owner(a.label) for a in p.comm("midspan")}
        if "CATV" in at_pole and "CATV" not in at_mid and "SPECTRUM" in at_mid and "SPECTRUM" not in at_pole:
            at_mid.add("CATV")          # 'CATV COMPANY CATV' at the pole, its midspan written as 'SPECTRUM MIDSPAN' (App 07)
        for o in sorted(at_pole - at_mid):
            add(p, "DATA", f"{o} midspan height not shown")
        # the reverse (App 07 V3): a midspan line for an attacher that has no height at the pole
        _grp = lambda o: {"CATV": "SPECTRUM", "EXTENT": "EXTENET", "FIBER": "EXTENET", "TELEPHONE": "AT&T"}.get(o, o)
        pole_g = {_grp(o) for o in at_pole}
        for o in sorted({owner(a.label) for a in p.comm("midspan")}):
            if _grp(o) not in pole_g:
                add(p, "DATA", f"{o} midspan listed but {o} has no attachment height at the pole in P/Q - add the attachment or remove the midspan line")
        m = re.search(r"TDS (?:FIBER )?TO ATTACH AT\s*([0-9'\" -]+)", notes)
        ci, nt = parse_ft_in(S(v["tds_h"]).strip()), parse_ft_in(m.group(1).strip()) if m else None
        # J vs notes: already reported as "Notes (col AB) say TDS FIBER TO ATTACH AT ... but TDS height in column J ..."
        if NEWLAYOUT:
            if not ci and not nt:
                add(p, "DATA", f"No TDS attach height: column {COLS['tds_h']} is blank and the notes have no 'TDS FIBER TO ATTACH AT ...' line")
            elif ci and not m:
                add(p, "DATA", f"Notes (col {COLS['notes']}) missing 'TDS FIBER TO ATTACH AT {fmt(ci)}'")
            if not re.search(r"LOWEST\s+PWR[^=\n]*=\s*\d", pw):
                add(p, "DATA", f"Power column ({COLS['power']}) has no 'LOWEST PWR <TYPE> = <height>' line - power-to-comm clearance at the pole cannot be checked")
    if attach and NEWLAYOUT:
        for c_ in ("power", "att", "other"):
            for mm in re.finditer(r"(\d+)\s*'\s*-?\s*(\d+)\s*\"", S(v[c_])):
                if int(mm.group(2)) > 11:
                    add(p, "DATA", f"Invalid height {mm.group(1)}' {mm.group(2)}\" in col {COLS[c_]} (inches must be 0-11)")
    if attach and any(S(v[c]).strip() in ("", "None", "\xa0") for c in ("mr_flag", "pre_flag", "other_flag")):
        add(p, "DATA", "X/Y/Z flag column(s) blank - enter Y or N")
    nr = near.get(p.row)
    t = p.pole.strip()
    pid = match.get(p.row)
    vl = ll(v["latlon"])
    own_ok = bool(pid and vl and pid in OLL and pid.upper() in (t.upper(), (t + "-OLD").upper()) and dist(vl, OLL[pid]) <= 25)
    nt_name = t.upper() == "NT" and nr and nr[1].upper() == f"{S(v['item']).strip()}-NT".upper()
    # the pole has its own O-Calc model here: a second model with copied GPS (e.g. 19G12-D6 at D7) is that model's error
    if nr and nr[0] < 10 and nr[1].upper() != t.upper() and not nr[1].startswith("02_") and not own_ok and not nt_name and not t.upper().endswith("-OLD"):
        add(p, "DATA", f"Pole # {t} matches O-Calc {nr[1]} by location - Vital pole # should read {nr[1]}" if nr[1].upper() == (t + "-OLD").upper()
            else f"Pole # {t} but the O-Calc model at this location is {nr[1]} - make the Vital pole # and the O-Calc pole name agree")
    if pid and vl and pid in OLL and dist(vl, OLL[pid]) > 25:
        at = [q for q in poles if q is not p and ll(q.v["latlon"]) and dist(ll(q.v["latlon"]), OLL[pid]) < 5]
        add(p, "LOADING LOCATION", f"O-Calc {pid} lat/long is {dist(vl, OLL[pid]):.0f} m from Vital lat/long"
            + (f" - it is the GPS of item {S(at[0].v['item']).strip()} ({at[0].pole.strip()}), copied into this model; correct the O-Calc pole GPS"
               if at else ""))
    # Y = Y without a violation
    if S(v["pre_flag"]).strip().upper() == "Y" and not _pre_existing_violations(p, T):
        add(p, "Y FLAG", "Y (pre-existing violation) = Y but no existing violation found in data")
    # Z = Y without other-attacher make-ready (App 03 team wording)
    if NEWLAYOUT and S(v["other_flag"]).strip().upper() == "Y" and not (p.mr or p.mr2 or re.search(r"LOWER|RAISE|TRANSFER|MAKE READY", notes)):
        add(p, "Z FLAG", "Z (other attacher work) = Y but no other-attacher make-ready in notes")
    # X = Y without power make-ready
    if S(v["mr_flag"]).strip().upper() == "Y" and not re.search(r"PWR|POWER|SECONDARY|PRIMARY|NEUTRAL|DRIP|RISER|STREET|ST LT|MG&E|REPLACE|TRANSFER|RAISE", notes):
        add(p, "X FLAG", "X (MG&E MR required) = Y but no power make-ready in notes")
    # midspan power-comm in the team's wording + Midspan sheet
    mp = p.power("midspan"); mc = p.comm("midspan")
    if mp and mc:
        pwm = min(a.inches for a in mp); top = max(mc, key=lambda a: a.inches)
        gap = int(round(pwm - top.inches)); ow = owner(top.label)
        dw = "D/W" in S(v["power"]).upper() or "D/W" in top.raw.upper()
        pre_rmk = bool(re.search(r"PRE-?EXISTING[^\n]*MID\s*SPAN", notes))   # team accepts a pre-existing midspan remark (Y flag must then be Y)
        if gap < 0:
            add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', f"PWR midspan {fmt(pwm)} is {-gap}\" BELOW comm midspan {fmt(top.inches)} - check the midspan heights entered (likely data error)"
                + ("" if S(v.get("remarks")).strip() else f" - no comment in column {COLS['remarks']}"))
            mid_rows.append([p.row, p.item, p.pole, fmt(pwm), fmt(top.inches), ow, gap, 30 - gap, "Not labeled", f"PWR midspan entered below comm midspan - re-measure / correct column {COLS['power']} or {COLS['att']}/{COLS['other']}", "grey"])
        elif gap < T.get("pwr_comm_midspan_in", 30):
            no_ac = not S(v.get("remarks")).strip()
            if not pre_rmk: add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', f"PWR midspan {fmt(pwm)} only {gap}\" above {ow} midspan {fmt(top.inches)} (MG&E min 30\" anywhere in span)" + ("" if dw else " - span type not labeled; confirm if D/W")
                                + (f" - no comment in column {COLS['remarks']}" if no_ac else ""))
            mid_rows.append([p.row, p.item, p.pole, fmt(pwm), fmt(top.inches), ow, gap, 30 - gap, "D/W" if dw else "Not labeled - confirm",
                             "Pre-existing remark in notes - Y flag must be Y" if pre_rmk else "D/W span - add D/W midspan note" if dw else f"Confirm whether this span is a D/W. If D/W, add D/W midspan note; otherwise make-ready needed to obtain 30\" ({30 - gap}\" short)", "orange" if dw else "yellow"])
# comm midspans after make-ready: lowering one end drops the midspan by about half the lowering;
# a span shared with the next/previous pole (same owner, same midspan) lowered at both ends drops by the average of the two
from pole_qc.midspan import _lowering
_seq = list(poles)
for i, p in enumerate(_seq):
    for a in p.comm("midspan"):
        own_ = comm_owner(a.label.replace("MIDSPAN", "").strip())
        if own_ == "TDS":
            continue
        low = _lowering(p, own_)
        if not low:
            continue
        drop, note = low / 2, f"{own_} lowered {low}\" at this pole"
        for q in (_seq[i - 1] if i else None, _seq[i + 1] if i + 1 < len(_seq) else None):
            if q is None:
                continue
            same = [b for b in q.comm("midspan") if comm_owner(b.label.replace("MIDSPAN", "").strip()) == own_ and abs(b.inches - a.inches) < 0.5]
            ql = _lowering(q, own_)
            if same and ql:
                drop, note = (low + ql) / 2, f"shared span with item {q.item}: {own_} lowered {low}\" here and {ql}\" at {q.item}"
                break
        after = a.inches - drop
        if after < T["comm_midspan_min_in"]:
            ac = S(p.v.get("remarks")).strip()
            add(p, "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
                f"After make-ready {own_} midspan about {fmt(round(after))} (existing {fmt(a.inches)}; {note}) < 9' 6\" - the make-ready creates the violation; "
                f"change the lowering / resag the span" + (f" (column {COLS['remarks']} remark is not enough - the design must keep 9' 6\")" if ac else ""))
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

# ---------------------------------------------------------------- application-level items read from the sheet itself
APP_EXTRA = []
_vw = openpyxl.load_workbook(VITAL, data_only=True); _vs = vital_sheet(_vw)
if NEWLAYOUT:
    hdr_app = S(_vs["I2"].value).strip()
    other_app = collections.defaultdict(list)
    for p in poles:
        a_ = S(p.v["app"]).split("\n")[0].strip()
        if hdr_app and a_ and a_.upper() != hdr_app.upper(): other_app[a_].append(k(p.item) or p.pole)
    for a_, its in sorted(other_app.items()):
        APP_EXTRA.append(f"Vital: column {COLS['app']} (Pole Map #) reads {a_} on {len(its)} rows (items {', '.join(its[:12])}{' ...' if len(its) > 12 else ''}) but this sheet is {hdr_app} - update column {COLS['app']} to {hdr_app}.")
    # duplicate item #s (SCIDs) are expected in App 04+ - not reported (user, 2026-12)
    nomod = [f"{S(p.item).strip() or '?'} ({p.pole.strip()})" for p in poles if p.row not in match]
    if nomod:
        APP_EXTRA.append(f"O-Calc: no analysis found for {len(nomod)} Vital poles - {', '.join(nomod)} - add the O-Calc model or confirm the pole name / location.")
    if unmatched:
        APP_EXTRA.append(f"O-Calc: {len(unmatched)} models do not match any Vital pole by name or location - {', '.join(sorted(unmatched))} - remove from this application or add the pole to the Vital.")
    hdr3 = {c.column_letter: S(c.value).replace("\n", " ").strip() for c in _vs[3]}
    filled = collections.Counter(); samples = collections.defaultdict(set)
    first_row = min(p.row for p in poles)
    for col in ("AD", "AE", "AF", "AG"):
        if hdr3.get(col, "").upper() == "QC FINDINGS": continue   # QC column the designer moved into this range
        for r_ in range(first_row, _vs.max_row + 1):
            val = S(_vs[f"{col}{r_}"].value).strip()
            if val and val != "\xa0": filled[col] += 1; samples[col].add(val[:25])
    if filled:
        APP_EXTRA.append("Vital: MG&E-only columns (to be completed by MG&E) contain applicant entries - " +
                         "; ".join(f"{c} {hdr3.get(c) or ''}: {n} rows ({', '.join(sorted(samples[c])[:4])})".replace("  ", " ") for c, n in sorted(filled.items())) + " - clear before submittal.")
    inacc = [k(p.item) or p.pole for p in poles if "INACCESS" in " ".join(S(_vs[f"{c}{p.row}"].value) for c in ("AB", "AC", "AD", "AE", "AF")).upper()]
    if inacc:
        APP_EXTRA.append(f"Vital: {len(inacc)} poles marked INACCESSIBLE (items {', '.join(inacc)}) - heights on these rows are not field-measured; state the source (MG&E GIS / photos) in the notes.")

# ---------------------------------------------------------------- previous comments
prior = collections.defaultdict(list)
pmeta = {}
for r in ([] if FIRST else tpl["QC_Findings"].iter_rows(min_row=2, values_only=True)):
    if r[3] and r[1] not in (None, ""):
        prior[(k(r[1]), r[3])].append(S(r[4])); pmeta[k(r[1])] = r[2]
itemrow = {k(p.item): p for p in poles}
# reuse the previous wording where the values are the same (so a re-worded but unchanged finding stays STILL OPEN)
same_as = {}
vals = lambda t: tuple(re.findall(r"\d+' \d+\"|\d+(?:\.\d+)?%|\d+/\d+|\d+ m", t))  # keep order: Vital/O-Calc values swapping sides is a change, not the same finding
for (it, cat), lines in prior.items():
    p = itemrow.get(it)
    if not p: continue
    for i, (c, t) in enumerate(cur[p.row]):
        if c != cat or t in lines: continue
        same = [l for l in lines if vals(l) and vals(l) == vals(t)]
        # same values, new wording (e.g. the attacher renamed TELEPHONE COMPANY -> AT&T in the Vital):
        # still the same finding for tracking, but the QC file shows the current wording
        if same: same_as[(p.row, t)] = same[0]

curk = collections.defaultdict(list)
curshow = collections.defaultdict(list)
for p in poles:
    for c, t in cur[p.row]:
        curk[(k(p.item), c)].append(same_as.get((p.row, t), t)); curshow[(k(p.item), c)].append(t)
track = []
for key in sorted(set(prior) | set(curk), key=lambda x: (len(x[0].split(".")[0]), x[0], x[1])):
    a, b = prior.get(key, []), curk.get(key, [])
    st = "NEW" if not a else "FIXED" if not b else "STILL OPEN" if set(a) == set(b) else "CHANGED"
    p = itemrow.get(key[0])
    track.append([key[0], p.pole if p else pmeta.get(key[0]), key[1], st, "\n".join(a) or None, "\n".join(curshow.get(key, [])) or None])

# ---------------------------------------------------------------- write
wb = openpyxl.load_workbook(VITAL)
# QC sheets the designer left in the returned Vital are stale copies: the new ones replace them
for _n in ["QC_Summary", "Fix_Tracking", "Response_Check", "Pivot_By_Error", "Pivot_By_Pole", "OCalc_Fix_List", "Midspan_PWR_COMM", "QC_Findings"]:
    if _n in wb.sheetnames and wb[_n] is not vital_sheet(wb): del wb[_n]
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
order.insert(order.index("TDS GUY VITAL vs O-CALC"), "NEW GUY/ANCHOR NOT IN MR"); order.insert(0, "TDS TENSION (MG&E A5)")
pe_t = tpl["Pivot_By_Error"]
PE_DETAIL = next(r for r in range(1, pe_t.max_row + 1) if S(pe_t.cell(r, 1).value) == "DETAIL BY ERROR")
FIXIN = {"TDS TENSION (MG&E A5)": "O-Calc", "POLE SIZE MISMATCH": "O-Calc / Vital", "TDS HOA MISMATCH WITH LOADING": "O-Calc / Vital",
         "COMM HOA MISMATCH WITH LOADING": "O-Calc / Vital", "PWR HOA MISMATCH WITH LOADING": "O-Calc / Vital", "TDS GUY VITAL vs O-CALC": "O-Calc / Vital",
         "LOADING LOCATION": "O-Calc / Vital", "MG&E GUY TYPE": "O-Calc", "CLEARANCE IN LOADING (MG&E 4b/4c)": "Design (MR) / O-Calc",
         'PWR-COMM < 40" (MG&E 4c)': "Design (MR)", 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)': "Design (MR)", "POLE FAILS LOADING": "Design",
         "NEW GUY/ANCHOR NOT IN MR": "Vital", "MR ITEM NOT IN EXISTING": "Vital", "X FLAG": "Vital", "Y FLAG": "Vital", "Z FLAG": "Vital", "DATA": "Vital",
         "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)": "Vital (pre-existing)"}
FIXIN.update({r[0]: r[1] for r in pe_t.iter_rows(min_row=2, max_row=PE_DETAIL - 2, values_only=True) if r[0]})
FIXIN.update({'COMM-COMM < 12"': "Design (MR)", "SINGLE-SPAN RESAG (MG&E A5)": "Design (MR)",
              "MR MATH ERROR": "Vital", "NO TDS ATTACHMENT": "Vital"})
# checks added later (setting depth, rack spool, span angle, stress input, overturn ...) go before DATA, never dropped
_extra = sorted({cc for r in cur.values() for cc, _ in r} - set(order))
order[order.index("DATA"):order.index("DATA")] = _extra
FIXIN.update({c: ("O-Calc" if c in ("O-CALC STRESS INPUT", "ANCHOR SOIL CLASS", "SPAN ANGLE vs COORDINATES") else
                  "Vital (field check)" if c.startswith(("VERIFY", "RACK")) else
                  "Vital / O-Calc (Katapult)" if "KATAPULT" in c else "Design") for c in _extra if c not in FIXIN})
cats_used = [c for c in order if any(c == cc for r in cur.values() for cc, _ in r)]
allf = [(p, c, t) for p in sorted(poles, key=lambda p: p.row) for c, t in sorted(cur[p.row], key=lambda x: order.index(x[0]) if x[0] in order else 99)]

# Sheet1 findings column (old template: AC; 2026 template: first free column after the MG&E section)
ws = vital_sheet(wb)
t1 = tpl["Sheet1"] if "Sheet1" in tpl.sheetnames else next(s_ for s_ in tpl.worksheets if any(S(c.value).strip() == "QC FINDINGS" for r_ in s_.iter_rows(max_row=5) for c in r_))
tq = next((c.column_letter for c in t1[3] if S(c.value).strip() == "QC FINDINGS"), "AC")
if NEWLAYOUT:
    QCOL = next((c.column_letter for c in ws[3] if S(c.value).strip() == "QC FINDINGS"), None)
    if not QCOL:   # first column with nothing in it on any row - never overwrite applicant / MG&E entries
        lastc = max(c.column for row_ in ws.iter_rows() for c in row_ if S(c.value).strip() not in ("", "\xa0"))
        QCOL = openpyxl.utils.get_column_letter(lastc + 1)
else:
    QCOL = "AC"
RESP_COL = QCOL
resp_map = {p.row: ws[f"{QCOL}{p.row}"].value for p in poles}
if NEWLAYOUT:
    # designer replies written outside the QC column (e.g. in MG&E columns AE/AF or after the QC column)
    _qi = openpyxl.utils.column_index_from_string(QCOL)
    _rc = [c for c in range(openpyxl.utils.column_index_from_string("AD"), ws.max_column + 1) if c != _qi]
    _resp = {p.row: [(openpyxl.utils.get_column_letter(c), S(ws.cell(p.row, c).value).strip()) for c in _rc] for p in poles}
    _resp = {r_: [(c, v) for c, v in l if v and v != "\xa0" and not re.fullmatch(r"[YN]|\d+\s*'.*", v)] for r_, l in _resp.items()}
    _used = sorted({c for l in _resp.values() for c, _ in l}, key=lambda c: (len(c), c))
    if _used:
        RESP_COL = "/".join(_used)
        resp_map = {r_: "\n".join((f"{c}: {v}" if len(_used) > 1 else v) for c, v in l) for r_, l in _resp.items()}
ws[f"{QCOL}3"] = "QC FINDINGS"; style(ws[f"{QCOL}3"], t1[f"{tq}3"]); ws.column_dimensions[QCOL].width = t1.column_dimensions[tq].width or 60
for p in poles:
    lines = [f"{c}: {t}" for pp, c, t in allf if pp is p]
    if lines or NEWLAYOUT:
        ws[f"{QCOL}{p.row}"] = "\n".join(lines) or "QC OK - NO VIOLATIONS FOUND"; style(ws[f"{QCOL}{p.row}"], t1[f"{tq}4"])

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
for txt in APP_EXTRA:
    sm.append([txt]); style(sm.cell(sm.max_row, 1), app[-1][0] if app else t["A1"])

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
for r in range(2, PE_DETAIL - 1):
    if t.cell(r, 2).value and t.cell(r, 2).value not in fixrow: fixrow[t.cell(r, 2).value] = r
for c in cats_used:
    rows_ = [(p, tt) for p, cc, tt in allf if cc == c]
    pe.append([c, FIXIN.get(c, "Vital"), len({p.row for p, _ in rows_}), len(rows_), uk([k(p.item) for p, _ in rows_])])
    src = fixrow.get(FIXIN.get(c), 2)
    for i in range(1, 6): style(pe.cell(pe.max_row, i), t.cell(src, i))
pe.append([]); pe.append(["DETAIL BY ERROR"]); style(pe.cell(pe.max_row, 1), t.cell(PE_DETAIL, 1))
for c in cats_used:
    pe.append([c, FIXIN.get(c, "Vital")]); style(pe.cell(pe.max_row, 1), t.cell(PE_DETAIL + 1, 1)); style(pe.cell(pe.max_row, 2), t.cell(PE_DETAIL + 1, 2))
    for p, cc, tt in allf:
        if cc == c:
            pe.append([None, f"Item {k(p.item)}", match.get(p.row) or "", p.pole, tt])
            for i in range(2, 6): style(pe.cell(pe.max_row, i), t.cell(PE_DETAIL + 2, i))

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
# Response_Check (App 03 team format): one row per pole - designer response vs previous / current findings
if "Response_Check" in tpl.sheetnames:
    rc, t = sheet("Response_Check", 2)
    rc.append([c.value for c in t[1]]); rc.cell(1, 4).value = f"Response (col {RESP_COL})"
    for i, c in enumerate(rc[1], 1): style(c, t.cell(1, i))
    prevcats = collections.defaultdict(set); curcats = collections.defaultdict(set)
    for (it, c) in prior: prevcats[it].add(c)
    for (it, c) in curk: curcats[it].add(c)
    verdicts = collections.Counter()
    for p in sorted(poles, key=lambda p: p.row):
        it = k(p.item); a, b = prevcats.get(it, set()), curcats.get(it, set())
        resp = S(resp_map.get(p.row)).strip() if not FIRST else ""
        verdict = "EXPLANATION - REVIEW" if resp else ("NO RESPONSE - FIRST ROUND" if FIRST else "NO RESPONSE")
        verdicts[verdict] += 1
        vit = sorted(c for c in a & b if FIXIN.get(c, "Vital").startswith("Vital"))
        oc_ = sorted(c for c in a & b if not FIXIN.get(c, "Vital").startswith("Vital"))
        J = lambda l: "\n".join(sorted(l)) or None
        rc.append([p.row, p.item, p.pole, resp or None, verdict, J(a), J(a - b), J(vit), J(oc_), J(b - a)])
        for i in range(1, 11): style(rc.cell(rc.max_row, i), t.cell(2, i))
    rc.append([]); rc.append([None, "Totals:", "   ".join(f"{k_}: {v_}" for k_, v_ in verdicts.items())])
# sheet order as in the team's file
want = ["QC_Summary", "Fix_Tracking", "Response_Check", "Pivot_By_Error", "Pivot_By_Pole", "OCalc_Fix_List", "Midspan_PWR_COMM", ws.title, "QC_Findings"]
want = [n for n in want if n in wb.sheetnames]
wb._sheets = [wb[n] for n in want] + [s for s in wb._sheets if s.title not in want]
wb.save(OUT)
print("saved", OUT)
print("tracking:", dict(tot)); print("excluded (not in team scope):", dict(excluded)); print("unmatched O-Calc:", unmatched)
print("findings:", len(allf), "poles:", len(withf))

