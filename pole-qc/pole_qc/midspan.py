"""Power-comm midspan (< 30") fix list - the method used for Applications 01-04.

For every pole whose power midspan is less than 30" above a comm midspan (Vital sheet), sort the pole into:
  A - met after make-ready   (every short comm is lowered enough, and TDS's own midspan is OK)
  B - pre-existing           (TDS's own midspan is OK; existing attachers stay short -> Y = Y + remark)
  C - TDS midspan short      (move TDS 12" below the lowest comm, or MG&E raises power, X = Y)
  D - data error             (power midspan below a comm midspan, or a comm midspan above its own attachment)
The estimated TDS midspan is the midspan of the comm whose old position TDS takes, otherwise the nearest comm
midspan + (TDS height - that comm's height) (TDS sags parallel to its neighbour). Lowering one end of a span moves
its midspan by 1/2 to all of the lowering. This is a draft for the reviewer: confirm every line in O-Calc.
"""
from collections import defaultdict

from .units import fmt
from .vital import COLS, comm_owner, final_heights

MIN = 30
GROUPS = {
    "A": "A - Met after make-ready (confirm in O-Calc)",
    "B": "B - Pre-existing (Y = Y + remark)",
    "C": "C - TDS midspan short (change TDS)",
    "D": "D - Data error",
}
GROUP_TODO = {
    "A": "Confirm post-MR midspan >= 30\" in O-Calc; update remark to 'corrected by make-ready'",
    "B": "No new make-ready; Y = Y; paste proposed remark (after confirming TDS midspan >= 30\")",
    "C": "TDS attaches at or above the existing comms, so its own midspan is short - move TDS below the lowest comm "
         "(12\" spacing) or request MG&E to raise power (X = Y); existing attachers stay pre-existing",
    "D": "Correct power / comm midspan values, then re-check",
}
HEADER = ["Item", "Pole #", "Group", "PWR midspan", "Highest comm midspan", "Separation (Vital)",
          "Est. separation after MR", "TDS midspan check (O-Calc)", "Action", "Y (Pre-existing)", "Current remark",
          "Proposed remark", "Note / condition", "Done"]
PRE = "Not caused or worsened by TDS attachment."


def _owner(label):
    return comm_owner(label.replace("MIDSPAN", "").strip())


def _lowering(p, owner):
    # the cable's own lowering (several bolts of one owner move together: take the largest), not its down guy
    return max([n for (lb, verb, n, to, raw) in p.mr
                if comm_owner(lb) == owner and verb == "LOWER" and "GUY" not in lb.upper()] or [0])


