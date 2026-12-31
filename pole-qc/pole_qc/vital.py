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
            gis_note="AE")
_COLS_OLD = dict(COLS)
# 2026 template (App 03 onwards): 'Pole lead Code' in C and 'Pole Map #' in D push every column one to the right
_COLS_NEW = dict(item="A", pole="B", app="D", height="E", cls="F", latlon="G", address="H", atype="I",
                 tds_h="J", grade="L", overlash="M", power="O", att="P", other="Q", repeat="W",
                 owner="X", mr_flag="Y", pre_flag="Z", other_flag="AA", notes="AB", remarks="AC",
                 gis_note="AF")

_H1 = r"""\d+\s*'{1,2}[\s\-]*\d*\s*"?"""     # 17''0" (doubled foot mark) is read as 17' 0"
# one bolt per height: "AT&T TELCO = 22' 4", 19' 4"" / "SPECTRUM CATV = 19'4" & 19'4"" list several bolts
_LINE = re.compile(r"""^\s*(?:LOWEST\s+)?(?P<label>[A-Z0-9&/ \.\-]+?)\s*=\s*(?P<h>""" + _H1 + r"""(?:\s*[,&]\s*""" + _H1 + r""")*)\s*[,&]?\s*$""")
_MR2 = re.compile(r"""(?P<verb>LOWER|RAISE)\s+(?P<who>[A-Z&]+(?:\s\d)?)\s+TO\s+(?P<h>\d+\s*'[\s\-]*\d*\s*"?)""")
_MR_HDR = re.compile(r"^\s*MAKE\s*-?\s*READY\s*[:;]")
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
    typos: list = field(default_factory=list)    # make-ready height typos read anyway, reported as DATA
    mr2: list = field(default_factory=list)      # new format without amount: (verb, who, to_in, raw)
    pla: tuple = None                            # (existing %, proposed %, PASS/FAIL) from notes
    kind: str = "attach"
    stray_mr: list = field(default_factory=list)
    mr_att: dict = field(default_factory=dict)    # index in mr -> the comm Atts (one bolt) that make-ready line moves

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
    # MG&E guys are not power conductors: "DOWN GUY", "DOWNGUY", "SPAN GUY" and "OHG" (overhead guy - matches the
    # MG&E span-guy heights in O-Calc) are kept out of the power-to-comm 40" check
    if re.search(r"\bOHG\b|GUY\b", label):
        return "guy"
    return "pole"


_REV = re.compile(r"""^\s*(?:LOWEST\s+)?PWR\s+(?P<h>\d+\s*'[\s\-]*\d*\s*"?)\s*=\s*(?P<label>[A-Za-z /]+?)\s*$""")
_ALIASES = {"ST LT": "STREET LIGHT"}


def _parse_lines(cell, power):
    out = []
    txt = str(cell or "")
    # two entries typed on one line ('AT&T TELCO = 16' 0"        AT&T MIDSPAN = 12' 5"') and a stray period in a
    # height ('18' 0."') - read both entries / the height instead of dropping them
    txt = re.sub(r"(\d\s*\"?)\s{3,}(?=[A-Z][A-Z&/ ]+?\s*=)", r"\1\n", txt)
    txt = re.sub(r"(\d)\.\"", r'\1"', txt)
    for ln in txt.split("\n"):
        ln = re.sub(r"MID\s+SPAN", "MIDSPAN", ln, flags=re.I)
        m = _LINE.match(ln.strip())
        if not m and power:
            r = _REV.match(ln.strip())          # "LOWEST PWR 27'-10\" = Riser"
            if r:
                label = "PWR " + r.group("label").strip().upper()
                if not parse_ft_in(r.group("h")):
                    continue        # 0'-0" = not measured (inaccessible pole)
                out.append(Att(label, _kind(label), parse_ft_in(r.group("h")), ln.strip(), power))
            continue
        if not m:
            continue
        label = re.sub(r"\s+", " ", m.group("label").strip())
        for a, b in _ALIASES.items():
            label = label.replace(a, b)
        if power and not label.startswith("PWR"):
            label = "PWR " + label
        for h in re.findall(_H1, m.group("h")):
            out.append(Att(label, _kind(label), parse_ft_in(h), ln.strip(), power))
    return out


