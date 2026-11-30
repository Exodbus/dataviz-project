"""Axe 4 : IA au quotidien. La page affiche seulement : tous les calculs sont dans
so_ece/analysis/axe4_ia.py (sans Streamlit), testés dans tests/test_axe4_ia.py."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis import axe4_ia as A
from so_ece.harmonise import warnings_for
from so_ece.labels import pct, points, sample_status, thousands
from ui_axis import header
from ui_charts import MAIN
from ui_components import harmonisation_warnings, population
from ui_data import other_devs, profiles_for

f = header(
    "4. IA au quotidien",
    "Que faut-il apprendre pour bien utiliser l'IA : vérifier, gérer le contexte, choisir ses outils ?",
    "axis-4",
    "Lyam",
)

# Ces questions n'existent qu'en 2026 (sauf les tâches complexes, comparées sur les deux années).
YEAR = 2026
if f.period == "2025":
    st.info("Les questions de cet axe n'existent que dans le sondage 2026 : la page affiche 2026.", icon=":material/info:")
data = profiles_for(YEAR, f)
others = other_devs(YEAR, f)
who = f.describe()
who_others = f"autres développeurs · {f.region}" + (f" · {', '.join(f.exp_bands)}" if f.exp_bands else "")

OTHERS_COLOR = "#b5b5b5"


def comma(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


# --- Graphique commun : profils data/IA face aux autres développeurs ------------------------
def dumbbell(t: pd.DataFrame, show_others: bool) -> go.Figure:
    """Un point bleu (profils data/IA) et un point gris (autres développeurs) par réponse.
    Le trait qui les relie est foncé quand l'écart est significatif, clair sinon."""
    t = t.iloc[::-1]  # première réponse en haut
    fig = go.Figure()
    if show_others:
        for r in t.itertuples():
            fig.add_shape(
                type="line", x0=r.share_others, x1=r.share_data, y0=r.label, y1=r.label, layer="below",
                line=dict(color="#4a4a4a" if r.significant else "#dcdcdc", width=3 if r.significant else 2),
            )
        fig.add_trace(go.Scatter(
            x=t["share_others"], y=t["label"], mode="markers", name="Autres développeurs",
            marker=dict(size=11, color=OTHERS_COLOR, line=dict(color="white", width=1.5)),
            hovertemplate="%{y}<br>Autres développeurs : %{x:.1f} %<extra></extra>",
        ))
    hover = [
        f"{r.label}<br>Profils data/IA : {pct(r.share_data)}"
        + (f"<br>Autres développeurs : {pct(r.share_others)}<br>Écart : {points(r.diff)} ± {comma(r.ci)}"
           + (" (significatif)" if r.significant else " (dans la marge)") if show_others else "")
        for r in t.itertuples()
    ]
    fig.add_trace(go.Scatter(
        x=t["share_data"], y=t["label"], mode="markers+text", name="Profils data/IA",
        marker=dict(size=13, color=MAIN, line=dict(color="white", width=1.5)),
        text=[pct(v, 0) for v in t["share_data"]], textfont=dict(size=12),
        # l'étiquette se met du côté opposé au point gris, pour ne pas tomber sur le trait
        textposition=["middle left" if show_others and d < o else "middle right"
                      for d, o in zip(t["share_data"], t["share_others"])],
        hovertext=hover, hoverinfo="text",
    ))
    fig.update_layout(
        height=44 * len(t) + 90, margin=dict(l=10, r=30, t=10, b=40),
        xaxis=dict(title="% des répondants à la question", range=[0, 100], ticksuffix=" %", gridcolor="#ececec"),
        yaxis=dict(title=None), plot_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="reversed"),
        showlegend=show_others,
    )
    return fig


def comparison_view(key: str, top: int | None = None, note: str = "") -> pd.DataFrame | None:
    """Affiche une vue : graphique, population des deux groupes, tableau détaillé."""
    t = A.view_table(key, data, others, top)
    n_data = int(t["n_data"].max()) if len(t) else 0
    n_others = int(t["n_others"].max()) if len(t) else 0
    column = A.VIEWS[key][0]
    if sample_status(n_data) == "masqué":
        st.warning("Moins de 30 profils data/IA ont répondu avec ces filtres : vue masquée.", icon=":material/visibility_off:")
        population(n_data, YEAR, who)
        return None
    st.plotly_chart(dumbbell(t, f.others), key=f"ax4-{key}")
    population(n_data, YEAR, who)
    if f.others:
        population(n_others, YEAR, who_others)
        st.caption("Trait foncé : écart significatif (hors de l'intervalle à 95 %) · trait clair : dans la marge d'incertitude.")
    if note:
        st.caption(note)
    with st.expander("Voir le tableau"):
        view = t.rename(columns={
            "label": "Réponse", "share_data": "Profils data/IA (%)", "share_others": "Autres devs (%)",
            "diff": "Écart (pt)", "ci": "± (pt)", "significant": "Significatif",
        })[["Réponse", "Profils data/IA (%)", "Autres devs (%)", "Écart (pt)", "± (pt)", "Significatif"]]
        st.dataframe(view, hide_index=True, width="stretch", column_config={
            "Profils data/IA (%)": st.column_config.NumberColumn(format="%.1f %%"),
            "Autres devs (%)": st.column_config.NumberColumn(format="%.1f %%"),
            "Écart (pt)": st.column_config.NumberColumn(format="%+.1f"),
            "± (pt)": st.column_config.NumberColumn(format="%.1f"),
        })
        st.caption(f"Question `{column}` · réponses multiples possibles : les parts ne totalisent pas 100 %.")
    return t


