"""Axis 4 "AI in everyday work": one function per view, without Streamlit.

Each view compares data/AI profiles with other developers of the same region and the same
experience (comparison group), with the 95% interval of the gap. The page
app/views/axe_4_ia_quotidien.py only displays these tables.

ECE question: what should students learn to use AI well? The views follow real use:
who uses it, with which tools, what they check, which errors are costly,
how they manage context, and whether AI is improving on complex tasks.
"""

from __future__ import annotations

import math

import pandas as pd

from ..population import EXP_BANDS
from .ai import complex_good_share, share_uses_ai
from .compare import diff_ci
from .multi import share, shares_table

# --- The views of the axis ------------------------------------------------------------
# key -> (survey column, answers left out because they tell the school nothing)
VIEWS: dict[str, tuple[str, tuple[str, ...]]] = {
    "usage": ("AISelect", ("I don’t use AI tools",)),
    "outils": ("AICodeAgentHaveWorkedWith", ("Other, please specify",)),
    "verification": ("AIWorkNext", ("I do not use AI tools.",)),
    "confiance": ("AITrust", ("Not sure / I do not use AI tools",)),
    "erreurs": ("Disruption", ("Other, please specify",)),
    "contexte": ("ContextWork", ("Other, please specify",)),
}

# Answer carrying the message of the axis: checking an AI answer against the existing code
KEY_CHECK = "Compare against codebase context"

# Short English labels for the answers (tool names are kept as they are)
LABELS: dict[str, str] = {
    # AISelect
    "AI coding assistants or coding agents": "Coding assistants or agents",
    "General-purpose AI chat tools": "General-purpose AI chats",
    "AI agents or automated workflows": "AI agents or automated workflows",
    "Internal AI tools built by my company": "Internal company AI tools",
    # AIWorkNext
    "Run it locally": "Run it locally",
    "Compare against codebase context": "Compare it with the existing code",
    "Inspect tests/security implications": "Check tests and security",
    "Read official docs": "Read the official docs",
    "Search Stack Overflow": "Search Stack Overflow",
    "Use as-is": "Use it as is",
    "Ask a coworker": "Ask a coworker",
    # AITrust
    "I trust it when I can easily verify the output": "Trust it when the output is easy to verify",
    "I trust it for many tasks, but not important work decisions": "Trust it for many tasks, not important decisions",
    "I trust it for low-risk work tasks only": "Trust it for low-risk tasks only",
    "I do not trust it for most work tasks": "Do not trust it for most tasks",
    "I trust it for many tasks, including important work decisions": "Trust it, including for important decisions",
    # Disruption
    "Plausible but wrong code": "Plausible but wrong code",
    "Hard-to-review generated code": "Generated code hard to review",
    "Missing context": "Missing context",
    "Hallucinated package/config": "Hallucinated package or config",
    "Incorrect or stale internal knowledge": "Wrong or stale internal knowledge",
    "Outdated APIs": "Outdated APIs",
    "Security/privacy issue": "Security or privacy issue",
    "Poor debugging path": "Poor debugging path",
    "Licensing/source uncertainty": "Unclear licence or source",
    # ContextWork
    "Maintain personal documentation or notes": "Keep personal docs or notes",
    "Keep notes or prompts in a separate document": "Keep notes and prompts in a separate document",
    "Start new AI chats or sessions to reset context": "Start a new chat to reset context",
    "Maintain team documentation or wikis": "Keep team docs or wikis",
    "Ask teammates where to find information": "Ask teammates where information is",
    "Manually select files or documents for AI tools": "Hand-pick the files given to the AI",
    "Copy and paste information between tools": "Copy and paste between tools",
    "Search across multiple tools": "Search across several tools",
    "Reuse saved prompts or templates": "Reuse saved prompts",
    "Limit the context I share because of privacy/security concerns": "Limit shared context (privacy)",
    "I do not do anything specific to manage context": "Nothing specific",
}


def label(item: str) -> str:
    """Short English label of an answer (the answer itself when it has none, e.g. tool names)."""
    return LABELS.get(item, item)


