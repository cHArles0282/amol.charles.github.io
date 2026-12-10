#!/usr/bin/env python3
"""Pole attachment QC.

  python run_qc.py VITAL.xlsx                         # Vital-sheet checks only
  python run_qc.py VITAL.xlsx --ocalc OCALC.xlsx      # + Vital vs O-Calc checks
  python run_qc.py VITAL.xlsx --prior PRIOR_QC.xlsx   # + closure status vs previous round
  python run_qc.py --make-ocalc-template ocalc_template.xlsx
"""
import argparse, json, os, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pole_qc.vital import load_vital, run_vital_checks, VITAL_CATEGORIES
from pole_qc.ocalc import run_ocalc_checks, make_template
from pole_qc.compare import load_prior, classify
from pole_qc.report import write_report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vital", nargs="?")
    ap.add_argument("--ocalc")
    ap.add_argument("--prior", help="previous round's QC workbook (needs a QC_Findings sheet)")
    ap.add_argument("--rules", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules", "mge.json"))
    ap.add_argument("--sheet", default="Sheet1")
    ap.add_argument("-o", "--out")
    ap.add_argument("--make-ocalc-template")
    a = ap.parse_args()
    if a.make_ocalc_template:
        make_template(a.make_ocalc_template)
        return print("wrote", a.make_ocalc_template)
    if not a.vital:
        ap.error("VITAL.xlsx required")
    rules = json.load(open(a.rules))
    poles = load_vital(a.vital, a.sheet)
    findings = run_vital_checks(poles, rules)
    missing = []
    if a.ocalc:
        of, missing, extra = run_ocalc_checks(poles, a.ocalc, rules)
        if extra:
            print('O-Calc poles not in Vital:', ', '.join(extra))
        findings += of
    status, fixed = None, []
    if a.prior:
        prior = load_prior(a.prior)
        if not a.ocalc:   # only close out what this run actually re-checked
            prior = [p for p in prior if p[1] in VITAL_CATEGORIES]
        status, fixed = classify(prior, findings)
    out = a.out or os.path.splitext(a.vital)[0] + "_QC.xlsx"
    write_report(a.vital, out, poles, findings, rules, a.sheet, status, missing, fixed)
    print(f"{len(poles)} poles, {len(findings)} findings on {len({f.item for f in findings})} poles -> {out}")
    for c, n in Counter(f.category for f in findings).most_common():
        print(f"  {n:4d}  {c}")
    if status:
        print("Closure vs prior:", dict(Counter(status.values())), "| Fixed:", len(fixed))
    if a.prior is None and not a.ocalc:
        print("(Vital-only run: O-Calc cross-checks skipped; pass --ocalc)")
    if missing:
        print("No O-Calc data for items:", ", ".join(missing))


if __name__ == "__main__":
    main()
