"""Axe 1 « Advanced Data » : PostgreSQL suffit-il, ou faut-il aussi enseigner le SQL analytique ?

Une fonction par vue de la page. Chaque fonction reçoit des populations déjà filtrées
(profils data/IA, autres développeurs) et renvoie des tableaux : aucun affichage ici.
Les calculs reprennent ceux de notebooks/axe1_exploration.ipynb.

Questions du sondage utilisées (2025 et 2026) :
- DatabasesHaveWorkedWith : bases utilisées cette année
- DatabasesWantToWorkWith : bases avec lesquelles on veut travailler l'an prochain

Marge d'erreur : règle du cours, 2 × écart-type / √n, appliquée à une part (écart-type √(p(1−p))).
Un écart est jugé fiable si les deux intervalles (part ± marge) ne se chevauchent pas.
"""

from __future__ import annotations

import math

import pandas as pd

from .multi import admired, has_item, respondents, share

HAVE = "DatabasesHaveWorkedWith"
WANT = "DatabasesWantToWorkWith"

# noms exacts du questionnaire (« Clickhouse », « Amazon Redshift ») : la correspondance est
# exacte, donc un nom mal écrit donne 0 % sans lever d'erreur
TRANSACTIONAL = ["PostgreSQL", "MySQL", "SQLite", "Microsoft SQL Server", "MariaDB", "Oracle"]
ANALYTICAL = ["DuckDB", "BigQuery", "Snowflake", "Databricks SQL", "Clickhouse", "Amazon Redshift"]
FAMILY = {**{b: "transactionnelle" for b in TRANSACTIONAL}, **{b: "analytique" for b in ANALYTICAL}}

# en dessous : verdict « trop peu de citations », et part « appréciée » masquée
MIN_CITATIONS = 30

RELIABLE = "écart fiable"
WITHIN = "dans la marge"
TOO_FEW = "trop peu de citations"


def margin(p: float, n: int) -> float:
    """Marge d'erreur (en points) d'une part p (en %) calculée sur n répondants."""
    if n == 0 or math.isnan(p):
        return float("nan")
    q = p / 100  # en proportion
    # une part = moyenne d'une variable 0/1, d'écart-type √(q(1−q)) ; règle du cours 2 × σ / √n
    # (compare.py dans le socle prend 1,96 au lieu de 2)
    return 100 * 2 * math.sqrt(q * (1 - q) / n)


def verdict(p_a: float, n_a: int, p_b: float, n_b: int, citations: int) -> str:
    """Écart fiable si les intervalles ne se chevauchent pas, et seulement avec assez de citations."""
    if citations < MIN_CITATIONS:
        return TOO_FEW
    # [a − ma, a + ma] et [b − mb, b + mb] disjoints  <=>  |a − b| > ma + mb
    return RELIABLE if abs(p_a - p_b) > margin(p_a, n_a) + margin(p_b, n_b) else WITHIN


def citations(df: pd.DataFrame, base: str, col: str = HAVE) -> int:
    """Nombre de répondants qui citent la base."""
    return int(has_item(respondents(df, col), base).sum())


def analytical_share(df: pd.DataFrame) -> tuple[float, int]:
    """Indicateur principal : % des répondants qui citent au moins une base analytique, et n."""
    answers = respondents(df, HAVE)
    if len(answers) == 0:
        return float("nan"), 0
    # OU logique sur les 6 bases : True dès qu'un répondant en cite une
    at_least_one = pd.Series(False, index=answers.index)
    for base in ANALYTICAL:
        at_least_one |= has_item(answers, base)
    return float(at_least_one.mean() * 100), len(answers)


