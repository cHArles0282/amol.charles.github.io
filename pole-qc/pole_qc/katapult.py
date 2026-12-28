"""Katapult field data vs the Vital: comm attachment COUNT and HEIGHT per attacher.

Katapult is the field measurement (pole photos, refield map). There is no Katapult login in the kit yet, so the
data comes from an export / check sheet (.xlsx) given with --katapult. Two layouts are read:

1. one row per attachment - columns for the pole (Item and/or Pole # / SCID), the company and the height
   (a Katapult attachment export: 'company'/'owner', 'height'/'measured height');
2. one row per pole - columns 'Katapult AT&T', 'Katapult Spectrum', 'Katapult Extenet' (heights, comma separated),
   as in the team's 'Attachment Count Check vs Katapult' workbooks.

Rules (from the App 10 Katapult check):
- Katapult names attachers generically: 'Telephone Company' = AT&T, 'Fiber Company' = EXTENET, 'CATV' = SPECTRUM.
- Katapult is the EXISTING plant, so it is compared with the Vital existing heights in P/Q (not the make-ready height).
- O-Calc lists a cable once per span (and an 'Overlashed Bundle' line), so O-Calc counts are unique bolt heights only.
- 'Not available' / 'cannot verify' (inaccessible pole with no measured photo or span) is not a finding.
"""
import re
import openpyxl
from .units import parse_ft_in, fmt

ALIASES = (("AT&T", ("AT&T", "ATT", "TELEPHONE", "TELCO")), ("SPECTRUM", ("SPECTRUM", "CHARTER", "CATV")),
           ("EXTENET", ("EXTENET", "EXTENT", "FIBER")), ("TDS", ("TDS",)))
COMPANIES = ("AT&T", "SPECTRUM", "EXTENET")


def company(txt):
    t = str(txt or "").upper()
    for co, keys in ALIASES:
        if any(k in t for k in keys):
            return co
    return None


def _heights(cell):
    s = str(cell or "").strip()
    if not s or s in ("-", "None") or re.search(r"NOT AVAILABLE|CANNOT|NOT MEASURED|SEEN", s, re.I):
        return None                     # nothing measured - can't verify
    out = []
    for part in re.split(r"[,;\n]", s):
        h = parse_ft_in(part.strip())
        if h is not None:
            out.append(h)
    return out


def _key(item, pole):
    it = str(item or "").strip().lstrip("0")
    return (it, str(pole or "").strip().upper())


def load_katapult(path):
    """{(item, pole#): {company: [heights in] or None}} - None = not verifiable for that company."""
    data = {}
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        for hi, hdr in enumerate(rows[:10]):
            H = [str(c or "").strip().lower() for c in hdr]
            c_item = next((i for i, h in enumerate(H) if h in ("item", "item #", "item#")), None)
            c_pole = next((i for i, h in enumerate(H) if h in ("pole #", "pole", "pole tag", "scid", "pole#")), None)
            wide = {co: next((i for i, h in enumerate(H) if h.startswith("katapult") and company(h) == co), None) for co in COMPANIES}
            cnt = {co: next((i for i, h in enumerate(H) if h.startswith("#") and company(h) == co and "/ k" in h.replace("  ", " ")), None)
                   for co in COMPANIES}
            c_co = next((i for i, h in enumerate(H) if h in ("company", "owner", "attacher")), None)
            c_h = next((i for i, h in enumerate(H) if "height" in h and "midspan" not in h), None)
            if c_item is None and c_pole is None:
                continue
            c_res = next((i for i, h in enumerate(H) if h in ("result", "katapult source")), None)
            c_res2 = next((i for i, h in enumerate(H) if h == "katapult source"), None)
            if any(v is not None for v in wide.values()):
                for r in rows[hi + 1:]:
                    flag = " ".join(str(r[i] or "") for i in (c_res, c_res2) if i is not None).upper()
                    if re.search(r"CANNOT VERIFY|NO KATAPULT DATA", flag):
                        continue                 # inaccessible, nothing measured - field check, not a finding
                    if not (r[c_item] if c_item is not None else None) and not (r[c_pole] if c_pole is not None else None):
                        continue
                    k = _key(r[c_item] if c_item is not None else "", r[c_pole] if c_pole is not None else "")
                    data.setdefault(k, {})
                    for co, ci in wide.items():
                        if ci is None:
                            continue
                        hs = _heights(r[ci])
                        n = None
                        if cnt.get(co) is not None:      # 'V / K / O-Calc' - Katapult count is the 2nd number
                            m = str(r[cnt[co]] or "").split("/")
                            n = int(m[1]) if len(m) > 1 and m[1].strip().isdigit() else None
                            if n is None:
                                hs = None                # '?' - not verifiable
                        if str(r[ci] or "").strip() in ("-", "", "None") and (n == 0 or (n is None and cnt.get(co) is None)):
                            hs = []
                        if hs is not None and n is not None and len(hs) != n:
                            hs = ([None] * n) if not hs else hs   # count known from span photos, heights not measured
                        data[k][co] = hs
                break
            if c_co is not None and c_h is not None:
                for r in rows[hi + 1:]:
                    co = company(r[c_co])
                    h = parse_ft_in(str(r[c_h] or ""))
                    if co in COMPANIES and h is not None:
                        k = _key(r[c_item] if c_item is not None else "", r[c_pole] if c_pole is not None else "")
                        data.setdefault(k, {}).setdefault(co, [])
                        if data[k][co] is not None:
                            data[k][co].append(h)
                break
    return data


