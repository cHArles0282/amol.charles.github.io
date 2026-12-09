"""Round-over-round closure: classify every prior finding against the new run."""
import re

import openpyxl


def _norm(t):
    return re.sub(r"\s+", " ", str(t or "")).strip().upper()


def load_prior(path):
    ws = openpyxl.load_workbook(path, data_only=True)["QC_Findings"]
    return [(str(r[1]), r[3], r[4]) for r in ws.iter_rows(min_row=2, values_only=True) if r[3]]


def classify(prior, new_findings):
    """Returns {(item, category, text): status} for every new finding and a list of prior-only rows.

    Still open        same item + category + text
    Changed (open)    same item + category, text differs (value moved but still a finding)
    New               item + category not in the prior round
    Fixed             in prior, no longer present (returned in `fixed`)
    """
    pk = {(i, c, _norm(t)) for i, c, t in prior}
    pic = {(i, c) for i, c, _ in prior}
    status = {}
    for f in new_findings:
        k = (f.item, f.category, f.text)
        if (f.item, f.category, _norm(f.text)) in pk:
            status[k] = "Still open"
        elif (f.item, f.category) in pic:
            status[k] = "Changed (still open)"
        else:
            status[k] = "New"
    nic = {(f.item, f.category) for f in new_findings}
    fixed = [(i, c, t) for i, c, t in prior if (i, c) not in nic]
    return status, fixed
