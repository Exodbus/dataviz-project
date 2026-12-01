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
    "5. Métiers visés",
    "Quels métiers utilisent quelles technologies, et quelle place pour les juniors ?",
    "axis-5",
    "Paul",
)
st.warning(
    "Par rôle et par question, les effectifs européens vont de 28 à 134 répondants : "
    "presque tout passe sous 100 (avertissement), certains chiffres sous 30 (masqués). "
    "Les DBA (27 en Europe) sont regroupés avec les data engineers. "
    "Pas de salaires : les effectifs par rôle sont trop faibles pour un salaire médian fiable.",    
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


def bloc_experience(titre: str, e: dict, who: str) -> None:
    with st.container(border=True):
        st.markdown(f"**{titre}**")
        masque = sample_status(e["n"]) == HIDDEN
        c1, c2 = st.columns(2)
        c1.metric("5 ans d'expérience ou moins", "—" if masque else pct(e["juniors"]))
        c2.metric("Expérience médiane", "—" if masque else f"{e['mediane']:.0f} ans")
        population(e["n"], f.level_year, who)


st.subheader(f"Expérience ({f.level_year})")
if f.exp_bands:
    st.info("Cette vue compare les niveaux d'expérience : retirez le filtre « Expérience professionnelle ».")
else:
    col1, col2 = st.columns(2)
    with col1:
        bloc_experience("Profils data/IA", experience(df), f.describe())
    if f.others:
        with col2:
            bloc_experience("Autres développeurs", experience(other_devs(f.level_year, f)),
                            f"autres développeurs · {f.region}")

    t = experience_par_role(df)
    if not t.empty:
        statut = t["n"].map(sample_status)
        st.dataframe(
            pd.DataFrame({
                "Répondants": t["n"],
                "5 ans ou moins": [pct(v) if s != HIDDEN else "—" for v, s in zip(t["juniors"], statut)],
                "Médiane": [f"{v:.0f} ans" if s != HIDDEN else "—" for v, s in zip(t["mediane"], statut)],
                "Statut": statut,
            }),
            width="stretch",
        )
        population(int(t["n"].sum()), f.level_year, f.describe())