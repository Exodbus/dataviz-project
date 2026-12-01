"""Home: the message for the ECE, four indicators, the France box, two cross views, a table."""

import streamlit as st

from so_ece.analysis.ai import share_uses_ai
from so_ece.analysis.compare import diff_ci
from so_ece.analysis.home import strongest
from so_ece.analysis.multi import share
from so_ece.harmonise import warnings_for
from so_ece.labels import delta, pct, points, thousands
from ui_charts import evolution_figure, used_vs_admired_figure
from ui_components import population
from ui_data import france_all_devs, home, other_devs, profiles_for
from ui_filters import filter_bar

st.title("Which technologies should the Data & AI major teach?")
st.markdown(
    "> **\"Keep Python and SQL, modernise analytical SQL and tooling, "
    "and teach students to check AI.\"**"
)

f = filter_bar()
who = f.describe()
year = f.level_year
table = home(f)
d = profiles_for(year, f)
o = other_devs(year, f)
d25 = profiles_for(2025, f)


def others_line(label: str, p: float, n: int) -> None:
    if f.others:
        prefix = f"{label} " if label else ""
        st.caption(f"Other developers: {prefix}{pct(p)} (n = {thousands(n)})")


# --- Four indicators ---------------------------------------------------------
c1, c2, c3, c4 = st.columns([1.35, 1, 1, 1])
with c1, st.container(border=True):
    st.markdown("**Python and SQL core**")
    a, b = st.columns(2)
    for col, lang in ((a, "Python"), (b, "SQL")):
        p, n = share(d, "LanguagesHaveWorkedWith", lang)
        p25, n25 = share(d25, "LanguagesHaveWorkedWith", lang)
        sig = abs(p - p25) > diff_ci(p25, n25, p, n)
        col.metric(lang, pct(p), delta(p - p25) if f.compare else None, delta_color="normal" if sig else "off",
                   help=None if sig else "2025 → 2026 difference within the margin of error")
    population(n, year, who)
    if f.others:
        po, no = share(o, "LanguagesHaveWorkedWith", "Python")
        so, _ = share(o, "LanguagesHaveWorkedWith", "SQL")
        st.caption(f"Other developers: Python {pct(po)}, SQL {pct(so)} (n = {thousands(no)})")
with c2, st.container(border=True):
    p, n = share_uses_ai(d)
    st.metric("Use AI at work", pct(p))
    population(n, year, who)
    others_line("", *share_uses_ai(o))
    if f.compare:
        st.caption("No change shown: the question changed form between 2025 and 2026.")
for col, direction, title in ((c3, "up", "Strongest significant rise"), (c4, "down", "Strongest significant drop")):
    with col, st.container(border=True):
        r = strongest(table, direction)
        if r is None:
            st.metric(title, "None")
            st.caption("No difference exceeds the margin of error")
            continue
        st.metric(title, r["label"], delta(r["diff"]))
        st.caption(f"2025 → 2026 · {who} · n = {r['n_a']} then {r['n_b']}")
        if f.others:
            st.caption(f"Other developers: {points(r['o_diff'])}"
                       + (" (significant)" if r["o_significant"] else " (within the margin)"))

# --- France box ----------------------------------------------------------------
fr = france_all_devs(2026)
with st.container(border=True):
    st.markdown("**France box · 2026 · all French developers, not only data profiles**")
    a, b, c = st.columns(3)
    for col, (label, (p, n)) in zip(
        (a, b, c),
        [
            ("Python", share(fr, "LanguagesHaveWorkedWith", "Python")),
            ("SQL", share(fr, "LanguagesHaveWorkedWith", "SQL")),
            ("Use AI", share_uses_ai(fr)),
        ],
    ):
        with col:
            st.metric(label, pct(p))
            population(n, 2026, "all developers · France")
    st.caption(
        "France has only 52 data/AI profiles in 2026: too few for a dedicated filter. "
        "An ECE graduate works with the same technologies as in Berlin or London."
    )

# --- Two cross views ------------------------------------------------------------
left, right = st.columns([1.1, 1])
with left:
    st.subheader("What is rising, what is falling (2025 → 2026)")
    st.caption(
        "Bars: data/AI profiles. Green or red: significant difference · grey: within the margin of error. "
        + ("Diamonds: the same change among other developers. If it also shows among them, "
           "it is not a trend specific to data jobs (general trend or sample effect). " if f.others else "")
        + "Click a bar to open its card."
    )
    evo = st.plotly_chart(evolution_figure(table, show_control=f.others), on_select="rerun",
                          selection_mode="points", key="evo")
    st.caption(
        f"n = {thousands(int(table['n_a'].min()))} to {thousands(int(table['n_a'].max()))} in 2025, "
        f"{thousands(int(table['n_b'].min()))} to {thousands(int(table['n_b'].max()))} in 2026 depending on the question · {who}"
        + (f" · other developers: n = {thousands(int(table['o_n_b'].min()))} to {thousands(int(table['o_n_b'].max()))} in 2026"
           if f.others else "")
        + " · volunteer respondents to the Stack Overflow survey · Docker excluded (label changed between the two years)"
    )
