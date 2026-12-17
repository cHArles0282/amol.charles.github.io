"""Synthetic checks for the midspan and guy-failure helpers (no client data)."""
from pole_qc.guyfail import _vec, _adiff, diagnose


def test_vector_sum():
    mag, d = _vec([(1000, 0), (1000, 180), (500, 90)])
    assert round(mag) == 500 and round(d) == 90
    assert _adiff(350, 10) == 20


def _pole():
    w = lambda owner, kind, h, ang, t: dict(kind=kind, desc="Secondary" if kind == "pwr" else "Fiber", owner=owner, h=h,
                                            sag=1.0, span=150, angle=ang, tension=t)
    return dict(length_class="45/3", structure="Dead End", status="Guy Wires Inadequate", max_util=(180.0, 25.0, 0.0),
                system=None,
                wires=[w("MG&E", "pwr", 35, 180, 3000), w("MG&E", "pwr", 33, 180, 1500), w("TDS", "comm", 24, 0, 900)],
                components=[dict(name="EHS 3/8 (Down)", nominal=None, max=150.0)],
                guys=[dict(wire="EHS 3/8", type="Down", owner="MG&E", attach=34.0, lead=10.0, angle=180.0, rated=15400,
                           allowable=13860, loaded=0, applied=0),
                      dict(wire="EHS 3/8", type="Down", owner="TDS", attach=24.0, lead=10.0, angle=0.0, rated=15400,
                           allowable=13860, loaded=20000, applied=18000)],
                anchors=[])


def test_slack_guy_found():
    text = diagnose("TEST-1", _pole())
    assert "same side as the pull - slack" in text
    assert "MG&E down guys lead to 180.0 deg" in text
    assert "Model check first" in text
