"""Axe 5 : Métiers visés. Calculs de la page, sans Streamlit.

Deux vues : les technos par rôle (carte de chaleur) et l'expérience par rôle.
"""

from __future__ import annotations

import pandas as pd

from ..catalog import HOME_ITEMS
from ..labels import MIN_SHOW
from ..population import EXP_BANDS
from .multi import share

JUNIORS = EXP_BANDS[0]


def parts_par_role(data: pd.DataFrame, items: list[tuple[str, str, str, str]] = HOME_ITEMS) -> pd.DataFrame:
    """Part de chaque techno dans chaque rôle, sur les répondants à la question, avec son n."""
    lignes = []
    for role, df in data.groupby("role_group"):
        for colonne, reponse, techno, _ in items:
            part, n = share(df, colonne, reponse)
            lignes.append({"role": role, "techno": techno, "part": part, "n": n})
    return pd.DataFrame(lignes, columns=["role", "techno", "part", "n"])


def carte(t: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tableaux rôle × techno : les parts (vides sous 30 répondants) et les effectifs."""
    ordre = list(dict.fromkeys(t["techno"]))
    parts = t.pivot(index="role", columns="techno", values="part").reindex(columns=ordre)
    effectifs = t.pivot(index="role", columns="techno", values="n").reindex(columns=ordre)
    return parts.where(effectifs >= MIN_SHOW), effectifs


def experience(df: pd.DataFrame) -> dict:
    """Part de 5 ans d'expérience ou moins et médiane, sur ceux qui ont répondu."""
    rep = df.dropna(subset=["work_exp"])
    n = len(rep)
    return {
        "n": n,
        "juniors": 100 * (rep["exp_band"] == JUNIORS).mean() if n else float("nan"),
        "mediane": rep["work_exp"].median(),
    }


def experience_par_role(data: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par rôle : n, part de juniors et médiane."""
    return pd.DataFrame.from_dict(
        {role: experience(df) for role, df in data.groupby("role_group")}, orient="index"
    )