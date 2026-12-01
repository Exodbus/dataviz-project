"""Horizontal filter bar: applied in one go (form), kept in the session and in the URL.

Filters: region, data/AI roles, experience, period (2026, 2025 or 2025 → 2026 comparison)
and whether to show other developers as a comparison group.

Why the session as well as the URL: when you change page with the top navigation,
Streamlit starts again from a URL without parameters. The filters are then read back from st.session_state
and written again into the URL, so that a view can be shared by a link on every page.
"""

from __future__ import annotations

import streamlit as st

from so_ece.population import COMPARE, EXP_BANDS, PERIODS, REGIONS, Filters, data_groups

URL_KEYS = ("region", "role", "exp", "period", "others")
SESSION_KEY = "filters"


def _from_url() -> Filters:
    qp = st.query_params
    region = qp.get("region", "Europe")
    region = region if region in REGIONS else "Europe"
    groups = tuple(g for g in qp.get_all("role") if g in data_groups())
    exp = tuple(e for e in qp.get_all("exp") if e in EXP_BANDS)
    period = qp.get("period", COMPARE)
    period = period if period in PERIODS else COMPARE
    others = qp.get("others", "1") != "0"
    return Filters(region, groups, exp, period, others)


def _to_url(f: Filters) -> None:
    st.query_params.from_dict(
        {
            "region": f.region,
            "role": list(f.groups),
            "exp": list(f.exp_bands),
            "period": f.period,
            "others": "1" if f.others else "0",
        }
    )


def current_filters() -> Filters:
    """Current filters. A link with parameters wins; otherwise the session filters are used."""
    if any(k in st.query_params for k in URL_KEYS):
        f = _from_url()
    else:
        f = st.session_state.get(SESSION_KEY, Filters())
        _to_url(f)
    st.session_state[SESSION_KEY] = f
    return f


def filter_bar(key: str = "filters_form") -> Filters:
    cur = current_filters()
    with st.form(key, border=True):
        r1c1, r1c2, r1c3 = st.columns([1.1, 2.6, 2.3], vertical_alignment="bottom")
        region = r1c1.segmented_control("Region", REGIONS, default=cur.region)
        groups = r1c2.multiselect("Data/AI roles", data_groups(), default=list(cur.groups),
                                  placeholder="All data/AI profiles")
        exp = r1c3.pills("Professional experience", EXP_BANDS, default=list(cur.exp_bands), selection_mode="multi")
        r2c1, r2c2, r2c3 = st.columns([2.2, 2.6, 1.2], vertical_alignment="bottom")
        period = r2c1.segmented_control("Period", PERIODS, default=cur.period)
        others = r2c2.toggle("Compare with other developers", value=cur.others,
                             help="Shows other developers from the same region with the same experience.")
        submitted = r2c3.form_submit_button("Apply", type="primary", width="stretch")
    if submitted:
        new = Filters(region or "Europe", tuple(groups), tuple(exp), period or COMPARE, others)
        st.session_state[SESSION_KEY] = new
        _to_url(new)
        st.rerun()
    return cur
