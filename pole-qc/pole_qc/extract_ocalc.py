"""O-Calc Pro *Analysis Report* (PDF) -> normalized O-Calc workbook (poles / attachments / wires).

Uses `pdftotext -layout`. Written against O-Calc Pro 8.00 Analysis Reports (MGE-APP-02).
Heights in the report are decimal feet; the workbook stores inches.
"""
import re
import subprocess
from collections import OrderedDict

import openpyxl

from .ocalc import SHEETS

EXTRA = {
    "poles": ["structure_type_raw", "grade", "status", "species_raw", "max_guy_pct", "max_anchor_pct", "max_strut_pct", "report_pages", "latitude", "longitude",
              "fiber_stress_psi", "allowable_stress_psi", "strength_factor", "groundline_pct", "vertical_pct",
              "gl_moment_ftlb", "gl_allowable_ftlb", "overturn_ftlb", "check_overturn", "buckling_fos", "anchor_soil", "lashed_mismatch"],
    "attachments": ["guy_capacity_pct"],
    "wires": ["lead_angle_deg", "span_ft"],
}
_RESET = ("Groundline Load Summary", "Load Summary by Owner", "Pole Buckling",
          "Guy System Component Summary", "Detailed Load Components")


def _num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


def _split(line):
    return re.split(r"\s{2,}", line.strip())


def _blocks(text):
    """Group report pages by pole id (a pole's pages are consecutive)."""
    poles = OrderedDict()
    cur = None
    for line in text.split("\n"):
        m = re.match(r"\s*Pole ID:\s*(\S+?)\.pplx", line)
        if m:
            cur = m.group(1)
            poles.setdefault(cur, [])
        if cur:
            poles[cur].append(line)
    return poles


def _structure(raw):
    r = raw.lower()
    if "tangent" in r:
        return "tangent"
    if "deadend" in r or "dead end" in r:
        return "inline_dead_end"
    if "angle" in r:
        return "light_medium_angle"
    return ""      # Junction etc.: no single MG&E constant -> not auto-checked


def pdftotext_exe():
    """pdftotext from $PDFTOTEXT, the kit's bin/ folder, or the PATH (poppler or Xpdf both work)."""
    import os, shutil
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    exe = "pdftotext.exe" if os.name == "nt" else "pdftotext"     # bin/ ships the Windows build
    for c in (os.environ.get("PDFTOTEXT"), os.path.join(here, "bin", exe), shutil.which("pdftotext")):
        if c and os.path.isfile(c):
            return c
    raise SystemExit("pdftotext not found - install poppler / Xpdf tools, put pdftotext(.exe) in the bin folder, "
                     "or set the PDFTOTEXT environment variable to its full path")


def pdf_text(pdf_path):
    """Text of an O-Calc PDF report in layout mode (UTF-8, form feeds kept between pages).
    A .txt path is taken as text already made by `pdftotext -layout`."""
    if pdf_path.lower().endswith(".txt"):
        return open(pdf_path, encoding="utf-8", errors="replace").read()
    out = subprocess.run([pdftotext_exe(), "-layout", "-enc", "UTF-8", pdf_path, "-"], capture_output=True, check=True).stdout
    return out.decode("utf-8", errors="replace")


