"""Axe 2 : Data Frameworks. Calculs de la page, sans Streamlit.

Deux questions du sondage : les outils (cloud, conteneurs, paquets) et les éditeurs.
"""

from __future__ import annotations

import pandas as pd

from .compare import compare_items
from .multi import share, split_multi

COLONNE_OUTILS = "CloudPlatHaveWorkedWith"
COLONNE_EDITEURS = "DevIDEHaveWorkedWith"
JUPYTER = "Jupyter Notebook/JupyterLab"

# Les trois groupes d'outils que le lecteur peut choisir sur la page
GROUPES = {
    "Cloud": ["Amazon Web Services (AWS)", "Microsoft Azure", "Google Cloud"],
    "Conteneurs": ["Docker / Docker Compose", "Kubernetes", "Podman"],
    "Outillage Python": ["pip", "uv", "Poetry", "Conda"],
}

# Outils data que j'ai cherchés, mais qui ne sont pas dans le questionnaire
ABSENTS_DU_QUESTIONNAIRE = ["Spark", "Airflow", "Kafka", "dbt"]


def parts_outils(df: pd.DataFrame, outils: list[str], colonne: str = COLONNE_OUTILS) -> pd.DataFrame:
    """Part de chaque outil chez les répondants à la question, du plus utilisé au moins utilisé."""
    lignes = []
    for outil in outils:
        part, n = share(df, colonne, outil)
        lignes.append({"outil": outil, "part": part, "n": n})
    return pd.DataFrame(lignes).sort_values("part", ascending=False, ignore_index=True)


def comparer_populations(data: pd.DataFrame, autres: pd.DataFrame, outils: list[str],
                         colonne: str = COLONNE_OUTILS) -> pd.DataFrame:
    """Même année : profils data/IA face aux autres développeurs, outil par outil."""
    d = parts_outils(data, outils, colonne).rename(columns={"part": "part_data", "n": "n_data"})
    a = parts_outils(autres, outils, colonne).rename(columns={"part": "part_autres", "n": "n_autres"})
    t = d.merge(a, on="outil")
    t["ecart"] = t["part_data"] - t["part_autres"]
    return t


def outils_comparables(d25: pd.DataFrame, outils: list[str], colonne: str = COLONNE_OUTILS) -> list[str]:
    """Garde seulement les outils déjà proposés en 2025. Les autres (uv, Conda) n'ont pas d'évolution possible."""
    reponses_2025 = set()
    for cellule in d25[colonne].dropna():
        reponses_2025.update(split_multi(cellule))
    return [o for o in outils if o in reponses_2025]


def evolution(d25: pd.DataFrame, d26: pd.DataFrame, outils: list[str],
              colonne: str = COLONNE_OUTILS) -> pd.DataFrame:
    """Évolution entre 2025 et 2026, avec la marge à 95 %, pour les outils présents les deux années."""
    return compare_items(d25, d26, colonne, outils_comparables(d25, outils, colonne))


def jupyter(d25: pd.DataFrame, d26: pd.DataFrame) -> pd.Series:
    """La ligne de Jupyter : part en 2025 et 2026, écart, marge et significativité."""
    return compare_items(d25, d26, COLONNE_EDITEURS, [JUPYTER]).iloc[0]


def nouveaux_en_2026(d25: pd.DataFrame, outils: list[str], colonne: str = COLONNE_OUTILS) -> list[str]:
    """Les outils qui n'étaient pas proposés en 2025 (uv, Conda) : on ne peut pas suivre leur évolution."""
    comparables = outils_comparables(d25, outils, colonne)
    return [o for o in outils if o not in comparables]
