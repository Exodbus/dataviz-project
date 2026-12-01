import math

import pandas as pd

from so_ece.analysis.axe3_ml_llm import (
    ORCH_BOTH_YEARS,
    agent_frameworks,
    agent_frameworks_evolution,
    learn_ai_how,
    learned_ai_share,
    learning_summary,
    model_tracking,
    models_used,
)


def test_modeles_correspondance_exacte_et_denominateur():
    df = pd.DataFrame({"LLMHaveWorkedWith": ["OpenAI;Anthropic", "OpenAI", "Google AI", None]})
    t = models_used(df).set_index("item")
    assert t.loc["OpenAI", "n"] == 3  # la non-réponse ne compte pas
    assert math.isclose(t.loc["OpenAI", "share"], 200 / 3)
    assert math.isclose(t.loc["Anthropic", "share"], 100 / 3)


def test_appris_ia_compte_tous_les_oui():
    df = pd.DataFrame(
        {"LearnAI": ["Yes, at work", "Yes, on my own", "Yes, both on my own and at work", "No", None]}
    )
    assert learned_ai_share(df) == (75.0, 4)


def test_appris_ia_population_vide():
    p, n = learned_ai_share(pd.DataFrame({"LearnAI": [None]}))
    assert math.isnan(p) and n == 0


def test_comment_apprendre():
    df = pd.DataFrame({"LearnAIHow": ["AI CodeGen tools or AI-enabled apps;Blogs or podcasts", "Blogs or podcasts"]})
    t = learn_ai_how(df).set_index("item")
    assert t.loc["Blogs or podcasts", "share"] == 100 and t.loc["AI CodeGen tools or AI-enabled apps", "share"] == 50


def test_resume_apprentissage():
    df = pd.DataFrame(
        {
            "LearnAI": ["Yes, at work", "Yes, on my own", "No", "No"],
            "LearnAIHow": [
                "AI CodeGen tools or AI-enabled apps",
                "Online Courses or Certification (includes all media types);AI CodeGen tools or AI-enabled apps",
                None,
                None,
            ],
        }
    )
    s = learning_summary(df)
    assert s["learned"] == 50 and s["n_learned"] == 4
    assert s["by_ai_tools"] == 100 and s["by_courses"] == 50 and s["n_how"] == 2


def test_frameworks_et_suivi():
    df = pd.DataFrame(
        {
            "AIOrchHaveWorkedWith": ["LangChain;LangGraph", "LangChain", "CrewAI"],
            "AIObsHaveWorkedWith": ["MLflow", "MLflow;Langfuse", None],
        }
    )
    assert agent_frameworks(df).iloc[0]["item"] == "LangChain"
    t = model_tracking(df).set_index("item")
    assert t.loc["MLflow", "share"] == 100 and t.loc["MLflow", "n"] == 2


def test_evolution_limitee_aux_outils_des_deux_annees():
    d25 = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 10 + ["Ollama"] * 90})
    d26 = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 60 + ["Pydantic AI"] * 40})
    autres = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 50 + ["CrewAI"] * 50})
    cmp = agent_frameworks_evolution(d25, d26, autres, autres)
    assert list(cmp["item"]) == ORCH_BOTH_YEARS  # ni Ollama (2025 seul) ni Pydantic AI (2026 seul)
    lc = cmp.set_index("item").loc["LangChain"]
    assert lc["diff"] == 50 and lc["significant"] and lc["reading"] == "Évolution significative"
    assert lc["o_diff"] == 0 and lc["o_n_a"] == 100  # groupe de contrôle stable
