"""Shared display blocks: population under every number, warnings, indicators."""

from __future__ import annotations

import streamlit as st

from so_ece.labels import HIDDEN, WARNING, pct, population_label, sample_status


def population(n: int, year: int | str, who: str) -> None:
    """Call under every number or chart: n, year, population, volunteers."""
    st.caption(population_label(n, year, who))
    status = sample_status(n)
    if status == WARNING:
        st.caption(":orange[:material/warning: Fewer than 100 respondents: interpret with caution.]")
    elif status == HIDDEN:
        st.caption(":red[:material/visibility_off: Fewer than 30 respondents: figure hidden.]")


def harmonisation_warnings(notes: list[str]) -> None:
    for note in notes:
        st.warning(note, icon=":material/compare_arrows:")


def kpi(label: str, value: float, n: int, year: int | str, who: str, help: str | None = None) -> None:
    """Indicator with its population; hidden below 30 respondents."""
    with st.container(border=True):
        shown = pct(value) if sample_status(n) != HIDDEN else "—"
        st.metric(label, shown, help=help)
        population(n, year, who)
