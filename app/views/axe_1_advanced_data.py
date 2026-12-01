"""Axe 1 : Advanced Data (SQL). Bases transactionnelles contre bases analytiques.

Pas de calcul ici, tout vient de src/so_ece/analysis/axe1_sql.py. La page récupère
les populations filtrées, dessine avec Plotly et ajoute les légendes.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe1_sql import (
    HAVE,
    RELIABLE,
    analytical_share,
    compare_populations,
    evolution,
    sql_language_share,
    used_vs_wanted,
)
from so_ece.harmonise import warnings_for
from so_ece.labels import pct, sample_status
from ui_axis import header
from ui_charts import CONTROL, MAIN
from ui_components import harmonisation_warnings, kpi, population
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

# tous les chiffres de la page, calculés une fois
p_data, n_data = analytical_share(data)
p_oth, n_oth = analytical_share(others)
sql_data, n_sql_data = sql_language_share(data)
sql_oth, n_sql_oth = sql_language_share(others)
cmp = compare_populations(data, others)
uw = used_vs_wanted(data)
postgres = cmp.set_index("item").loc["PostgreSQL"]
duckdb = uw.set_index("item").loc["DuckDB"]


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
    series = [(left, left_name, left_color), (right, right_name, right_color)]
    if left == right:
        # une seule série (toggle « autres » désactivé) : on ne la dessine qu'une fois,
        # sinon la légende affiche un 2e point sans nom
        series = series[1:]
    # une trace Scatter par série ; t.index garde l'index d'origine, d'où hover[i]
    for col, name, color in series:
        fig.add_trace(go.Scatter(
            x=t[col], y=t["item"], mode="markers", name=name,
            marker=dict(color=color, size=11),
            hovertext=[hover[i] for i in t.index], hoverinfo="text",
        ))
    # séparation des deux familles, seulement si les deux sont affichées
    if t["family"].nunique() > 1:
        # axe y catégoriel : la ligne k est en y = k, donc la séparation est à n_analytiques - 0,5
        n_analytical = int((t["family"] == "analytique").sum())
        fig.add_hline(y=n_analytical - 0.5, line=dict(color="#888", width=1, dash="dash"))
        # étiquettes collées au bord droit (xref="paper" : 1 = bord droit du graphique)
        for dy, label in [(0.3, "▲ transactionnelles"), (-0.3, "▼ analytiques")]:
            fig.add_annotation(x=1, xref="paper", xanchor="right", y=n_analytical - 0.5 + dy,
                               text=label, showarrow=False, font=dict(size=11, color="#888"))
    fig.update_layout(
        height=max(260, 36 * len(t) + 90), margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(title="% des répondants à la question", rangemode="tozero"),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    return fig


# moins de 30 répondants avec ces filtres : st.stop() arrête le script, rien n'est affiché après
if sample_status(n_data) == "masqué":
    st.warning("Moins de 30 profils data/IA ont répondu à la question avec ces filtres : vues masquées.")
    st.stop()

# --- à retenir : la conclusion de l'axe, avec les chiffres des filtres en cours ---
# la phrase sur DuckDB vérifie qu'il est bien la base analytique la plus voulue avec ces filtres
top_wanted = uw[uw["family"] == "analytique"].sort_values("wanted").iloc[-1]
if top_wanted["item"] == "DuckDB":
    duckdb_line = (f"- **Commencer par DuckDB** : c'est la base analytique la plus voulue pour l'an prochain "
                   f"({pct(duckdb['wanted'])}), et elle s'installe en une commande pour les TP.")
else:
    duckdb_line = (f"- **Commencer par DuckDB** : il s'installe en une commande pour les TP ; avec ces filtres, "
                   f"il est voulu par {pct(duckdb['wanted'])}, derrière {top_wanted['item']} ({pct(top_wanted['wanted'])}).")
comparison = f" contre {pct(p_oth)} des autres développeurs" if f.others else ""
sql_others = f", contre {pct(sql_oth)} des autres" if f.others else ""
# même vérification pour PostgreSQL : est-ce bien la base la plus citée avec ces filtres ?
top_used = cmp.sort_values("share_data").iloc[-1]["item"]
postgres_line = (
    f"- **Garder PostgreSQL** : "
    + ("c'est la base la plus utilisée par les profils data/IA" if top_used == "PostgreSQL"
       else f"{top_used} passe devant avec ces filtres, mais PostgreSQL reste très utilisé")
    + f" ({pct(postgres['share_data'])}), et SQL reste un langage central ({pct(sql_data)}{sql_others}).\n"
)
with st.container(border=True):
    st.markdown(
        "**À retenir pour le cours Advanced Data**\n\n"
        + postgres_line
        + f"- **Ajouter le SQL analytique** : {pct(p_data)} des profils data/IA utilisent au moins une base "
        f"analytique{comparison}.\n"
        + duckdb_line
    )
    # population derrière chaque chiffre de l'encadré (chaque question a ses propres répondants)
    st.caption(
        f"{year} · {who_data} · n = {n_data} (bases utilisées), {n_sql_data} (langages), "
        f"{int(duckdb['n_wanted'])} (bases voulues)"
        + (f" ; autres développeurs : n = {n_oth} et {n_sql_oth}" if f.others else "")
        + " · répondants volontaires du sondage Stack Overflow. Les chiffres suivent les filtres de la page."
    )

# --- indicateurs ---
st.subheader(f"SQL et SQL analytique chez les profils data/IA ({year})")
cols = st.columns(4)
with cols[0]:
    kpi("Au moins une base analytique", p_data, n_data, year, who_data,
        help="DuckDB, BigQuery, Snowflake, Databricks SQL, Clickhouse ou Amazon Redshift."
        + (f" Autres développeurs : {pct(p_oth)} (n = {n_oth})." if f.others else ""))
with cols[1]:
    kpi("SQL comme langage", sql_data, n_sql_data, year, who_data,
        help="Question « langages utilisés », réponse SQL."
        + (f" Autres développeurs : {pct(sql_oth)} (n = {n_sql_oth})." if f.others else ""))
with cols[2]:
    kpi("PostgreSQL", postgres["share_data"], int(postgres["n_data"]), year, who_data,
        help="Base la plus utilisée par les profils data/IA.")
with cols[3]:
    kpi("DuckDB voulu l'an prochain", duckdb["wanted"], int(duckdb["n_wanted"]), year, who_data,
        help="Question « bases avec lesquelles vous voulez travailler ».")

# --- filtre propre à la page : quelles familles de bases afficher dans les graphiques ---
# key : le choix est gardé dans st.session_state["axe1_familles"] entre deux reruns
families = st.segmented_control(
    "Bases affichées", ["Toutes", "Transactionnelles", "Analytiques"], default="Toutes", key="axe1_familles",
)
keep = {"Transactionnelles": ["transactionnelle"], "Analytiques": ["analytique"]}.get(
    families or "Toutes", ["transactionnelle", "analytique"])

# --- data/IA contre autres devs ---
st.subheader("Les mêmes bases classiques, beaucoup plus de bases analytiques")
t = cmp[cmp["family"].isin(keep)]
# texte de survol en HTML (Plotly accepte <b> et <br>) ; indexé comme cmp, d'où hover[i] dans dumbbell
hover = {
    i: f"<b>{r.item}</b> ({r.family})<br>Profils data/IA : {pct(r.share_data)} ± {r.margin_data:.1f} "
       f"({r.citations_data} citations, n = {r.n_data})<br>Autres devs : {pct(r.share_others)} ± {r.margin_others:.1f} "
       f"(n = {r.n_others})<br>Verdict : {r.verdict}"
    for i, r in zip(cmp.index, cmp.itertuples())
}
if f.others:
    st.plotly_chart(dumbbell(t, "share_others", "share_data", f"Autres développeurs (n = {n_oth})",
                             f"Profils data/IA (n = {n_data})", CONTROL, MAIN, hover))
    reliable = t[(t["family"] == "analytique") & (t["verdict"] == RELIABLE)]["item"].tolist()
    st.caption(
        "Écart fiable quand les intervalles (part ± 2 × √(p(1−p)/n)) ne se chevauchent pas, "
        "et seulement à partir de 30 citations. "
        + (f"Écart fiable ici pour : {', '.join(reliable)}." if "analytique" in keep else "")
    )
else:
    # toggle désactivé : left = right, un seul point par base
    st.plotly_chart(dumbbell(t, "share_data", "share_data", "", f"Profils data/IA (n = {n_data})",
                             MAIN, MAIN, hover))
    st.caption("Activez « Comparer aux autres développeurs » pour voir l'écart avec les autres devs.")
population(n_data, year, who_data)
if f.others:
    population(n_oth, year, who_others)

# --- utilisée ou voulue ---
st.subheader("Utilisée ou voulue ?")
t = uw[uw["family"].isin(keep)]
# admired vaut NaN sous 30 utilisateurs (cf. axe1_sql), d'où le pd.notna
hover = {
    i: f"<b>{r.item}</b><br>Utilisée : {pct(r.used)} (n = {r.n_used})<br>Voulue : {pct(r.wanted)} (n = {r.n_wanted})"
       + (f"<br>{pct(r.admired)} de ses {r.n_users} utilisateurs veulent continuer" if pd.notna(r.admired)
          else f"<br>Moins de 30 utilisateurs ({r.n_users}) : part « appréciée » masquée")
    for i, r in zip(uw.index, uw.itertuples())
}
st.plotly_chart(dumbbell(t, "used", "wanted", "Utilisée", "Voulue l'an prochain", USED, WANTED, hover))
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
    t = ev[ev["family"].isin(keep)]
    hover = {
        i: f"<b>{r.item}</b><br>2025 : {pct(r.share_before)} ± {r.margin_before:.1f}"
           f"<br>2026 : {pct(r.share_after)} ± {r.margin_after:.1f}<br>Verdict : {r.verdict}"
        for i, r in zip(ev.index, ev.itertuples())
    }
    st.plotly_chart(dumbbell(t, "share_before", "share_after", "2025", "2026", LIGHT, MAIN, hover))
    moved = t[t["verdict"] == RELIABLE]["item"].tolist()
    st.caption(
        f"Évolution fiable pour : {', '.join(moved)}." if moved else
        "Aucune évolution fiable avec ces effectifs : les écarts restent dans les marges. "
        "Essayez la région Monde, où l'échantillon est plus grand."
    )
    # n 2025 = répondants à la question, pas tout le groupe
    population(len(before[before[HAVE].notna()]), 2025, who_data)
    population(n_data, 2026, who_data)
    # harmonisation : en 2025 la question s'appelait DatabaseHaveWorkedWith (cf. data/harmonisation.csv)
    st.caption(
        "Harmonisation : en 2025, la question s'appelait `DatabaseHaveWorkedWith` ; elle est renommée "
        "`DatabasesHaveWorkedWith` comme en 2026 (`data/harmonisation.csv`). Le taux de réponse à cette "
        "question a chuté entre 2025 et 2026, et la part de data engineers a baissé : l'évolution se lit avec prudence."
    )
    # avertissements écrits dans data/harmonisation.csv pour cette question (aucun pour l'instant)
    harmonisation_warnings(warnings_for(HAVE))