def analyse(p):
    """Return a dict for a pole with a power-comm midspan problem, else None."""
    mp = p.power("midspan")
    mids = [a for a in p.comm("midspan") if _owner(a.label) != "TDS"]
    if not mp or not mids:
        return None
    pwm = min(a.inches for a in mp)
    mid = {}
    pole_owners = {comm_owner(a.label) for a in p.comm("pole")}
    for a in mids:
        o = _owner(a.label)
        if o not in pole_owners and o in ("FIBER", "EXTENET"):
            other = {"FIBER": "EXTENET", "EXTENET": "FIBER"}[o]
            o = other if other in pole_owners else o     # 'FIBER MIDSPAN' on a pole whose fiber attacher is Extenet
        mid[o] = max(mid.get(o, 0), a.inches)
    gaps = {o: round(pwm - h) for o, h in mid.items()}
    if min(gaps.values()) >= MIN:
        return None
    pole_h, final_h = {}, {}
    for a in p.comm("pole"):
        o = comm_owner(a.label)
        if o == "TDS":
            continue
        pole_h[o] = max(pole_h.get(o, 0), a.inches)                      # several bolts: the top one
        final_h[o] = min(final_h.get(o, 1e9), min(final_heights(p, a)))   # ... and the lowest after make-ready
    top = max(mid, key=mid.get)
    r = dict(item=p.item, pole=p.pole, pwm=pwm, top=top, top_mid=mid[top], gap=gaps[top], gaps=gaps,
             mid=mid, pole_h=pole_h, final_h=final_h, tds=p.tds, notes=[], remark=str(p.v.get("remarks") or ""),
             pre_flag=str(p.v.get("pre_flag") or ""))
    # ---- D: data that cannot be right
    bad = []
    if r["gap"] < 0:
        bad.append(f"power midspan {fmt(pwm)} is BELOW the {top} midspan {fmt(mid[top])}")
    pw_pole = [a.inches for a in p.power("pole")]
    pw_drops = not pw_pole or pwm < min(pw_pole)
    for o, h in mid.items():
        # a comm midspan can sit above its attachment when the far pole is higher, but 3 ft+ while the power in the
        # same span drops is not consistent (App 04 items 250 / 254)
        if o in pole_h and h >= pole_h[o] + 36 and pw_drops:
            bad.append(f"{o} midspan {fmt(h)} is {round(h - pole_h[o])}\" ABOVE its {fmt(pole_h[o])} attachment while the power drops")
        elif o in pole_h and h > pole_h[o] + 2:
            r["notes"].append(f"{o} midspan {fmt(h)} is {round(h - pole_h[o])}\" above its {fmt(pole_h[o])} attachment - confirm the measurement.")
        elif o not in pole_h:
            r["notes"].append(f"{o} midspan {fmt(h)} is listed but {o} has no attachment height in P/Q - add it.")
    # make-ready lines that do not match the existing heights (App 06 item 021: Vital heights ~10 ft off) make
    # every estimate meaningless - re-check the data first
    for (lb, verb, n, to, raw) in p.mr:
        o = comm_owner(lb)
        hs = [a.inches for a in p.comm("pole") if comm_owner(a.label) == o]     # an owner can have several bolts
        if hs and verb == "LOWER" and min(abs(h - n - to) for h in hs) > 12:
            h0 = min(hs, key=lambda h: abs(h - n - to))
            bad.append(f"make-ready '{raw}' does not match {o}'s existing {fmt(h0)} ({fmt(h0 - n)} expected)")
    import re as _re
    m_ = _re.search(r"ATTACH AT\s*(\d+\s*'[\s\-]*\d*\s*\"?)", str(p.v.get("notes") or "").upper())
    if m_ and p.tds:
        from .units import parse_ft_in
        nt = parse_ft_in(m_.group(1))
        if getattr(p, "tds_j", None) is not None:
            r["notes"].append(f"TDS height: column {COLS['tds_h']} {fmt(p.tds_j)} vs notes {fmt(nt)} - O-Calc has TDS at {fmt(nt)}, so the estimate uses the notes; correct column {COLS['tds_h']}.")
        elif nt and abs(nt - p.tds) > 0.5:
            r["notes"].append(f"TDS height: column {COLS['tds_h']} {fmt(p.tds)} vs notes {fmt(nt)} - the estimate uses {COLS['tds_h']}; correct whichever is wrong.")
    r["has_mr"] = bool(p.mr)
    if p.stray_mr:
        r["notes"].append("Make-ready lines in the notes have no 'MAKE READY:' header (" + "; ".join(x[4] for x in p.stray_mr)
                          + ") - add the header so the lowering is part of the design.")
    if p.tds:
        for o, h in final_h.items():
            if abs(h - p.tds) < 12:
                r["notes"].append(f"TDS {fmt(p.tds)} is only {abs(round(h - p.tds))}\" from {o} {fmt(h)} at the pole (min 12\" comm-to-comm).")
    # ---- after make-ready
    after = {}
    for o, g in gaps.items():
        n = _lowering(p, o)
        after[o] = (g + n / 2, g + n) if n else (g, g)
    r["after"] = after
    # ---- estimated TDS midspan
    t = p.tds
    est, how = None, ""
    if t:
        lowered = [o for o in pole_h if final_h[o] < pole_h[o] - 1 and abs(pole_h[o] - t) <= 3 and o in mid]
        if lowered:
            o = lowered[0]
            est, how = mid[o], f"TDS {fmt(t)} takes {o}'s old position"
        else:
            cand = [o for o in pole_h if o in mid]
            if cand:
                o = min(cand, key=lambda o: abs(pole_h[o] - t))
                est = mid[o] + (t - pole_h[o])
                rel = "above" if t > pole_h[o] else "below"
                how = f"TDS {fmt(t)} is {abs(round(t - pole_h[o]))}\" {rel} {o} {fmt(pole_h[o])}"
    r["est"] = est
    r["est_sep"] = round(pwm - est) if est is not None else None
    r["how"] = how
    lowest = min(final_h.values()) if final_h else None
    r["lowest"] = lowest
    if bad:
        r["group"] = "D"
        r["bad"] = bad
    elif r["est_sep"] is not None and r["est_sep"] >= MIN:
        short = [o for o, (lo, hi) in after.items() if lo < MIN]
        r["group"] = "A" if not short and any(_lowering(p, o) for o in gaps if gaps[o] < MIN) else "B"
    else:
        r["group"] = "C"
    return r


