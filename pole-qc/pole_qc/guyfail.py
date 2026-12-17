"""Why does a pole / guy / anchor / strut fail in O-Calc, and how can it be corrected?

Reads the Analysis Report tables (pole_qc.spans), sums the wire tensions as vectors (per owner and in total),
checks which guys can resist that pull and which lead to the same side (slack), and writes a diagnosis with
the standard correction options. It explains the model; it does not replace re-running O-Calc.
"""
import math
from collections import defaultdict

from .spans import fmt_ft

TDS = "TDS"


def _vec(items):
    x = sum(t * math.cos(math.radians(a)) for t, a in items)
    y = sum(t * math.sin(math.radians(a)) for t, a in items)
    return math.hypot(x, y), (math.degrees(math.atan2(y, x)) % 360)


def _adiff(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def failures(p, limit=100.0):
    out = []
    if p["max_util"] and p["max_util"][0] > limit:
        out.append(("POLE", f"max utilization {p['max_util'][0]}% at {p['max_util'][1]}' (wind {p['max_util'][2]} deg)"))
    for c in p["components"]:
        if c["max"] > limit:
            out.append(("COMPONENT", f"{c['name']} at {c['max']}%"))
    return out


def diagnose(pid, p):
    """Markdown text: failures, load picture, cause and correction options."""
    L = [f"## {pid}  ({p['length_class']} {p['structure']}; O-Calc status: {p['status'] or '-'})", ""]
    fails = failures(p)
    if not fails:
        L += ["No pole or guy-system component over 100% in this report.", ""]
        return "\n".join(L)
    L.append("**Failing:** " + "; ".join(t for _, t in fails))
    L.append("")
    # ---- load picture
    wires = p["wires"]
    by_owner = defaultdict(list)
    for w in wires:
        by_owner[w["owner"]].append(w)
    pwr_owner = next((w["owner"] for w in wires if w["kind"] == "pwr"), "MG&E")
    tot_mag, tot_dir = _vec([(w["tension"], w["angle"]) for w in wires])
    L.append("**Wire pull on the pole (O-Calc tensions, before load factors):**")
    L.append("")
    L.append("| Owner | Net pull | Toward | At height |")
    L.append("|---|---|---|---|")
    owner_vec = {}
    for o, ws in sorted(by_owner.items(), key=lambda kv: -_vec([(w["tension"], w["angle"]) for w in kv[1]])[0]):
        mag, d = _vec([(w["tension"], w["angle"]) for w in ws])
        owner_vec[o] = (mag, d)
        hs = sorted({round(w["h"], 1) for w in ws})
        L.append(f"| {o} | {mag:,.0f} lb | {d:.0f} deg | {hs[0]}'-{hs[-1]}' |")
    L.append(f"| **All wires** | **{tot_mag:,.0f} lb** | **{tot_dir:.0f} deg** | |")
    L.append("")
    # spans by direction, heaviest first
    spans = defaultdict(float)
    for w in wires:
        if w["kind"] == "pwr":
            spans[round(w["angle"], 1)] += w["tension"]
    if spans:
        L.append("Power tension by span: " + ", ".join(f"{a} deg = {t:,.0f} lb" for a, t in sorted(spans.items(), key=lambda kv: -kv[1])))
        L.append("")
    # ---- guys vs the pull
    L.append("**Guys** (a guy holds the pole against a pull in the opposite direction from its anchor):")
    L.append("")
    L.append("| Guy | Owner | Attach | Lead | Lead angle | Applied | Allowable | Role |")
    L.append("|---|---|---|---|---|---|---|---|")
    resisting, slack = [], []
    for g in p["guys"]:
        opp = _adiff(g["angle"], (tot_dir + 180) % 360)
        same = _adiff(g["angle"], tot_dir)
        span = g["type"].lower().startswith("span")
        if span and same <= 60:
            role = "span/head guy on the same side as the pull - slack"
            slack.append(g)
        elif span:
            role = "span/head guy (to next pole)"
        elif opp <= 60:
            role = "resists the net pull"
            resisting.append(g)
        elif same <= 60:
            role = "same side as the pull - slack"
            slack.append(g)
        else:
            role = "side guy (partly)"
        L.append(f"| {g['wire']} {g['type']} | {g['owner']} | {g['attach']}' | {g['lead']}' | {g['angle']} deg | "
                 f"{g.get('applied', 0):,.0f} lb | {g.get('allowable', 0):,.0f} lb | {role} |")
    L.append("")
    for a in p["anchors"]:
        if a.get("max_load") and a["max_load"] > a["allowable"]:
            L.append(f"Anchor {a['name']} ({a['owner']}, {a['lead']}' lead @ {a['angle']} deg): max load {a['max_load']:,.0f} lb "
                     f"vs allowable {a['allowable']:,.0f} lb ({a['max_load'] / a['allowable'] * 100:.0f}%).")
    L.append("")
    # ---- cause
    L.append("**Cause:**")
    L.append("")
    causes, fixes = [], []
    comp_fail = [c for c in p["components"] if c["max"] > 100]
    strut = [c for c in comp_fail if "STRUT" in c["name"].upper() or "BRACE" in c["name"].upper()]
    sidewalk = [g for g in p["guys"] if g["type"].lower().startswith("sidewalk")]
    if strut and sidewalk:
        tot = sum(g.get("applied", 0) for g in sidewalk)
        owners = ", ".join(f"{g['owner']} @ {g['attach']}' ({g.get('applied', 0):,.0f} lb)" for g in sidewalk)
        causes.append(f"{len(sidewalk)} sidewalk guys share one strut/anchor at {sidewalk[0]['angle']} deg: {owners} = "
                      f"{tot:,.0f} lb through the strut ({strut[0]['max']}%).")
        fixes += ["Model check: use the strut actually installed (field photo) and confirm whether every guy really "
                  "shares that strut - model separate struts/anchors where they exist.",
                  "Split the load: move the comm sidewalk guys to their own strut + anchor (other-attacher make-ready).",
                  "Heavy-duty strut sized for the total guy load, or a down guy with a longer lead where space allows.",
                  "Span (head) guy to the next pole, or a push brace on the side the pole is pulled toward."]
    failing_guys = [g for g in p["guys"] if g.get("applied") and g.get("allowable") and g["loaded"] > g["allowable"]]
    pw_mag, pw_dir = owner_vec.get(pwr_owner, (0, 0))
    pw_hs = [w["h"] for w in wires if w["kind"] == "pwr"]
    if (failing_guys or any("ANCHOR" in c["name"].upper() or "SOIL" in c["name"].upper() for c in comp_fail)) and not strut:
        for g in failing_guys or resisting[:1]:
            causes.append(f"{g['owner']} {g['wire']} {g['type'].lower()} guy @ {g['attach']}' ({g['lead']}' lead @ {g['angle']} deg) "
                          f"carries {g.get('applied', 0):,.0f} lb (loaded {g.get('loaded', 0):,.0f} lb, allowable "
                          f"{g.get('allowable', 0):,.0f} lb).")
            if g["owner"] != pwr_owner and pw_mag > 1500 and _adiff(g["angle"], (pw_dir + 180) % 360) <= 60:
                causes.append(f"{pwr_owner}'s wires pull about {pw_mag:,.0f} lb toward {pw_dir:.0f} deg at "
                              f"{min(pw_hs):.0f}'-{max(pw_hs):.0f}'; the {g['owner']} guy is the only one opposing it.")
        own_slack = [g for g in slack if g["owner"] == pwr_owner]
        if own_slack:
            causes.append(f"{pwr_owner} down guys lead to {', '.join(str(g['angle']) for g in own_slack)} deg - the same side as the "
                          f"pull - so they carry 0 lb. Either their lead angle or the span/conductor directions are probably "
                          f"modeled wrong.")
            fixes.append(f"Model check first: confirm from field photos / GIS the direction of the {pwr_owner} anchors and which "
                         f"conductor goes in which span; correct the lead angle or the spans and re-run (often the whole fix).")
        need_h = 1.3 * pw_mag
        fixes += [f"If the model is right: {pwr_owner} make-ready - down guy at the conductor heights "
                  f"(~{max(pw_hs) if pw_hs else 0:.0f}') leading ~{(pw_dir + 180) % 360:.0f} deg on its own anchor "
                  f"(horizontal load ~{need_h:,.0f} lb with LF 1.3: EHS 1/2 and a lead of 20'+; a 9'-10' lead needs ~4x the guy tension).",
                  "Alternatives without a new down guy/anchor here: span (head) guy to the next pole; push brace on the "
                  "side the pole leans to; sidewalk guy with a strut sized for the load; stub pole + span guy; reduce the "
                  f"unbalanced tension ({pwr_owner} slack span / dead-end on the next pole); self-supporting steel pole.",
                  "Upgrading only the failing guy/anchor does not fix pole bending if the guy attaches below the unbalanced load."]
    working = [g for g in p["guys"] if g.get("applied")]
    if p["max_util"] and p["max_util"][0] > 100 and tot_mag > 1000 and not resisting and not any(
            _adiff(g["angle"], (tot_dir + 180) % 360) <= 60 for g in working):
        causes.append(f"No working guy opposes the net wire pull ({tot_mag:,.0f} lb toward {tot_dir:.0f} deg)"
                      + (f"; the guy(s) at {', '.join(str(g['angle']) for g in slack)} deg lead to the same side and carry no load" if slack else "")
                      + (" - the pole is modeled unguyed" if not p["guys"] else "") + ".")
        fixes.insert(0, f"Model check first: a missing span (conductor on the far side), a down guy missing from the model, or a guy "
                        f"lead angle on the wrong side. If the field matches the model, add a down guy leading ~{(tot_dir + 180) % 360:.0f} deg "
                        f"(or a span guy to the next pole that way) - owner of the unbalanced wires pays.")
    if p["max_util"] and p["max_util"][0] > 100:
        h = p["max_util"][1]
        guys_below = [g for g in p["guys"] if g["attach"] <= h + 1 and g.get("applied")]
        if guys_below and pw_hs and max(pw_hs) > h + 3:
            causes.append(f"Pole bending is highest at {h}' - just at the top working guy ({max(g['attach'] for g in guys_below)}'), "
                          f"with the unbalanced wires {max(pw_hs) - h:.0f}' above it unguyed.")
        else:
            causes.append(f"Pole bending {p['max_util'][0]}% at {h}' - check pole class/height, guying and wire tensions.")
            fixes.append("Pole replacement (taller/higher class) or guying that brings the pole under 100% - confirm in O-Calc.")
    if not causes:
        causes.append("See the component list above - no standard pattern recognised; review the model by hand.")
    L += [f"- {c}" for c in causes]
    L.append("")
    tv = owner_vec.get(TDS)
    if tv:
        effect = math.cos(math.radians(_adiff(tv[1], tot_dir)))
        word = "adds to" if effect > 0.2 else "works against" if effect < -0.2 else "is roughly sideways to"
        L.append(f"**TDS effect:** TDS wires pull {tv[0]:,.0f} lb toward {tv[1]:.0f} deg, which {word} the net pull "
                 f"({tot_dir:.0f} deg).")
        tds_guys = [g for g in p["guys"] if g["owner"] == TDS]
        if tds_guys:
            L.append("TDS guys: " + "; ".join(f"{g['type']} @ {g['attach']}' lead {g['angle']} deg, {g.get('applied', 0):,.0f} lb" for g in tds_guys) + ".")
        if effect <= 0.2 and not any(g["owner"] == TDS for g in failing_guys):
            L.append("TDS does not cause this failure: report it as pre-existing (Pre-existing = Y + remark) if it remains after the model check.")
        L.append("")
    L.append("**How to correct:**")
    L.append("")
    L += [f"{i}. {f}" for i, f in enumerate(dict.fromkeys(fixes), 1)] or ["1. Review the model."]
    L.append("")
    return "\n".join(L)
