"""Axe 3 : ML et LLM. Modèles utilisés, apprentissage de l'IA, frameworks d'agents, suivi de modèles.

Cette page ne calcule rien : les chiffres viennent de so_ece.analysis.axe3_ml_llm.
"""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd
import streamlit as st

from so_ece.analysis.axe3_ml_llm import (
    LEARN,
    LEARN_HOW,
    MODELS,
    NOT_IN_SURVEY,
    OBS,
    ORCH,
    agent_frameworks,
    agent_frameworks_evolution,
    learn_ai_how,
    learned_ai_share,
    learning_summary,
    model_tracking,
    models_used,
)
from so_ece.labels import pct, sample_status
from ui_axis import header
from ui_charts import evolution_figure, grouped_shares
from ui_components import kpi, population
from ui_data import other_devs, profiles_for

f = header(
    "3. ML et LLM",
    "Quels modèles et quels outils d'ingénierie ML et LLM enseigner ?",
    "axis-3",
    "Alexandre",
)

# Libellés courts en français pour les moyens d'apprentissage (affichage seulement).
LEARN_HOW_FR = {
    "AI CodeGen tools or AI-enabled apps": "Avec les outils d'IA eux-mêmes",
    "Other online resources (e.g. standard search, forum, online community)": "Autres ressources en ligne",
    "Technical documentation (is generated for/by the tool or system)": "Documentation technique",
    "Colleague or on-the-job training": "Collègues, formation au travail",
    "Videos (not associated with specific online course or certification)": "Vidéos",
    "Blogs or podcasts": "Blogs ou podcasts",
    "Online Courses or Certification (includes all media types)": "Cours en ligne ou certification",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Livres",
    "Other, please specify": "Autre",
    "School (i.e., University, College, etc)": "École, université",
    "Games or coding challenges": "Jeux, défis de code",
    "Coding Bootcamp": "Bootcamp",
}


def populations(column: str) -> list[tuple[str, pd.DataFrame, int, str]]:
    """Profils data/IA de l'année affichée, puis les autres développeurs si l'option est activée."""
    out = []
    df = profiles_for(f.level_year, f)
    if column in df.columns:
        out.append((f"Profils data/IA {f.level_year}", df, f.level_year, f.describe()))
    if f.others:
        df = other_devs(f.level_year, f)
        if column in df.columns:
            out.append((f"Autres développeurs {f.level_year}", df, f.level_year, f"autres développeurs · {f.region}"))
    return out


def shares_view(
    column: str,
    compute: Callable[[pd.DataFrame], pd.DataFrame],
    subtitle: str,
    labels: dict[str, str] | None = None,
    top: int = 10,
) -> None:
    """Classement des réponses d'une question, profils data/IA à côté des autres développeurs."""
    st.subheader(subtitle)
    available = populations(column)
    if not available:
        st.info(f"Cette question n'existe pas dans le sondage {f.level_year}.", icon=":material/info:")
        return
    parts, captions = [], []
    for name, df, year, who in available:
        t = compute(df)
        n = int(t["n"].iloc[0]) if len(t) else 0
        captions.append((n, year, who))
        if sample_status(n) != "masqué":
            if labels:
                t = t.assign(item=t["item"].replace(labels))
            parts.append(t.assign(series=name))
    if not parts:
        st.warning("Moins de 30 répondants avec ces filtres : vue masquée.")
    else:
        st.plotly_chart(grouped_shares(pd.concat(parts), top=top))
    for n, year, who in captions:
        population(n, year, who)


# --- Vue 1 : modèles utilisés ----------------------------------------------------------------
shares_view(MODELS, models_used, "Quels fournisseurs de modèles utilisent-ils ?")
st.caption("Lecture : les profils data/IA travaillent avec plusieurs fournisseurs à la fois, pas un seul.")

# --- Vue 2 : apprentissage de l'IA -----------------------------------------------------------
st.subheader("Comment ont-ils appris l'IA cette année ?")
available = populations(LEARN)
if not available:
    st.info(f"Cette question n'existe pas dans le sondage {f.level_year}.", icon=":material/info:")
else:
    cols = st.columns(len(available))
    for col, (name, df, year, who) in zip(cols, available):
        with col:
            value, n = learned_ai_share(df)
            kpi(f"Ont appris l'IA dans l'année · {name}", value, n, year, who)
shares_view(LEARN_HOW, learn_ai_how, "Par quels moyens", labels=LEARN_HOW_FR)
if f.level_year == 2026:
    s = learning_summary(profiles_for(2026, f))
    if sample_status(s["n_how"]) != "masqué":
        st.success(
            f"**Argument pour l'école :** {pct(s['learned'])} des profils data/IA ont appris l'IA cette année, "
            f"d'abord en se servant des outils d'IA ({pct(s['by_ai_tools'])}), "
            f"rarement par des cours en ligne ({pct(s['by_courses'])}). "
            "Un cours structuré comble un manque.",
            icon=":material/school:",
        )
        population(s["n_how"], 2026, f.describe())

# --- Vue 3 : frameworks d'agents --------------------------------------------------------------
shares_view(ORCH, agent_frameworks, "Quels frameworks d'agents ?")

if f.compare:
    st.markdown("**Évolution 2025 → 2026**, sur les seuls frameworks proposés les deux années")
    d25, d26 = profiles_for(2025, f), profiles_for(2026, f)
    o25, o26 = other_devs(2025, f), other_devs(2026, f)
    evo = agent_frameworks_evolution(d25, d26, o25, o26)
    n_a, n_b = int(evo["n_a"].iloc[0]), int(evo["n_b"].iloc[0])
    if min(n_a, n_b) < 30:
        st.warning("Moins de 30 répondants une des deux années : évolution masquée.")
    else:
        st.plotly_chart(evolution_figure(evo, show_control=f.others))
        st.caption(
            "Barre verte ou rouge : évolution significative à 95 % ; grise : dans la marge d'incertitude. "
            "Losange : la même évolution chez les autres développeurs."
        )
    population(n_a, 2025, f.describe())
    population(n_b, 2026, f.describe())
    if f.others:
        population(int(evo["o_n_a"].iloc[0]), 2025, f"autres développeurs · {f.region}")
        population(int(evo["o_n_b"].iloc[0]), 2026, f"autres développeurs · {f.region}")
    st.caption(
        "Les listes de choix ont changé entre 2025 et 2026 (`data/harmonisation.csv`) : "
        "un outil proposé une seule année n'est pas comparé."
    )

# --- Vue 4 : suivi de modèles -----------------------------------------------------------------
shares_view(OBS, model_tracking, "Quels outils de suivi et d'observabilité des modèles ?")

# --- Encadré ----------------------------------------------------------------------------------
st.info(
    f"Les bibliothèques ML classiques ({', '.join(NOT_IN_SURVEY)}) ne figurent pas dans le questionnaire "
    "Stack Overflow 2026 : l'app ne peut rien en dire, ni en bien ni en mal.",
    icon=":material/help:",
)
