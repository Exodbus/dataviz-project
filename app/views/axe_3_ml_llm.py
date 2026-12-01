"""Axis 3: ML and LLM. Models used, learning AI, agent frameworks, model tracking.

This page computes nothing: the numbers come from so_ece.analysis.axe3_ml_llm.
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
    "Which models and which ML / LLM engineering tools should be taught?",
    "axis-3",
    "Alexandre",
)

HIDDEN = "masqué"  # value returned by labels.sample_status() under 30 respondents

# Short labels for the ways of learning AI (display only; the computations keep the survey wording).
LEARN_HOW_SHORT = {
    "AI CodeGen tools or AI-enabled apps": "Using AI tools themselves",
    "Other online resources (e.g. standard search, forum, online community)": "Other online resources",
    "Technical documentation (is generated for/by the tool or system)": "Technical documentation",
    "Colleague or on-the-job training": "Colleagues, on-the-job training",
    "Videos (not associated with specific online course or certification)": "Videos",
    "Blogs or podcasts": "Blogs or podcasts",
    "Online Courses or Certification (includes all media types)": "Online courses or certification",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Books",
    "Other, please specify": "Other",
    "School (i.e., University, College, etc)": "School, university",
    "Games or coding challenges": "Games, coding challenges",
    "Coding Bootcamp": "Coding bootcamp",
}


def populations(column: str) -> list[tuple[str, pd.DataFrame, int, str]]:
    """Data/AI profiles of the displayed year, then other developers if the option is on."""
    out = []
    df = profiles_for(f.level_year, f)
    if column in df.columns:
        out.append((f"Data/AI profiles {f.level_year}", df, f.level_year, f.describe()))
    if f.others:
        df = other_devs(f.level_year, f)
        if column in df.columns:
            out.append((f"Other developers {f.level_year}", df, f.level_year, f"other developers · {f.region}"))
    return out


def shares_view(
    column: str,
    compute: Callable[[pd.DataFrame], pd.DataFrame],
    subtitle: str,
    labels: dict[str, str] | None = None,
    top: int = 10,
) -> None:
    """Ranking of the answers to one question, data/AI profiles next to other developers."""
    st.subheader(subtitle)
    available = populations(column)
    if not available:
        st.info(f"This question does not exist in the {f.level_year} survey.", icon=":material/info:")
        return
    parts, captions = [], []
    for name, df, year, who in available:
        t = compute(df)
        n = int(t["n"].iloc[0]) if len(t) else 0
        captions.append((n, year, who))
        if sample_status(n) != HIDDEN:
            if labels:
                t = t.assign(item=t["item"].replace(labels))
            parts.append(t.assign(series=name))
    if not parts:
        st.warning("Fewer than 30 respondents with these filters: view hidden.")
    else:
        st.plotly_chart(grouped_shares(pd.concat(parts), top=top))
    for n, year, who in captions:
        population(n, year, who)


# --- View 1: models used ----------------------------------------------------------------------
shares_view(MODELS, models_used, "Which model providers do they use?")
st.caption("Reading: data/AI profiles work with several providers at once, not just one.")

# --- View 2: learning AI ----------------------------------------------------------------------
st.subheader("How did they learn AI this year?")
available = populations(LEARN)
if not available:
    st.info(f"This question does not exist in the {f.level_year} survey.", icon=":material/info:")
else:
    cols = st.columns(len(available))
    for col, (name, df, year, who) in zip(cols, available):
        with col:
            value, n = learned_ai_share(df)
            kpi(f"Learned AI this year · {name}", value, n, year, who)
shares_view(LEARN_HOW, learn_ai_how, "Through which means", labels=LEARN_HOW_SHORT)
if f.level_year == 2026:
    s = learning_summary(profiles_for(2026, f))
    if sample_status(s["n_how"]) != HIDDEN:
        st.success(
            f"**Argument for the school:** {pct(s['learned'])} of data/AI profiles learned AI this year, "
            f"mostly by using AI tools ({pct(s['by_ai_tools'])}), "
            f"rarely through online courses ({pct(s['by_courses'])}). "
            "A structured course fills a real gap.",
            icon=":material/school:",
        )
        population(s["n_how"], 2026, f.describe())

# --- View 3: agent frameworks -----------------------------------------------------------------
shares_view(ORCH, agent_frameworks, "Which agent frameworks?")

if f.compare:
    st.markdown("**2025 → 2026 change**, only for the frameworks offered in both years")
    d25, d26 = profiles_for(2025, f), profiles_for(2026, f)
    o25, o26 = other_devs(2025, f), other_devs(2026, f)
    evo = agent_frameworks_evolution(d25, d26, o25, o26)
    n_a, n_b = int(evo["n_a"].iloc[0]), int(evo["n_b"].iloc[0])
    if min(n_a, n_b) < 30:
        st.warning("Fewer than 30 respondents in one of the two years: change hidden.")
    else:
        st.plotly_chart(evolution_figure(evo, show_control=f.others))
        st.caption(
            "Green or red bar: significant change at 95 %; grey: within the margin of error. "
            "Diamond: the same change among other developers."
        )
    population(n_a, 2025, f.describe())
    population(n_b, 2026, f.describe())
    if f.others:
        population(int(evo["o_n_a"].iloc[0]), 2025, f"other developers · {f.region}")
        population(int(evo["o_n_b"].iloc[0]), 2026, f"other developers · {f.region}")
    st.caption(
        "The answer lists changed between 2025 and 2026 (`data/harmonisation.csv`): "
        "a tool offered in only one year is not compared."
    )

# --- View 4: model tracking -------------------------------------------------------------------
shares_view(OBS, model_tracking, "Which model tracking and observability tools?")

# --- Callout ----------------------------------------------------------------------------------
st.info(
    f"Classic ML libraries ({', '.join(NOT_IN_SURVEY)}) are not in the 2026 Stack Overflow questionnaire: "
    "the app cannot say anything about them, good or bad.",
    icon=":material/help:",
)
