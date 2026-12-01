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

import pandas as pd

from .compare import compare_items
from .multi import respondents, shares_table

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


def learning_summary(df: pd.DataFrame) -> dict[str, float]:
    """The three numbers behind the argument for the school: learned AI, through AI tools, through online courses."""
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
    others = others.drop(columns="significant").add_prefix("o_").rename(columns={"o_item": "item"})
    out = data.merge(others, on="item")
    out["label"] = out["item"]
    out["category"] = "Agent frameworks"
    out["reading"] = out["significant"].map({True: "Significant change", False: "Within the margin of error"})
    return out


def model_tracking(df: pd.DataFrame) -> pd.DataFrame:
    """Model tracking view: MLflow, Langfuse, Weights & Biases, etc."""
    return shares_table(df, OBS)
