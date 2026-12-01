"""Axis 3 "ML and LLM": which models and which ML / LLM engineering tools should be taught?

One function per view of the page. Each function takes an already filtered population
(data/AI profiles or other developers) and returns numbers: no display here.

Survey questions used (2026 unless stated otherwise):
- LLMHaveWorkedWith    : model providers used
- LearnAI, LearnAIHow  : did they learn AI this year, and how
- AIOrchHaveWorkedWith : agent frameworks (also in 2025, under the name AIAgentOrchestration)
- AIObsHaveWorkedWith  : model tracking and observability
"""

from __future__ import annotations

import math

import pandas as pd

from .compare import compare_items, diff_ci
from .multi import respondents, shares_table, split_multi

MODELS = "LLMHaveWorkedWith"
LEARN = "LearnAI"
LEARN_HOW = "LearnAIHow"
ORCH = "AIOrchHaveWorkedWith"
OBS = "AIObsHaveWorkedWith"

LEARN_NO = "No"
LEARN_BY_AI_TOOLS = "AI CodeGen tools or AI-enabled apps"
LEARN_BY_COURSES = "Online Courses or Certification (includes all media types)"

# Agent frameworks offered in both years: only these can be compared between 2025 and 2026
# (data/harmonisation.csv: the answer lists changed, compare only tools present in both years).
ORCH_BOTH_YEARS = ["Agno", "AutoGen", "CrewAI", "LangChain", "LangGraph", "Semantic Kernel", "Smolagents"]

# Classic ML libraries missing from the questionnaire: mentioned in a callout, never made up.
NOT_IN_SURVEY = ["scikit-learn", "PyTorch", "TensorFlow", "XGBoost"]


def models_used(df: pd.DataFrame) -> pd.DataFrame:
    """Models view: share of respondents who used each LLM provider."""
    return shares_table(df, MODELS)


def several_answers_share(df: pd.DataFrame, column: str, at_least: int = 2) -> tuple[float, int]:
    """Share (in %) of respondents to `column` who ticked at least `at_least` answers, and n.

    Used for the models title: the survey shows directly how many providers each respondent uses.
    """
    answers = respondents(df, column)
    n = len(answers)
    if n == 0:
        return float("nan"), 0
    return float((answers.map(lambda cell: len(split_multi(cell))) >= at_least).mean() * 100), n


def learned_ai_share(df: pd.DataFrame) -> tuple[float, int]:
    """Learning view: share (in %) who learned AI this year, all "Yes" answers combined."""
    answers = respondents(df, LEARN)
    n = len(answers)
    if n == 0:
        return float("nan"), 0
    return float((answers != LEARN_NO).mean() * 100), n


def learn_ai_how(df: pd.DataFrame) -> pd.DataFrame:
    """Learning view: how they learned AI (asked to those who learned it)."""
    return shares_table(df, LEARN_HOW)


def learned_vs_others(data: pd.DataFrame, others: pd.DataFrame) -> dict[str, float]:
    """Learned AI this year: data/AI profiles against other developers, with the 95 % interval of the gap."""
    p, n = learned_ai_share(data)
    po, no = learned_ai_share(others)
    gap = p - po
    ci = diff_ci(po, no, p, n)
    return {"share": p, "n": n, "o_share": po, "o_n": no, "gap": gap, "ci": ci,
            "significant": not math.isnan(ci) and abs(gap) > ci}


def learning_summary(df: pd.DataFrame) -> dict[str, float]:
    """Learned AI (n = respondents to LearnAI), then through AI tools and online courses.

    The last two are shares of a different population: those who answered LearnAIHow (n_how),
    i.e. people who learned AI. Always show both n.
    """
    learned, n_learned = learned_ai_share(df)
    how = learn_ai_how(df).set_index("item")
    n_how = int(how["n"].iloc[0]) if len(how) else 0
    return {
        "learned": learned,
        "n_learned": n_learned,
        "by_ai_tools": float(how["share"].get(LEARN_BY_AI_TOOLS, 0.0)) if n_how else float("nan"),
        "by_courses": float(how["share"].get(LEARN_BY_COURSES, 0.0)) if n_how else float("nan"),
        "n_how": n_how,
    }


def agent_frameworks(df: pd.DataFrame) -> pd.DataFrame:
    """Agent frameworks view: LangChain, LangGraph, etc."""
    return shares_table(df, ORCH)


def agent_frameworks_evolution(
    data_2025: pd.DataFrame, data_2026: pd.DataFrame, others_2025: pd.DataFrame, others_2026: pd.DataFrame
) -> pd.DataFrame:
    """2025 -> 2026 change for the frameworks offered in both years, with a 95 % interval.

    One row per framework: the change among data/AI profiles (share_a, share_b, diff, ci, significant)
    and the same change among other developers (o_* columns), as a control group.
    The format is the one ui_charts.evolution_figure() expects.
    """
    data = compare_items(data_2025, data_2026, ORCH, ORCH_BOTH_YEARS)
    others = compare_items(others_2025, others_2026, ORCH, ORCH_BOTH_YEARS)
    others = others.add_prefix("o_").rename(columns={"o_item": "item"})
    out = data.merge(others, on="item")
    out["label"] = out["item"]
    out["category"] = "Agent frameworks"
    out["reading"] = out["significant"].map({True: "Significant change", False: "Within the margin of error"})
    return out


def significant_changes(evolution: pd.DataFrame) -> list[str]:
    """Frameworks whose 2025 -> 2026 change exceeds its 95 % interval, biggest change first."""
    sig = evolution[evolution["significant"]]
    return list(sig.reindex(sig["diff"].abs().sort_values(ascending=False).index)["item"])


def model_tracking(df: pd.DataFrame) -> pd.DataFrame:
    """Model tracking view: MLflow, Langfuse, Weights & Biases, etc."""
    return shares_table(df, OBS)
