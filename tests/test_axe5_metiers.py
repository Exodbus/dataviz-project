import math

import pandas as pd

from so_ece.analysis.axe5_metiers import carte, experience, parts_par_role
from so_ece.population import add_population_columns

COL = "LanguagesHaveWorkedWith"
ITEMS = [(COL, "SQL", "SQL", "Langages"), (COL, "Python", "Python", "Langages")]


def test_parts_par_role_sur_les_repondants_et_mot_pour_mot():
    data = pd.DataFrame({
        "role_group": ["A", "A", "A", "B"],
        COL: ["SQL;Python", "MySQL", None, "Python"],
    })
    t = parts_par_role(data, ITEMS).set_index(["role", "techno"])
    assert t.loc[("A", "SQL"), "n"] == 2
    assert t.loc[("A", "SQL"), "part"] == 50
    assert t.loc[("B", "SQL"), "part"] == 0


def test_carte_masque_sous_30_et_garde_l_ordre():
    data = pd.DataFrame({
        "role_group": ["A"] * 30 + ["B"] * 29,
        COL: ["SQL"] * 59,
    })
    parts, effectifs = carte(parts_par_role(data, ITEMS))
    assert list(parts.columns) == ["SQL", "Python"]
    assert parts.loc["A", "SQL"] == 100
    assert math.isnan(parts.loc["B", "SQL"]) and effectifs.loc["B", "SQL"] == 29


def test_experience_sur_les_repondants_5_ans_compte_comme_junior():
    df = add_population_columns(pd.DataFrame({
        "Country": ["France"] * 4,
        "Role": ["Data scientist"] * 4,
        "WorkExp": [2, 5, 12, None],
    }))
    e = experience(df)
    assert e["n"] == 3
    assert math.isclose(e["juniors"], 200 / 3)
    assert e["mediane"] == 5