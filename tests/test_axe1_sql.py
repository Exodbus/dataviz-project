import math

import pandas as pd

from so_ece.analysis.axe1_sql import (
    ANALYTICAL,
    ANALYTICAL_LABEL,
    RELIABLE,
    TOO_FEW,
    TRANSACTIONAL,
    WITHIN,
    analytical_share,
    by_experience,
    by_role,
    compare_populations,
    evolution,
    indicator_share,
    margin,
    used_vs_wanted,
    verdict,
)


def test_marge_regle_du_cours():
    # 2 × √(0,5 × 0,5 / 100) = 0,10, soit 10 points
    assert math.isclose(margin(50, 100), 10.0)
    assert margin(0, 100) == 0
    assert math.isnan(margin(50, 0))


def test_familles_sans_doublon():
    assert len(set(TRANSACTIONAL) | set(ANALYTICAL)) == 12


def test_au_moins_une_base_analytique():
    df = pd.DataFrame({"DatabasesHaveWorkedWith": [
        "PostgreSQL;DuckDB",
        "MySQL",
        "Snowflake;BigQuery",  # deux bases analytiques : compté une seule fois
        "Databricks",          # pas « Databricks SQL » : correspondance exacte
        None,                  # non-réponse : hors dénominateur
    ]})
    p, n = analytical_share(df)
    assert n == 4
    assert math.isclose(p, 50.0)


def test_verdict():
    assert verdict(20, 331, 4.5, 5054, citations=66) == RELIABLE
    assert verdict(58.0, 331, 59.6, 5054, citations=192) == WITHIN
    assert verdict(5.4, 331, 1.1, 5054, citations=18) == TOO_FEW


def test_comparaison_et_seuil_de_citations():
    data = pd.DataFrame({"DatabasesHaveWorkedWith": ["DuckDB"] * 40 + ["PostgreSQL"] * 60 + ["Clickhouse"] * 5})
    others = pd.DataFrame({"DatabasesHaveWorkedWith": ["PostgreSQL"] * 100})
    t = compare_populations(data, others).set_index("item")
    assert t.loc["DuckDB", "citations_data"] == 40
    assert t.loc["DuckDB", "verdict"] == RELIABLE
    assert t.loc["Clickhouse", "verdict"] == TOO_FEW
    assert t.loc["DuckDB", "family"] == "analytique"


def test_utilisee_voulue_masque_appreciee_sous_30():
    data = pd.DataFrame({
        "DatabasesHaveWorkedWith": ["PostgreSQL"] * 40 + ["DuckDB"] * 10,
        "DatabasesWantToWorkWith": ["PostgreSQL"] * 30 + ["MySQL"] * 10 + ["DuckDB"] * 10,
    })
    t = used_vs_wanted(data).set_index("item")
    assert math.isclose(t.loc["PostgreSQL", "admired"], 75.0)
    assert math.isnan(t.loc["DuckDB", "admired"])  # 10 utilisateurs seulement


def test_evolution():
    before = pd.DataFrame({"DatabasesHaveWorkedWith": ["DuckDB"] * 10 + ["PostgreSQL"] * 90})
    after = pd.DataFrame({"DatabasesHaveWorkedWith": ["DuckDB"] * 40 + ["PostgreSQL"] * 60})
    t = evolution(before, after).set_index("item")
    assert math.isclose(t.loc["DuckDB", "gap"], 30.0)
    assert t.loc["DuckDB", "verdict"] == RELIABLE


def test_indicateur_au_choix():
    df = pd.DataFrame({"DatabasesHaveWorkedWith": ["PostgreSQL;DuckDB", "PostgreSQL", "MySQL", None]})
    assert math.isclose(indicator_share(df, ANALYTICAL_LABEL)[0], 100 / 3)
    assert math.isclose(indicator_share(df, "PostgreSQL")[0], 200 / 3)
    assert indicator_share(df, "PostgreSQL")[1] == 3


def test_par_role_et_par_experience():
    data = pd.DataFrame({
        "DatabasesHaveWorkedWith": ["DuckDB", "PostgreSQL", "DuckDB", "DuckDB"],
        "role_group": ["Data engineer et DBA", "Data engineer et DBA", "Data analyst", "Data analyst"],
        "exp_band": ["0-5 ans", "6-10 ans", "0-5 ans", "0-5 ans"],
    })
    others = pd.DataFrame({"DatabasesHaveWorkedWith": ["PostgreSQL", "DuckDB"], "exp_band": ["0-5 ans", "0-5 ans"]})
    r = by_role(data, "DuckDB").set_index("role")
    assert math.isclose(r.loc["Data analyst", "share"], 100.0)   # trié du plus grand au plus petit
    assert r.index[0] == "Data analyst"
    e = by_experience(data, others, "DuckDB", ["0-5 ans"]).set_index("population")
    assert math.isclose(e.loc["data/IA", "share"], 100.0) and e.loc["data/IA", "n"] == 3
    assert math.isclose(e.loc["autres", "share"], 50.0)
