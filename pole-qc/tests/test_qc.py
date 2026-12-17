import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pole_qc.vital import load_vital, run_vital_checks
from pole_qc.ocalc import run_ocalc_checks, normalize_conductor
from pole_qc.units import parse_ft_in, fmt
from tests.make_fixture import build

RULES = json.load(open(os.path.join(os.path.dirname(HERE), "rules", "mge.json")))


def test_units():
    assert parse_ft_in("18' 4\"") == 220 and parse_ft_in("16'-0\"") == 192 and fmt(220) == "18' 4\""


def test_conductors():
    assert normalize_conductor("AAC4/0AWG7") == "4/0AL" and normalize_conductor("TRIPLEX2AWG") == "2TRI"


def test_ocalc_checks_fire(tmp_path):
    vital = os.environ.get("VITAL_SAMPLE")
    if not vital:
        import pytest
        pytest.skip("set VITAL_SAMPLE to a Vital xlsx (needs item 037 = 18G2-J3)")
    poles = [p for p in load_vital(vital) if p.item == "037"]
    fx = str(tmp_path / "oc.xlsx"); build(fx)
    f, _, _ = run_ocalc_checks(poles, fx, RULES)
    cats = {x.category for x in f}
    for c in ["POLE SIZE MISMATCH", "TDS HOA MISMATCH WITH LOADING", "COMM HOA MISMATCH WITH LOADING",
              "NEW GUY/ANCHOR NOT IN MR", "TDS GUY SIZE", "FOREIGN GUY ON MG&E ANCHOR (MG&E F5)",
              "CONDUCTOR TENSION (MG&E A1 / NESC TABLE)", "CONDUCTOR TENSION (NOT IN MG&E TABLE)",
              "BUCKLING CONSTANT (MG&E A3)", "VERIFY SETTING DEPTH / AGL HEIGHT",
              "CLEARANCE IN LOADING (MG&E 4b/4c)", "BOLT HOLE SPACING (MG&E 8\"/4\")",
              "COMMS NOT SAME SIDE (MG&E A9)"]:
        assert c in cats, f"{c} did not fire: {sorted(cats)}"
