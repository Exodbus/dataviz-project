"""Axe 5 : Métiers visés. Quels rôles utilisent quelles technologies, part de juniors."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe5_metiers import carte, experience, experience_par_role, parts_par_role
from so_ece.catalog import HOME_ITEMS
from so_ece.labels import HIDDEN, pct, sample_status
from ui_axis import header
from ui_charts import MAIN
from ui_components import population
from ui_data import other_devs, profiles_for

f = header(
    "5. Target jobs",
    "Which jobs use which technologies, and how much room is there for juniors?",
    "axis-5",
    "Paul",
)
st.warning(
    "Per role and per question, European sample sizes range from 28 to 134 respondents: "
    "almost everything is below 100 (warning), some figures below 30 (hidden). "
    "DBAs (27 in Europe) are grouped with data engineers. "
    "No salaries: the numbers per role are too small for a reliable median salary.",
    icon=":material/info:",
)
df = profiles_for(f.level_year, f)

st.subheader(f"Technologies by role ({f.level_year})")
technos = [techno for _, _, techno, _ in HOME_ITEMS]
choix = st.multiselect("Technologies shown", technos, default=technos, key="axe5_technos")
parts, effectifs = carte(parts_par_role(df, [i for i in HOME_ITEMS if i[2] in choix]))
if parts.empty:
    st.info("Nothing to show: pick at least one technology, or widen the filters.")
else:
    fig = go.Figure(
        go.Heatmap(
            z=parts.values, x=list(parts.columns), y=list(parts.index),
            zmin=0, zmax=100, colorscale=[[0, "white"], [1, MAIN]],
            text=[[pct(v, 0) for v in ligne] for ligne in parts.values], texttemplate="%{text}",
            hovertext=[
                [f"{role} · {techno}<br>{pct(parts.loc[role, techno])} (n = {effectifs.loc[role, techno]})"
                 for techno in parts.columns]
                for role in parts.index
            ],
            hoverinfo="text", colorbar=dict(title="%"),
        )
    )
    fig.update_layout(
        height=45 * len(parts) + 140,
        margin=dict(l=10, r=10, t=10, b=10),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig)
    st.caption(
        "Share of respondents to each question, within each role. "
        "\"—\": fewer than 30 respondents. The n of each cell is shown on hover."
    )
population(len(df), f.level_year, f.describe())


def bloc_experience(titre: str, e: dict, who: str) -> None:
    with st.container(border=True):
        st.markdown(f"**{titre}**")
        masque = sample_status(e["n"]) == HIDDEN
        c1, c2 = st.columns(2)
        c1.metric("5 years of experience or less", "—" if masque else pct(e["juniors"]))
        c2.metric("Median experience", "—" if masque else f"{e['mediane']:.0f} years")
        population(e["n"], f.level_year, who)


st.subheader(f"Experience ({f.level_year})")
if f.exp_bands:
    st.info("This view compares experience levels: remove the \"Professional experience\" filter.")
else:
    col1, col2 = st.columns(2)
    with col1:
        bloc_experience("Data/AI profiles", experience(df), f.describe())
    if f.others:
        with col2:
            bloc_experience("Other developers", experience(other_devs(f.level_year, f)),
                            f"other developers · {f.region}")

    t = experience_par_role(df)
    if not t.empty:
        statut = t["n"].map(sample_status)
        st.dataframe(
            pd.DataFrame({
                "Respondents": t["n"],
                "5 years or less": [pct(v) if s != HIDDEN else "—" for v, s in zip(t["juniors"], statut)],
                "Median": [f"{v:.0f} years" if s != HIDDEN else "—" for v, s in zip(t["mediane"], statut)],
                "Status": statut,
            }),
            width="stretch",
        )
        population(int(t["n"].sum()), f.level_year, f.describe())