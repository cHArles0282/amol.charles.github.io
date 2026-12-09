"""Load the client Vital pole data sheet and run the checks that need no O-Calc data."""
import re
from dataclasses import dataclass, field

import openpyxl

from .findings import Finding
from .units import parse_ft_in, fmt

# Column letters on the Pole Request Data Sheet template (same in every MG&E submittal so far)
COLS = dict(item="A", pole="B", app="C", height="D", cls="E", latlon="F", address="G", atype="H",
            tds_h="I", grade="K", overlash="L", power="N", att="O", other="P", repeat="V",
            owner="W", mr_flag="X", pre_flag="Y", other_flag="Z", notes="AA", remarks="AB",
            findings="AC")

_LINE = re.compile(r"""^\s*(?:LOWEST\s+)?(?P<label>[A-Z0-9&/ \.\-]+?)\s*=\s*(?P<h>\d+\s*'[\s\-]*\d*\s*"?)\s*$""")
_MR = re.compile(r"""(?P<label>[A-Z0-9&/ \-]+?)\s+(?P<verb>LOWER|RAISE|EXTEND)\s+(?P<n>\d+)"\s+TO\s+(?P<h>\d+\s*'[\s\-]*\d*\s*"?)""")


@dataclass
class Att:
    label: str      # e.g. "SPECTRUM CATV", "PWR SECONDARY"
    kind: str       # pole | midspan | guy
    inches: float
    raw: str
    power: bool = False


@dataclass
class Pole:
    row: int
    v: dict
    atts: list = field(default_factory=list)
    mr: list = field(default_factory=list)       # (label, verb, n_in, to_in, raw)
    stray_mr: list = field(default_factory=list)

    @property
    def item(self): return str(self.v["item"] or "")
    @property
    def pole(self): return str(self.v["pole"] or "")
    @property
    def tds(self): return parse_ft_in(self.v["tds_h"])

    def power(self, kind=None):
        return [a for a in self.atts if a.power and (kind is None or a.kind == kind)]

    def comm(self, kind=None):
        return [a for a in self.atts if not a.power and (kind is None or a.kind == kind)]


def _kind(label):
    if label.endswith("MIDSPAN"):
        return "midspan"
    if label.endswith("DOWN GUY"):
        return "guy"
    return "pole"


def _parse_lines(cell, power):
    out = []
    for ln in str(cell or "").split("\n"):
        m = _LINE.match(ln.strip())
        if not m:
            continue
        label = m.group("label").strip()
        if power and not label.startswith("PWR"):
            label = "PWR " + label
        out.append(Att(label, _kind(label), parse_ft_in(m.group("h")), ln.strip(), power))
    return out


def load_vital(path, sheet="Sheet1"):
    ws = openpyxl.load_workbook(path)[sheet]
    first = next(r for r in range(1, 12) if str(ws[f"B{r}"].value or "").strip().lower().startswith("pole #"))
    poles = []
    for r in range(first + 1, ws.max_row + 1):
        v = {k: ws[f"{c}{r}"].value for k, c in COLS.items()}
        if v["item"] is None and v["pole"] is None:
            continue
        p = Pole(r, v)
        p.atts = _parse_lines(v["power"], True) + _parse_lines(v["att"], False) + _parse_lines(v["other"], False)
        notes = str(v["notes"] or "")
        for ln in notes.split("\n"):
            body = ln.strip()
            in_mr = body.upper().startswith("MAKE READY:")
            for m in _MR.finditer(body.upper().replace("MAKE READY:", "")):
                rec = (m.group("label").strip(), m.group("verb"), int(m.group("n")),
                       parse_ft_in(m.group("h")), m.group(0).strip())
                (p.mr if in_mr else p.stray_mr).append(rec)
        poles.append(p)
    return poles


# ---------------------------------------------------------------- helpers
def _existing(p, label):
    return [a for a in p.atts if a.label == label]


def final_heights(p, a):
    """Heights this item ends up at after make-ready (one entry unless the sheet lists several
    make-ready lines for the same label, e.g. two street lights)."""
    tos = [to for (lb, verb, n, to, raw) in p.mr if lb == a.label]
    return tos or [a.inches]


def final_height(p, a):
    """Conservative single value: lowest power / the first comm target."""
    hs = final_heights(p, a)
    return min(hs) if a.power else hs[0]