def _hdr_row(w):
    return next((r for r in range(1, 12) if str(w[f"B{r}"].value or "").strip().lower().startswith("pole #")), None)


def vital_sheet(wb, sheet="Sheet1"):
    """The Vital sheet: the one with the 'Pole #' header (designers sometimes keep QC sheets in front of it)."""
    if sheet in wb.sheetnames and _hdr_row(wb[sheet]):
        return wb[sheet]
    return next((w for w in wb.worksheets if _hdr_row(w)), wb.worksheets[0])


# header text -> field; the first matching column wins (later "Updated after Refielding" copies are ignored)
_HDR_KEYS = [("pole_map", "app"), ("pole height", "height"), ("pole class", "cls"), ("lat/long", "latlon"),
             ("loc address", "address"), ("proposed attachment type", "atype"), ("proposed attachment height", "tds_h"),
             ("max grade", "grade"), ("overlash", "overlash"), ("power / electric", "power"), ("at&t;", "att"),
             ("other existing attachment", "other"), ("repeat item", "repeat"), ("pole owner", "owner"),
             ("mg&e make ready", "mr_flag"), ("pre-existing violation", "pre_flag"), ("other attacher work", "other_flag"),
             ("field review notes", "notes"), ("remarks", "remarks")]


def _cols_from_header(ws, row):
    """Column letters read from the header row, so a template with a column added or removed still maps
    (App 05 V2: no 'Pole lead Code' column and notes in Z)."""
    found = {}
    for c in ws[row]:
        h = re.sub(r"\s+", " ", str(c.value or "")).strip().lower().replace("pole map", "pole_map")
        for key, field_ in _HDR_KEYS:
            if field_ not in found and h.startswith(key):
                found[field_] = c.column_letter
    if "notes" in found and "remarks" not in found:
        # no Remarks column: use the first column after the notes with no header (never one MG&E fills in)
        from openpyxl.utils import column_index_from_string, get_column_letter
        i = column_index_from_string(found["notes"]) + 1
        while ws.cell(row, i).value not in (None, ""):
            i += 1
        found["remarks"] = get_column_letter(i)
    return found if {"power", "att", "other", "notes"} <= set(found) else {}


def load_vital(path, sheet="Sheet1"):
    wb = openpyxl.load_workbook(path)
    ws = vital_sheet(wb, sheet)
    first = _hdr_row(ws)
    if first is None:
        raise ValueError(f"No sheet with a 'Pole #' header in column B (rows 1-11) in {path}")
    COLS.clear()
    COLS.update(_COLS_NEW if str(ws[f"D{first}"].value or "").strip().lower().startswith("pole map") else _COLS_OLD)
    COLS.update(_cols_from_header(ws, first))
    poles = []
    for r in range(first + 1, ws.max_row + 1):
        v = {k: ws[f"{c}{r}"].value for k, c in COLS.items()}
        if v["item"] is None and v["pole"] is None:
            continue
        p = Pole(r, v)
        p.atts = _parse_lines(v["power"], True) + _parse_lines(v["att"], False) + _parse_lines(v["other"], False)
        notes = str(v["notes"] or "")
        up = notes.upper()
        if not p.mr and not re.search(r"MAKE\s*READY\s*:", up):
            for m in _MR2.finditer(up):
                who, h = m.group("who").strip(), parse_ft_in(m.group("h"))
                p.mr2.append((m.group("verb"), who, h, m.group(0).strip()))
        m = re.search(r"PLA:\s*EXISTING\s*([\d.]+)%\s*/\s*PROPOSED\s*([\d.]+)%\s*-\s*(PASS|FAIL)", up)
        if m:
            p.pla = (float(m.group(1)), float(m.group(2)), m.group(3))
        p.kind = ("decommissioned" if "DECOMMISSIONED" in up else
                  "no_tds" if "NO TDS ATTACHMENT" in up else
                  "incomplete" if v["owner"] is None and v["notes"] is None else "attach")
        in_mr = False
        for ln in notes.split("\n"):
            body = ln.strip().upper()
            # a target height typed with " for ' ('LOWER 22" TO 16"10"') - read it as 16' 10" and report the typo
            ty = re.search(r"\bTO\s+(\d{1,2})\"\s*(\d{1,2})\"", body)
            if ty and int(ty.group(2)) < 12:
                p.typos.append(f"Make-ready height typed '{ty.group(1)}\"{ty.group(2)}\"' - should read {ty.group(1)}' {ty.group(2)}\"")
                body = body[:ty.start()] + f"TO {ty.group(1)}' {ty.group(2)}\"" + body[ty.end():]
            # the MAKE READY list starts at its header ("MAKE READY:" / "MAKE READY :") and runs on
            # over the next lines (one attacher per line) until another section starts
            if _MR_HDR.match(body):
                in_mr = True
            elif body.startswith(("TDS", "PLA")) or re.match(r"^[A-Z][A-Z &/]*:", body):
                in_mr = False
            for m in _MR.finditer(_MR_HDR.sub("", body)):
                rec = (m.group("label").strip(), m.group("verb"), int(m.group("n")),
                       parse_ft_in(m.group("h")), m.group(0).strip())
                (p.mr if in_mr else p.stray_mr).append(rec)
        _resolve_mr2(p)
        _resolve_mr_owner(p)
        poles.append(p)
    return poles