def _pre_remark(r, extra_owners=()):
    o = r["top"]
    s = (f"Pre-existing: {o} midspan {fmt(r['top_mid'])} is {r['gap']}\" below MG&E power midspan {fmt(r['pwm'])} "
         f"(MG&E min 30\")")
    for e in extra_owners:
        s += f"; {e} midspan {fmt(r['mid'][e])} is {r['gaps'][e]}\" below power"
    return s + f". {PRE} TDS midspan meets 30\" to power."


def row(r, ocalc_lines=None, shared=None):
    g = r["group"]
    sep_after = "; ".join(
        f"{o} {r['gaps'][o]}\"" + (f" -> {lo:.0f}\"-{hi:.0f}\" after lowering {_n:.0f}\"" if (_n := hi - r['gaps'][o]) else " (no make-ready)")
        for o, (lo, hi) in sorted(r["after"].items(), key=lambda kv: kv[1][0]))
    if g == "D":
        sep_after = "-"
    est = (f"est. TDS midspan ~{fmt(r['est'])} = ~{r['est_sep']}\" below power ({r['how']})" if r["est"] is not None
           else "TDS height or comm heights missing - cannot estimate")
    others = [o for o in r["gaps"] if o != r["top"] and r["gaps"][o] < MIN]
    notes = list(r["notes"])
    if g == "D":
        check = "DATA - " + est
        action = ("Re-measure: " + "; ".join(r["bad"]) + ". If the corrected values give >= 30\", no TDS change and "
                  f"column {COLS['pre_flag']} (pre-existing) back to N; otherwise re-check with this list.")
        y, prop = "Y (re-check after re-measure)", "(decide after the midspans are re-measured)"
    elif g == "A":
        check = "OK - " + est
        action = "Make-ready corrects the existing midspan. Confirm in O-Calc (power modeled at the field midspan) and use the 'corrected by make-ready' remark."
        y = "Y"
        prop = (f"Existing: {r['top']} midspan {fmt(r['top_mid'])} was {r['gap']}\" below MG&E power midspan {fmt(r['pwm'])} "
                f"(MG&E min 30\"); corrected by {r['top']} lowering in make-ready. TDS midspan meets 30\" to power.")
    elif g == "B":
        check = ("OK - " if r["est_sep"] >= MIN + 6 else "CHECK - ") + est
        action = (f"No TDS change. {', '.join(o for o in r['gaps'] if r['gaps'][o] < MIN)} short midspan is pre-existing "
                  f"(not caused by TDS). Keep / set {COLS['pre_flag']} = Y and paste the remark once O-Calc shows TDS midspan >= 30\" below power.")
        y = "Y" if r["pre_flag"].strip().upper() == "Y" else f"Y (Vital has {r['pre_flag'] or 'blank'} - set Y with the remark)"
        prop = _pre_remark(r, others)
    else:
        check = "SHORT - " + est
        if r["lowest"]:
            new = r["lowest"] - 12
            low_o = min(r["final_h"], key=r["final_h"].get)
            new_est = (r["mid"].get(low_o, r["est"] or 0) + (new - r["pole_h"].get(low_o, r["lowest"])))
            sep_new = round(r["pwm"] - new_est)
            action = (f"Change TDS only: attach TDS 12\" below the lowest comm ({low_o} {fmt(r['lowest'])}) at {fmt(new)} - "
                      f"est. TDS midspan ~{fmt(new_est)} (~{sep_new}\" below power). Existing comms stay "
                      f"pre-existing ({COLS['pre_flag']} = Y). Or keep TDS only if MG&E raises power ({COLS['mr_flag']} = Y).")
            if sep_new < MIN:
                action += f" Moving TDS down still leaves ~{sep_new}\" - MG&E power raise ({COLS['mr_flag']} = Y) is needed."
            if new_est < 114:        # NESC 232: 9' 6" is the minimum for comm even over pedestrian-only areas
                action = (f"Do NOT lower TDS: attaching 12\" below the lowest comm ({fmt(new)}) gives a TDS midspan of ~{fmt(new_est)}, "
                          f"below the NESC 232 minimum of 9' 6\". The power midspan ({fmt(r['pwm'])}) is too low for any comm: "
                          f"MG&E power raise ({COLS['mr_flag']} = Y) is the fix; existing comms stay pre-existing ({COLS['pre_flag']} = Y).")
            elif new_est < 186:
                notes.append(f"GROUND CLEARANCE: new TDS midspan ~{fmt(new_est)} - if the span crosses a street, alley or driveway it must "
                             f"be >= 15' 6\" (NESC 232); then MG&E power raise ({COLS['mr_flag']} = Y) is the fix instead.")
            if r.get("has_mr"):
                notes.append(f"If TDS goes below the comms, the comm make-ready may no longer be needed: drop it, column {COLS['other_flag']} -> N.")
            if new_est >= 114:
                notes.append(f"Update {COLS['tds_h']}, {COLS['notes']} 'TDS FIBER TO ATTACH AT' and O-Calc to {fmt(new)}; move the TDS guy too.")
        else:
            action = f"Move TDS 12\" below the lowest comm, or request MG&E power raise ({COLS['mr_flag']} = Y)."
        y = "Y"
        prop = _pre_remark(r, others)
        notes.append("Use the remark ONLY after TDS is moved and O-Calc shows TDS midspan >= 30\" below power."
                     if "Do NOT lower" not in action else
                     "Use the remark ONLY after MG&E raises power and O-Calc shows TDS midspan >= 30\" below power.")
    if shared:
        notes.append(f"Same midspans as item(s) {', '.join(shared)} - probably one shared span: fix both poles together.")
    if ocalc_lines is not None:
        check += "\nO-Calc REPORT: " + (f"no model named {r['pole']} in the report - add it" if ocalc_lines == "MISSING" else
                   " | ".join(ocalc_lines) if ocalc_lines else
                   "the model has no span where power and comm run in the same direction - check the span angles in O-Calc")
    return [r["item"], r["pole"], GROUPS[g], fmt(r["pwm"]), f"{r['top']} {fmt(r['top_mid'])}",
            f"{r['gap']}\"" + (" (power below comm)" if r["gap"] < 0 else ""), sep_after, check, action, y,
            r["remark"] or None, prop, " ".join(notes) or None, None]