def _pre_existing_violations(p, T):
    """Violations of the EXISTING plant (before TDS and before make-ready)."""
    out = []
    comm_pole = [a for a in p.comm("pole")]
    if comm_pole:
        top = max(comm_pole, key=lambda a: a.inches)
        for pw in p.power():
            if pw.kind in ("midspan",):
                continue
            gap = pw.inches - top.inches
            if gap < T["pwr_comm_at_pole_in"]:
                out.append((f"{pw.label.replace('PWR ', 'PWR ')}-COMM", int(round(gap))))
    srt = sorted(comm_pole, key=lambda a: -a.inches)
    for hi, lo in zip(srt, srt[1:]):
        if hi.label.split(" ")[0] == lo.label.split(" ")[0]:
            continue   # same company on both bolts is not an attacher-to-attacher violation
        if hi.inches - lo.inches < T["comm_comm_in"]:
            out.append((f"{hi.label.split(' ')[0]}/{lo.label.split(' ')[0]}", int(round(hi.inches - lo.inches))))
    mid_pw = [a for a in p.power("midspan")]
    mid_cm = p.comm("midspan")
    if mid_pw and mid_cm:
        top = max(mid_cm, key=lambda a: a.inches)
        gap = mid_pw[0].inches - top.inches
        if gap < T["midspan_pwr_comm_in"]:
            out.append(("PWR-COMM MIDSPAN", int(round(gap))))
    for a in mid_cm:
        if a.inches < T["comm_midspan_min_in"]:
            out.append((f"{a.label.replace(' MIDSPAN', '')} MIDSPAN", fmt(a.inches)))
    return out