_WHO = {"CATV": ("CATV", "SPECTRUM", "SPECTURM"), "TELCO": ("TELCO", "AT&T", "ATT"),
        "FIBER": ("FIBER",), "EXTENET": ("EXTENT", "EXTENET")}


def _resolve_mr2(p):
    """Map 'LOWER CATV TO 21' 8"' style lines onto the existing attachment they move."""
    used = set()
    for verb, who, to, raw in p.mr2:
        base, _, idx = who.partition(" ")
        keys = _WHO.get(base, (base,))
        cands = sorted([a for a in p.comm("pole") if any(k in a.label for k in keys) and id(a) not in used],
                       key=lambda a: -a.inches)
        if idx.isdigit() and len(cands) >= int(idx):
            cands = [cands[int(idx) - 1]]
        pick = next((a for a in cands if (a.inches > to if verb == "LOWER" else a.inches < to)), cands[0] if cands else None)
        if pick is None:
            p.mr.append((who, verb, None, to, raw))
            continue
        used.add(id(pick))
        p.mr.append((pick.label, verb, None, to, raw))


_OWNER_KEYS = (("TELEPHONE", ("TELEPHONE", "TELEPONE")),    # "TELEPHONE COMPANY TELCO" (App 06) is not AT&T
               ("AT&T", ("AT&T", "ATT", "TELCO")), ("SPECTRUM", ("SPECTRUM", "SPECTURM", "CATV")),
               ("EXTENET", ("EXTENT", "EXTENET")), ("FIBER", ("FIBER",)))


def comm_owner(label):
    """Attacher company of a comm label ('ATT TELCO' -> AT&T, 'FIBER COMPANY FIBER OPTIC' -> FIBER)."""
    words = str(label or "").upper().split()
    if words[:2] == ["CATV", "COMPANY"]:
        return "CATV"          # an unnamed CATV attacher (App 06), not Spectrum
    for o, keys in _OWNER_KEYS:
        if words and any(words[0] == k or words[0].startswith(k) for k in keys):
            return o
    return words[0] if words else ""


def _resolve_mr_owner(p):
    """Make-ready lines in AB that name a comm attacher differently from P/Q ('ATT TELCO' vs
    'AT&T TELCO') are mapped onto that attacher's existing attachment, so AB gives its final height."""
    labels = {a.label for a in p.atts}
    taken = {lb for (lb, *_r) in p.mr if lb in labels}
    for i, (lb, verb, n, to, raw) in enumerate(p.mr):
        if lb in labels or lb.startswith("PWR"):
            continue
        if re.search(r"GUY\b", lb):              # a comm guy being moved: match the existing guy of that attacher
            gown = {"CATV": "SPECTRUM", "TELEPHONE": "AT&T"}.get(comm_owner(lb), comm_owner(lb))
            gc = [a for a in p.comm("guy") if comm_owner(a.label) in (comm_owner(lb), gown) and a.label not in taken]
            if gc:
                pick = min(gc, key=lambda a: _mr_dist(a, verb, n, to))
                taken.add(pick.label)
                p.mr[i] = (pick.label, verb, n, to, raw)
            continue
        cands = [a for a in p.comm("pole") if comm_owner(a.label) == comm_owner(lb) and a.label not in taken]
        if not cands:
            # a second line for the same attacher ('AT&T TELECO' twice for two AT&T bolts)
            cands = [a for a in p.comm("pole") if comm_owner(a.label) == comm_owner(lb)]
            if len({a.label for a in cands}) != 1 or len(cands) < 2:
                continue
        pick = min(cands, key=lambda a: _mr_dist(a, verb, n, to))
        taken.add(pick.label)
        p.mr[i] = (pick.label, verb, n, to, raw)
    _assign_mr(p)


