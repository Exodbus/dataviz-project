"""Tests of axis 4 "AI in everyday work" (so_ece/analysis/axe4_ia.py), on small made-up data."""

import pandas as pd

from so_ece.analysis import axe4_ia as A


def _people(n: int, check: int, exp_band: str = "0-5 years", year: int = 2026) -> pd.DataFrame:
    """`n` respondents, `check` of whom compare the AI answer with the existing code."""
    work_next = ["Run it locally;Compare against codebase context"] * check + ["Run it locally;Use as-is"] * (n - check)
    return pd.DataFrame({
        "AIWorkNext": work_next,
        "AISelect": ["AI agents or automated workflows;General-purpose AI chat tools"] * (n // 2)
        + ["I don’t use AI tools"] * (n - n // 2),
        "exp_band": [exp_band] * n,
        "year": [year] * n,
    })


def test_ecart_et_significativite():
    data, others = _people(400, 230), _people(4000, 2680)  # 57,5 % contre 67,0 %
    t = A.view_table("verification", data, others).set_index("item")
    r = t.loc[A.KEY_CHECK]
    assert round(r["share_data"], 1) == 57.5 and round(r["share_others"], 1) == 67.0
    assert round(r["diff"], 1) == -9.5 and r["significant"]
    assert r["label"] == "Compare it with the existing code"
    assert r["n_data"] == 400 and r["n_others"] == 4000


def test_petit_ecart_dans_la_marge():
    t = A.view_table("verification", _people(100, 60), _people(100, 62)).set_index("item")
    assert not t.loc[A.KEY_CHECK, "significant"]


def test_reponses_ecartees_et_denominateur():
    """'I don't use AI' is not a bar, but it stays in the denominator."""
    data = _people(10, 5)
    t = A.view_table("usage", data, data)
    assert "I don’t use AI tools" not in set(t["item"])
    agents = t.set_index("item").loc["AI agents or automated workflows"]
    assert agents["share_data"] == 50.0 and agents["n_data"] == 10


def test_usage_summary():
    u = A.usage_summary(_people(10, 5), _people(20, 5))
    assert u["uses_data"] == (50.0, 10)
    assert u["agents_others"] == (50.0, 20)


def test_ecart_a_experience_egale():
    data = pd.concat([_people(100, 50, "0-5 years"), _people(100, 60, "Over 10 years")])
    others = pd.concat([_people(1000, 700, "0-5 years"), _people(1000, 700, "Over 10 years")])
    t = A.check_by_experience(data, others).set_index("band")
    assert list(t.index) == ["0-5 years", "6-10 years", "Over 10 years"]
    assert t.loc["0-5 years", "share_data"] == 50.0 and t.loc["0-5 years", "significant"]
    assert t.loc["6-10 years", "n_data"] == 0  # empty band: the page hides it (n < 30)


def test_taches_complexes_limitees_aux_utilisateurs_en_2025():
    d25 = pd.DataFrame({
        "AISelect": ["Yes, I use AI tools daily", "No, and I don't plan to"],
        "AIComplex": ["Very well at handling complex tasks", "Bad at handling complex tasks"],
        "year": [2025, 2025],
    })
    d26 = pd.DataFrame({
        "AISelect": ["AI coding assistants or coding agents"] * 2,
        "AIComplex": ["Good, but not great at handling complex tasks", "Bad at handling complex tasks"],
        "year": [2026, 2026],
    })
    ev = A.complex_evolution(d25, d26, d25, d26).set_index("group")
    r = ev.loc["Data/AI profiles"]
    assert r["share_2025"] == 100.0 and r["n_2025"] == 1  # the 2025 non-user is left out
    assert r["share_2026"] == 50.0 and r["n_2026"] == 2


def test_verification_gaps_ne_garde_que_les_retards_significatifs():
    t = pd.DataFrame({"label": ["a", "b", "c"], "diff": [-9.0, -2.0, 6.0], "significant": [True, False, True]})
    assert list(A.verification_gaps(t)["label"]) == ["a"]


def test_libelles_anglais():
    """Answers get a short English label; tool names are kept as they are."""
    assert A.label("Claude Code") == "Claude Code"
    assert A.label("Hard-to-review generated code") == "Generated code hard to review"
    assert A.label("Compare against codebase context") == "Compare it with the existing code"


def test_filtre_ordre_et_ecarts_significatifs():
    t = pd.DataFrame({"label": ["a", "b", "c"], "share_data": [60.0, 40.0, 20.0],
                      "diff": [2.0, -9.0, 5.0], "significant": [False, True, True]})
    assert list(A.arrange(t)["label"]) == ["a", "b", "c"]
    assert list(A.arrange(t, "Largest gaps")["label"]) == ["b", "c", "a"]
    assert list(A.arrange(t, "Largest gaps", significant_only=True)["label"]) == ["b", "c"]
