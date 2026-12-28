"""One entry point for the whole QC workflow.

  python qc.py first    VITAL.xlsx ANALYSIS.pdf [OUT.xlsx]           first QC round of an application
  python qc.py round    PREV_QC_checked.xlsx VITAL.xlsx ANALYSIS.pdf [OUT.xlsx]   next round (FIXED / STILL OPEN / NEW)
  ... add --katapult KATAPULT.xlsx to first/round to compare comm attachment counts/heights with a Katapult export or check sheet
  python qc.py midspan  VITAL.xlsx [ANALYSIS.pdf] [--items 019,169] [OUT.xlsx]   power-comm midspan fix list
  python qc.py guys     ANALYSIS.pdf [POLE_ID ...] [--out OUT.md]     why poles / guys / anchors fail + fixes
  python qc.py extract  ANALYSIS.pdf OUT.xlsx                          O-Calc report -> normalized workbook
  python qc.py feedback "App 05 item 112: COMM HOA flag is wrong because ..."   log a correction for training

ANALYSIS.pdf may also be the pdftotext .txt of the report, or (first/round) an already extracted .xlsx.
The first round uses templates/team_template.xlsx (or --template FILE) only for the team's sheet styles.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def _opt(args, name, default=None):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def _extract(src, work):
    if src.lower().endswith(".xlsx"):
        return src
    from pole_qc.extract_ocalc import parse_report, write_workbook
    d = parse_report(src)
    out = os.path.join(work, "ocalc_extract.xlsx")
    write_workbook(d, out)
    return out


def _out_name(vital, suffix):
    base, _ = os.path.splitext(vital)
    return base + suffix


def _team_round(prior, vital, analysis, out, first, katapult=None):
    with tempfile.TemporaryDirectory() as work:
        oc = _extract(analysis, work)
        cmd = [sys.executable, os.path.join(HERE, "team_round.py"), prior, vital, oc, out] + (["--first"] if first else []) \
            + (["--katapult", katapult] if katapult else [])
        r = subprocess.run(cmd)
        if r.returncode:
            sys.exit(r.returncode)
    print("QC file:", out)


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]
    kat = _opt(args, "--katapult")
    if cmd == "extract":
        with tempfile.TemporaryDirectory() as work:
            x = _extract(args[0], work)
            import shutil
            shutil.copy(x, args[1])
        print("O-Calc extract:", args[1])
    elif cmd == "first":
        tpl = _opt(args, "--template", os.path.join(HERE, "templates", "team_template.xlsx"))
        if not os.path.exists(tpl):
            sys.exit(f"Template not found: {tpl} - pass --template <any earlier team QC file>")
        vital, analysis = args[0], args[1]
        out = args[2] if len(args) > 2 else _out_name(vital, "_QC_checked.xlsx")
        _team_round(tpl, vital, analysis, out, True, kat)
    elif cmd == "round":
        prev, vital, analysis = args[:3]
        out = args[3] if len(args) > 3 else _out_name(vital, "_QC_checked.xlsx")
        _team_round(prev, vital, analysis, out, False, kat)
    elif cmd == "midspan":
        from pole_qc.vital import load_vital
        from pole_qc import midspan
        items = _opt(args, "--items")
        vital = args[0]
        rest = args[1:]
        analysis = next((a for a in rest if a.lower().endswith((".pdf", ".txt"))), None)
        out = next((a for a in rest if a.lower().endswith(".xlsx")), _out_name(vital, "_Midspan_30in_Fix_List.xlsx"))
        oc = None
        if analysis:
            from pole_qc.spans import load_report_text, pole_blocks, parse_pole
            oc = {k: parse_pole(v) for k, v in pole_blocks(load_report_text(analysis)).items()}
        res, rows = midspan.build(load_vital(vital), oc, items.split(",") if items else None)
        midspan.write(out, res, rows)
        for k in midspan.GROUPS:
            its = [r["item"] for r in res if r["group"] == k]
            print(f"{midspan.GROUPS[k]}: {', '.join(its) or '-'}")
        print("Midspan fix list:", out)
    elif cmd in ("guys", "failures"):
        from pole_qc.spans import load_report_text, pole_blocks, parse_pole
        from pole_qc.guyfail import diagnose, failures
        out = _opt(args, "--out")
        blocks = pole_blocks(load_report_text(args[0]))
        ids = args[1:] or [k for k, v in blocks.items() if failures(parse_pole(v))]
        text = "\n".join(diagnose(i, parse_pole(blocks[i])) if i in blocks else f"## {i}\n\nNot in the report.\n" for i in ids)
        if not ids:
            text = "No pole or guy-system component over 100% in this report.\n"
        if out:
            open(out, "w", encoding="utf-8").write(text)
            print("Diagnosis:", out)
        else:
            print(text)
    elif cmd == "feedback":
        import datetime
        log = os.path.join(HERE, "feedback", "FEEDBACK_LOG.md")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        new = not os.path.exists(log)
        with open(log, "a", encoding="utf-8") as fh:
            if new:
                fh.write("# Feedback log\n\n")
            fh.write(f"## {datetime.date.today().isoformat()} - OPEN\n{' '.join(args)}\n\n")
        print("Logged in", log, "- ask Claude (see CLAUDE.md) to apply the open feedback.")
    else:
        sys.exit(f"unknown command {cmd!r}\n{__doc__}")


if __name__ == "__main__":
    main(sys.argv[1:])
