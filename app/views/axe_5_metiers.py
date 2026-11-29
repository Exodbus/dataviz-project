"""Axe 5 : Métiers visés. Quels rôles utilisent quelles technologies, part de juniors."""

import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe5_metiers import carte, parts_par_role
from so_ece.catalog import HOME_ITEMS
from so_ece.labels import pct
from ui_axis import header
from ui_charts import MAIN
from ui_components import population
from ui_data import profiles_for

f = header(
    "5. Métiers visés",
    "Quels métiers utilisent quelles technologies, et quelle place pour les juniors ?",
    "axis-5",
    "Paul",
)
st.warning(
    "Par rôle et par question, les effectifs européens vont de 28 à 134 répondants : "
    "presque tout passe sous 100 (avertissement), certains chiffres sous 30 (masqués). "
    "Les DBA (27 en Europe) sont regroupés avec les data engineers.",
    icon=":material/info:",
)
df = profiles_for(f.level_year, f)

st.subheader(f"Technos par rôle ({f.level_year})")
technos = [techno for _, _, techno, _ in HOME_ITEMS]
choix = st.multiselect("Technos affichées", technos, default=technos, key="axe5_technos")
parts, effectifs = carte(parts_par_role(df, [i for i in HOME_ITEMS if i[2] in choix]))
if parts.empty:
    st.info("Aucune case à afficher : choisissez au moins une techno, ou élargissez les filtres.")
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
        "Part des répondants à chaque question, dans chaque rôle. "
        "« — » : moins de 30 répondants. Le n de chaque case est au survol."
    )
population(len(df), f.level_year, f.describe())