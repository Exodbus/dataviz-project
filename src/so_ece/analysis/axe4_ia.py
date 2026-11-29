"""Axe 4 « IA au quotidien » : une fonction par vue, sans Streamlit.

Chaque vue compare les profils data/IA aux autres développeurs de la même région et de la même
expérience (groupe de comparaison), avec l'intervalle à 95 % de l'écart. La page
app/views/axe_4_ia_quotidien.py ne fait qu'afficher ces tableaux.

Question de l'ECE : que faut-il apprendre pour bien utiliser l'IA ? Les vues suivent l'ordre
d'un usage réel : qui l'utilise, avec quels outils, ce qu'ils vérifient, quelles erreurs coûtent,
comment ils gèrent le contexte, et si l'IA progresse sur les tâches complexes.
"""

from __future__ import annotations

import math

import pandas as pd

from ..population import EXP_BANDS
from .ai import complex_good_share, share_uses_ai
from .compare import diff_ci
from .multi import share, shares_table

# --- Les vues de l'axe ---------------------------------------------------------------
# clé -> (colonne du sondage, réponses écartées car sans information pour l'école)
VIEWS: dict[str, tuple[str, tuple[str, ...]]] = {
    "usage": ("AISelect", ("I don’t use AI tools",)),
    "outils": ("AICodeAgentHaveWorkedWith", ("Other, please specify",)),
    "verification": ("AIWorkNext", ("I do not use AI tools.",)),
    "confiance": ("AITrust", ("Not sure / I do not use AI tools",)),
    "erreurs": ("Disruption", ("Other, please specify",)),
    "contexte": ("ContextWork", ("Other, please specify",)),
}

# Réponse qui porte le message de l'axe : vérifier une réponse de l'IA contre le code existant
KEY_CHECK = "Compare against codebase context"

# Libellés français des réponses (les noms d'outils restent tels quels)
LABELS_FR: dict[str, str] = {
    # AISelect
    "AI coding assistants or coding agents": "Assistants ou agents de code",
    "General-purpose AI chat tools": "Chats IA généralistes",
    "AI agents or automated workflows": "Agents IA ou workflows automatisés",
    "Internal AI tools built by my company": "Outils IA internes à l'entreprise",
    # AIWorkNext
    "Run it locally": "L'exécuter en local",
    "Compare against codebase context": "La comparer au code existant",
    "Inspect tests/security implications": "Vérifier tests et sécurité",
    "Read official docs": "Lire la documentation officielle",
    "Search Stack Overflow": "Chercher sur Stack Overflow",
    "Use as-is": "L'utiliser telle quelle",
    "Ask a coworker": "Demander à un collègue",
    # AITrust
    "I trust it when I can easily verify the output": "Confiance si le résultat se vérifie facilement",
    "I trust it for many tasks, but not important work decisions": "Confiance pour beaucoup de tâches, pas les décisions importantes",
    "I trust it for low-risk work tasks only": "Confiance pour les tâches à faible risque seulement",
    "I do not trust it for most work tasks": "Pas confiance pour la plupart des tâches",
    "I trust it for many tasks, including important work decisions": "Confiance, y compris pour les décisions importantes",
    # Disruption
    "Plausible but wrong code": "Code plausible mais faux",
    "Hard-to-review generated code": "Code généré difficile à relire",
    "Missing context": "Contexte manquant",
    "Hallucinated package/config": "Paquet ou configuration inventés",
    "Incorrect or stale internal knowledge": "Connaissance interne fausse ou périmée",
    "Outdated APIs": "API obsolètes",
    "Security/privacy issue": "Problème de sécurité ou de confidentialité",
    "Poor debugging path": "Mauvaise piste de débogage",
    "Licensing/source uncertainty": "Licence ou source incertaine",
    # ContextWork
    "Maintain personal documentation or notes": "Tenir sa propre documentation ou des notes",
    "Keep notes or prompts in a separate document": "Garder notes et prompts dans un document à part",
    "Start new AI chats or sessions to reset context": "Ouvrir une nouvelle conversation pour repartir de zéro",
    "Maintain team documentation or wikis": "Tenir une documentation d'équipe",
    "Ask teammates where to find information": "Demander aux collègues où trouver l'information",
    "Manually select files or documents for AI tools": "Choisir à la main les fichiers donnés à l'IA",
    "Copy and paste information between tools": "Copier-coller entre outils",
    "Search across multiple tools": "Chercher dans plusieurs outils",
    "Reuse saved prompts or templates": "Réutiliser des prompts enregistrés",
    "Limit the context I share because of privacy/security concerns": "Limiter le contexte partagé (confidentialité)",
    "I do not do anything specific to manage context": "Rien de particulier",
}


def label_fr(item: str) -> str:
    return LABELS_FR.get(item, item)


