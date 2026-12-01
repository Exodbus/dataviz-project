"""Tests de l'axe 4 « IA au quotidien » (so_ece/analysis/axe4_ia.py), sur de petites données inventées."""

import pandas as pd

from so_ece.analysis import axe4_ia as A


def _people(n: int, check: int, exp_band: str = "0-5 years", year: int = 2026) -> pd.DataFrame:
    """`n` répondants, dont `check` comparent la réponse de l'IA au code existant."""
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
    assert r["label"] == "La comparer au code existant"
    assert r["n_data"] == 400 and r["n_others"] == 4000


def test_petit_ecart_dans_la_marge():
    t = A.view_table("verification", _people(100, 60), _people(100, 62)).set_index("item")
    assert not t.loc[A.KEY_CHECK, "significant"]


def test_reponses_ecartees_et_denominateur():
    """« Je n'utilise pas l'IA » n'est pas une barre, mais reste dans le dénominateur."""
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
    assert t.loc["6-10 years", "n_data"] == 0  # tranche vide : la page la masque (n < 30)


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
    r = ev.loc["Profils data/IA"]
    assert r["share_2025"] == 100.0 and r["n_2025"] == 1  # le non-utilisateur de 2025 est écarté
    assert r["share_2026"] == 50.0 and r["n_2026"] == 2


def test_verification_gaps_ne_garde_que_les_retards_significatifs():
    t = pd.DataFrame({"label": ["a", "b", "c"], "diff": [-9.0, -2.0, 6.0], "significant": [True, False, True]})
    assert list(A.verification_gaps(t)["label"]) == ["a"]


def test_toutes_les_reponses_traduites():
    """Chaque réponse des questions de l'axe (hors noms d'outils) a un libellé français."""
    for key in ("usage", "verification", "confiance", "erreurs", "contexte"):
        column, exclude = A.VIEWS[key]
        assert column
    assert A.label_fr("Claude Code") == "Claude Code"  # les noms d'outils restent tels quels
    assert A.label_fr("Plausible but wrong code") == "Code plausible mais faux"
