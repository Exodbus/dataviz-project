import math

import pandas as pd

from so_ece.analysis.axe2_frameworks import (
    comparable_tools,
    compare_populations,
    evolution,
    new_in_2026,
    tool_shares,
)

COL = "CloudPlatHaveWorkedWith"


def test_tool_shares_sorted_with_right_n():
    df = pd.DataFrame({COL: ["uv;pip", "pip", "Conda", None]})
    t = tool_shares(df, ["uv", "pip", "Conda"])
    assert list(t["tool"]) == ["pip", "uv", "Conda"]  # most used first
    assert t["n"].eq(3).all()  # a missing answer does not count
    assert math.isclose(t.loc[0, "share"], 200 / 3)


def test_compare_populations_gap():
    data = pd.DataFrame({COL: ["uv", "uv", "pip", "pip"]})
    others = pd.DataFrame({COL: ["uv", "pip", "pip", "pip"]})
    t = compare_populations(data, others, ["uv"]).iloc[0]
    assert t["share_data"] == 50 and t["share_others"] == 25 and t["gap"] == 25


def test_no_trend_for_a_tool_missing_in_2025():
    d25 = pd.DataFrame({COL: ["pip", "pip;Poetry"]})
    d26 = pd.DataFrame({COL: ["uv", "pip"]})
    assert comparable_tools(d25, ["pip", "uv", "Poetry"]) == ["pip", "Poetry"]
    assert list(evolution(d25, d26, ["pip", "uv"])["item"]) == ["pip"]


def test_new_in_2026():
    d25 = pd.DataFrame({COL: ["pip", "Poetry"]})
    assert new_in_2026(d25, ["pip", "uv", "Conda"]) == ["uv", "Conda"]
