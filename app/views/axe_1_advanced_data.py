"""Axe 1 : Advanced Data (SQL). Bases transactionnelles contre bases analytiques.

Pas de calcul ici, tout vient de src/so_ece/analysis/axe1_sql.py. La page récupère
les populations filtrées, dessine avec Plotly et ajoute les légendes.

Les petits outils d'affichage (kpi, population, pct, describe) sont redéfinis plus bas
pour garder la page indépendante du gabarit commun ; la barre de filtres vient du socle.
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
from so_ece.labels import HIDDEN, WARNING, sample_status
from so_ece.population import Filters
from ui_charts import CONTROL, MAIN
from ui_components import harmonisation_warnings
from ui_data import other_devs, profiles_for
from ui_filters import filter_bar

# couleurs de la page (MAIN et CONTROL viennent de ui_charts)
WANTED = "#e07b00"  # voulues
LIGHT = "#9cc0ee"   # 2025
USED = "#8a8a8a"    # utilisées

# --- petits outils d'affichage de la page (équivalents de ui_components et labels) ---


def pct(x: float, digits: int = 1) -> str:
    """45.3% (point décimal à l'anglaise) ; tiret si la valeur manque."""
    return "—" if x is None or pd.isna(x) else f"{x:.{digits}f}%"


def describe(f: Filters) -> str:
    """Comme Filters.describe() : rôles · expérience · région."""
    who = ", ".join(f.groups) if f.groups else "data/AI profiles"
    exp = f" · {', '.join(f.exp_bands)}" if f.exp_bands else ""
    return f"{who}{exp} · {f.region}"


def population(n: int, year: int | str, who: str) -> None:
    """Population sous un chiffre, avec les mêmes seuils que le socle (30 : masqué, 100 : prudence)."""
    st.caption(f"n = {n:,} · {year} · {who} · voluntary respondents to the Stack Overflow survey")
    status = sample_status(n)
    if status == WARNING:
        st.caption(":orange[:material/warning: Fewer than 100 respondents: interpret with caution.]")
    elif status == HIDDEN:
        st.caption(":red[:material/visibility_off: Fewer than 30 respondents: figure hidden.]")


def kpi(label: str, value: float, n: int, year: int, who: str, help: str | None = None) -> None:
    """Carte indicateur avec sa population ; valeur masquée sous 30 répondants."""
    with st.container(border=True):
        st.metric(label, pct(value) if sample_status(n) != HIDDEN else "—", help=help)
        population(n, year, who)


st.title("1. Advanced Data (SQL)")
st.markdown("**ECE question:** is PostgreSQL enough, or should the course also teach analytical SQL "
            "(DuckDB, Databricks SQL, BigQuery, Snowflake)?")
st.caption("Axis owner: Corentin (branch `axis-1`).")
f = filter_bar()

# f = filtres choisis dans la barre (région, rôles, expérience, période)
# level_year : 2026, sauf si la période choisie est 2025
year = f.level_year
data = profiles_for(year, f)    # profils data/IA (en cache, cf. ui_data)
others = other_devs(year, f)    # groupe de contrôle : même région, même expérience
who_data = describe(f)
who_others = f"other developers · {f.region}"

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
    # "analytical" < "transactional" dans l'ordre alpha, et Plotly place la 1re ligne en bas :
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
        n_analytical = int((t["family"] == "analytical").sum())
        fig.add_hline(y=n_analytical - 0.5, line=dict(color="#888", width=1, dash="dash"))
        # étiquettes collées au bord droit (xref="paper" : 1 = bord droit du graphique)
        for dy, label in [(0.3, "▲ transactional"), (-0.3, "▼ analytical")]:
            fig.add_annotation(x=1, xref="paper", xanchor="right", y=n_analytical - 0.5 + dy,
                               text=label, showarrow=False, font=dict(size=11, color="#888"))
    fig.update_layout(
        height=max(260, 36 * len(t) + 90), margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(title="% of respondents to the question", rangemode="tozero"),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    return fig


# moins de 30 répondants avec ces filtres : st.stop() arrête le script, rien n'est affiché après
if sample_status(n_data) == HIDDEN:
    st.warning("Fewer than 30 data/AI profiles answered the question with these filters: views hidden.")
    st.stop()

# --- à retenir : la conclusion de l'axe, avec les chiffres des filtres en cours ---
# la phrase sur DuckDB vérifie qu'il est bien la base analytique la plus voulue avec ces filtres
top_wanted = uw[uw["family"] == "analytical"].sort_values("wanted").iloc[-1]
if top_wanted["item"] == "DuckDB":
    duckdb_line = (f"- **Start with DuckDB**: it is the most wanted analytical database for next year "
                   f"({pct(duckdb['wanted'])}), and it installs with a single command for lab sessions.")
else:
    duckdb_line = (f"- **Start with DuckDB**: it installs with a single command for lab sessions; with these filters, "
                   f"{pct(duckdb['wanted'])} want it, behind {top_wanted['item']} ({pct(top_wanted['wanted'])}).")
comparison = f", against {pct(p_oth)} of other developers" if f.others else ""
sql_others = f", against {pct(sql_oth)} of other developers" if f.others else ""
# même vérification pour PostgreSQL : est-ce bien la base la plus citée avec ces filtres ?
top_used = cmp.sort_values("share_data").iloc[-1]["item"]
postgres_line = (
    f"- **Keep PostgreSQL**: "
    + ("it is the database most used by data/AI profiles" if top_used == "PostgreSQL"
       else f"{top_used} comes first with these filters, but PostgreSQL is still widely used")
    + f" ({pct(postgres['share_data'])}), and SQL remains a core language ({pct(sql_data)}{sql_others}).\n"
)
with st.container(border=True):
    st.markdown(
        "**Key takeaways for the Advanced Data course**\n\n"
        + postgres_line
        + f"- **Add analytical SQL**: {pct(p_data)} of data/AI profiles use at least one analytical "
        f"database{comparison}.\n"
        + duckdb_line
    )
    # population derrière chaque chiffre de l'encadré (chaque question a ses propres répondants)
    st.caption(
        f"{year} · {who_data} · n = {n_data:,} (databases used), {n_sql_data:,} (languages), "
        f"{int(duckdb['n_wanted']):,} (databases wanted)"
        + (f"; other developers: n = {n_oth:,} and {n_sql_oth:,}" if f.others else "")
        + " · voluntary respondents to the Stack Overflow survey. Figures follow the page filters."
    )

# --- indicateurs ---
st.subheader(f"SQL and analytical SQL among data/AI profiles ({year})")
cols = st.columns(4)
with cols[0]:
    kpi("At least one analytical database", p_data, n_data, year, who_data,
        help="DuckDB, BigQuery, Snowflake, Databricks SQL, Clickhouse or Amazon Redshift."
        + (f" Other developers: {pct(p_oth)} (n = {n_oth:,})." if f.others else ""))
with cols[1]:
    kpi("SQL as a language", sql_data, n_sql_data, year, who_data,
        help="\"Languages worked with\" question, SQL answer."
        + (f" Other developers: {pct(sql_oth)} (n = {n_sql_oth:,})." if f.others else ""))
with cols[2]:
    kpi("PostgreSQL", postgres["share_data"], int(postgres["n_data"]), year, who_data,
        help="Database most used by data/AI profiles.")
with cols[3]:
    kpi("DuckDB wanted next year", duckdb["wanted"], int(duckdb["n_wanted"]), year, who_data,
        help="\"Databases you want to work with\" question.")

# --- filtre propre à la page : quelles familles de bases afficher dans les graphiques ---
# key : le choix est gardé dans st.session_state["axe1_familles"] entre deux reruns
families = st.segmented_control(
    "Databases shown", ["All", "Transactional", "Analytical"], default="All", key="axe1_familles",
)
keep = {"Transactional": ["transactional"], "Analytical": ["analytical"]}.get(
    families or "All", ["transactional", "analytical"])

# --- data/IA contre autres devs ---
st.subheader("Same classic databases, far more analytical ones")
t = cmp[cmp["family"].isin(keep)]
# texte de survol en HTML (Plotly accepte <b> et <br>) ; indexé comme cmp, d'où hover[i] dans dumbbell
hover = {
    i: f"<b>{r.item}</b> ({r.family})<br>Data/AI profiles: {pct(r.share_data)} ± {r.margin_data:.1f} "
       f"({r.citations_data} citations, n = {r.n_data:,})<br>Other devs: {pct(r.share_others)} ± {r.margin_others:.1f} "
       f"(n = {r.n_others:,})<br>Verdict: {r.verdict}"
    for i, r in zip(cmp.index, cmp.itertuples())
}
if f.others:
    st.plotly_chart(dumbbell(t, "share_others", "share_data", f"Other developers (n = {n_oth:,})",
                             f"Data/AI profiles (n = {n_data:,})", CONTROL, MAIN, hover))
    reliable = t[(t["family"] == "analytical") & (t["verdict"] == RELIABLE)]["item"].tolist()
    st.caption(
        "A gap is reliable when it exceeds the margin of the difference, 2 × √(p₁(1−p₁)/n₁ + p₂(1−p₂)/n₂), "
        "and only from 30 citations. "
        + ("" if "analytical" not in keep else
           f"Reliable gap here for: {', '.join(reliable)}." if reliable else
           "No reliable gap among analytical databases with these filters.")
    )
else:
    # toggle désactivé : left = right, un seul point par base
    st.plotly_chart(dumbbell(t, "share_data", "share_data", "", f"Data/AI profiles (n = {n_data:,})",
                             MAIN, MAIN, hover))
    st.caption("Turn on \"Compare with other developers\" in the filter bar to see the gap with other developers.")
population(n_data, year, who_data)
if f.others:
    population(n_oth, year, who_others)

# --- utilisée ou voulue ---
st.subheader("Used or wanted?")
t = uw[uw["family"].isin(keep)]
# admired vaut NaN sous 30 utilisateurs (cf. axe1_sql), d'où le pd.notna
hover = {
    i: f"<b>{r.item}</b><br>Used: {pct(r.used)} (n = {r.n_used:,})<br>Wanted: {pct(r.wanted)} (n = {r.n_wanted:,})"
       + (f"<br>{pct(r.admired)} of its {r.n_users} users want to keep using it" if pd.notna(r.admired)
          else f"<br>Fewer than 30 users ({r.n_users}): \"admired\" share hidden")
    for i, r in zip(uw.index, uw.itertuples())
}
st.plotly_chart(dumbbell(t, "used", "wanted", "Used", "Wanted next year", USED, WANTED, hover))
st.caption(
    "\"Wanted\" comes from another question with fewer respondents: only large gaps matter. "
    "Hover to see the share of users who want to keep using the database."
)
population(int(uw["n_used"].iloc[0]), year, f"{who_data} (databases used)")
population(int(uw["n_wanted"].iloc[0]), year, f"{who_data} (databases wanted)")

# --- évolution 2025 -> 2026, seulement si la période est « 2025 → 2026 » ---
if f.compare:
    st.subheader("Change 2025 → 2026 among data/AI profiles")
    before = profiles_for(2025, f)
    ev = evolution(before, profiles_for(2026, f))
    t = ev[ev["family"].isin(keep)]
    hover = {
        i: f"<b>{r.item}</b><br>2025: {pct(r.share_before)} ± {r.margin_before:.1f}"
           f"<br>2026: {pct(r.share_after)} ± {r.margin_after:.1f}<br>Verdict: {r.verdict}"
        for i, r in zip(ev.index, ev.itertuples())
    }
    st.plotly_chart(dumbbell(t, "share_before", "share_after", "2025", "2026", LIGHT, MAIN, hover))
    moved = t[t["verdict"] == RELIABLE]
    if moved.empty:
        st.caption("No reliable change with these sample sizes: the gaps stay within the margins."
                   + (" Try the World region, where the sample is larger." if f.region != "World" else ""))
    else:
        # groupe de contrôle : la même évolution chez les autres devs, pour voir si elle est propre aux profils data
        notes = []
        if f.others:
            ev_oth = evolution(other_devs(2025, f), others).set_index("item")
        for r in moved.itertuples():
            note = f"{r.item} ({r.gap:+.1f} pt)"
            if f.others:
                o = ev_oth.loc[r.item]
                note += (f", also among other developers ({o['gap']:+.1f} pt): a general trend"
                         if o["verdict"] == RELIABLE else ", not among other developers")
            notes.append(note)
        st.caption("Reliable change for: " + "; ".join(notes) + ".")
    # n 2025 = répondants à la question, pas tout le groupe
    population(len(before[before[HAVE].notna()]), 2025, who_data)
    population(n_data, 2026, who_data)
    if f.others:
        population(len(other_devs(2025, f)[lambda d: d[HAVE].notna()]), 2025, who_others)
        population(n_oth, 2026, who_others)
    # harmonisation : en 2025 la question s'appelait DatabaseHaveWorkedWith (cf. data/harmonisation.csv)
    st.caption(
        "Harmonisation: in 2025 the question was called `DatabaseHaveWorkedWith`; it is renamed "
        "`DatabasesHaveWorkedWith` as in 2026 (`data/harmonisation.csv`). The response rate to this "
        "question dropped between 2025 and 2026, and the share of data engineers fell: read the change with caution."
    )
    # avertissements écrits dans data/harmonisation.csv pour cette question (aucun pour l'instant)
    harmonisation_warnings(warnings_for(HAVE))
