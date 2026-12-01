"""Axe 1 : Advanced Data (SQL). Bases transactionnelles contre bases analytiques.

Pas de calcul ici, tout vient de src/so_ece/analysis/axe1_sql.py. La page récupère
les populations filtrées, dessine avec Plotly et ajoute les légendes.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe1_sql import (
    RELIABLE,
    analytical_share,
    compare_populations,
    evolution,
    used_vs_wanted,
)
from so_ece.labels import pct, sample_status
from ui_axis import header
from ui_charts import CONTROL, MAIN
from ui_components import kpi, population
from ui_data import other_devs, profiles_for

# couleurs de la page (MAIN et CONTROL viennent de ui_charts)
WANTED = "#e07b00"  # voulues
LIGHT = "#9cc0ee"   # 2025
USED = "#8a8a8a"    # utilisées

f = header(
    "1. Advanced Data (SQL)",
    "PostgreSQL suffit-il, ou faut-il enseigner le SQL analytique (DuckDB, Databricks SQL, BigQuery, Snowflake) ?",
    "axis-1",
    "Corentin",
)

# f = filtres choisis dans la barre (région, rôles, expérience, période)
# level_year : 2026, sauf si la période choisie est 2025
year = f.level_year
data = profiles_for(year, f)    # profils data/IA (en cache, cf. ui_data)
others = other_devs(year, f)    # groupe de contrôle : même région, même expérience
who_data = f.describe()
who_others = f"autres développeurs · {f.region}"


def dumbbell(t: pd.DataFrame, left: str, right: str, left_name: str, right_name: str,
             left_color: str, right_color: str, hover: list[str]) -> go.Figure:
    """Dot plot (deux points par base reliés par un trait), utilisé pour les 3 graphiques.

    left / right : colonnes de t mises en x. hover : un texte par ligne de t, dans l'ordre de t.
    """
    # "analytique" < "transactionnelle" dans l'ordre alpha, et Plotly place la 1re ligne en bas :
    # les analytiques se retrouvent donc sous les transactionnelles
    t = t.sort_values(["family", right], ascending=[True, True])

    fig = go.Figure()
    # un segment par base ; layer="below" pour qu'il passe sous les points
    for r in t.itertuples():
        fig.add_shape(type="line", x0=getattr(r, left), x1=getattr(r, right), y0=r.item, y1=r.item,
                      line=dict(color="#d0d0d0", width=2), layer="below")
    # deux traces Scatter, une par série ; t.index garde l'index d'origine, d'où hover[i]
    for col, name, color in [(left, left_name, left_color), (right, right_name, right_color)]:
        fig.add_trace(go.Scatter(
            x=t[col], y=t["item"], mode="markers", name=name,
            marker=dict(color=color, size=11),
            hovertext=[hover[i] for i in t.index], hoverinfo="text",
        ))
    # axe y catégoriel : la ligne k est en y = k, donc la séparation est à n_analytiques - 0,5
    n_analytical = int((t["family"] == "analytique").sum())
    fig.add_hline(y=n_analytical - 0.5, line=dict(color="#888", width=1, dash="dash"))
    fig.update_layout(
        height=470, margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(title="% des répondants à la question", rangemode="tozero"),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    return fig


# --- indicateurs ---
st.subheader(f"Le SQL analytique chez les profils data/IA ({year})")
p_data, n_data = analytical_share(data)
p_oth, n_oth = analytical_share(others)
cols = st.columns(3 if f.others else 2)
with cols[0]:
    kpi("Au moins une base analytique", p_data, n_data, year, who_data,
        help="DuckDB, BigQuery, Snowflake, Databricks SQL, Clickhouse ou Amazon Redshift.")
if f.others:
    with cols[1]:
        kpi("Au moins une base analytique", p_oth, n_oth, year, who_others)
cmp = compare_populations(data, others)
postgres = cmp.set_index("item").loc["PostgreSQL"]
with cols[-1]:
    kpi("PostgreSQL", postgres["share_data"], int(postgres["n_data"]), year, who_data,
        help="Base la plus utilisée par les profils data/IA.")

# moins de 30 répondants avec ces filtres : st.stop() arrête le script, rien n'est affiché après
if sample_status(n_data) == "masqué":
    st.warning("Moins de 30 profils data/IA ont répondu à la question avec ces filtres : vues masquées.")
    st.stop()

# --- data/IA contre autres devs ---
st.subheader("Les mêmes bases classiques, beaucoup plus de bases analytiques")
# texte de survol en HTML (Plotly accepte <b> et <br>)
hover = [
    f"<b>{r.item}</b> ({r.family})<br>Profils data/IA : {pct(r.share_data)} ± {r.margin_data:.1f} "
    f"({r.citations_data} citations, n = {r.n_data})<br>Autres devs : {pct(r.share_others)} ± {r.margin_others:.1f} "
    f"(n = {r.n_others})<br>Verdict : {r.verdict}"
    for r in cmp.itertuples()
]
if f.others:
    st.plotly_chart(dumbbell(cmp, "share_others", "share_data", f"Autres développeurs (n = {n_oth})",
                             f"Profils data/IA (n = {n_data})", CONTROL, MAIN, hover))
    reliable = cmp[(cmp["family"] == "analytique") & (cmp["verdict"] == RELIABLE)]["item"].tolist()
    st.caption(
        "Bases analytiques sous le trait pointillé. Écart fiable quand les intervalles (part ± 2 × √(p(1−p)/n)) "
        "ne se chevauchent pas, et seulement à partir de 30 citations. "
        f"Écart fiable ici pour : {', '.join(reliable) if reliable else 'aucune base analytique'}."
    )
else:
    # toggle désactivé : left = right, les deux points se superposent
    st.plotly_chart(dumbbell(cmp, "share_data", "share_data", "", f"Profils data/IA (n = {n_data})",
                             MAIN, MAIN, hover))
    st.caption("Activez « Comparer aux autres développeurs » pour voir l'écart avec les autres devs.")
population(n_data, year, who_data)
if f.others:
    population(n_oth, year, who_others)

# --- utilisée ou voulue ---
st.subheader("Utilisée ou voulue ?")
uw = used_vs_wanted(data)
# admired vaut NaN sous 30 utilisateurs (cf. axe1_sql), d'où le pd.notna
hover = [
    f"<b>{r.item}</b><br>Utilisée : {pct(r.used)} (n = {r.n_used})<br>Voulue : {pct(r.wanted)} (n = {r.n_wanted})"
    + (f"<br>{pct(r.admired)} de ses {r.n_users} utilisateurs veulent continuer" if pd.notna(r.admired)
       else f"<br>Moins de 30 utilisateurs ({r.n_users}) : part « appréciée » masquée")
    for r in uw.itertuples()
]
st.plotly_chart(dumbbell(uw, "used", "wanted", "Utilisée", "Voulue l'an prochain", USED, WANTED, hover))
st.caption(
    "« Voulue » vient d'une autre question, avec moins de répondants : seuls les gros écarts comptent. "
    "Le survol donne la part des utilisateurs qui veulent continuer avec la base."
)
population(int(uw["n_used"].iloc[0]), year, f"{who_data} (bases utilisées)")
population(int(uw["n_wanted"].iloc[0]), year, f"{who_data} (bases voulues)")

# --- évolution 2025 -> 2026, seulement si la période est « 2025 → 2026 » ---
if f.compare:
    st.subheader("Évolution 2025 → 2026 chez les profils data/IA")
    before = profiles_for(2025, f)
    ev = evolution(before, profiles_for(2026, f))
    hover = [
        f"<b>{r.item}</b><br>2025 : {pct(r.share_before)} ± {r.margin_before:.1f}"
        f"<br>2026 : {pct(r.share_after)} ± {r.margin_after:.1f}<br>Verdict : {r.verdict}"
        for r in ev.itertuples()
    ]
    st.plotly_chart(dumbbell(ev, "share_before", "share_after", "2025", "2026", LIGHT, MAIN, hover))
    moved = ev[ev["verdict"] == RELIABLE]["item"].tolist()
    st.caption(
        f"Évolution fiable pour : {', '.join(moved)}." if moved else
        "Aucune évolution fiable avec ces effectifs : les écarts restent dans les marges. "
        "Essayez la région Monde, où l'échantillon est plus grand."
    )
    # n 2025 = répondants à la question, pas tout le groupe
    population(len(before[before["DatabasesHaveWorkedWith"].notna()]), 2025, who_data)
    population(n_data, 2026, who_data)
    st.caption(
        "Le taux de réponse à la question sur les bases a chuté entre 2025 et 2026, "
        "et la part de data engineers a baissé : l'évolution se lit avec prudence."
    )
