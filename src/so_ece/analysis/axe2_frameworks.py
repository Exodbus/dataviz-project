"""Axis 2: Data Frameworks. Computations for the page, no Streamlit here.

Two survey questions: tools (cloud, containers, package managers) and code editors.
"""

from __future__ import annotations

import pandas as pd

from .compare import compare_items
from .multi import share, split_multi

TOOLS = "CloudPlatHaveWorkedWith"
EDITORS = "DevIDEHaveWorkedWith"
JUPYTER = "Jupyter Notebook/JupyterLab"

# The three tool groups the reader can pick on the page
GROUPS = {
    "Cloud": ["Amazon Web Services (AWS)", "Microsoft Azure", "Google Cloud"],
    "Containers": ["Docker / Docker Compose", "Kubernetes", "Podman"],
    "Python tooling": ["pip", "uv", "Poetry", "Conda"],
}

# Data tools I looked for, but that are not in the questionnaire
NOT_IN_SURVEY = ["Spark", "Airflow", "Kafka", "dbt"]


def tool_shares(df: pd.DataFrame, tools: list[str], column: str = TOOLS) -> pd.DataFrame:
    """Share of each tool among respondents to the question, from most to least used."""
    rows = []
    for tool in tools:
        value, n = share(df, column, tool)
        rows.append({"tool": tool, "share": value, "n": n})
    return pd.DataFrame(rows).sort_values("share", ascending=False, ignore_index=True)


def compare_populations(data: pd.DataFrame, others: pd.DataFrame, tools: list[str],
                        column: str = TOOLS) -> pd.DataFrame:
    """Same year: data/AI profiles next to other developers, tool by tool."""
    d = tool_shares(data, tools, column).rename(columns={"share": "share_data", "n": "n_data"})
    o = tool_shares(others, tools, column).rename(columns={"share": "share_others", "n": "n_others"})
    t = d.merge(o, on="tool")
    t["gap"] = t["share_data"] - t["share_others"]
    return t


def comparable_tools(d25: pd.DataFrame, tools: list[str], column: str = TOOLS) -> list[str]:
    """Keeps only the tools already offered in 2025. The others (uv, Conda) have no possible trend."""
    answers_2025 = set()
    for cell in d25[column].dropna():
        answers_2025.update(split_multi(cell))
    return [t for t in tools if t in answers_2025]


def evolution(d25: pd.DataFrame, d26: pd.DataFrame, tools: list[str], column: str = TOOLS) -> pd.DataFrame:
    """Change between 2025 and 2026, with the 95% margin, for tools offered in both years."""
    return compare_items(d25, d26, column, comparable_tools(d25, tools, column))


def jupyter(d25: pd.DataFrame, d26: pd.DataFrame) -> pd.Series:
    """Jupyter's row: share in 2025 and 2026, gap, margin and significance."""
    return compare_items(d25, d26, EDITORS, [JUPYTER]).iloc[0]


def new_in_2026(d25: pd.DataFrame, tools: list[str], column: str = TOOLS) -> list[str]:
    """Tools that were not offered in 2025 (uv, Conda): their trend cannot be followed."""
    comparable = comparable_tools(d25, tools, column)
    return [t for t in tools if t not in comparable]
