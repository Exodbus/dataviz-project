import math

import pandas as pd

from so_ece.analysis.axe2_frameworks import (
    comparer_populations,
    evolution,
    nouveaux_en_2026,
    outils_comparables,
    parts_outils,
)

COL = "CloudPlatHaveWorkedWith"


def test_parts_outils_trie_et_garde_le_bon_n():
    df = pd.DataFrame({COL: ["uv;pip", "pip", "Conda", None]})
    t = parts_outils(df, ["uv", "pip", "Conda"])
    assert list(t["outil"]) == ["pip", "uv", "Conda"]  # du plus utilisé au moins utilisé
    assert t["n"].eq(3).all()  # la non-réponse ne compte pas
    assert math.isclose(t.loc[0, "part"], 200 / 3)


def test_comparer_populations_ecart():
    data = pd.DataFrame({COL: ["uv", "uv", "pip", "pip"]})
    autres = pd.DataFrame({COL: ["uv", "pip", "pip", "pip"]})
    t = comparer_populations(data, autres, ["uv"]).iloc[0]
    assert t["part_data"] == 50 and t["part_autres"] == 25 and t["ecart"] == 25


def test_pas_d_evolution_pour_un_outil_absent_en_2025():
    d25 = pd.DataFrame({COL: ["pip", "pip;Poetry"]})
    d26 = pd.DataFrame({COL: ["uv", "pip"]})
    assert outils_comparables(d25, ["pip", "uv", "Poetry"]) == ["pip", "Poetry"]
    assert list(evolution(d25, d26, ["pip", "uv"])["item"]) == ["pip"]


def test_nouveaux_en_2026():
    d25 = pd.DataFrame({COL: ["pip", "Poetry"]})
    assert nouveaux_en_2026(d25, ["pip", "uv", "Conda"]) == ["uv", "Conda"]
