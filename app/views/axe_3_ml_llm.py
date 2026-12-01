"""Axis 3: ML and LLM. Models used, learning AI, agent frameworks, model tracking.

This page computes nothing: the numbers come from so_ece.analysis.axe3_ml_llm.
Each title states what to remember, and is built from the numbers, so it follows the filters.
"""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd
import streamlit as st

from so_ece.analysis.axe3_ml_llm import (
    LEARN,
    LEARN_BY_AI_TOOLS,
    LEARN_BY_COURSES,
    LEARN_HOW,
    MODELS,
    NOT_IN_SURVEY,
    OBS,
    ORCH,
    agent_frameworks,
    agent_frameworks_evolution,
    learn_ai_how,
    learned_ai_share,
    learned_vs_others,
    learning_summary,
    model_tracking,
    models_used,
    several_answers_share,
    significant_changes,
)
from so_ece.labels import HIDDEN, WARNING, pct, sample_status
from ui_axis import header
from ui_charts import evolution_figure, grouped_shares
from ui_components import kpi, population
from ui_data import other_devs, profiles_for

f = header(
    "3. ML and LLM",
    "Which models and which ML / LLM engineering tools should be taught?",
)

# Short labels for the ways of learning AI (display only; the computations keep the survey wording).
LEARN_HOW_SHORT = {
    LEARN_BY_AI_TOOLS: "Using AI tools themselves",
    "Other online resources (e.g. standard search, forum, online community)": "Other online resources",
    "Technical documentation (is generated for/by the tool or system)": "Technical documentation",
    "Colleague or on-the-job training": "Colleagues, on-the-job training",
    "Videos (not associated with specific online course or certification)": "Videos",
    "Blogs or podcasts": "Blogs or podcasts",
    LEARN_BY_COURSES: "Online courses or certification",
    "Stack Overflow or Stack Exchange": "Stack Overflow",
    "Books / Physical media": "Books",
    "Other, please specify": "Other",
    "School (i.e., University, College, etc)": "School, university",
    "Games or coding challenges": "Games, coding challenges",
    "Coding Bootcamp": "Coding bootcamp",
}

# --- Page filter: how many answers each chart shows --------------------------------------------
# Kept in st.session_state["axe3_top"] between reruns; not in the URL (it only changes the display).
TOP = {"Top 5": 5, "Top 10": 10, "All": 50}
shown = st.segmented_control("Answers shown per chart", list(TOP), default="Top 10", key="axe3_top")
top = TOP[shown or "Top 10"]

data = profiles_for(f.level_year, f)
others = other_devs(f.level_year, f)
who = f.describe()
# Population named in the titles: the roles picked in the filter bar, otherwise all data/AI profiles.
profiles = f"{', '.join(f.groups)} profiles" if f.groups else "data/AI profiles"


def visible(t: pd.DataFrame) -> bool:
    """True if the table has at least 30 respondents (below that, numbers are hidden)."""
    return len(t) > 0 and sample_status(int(t["n"].iloc[0])) != HIDDEN


def populations(column: str) -> list[tuple[str, pd.DataFrame, int, str]]:
    """Data/AI profiles of the displayed year, then other developers if the option is on."""
    out = []
    if column in data.columns:
        out.append((f"Data/AI profiles {f.level_year}", data, f.level_year, who))
    if f.others and column in others.columns:
        out.append((f"Other developers {f.level_year}", others, f.level_year, f"other developers · {f.region}"))
    return out


def shares_view(
    column: str,
    compute: Callable[[pd.DataFrame], pd.DataFrame],
    title: str,
    labels: dict[str, str] | None = None,
) -> None:
    """Ranking of the answers to one question, data/AI profiles next to other developers."""
    st.subheader(title)
    available = populations(column)
    if not available:
        st.info(f"This question does not exist in the {f.level_year} survey.", icon=":material/info:")
        return
    parts, captions = [], []
    for name, df, year, pop in available:
        t = compute(df)
        n = int(t["n"].iloc[0]) if len(t) else 0
        captions.append((n, year, pop))
        if sample_status(n) != HIDDEN:
            if labels:
                t = t.assign(item=t["item"].replace(labels))
            parts.append(t.assign(series=name))
    if not parts:
        st.warning("Fewer than 30 respondents with these filters: view hidden.")
    else:
        st.plotly_chart(grouped_shares(pd.concat(parts), top=top))
    for n, year, pop in captions:
        population(n, year, pop)


def leader(t: pd.DataFrame, rank: int = 0, labels: dict[str, str] | None = None, lower: bool = False) -> str:
    """'Name (share)' of the answer at a given rank, for titles. `lower`: for a label inside a sentence."""
    r = t.iloc[rank]
    name = (labels or {}).get(r["item"], r["item"])
    if lower:
        name = name[0].lower() + name[1:]
    return f"{name} ({pct(r['share'])})"


# --- View 1: models used ----------------------------------------------------------------------
if MODELS in data.columns:
    t = models_used(data)
    if visible(t):
        several, _ = several_answers_share(data, MODELS)
        title = (f"{t.iloc[0]['item']}, {t.iloc[1]['item']} and {t.iloc[2]['item']} lead, "
                 f"and {pct(several)} of {profiles} use at least two providers")
    else:
        title = "Model providers used"
