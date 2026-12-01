"""Population definition: region, role group, experience band.

Population of the app: data and AI profiles (declared role, data/roles.csv),
compared with other developers. Europe = EU-27, United Kingdom, Switzerland, Norway, Iceland
(data/europe.csv).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import pandas as pd

from .paths import DATA_DIR

OTHERS = "Other developers"
EXP_BANDS = ["0-5 years", "6-10 years", "Over 10 years"]
REGIONS = ["Europe", "World"]
COMPARE = "2025 → 2026"
PERIODS = ["2026", "2025", COMPARE]


@lru_cache(maxsize=1)
def europe_countries() -> frozenset[str]:
    return frozenset(pd.read_csv(DATA_DIR / "europe.csv")["country"])


@lru_cache(maxsize=1)
def role_groups() -> dict[str, str]:
    t = pd.read_csv(DATA_DIR / "roles.csv")
    return dict(zip(t["role"], t["group"]))


def data_groups() -> list[str]:
    return list(dict.fromkeys(role_groups().values()))


def add_population_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["is_europe"] = out["Country"].isin(europe_countries())
    groups = role_groups()
    out["role_group"] = out["Role"].map(lambda r: groups.get(r, OTHERS) if isinstance(r, str) else None)
    out["is_data"] = out["Role"].isin(groups.keys())
    exp = pd.to_numeric(out["WorkExp"], errors="coerce")
    out["work_exp"] = exp
    out["exp_band"] = pd.cut(exp, [-1, 5, 10, 200], labels=EXP_BANDS).astype("object")
    return out


@dataclass(frozen=True)
class Filters:
    region: str = "Europe"
    groups: tuple[str, ...] = field(default_factory=tuple)  # empty = every data/AI profile
    exp_bands: tuple[str, ...] = field(default_factory=tuple)  # empty = every experience level
    period: str = COMPARE  # "2026", "2025" or "2025 → 2026"
    others: bool = True  # also show other developers (comparison group)

    @property
    def compare(self) -> bool:
        return self.period == COMPARE

    @property
    def level_year(self) -> int:
        """Year of the levels shown: 2026 in comparison mode, otherwise the chosen year."""
        return 2026 if self.compare else int(self.period)

    @property
    def years(self) -> tuple[int, ...]:
        return (2025, 2026) if self.compare else (int(self.period),)

    def describe(self) -> str:
        who = ", ".join(self.groups) if self.groups else "data/AI profiles"
        exp = f" · {', '.join(self.exp_bands)}" if self.exp_bands else ""
        return f"{who}{exp} · {self.region}"


def apply_region(df: pd.DataFrame, region: str) -> pd.DataFrame:
    return df[df["is_europe"]] if region == "Europe" else df


def select_data_profiles(df: pd.DataFrame, f: Filters) -> pd.DataFrame:
    out = apply_region(df, f.region)
    out = out[out["is_data"]]
    if f.groups:
        out = out[out["role_group"].isin(f.groups)]
    if f.exp_bands:
        out = out[out["exp_band"].isin(f.exp_bands)]
    return out


def select_other_devs(df: pd.DataFrame, f: Filters) -> pd.DataFrame:
    """Comparison group: other developers from the same region with the same experience."""
    out = apply_region(df, f.region)
    out = out[out["role_group"] == OTHERS]
    if f.exp_bands:
        out = out[out["exp_band"].isin(f.exp_bands)]
    return out
