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
from .vital import final_height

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


def run_ocalc_checks(vital_poles, ocalc_path, rules):
    T = rules["thresholds"]
    opoles, oatts, owires = load_ocalc(ocalc_path)
    byitem = {pid.split("_")[-1]: pid for pid in opoles}
    F, missing = [], []

    for p in vital_poles:
        pid = byitem.get(p.item)

        def add(cat, text):
            F.append(Finding(p.row, p.item, p.pole, cat, text, "ocalc"))

        if pid is None:
            missing.append(p.item)
            continue
        op, atts, wires = opoles[pid], oatts.get(pid, []), owires.get(pid, [])
        tds = [a for a in atts if str(a["category"]).lower() == "tds"]
        tds_cable = [a for a in tds if str(a["type"]).lower() == "cable"]

        # ---- pole size -------------------------------------------------------------------
        vh, vc = int(round((parse_ft_in(p.v["height"]) or 0) / 12)), str(p.v["cls"]).strip()
        oh, oc = _f(op["pole_height_ft"]), str(int(_f(op["pole_class"], 0)))
        if oh is not None and (vh != int(oh) or vc != oc):
            add("POLE SIZE MISMATCH", f"Pole size Vital {vh}'/{vc} vs O-Calc {int(oh)}/{oc}")

        # ---- TDS / COMM / PWR heights of attachment ---------------------------------------
        if not tds_cable:
            add("TDS NOT IN LOADING", f"TDS cable not modeled in O-Calc {pid}")
        elif p.tds is not None and all(abs(_f(a["height_in"]) - p.tds) > T["hoa_tolerance_in"] for a in tds_cable):
            add("TDS HOA MISMATCH WITH LOADING", f"TDS height Vital {fmt(p.tds)} vs O-Calc {fmt(_f(tds_cable[0]['height_in']))}")

        v_owner = defaultdict(list)
        for a in p.comm("pole"):
            v_owner[_owner(a.label.rsplit(" ", 1)[0] if a.label.endswith(("CATV", "TELCO")) else a.label.replace(" FIBER OPTIC", ""))].append(final_height(p, a))
        o_owner = defaultdict(list)
        for a in atts:
            if str(a["category"]).lower() == "comm" and str(a["type"]).lower() == "cable":
                o_owner[_owner(a["owner"])].append(_f(a["height_in"]))
        for own in sorted(set(v_owner) | set(o_owner)):
            vs, os_ = sorted(v_owner.get(own, [])), sorted(o_owner.get(own, []))
            um_v = [h for h in vs if all(abs(h - o) > T["hoa_tolerance_in"] for o in os_)]
            um_o = [o for o in os_ if all(abs(h - o) > T["hoa_tolerance_in"] for h in vs)]
            if not vs and os_:
                add("COMM HOA MISMATCH WITH LOADING", f"{own} in O-Calc at {', '.join(fmt(o) for o in os_)} but not in Vital")
            elif vs and not os_:
                add("COMM HOA MISMATCH WITH LOADING", f"{own} in Vital at {', '.join(fmt(h) for h in vs)} but not in O-Calc")
            elif um_v or um_o:
                add("COMM HOA MISMATCH WITH LOADING",
                    f"{own} final {', '.join(fmt(h) for h in vs)} vs O-Calc {', '.join(fmt(o) for o in os_)}")
        pw_v = [final_height(p, a) for a in p.power() if a.kind != "midspan"]
        pw_o = [_f(a["height_in"]) for a in atts if str(a["category"]).lower() == "power" and _f(a["height_in"])] + \
               [_f(w["height_in"]) for w in wires if str(w["owner"]).upper().replace(" ", "") == "MG&E" and _f(w["height_in"])]
        if pw_v and pw_o and abs(min(pw_v) - min(pw_o)) > T["hoa_tolerance_in"]:
            add("PWR HOA MISMATCH WITH LOADING", f"Lowest PWR conductor Vital {fmt(min(pw_v))} vs O-Calc {fmt(min(pw_o))}")

        # ---- guys / anchors ----------------------------------------------------------------
        notes = str(p.v["notes"] or "").upper()
        new_tds_guys = [a for a in tds if str(a["type"]).lower() == "guy" and _yes(a["is_new"])]
        if new_tds_guys and "GUY" not in notes and "ANCHOR" not in notes:
            add("NEW GUY/ANCHOR NOT IN MR", "O-Calc has new TDS " + ", ".join(
                f"{a['guy_size']} {str(a['subtype']).title()} @ {fmt(_f(a['height_in']))}" for a in new_tds_guys) + " - not listed in Vital notes")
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

        # ---- conductor tensions -------------------------------------------------------------
        table = rules["conductor_nesc_heavy_tension_lb"]
        for w in wires:
            if _owner(w["owner"]) != "MG&E":
                continue
            role = str(w["role"]).lower()
            tkey = "primary" if role in ("primary", "neutral") else role
            if tkey not in table:
                continue
            key, used = normalize_conductor(w["conductor"]), _f(w["tension_lb"])
            if key is None or key not in table[tkey]:
                add("CONDUCTOR TENSION (NOT IN MG&E TABLE)", f"{role.title()} {w['conductor']}: {used:.0f} lb used - conductor not in MG&E table")
            elif used is not None and abs(used - table[tkey][key]) > 1:
                add("CONDUCTOR TENSION (MG&E A1 / NESC TABLE)",
                    f"{role.title()} {w['conductor']}: {used:,.0f} lb used ({w['spans']} spans), MG&E table {table[tkey][key]:,} lb")

        # ---- pole loading ---------------------------------------------------------------------
        pct = _f(op["loading_pct"])
        if pct is not None and pct > T["pole_overload_pct"]:
            add("POLE OVERLOADED (>100%)", f"O-Calc loading {pct:.1f}% exceeds {T['pole_overload_pct']}%")
        stype = str(op["structure_type"] or "").lower()
        want = {"tangent": "tangent", "inline_dead_end": "inline_dead_end",
                "light_medium_angle": "light_medium_angle", "heavy_angle": "heavy_angle"}.get(stype)
        bc, bcw = _f(op["buckling_constant"]), rules["buckling_constant"].get(want)
        if want and bc is not None and abs(bc - bcw) > 1e-6:
            add("BUCKLING CONSTANT (MG&E A3)", f"Buckling constant {bc} used for a {stype.replace('_', ' ')} structure; MG&E recommends {bcw}")
        if stype == "tangent" and pct is not None and 100 - pct < T["tangent_min_reserve_pct"]:
            add("TANGENT <25% RESERVE", f"Tangent pole at {pct:.1f}% loading ({100 - pct:.1f}% reserve) - actual heights of all attachments required in O-Calc")
        depth, ph = _f(op["setting_depth_ft"]), _f(op["pole_height_ft"])
        if depth and ph:
            exp = ph * 0.10 + 2
            if depth - exp > T["setting_depth_deeper_ft"] or exp - depth > T["setting_depth_shallower_ft"]:
                word = "deeper" if depth > exp else "shallower"
                add("VERIFY SETTING DEPTH / AGL HEIGHT",
                    f"Setting depth {depth:.2f}' ({int(ph)}' pole) is {abs(depth - exp):.1f}' {word} than the typical {exp:.1f}' (10% + 2') - verify field-measured pole height above ground")

        # ---- clearances in the loaded model -----------------------------------------------------
        if tds_cable:
            th = _f(tds_cable[0]["height_in"])
            others = [(f"{a['owner']} {a['description'] or a['type']}", _f(a["height_in"])) for a in atts
                      if str(a["category"]).lower() == "power" and _f(a["height_in"])]
            others += [(f"{w['role']} {w['conductor']}", _f(w["height_in"])) for w in wires
                       if _owner(w["owner"]) == "MG&E" and _f(w["height_in"])]
            for name, h in others:
                if 0 < h - th < T["pwr_comm_at_pole_in"]:
                    add("CLEARANCE IN LOADING (MG&E 4b/4c)",
                        f"O-Calc: TDS {fmt(th)} is {int(round(h - th))}\" below {name} {fmt(h)} (MG&E min {T['pwr_comm_at_pole_in']}\")")
            # bolts
            tds_bolt = [a for a in tds_cable if _f(a["bolt_angle_deg"]) is not None]
            for t in tds_bolt:
                ta = _f(t["bolt_angle_deg"])
                for a in atts:
                    if str(a["category"]).lower() not in ("comm", "power") or str(a["type"]).lower() != "cable" or _f(a["bolt_angle_deg"]) is None:
                        continue
                    d = abs(ta - _f(a["bolt_angle_deg"])) % 360
                    d = min(d, 360 - d)
                    need = T["bolt_parallel_in"] if (d <= 45 or d >= 135) else T["bolt_perpendicular_in"]
                    gap = abs(_f(t["height_in"]) - _f(a["height_in"]))
                    if gap < need:
                        add("BOLT HOLE SPACING (MG&E 8\"/4\")",
                            f"TDS bolt {fmt(_f(t['height_in']))} is {int(round(gap))}\" from {_owner(a['owner'])} {'parallel' if need == 8 else 'perpendicular'} bolt {fmt(_f(a['height_in']))} (MG&E min {need}\")")
                    if str(a["category"]).lower() == "comm" and d > T["same_side_max_angle_deg"]:
                        add("COMMS NOT SAME SIDE (MG&E A9)",
                            f"TDS bolt at {ta:.0f}° but existing comms at {_f(a['bolt_angle_deg']):.0f}° - comms must be on the same side of the pole")
                        break
    # one finding per unique (item, category, text)
    seen, out = set(), []
    for f in F:
        k = (f.item, f.category, f.text)
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out, missing