def _tds_from_ocalc(poles, ocalc_poles):
    """Column J and the notes disagree and O-Calc models TDS at the notes height: J is the typo, so the
    midspan estimate uses the notes height (App 07 item 053: J 24' 7", notes and O-Calc 16' 1")."""
    import re as _re
    from .units import parse_ft_in
    for p in poles:
        m_ = _re.search(r"ATTACH AT\s*(\d+\s*'[\s\-]*\d*\s*\"?)", str(p.v.get("notes") or "").upper())
        op = ocalc_poles.get(p.pole)
        if not (m_ and p.tds and op):
            continue
        nt = parse_ft_in(m_.group(1))
        oh = [w["h"] * 12 for w in op["wires"] if str(w["owner"]).upper() == "TDS"]
        if nt and abs(nt - p.tds) > 0.5 and oh and any(abs(h - nt) <= 2 for h in oh) and not any(abs(h - p.tds) <= 2 for h in oh):
            p.tds_j = p.tds
            p.v["tds_h"] = fmt(nt)        # loaded copy only - the Vital file is not changed


def build(poles, ocalc_poles=None, items=None):
    """poles: load_vital(); ocalc_poles: {pole_id: spans.parse_pole()} or None; items: restrict to these item #s."""
    if ocalc_poles:
        _tds_from_ocalc(poles, ocalc_poles)
    res = [r for p in poles if (r := analyse(p))]
    if items:
        want = {str(i).lstrip("0") for i in items}
        res = [r for r in res if r["item"].lstrip("0") in want]
    sig = defaultdict(list)
    for r in res:
        sig[(round(r["pwm"]), tuple(sorted((o, round(h)) for o, h in r["mid"].items())))].append(r["item"])
    sig2 = defaultdict(list)
    for r in res:
        sig2[tuple(sorted((o, round(h)) for o, h in r["mid"].items()))].append(r["item"])
    rows = []
    byitem = {r["item"]: r for r in res}
    for r in res:
        k = tuple(sorted((o, round(h)) for o, h in r["mid"].items()))
        k1 = (round(r["pwm"]), k)
        shared = [i for i in sig2[k] if i != r["item"]] if len(k) > 1 else [i for i in sig[k1] if i != r["item"]]
        # identical power + comm midspans on two poles = the two ends of one span: a comm that sags cannot be
        # higher at midspan than at both ends (App 05 items 161 / 162)
        for other in [byitem[i] for i in sig[k1] if i != r["item"]]:
            for o, h in r["mid"].items():
                ends = [x["pole_h"].get(o) for x in (r, other)]
                if all(ends) and h > max(ends) + 2:
                    msg = (f"{o} midspan {fmt(h)} is above its attachment at both ends of the span "
                           f"({fmt(ends[0])} item {r['item']}, {fmt(ends[1])} item {other['item']})")
                    if msg not in r.setdefault("bad", []):
                        r["bad"].append(msg)
                    r["group"] = "D"
        oc = None
        if ocalc_poles is not None:
            from .spans import span_lines
            op = ocalc_poles.get(r["pole"])
            oc = span_lines(op) if op else "MISSING"
        rows.append(row(r, oc, shared))
    return res, rows


