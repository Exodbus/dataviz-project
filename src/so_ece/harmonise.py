"""2025 -> 2026 harmonisation, driven by data/harmonisation.csv.

Every mapping between the two years is written in that file, never hard-coded:
the jury can read the table, and the app shows the warnings it contains.
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from .analysis.multi import split_multi
from .paths import DATA_DIR

MULTI_SEP = ";"


@lru_cache(maxsize=1)
def harmonisation_table() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "harmonisation.csv", dtype=str).fillna("")


def harmonise(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Renames the columns and answer labels of one year to the 2026 vocabulary."""
    table = harmonisation_table()
    rows = table[table["year"] == str(year)]
    out = df.copy()

    renames = rows[rows["kind"] == "column"]
    out = out.rename(columns=dict(zip(renames["column"], renames["target"])))

    values = rows[rows["kind"] == "value"]
    for col, group in values.groupby("column"):
        if col not in out.columns:
            continue
        mapping = dict(zip(group["source"], group["target"]))
        out[col] = out[col].map(
            lambda cell: cell
            if not isinstance(cell, str)
            else MULTI_SEP.join(mapping.get(item, item) for item in split_multi(cell))
        )
    out["year"] = year
    return out


def warnings_for(column: str, item: str | None = None) -> list[str]:
    """Warnings to show for a column (and optionally one specific answer)."""
    table = harmonisation_table()
    notes = []
    for _, row in table[table["column"] == column].iterrows():
        if not row["note"].startswith("warning:"):
            continue
        if row["kind"] == "value" and item is not None and row["target"] != item:
            continue
        notes.append(row["note"].removeprefix("warning:"))
    return notes
