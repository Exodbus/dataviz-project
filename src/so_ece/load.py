"""Reading the raw files: only the columns the app needs."""

from __future__ import annotations

import pandas as pd

from .paths import RAW_FILES

# Columns read, under their original name in each file
COLUMNS = {
    2026: [
        "ResponseId", "Country", "Role", "WorkExp",
        "LanguagesHaveWorkedWith", "LanguagesWantToWorkWith",
        "DatabasesHaveWorkedWith", "DatabasesWantToWorkWith",
        "CloudPlatHaveWorkedWith", "CloudPlatWantToWorkWith",
        "DevIDEHaveWorkedWith", "DevIDEWantToWorkWith",
        "LLMHaveWorkedWith", "AIOrchHaveWorkedWith", "AIObsHaveWorkedWith",
        "AICodeAgentHaveWorkedWith",
        "AISelect", "AITrust", "AIWorkNext", "Disruption", "ContextWork",
        "AIComplex", "AISentiment", "LearnAI", "LearnAIHow",
    ],
    2025: [
        "ResponseId", "Country", "DevType", "WorkExp",
        "LanguageHaveWorkedWith", "LanguageWantToWorkWith",
        "DatabaseHaveWorkedWith", "DatabaseWantToWorkWith",
        "PlatformHaveWorkedWith", "PlatformWantToWorkWith",
        "DevEnvsHaveWorkedWith", "DevEnvsWantToWorkWith",
        "AIAgentOrchestration", "AISelect", "AIComplex", "AISent",
    ],
}


def read_raw(year: int) -> pd.DataFrame:
    """Reads the raw file of one year. Raises a clear error if it has not been downloaded."""
    path = RAW_FILES[year]
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run first: uv run python scripts/download.py"
        )
    return pd.read_csv(path, usecols=COLUMNS[year], low_memory=False)