def parse_report(pdf_path):
    text = pdf_text(pdf_path)
    out = {k: [] for k in SHEETS}
    for pid, lines in _blocks(text).items():
        p = dict(pole_id=pid)
        sec, guys, anchors, in_gscs, buck_next = None, [], [], False, False
        cap_next = False
        strand_owner = ""
        for line in lines:
            s = line.strip()
            f = _split(line)
            m = re.search(r"Pole Length / Class:\s+(\d+)\s*/\s*(\S+)", line)
            if m:
                p["pole_height_ft"], p["pole_class"] = int(m.group(1)), m.group(2)
            for key, rx in (("structure_type_raw", r"Structure Type:\s+(.+?)\s*$"), ("status", r"Status:\s+(.+?)\s*$"),
                            ("species_raw", r"Species:\s+(.+?)\s+NESC Rule"), ("grade", r"Construction Grade:\s+(\S+)"),
                            ("setting_depth_ft", r"Setting Depth \(ft\):\s+([\d.]+)"),
                            ("latitude", r"Latitude:\s+(-?[\d.]+)"), ("longitude", r"Longitude:\s+(-?[\d.]+)"),
                            ("fiber_stress_psi", r"G/L Fiber Stress \(psi\):\s+([\d,]+)"),
                            ("allowable_stress_psi", r"Allowable Stress \(psi\):\s+([\d,]+)"),
                            ("strength_factor", r"Pole Strength Factor:\s+([\d.]+)")):
                m = re.search(rx, line)
                if m and key not in p:
                    p[key] = m.group(1)
            if s.startswith("Pole Capacity Utilization"):
                cap_next = "cap"
            elif s.startswith("Pole Moments"):
                cap_next = "mom"
            if cap_next == "cap" and len(f) >= 2 and f[0] in ("Maximum", "Groundline", "Vertical"):
                key = {"Maximum": "loading_pct", "Groundline": "groundline_pct", "Vertical": "vertical_pct"}[f[0]]
                p.setdefault(key, _num(f[1]))
                if f[0] == "Vertical":
                    cap_next = False
            if cap_next == "mom" and len(f) >= 2 and f[0] in ("Groundline", "GL Allowable", "Overturn"):
                key = {"Groundline": "gl_moment_ftlb", "GL Allowable": "gl_allowable_ftlb", "Overturn": "overturn_ftlb"}[f[0]]
                p.setdefault(key, _num(f[1]))
            if "Check Overturn" in s:
                p["check_overturn"] = "Y"
            m = re.search(r"Soil Class (\d)", s)
            if m:
                # keep the class furthest from MG&E's class 4 (one class-5 anchor among class-4 ones must still show)
                _c, _o = int(m.group(1)), p.get("anchor_soil")
                if _o is None or abs(_c - 4) > abs(int(_o) - 4):
                    p["anchor_soil"] = _c
            if any(s.startswith(r) for r in _RESET):
                sec = None
                in_gscs = s.startswith("Guy System Component Summary")
                buck_next = s.startswith("Pole Buckling")
                continue
            if buck_next and f and _num(f[0]) is not None and len(f) > 8:
                p["buckling_constant"], buck_next = _num(f[0]), False
                p["buckling_fos"] = _num(f[-1])
                continue
            if in_gscs and s.startswith("?"):
                desc = s.lstrip("? ").split("  ")[0]
                mx = _num(f[-2]) if len(f) >= 3 else None
                if desc.startswith(("Single", "Expanding", "Double", "Triple", "Twin", "Rock", "Plate", "Screw")) or "Anchor" in desc or "Helix" in desc:
                    p["max_anchor_pct"] = max(p.get("max_anchor_pct") or 0, mx or 0)
                elif "Strut" in desc or "Brace" in desc:
                    p["max_strut_pct"] = max(p.get("max_strut_pct") or 0, mx or 0)
                else:
                    p["max_guy_pct"] = max(p.get("max_guy_pct") or 0, mx or 0)
                continue
            if len(f) > 2 and f[1] == "Owner":
                sec = f[0]
                continue
            if len(f) > 2 and f[0] == "Guy Wire and Brace":
                sec = "guy2"
                continue
            if not sec or f[0].startswith("Totals") or len(f) < 5:
                continue
            if sec in ("Power", "Comm"):
                typ, cond, owner, h = f[0], f[1], f[2], _num(f[3])
                if h is None:
                    continue
                tension = _num(f[11]) if len(f) > 14 else None
                lead = _num(f[9]) if len(f) > 14 else None
                span = _num(f[10]) if len(f) > 14 else None
                role = typ.lower()
                if sec == "Comm":
                    role = "tds" if owner.upper() == "TDS" else "comm"
                if sec == "Comm":
                    if tension is not None:
                        strand_owner = owner
                    elif strand_owner and owner.upper() != strand_owner.upper():
                        p["lashed_mismatch"] = (f"O-Calc has a {typ} {cond} owned by {owner} at {round(h * 12) // 12}' {round(h * 12) % 12}\" lashed on the "
                                                f"{strand_owner} strand - not in the Vital; correct the owner (TDS?) or add it to the Vital")
                if tension is not None or sec == "Power":
                    out["wires"].append(dict(pole_id=pid, owner=owner, role=role, conductor=cond, tension_lb=tension,
                                             spans=1, height_in=round(h * 12, 1), lead_angle_deg=lead, span_ft=span))
            elif sec == "Insulator" and f[0] == "Bolt":
                owner, h, ang = f[2], _num(f[3]), _num(f[5])
                cat = "tds" if owner.upper() == "TDS" else ("power" if owner.upper() == "MG&E" else "comm")
                out["attachments"].append(dict(pole_id=pid, owner=owner, category=cat, type="cable", description="bolt",
                                               height_in=round(h * 12, 1), bolt_angle_deg=ang, is_new="Y" if cat == "tds" else "N"))
            elif sec in ("Riser", "PowerEquipment", "Streetlight", "GenericEquipment", "Crossarm"):
                owner, h = f[2], _num(f[3])
                if h is None:
                    continue
                cat = "power" if owner.upper() == "MG&E" else ("tds" if owner.upper() == "TDS" else "comm")
                out["attachments"].append(dict(pole_id=pid, owner=owner, category=cat, type=sec.lower(),
                                               description=f"{f[0]} {f[1]}".strip(), height_in=round(h * 12, 1),
                                               bolt_angle_deg=_num(f[5]), is_new="Y" if cat == "tds" else "N"))
            elif sec == "Guy Wire and Brace":
                size, sub, owner, h = f[0].replace(" ", ""), f[1].lower().replace("span/head", "span"), f[2], _num(f[3])
                if len(f) < 9:
                    continue
                lead, ang = _num(f[5]), _num(f[8])
                if h is None:
                    continue
                guys.append(dict(pole_id=pid, owner=owner, category="tds" if owner.upper() == "TDS" else
                                 ("power" if owner.upper() == "MG&E" else "comm"), type="guy", subtype=sub,
                                 description=f"{f[0]} {f[1]}", height_in=round(h * 12, 1), is_new="Y" if owner.upper() == "TDS" else "N",
                                 guy_size=size, lead_ft=lead, anchor_angle_deg=ang))
            elif sec == "Anchor/Rod Load Summary":
                anchors.append(dict(owner=f[1], lead=_num(f[3]), ang=_num(f[4]), pct=_num(f[-1])))
        for g in guys:
            if g["subtype"] == "span":
                g["anchor_owner"] = ""
            else:
                m = [a for a in anchors if a["lead"] is not None and g["lead_ft"] is not None
                     and abs(a["lead"] - g["lead_ft"]) < 0.06 and abs((a["ang"] or 0) - (g["anchor_angle_deg"] or 0)) < 0.6]
                g["anchor_owner"] = m[0]["owner"] if m else ""
            out["attachments"].append(g)
        for k in ("fiber_stress_psi", "allowable_stress_psi"):
            if p.get(k) is not None:
                p[k] = _num(p[k])
        p["structure_type"] = _structure(p.get("structure_type_raw", ""))
        p["species"] = p.get("species_raw")
        out["poles"].append(p)
    return out


def write_workbook(data, path):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, cols in SHEETS.items():
        cols = cols + EXTRA.get(name, [])
        ws = wb.create_sheet(name)
        ws.append(cols)
        for r in data[name]:
            ws.append([r.get(c) for c in cols])
    wb.save(path)


if __name__ == "__main__":
    import sys
    d = parse_report(sys.argv[1])
    write_workbook(d, sys.argv[2])
    print({k: len(v) for k, v in d.items()})