else:
    title = "Model providers used"
shares_view(MODELS, models_used, title)
st.caption("Shares add up to more than 100 % because respondents can tick several providers.")

# --- View 2: learning AI ----------------------------------------------------------------------
if LEARN in data.columns:
    cmp = learned_vs_others(data, others)
    if sample_status(cmp["n"]) == HIDDEN:
        st.subheader("Learning AI this year")
    elif f.others and cmp["significant"]:
        word = "more" if cmp["gap"] > 0 else "fewer"
        st.subheader(f"{pct(cmp['share'])} of {profiles} learned AI this year, "
                     f"{word} than other developers ({pct(cmp['o_share'])})")
    else:
        st.subheader(f"{pct(cmp['share'])} of {profiles} learned AI this year")
    cols = st.columns(len(populations(LEARN)))
    for col, (name, df, year, pop) in zip(cols, populations(LEARN)):
        with col:
            value, n = learned_ai_share(df)
            kpi(f"Learned AI this year · {name}", value, n, year, pop)
    if f.others and sample_status(cmp["n"]) != HIDDEN and not cmp["significant"]:
        st.caption("The gap with other developers is within the margin of error.")
else:
    st.subheader("Learning AI this year")
    st.info(f"This question does not exist in the {f.level_year} survey.", icon=":material/info:")

if LEARN_HOW in data.columns and visible(t := learn_ai_how(data)):
    s = learning_summary(data)
    how_title = (f"Among those who learned it, the most common way is {leader(t, labels=LEARN_HOW_SHORT, lower=True)}; "
                 f"online courses: {pct(s['by_courses'])}")
else:
    how_title = "How they learned it"
shares_view(LEARN_HOW, learn_ai_how, how_title, labels=LEARN_HOW_SHORT)
st.caption("Asked only to those who learned AI this year: the base (n) is smaller than for the question above.")

if f.level_year == 2026:
    s = learning_summary(data)
    if sample_status(s["n_how"]) != HIDDEN:
        st.info(
            f"**What this suggests for the school:** {pct(s['learned'])} of {profiles} learned AI this year "
            f"(n = {s['n_learned']:,}). Among those who said how (n = {s['n_how']:,}), {pct(s['by_ai_tools'])} "
            f"learned by using AI tools and {pct(s['by_courses'])} through online courses. "
            "This suggests room for a structured course, but the survey does not measure whether one is missing.",
            icon=":material/school:",
        )
        population(s["n_learned"], 2026, f"{who} · answered whether they learned AI")
        population(s["n_how"], 2026, f"{who} · said how they learned it")

# --- View 3: agent frameworks -----------------------------------------------------------------
if ORCH in data.columns and visible(t := agent_frameworks(data)):
    orch_title = f"{leader(t)} leads agent frameworks, ahead of {leader(t, 1)}"
else:
    orch_title = "Agent frameworks used"
shares_view(ORCH, agent_frameworks, orch_title)

if f.compare:
    d25, d26 = profiles_for(2025, f), profiles_for(2026, f)
    o25, o26 = other_devs(2025, f), other_devs(2026, f)
    evo = agent_frameworks_evolution(d25, d26, o25, o26)
    n_a, n_b = int(evo["n_a"].iloc[0]), int(evo["n_b"].iloc[0])
    if min(n_a, n_b) < 30:
        st.subheader("Agent frameworks, 2025 → 2026")
        st.warning("Fewer than 30 respondents in one of the two years: change hidden.")
    else:
        moved = significant_changes(evo)
        if not moved:
            st.subheader("No agent framework changed significantly between 2025 and 2026")
        else:
            st.subheader(f"Between 2025 and 2026, only {', '.join(moved)} changed significantly")
        st.plotly_chart(evolution_figure(evo, show_control=f.others))
        st.caption(
            "Green or red bar: significant change at 95 %; grey: within the margin of error. "
            "Diamond: the same change among other developers. Only the 7 frameworks offered in both years are compared."
        )
        if f.others:
            rows = evo.set_index("item").loc[moved]
            for item, r in rows.iterrows():
                same = r["o_significant"] and (r["o_diff"] > 0) == (r["diff"] > 0)
                st.caption(f"{item}: " + ("the same change appears among other developers, "
                                          "which suggests a general trend rather than one specific to data/AI profiles."
                                          if same else "no matching change among other developers."))
    population(n_a, 2025, who)
    population(n_b, 2026, who)
    if f.others:
        population(int(evo["o_n_a"].iloc[0]), 2025, f"other developers · {f.region}")
        population(int(evo["o_n_b"].iloc[0]), 2026, f"other developers · {f.region}")

# --- View 4: model tracking -------------------------------------------------------------------
if OBS in data.columns and visible(t := model_tracking(data)):
    obs_title = f"{leader(t)} leads model tracking tools"
    if sample_status(int(t["n"].iloc[0])) == WARNING:
        obs_title += ", on a small sample"
else:
    obs_title = "Model tracking and observability tools"
shares_view(OBS, model_tracking, obs_title)

# --- Callout ----------------------------------------------------------------------------------
st.info(
    f"Classic ML libraries ({', '.join(NOT_IN_SURVEY)}) are not in the 2026 Stack Overflow questionnaire: "
    "the app cannot say anything about them, good or bad.",
    icon=":material/help:",
)
