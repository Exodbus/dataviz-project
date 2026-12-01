"""Home page table.

For each tracked technology: share of users in 2025 and 2026 among data/AI profiles,
difference with its 95 % interval, wanted and admired share for each year,
and the same change among other developers (control group).

The control group separates a real trend among data/AI profiles from a mere change of sample
between the two editions of the survey (49,191 respondents in 2025, 30,903 in 2026).
We compute the net difference = difference for data/AI profiles − difference for other developers,
with its 95 % interval: a change is called "specific to data/AI profiles" only if this net
difference is itself significant.
"""

from __future__ import annotations

import math

import pandas as pd

from ..catalog import HOME_ITEMS, WANT_COLUMN
from .compare import compare_items
from .multi import admired, has_item


def share_want(df: pd.DataFrame, have_col: str, item: str) -> tuple[float, int]:
    """Share who want to work with `item` next year, among respondents to the "used" question."""
    base = df[df[have_col].notna()]
    if not len(base):
        return float("nan"), 0
    wants = has_item(base[WANT_COLUMN[have_col]].dropna(), item).sum()
    return float(wants / len(base) * 100), len(base)


def net_ci(ci: float, o_ci: float) -> float:
    """95 % interval of the net difference (independent samples: the variances add up)."""
    return math.sqrt(ci**2 + o_ci**2)


def relative_change(a: float, b: float) -> float:
    """Change relative to the starting usage (in %), NaN if the starting usage is zero."""
    return (b / a - 1) * 100 if a else float("nan")


def trend_reading(sig: bool, diff: float, o_sig: bool, o_diff: float, net: float, net_margin: float) -> str:
    """One-phrase reading of the change among data/AI profiles, compared with the control group."""
    if not sig:
        return "Within the margin of error"
    if abs(net) <= net_margin:
        return "Also among other devs (general trend or sample effect)"
    if o_sig and (diff > 0) == (o_diff > 0):
        return "Stronger among data/AI profiles"
    return "Specific to data/AI profiles"


def home_table(d25: pd.DataFrame, d26: pd.DataFrame, o25: pd.DataFrame, o26: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, item, label, category in HOME_ITEMS:
        r = compare_items(d25, d26, col, [item]).iloc[0].to_dict()
        o = compare_items(o25, o26, col, [item]).iloc[0]
        want = WANT_COLUMN[col]
        r.update(
            column=col,
            label=label,
            category=category,
            wanted_a=share_want(d25, col, item)[0],
            wanted_b=share_want(d26, col, item)[0],
            admired_a=admired(d25, col, want, item)[0],
            admired_b=admired(d26, col, want, item)[0],
            n_users_b=admired(d26, col, want, item)[1],
            o_share_a=o["share_a"],
            o_n_a=o["n_a"],
            o_share_b=o["share_b"],
            o_n_b=o["n_b"],
            o_diff=o["diff"],
            o_ci=o["ci"],
            o_significant=o["significant"],
        )
        r["net_diff"] = r["diff"] - r["o_diff"]
        r["net_ci"] = net_ci(r["ci"], r["o_ci"])
        r["net_significant"] = abs(r["net_diff"]) > r["net_ci"]
        r["rel"] = relative_change(r["share_a"], r["share_b"])
        r["o_rel"] = relative_change(r["o_share_a"], r["o_share_b"])
        r["reading"] = trend_reading(
            r["significant"], r["diff"], r["o_significant"], r["o_diff"], r["net_diff"], r["net_ci"]
        )
        rows.append(r)
    return pd.DataFrame(rows)


def strongest(t: pd.DataFrame, direction: str) -> pd.Series | None:
    """Strongest significant rise (direction='up') or drop ('down'), or None."""
    sig = t[t["significant"]]
    sig = sig[sig["diff"] > 0] if direction == "up" else sig[sig["diff"] < 0]
    if sig.empty:
        return None
    return sig.loc[sig["diff"].idxmax()] if direction == "up" else sig.loc[sig["diff"].idxmin()]
