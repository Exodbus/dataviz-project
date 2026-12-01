"""Display formats and the "population under every number" rule."""

from __future__ import annotations

import math

MIN_SHOW = 30  # below: hidden
MIN_SAFE = 100  # below: shown with a warning

# Values returned by sample_status(): compare against these constants, never against a literal string.
HIDDEN = "hidden"
WARNING = "warning"
OK = "ok"


def pct(x: float, digits: int = 1) -> str:
    if x is None or math.isnan(x):
        return "—"
    return f"{x:.{digits}f}%"


def points(x: float, digits: int = 1) -> str:
    if x is None or math.isnan(x):
        return "—"
    sign = "+" if x > 0 else ("−" if x < 0 else "")
    return f"{sign}{abs(x):.{digits}f} pt"


def delta(x: float, digits: int = 1) -> str:
    """Delta for st.metric: ASCII minus sign first, so Streamlit colours a drop in red."""
    return f"{x:+.{digits}f} pt"


def thousands(n: int) -> str:
    return f"{n:,}"


def population_label(n: int, year: int | str, population: str) -> str:
    return f"n = {thousands(n)} · {year} · {population} · volunteer respondents to the Stack Overflow survey"


def sample_status(n: int) -> str:
    if n < MIN_SHOW:
        return HIDDEN
    if n < MIN_SAFE:
        return WARNING
    return OK
