"""Feet/inches parsing and formatting. All heights are held as inches (float)."""
import re

_FT_IN = re.compile(r"""(\d+)\s*'\s*-?\s*(\d+(?:\.\d+)?)?\s*"?""")


def parse_ft_in(text):
    """"18' 4\"" / "16'-0\"" / "17'" -> inches, or None."""
    if text is None:
        return None
    m = _FT_IN.search(str(text))
    if not m:
        return None
    return int(m.group(1)) * 12 + (float(m.group(2)) if m.group(2) else 0.0)


def fmt(inches):
    if inches is None:
        return "?"
    i = int(round(inches))
    return f"{i // 12}' {i % 12}\""
