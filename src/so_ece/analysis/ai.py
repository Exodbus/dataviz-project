"""Indicators on AI use (axis 4 "AI in everyday work")."""

from __future__ import annotations

import pandas as pd

NO_AI_2026 = "I don’t use AI tools"  # typographic apostrophe, as in the 2026 file
GOOD_COMPLEX = ("Good, but not great at handling complex tasks", "Very well at handling complex tasks")


def uses_ai(df: pd.DataFrame) -> pd.Series:
    """Boolean per respondent who answered AISelect. The question differs between 2025 and 2026."""
    answers = df["AISelect"].dropna()
    year = int(df["year"].iloc[0]) if len(df) else 2026
    if year == 2025:
        return answers.str.startswith("Yes")
    return answers != NO_AI_2026


def share_uses_ai(df: pd.DataFrame) -> tuple[float, int]:
    s = uses_ai(df)
    return (float(s.mean() * 100), len(s)) if len(s) else (float("nan"), 0)


def complex_good_share(df: pd.DataFrame) -> tuple[float, int]:
    """Share of AI users who rate it good at complex tasks.

    In 2026 the question is only asked to AI users; in 2025 it was asked to everyone.
    2025 is therefore limited to AI users, so that comparable populations are compared.
    """
    sub = df
    if len(df) and int(df["year"].iloc[0]) == 2025:
        users = uses_ai(df)
        sub = df.loc[users[users].index]
    answers = sub["AIComplex"].dropna()
    if not len(answers):
        return float("nan"), 0
    return float(answers.isin(GOOD_COMPLEX).mean() * 100), len(answers)
