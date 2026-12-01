import math

import pandas as pd

from so_ece.analysis.axe3_ml_llm import (
    ORCH_BOTH_YEARS,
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


def test_models_exact_match_and_denominator():
    df = pd.DataFrame({"LLMHaveWorkedWith": ["OpenAI;Anthropic", "OpenAI", "Google AI", None]})
    t = models_used(df).set_index("item")
    assert t.loc["OpenAI", "n"] == 3  # the non-answer is not counted
    assert math.isclose(t.loc["OpenAI", "share"], 200 / 3)
    assert math.isclose(t.loc["Anthropic", "share"], 100 / 3)


def test_learned_ai_counts_every_yes():
    df = pd.DataFrame(
        {"LearnAI": ["Yes, at work", "Yes, on my own", "Yes, both on my own and at work", "No", None]}
    )
    assert learned_ai_share(df) == (75.0, 4)


def test_learned_ai_empty_population():
    p, n = learned_ai_share(pd.DataFrame({"LearnAI": [None]}))
    assert math.isnan(p) and n == 0


def test_how_ai_was_learned():
    df = pd.DataFrame({"LearnAIHow": ["AI CodeGen tools or AI-enabled apps;Blogs or podcasts", "Blogs or podcasts"]})
    t = learn_ai_how(df).set_index("item")
    assert t.loc["Blogs or podcasts", "share"] == 100 and t.loc["AI CodeGen tools or AI-enabled apps", "share"] == 50


def test_learning_summary():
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


def test_frameworks_and_tracking():
    df = pd.DataFrame(
        {
            "AIOrchHaveWorkedWith": ["LangChain;LangGraph", "LangChain", "CrewAI"],
            "AIObsHaveWorkedWith": ["MLflow", "MLflow;Langfuse", None],
        }
    )
    assert agent_frameworks(df).iloc[0]["item"] == "LangChain"
    t = model_tracking(df).set_index("item")
    assert t.loc["MLflow", "share"] == 100 and t.loc["MLflow", "n"] == 2


def test_evolution_limited_to_tools_of_both_years():
    d25 = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 10 + ["Ollama"] * 90})
    d26 = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 60 + ["Pydantic AI"] * 40})
    others = pd.DataFrame({"AIOrchHaveWorkedWith": ["LangChain"] * 50 + ["CrewAI"] * 50})
    cmp = agent_frameworks_evolution(d25, d26, others, others)
    assert list(cmp["item"]) == ORCH_BOTH_YEARS  # neither Ollama (2025 only) nor Pydantic AI (2026 only)
    lc = cmp.set_index("item").loc["LangChain"]
    assert lc["diff"] == 50 and lc["significant"] and lc["reading"] == "Significant change"
    assert lc["o_diff"] == 0 and lc["o_n_a"] == 100  # stable control group


def test_several_answers_share():
    df = pd.DataFrame({"LLMHaveWorkedWith": ["OpenAI;Anthropic", "OpenAI", "OpenAI;Google AI;Mistral", None]})
    p, n = several_answers_share(df, "LLMHaveWorkedWith")
    assert n == 3 and math.isclose(p, 200 / 3)


def test_learned_vs_others_gap_and_significance():
    data = pd.DataFrame({"LearnAI": ["Yes, at work"] * 90 + ["No"] * 10})
    others = pd.DataFrame({"LearnAI": ["Yes, at work"] * 500 + ["No"] * 500})
    r = learned_vs_others(data, others)
    assert r["share"] == 90 and r["o_share"] == 50 and r["gap"] == 40 and r["significant"]
    same = learned_vs_others(others, others)
    assert same["gap"] == 0 and not same["significant"]


def test_significant_changes_biggest_first():
    evo = pd.DataFrame({"item": ["A", "B", "C"], "diff": [2.0, -9.0, 5.0], "significant": [False, True, True]})
    assert significant_changes(evo) == ["B", "C"]
