"""Shared template for the axis pages: header, filters, and a first starter view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from so_ece.analysis.multi import shares_table
from so_ece.harmonise import warnings_for
from so_ece.labels import HIDDEN, sample_status
from so_ece.population import Filters
from ui_charts import grouped_shares
from ui_components import harmonisation_warnings, population
from ui_data import other_devs, profiles_for
from ui_filters import filter_bar


def header(title: str, question: str, branch: str = "", owner: str = "") -> Filters:
    """Page title, the ECE question, then the filter bar.

    `branch` and `owner` are kept so existing pages do not break; they are no longer displayed.
    """
    st.title(title)
    st.markdown(f"**ECE question:** {question}")
    return filter_bar()


def series_for(f: Filters, column: str) -> list[tuple[str, pd.DataFrame, int, str]]:
    """Series to display for the current filters: (name, population, year, description).

    Data/AI profiles for each year of the period, then other developers
    for the year of the levels if the option is on. A year is skipped if the question does not exist in it.
    """
    out = []
    for year in sorted(f.years, reverse=True):
        df = profiles_for(year, f)
        if column in df.columns:
            out.append((f"Data/AI profiles {year}", df, year, f.describe()))
    if f.others:
        df = other_devs(f.level_year, f)
        if column in df.columns:
            out.append((f"Other developers {f.level_year}", df, f.level_year, f"other developers · {f.region}"))
    return out


def starter_view(f: Filters, column: str, subtitle: str) -> None:
    """Starter view: ranking of the answers to a question, with the population of each series."""
    st.subheader(subtitle)
    available = series_for(f, column)
    if not available:
        st.info(f"This question does not exist in the {f.level_year} survey.", icon=":material/info:")
        return
    parts, captions = [], []
    for name, df, year, who in available:
        t = shares_table(df, column)
        n = int(t["n"].iloc[0]) if len(t) else 0
        captions.append((n, year, who))
        if sample_status(n) != HIDDEN:
            parts.append(t.assign(series=name))
    if f.compare and not any(y == 2025 for _, y, _ in captions):
        st.caption("This question does not exist in the 2025 survey: only 2026 is shown.")
    if not parts:
        st.warning("Fewer than 30 respondents with these filters: view hidden.")
    else:
        st.plotly_chart(grouped_shares(pd.concat(parts)))
    for n, year, who in captions:
        population(n, year, who)
    if f.compare:
        harmonisation_warnings(warnings_for(column))