def for_the_major(text: str) -> None:
    st.success(f"**Pour la majeure :** {text}", icon=":material/school:")


# --- À retenir (calculé avec les filtres en cours) ------------------------------------------
u = A.usage_summary(data, others)
check = A.view_table("verification", data, others)
gaps = A.verification_gaps(check)
errors = A.view_table("erreurs", data, others)
with st.container(border=True):
    st.markdown("**À retenir**")
    c1, c2, c3 = st.columns(3)
    with c1:
        p, n = u["uses_data"]
        st.metric("Utilisent l'IA au travail", pct(p) if sample_status(n) != "masqué" else "—")
        population(n, YEAR, who)
        if f.others:
            st.caption(f"Autres développeurs : {pct(u['uses_others'][0])} (n = {thousands(u['uses_others'][1])})")
    with c2:
        row = check[check["item"] == A.KEY_CHECK]
        if len(row) and sample_status(int(row["n_data"].iloc[0])) != "masqué":
            r = row.iloc[0]
            st.metric("La comparent au code existant", pct(r["share_data"]),
                      f"{r['diff']:+.1f} pt face aux autres".replace(".", ","), delta_color="normal")
            population(int(r["n_data"]), YEAR, who)
        else:
            st.metric("La comparent au code existant", "—")
    with c3:
        top_err = errors.iloc[0] if len(errors) else None
        if top_err is not None and sample_status(int(top_err["n_data"])) != "masqué":
            st.metric("Erreur la plus coûteuse", top_err["label"])
            st.caption(f"Citée par {pct(top_err['share_data'])} des profils data/IA")
            population(int(top_err["n_data"]), YEAR, who)
    if len(gaps) and f.others:
        listed = ", ".join(f"{g.label.lower()} ({points(g.diff)})" for g in gaps.itertuples())
        st.markdown(
            f"Les profils data/IA utilisent l'IA autant ou plus que les autres développeurs, mais **vérifient moins** : {listed}. "
            "C'est l'argument de la fin du message : **apprendre aux étudiants à vérifier l'IA**."
        )

# --- Les vues ---------------------------------------------------------------------------------
tabs = st.tabs(["Usage", "Outils", "Vérification", "Erreurs coûteuses", "Contexte", "Tâches complexes"])

with tabs[0]:
    st.subheader("Quels types d'outils IA au travail ?")
    a, b = st.columns(2)
    with a:
        p, n = u["agents_data"]
        st.metric("Utilisent des agents IA ou des workflows automatisés", pct(p) if sample_status(n) != "masqué" else "—")
        population(n, YEAR, who)
    with b:
        if f.others:
            p, n = u["agents_others"]
            st.metric("Chez les autres développeurs", pct(p))
            population(n, YEAR, who_others)
    comparison_view("usage", note="Les répondants qui n'utilisent pas l'IA sont dans le dénominateur, pas dans le graphique.")
    for_the_major("l'IA fait partie du travail quotidien, et les profils data/IA vont plus souvent jusqu'aux agents "
                  "et aux outils internes : un cours qui s'arrête au chat généraliste serait déjà en retard.")

with tabs[1]:
    st.subheader("Quels assistants et agents de code ?")
    comparison_view("outils", top=10)
    for_the_major("les outils changent vite (Cursor, Codex, Antigravity n'existaient pas il y a deux ans) : "
                  "enseigner une méthode transférable plutôt qu'un outil, en pratiquant sur les deux plus répandus.")