# ---------------------------------------------------------------- checks
def run_vital_checks(poles, rules):
    T = rules["thresholds"]
    F = []

    def add(p, cat, text):
        F.append(Finding(p.row, p.item, p.pole, cat, text))

    seen_item, seen_pole = {}, {}
    apps = {str(p.v["app"]).strip() for p in poles if p.v["app"]}
    for p in poles:
        v = p.v
        # ---- DATA -----------------------------------------------------------------------
        if not re.match(rules["pole_tag_regex"], p.pole):
            add(p, "DATA", f"Pole # '{p.pole}' format looks wrong (check tag)")
        if str(v["owner"] or "").strip() != rules["owner_name"]:
            add(p, "DATA", f"Pole owner '{v['owner']}' should read {rules['owner_name']}")
        if v["repeat"] is not None and str(v["repeat"]).strip() != p.item.strip():
            add(p, "DATA", f"Repeat item # '{v['repeat']}' does not match item # '{p.item}'")
        if p.item in seen_item:
            add(p, "DATA", f"Item # {p.item} duplicated (also row {seen_item[p.item]})")
        if p.pole in seen_pole and p.pole.upper() != "NT":
            add(p, "DATA", f"Pole # {p.pole} duplicated (also row {seen_pole[p.pole]})")
        seen_item[p.item] = p.row
        seen_pole[p.pole] = p.row
        if len(apps) > 1 and str(v["app"]).strip() != sorted(apps)[0]:
            add(p, "DATA", f"Application # '{v['app']}' differs from rest of sheet {sorted(apps)}")
        ph = parse_ft_in(v["height"])
        if ph is None or ph / 12 not in rules["valid_pole_heights_ft"]:
            add(p, "DATA", f"Pole height '{v['height']}' is not a standard height (value belongs in column D)")
        try:
            if int(str(v["cls"]).strip()) not in rules["valid_pole_classes"]:
                raise ValueError
        except ValueError:
            add(p, "DATA", f"Pole class '{v['cls']}' is not a valid class")
        if p.tds is None:
            add(p, "DATA", f"TDS proposed attachment height (col I) '{v['tds_h']}' missing or unreadable")
        for col in ("power", "att", "other", "tds_h", "notes"):
            if re.search(r"\d+'-\d", str(v[col] or "")):
                add(p, "DATA", f"Height format uses '-' in column {COLS[col]} (use 16' 2\")")
                break
        if not re.match(r"^-?\d+\.\d+[,\s]+-?\d+\.\d+$", str(v["latlon"] or "").strip()):
            add(p, "DATA", f"Lat/Long '{v['latlon']}' unreadable")
        for k in ("atype", "grade", "overlash"):
            if v[k] is None:
                add(p, "DATA", f"Required field {COLS[k]} is blank")

        # ---- TDS note vs column I -------------------------------------------------------
        m = re.search(r"TO ATTACH AT (\d+\s*'[\s\-]*\d*\s*\"?)", str(v["notes"] or "").upper())
        if m and p.tds is not None and abs(parse_ft_in(m.group(1)) - p.tds) > 0.5:
            add(p, "TDS HEIGHT NOTE vs COLUMN I",
                f"Note says TDS attaches at {fmt(parse_ft_in(m.group(1)))} but column I is {fmt(p.tds)}")

        # ---- Make-ready arithmetic / membership -------------------------------------------
        for (label, verb, n, to, raw) in p.mr:
            ex = _existing(p, label)
            if not ex:
                if not label.startswith("PWR"):
                    add(p, "MR ITEM NOT IN EXISTING", f"{raw} - {label.split(' ')[0]} not shown in existing attachments")
                continue
            n_same = sum(1 for m in p.mr if m[0] == label)
            if len(ex) == 1 and n_same == 1 and verb in ("LOWER", "RAISE"):
                calc = ex[0].inches - n if verb == "LOWER" else ex[0].inches + n
                if abs(calc - to) > 0.5:
                    add(p, "MR MATH ERROR",
                        f"{raw}: existing {fmt(ex[0].inches)} {'-' if verb == 'LOWER' else '+'} {n}\" = {fmt(calc)}, not {fmt(to)}")
        for (_, _, _, _, raw) in p.stray_mr:
            add(p, "MR NOTE DUPLICATED", f"Extra make-ready line outside MAKE READY list: {raw}")
        if re.search(r"RESAG|RE-SAG|RETENSION|PULL SLACK|SAG ", str(v["notes"] or "").upper()):
            add(p, "SINGLE-SPAN RESAG (MG&E A5)",
                "Make-ready resags/retensions a single span - MG&E Analysis 5: changing tension or pulling slack in one span is not allowable")

        # ---- Clearances (TDS vs final heights of everything else) -------------------------
        if p.tds is not None:
            for a in p.comm("pole"):
                fh = final_height(p, a)
                d = abs(p.tds - fh)
                if d < T["comm_comm_in"]:
                    add(p, 'COMM-COMM < 12"',
                        f"TDS {fmt(p.tds)} only {int(round(d))}\" from {a.label.split(' ')[0] if a.label.split(' ')[0] != 'FIBER' else 'FIBER COMPANY'} {fmt(fh)} (min {T['comm_comm_in']}\" comm-to-comm)")
            for a in p.power():
                if a.kind == "midspan":
                    continue
                fh = final_height(p, a)
                gap = fh - p.tds
                if gap < T["pwr_comm_at_pole_in"]:
                    add(p, 'PWR-COMM < 40" (MG&E 4c)',
                        f"TDS {fmt(p.tds)} only {int(round(gap))}\" below {a.label} {fmt(fh)} (MG&E min {T['pwr_comm_at_pole_in']}\")")

        # ---- Existing midspan ------------------------------------------------------------
        mid_pw, mid_cm = p.power("midspan"), p.comm("midspan")
        if mid_pw and mid_cm:
            top = max(mid_cm, key=lambda a: a.inches)
            gap = mid_pw[0].inches - top.inches
            if gap < T["midspan_pwr_comm_in"]:
                add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)',
                    f"PWR midspan {fmt(mid_pw[0].inches)} only {int(round(gap))}\" above comm midspan {fmt(top.inches)} (MG&E min {T['midspan_pwr_comm_in']}\" anywhere in span)")
        for a in mid_cm:
            if a.inches < T["comm_midspan_min_in"]:
                add(p, "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
                    f"Existing {a.label.replace(' MIDSPAN', '')} midspan {fmt(a.inches)} < 9' 6\" (NESC 232 minimum even over pedestrian-only areas, pre-existing)")

        # ---- Y / X / Z flags --------------------------------------------------------------
        viol = _pre_existing_violations(p, T)
        if viol and str(v["pre_flag"]).strip().upper() == "N":
            desc = "; ".join(f"{n} {d}\"" if isinstance(d, int) else f"{n} {d}" for n, d in viol)
            add(p, "Y FLAG", f"Pre-existing violation(s) ({desc}) but Y = N")
        pwr_mr = any(lb.startswith("PWR") for (lb, *_rest) in p.mr)
        oth_mr = any(not lb.startswith("PWR") for (lb, *_rest) in p.mr)
        if pwr_mr and str(v["mr_flag"]).strip().upper() == "N":
            add(p, "FLAG X/Z vs MAKE READY", "MG&E make-ready listed in notes but column X = N")
        if oth_mr and str(v["other_flag"]).strip().upper() == "N":
            add(p, "FLAG X/Z vs MAKE READY", "Other-attacher make-ready listed in notes but column Z = N")
    return F


VITAL_CATEGORIES = {
    "DATA", "Y FLAG", "FLAG X/Z vs MAKE READY", "MR MATH ERROR", "MR ITEM NOT IN EXISTING", "MR NOTE DUPLICATED",
    "SINGLE-SPAN RESAG (MG&E A5)", 'COMM-COMM < 12"', 'PWR-COMM < 40" (MG&E 4c)',
    'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
    "TDS HEIGHT NOTE vs COLUMN I",
}