SUMMARY_NOTES = [
    "Approach (same as App 01-04): no single-span resag (MG&E A5) and no small attachment moves (new bolt holes < 8\" from existing).",
    "Power-comm midspan < 30\" caused by EXISTING attachers is reported as pre-existing (Y = Y + remark), not fixed by TDS make-ready.",
    "Condition for every 'pre-existing' remark: TDS's own midspan must be >= 30\" below the power midspan in O-Calc.",
    "Est. TDS midspan = midspan of the comm whose position TDS takes, or the nearest comm midspan + (TDS height - that comm's height). "
    "Lowering at one pole only moves the midspan by 1/2 to all of the lowering.",
    "Poles with identical comm midspans are probably the two ends of one span - fix both together.",
    "O-Calc sags power only by level-end sag; field midspans can be many feet lower. Model the power at the measured midspan before signing off.",
    "This list is a draft from the rules above - the reviewer confirms each line (field photos / O-Calc).",
]


def write(path, res, rows):
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook()
    s = wb.active
    s.title = "Summary"
    s.append(["Group", "Items", "Count", "What to do"])
    for k, g in GROUPS.items():
        its = [r["item"] for r in res if r["group"] == k]
        s.append([g, ", ".join(its) or "-", len(its), GROUP_TODO[k]])
    s.append(["Total", None, len(res), None])
    s.append([])
    for t in SUMMARY_NOTES:
        s.append([t])
    f = wb.create_sheet("Fix_List")
    f.append(HEADER)
    for r in rows:
        f.append(r)
    head = PatternFill("solid", fgColor="1F4E78")
    fills = {"A": "E2EFDA", "B": "FFF2CC", "C": "FCE4D6", "D": "D9D9D9"}
    for ws in (s, f):
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = head
            c.alignment = Alignment(wrap_text=True, vertical="center")
    for row_ in f.iter_rows(min_row=2):
        g = str(row_[2].value)[:1]
        for c in row_:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row_[2].fill = PatternFill("solid", fgColor=fills.get(g, "FFFFFF"))
    for col, w in zip("ABCDEFGHIJKLMN", [7, 12, 22, 11, 20, 12, 30, 45, 60, 16, 30, 50, 45, 8]):
        f.column_dimensions[col].width = w
    for col, w in zip("ABCD", [42, 30, 8, 90]):
        s.column_dimensions[col].width = w
    f.freeze_panes = "C2"
    f.auto_filter.ref = f.dimensions
    wb.save(path)