# --- Data/AI profiles <-> other developers --------------------------------------------------
def compare_groups(data: pd.DataFrame, others: pd.DataFrame, column: str,
                   exclude: tuple[str, ...] = (), top: int | None = None) -> pd.DataFrame:
    """One row per answer: share among data/AI profiles, among other developers, and the gap.

    Columns: item, label, share_data, n_data, share_others, n_others, diff (data − others, in points),
    ci (half-width of the 95% interval), significant. Sorted by decreasing share among data profiles.
    The answers are those of data/AI profiles (top `top`), matched word for word among the others.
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
            "item": item, "label": label(item),
            "share_data": pd_, "n_data": nd, "share_others": po, "n_others": no,
            "diff": diff, "ci": ci, "significant": (not math.isnan(ci)) and abs(diff) > ci,
        })
    cols = ["item", "label", "share_data", "n_data", "share_others", "n_others", "diff", "ci", "significant"]
    return pd.DataFrame(rows, columns=cols)


def view_table(key: str, data: pd.DataFrame, others: pd.DataFrame, top: int | None = None) -> pd.DataFrame:
    """Table of one view of the axis (see VIEWS)."""
    column, exclude = VIEWS[key]
    return compare_groups(data, others, column, exclude, top)



# --- Page filter: order of the answers and significant gaps only ------------------------------
ORDERS = ("Most cited", "Largest gaps")


def arrange(t: pd.DataFrame, order: str = "Most cited", significant_only: bool = False) -> pd.DataFrame:
    """Order the rows of a view table, and optionally keep only the significant gaps.

    "Most cited": decreasing share among data/AI profiles (order of compare_groups).
    "Largest gaps": decreasing absolute gap with other developers, whatever its direction.
    """
    if significant_only:
        t = t[t["significant"]]
    if order == "Largest gaps":
        t = t.reindex(t["diff"].abs().sort_values(ascending=False).index)
    return t.reset_index(drop=True)


# --- Usage view -----------------------------------------------------------------------------
def usage_summary(data: pd.DataFrame, others: pd.DataFrame) -> dict[str, tuple[float, int]]:
    """Share using AI at work, and share using agents, for each group."""
    agents = "AI agents or automated workflows"
    return {
        "uses_data": share_uses_ai(data),
        "uses_others": share_uses_ai(others),
        "agents_data": share(data, "AISelect", agents),
        "agents_others": share(others, "AISelect", agents),
    }


# --- Checking view, at equal experience --------------------------------------------------
def check_by_experience(data: pd.DataFrame, others: pd.DataFrame, item: str = KEY_CHECK) -> pd.DataFrame:
    """Share comparing the AI answer with the existing code, by experience band.

    Answers the objection "data profiles check less because they have less experience":
    if the gap holds in every band, it does not come from experience.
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


# --- Complex tasks view, 2025 -> 2026 ----------------------------------------------------
def complex_evolution(d25: pd.DataFrame, d26: pd.DataFrame, o25: pd.DataFrame, o26: pd.DataFrame) -> pd.DataFrame:
    """Share of AI users who find it good at complex tasks, 2025 and 2026.

    complex_good_share() limits 2025 to AI users: in 2026 the question is only asked to them.
    One row per group: share_2025, n_2025, share_2026, n_2026, diff, ci, significant.
    """
    rows = []
    for group, a, b in (("Data/AI profiles", d25, d26), ("Other developers", o25, o26)):
        pa, na = complex_good_share(a)
        pb, nb = complex_good_share(b)
        ci = diff_ci(pa, na, pb, nb)
        rows.append({
            "group": group, "share_2025": pa, "n_2025": na, "share_2026": pb, "n_2026": nb,
            "diff": pb - pa, "ci": ci, "significant": (not math.isnan(ci)) and abs(pb - pa) > ci,
        })
    return pd.DataFrame(rows)


# --- Key takeaways ------------------------------------------------------------------
def verification_gaps(table: pd.DataFrame) -> pd.DataFrame:
    """Checking habits that data/AI profiles have significantly LESS than other developers."""
    return table[table["significant"] & (table["diff"] < 0)].sort_values("diff")
