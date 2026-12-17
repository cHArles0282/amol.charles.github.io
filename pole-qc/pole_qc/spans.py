"""Per-pole wire / guy / anchor tables from an O-Calc Pro Analysis Report (pdftotext -layout text).

Used by the midspan fix list (span-by-span power vs comm midspans as O-Calc models them) and by the
guy / anchor failure diagnosis.
"""
import re
from collections import defaultdict

_NUM = re.compile(r"^-?[\d,]+(\.\d+)?(e[+-]?\d+)?$", re.I)


def _nums(toks):
    return [float(t.replace(",", "")) for t in toks if _NUM.match(t)]


def _toks(line):
    return re.split(r"\s{2,}", line.strip())


def pole_blocks(text):
    """{pole id: [lines]} - a pole's pages are the lines after its 'Pole ID:<id>.pplx' page headers."""
    out = defaultdict(list)
    cur = None
    for ln in text.split("\n"):
        m = re.match(r"\f?Pole ID:(\S+?)\.pplx", ln)
        if m:
            cur = m.group(1)
            continue
        if cur:
            out[cur].append(ln)
    return dict(out)


def parse_pole(lines):
    """Header values, wires (power/comm with tension and span angle), guy component summary, guys, anchors."""
    p = dict(wires=[], components=[], guys=[], anchors=[], max_util=None, status="", structure="", length_class="")
    table = None
    guy_loads = []
    for ln in lines:
        s = ln.strip()
        m = re.search(r"Pole Length / Class:\s+(\S+\s*/\s*\S+)", ln)
        if m:
            p["length_class"] = m.group(1).replace(" ", "")
        m = re.search(r"Structure Type:\s+(.+?)\s*$", ln)
        if m:
            p["structure"] = m.group(1)
        m = re.search(r"Status:\s+(.+?)\s*$", ln)
        if m and "Rule" not in m.group(1):
            p["status"] = m.group(1)
        m = re.match(r"\s*Maximum\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", ln)
        if m and p["max_util"] is None:
            p["max_util"] = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
        if s.startswith("Power ") and "Owner" in s:
            table = "pwr"; continue
        if s.startswith("Comm ") and "Owner" in s:
            table = "comm"; continue
        if s.startswith("Guy System Component Summary"):
            table = "comp"; continue
        if s.startswith("Guy Wire and Brace") and "Elastic" in s:
            table = "guyload"; continue
        if s.startswith("Guy Wire and Brace"):
            table = "guy"; continue
        if s.startswith("Anchor/Rod Load Summary"):
            table = "anchor"; continue
        if s.startswith(("GenericEquipment", "PowerEquipment", "Crossarm", "Insulator", "Pole Buckling", "Notes",
                         "Groundline Load", "Load Summary", "Streetlight", "Riser", "Equipment")):
            table = None; continue
        if not table or not s:
            continue
        t = _toks(ln)
        if table in ("pwr", "comm"):
            idx = next((i for i, x in enumerate(t) if _NUM.match(x)), None)
            if idx is None or idx < 2:
                continue
            n = _nums(t[idx:])
            if len(n) < 12:
                continue        # lashed fiber rows carry no tension of their own
            p["wires"].append(dict(kind=table, desc=" ".join(t[:idx - 1]), owner=t[idx - 1], h=n[0], sag=n[3],
                                   span=n[5], angle=n[6], tension=n[8]))
        elif table == "comp":
            if not s.startswith("?") and "System Capacity" not in s:
                continue
            if "System Capacity Summary" in s:
                p["system"] = t[-1]
                continue
            name = s.lstrip("? ").split("  ")[0].strip()
            n = _nums(t[1:])
            if len(n) >= 4:
                p["components"].append(dict(name=name, nominal=n[-4], max=n[-2], raw=s))
        elif table == "guy":
            if len(t) >= 12 and _NUM.match(t[3] if len(t) > 3 else ""):
                n = _nums(t[3:])
                p["guys"].append(dict(wire=t[0], type=t[1], owner=t[2], attach=n[0], end=n[1], lead=n[2], angle=n[5]))
        elif table == "guyload":
            if len(t) >= 9 and "e+" in t[2]:
                n = _nums(t[2:])
                guy_loads.append(dict(rated=n[1], allowable=n[3], loaded=n[5], applied=n[7]))
        elif table == "anchor":
            if len(t) >= 8 and not _NUM.match(t[1]) and _NUM.match(t[2]):
                n = _nums(t[1:])
                if len(n) >= 6:
                    p["anchors"].append(dict(name=t[0], owner=t[1], lead=n[1], angle=n[2], allowable=n[5],
                                             max_load=n[6] if len(n) > 6 else None))
    for g, l in zip(p["guys"], guy_loads):
        g.update(l)
    return p


def load_report_text(path_or_text):
    if "\n" in path_or_text:
        return path_or_text
    if path_or_text.lower().endswith(".pdf"):
        from .extract_ocalc import pdf_text
        return pdf_text(path_or_text)
    return open(path_or_text, encoding="utf-8", errors="replace").read()


def fmt_ft(x_ft):
    i = int(round(x_ft * 12))
    return f"{i // 12}' {i % 12}\""


def span_lines(p):
    """One line per span direction: lowest power midspan vs each comm midspan as O-Calc models it."""
    spans = defaultdict(list)
    for w in p["wires"]:
        spans[round(w["angle"])].append(w)
    out = []
    for ang, l in sorted(spans.items()):
        pw = [w for w in l if w["kind"] == "pwr" and not re.search(r"SERVICE|DROP", w["desc"].upper())]
        cm = [w for w in l if w["kind"] == "comm"]
        if not pw or not cm:
            continue
        lp = min(pw, key=lambda w: w["h"] - w["sag"])
        pm = lp["h"] - lp["sag"]
        parts = list(dict.fromkeys(
            f"{w['owner']} {fmt_ft(w['h'])} -> mid {fmt_ft(w['h'] - w['sag'])} = {round((pm - (w['h'] - w['sag'])) * 12)}\""
            for w in sorted(cm, key=lambda w: -(w["h"] - w["sag"]))))
        out.append(f"{int(l[0]['span'])}' span @ {ang} deg: power {lp['desc'].split()[0]} {fmt_ft(lp['h'])} -> mid "
                   f"{fmt_ft(pm)} (sag {round(lp['sag'] * 12)}\"); " + "; ".join(parts))
    return out