def _mr_dist(a, verb, n, to):
    return abs(a.inches - (n or 0) - to) if verb == "LOWER" else abs(a.inches + (n or 0) - to)


def _assign_mr(p):
    """Pair each comm make-ready line with the bolt it moves when one label has several bolts
    (e.g. two AT&T TELCO bolts, each lowered): closest bolt by existing height -/+ the amount."""
    for lb in {m[0] for m in p.mr if not m[0].startswith("PWR")}:
        atts = [a for a in p.comm("pole") if a.label == lb]
        if len(atts) < 2:
            continue
        free = list(atts)
        for i in sorted((i for i, m in enumerate(p.mr) if m[0] == lb), key=lambda i: -p.mr[i][3]):
            if not free:
                break
            _, verb, n, to, _r = p.mr[i]
            pick = min(free, key=lambda a: _mr_dist(a, verb, n, to))
            bolt = [a for a in free if a.inches == pick.inches]   # 'X = 22' 4", 22' 4"': two cables on one bolt
            for a in bolt:
                free.remove(a)
            p.mr_att[i] = bolt


def comm_mr_owners(p):
    """Comm attachers that have a make-ready (MRE) line in the notes column (AB)."""
    return {comm_owner(lb) for (lb, *_r) in p.mr if not lb.startswith("PWR")}


# ---------------------------------------------------------------- helpers
def _existing(p, label):
    return [a for a in p.atts if a.label == label]