def _find(data, p):
    it, tag = _key(p.item, p.pole)
    if (it, tag) in data:
        return data[(it, tag)]
    hits = [v for (i, t), v in data.items() if (i == it and (not t or not tag)) or (t == tag and tag not in ("", "NT") and not i)]
    return hits[0] if len(hits) == 1 else None


def katapult_checks(poles, data, height_tol_in=6):
    """[(pole, category, text)] for count and height differences, Vital existing (P/Q) vs Katapult."""
    from .vital import comm_owner
    out = []
    for p in poles:
        k = _find(data, p)
        if not k:
            continue
        vit = {}
        for a in p.comm("pole"):
            co = company(comm_owner(a.label)) or company(a.label)
            if co in COMPANIES:
                vit.setdefault(co, []).append(a.inches)
        # same cable, different owner name (Katapult 'AT&T' 19' 9" vs Vital 'EXTENET' 19' 9")
        for a in COMPANIES:
            for b in COMPANIES:
                if a == b or not k.get(b) or None in k[b] or k.get(a) is None or None in (k.get(a) or []):
                    continue
                for h in list(vit.get(a, [])):
                    extra_v = len(vit.get(a, [])) > len(k.get(a) or [])
                    hit = next((x for x in k[b] if abs(x - h) <= height_tol_in and all(abs(x - y) > 2 for y in vit.get(b, []))), None)
                    if extra_v and hit is not None:
                        out.append((p, "OWNER vs KATAPULT", f"Cable at {fmt(h)}: Vital owner {a}, Katapult owner {b} - confirm the owner (field photo / tag)"))
                        vit[a].remove(h); vit.setdefault(b, []).append(hit)
        for co in COMPANIES:
            if co not in k or k[co] is None:
                continue
            v, kk = sorted(vit.get(co, [])), sorted((h for h in k[co]), key=lambda h: (h is None, h or 0))
            if len(kk) == len(v) + 1 and None not in kk and v and all(any(abs(x - y) <= 1 for y in v) for x in kk):
                out.append((p, "ATTACHMENT COUNT vs KATAPULT",
                            f"{co} (minor): Katapult has 2 cables on bolts about 1\" apart ({', '.join(fmt(h) for h in kk)}); the Vital lists {len(v)} - confirm and list both if they are separate bolts"))
                continue
            if len(v) != len(kk):
                out.append((p, "ATTACHMENT COUNT vs KATAPULT",
                            f"{co}: Vital lists {len(v)} ({', '.join(fmt(h) for h in v) or 'none'}) but Katapult shows {len(kk)}"
                            f" ({', '.join(fmt(h) for h in kk) or 'none'}) - add / remove the attachment in the Vital and O-Calc"))
                continue
            if any(h is None for h in kk):
                continue                         # count confirmed from span photos; pole heights not measured
            pairs = list(zip(sorted(v, reverse=True), sorted(kk, reverse=True)))
            bad = [(a, b) for a, b in pairs if abs(a - b) > height_tol_in]
            if bad:
                out.append((p, "COMM HEIGHT vs KATAPULT",
                            f"{co}: Vital {', '.join(fmt(a) for a, _ in bad)} vs Katapult {', '.join(fmt(b) for _, b in bad)}"
                            f" (more than {height_tol_in}\") - re-check the existing height"
                            + (" (every comm on the pole is off by about the same amount: check the Katapult photo calibration or where the Vital heights came from)"
                               if _uniform(p, k) else "")))
    return out


def _uniform(p, k):
    """True when all Vital comm heights differ from Katapult by about the same offset (>= 24")."""
    from .vital import comm_owner
    d = []
    for co in COMPANIES:
        v = sorted((a.inches for a in p.comm("pole") if (company(comm_owner(a.label)) or company(a.label)) == co), reverse=True)
        kk = k.get(co)
        if kk and None not in kk and len(kk) == len(v):
            d += [a - b for a, b in zip(v, sorted(kk, reverse=True))]
    return len(d) >= 2 and min(abs(x) for x in d) >= 24 and max(d) - min(d) <= 12
