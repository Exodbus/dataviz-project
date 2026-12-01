"""Axe 3 « ML et LLM » : quels modèles et quels outils d'ingénierie ML et LLM enseigner ?

Une fonction par vue de la page. Chaque fonction reçoit une population déjà filtrée
(profils data/IA ou autres développeurs) et renvoie des chiffres : aucun affichage ici.

Questions du sondage utilisées (2026, sauf mention) :
- LLMHaveWorkedWith    : fournisseurs de modèles utilisés
- LearnAI, LearnAIHow  : a-t-on appris l'IA cette année, et comment
- AIOrchHaveWorkedWith : frameworks d'agents (aussi en 2025, sous le nom AIAgentOrchestration)
- AIObsHaveWorkedWith  : suivi et observabilité des modèles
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

# Frameworks d'agents proposés les deux années : seuls ceux-là se comparent entre 2025 et 2026
# (data/harmonisation.csv : « Listes différentes : ne comparer que les outils présents les deux années »).
ORCH_BOTH_YEARS = ["Agno", "AutoGen", "CrewAI", "LangChain", "LangGraph", "Semantic Kernel", "Smolagents"]

# Bibliothèques ML classiques absentes du questionnaire : affichées dans un encadré, pas inventées.
NOT_IN_SURVEY = ["scikit-learn", "PyTorch", "TensorFlow", "XGBoost"]


def models_used(df: pd.DataFrame) -> pd.DataFrame:
    """Vue modèles : part des répondants qui ont utilisé chaque fournisseur de LLM."""
    return shares_table(df, MODELS)


def learned_ai_share(df: pd.DataFrame) -> tuple[float, int]:
    """Vue apprentissage : part (en %) qui a appris l'IA dans l'année, toutes réponses « Yes » confondues."""
    answers = respondents(df, LEARN)
    n = len(answers)
    if n == 0:
        return float("nan"), 0
    return float((answers != LEARN_NO).mean() * 100), n


def learn_ai_how(df: pd.DataFrame) -> pd.DataFrame:
    """Vue apprentissage : par quels moyens ils ont appris l'IA (posée à ceux qui l'ont apprise)."""
    return shares_table(df, LEARN_HOW)


def learning_summary(df: pd.DataFrame) -> dict[str, float]:
    """Les trois chiffres de l'argument pour l'école : appris l'IA, par les outils d'IA, par des cours en ligne."""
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
    """Vue frameworks d'agents : LangChain, LangGraph, etc."""
    return shares_table(df, ORCH)


def agent_frameworks_evolution(
    data_2025: pd.DataFrame, data_2026: pd.DataFrame, others_2025: pd.DataFrame, others_2026: pd.DataFrame
) -> pd.DataFrame:
    """Évolution 2025 -> 2026 des frameworks proposés les deux années, avec intervalle à 95 %.

    Une ligne par framework : l'évolution chez les profils data/IA (share_a, share_b, diff, ci, significant)
    et la même évolution chez les autres développeurs (colonnes o_*), comme groupe de contrôle.
    Le format est celui qu'attend ui_charts.evolution_figure().
    """
    data = compare_items(data_2025, data_2026, ORCH, ORCH_BOTH_YEARS)
    others = compare_items(others_2025, others_2026, ORCH, ORCH_BOTH_YEARS)
    others = others.drop(columns="significant").add_prefix("o_").rename(columns={"o_item": "item"})
    out = data.merge(others, on="item")
    out["label"] = out["item"]
    out["category"] = "Frameworks d'agents"
    out["reading"] = out["significant"].map({True: "Évolution significative", False: "Dans la marge d'incertitude"})
    return out


def model_tracking(df: pd.DataFrame) -> pd.DataFrame:
    """Vue suivi de modèles : MLflow, Langfuse, Weights & Biases, etc."""
    return shares_table(df, OBS)