# --- Comparaison profils data/IA <-> autres développeurs ----------------------------------
def compare_groups(data: pd.DataFrame, others: pd.DataFrame, column: str,
                   exclude: tuple[str, ...] = (), top: int | None = None) -> pd.DataFrame:
    """Une ligne par réponse : part chez les profils data/IA, chez les autres développeurs, écart.

    Colonnes : item, label, share_data, n_data, share_others, n_others, diff (data − autres, en points),
    ci (demi-largeur de l'intervalle à 95 %), significant. Trié par part décroissante chez les profils data.
    Les réponses sont celles des profils data/IA (top `top`), comparées mot pour mot chez les autres.
    """
    t = shares_table(data, column)
    t = t[~t["item"].isin(exclude)]
    if top:
        t = t.head(top)
    rows = []
    for item in t["item"]:
        pd_, nd = share(data, column, item)
        po, no = share(others, column, item)
        ci = diff_ci(po, no, pd_, nd)
        diff = pd_ - po
        rows.append({
            "item": item, "label": label_fr(item),
            "share_data": pd_, "n_data": nd, "share_others": po, "n_others": no,
            "diff": diff, "ci": ci, "significant": (not math.isnan(ci)) and abs(diff) > ci,
        })
    cols = ["item", "label", "share_data", "n_data", "share_others", "n_others", "diff", "ci", "significant"]
    return pd.DataFrame(rows, columns=cols)


def view_table(key: str, data: pd.DataFrame, others: pd.DataFrame, top: int | None = None) -> pd.DataFrame:
    """Tableau d'une vue de l'axe (voir VIEWS)."""
    column, exclude = VIEWS[key]
    return compare_groups(data, others, column, exclude, top)


# --- Vue usage -----------------------------------------------------------------------------
def usage_summary(data: pd.DataFrame, others: pd.DataFrame) -> dict[str, tuple[float, int]]:
    """Part qui utilise l'IA au travail, et part qui utilise des agents, pour chaque groupe."""
    agents = "AI agents or automated workflows"
    return {
        "uses_data": share_uses_ai(data),
        "uses_others": share_uses_ai(others),
        "agents_data": share(data, "AISelect", agents),
        "agents_others": share(others, "AISelect", agents),
    }


# --- Vue vérification, à expérience égale --------------------------------------------------
def check_by_experience(data: pd.DataFrame, others: pd.DataFrame, item: str = KEY_CHECK) -> pd.DataFrame:
    """Part qui compare la réponse de l'IA au code existant, par tranche d'expérience.

    Sert à répondre à l'objection « les profils data vérifient moins parce qu'ils ont moins
    d'expérience » : si l'écart tient dans chaque tranche, il ne vient pas de l'expérience.
    """
    rows = []
    for band in EXP_BANDS:
        d = data[data["exp_band"] == band]
        o = others[others["exp_band"] == band]
        pd_, nd = share(d, "AIWorkNext", item)
        po, no = share(o, "AIWorkNext", item)
        ci = diff_ci(po, no, pd_, nd)
        rows.append({
            "band": band, "share_data": pd_, "n_data": nd, "share_others": po, "n_others": no,
            "diff": pd_ - po, "ci": ci, "significant": (not math.isnan(ci)) and abs(pd_ - po) > ci,
        })
    return pd.DataFrame(rows)


# --- Vue tâches complexes, 2025 -> 2026 ----------------------------------------------------
def complex_evolution(d25: pd.DataFrame, d26: pd.DataFrame, o25: pd.DataFrame, o26: pd.DataFrame) -> pd.DataFrame:
    """Part des utilisateurs d'IA qui la jugent bonne sur les tâches complexes, 2025 et 2026.

    complex_good_share() limite 2025 aux utilisateurs d'IA : en 2026 la question n'est posée qu'à eux.
    Une ligne par groupe : share_2025, n_2025, share_2026, n_2026, diff, ci, significant.
    """
    rows = []
    for group, a, b in (("Profils data/IA", d25, d26), ("Autres développeurs", o25, o26)):
        pa, na = complex_good_share(a)
        pb, nb = complex_good_share(b)
        ci = diff_ci(pa, na, pb, nb)
        rows.append({
            "group": group, "share_2025": pa, "n_2025": na, "share_2026": pb, "n_2026": nb,
            "diff": pb - pa, "ci": ci, "significant": (not math.isnan(ci)) and abs(pb - pa) > ci,
        })
    return pd.DataFrame(rows)


# --- Ce qu'il faut retenir ------------------------------------------------------------------
def verification_gaps(table: pd.DataFrame) -> pd.DataFrame:
    """Réflexes de vérification que les profils data/IA ont significativement MOINS que les autres."""
    return table[table["significant"] & (table["diff"] < 0)].sort_values("diff")