def compare_populations(data: pd.DataFrame, others: pd.DataFrame) -> pd.DataFrame:
    """Vue « data/IA contre autres » : part de chaque base dans les deux populations, marges et verdict."""
    rows = []
    for base in TRANSACTIONAL + ANALYTICAL:
        p_d, n_d = share(data, HAVE, base)      # share renvoie (part en %, n répondants)
        p_o, n_o = share(others, HAVE, base)
        c = citations(data, base)
        rows.append({
            "item": base,
            "family": FAMILY[base],
            "share_data": p_d,
            "margin_data": margin(p_d, n_d),
            "n_data": n_d,
            "citations_data": c,
            "share_others": p_o,
            "margin_others": margin(p_o, n_o),
            "n_others": n_o,
            "gap": p_d - p_o,
            "verdict": verdict(p_d, n_d, p_o, n_o, c),
        })
    return pd.DataFrame(rows)


def used_vs_wanted(data: pd.DataFrame) -> pd.DataFrame:
    """Vue « utilisée ou voulue » : usage, envie, et part des utilisateurs qui veulent continuer."""
    rows = []
    for base in TRANSACTIONAL + ANALYTICAL:
        used, n_used = share(data, HAVE, base)
        wanted, n_wanted = share(data, WANT, base)
        # admired (socle) : parmi ceux qui ont répondu aux deux questions et utilisent la base,
        # part qui la veut encore ; NaN sous min_users
        liked, n_users = admired(data, HAVE, WANT, base, min_users=MIN_CITATIONS)
        rows.append({
            "item": base,
            "family": FAMILY[base],
            "used": used,
            "n_used": n_used,
            "wanted": wanted,
            "n_wanted": n_wanted,
            "admired": liked,
            "n_users": n_users,
        })
    return pd.DataFrame(rows)


def evolution(before: pd.DataFrame, after: pd.DataFrame) -> pd.DataFrame:
    """Vue « évolution 2025 → 2026 » d'une population : parts des deux années, marges et verdict."""
    rows = []
    for base in TRANSACTIONAL + ANALYTICAL:
        p1, n1 = share(before, HAVE, base)
        p2, n2 = share(after, HAVE, base)
        rows.append({
            "item": base,
            "family": FAMILY[base],
            "share_before": p1,
            "margin_before": margin(p1, n1),
            "share_after": p2,
            "margin_after": margin(p2, n2),
            "gap": p2 - p1,
            # seuil de citations testé sur 2026
            "verdict": verdict(p2, n2, p1, n1, citations(after, base)),
        })
    return pd.DataFrame(rows)


# --- vues par rôle et par expérience ---

ANALYTICAL_LABEL = "Au moins une base analytique"
# choix du filtre propre à la page : l'indicateur principal, puis chaque base
INDICATORS = [ANALYTICAL_LABEL] + TRANSACTIONAL + ANALYTICAL


def indicator_share(df: pd.DataFrame, indicator: str) -> tuple[float, int]:
    """(part en %, n) pour l'indicateur choisi : « au moins une base analytique » ou une base précise."""
    if indicator == ANALYTICAL_LABEL:
        return analytical_share(df)
    return share(df, HAVE, indicator)


def by_role(data: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Vue « par rôle » : part de l'indicateur dans chaque groupe de rôle, avec sa marge."""
    rows = []
    # observed=True : ignore les catégories vides si role_group est catégoriel
    for role, group in data.groupby("role_group", observed=True):
        p, n = indicator_share(group, indicator)
        rows.append({"role": role, "share": p, "margin": margin(p, n), "n": n})
    return pd.DataFrame(rows).sort_values("share", ascending=False, ignore_index=True)


def by_experience(data: pd.DataFrame, others: pd.DataFrame, indicator: str, bands: list[str]) -> pd.DataFrame:
    """Vue « par expérience » : part de l'indicateur par tranche, chez les profils data/IA et les autres."""
    rows = []
    for band in bands:
        for name, df in [("data/IA", data), ("autres", others)]:
            p, n = indicator_share(df[df["exp_band"] == band], indicator)
            rows.append({"band": band, "population": name, "share": p, "margin": margin(p, n), "n": n})
    return pd.DataFrame(rows)