def final_heights(p, a):
    """Heights this item ends up at after make-ready (one entry unless the sheet lists several
    make-ready lines for the same label, e.g. two street lights)."""
    mine = [p.mr[i][3] for i, bolt in p.mr_att.items() if any(b is a for b in bolt)]
    if mine:
        return mine
    if any(b.label == a.label for bolt in p.mr_att.values() for b in bolt):
        return [a.inches]    # this label's make-ready lines are paired with the other bolts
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
            if pw.kind in ("midspan", "guy"):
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
            out.append(("PWR-COMM MIDSPAN", int(round(gap)) if gap >= 0 else f"comm {fmt(top.inches)} above power {fmt(mid_pw[0].inches)}"))
    for a in mid_cm:
        if a.inches < T["comm_midspan_min_in"]:
            out.append((f"{a.label.replace(' MIDSPAN', '')} MIDSPAN", fmt(a.inches)))
    if p.pla and p.pla[0] > T["pole_overload_pct"]:
        out.append(("EXISTING PLA", f"{p.pla[0]}%"))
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
        if p.kind == "incomplete":
            add(p, "DATA", "Row incomplete - only columns A-G filled (no owner, existing attachments, flags or notes); "
                           "complete the row or remove it from the application")
            continue
        no_tds = p.kind in ("decommissioned", "no_tds")
        if p.kind == "no_tds":
            add(p, "NO TDS ATTACHMENT", "Row says no TDS attachment on this pole - confirm why it is in the application "
                                        "(span/midspan pole only?) and that no make-ready is needed")
        # ---- DATA -----------------------------------------------------------------------
        tag = p.pole.strip()
        if tag.upper().endswith("-OLD") and p.kind != "decommissioned":
            add(p, "DATA", f"Pole # '{tag}' is marked OLD but the row is an active TDS attachment - use the new pole's tag")
        elif tag.upper() in ("NA", "NT", "", "NONE"):
            add(p, "DATA", f"Pole # '{v['pole'] or ''}' - no MG&E tag; confirm pole owner and tag (field photo)")
        elif not re.match(rules["pole_tag_regex"], tag.replace("-OLD", "")):
            add(p, "DATA", f"Pole # '{tag}' format looks wrong (check tag)")
        if str(v["owner"] or "").strip() != rules["owner_name"]:
            add(p, "DATA", f"Pole owner '{v['owner']}' should read {rules['owner_name']}")
        if v["repeat"] is not None and str(v["repeat"]).strip() != p.item.strip():
            add(p, "DATA", f"Repeat item # '{v['repeat']}' does not match item # '{p.item}'")
        if p.item in seen_item:
            add(p, "DATA", f"Item # {p.item} duplicated (also row {seen_item[p.item]})")
        if p.pole in seen_pole and p.pole.upper() not in ("NT", "NA", "NONE", ""):
            add(p, "DATA", f"Pole # {p.pole} duplicated (also row {seen_pole[p.pole]})")
        seen_item[p.item] = p.row
        seen_pole[p.pole] = p.row
        if len(apps) > 1 and str(v["app"]).strip() != sorted(apps)[0]:
            add(p, "DATA", f"Application # '{v['app']}' differs from rest of sheet {sorted(apps)}")
        gis = f" (col AE: {v['gis_note']})" if v.get("gis_note") else ""
        ph = parse_ft_in(v["height"])
        if isinstance(v["height"], (int, float)):
            ph = float(v["height"]) * 12
            add(p, "DATA", f"Pole height typed as a number ({v['height']}) - write it as {v['height']:g}' like the other rows")
        if v["height"] is None:
            add(p, "DATA", f"Pole height blank{gis} - field-measure")
        elif ph is None or ph / 12 not in rules["valid_pole_heights_ft"]:
            add(p, "DATA", f"Pole height '{v['height']}' is not a standard height (value belongs in column {COLS['height']})")
        if v["cls"] is None:
            add(p, "DATA", f"Pole class blank{gis} - get class from field/MG&E before O-Calc can be checked")
        else:
            try:
                if int(str(v["cls"]).strip()) not in rules["valid_pole_classes"]:
                    raise ValueError
            except ValueError:
                add(p, "DATA", f"Pole class '{v['cls']}' is not a valid class")
        if p.tds is None and not no_tds:
            add(p, "DATA", f"TDS proposed attachment height (col {COLS['tds_h']}) '{v['tds_h']}' missing or unreadable")
        for col in ("power", "att", "other", "tds_h", "notes"):
            if re.search(r"\d+'-\d", str(v[col] or "")):
                add(p, "DATA", f"Height format uses '-' in column {COLS[col]} (use 16' 2\")")
                break
        if not re.match(r"^-?\d+\.\d+[,\s]+-?\d+\.\d+$", str(v["latlon"] or "").strip()):
            add(p, "DATA", f"Lat/Long '{v['latlon']}' unreadable")
        for k in (() if no_tds else ("atype", "overlash")):     # Max Grade (L) may be blank - team, App 07
            if v[k] is None:
                add(p, "DATA", f"Required field {COLS[k]} is blank")

        if re.search(r"PWR\s+0\s*'[\s\-]*0", str(v["power"] or "").upper()):
            add(p, "MIDSPAN NOT MEASURED", "Lowest power recorded as 0'-0\" (not measured) - 40\" power-comm clearance at the pole (MG&E 4c) cannot be verified from the Vital")
        if re.search(r"MIDSPAN\s*=\s*NO ACCESS", str(v["power"] or "").upper()):
            add(p, "MIDSPAN NOT MEASURED", "PWR midspan = NO ACCESS - 30\" power-comm midspan clearance (MG&E 4d) cannot be verified")
        up = str(v["notes"] or "").upper()
        if "INACCESSIBLE POLE" in up:
            add(p, "INACCESSIBLE POLE - ASSUMED DATA",
                "PLA performed as per adjacent pole - MG&E requires field-measured spans and attachment heights "
                "(Field 1-2) and real third-party cable data (Analysis 2); confirm heights before approval")
        if p.pla:
            ex, pr, res = p.pla
            guy_fail = "ANCHOR" in up or "GUY" in up
            if (pr > T["pole_overload_pct"]) != (res == "FAIL") and not (res == "FAIL" and guy_fail):
                add(p, "PLA RESULT INCONSISTENT", f"PLA marked {res} but proposed loading is {pr}% "
                    + ("(<100%) - state the actual failure criterion or change to PASS; make-ready (X/Z) depends on it" if res == "FAIL" else "(>100%)"))
            if pr > T["pole_overload_pct"]:
                cause = re.search(r"FAIL\s*\((.+?)\)", up)
                add(p, "POLE OVERLOADED (>100%)",
                    f"PLA existing {ex}% / proposed {pr}% - FAIL" + (f" ({cause.group(1).strip().lower()})" if cause else "")
                    + "; make-ready to fix the failure (pole replacement / guying) must be shown")
                if str(v["mr_flag"]).strip().upper() == "N":
                    add(p, "FLAG X/Z vs MAKE READY", f"Pole fails at {pr}% but column X (MG&E make-ready) = N")
        if "ANCHOR/GUY OVER THRESHOLD" in up:
            add(p, "GUY/ANCHOR OVER THRESHOLD", re.search(r"ANCHOR/GUY OVER THRESHOLD:?\s*(.*)", up).group(1).strip().rstrip(".").capitalize()
                + " - guying fix must be designed and listed")
        if p.kind == "decommissioned":
            if str(v["mr_flag"]).strip().upper() != "Y" or str(v["other_flag"]).strip().upper() != "Y":
                add(p, "FLAG X/Z vs MAKE READY", "Decommissioned pole / transfer: columns X and Z should both be Y")
            continue

        # ---- TDS note vs column I -------------------------------------------------------
        m = re.search(r"ATTACH AT (\d+\s*'[\s\-]*\d*\s*\"?)", str(v["notes"] or "").upper())
        tds_alt = parse_ft_in(m.group(1)) if m else None    # notes height when J differs (J typo)
        if m and p.tds is not None and abs(parse_ft_in(m.group(1)) - p.tds) > 0.5:
            add(p, "TDS HEIGHT NOTE vs COLUMN I",
                f"Note says TDS attaches at {fmt(parse_ft_in(m.group(1)))} but column {COLS['tds_h']} is {fmt(p.tds)}")

        for t_ in p.typos:
            add(p, "DATA", t_)
        # ---- Make-ready arithmetic / membership -------------------------------------------
        for (label, verb, n, to, raw) in p.mr:
            ex = _existing(p, label)
            if not ex:
                if not label.startswith("PWR"):
                    add(p, "MR ITEM NOT IN EXISTING", f"{raw} - {label.split(' ')[0]} not shown in existing attachments (cols {COLS['att']}/{COLS['other']})")
                continue
            n_same = sum(1 for m in p.mr if m[0] == label)
            if n is None:
                if len(ex) == 1 and ((verb == "LOWER" and to >= ex[0].inches) or (verb == "RAISE" and to <= ex[0].inches)):
                    add(p, "MR MATH ERROR", f"{raw}: existing {label} is {fmt(ex[0].inches)} - target is not a {verb.lower()}")
                continue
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
            alt = tds_alt if tds_alt is not None and abs(tds_alt - p.tds) > 0.5 else None
            for a in p.comm("pole"):
                fh = final_height(p, a)
                d = abs(p.tds - fh)
                # J and notes disagree and the notes height keeps 12" -> the J/notes finding covers it (team: "MRE maintains 12\" min")
                if d < T["comm_comm_in"] and not (alt is not None and abs(alt - fh) >= T["comm_comm_in"]):
                    add(p, 'COMM-COMM < 12"',
                        f"TDS {fmt(p.tds)} only {int(round(d))}\" from {a.label.split(' ')[0] if a.label.split(' ')[0] != 'FIBER' else 'FIBER COMPANY'} {fmt(fh)} (min {T['comm_comm_in']}\" comm-to-comm)")
            above = []
            for a in p.power():
                if a.kind in ("midspan", "guy"):
                    continue
                fh = final_height(p, a)
                gap = fh - p.tds
                if alt is not None and fh - alt >= T["pwr_comm_at_pole_in"]:
                    continue
                if gap <= 0 and a.label.replace("PWR ", "") not in ("RISER",):
                    above.append((fh, a))
                elif gap < T["pwr_comm_at_pole_in"] and gap > -T["pwr_comm_at_pole_in"]:
                    rel = "below" if gap > 0 else "above top of"
                    add(p, 'PWR-COMM < 40" (MG&E 4c)',
                        f"TDS {fmt(p.tds)} only {abs(int(round(gap)))}\" {rel} {a.label} {fmt(fh)} (MG&E min {T['pwr_comm_at_pole_in']}\")")
            if above:     # one finding per pole: the lowest power line TDS is above / level with
                fh, a = min(above, key=lambda x: x[0])
                more = f" (and {len(above) - 1} more PWR line(s) below TDS)" if len(above) > 1 else ""
                add(p, 'PWR-COMM < 40" (MG&E 4c)',
                    f"TDS {fmt(p.tds)} is ABOVE/level with {a.label} {fmt(fh)}{more} - comm must be below power with 40\" (MG&E 4c)")

        # ---- Existing midspan ------------------------------------------------------------
        mid_pw, mid_cm = p.power("midspan"), p.comm("midspan")
        if mid_pw and mid_cm:
            top = max(mid_cm, key=lambda a: a.inches)
            gap = mid_pw[0].inches - top.inches
            if gap < T["midspan_pwr_comm_in"]:
                add(p, 'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)',
                    f"PWR midspan {fmt(mid_pw[0].inches)} only {int(round(gap))}\" above comm midspan {fmt(top.inches)} (MG&E min {T['midspan_pwr_comm_in']}\" anywhere in span)"
                    if gap >= 0 else
                    f"Comm midspan {fmt(top.inches)} ({top.label.replace(' MIDSPAN', '')}) is ABOVE power midspan {fmt(mid_pw[0].inches)} - "
                    f"re-measure: likely a recording error (if real, comm crosses above power - serious violation)")
        for a in mid_cm:
            if a.inches < T["comm_midspan_min_in"]:
                add(p, "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
                    f"Existing {a.label.replace(' MIDSPAN', '')} midspan {fmt(a.inches)} < 9' 6\" (NESC 232 minimum even over pedestrian-only areas, pre-existing)")

        # ---- Y / X / Z flags --------------------------------------------------------------
        viol = _pre_existing_violations(p, T)
        if viol and str(v["pre_flag"]).strip().upper() == "N":
            desc = "; ".join(dict.fromkeys(f"{n} {d}\"" if isinstance(d, int) else f"{n} {d}" for n, d in viol))
            add(p, "Y FLAG", f"Pre-existing violation(s) ({desc}) but Y = N")
        pwr_mr = any(lb.startswith("PWR") for (lb, *_rest) in p.mr)
        oth_mr = any(not lb.startswith("PWR") for (lb, *_rest) in p.mr)
        if pwr_mr and str(v["mr_flag"]).strip().upper() == "N":
            add(p, "FLAG X/Z vs MAKE READY", "MG&E make-ready listed in notes but column X = N")
        if oth_mr and str(v["other_flag"]).strip().upper() == "N":
            add(p, "FLAG X/Z vs MAKE READY", "Other-attacher make-ready listed in notes but column Z = N")
    seen, out = set(), []
    for f in F:
        if (f.row, f.category, f.text) not in seen:
            seen.add((f.row, f.category, f.text))
            out.append(f)
    return out


VITAL_CATEGORIES = {
    "DATA", "Y FLAG", "FLAG X/Z vs MAKE READY", "MR MATH ERROR", "MR ITEM NOT IN EXISTING", "MR NOTE DUPLICATED",
    "SINGLE-SPAN RESAG (MG&E A5)", 'COMM-COMM < 12"', 'PWR-COMM < 40" (MG&E 4c)',
    'MIDSPAN PWR-COMM < 30" (MG&E 4d / NESC 235C)', "COMM MIDSPAN < 9'6\" (NESC 232 / MG&E 4a)",
    "TDS HEIGHT NOTE vs COLUMN I", "NO TDS ATTACHMENT", "MIDSPAN NOT MEASURED", "INACCESSIBLE POLE - ASSUMED DATA",
    "POLE OVERLOADED (>100%)", "GUY/ANCHOR OVER THRESHOLD", "PLA RESULT INCONSISTENT",
}
