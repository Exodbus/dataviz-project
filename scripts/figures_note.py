"""Recomputes the key figures of the scoping note, to check that they are reproducible.

Usage: uv run python scripts/figures_note.py
"""

import pandas as pd

from so_ece.analysis.ai import complex_good_share, share_uses_ai
from so_ece.analysis.compare import compare_items
from so_ece.analysis.multi import share
from so_ece.dataset import load_year
from so_ece.labels import pct, points
from so_ece.population import Filters, apply_region, select_data_profiles, select_other_devs

d25, d26 = load_year(2025), load_year(2026)
f = Filters(region="Europe")
e25, e26 = select_data_profiles(d25, f), select_data_profiles(d26, f)
o26 = select_other_devs(d26, f)

print(f"Data/AI profiles in Europe: {len(e25)} in 2025, {len(e26)} in 2026; other devs 2026: {len(o26)}")
print(f"Data/AI profiles worldwide 2026: {int(d26['is_data'].sum())}; France: {int((d26['is_data'] & (d26['Country'] == 'France')).sum())}")

cmp = pd.concat([
    compare_items(e25, e26, "DatabasesHaveWorkedWith", ["DuckDB"]),
    compare_items(e25, e26, "DevIDEHaveWorkedWith", ["Jupyter Notebook/JupyterLab"]),
])
for _, r in cmp.iterrows():
    print(f"{r['item']}: {pct(r['share_a'])} -> {pct(r['share_b'])} ({points(r['diff'])} ± {r['ci']:.1f}, significant={r['significant']})")

p, n = share(e26, "LanguagesHaveWorkedWith", "Python")
print(f"Python, data/AI profiles Europe 2026: {pct(p)} (n = {n})")
p, n = share_uses_ai(e26)
print(f"Use AI: {pct(p)} (n = {n})")
for df, y in ((e25, 2025), (e26, 2026)):
    p, n = complex_good_share(df)
    print(f"AI good at complex tasks, AI users {y}: {pct(p)} (n = {n})")

fr26 = apply_region(d26, "World")
fr26 = fr26[fr26["Country"] == "France"]
p, n = share(fr26, "LanguagesHaveWorkedWith", "Python")
print(f"France, all developers 2026, Python: {pct(p)} (n = {n})")
