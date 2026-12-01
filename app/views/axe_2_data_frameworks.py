"""Axis 2: Data Frameworks. Cloud, containers, Python tooling and notebooks.

This page computes nothing: the numbers come from so_ece.analysis.axe2_frameworks.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe2_frameworks import (
    GROUPS,
    NOT_IN_SURVEY,
    TOOLS,
    compare_populations,
    evolution,
    jupyter,
    new_in_2026,
    tool_shares,
)
from so_ece.harmonise import warnings_for
from so_ece.labels import delta, pct, points, sample_status
from ui_axis import header
from ui_charts import MAIN, grouped_shares
from ui_components import harmonisation_warnings, kpi, population
from ui_data import other_devs, profiles_for

GREY = "#BDB7AC"
HIDDEN = "masqué"  # value returned by labels.sample_status() under 30 respondents

f = header(
    "2. Data Frameworks",
    "Which platforms and which tooling should be taught (cloud, containers, uv, conda, notebooks)?",
    "axis-2",
    "Erwan",
)

year = f.level_year
data = profiles_for(year, f)
others = other_devs(year, f) if f.others else None
data25, data26 = profiles_for(2025, f), profiles_for(2026, f)
who_others = f"autres développeurs · {f.region}"

# Filters of the axis. The counter in the key is used by the Reset button.
if "axis2_version" not in st.session_state:
    st.session_state.axis2_version = 0


def reset_filters():
    st.session_state.axis2_version += 1


v = st.session_state.axis2_version
with st.container(border=True):
    c1, c2, c3 = st.columns([1.6, 3, 1], vertical_alignment="bottom")
    group = c1.radio("Tool group", list(GROUPS), horizontal=True, key=f"axis2_group_{v}")
    tools = c2.multiselect("Tools shown", GROUPS[group], default=GROUPS[group], key=f"axis2_tools_{v}_{group}",
                           placeholder="Pick at least one tool")
    c3.button("Reset", on_click=reset_filters, width="stretch")

# In 2025, uv and Conda were not offered: they are removed
if year == 2025:
    missing = new_in_2026(data25, tools)
    if missing:
        st.info(f"{', '.join(missing)}: not offered in the 2025 survey, so not shown for this year.")
    tools = [t for t in tools if t not in missing]

# Indicators
py = tool_shares(data, GROUPS["Python tooling"]).set_index("tool")
cloud = tool_shares(data, GROUPS["Cloud"])
k1, k2, k3 = st.columns(3)
with k1:
    if "uv" in py.index and year == 2026:
        kpi("Use uv", py.loc["uv", "share"], int(py.loc["uv", "n"]), year, f.describe())
    else:
        kpi("Use pip", py.loc["pip", "share"], int(py.loc["pip", "n"]), year, f.describe())
with k2:
    with st.container(border=True):
        j = jupyter(data25, data26)
        hidden = min(j["n_a"], j["n_b"]) < 30
        st.metric("Jupyter, 2025 to 2026", "—" if hidden else pct(j["share_b"]),
                  delta=None if hidden else delta(j["diff"]),
                  help="Share of respondents to the editors question. Gap in points between 2025 and 2026.")
        population(int(j["n_a"]), 2025, f.describe())
        population(int(j["n_b"]), 2026, f.describe())
with k3:
    first = cloud.iloc[0]
    title = f"Top cloud: {first['tool']}" if sample_status(int(first["n"])) != HIDDEN else "Top cloud"
    kpi(title, first["share"], int(first["n"]), year, f.describe())

finding, explore, raw = st.tabs(["The finding", "Explore", "Data"])

# The finding: Python tooling, data profiles next to other developers
with finding:
    if year == 2025:
        st.info("uv and Conda are not in the 2025 survey: pick the 2026 period to see this finding.")
    elif others is None:
        st.info("Turn on the comparison with other developers to see this finding.")
    else:
        t = compare_populations(data, others, GROUPS["Python tooling"]).set_index("tool")
        n_data, n_others = int(t["n_data"].iloc[0]), int(t["n_others"].iloc[0])
        if sample_status(n_data) == HIDDEN:
            st.warning("Fewer than 30 data profiles answered with these filters: chart hidden.")
        else:
            st.subheader(f"uv: {pct(t.loc['uv', 'share_data'])} of data profiles, "
                         f"against {pct(t.loc['uv', 'share_others'])} of other developers")
            order = t.sort_values("share_data").index
            fig = go.Figure()
            fig.add_bar(y=order, x=t.loc[order, "share_others"], orientation="h", name="Other developers",
                        marker_color=GREY, text=[pct(x) for x in t.loc[order, "share_others"]], textposition="outside")
            fig.add_bar(y=order, x=t.loc[order, "share_data"], orientation="h", name="Data/AI profiles",
                        marker_color=MAIN, text=[pct(x) for x in t.loc[order, "share_data"]], textposition="outside")
            fig.update_layout(barmode="group", height=330, margin=dict(l=10, r=10, t=10, b=30),
                              xaxis=dict(title="% of respondents to the question", range=[0, 100], showgrid=False),
                              legend=dict(orientation="h", y=1.08, x=0, traceorder="reversed"))
            st.plotly_chart(fig)
            population(n_data, year, f.describe())
            population(n_others, year, who_others)
            st.caption("uv and Conda were not offered in 2025: the two populations are compared in the same year, "
                       "not over time.")

    st.subheader("What the survey does not say")
    st.info(f"{', '.join(NOT_IN_SURVEY)} are not in the questionnaire: the app cannot say anything about them.",
            icon=":material/help:")

# Explore: the group picked by the reader
with explore:
    if not tools:
        st.info("Pick at least one tool.")
    else:
        st.subheader(f"{group}: share of respondents using each tool ({year})")
        series = [(f"Data/AI profiles {year}", data, f.describe())]
        if others is not None:
            series.append((f"Other developers {year}", others, who_others))
        long = []
        for name, df, who in series:
            s = tool_shares(df, tools)
            if sample_status(int(s["n"].iloc[0])) != HIDDEN:
                long.append(s.rename(columns={"tool": "item"}).assign(series=name))
        if long:
            st.plotly_chart(grouped_shares(pd.concat(long)))
        else:
            st.warning("Fewer than 30 respondents with these filters: chart hidden.")
        for name, df, who in series:
            population(int(tool_shares(df, tools)["n"].iloc[0]), year, who)

        if f.compare:
            st.subheader(f"{group}: change between 2025 and 2026, data/AI profiles")
            evo = evolution(data25, data26, tools)
            new = new_in_2026(data25, tools)
            if new:
                st.caption(f"No trend for {', '.join(new)}: not offered in 2025.")
            if not evo.empty:
                if min(evo["n_a"].iloc[0], evo["n_b"].iloc[0]) < 30:
                    st.warning("Fewer than 30 respondents in one of the two years: change hidden.")
                else:
                    st.dataframe(
                        pd.DataFrame({
                            "Tool": evo["item"],
                            "2025": evo["share_a"].map(pct),
                            "2026": evo["share_b"].map(pct),
                            "Gap": evo["diff"].map(points),
                            "Margin (95%)": evo["ci"].map(lambda x: f"± {x:.1f}".replace(".", ",")),
                            "Reading": [
                                "wording changed, see the warning" if warnings_for(TOOLS, t)
                                else ("real change" if sig else "within the margin")
                                for t, sig in zip(evo["item"], evo["significant"])
                            ],
                        }),
                        hide_index=True, width="stretch",
                    )
                    population(int(evo["n_a"].iloc[0]), 2025, f.describe())
                    population(int(evo["n_b"].iloc[0]), 2026, f.describe())
                    for t in evo["item"]:
                        harmonisation_warnings(warnings_for(TOOLS, t))

        st.subheader("Editors: Jupyter between 2025 and 2026")
        j = jupyter(data25, data26)
        if min(j["n_a"], j["n_b"]) < 30:
            st.warning("Fewer than 30 respondents in one of the two years: hidden.")
        else:
            reading = "real change" if j["significant"] else "within the margin"
            margin = f"{j['ci']:.1f}".replace(".", ",")
            st.markdown(f"Jupyter goes from **{pct(j['share_a'])}** in 2025 to **{pct(j['share_b'])}** in 2026 "
                        f"({points(j['diff'])}, margin ± {margin} pt: {reading}).")
            population(int(j["n_a"]), 2025, f.describe())
            population(int(j["n_b"]), 2026, f.describe())

# Data: the numbers behind the charts
with raw:
    table = tool_shares(data, tools) if tools else pd.DataFrame(columns=["tool", "share", "n"])
    st.dataframe(
        pd.DataFrame({
            "Tool": table["tool"],
            f"Data/AI profiles {year}": table["share"].map(pct),
            "Respondents": table["n"],
            "Status": table["n"].map(sample_status),
        }),
        hide_index=True, width="stretch",
    )
    if len(table):
        population(int(table["n"].iloc[0]), year, f.describe())