with right:
    st.subheader(f"Used × admired ({year})")
    st.caption("Top left: rarely used but highly admired. Labels on the key points, the others on hover.")
    quad = st.plotly_chart(used_vs_admired_figure(table, year), on_select="rerun", selection_mode="points", key="quad")
    st.caption(f"Admired = share of users who want to keep using it, computed from 30 users upwards · {who} · {year}")


# --- Detail card -----------------------------------------------------------------
@st.dialog("Technology card", width="large")
def fiche(label: str) -> None:
    r = table[table["label"] == label].iloc[0]
    st.subheader(f"{r['label']} · {r['category']}")
    a, b, c = st.columns(3)
    a.metric("Used in 2025", pct(r["share_a"]))
    b.metric("Used in 2026", pct(r["share_b"]), delta(r["diff"]))
    c.metric("Wanted in 2026", pct(r["wanted_b"]))
    margin = f"{r['ci']:.1f}"
    verdict = "**significant**" if r["significant"] else "**within the margin of error**"
    st.markdown(f"Difference {points(r['diff'])} ± {margin} pt (95 % interval): {verdict}.")
    st.markdown(f"**Reading:** {r['reading']}.")
    st.caption(f"n = {r['n_a']} in 2025, {r['n_b']} in 2026 · {who} · volunteer respondents to the Stack Overflow survey")
    if f.others:
        st.markdown(
            f"**Other developers:** {pct(r['o_share_a'])} → {pct(r['o_share_b'])}, "
            f"{points(r['o_diff'])} ({'significant' if r['o_significant'] else 'within the margin'})"
        )
        net_margin = f"{r['net_ci']:.1f}"
        st.markdown(
            f"**Net difference** (data/AI profiles − other developers): {points(r['net_diff'])} ± {net_margin} pt, "
            + ("significant." if r["net_significant"] else "within the margin of error.")
        )
        rel = f"{r['rel']:+.0f}%".replace("-", "−")
        o_rel = f"{r['o_rel']:+.0f}%".replace("-", "−")
        st.markdown(f"**Relative to 2025 usage:** {rel} among data/AI profiles, {o_rel} among other developers.")
        st.caption(f"n = {r['o_n_a']} in 2025, {r['o_n_b']} in 2026 · other developers · {f.region}")
    for note in warnings_for(r["column"], r["item"]):
        st.warning(note)


def open_once(source: str, label: str | None) -> None:
    """Opens the card only when the selection changes (otherwise it would reopen on every rerun)."""
    key = f"{source}:{label}"
    if label and st.session_state.get("open_card") != key:
        st.session_state["open_card"] = key
        fiche(label)


for source, event in (("evo", evo), ("quad", quad)):
    pts = event.get("selection", {}).get("points", []) if event else []
    if pts:
        cd = pts[0].get("customdata")
        open_once(source, cd if isinstance(cd, str) else (cd[0] if cd else pts[0].get("y")))

# --- Table -----------------------------------------------------------------------
st.subheader("All tracked technologies")
cols = {"label": "Technology", "category": "Category"}
if f.compare or year == 2025:
    cols["share_a"] = "Used 2025"
if f.compare or year == 2026:
    cols["share_b"] = "Used 2026"
if f.compare:
    cols |= {"diff": "Difference (pt)", "ci": "± (pt)", "reading": "Reading"}
cols |= ({"wanted_b": "Wanted 2026", "admired_b": "Admired 2026"} if year == 2026
         else {"wanted_a": "Wanted 2025", "admired_a": "Admired 2025"})
if f.others:
    cols |= {"o_share_b" if year == 2026 else "o_share_a": f"Other devs {year}"}
    if f.compare:
        cols |= {"o_diff": "Other devs: difference (pt)", "net_diff": "Net difference (pt)", "net_ci": "± net (pt)"}
cols["n_b" if year == 2026 else "n_a"] = f"n {year}"
view = table[list(cols)].rename(columns=cols)
pct_cols = [c for c in view.columns if c.startswith(("Used", "Wanted", "Admired", "Other devs 20"))]
pt_cols = [c for c in view.columns if c in ("Difference (pt)", "Other devs: difference (pt)", "Net difference (pt)")]
margin_cols = [c for c in view.columns if c.startswith("±")]
config = {c: st.column_config.NumberColumn(format="%.1f %%") for c in pct_cols}
config |= {c: st.column_config.NumberColumn(format="%+.1f") for c in pt_cols}
config |= {c: st.column_config.NumberColumn(format="%.1f") for c in margin_cols}
sel = st.dataframe(view, hide_index=True, on_select="rerun", selection_mode="single-row", key="table", width="stretch",
                   column_config=config)
if sel and sel.get("selection", {}).get("rows"):
    open_once("table", view.iloc[sel["selection"]["rows"][0]]["Technology"])
st.caption(f"Shares in % of respondents to each question · {who} · volunteer respondents to the Stack Overflow survey")
