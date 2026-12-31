"""Vital vs O-Calc checks.

O-Calc data is read from a *normalized* workbook (sheets `poles`, `attachments`, `wires`; see
README for columns). Producing that workbook from the O-Calc Analysis Report PDF is a separate
extraction step (extract_ocalc.py) that has to be written against a real report.
"""
import re
from collections import defaultdict

import openpyxl

from .findings import Finding
from .units import fmt, parse_ft_in
from .vital import final_height, comm_owner, COLS

SHEETS = {
    "poles": ["pole_id", "pole_height_ft", "pole_class", "species", "setting_depth_ft", "structure_type",
              "buckling_constant", "loading_pct"],
    "attachments": ["pole_id", "owner", "category", "type", "subtype", "description", "height_in",
                    "bolt_angle_deg", "is_new", "guy_size", "anchor_owner", "lead_ft", "anchor_angle_deg"],
    "wires": ["pole_id", "owner", "role", "conductor", "tension_lb", "spans", "height_in"],
}


def make_template(path):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, cols in SHEETS.items():
        wb.create_sheet(name).append(cols)
    wb.save(path)


def load_ocalc(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    data = {}
    for name in SHEETS:
        ws = wb[name]
        hdr = [str(c.value).strip() for c in ws[1]]
        data[name] = [dict(zip(hdr, [c.value for c in row])) for row in ws.iter_rows(min_row=2)
                      if any(c.value is not None for c in row)]
    by = {n: defaultdict(list) for n in ("attachments", "wires")}
    for n in by:
        for r in data[n]:
            by[n][str(r["pole_id"])].append(r)
    poles = {str(r["pole_id"]): r for r in data["poles"]}
    return poles, by["attachments"], by["wires"]


def _f(x, d=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def _yes(x):
    return str(x or "").strip().upper() in ("Y", "YES", "TRUE", "1")


def _owner(s):
    s = re.sub(r"[^A-Z0-9&]", "", str(s or "").upper())
    return s


def normalize_conductor(name):
    """O-Calc conductor name -> key of the MG&E NESC-heavy tension table (or None)."""
    s = str(name or "").upper().replace("#", "").replace(" ", "")
    s = re.sub(r"AWG\d*$", "", s) if "AAC" in s else s.replace("AWG", "")
    if "COPPER" in s:
        m = re.match(r"(\d+/0|\d+)", s)
        return f"{m.group(1)}CU" if m else None
    for tag, key in (("AAC", "AL"), ("TRIPLEX", "TRI"), ("QUAD", "QUAD"), ("DUPLEX", "DUP"), ("ACSR", "ACSR")):
        if tag in s:
            size_re = r"(336|477|\d+/0|\d+)" if key == "ACSR" else r"(\d+/0|\d+)"
            m = re.search(tag + size_re, s) or re.search(size_re + tag, s)
            if not m:
                return None
            k = m.group(1) + key
            if key == "ACSR" and m.group(1) == "336":
                k += "26" if "26/7" in s or "LINNET" in s else "18"
            return k
    return None


_OWNER_ALIASES = {"ATT": "AT&T", "SPECTURM": "SPECTRUM", "FIBERCOMPANY": "FIBER", "EXTENET": "EXTENT",
                  "TELEPHONECOMPANY": "TELEPHONE", "TELEPONE": "TELEPHONE", "CATVCOMPANY": "CATV"}


def _vital_owner(label):
    name = re.sub(r"\s+(CATV|TELCO|FIBER OPTIC|FIBER)(\s*\d+)?$", "", label.strip())     # 'TELEPHONE COMPANY TELCO 1'
    name = re.sub(r"\s+\d+$", "", name)
    o = _owner(name)
    return _OWNER_ALIASES.get(o, o)


def _power_type(label):
    l = label.replace("PWR ", "")
    if re.search(r"\bOHG\b|GUY", l):
        return "guy"           # 'OHG' = MG&E overhead (span) guy, not a conductor
    if "DRIP" in l or "DRILOOP" in l:
        return None            # drip loops are not modeled in O-Calc (vendor note accepted) - not compared
    if any(k in l for k in ("SECONDARY", "NEUTRAL", "PRIMARY", "SERVICE", "POWER DROP")):
        return "wire"
    if "RISER" in l:
        return "riser"
    if "STREET LIGHT" in l:
        return "streetlight"
    if "GUY" in l:
        return "guy"
    return None   # drip loop etc. - not modeled separately in O-Calc


def span_angle_checks(opoles, owires, tol_deg=2.0):
    """O-Calc span angles vs the bearings between pole coordinates.

    O-Calc's angle convention is found from the data (the offset most spans agree on). A span is matched to the
    pole whose distance agrees with the span length. Returns {pole_id: [(angle_ocalc, angle_coords, diff, to_pole)],
    "_moment": {pole_id: est. extra moment ft-lb (unfactored)}}."""
    import math
    ll = {pid: (_f(o.get("latitude")), _f(o.get("longitude"))) for pid, o in opoles.items()}
    ll = {k: v for k, v in ll.items() if None not in v and -180 < v[1] < 180 and v[1] != 0}

    def geo(a, b):
        dy = (b[0] - a[0]) * 111_000
        dx = (b[1] - a[1]) * 111_000 * math.cos(math.radians(a[0]))
        return math.degrees(math.atan2(dx, dy)) % 360, math.hypot(dx, dy) / 0.3048

    def wrap(x):
        return (x + 180) % 360 - 180
    spans = {}
    for pid, ws in owires.items():
        if pid not in ll:
            continue
        for w in ws:
            a, sp = _f(w.get("lead_angle_deg")), _f(w.get("span_ft"))
            if a is not None and sp and str(w.get("role")).lower() not in ("service", "drop"):
                spans.setdefault(pid, {}).setdefault((round(a, 1), round(sp, 1)), []).append(w)
    cand = []
    for pid, ss in spans.items():
        for (a, sp) in ss:
            for q, lq in ll.items():
                if q == pid:
                    continue
                b, d = geo(ll[pid], lq)
                if abs(d - sp) <= max(0.12 * sp, 12):
                    cand.append((pid, a, sp, q, b))
    if not cand:
        return {}, {}
    best = None
    for sign in (1, -1):                      # angle = off + sign * bearing
        offs = [(a - sign * b) % 360 for _, a, _, _, b in cand]
        for o in range(0, 360):
            n = sum(1 for x in offs if abs(wrap(x - o)) <= 6)
            if not best or n > best[0]:
                best = (n, sign, o)
    _, sign, off = best
    offs = [wrap((a - sign * b) % 360 - off) for _, a, _, _, b in cand]
    near = [x for x in offs if abs(x) <= 6]
    off = (off + (sorted(near)[len(near) // 2] if near else 0)) % 360
    out, mom = {}, {}
    used = {}
    for pid, a, sp, q, b in cand:
        pred = (off + sign * b) % 360
        d = wrap(a - pred)
        if abs(d) > 15:
            continue
        k = (pid, a, sp)
        if k not in used or abs(d) < abs(used[k][2]):
            used[k] = (a, pred, d, q)
    for (pid, a, sp), (a_, pred, d, q) in used.items():
        # field GPS is good to a couple of metres: on a short span that alone moves the bearing several degrees,
        # so only an angle off by more than that (2 m across the span) is reported
        gps = math.degrees(math.atan2(2.0, sp * 0.3048)) if sp else 0
        if abs(d) >= max(tol_deg, gps):
            out.setdefault(pid, []).append((a_, pred, d, q, sp))
        mx = my = 0.0
    for pid in out:
        mx = my = 0.0
        for (p2, a, sp), (a_, pred, d, q) in used.items():
            if p2 != pid:
                continue
            for w in spans[pid][(a, sp)]:
                t, h = _f(w.get("tension_lb")) or 0, (_f(w.get("height_in")) or 0) / 12
                u0 = (math.cos(math.radians(a)), math.sin(math.radians(a)))
                u1 = (math.cos(math.radians(pred)), math.sin(math.radians(pred)))
                mx += t * h * (u1[0] - u0[0])
                my += t * h * (u1[1] - u0[1])
        mom[pid] = math.hypot(mx, my)
    return out, mom


def run_ocalc_checks(vital_poles, ocalc_path, rules):
    T = rules["thresholds"]
    tol = T["hoa_tolerance_in"]
    opoles, oatts, owires = load_ocalc(ocalc_path)
    _k = lambda x: str(x).strip().lstrip("0") or "0"
    byitem = {_k(pid.split("_")[-1]): pid for pid in opoles}
    bytag = {str(pid).strip().upper(): pid for pid in opoles}   # newer reports use the pole tag as Pole ID
    matched = set()
    F, missing = [], []

    # application-wide TDS strand tension (MG&E Analysis 5: same tension along the whole cable)
    tds_t = [(_f(w["tension_lb"]), pid) for pid, ws in owires.items() for w in ws if str(w["role"]).lower() == "tds" and _f(w["tension_lb"])]
    common_t = max(set(t for t, _ in tds_t), key=lambda t: sum(1 for x, _ in tds_t if x == t)) if tds_t else None

    span_off, span_mom = span_angle_checks(opoles, owires, T.get("span_angle_tol_deg", 2.0))

    tagcount = defaultdict(int)
    for p in vital_poles:
        tagcount[str(p.pole or "").strip().upper()] += 1

    def _ll(txt):
        m = re.findall(r"-?\d+\.\d+", str(txt or ""))
        return (float(m[0]), float(m[1])) if len(m) >= 2 else None

    def _nearest(p, tag):
        """Two Vital rows share a tag: pick the O-Calc pole (tag or tag-OLD) nearest the row's lat/long."""
        vl = _ll(p.v.get("latlon"))
        cands = [pid for t, pid in bytag.items() if t == tag or t.startswith(tag + "-")]
        best = []
        for pid in cands:
            op = opoles[pid]
            ol = (_f(op.get("latitude")), _f(op.get("longitude")))
            if vl and None not in ol:
                best.append(((vl[0] - ol[0]) ** 2 + (vl[1] - ol[1]) ** 2, pid))
        if not best:
            return bytag.get(tag)
        d, pid = min(best)
        ol = (_f(opoles[pid].get("latitude")), _f(opoles[pid].get("longitude")))
        for q in vital_poles:                     # another row with this tag sits nearer to the model: not ours
            if q is p or str(q.pole or "").strip().upper() != tag:
                continue
            ql = _ll(q.v.get("latlon"))
            if ql and (ql[0] - ol[0]) ** 2 + (ql[1] - ol[1]) ** 2 < d:
                return None
        return pid

    for p in vital_poles:
        tag = str(p.pole or "").strip().upper()
        pid = None
        if tag not in ("", "NT", "NA", "NONE"):
            pid = _nearest(p, tag) if tagcount[tag] > 1 else bytag.get(tag)
            if pid and str(pid).strip().upper() != tag:
                F.append(Finding(p.row, p.item, p.pole, "DATA",
                                 f"Pole # {p.pole} is used on more than one Vital row; by lat/long this row is O-Calc {pid} - correct the Vital pole #", "ocalc"))
        pid = pid or byitem.get(_k(p.item))
        if pid is None and tag.endswith("-OLD"):          # Vital 'X-OLD' vs O-Calc 'X' (or the reverse below)
            pid = bytag.get(tag[:-4])
        if pid is None and tag:
            pid = bytag.get(tag + "-OLD")
        if pid is None:                                    # last resort: an O-Calc pole at this row's lat/long (<15 m)
            vl = _ll(p.v.get("latlon"))
            near = []
            for opid, op in opoles.items():
                ol = (_f(op.get("latitude")), _f(op.get("longitude")))
                if vl and None not in ol:
                    dm = ((vl[0] - ol[0]) * 111000) ** 2 + ((vl[1] - ol[1]) * 111000 * 0.73) ** 2
                    if dm < 15 ** 2 and opid not in matched:
                        near.append((dm, opid))
            pid = min(near)[1] if near else None
        if pid:
            matched.add(pid)

        def add(cat, text):
            F.append(Finding(p.row, p.item, p.pole, cat, text, "ocalc"))

        if pid is None:
            if getattr(p, "kind", "attach") == "attach":
                missing.append(p.item)
                add("NO O-CALC ANALYSIS", f"No O-Calc pole {p.item} in the Analysis Report - pole loading not demonstrated (MG&E Analysis 7)")
            continue
        op, atts, wires = opoles[pid], oatts.get(pid, []), owires.get(pid, [])
        tds = [a for a in atts if str(a["category"]).lower() == "tds"]
        tds_cable = sorted([a for a in tds if str(a["type"]).lower() == "cable"], key=lambda a: -_f(a["height_in"], 0))

        # ---- pole size -------------------------------------------------------------------
        if p.v["height"] is not None and p.v["cls"] is not None:
            hv = p.v["height"]
            vh = int(hv) if isinstance(hv, (int, float)) else int(round((parse_ft_in(hv) or 0) / 12))
            vc = str(p.v["cls"]).strip()
            oh, oc = _f(op["pole_height_ft"]), str(op["pole_class"]).strip()
            if oh is not None and (vh != int(oh) or vc != oc):
                add("POLE SIZE MISMATCH", f"Pole size Vital {vh}'/{vc} vs O-Calc {int(oh)}/{oc}")
        else:
            add("POLE SIZE MISMATCH", f"Vital height/class blank; O-Calc modeled {op['pole_height_ft']}/{op['pole_class']} - confirm against field/MG&E GIS")

        # ---- PLA in Vital vs O-Calc ---------------------------------------------------------
        pct = _f(op["loading_pct"])
        if getattr(p, "pla", None) and pct is not None and abs(p.pla[1] - pct) > 0.5:
            add("PLA % VITAL vs O-CALC", f"Vital notes proposed PLA {p.pla[1]}% but O-Calc max capacity is {pct}%")

        if getattr(p, "kind", "attach") != "attach":
            if tds_cable:
                add("TDS NOT IN LOADING", f"O-Calc {pid} models TDS at {fmt(_f(tds_cable[0]['height_in']))} but the Vital row "
                    + ("is incomplete (no TDS height, existing attachments or notes)" if p.kind == "incomplete" else "says no TDS attachment"))
            continue

        # ---- TDS / COMM / PWR heights of attachment ---------------------------------------
        if not tds_cable:
            add("TDS NOT IN LOADING", f"TDS cable not modeled in O-Calc {pid}")
        elif p.tds is not None and all(abs(_f(a["height_in"]) - p.tds) > tol for a in tds_cable):
            add("TDS HOA MISMATCH WITH LOADING", f"TDS height Vital {fmt(p.tds)} vs O-Calc {', '.join(fmt(_f(a['height_in'])) for a in tds_cable)}")
        if len({_f(a["height_in"]) for a in tds_cable}) > 1:
            add("DATA", f"O-Calc has {len(tds_cable)} TDS bolts ({', '.join(fmt(_f(a['height_in'])) for a in tds_cable)}) - Vital lists one TDS height")

        v_owner = defaultdict(list)
        for a in p.comm("pole"):
            if "RISER" in a.label:
                continue          # comm riser (e.g. CATV COMPANY RISER) is not a cable attachment
            v_owner[_vital_owner(a.label)].append(final_height(p, a))
        # AB make-ready for an attacher not listed in P/Q: AB gives its final height
        known = {a.label for a in p.atts}
        for (lb, verb, n, to, raw) in p.mr:
            if not lb.startswith("PWR") and lb not in known and to is not None:
                v_owner[_OWNER_ALIASES.get(comm_owner(lb), comm_owner(lb))].append(to)
        o_owner = defaultdict(list)
        for a in atts:
            if str(a["category"]).lower() == "comm" and str(a["type"]).lower() == "cable":
                o_owner[_OWNER_ALIASES.get(_owner(a["owner"]), _owner(a["owner"]))].append(_f(a["height_in"]))
        # a comm cable carried on an arm (e.g. AT&T on a 7 ft offset steel arm, App 07 V4 item 132) has no
        # 'bolt' attachment row - take its height from the wire table instead
        for w in wires:
            if str(w.get("role") or "").lower() == "comm" and _f(w["height_in"]):
                oo = _OWNER_ALIASES.get(_owner(w["owner"]), _owner(w["owner"]))
                if not any(_owner(a["owner"]) == _owner(w["owner"]) and str(a["category"]).lower() == "comm"
                           and str(a["type"]).lower() == "cable" for a in atts):
                    if all(abs(_f(w["height_in"]) - h) > 0.5 for h in o_owner[oo]):
                        o_owner[oo].append(_f(w["height_in"]))
        # generic vs company name for the same attacher, on one side each: O-Calc models name them
        # CATV / TELEPHONE / FIBER, the App 07 V3 Vital SPECTRUM / AT&T / EXTENET (vendor's own mapping).
        # Only a generic name in the Vital ('CATV COMPANY') is worth a naming note.
        for gen, co in (("CATV", "SPECTRUM"), ("TELEPHONE", "AT&T"), ("FIBER", "EXTENT")):
            for a_, b_ in ((gen, co), (co, gen)):
                if v_owner.get(a_) and not o_owner.get(a_) and o_owner.get(b_) and not v_owner.get(b_):
                    if a_ == gen:
                        add("DATA", f"Attacher name differs: Vital '{a_}' vs O-Calc '{b_}' - use the same attacher name")
                    o_owner[a_] = o_owner.pop(b_)
        # same height, different company name (e.g. 'CATV COMPANY' vs 'SPECTRUM') -> naming, not a height problem
        for vo in list(v_owner):
            if vo in o_owner:
                continue
            for h in list(v_owner[vo]):
                hit = next(((oo, o) for oo, hs in o_owner.items() if oo not in v_owner for o in hs if abs(o - h) <= tol), None)
                if hit:
                    add("DATA", f"Owner name differs at {fmt(h)}: Vital '{vo}' vs O-Calc '{hit[0]}' - use the same attacher name")
                    v_owner[vo].remove(h)
                    o_owner[hit[0]].remove(hit[1])
        for own in sorted(set(v_owner) | set(o_owner)):
            vs, os_ = sorted(v_owner.get(own, [])), sorted(o_owner.get(own, []))
            if not vs and not os_:
                continue
            um_v = [h for h in vs if all(abs(h - o) > tol for o in os_)]
            um_o = [o for o in os_ if all(abs(h - o) > tol for h in vs)]
            if not vs and os_:
                add("COMM HOA MISMATCH WITH LOADING", f"{own} in O-Calc at {', '.join(fmt(o) for o in os_)} but not in Vital")
            elif vs and not os_:
                add("COMM HOA MISMATCH WITH LOADING", f"{own} in Vital at {', '.join(fmt(h) for h in vs)} (final) but not in O-Calc")
            elif um_v or um_o:
                add("COMM HOA MISMATCH WITH LOADING", f"{own} final {', '.join(fmt(h) for h in vs)} vs O-Calc {', '.join(fmt(o) for o in os_)}")

        o_by_type = {
            "wire": [_f(w["height_in"]) for w in wires if _owner(w["owner"]) == "MG&E" and _f(w["height_in"])],
            "riser": [_f(a["height_in"]) for a in atts if str(a["type"]).lower() == "riser" and _owner(a["owner"]) == "MG&E"],
            "streetlight": [_f(a["height_in"]) for a in atts if str(a["type"]).lower() == "streetlight"],
            "guy": [_f(a["height_in"]) for a in atts if str(a["type"]).lower() == "guy" and _owner(a["owner"]) == "MG&E"],
        }
        # all conductor lines are compared once: lowest Vital wire vs lowest O-Calc MG&E wire
        # (App 07 Vitals list every PRIMARY/SECONDARY height, not only the LOWEST PWR line)
        vwires = [(final_height(p, a), a) for a in p.power() if a.kind != "midspan" and _power_type(a.label) == "wire"]
        if vwires:
            vh_, a = min(vwires, key=lambda x: x[0])
            cand = o_by_type["wire"]
            if not cand:
                add("PWR HOA MISMATCH WITH LOADING", f"Vital {a.label} {fmt(vh_)} - no MG&E wire modeled in O-Calc")
            elif abs(min(cand) - vh_) > tol and not any(
                    "DRIP" in b.label and abs(final_height(p, b) - min(cand)) <= tol for b in p.power() if b.kind != "midspan"):
                # (O-Calc's lowest wire at the Vital's DRIP LOOP height = the drip loop / service modeled: no mismatch)
                msg = f"Lowest PWR conductor Vital {fmt(vh_)} ({a.label}) vs O-Calc {fmt(min(cand))}"
                lw = [x for x in p.power() if x.kind not in ("midspan", "guy") and str(x.raw).strip().upper().startswith("LOWEST")]
                if lw and lw[0].inches > vh_ + tol:
                    low_lines = sorted({fmt(h) for h, x in vwires if h < lw[0].inches - tol})
                    msg += (f" - column {COLS['power']} also lists PWR line(s) {', '.join(low_lines)} below 'LOWEST {lw[0].label} = {fmt(lw[0].inches)}'"
                            + (" (which matches O-Calc)" if abs(lw[0].inches - min(cand)) <= tol else "")
                            + "; if these are midspan / other-span heights label them so, otherwise correct LOWEST PWR and O-Calc")
                add("PWR HOA MISMATCH WITH LOADING", msg)
        for a in p.power():
            t = _power_type(a.label)
            if a.kind == "midspan" or t is None or t == "wire":
                continue
            vh_ = final_height(p, a)
            cand = o_by_type[t]
            if not cand:
                add("PWR HOA MISMATCH WITH LOADING", f"Vital {a.label} {fmt(vh_)} - no MG&E {t} modeled in O-Calc")
            elif all(abs(c - vh_) > tol for c in cand):
                add("PWR HOA MISMATCH WITH LOADING", f"Vital {a.label} {fmt(vh_)} vs O-Calc {t} {', '.join(fmt(c) for c in sorted(cand))}")

        # ---- guys / anchors ----------------------------------------------------------------
        notes = str(p.v["notes"] or "").upper()
        new_tds_guys = [a for a in tds if str(a["type"]).lower() == "guy" and _yes(a["is_new"])]
        # itemised form: "TDS TO INSTALL EHS1/2 DOWN @ 21' 0" WITH 9' 0" LEAD"
        listed = []
        for m in re.finditer(r"(?:INSTALL|PLACE|ADD|NEW)\w*\s+(?:TDS\s+)?(E?HS)\s*([\d/]+)\s+(DOWN|SPAN|SIDEWALK|HEAD)(?:/HEAD)?\s*(?:GUY)?\s*@\s*([0-9'\" -]+?)(?:\s+WITH\s+([0-9'\" -]+?)\s*LEAD)?(?:\n|$|\.|,|\s*\()", notes):
            listed.append({"size": m.group(1) + m.group(2), "sub": m.group(3), "h": parse_ft_in(m.group(4).strip()),
                           "lead": (parse_ft_in(m.group(5).strip()) or 0) / 12 if m.group(5) else None, "txt": m.group(0).strip()})
        if listed:
            left = list(new_tds_guys)
            for g in listed:
                cands = [a for a in left if g["h"] is not None and abs(_f(a["height_in"], 0) - g["h"]) <= tol
                         and str(a["subtype"]).upper().startswith(g["sub"][:4])]
                # several new guys at one height: pair each Vital guy with the O-Calc guy of the nearest lead
                cands.sort(key=lambda a: abs((_f(a.get("lead_ft")) or 0) - g["lead"]) if g["lead"] is not None and _f(a.get("lead_ft")) is not None else 0)
                hit = cands[0] if cands else None
                other = [a for a in atts if str(a["type"]).lower() == "guy" and str(a["owner"]).upper() != "TDS"
                         and g["h"] is not None and abs(_f(a["height_in"], 0) - g["h"]) <= tol
                         and str(a["subtype"]).upper().startswith(g["sub"][:4])] if hit is None else []
                if other:                       # the TDS guy is modeled, but under another owner
                    a = other[0]
                    lead = _f(a.get("lead_ft"))
                    add("NEW GUY/ANCHOR NOT IN MR", f"Vital lists '{g['txt']}'; O-Calc models this guy ({a['guy_size']} {str(a['subtype']).title()} @ "
                        f"{fmt(_f(a['height_in']))}" + (f", {lead:g}' lead" if lead else "") + f") as owned by {a['owner']} - set the owner to TDS"
                        + (f" and the lead to {g['lead']:g}'" if g["lead"] is not None and lead is not None and abs(lead - g["lead"]) > 0.6 else "")
                        + (f" and the size to {g['size']}" if str(a["guy_size"]).replace(" ", "").upper() != g["size"].upper() else ""))
                    continue
                if hit is None:
                    add("NEW GUY/ANCHOR NOT IN MR", f"Vital lists '{g['txt']}' but O-Calc has no new TDS {g['sub'].title()} guy at {fmt(g['h'])}"
                        + (f" (O-Calc new TDS guys: {', '.join(str(a['guy_size']) + ' ' + str(a['subtype']).title() + ' @ ' + fmt(_f(a['height_in'])) for a in new_tds_guys)})" if new_tds_guys else ""))
                    continue
                left.remove(hit)
                if str(hit["guy_size"]).replace(" ", "").upper() != g["size"].upper():
                    add("NEW GUY/ANCHOR NOT IN MR", f"TDS guy @ {fmt(g['h'])}: Vital {g['size']} vs O-Calc {hit['guy_size']}")
                lead = _f(hit.get("lead_ft"))
                if g["lead"] is not None and lead is not None and abs(lead - g["lead"]) > 0.6:
                    add("NEW GUY/ANCHOR NOT IN MR", f"TDS guy @ {fmt(g['h'])}: Vital lead {g['lead']:.1f}' vs O-Calc lead {lead:.1f}'")
            if left:
                parts = []
                for a in left:
                    h = _f(a["height_in"], 0)
                    n_oc = sum(1 for b in new_tds_guys if abs(_f(b["height_in"], 0) - h) <= tol and b["subtype"] == a["subtype"])
                    n_v = sum(1 for g in listed if g["h"] is not None and abs(g["h"] - h) <= tol and str(a["subtype"]).upper().startswith(g["sub"][:4]))
                    lead = _f(a.get("lead_ft"))
                    desc = f"{a['guy_size']} {str(a['subtype']).title()} @ {fmt(h)}" + (f" ({lead:g}' lead)" if lead else "")
                    parts.append(desc + (f" - O-Calc has {n_oc} TDS {str(a['subtype']).lower()} guys at this height, the Vital lists {n_v}" if n_v else ""))
                add("NEW GUY/ANCHOR NOT IN MR", "O-Calc has new TDS " + "; ".join(dict.fromkeys(parts))
                    + " - add the extra guy(s) to the Vital notes, or remove them from O-Calc if not built (MG&E A9)")
        elif new_tds_guys and not re.search(r"(NEW|INSTALL|PLACE|ADD)\w*\s+(TDS\s+)?(DOWN\s+|SPAN\s+|SIDEWALK\s+)?(GUY|ANCHOR)", notes):
            add("NEW GUY/ANCHOR NOT IN MR", "O-Calc has new TDS " + ", ".join(
                f"{a['guy_size']} {str(a['subtype']).title()} @ {fmt(_f(a['height_in']))}" for a in new_tds_guys) + " - not listed in Vital notes (MG&E A9)")
        std = rules["mge_standard_guys"]
        for a in atts:
            if str(a["type"]).lower() != "guy":
                continue
            size, role = str(a["guy_size"] or "").upper().replace(" ", ""), str(a["subtype"] or "").lower()
            role_k = "down" if role in ("down", "sidewalk") else "span"
            own_mge = _owner(a["owner"]) == "MG&E"
            tag = "NEW " if _yes(a["is_new"]) else "Existing "
            if size and (size not in std or role_k not in std[size]):
                if own_mge:
                    add("MG&E GUY TYPE", f"MG&E guy {size} {role.title()} is not an MG&E standard guy")
                elif _yes(a["is_new"]) and str(a["category"]).lower() == "tds":
                    add("TDS GUY SIZE", f"New TDS guy {size} {role.title()} is not an MG&E standard guy")
            if not own_mge and _owner(a["anchor_owner"]) == "MG&E":
                add("FOREIGN GUY ON MG&E ANCHOR (MG&E F5)",
                    f"{tag}{_owner(a['owner'])} {size} guy @ {fmt(_f(a['height_in']))} is on an MG&E anchor "
                    f"(lead {_f(a['lead_ft'], 0):.1f}', {_f(a['anchor_angle_deg'], 0):.1f}°) - foreign guys not allowed on MG&E anchors")
        for k, label in (("max_guy_pct", "guy"), ("max_anchor_pct", "anchor"), ("max_strut_pct", "strut / brace")):
            v_ = _f(op.get(k))
            if v_ is not None and v_ > 100:
                add("GUY/ANCHOR OVER THRESHOLD", f"O-Calc {label} at {v_:.1f}% of capacity (>100%) - redesign guying (MG&E Analysis 7: flag structures and guying over threshold)")

        # ---- conductor tensions (aggregated per conductor) ------------------------------------
        table = rules["conductor_nesc_heavy_tension_lb"]
        agg = defaultdict(int)
        for w in wires:
            if _owner(w["owner"]) != "MG&E":
                continue
            role = str(w["role"]).lower()
            tkey = "primary" if role in ("primary", "neutral") else role
            if tkey in table:
                agg[(role, tkey, str(w["conductor"]), _f(w["tension_lb"]))] += 1
        for (role, tkey, cond, used), n in sorted(agg.items(), key=lambda x: (x[0][0], x[0][2], x[0][3] or 0)):
            key = normalize_conductor(cond)
            sp = f"{n} span{'s' if n > 1 else ''}"
            if key is None or key not in table[tkey]:
                add("CONDUCTOR TENSION (NOT IN MG&E TABLE)", f"{role.title()} {cond}: {used:,.0f} lb used ({sp}) - no {tkey} value for this conductor in MG&E table; confirm conductor with MG&E GIS")
            elif used is not None and abs(used - table[tkey][key]) > 1:
                add("CONDUCTOR TENSION (MG&E A1 / NESC TABLE)", f"{role.title()} {cond}: {used:,.0f} lb used ({sp}), MG&E table {table[tkey][key]:,} lb")
        tvals = sorted({_f(w["tension_lb"]) for w in wires if str(w["role"]).lower() == "tds" and _f(w["tension_lb"])})
        if tvals and (len(tvals) > 1 or tvals[0] != common_t):
            add("TDS TENSION (MG&E A5)", f"TDS strand tension {', '.join(f'{t:,.0f}' for t in tvals)} lb at this pole vs {common_t:,.0f} lb on the rest of the cable - tension must be the same along the cable")

        # ---- same MG&E wire, different conductor/tension on each side of a straight-through pole ----
        by_h = defaultdict(list)
        for w in wires:
            if _owner(w["owner"]) == "MG&E" and _f(w["height_in"]) and _f(w.get("lead_angle_deg")) is not None:
                by_h[_f(w["height_in"])].append(w)
        for h, ws in sorted(by_h.items()):
            if len(ws) != 2:
                continue
            a, b = ws
            gap = abs((_f(a["lead_angle_deg"]) - _f(b["lead_angle_deg"])) % 360 - 180)
            if gap <= 15 and (str(a["conductor"]) != str(b["conductor"]) or _f(a["tension_lb"]) != _f(b["tension_lb"])):
                add("MG&E CONDUCTOR CHANGES ACROSS POLE",
                    f"{str(a['role']).title()} at {fmt(h)}: {a['conductor']} {_f(a['tension_lb']):,.0f} lb one side vs "
                    f"{b['conductor']} {_f(b['tension_lb']):,.0f} lb other side on a straight-through pole - "
                    f"unbalanced tension drives loading; confirm conductor with MG&E GIS")

        # ---- pole loading ---------------------------------------------------------------------
        if pct is not None and pct > T["pole_overload_pct"]:
            add("POLE OVERLOADED (>100%)", f"O-Calc max capacity utilization {pct:.1f}% (>{T['pole_overload_pct']}%)")
        stype, raw = str(op["structure_type"] or "").lower(), str(op.get("structure_type_raw") or "")
        allowed = {"tangent": {2.0}, "light_medium_angle": {0.8, 0.9}, "inline_dead_end": {0.8, 1.0}}.get(stype)
        bc = _f(op["buckling_constant"])
        if allowed and bc is not None and bc not in allowed:
            add("BUCKLING CONSTANT (MG&E A3)", f"Buckling constant {bc} used for a '{raw}' structure; MG&E: tangent 2.0, light/medium angle 0.9, heavy angle 0.8, in-line dead end 1.0")
        if stype == "tangent" and pct is not None and 100 - T["tangent_min_reserve_pct"] < pct <= T["pole_overload_pct"]:
            add("TANGENT <25% RESERVE", f"Tangent pole at {pct:.1f}% ({100 - pct:.1f}% reserve) - actual heights of all attachments must be used in O-Calc")
        # ---- O-Calc inputs that change the capacity (manager feedback App 08) ------------------------
        fs, al, sf = _f(op.get("fiber_stress_psi")), _f(op.get("allowable_stress_psi")), _f(op.get("strength_factor"))
        fs_max, al_max = T.get("fiber_stress_max_psi", 8000), T.get("allowable_stress_max_psi", 6800)
        if fs and fs > fs_max and pct is not None:
            redo = pct * fs / fs_max
            add("O-CALC STRESS INPUT", f"G/L fiber stress {fs:,.0f} psi (Southern Pine = {fs_max:,.0f}) - at {fs_max:,.0f} psi the pole is about "
                f"{redo:.0f}% instead of {pct:.1f}%" + (" (FAILS)" if redo > T["pole_overload_pct"] else "") + " - correct the species / fiber stress and re-run")
        elif al and al > al_max and pct is not None:
            redo = pct * al / al_max
            add("O-CALC STRESS INPUT", f"Allowable stress {al:,.0f} psi > {al_max:,.0f} (8,000 x 0.85) - at {al_max:,.0f} psi the pole is about {redo:.1f}%"
                + (" (FAILS)" if redo > T["pole_overload_pct"] else " (still passes)") + " - correct and re-run")
        if op.get("check_overturn") == "Y" or (_f(op.get("gl_moment_ftlb")) and _f(op.get("overturn_ftlb"))
                                                and _f(op["gl_moment_ftlb"]) > _f(op["overturn_ftlb"])):
            add("CHECK OVERTURN", f"O-Calc 'Check Overturn': groundline moment {_f(op.get('gl_moment_ftlb'), 0):,.0f} ft-lb > overturn capacity "
                f"{_f(op.get('overturn_ftlb'), 0):,.0f} ft-lb - pole fails on embedment; guy the load / verify setting depth and re-run")
        vp, bf = _f(op.get("vertical_pct")), _f(op.get("buckling_fos"))
        if (vp is not None and vp > T["pole_overload_pct"]) or (bf is not None and bf < 1):
            add("VERTICAL / BUCKLING FAILS", f"O-Calc vertical utilization {vp}%" + (f", buckling factor of safety {bf} (< 1.0)" if bf is not None and bf < 1 else "")
                + " - guy down-loads exceed the pole's column capacity; re-lead / lengthen guys or upgrade the pole class")
        soil = op.get("anchor_soil")
        if soil and int(soil) != T.get("anchor_soil_class", 4):
            add("ANCHOR SOIL CLASS", f"Anchor modeled in soil class {soil} - MG&E requires soil class {T.get('anchor_soil_class', 4)}")
        for a_, pred, d, q, sp in sorted(span_off.get(pid, []), key=lambda x: -abs(x[2])):
            add("SPAN ANGLE vs COORDINATES", f"Span {sp:.0f}' to {q}: O-Calc angle {a_:.1f}° vs {pred:.1f}° from coordinates ({d:+.1f}°)"
                + (f" - adds about {span_mom[pid]:,.0f} ft-lb of tension moment (unfactored)" if span_mom.get(pid, 0) > 1000 else ""))
        # MG&E secondary rack: 40" is measured from the bottom spool (rack height is the rack centre)
        if op.get("lashed_mismatch"):
            add("COMM HOA MISMATCH WITH LOADING", op["lashed_mismatch"])
        tds_top = _f(tds_cable[0]["height_in"]) if tds_cable else None
        if tds_top:
            for a in atts:
                if "rack" in str(a.get("description") or "").lower() and _owner(a["owner"]) == "MG&E" and _f(a["height_in"]):
                    m = re.search(r"(\d)\s*Spool", str(a["description"]))
                    n = int(m.group(1)) if m else 3
                    bottom = _f(a["height_in"]) - (n - 1) / 2 * T.get("rack_spool_spacing_in", 12)
                    gap = bottom - tds_top
                    if 0 < gap < T["pwr_comm_at_pole_in"] - 0.5:
                        wired = any(_owner(w["owner"]) == "MG&E" and _f(w["height_in"]) is not None and abs(_f(w["height_in"]) - bottom) <= 2 for w in wires)
                        add("RACK BOTTOM SPOOL < 40\" (MG&E 4c)", f"TDS {fmt(tds_top)} is {gap:.0f}\" below the bottom spool ({fmt(bottom)}) of the MG&E "
                            f"{n}-spool rack at {fmt(_f(a['height_in']))} - " + ("O-Calc has a wire on it: fails 40\"" if wired else
                            "O-Calc shows no wire on it: verify from the field photo (if a wire is on the bottom spool, TDS fails 40\")"))
                        break
        depth, ph = _f(op["setting_depth_ft"]), _f(op["pole_height_ft"])
        if depth and ph:
            exp = ph * 0.10 + 2
            if depth - exp > T["setting_depth_deeper_ft"] or exp - depth > T["setting_depth_shallower_ft"]:
                word = "deeper" if depth > exp else "shallower"
                add("VERIFY SETTING DEPTH / AGL HEIGHT",
                    f"Setting depth {depth:.2f}' ({int(ph)}' pole) is {abs(depth - exp):.1f}' {word} than the typical {exp:.1f}' (10% + 2') - verify field-measured pole height above ground")

        # ---- clearances in the loaded model -----------------------------------------------------
        for t in tds_cable[:1]:
            th = _f(t["height_in"])
            items = [(f"MG&E {a['type']} {a['description'] or ''}".strip(), _f(a["height_in"]), str(a["type"]).lower())
                     for a in atts if str(a["category"]).lower() == "power" and _f(a["height_in"]) and str(a["type"]).lower() != "cable"]
            items += [(f"{w['role']} {w['conductor']}", _f(w["height_in"]), "wire") for w in wires if _owner(w["owner"]) == "MG&E" and _f(w["height_in"])]
            seen_ = set()
            for name, h, typ in sorted(items, key=lambda x: x[1]):
                gap = abs(h - th) if typ == "riser" else h - th
                if 0 <= gap < T["pwr_comm_at_pole_in"] - 0.5 and (name, h) not in seen_:
                    seen_.add((name, h))
                    add("CLEARANCE IN LOADING (MG&E 4b/4c)",
                        f"O-Calc: TDS {fmt(th)} is {int(round(gap))}\" from {name} {fmt(h)} (MG&E min {T['pwr_comm_at_pole_in']}\")")
        for t in tds_cable:
            th = _f(t["height_in"])
            for a in atts:
                if str(a["category"]).lower() == "comm" and str(a["type"]).lower() == "cable":
                    gap = abs(_f(a["height_in"]) - th)
                    if gap < T["comm_comm_in"] - 0.5:
                        add("CLEARANCE IN LOADING (MG&E 4b/4c)",
                            f"O-Calc: TDS {fmt(th)} is {int(round(gap))}\" from {a['owner']} {fmt(_f(a['height_in']))} (min {T['comm_comm_in']}\" comm-to-comm)")
        # bolts
        bolt_hits = {}
        for t in [a for a in tds_cable if _f(a["bolt_angle_deg"]) is not None]:
            ta = _f(t["bolt_angle_deg"])
            for a in atts:
                if a is t or str(a["type"]).lower() != "cable" or _f(a["bolt_angle_deg"]) is None:
                    continue
                d = abs(ta - _f(a["bolt_angle_deg"])) % 360
                d = min(d, 360 - d)
                need = T["bolt_parallel_in"] if (d <= 45 or d >= 135) else T["bolt_perpendicular_in"]
                gap = abs(_f(t["height_in"]) - _f(a["height_in"]))
                if gap < need - 0.5:
                    key = (_owner(a["owner"]), round(min(_f(t["height_in"]), _f(a["height_in"]))))
                    bolt_hits.setdefault(key, f"TDS bolt {fmt(_f(t['height_in']))} is {int(round(gap))}\" from {_owner(a['owner'])} "
                                              f"{'parallel' if need == 8 else 'perpendicular'} bolt {fmt(_f(a['height_in']))} (MG&E min {need}\")"
                                              + (" - two TDS bolts at one height (junction): offset them" if _owner(a["owner"]) == "TDS" else ""))
        for txt in bolt_hits.values():
            add("BOLT HOLE SPACING (MG&E 8\"/4\")", txt)
        comm_b = [a for a in atts if str(a["category"]).lower() == "comm" and str(a["type"]).lower() == "cable" and _f(a["bolt_angle_deg"]) is not None]
        def _d(x, y):
            d = abs(x - y) % 360
            return min(d, 360 - d)
        for t in [a for a in tds_cable if _f(a["bolt_angle_deg"]) is not None]:
            ta = _f(t["bolt_angle_deg"])
            if comm_b and all(_d(ta, _f(a["bolt_angle_deg"])) > T["same_side_max_angle_deg"] for a in comm_b):
                angs = ", ".join(sorted({f"{_f(a['bolt_angle_deg']):.0f}°" for a in comm_b}))
                add("COMMS NOT SAME SIDE (MG&E A9)",
                    f"TDS bolt at {ta:.0f}° but existing comms at {angs} - comms must be on the same side of the pole")
    extra = sorted(str(pid) for pid in opoles if pid not in matched)
    seen, out = set(), []
    for f in F:
        k = (f.item, f.category, f.text)
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out, missing, extra