with tabs[2]:
    st.subheader("Que font-ils avant d'utiliser une réponse de l'IA ?")
    comparison_view("verification")
    st.subheader("L'écart vient-il du manque d'expérience ?")
    st.caption("Si les profils data/IA vérifiaient moins seulement parce qu'ils sont plus jeunes, l'écart disparaîtrait "
               "à expérience égale. Part qui compare la réponse au code existant, par tranche d'expérience :")
    by_exp = A.check_by_experience(data, others)
    shown = by_exp[by_exp["n_data"] >= 30]
    if shown.empty:
        st.warning("Moins de 30 profils data/IA dans chaque tranche avec ces filtres : vue masquée.")
    else:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=shown["band"], y=shown["share_data"], name="Profils data/IA", marker_color=MAIN,
                             text=[pct(v, 0) for v in shown["share_data"]], textposition="outside"))
        if f.others:
            fig.add_trace(go.Bar(x=shown["band"], y=shown["share_others"], name="Autres développeurs",
                                 marker_color=OTHERS_COLOR, text=[pct(v, 0) for v in shown["share_others"]],
                                 textposition="outside"))
        fig.update_layout(barmode="group", bargap=0.35, height=360, margin=dict(l=10, r=10, t=10, b=40), plot_bgcolor="white",
                          yaxis=dict(range=[0, 100], ticksuffix=" %", gridcolor="#ececec", title=None),
                          legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
        st.plotly_chart(fig, key="ax4-exp")
        for r in shown.itertuples():
            verdict = "significatif" if r.significant else "dans la marge"
            line = f"**{r.band}** : n = {r.n_data} profils data/IA"
            if f.others:
                line += f", {thousands(r.n_others)} autres développeurs · écart {points(r.diff)} ({verdict})"
            st.caption(line + (" · :orange[moins de 100 répondants]" if r.n_data < 100 else ""))
        population(int(shown["n_data"].sum()), YEAR, who)
        st.caption("Sur chaque tranche, l'échantillon est petit : c'est le sens de l'écart, le même partout, qui compte.")
    st.subheader("Quelle confiance accordent-ils à l'IA ?")
    comparison_view("confiance")
    for_the_major("enseigner des réflexes de vérification explicites (relire contre le code existant, écrire des tests, "
                  "vérifier la sécurité) : c'est là que les profils data/IA sont en retard sur les autres développeurs.")

with tabs[3]:
    st.subheader("Quelles erreurs de l'IA leur coûtent du temps ?")
    comparison_view("erreurs")
    for_the_major("le piège n'est pas le code qui plante, c'est le code plausible mais faux : faire travailler les "
                  "étudiants sur des réponses d'IA à corriger, pas seulement sur des exercices à résoudre.")

with tabs[4]:
    st.subheader("Comment gèrent-ils le contexte donné à l'IA ?")
    comparison_view("contexte")
    for_the_major("gérer le contexte (notes, prompts réutilisables, nouvelle conversation, choix des fichiers) "
                  "s'apprend : c'est une compétence à part entière, pas une astuce.")

with tabs[5]:
    st.subheader("L'IA est-elle meilleure sur les tâches complexes qu'en 2025 ?")
    ev = A.complex_evolution(profiles_for(2025, f), data, other_devs(2025, f), others)
    if not f.others:
        ev = ev[ev["group"] == "Profils data/IA"]
    ok = ev[(ev["n_2025"] >= 30) & (ev["n_2026"] >= 30)]
    if ok.empty:
        st.warning("Moins de 30 répondants avec ces filtres : vue masquée.")
    else:
        fig = go.Figure()
        for year, color in ((2025, "#9cc0ee"), (2026, MAIN)):
            fig.add_trace(go.Bar(x=ok["group"], y=ok[f"share_{year}"], name=str(year), marker_color=color,
                                 text=[pct(v, 0) for v in ok[f"share_{year}"]], textposition="outside"))
        fig.update_layout(barmode="group", bargap=0.35, height=360, margin=dict(l=10, r=10, t=10, b=40), plot_bgcolor="white",
                          yaxis=dict(range=[0, 100], ticksuffix=" %", gridcolor="#ececec", title=None),
                          legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
        st.plotly_chart(fig, key="ax4-complex")
        for r in ok.itertuples():
            verdict = "significatif" if r.significant else "dans la marge"
            st.caption(f"**{r.group}** : {pct(r.share_2025)} (n = {thousands(r.n_2025)}) → {pct(r.share_2026)} "
                       f"(n = {thousands(r.n_2026)}) · écart {points(r.diff)} ± {comma(r.ci)} ({verdict})")
        st.caption(f"Utilisateurs d'IA qui la jugent bonne ou très bonne sur les tâches complexes · 2025 et 2026 · {who} · "
                   "répondants volontaires du sondage Stack Overflow")
        if len(ok) == 2 and ok["significant"].all() and abs(ok["diff"].iloc[0] - ok["diff"].iloc[1]) < ok["ci"].max():
            st.caption("Hausse comparable chez les profils data/IA et les autres développeurs : c'est l'IA (ou la façon "
                       "dont on la juge) qui progresse pour tout le monde, pas un effet propre aux métiers de la data.")
    harmonisation_warnings(warnings_for("AIComplex"))
    for_the_major("l'IA progresse vite sur les tâches complexes : les étudiants s'en serviront de plus en plus pour "
                  "des tâches où une erreur coûte cher, ce qui rend la vérification encore plus importante.")
