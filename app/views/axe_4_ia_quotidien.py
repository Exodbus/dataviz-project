"""Axis 4: AI in everyday work. The page only displays: every computation is in
so_ece/analysis/axe4_ia.py (without Streamlit), tested in tests/test_axe4_ia.py.

Page fully in English, like axes 1 and 3: it does not use header(), population() or pct()
from the shared core (in French) but their English equivalents defined below. Only the
filter bar, shared by every page, stays the core one.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis import axe4_ia as A
from so_ece.labels import HIDDEN, WARNING, sample_status
from so_ece.population import Filters
from ui_charts import MAIN
from ui_data import other_devs, profiles_for
from ui_filters import filter_bar

# --- English versions of the small core helpers ----------------------------------------------
# filter values of the core (in French) -> text displayed in English


def pct(x: float, digits: int = 1) -> str:
    """45.3% (English decimal point); a dash when the value is missing."""
    return "—" if x is None or pd.isna(x) else f"{x:.{digits}f}%"


def points(x: float) -> str:
    """+6.4 pt / −8.7 pt."""
    return "—" if x is None or pd.isna(x) else f"{x:+.1f} pt".replace("-", "−")


def one(x: float) -> str:
    return f"{x:.1f}"


def describe(f: Filters) -> str:
    """English equivalent of Filters.describe(): roles · experience · region."""
    who = ", ".join(f.groups) if f.groups else "data/AI profiles"
    exp = f" · {', '.join(f.exp_bands)}" if f.exp_bands else ""
    return f"{who}{exp} · {f.region}"


def population(n: int, year: int | str, who: str) -> None:
    """Population under a figure, with the same thresholds as the core (30: hidden, 100: caution)."""
    st.caption(f"n = {n:,} · {year} · {who} · volunteer respondents to the Stack Overflow survey")
    status = sample_status(n)
    if status == WARNING:
        st.caption(":orange[:material/warning: Fewer than 100 respondents: interpret with caution.]")
    elif status == HIDDEN:
        st.caption(":red[:material/visibility_off: Fewer than 30 respondents: figure hidden.]")


st.title("4. AI in everyday work")
st.markdown("**ECE question:** what should students learn to use AI well: checking its output, "
            "managing context, choosing their tools?")
f = filter_bar()

# These questions only exist in 2026 (except complex tasks, compared over both years).
YEAR = 2026
if f.period == "2025":
    st.info("The questions of this axis only exist in the 2026 survey: the page shows 2026.", icon=":material/info:")
data = profiles_for(YEAR, f)
others = other_devs(YEAR, f)
who = describe(f)
who_others = "other developers" + (f" · {', '.join(f.exp_bands)}" if f.exp_bands else "") \
    + f" · {f.region}"

OTHERS_COLOR = "#b5b5b5"

# --- Page filter: how the answers of each chart are ordered and which ones are kept ---------------
# Kept in st.session_state ("axe4_order", "axe4_significant") between reruns; not in the URL, since it
# only changes the display. Applies to the six comparison charts, not to the "Key takeaways" box.
c_order, c_signif = st.columns([2, 3], vertical_alignment="bottom")
with c_order:
    order = st.segmented_control(
        "Order of the answers", A.ORDERS, default="Most cited", key="axe4_order", disabled=not f.others,
        help="Largest gaps: answers where data/AI profiles differ most from other developers come first.",
    ) or "Most cited"
with c_signif:
    significant_only = st.toggle(
        "Significant gaps only", key="axe4_significant", disabled=not f.others,
        help="Hides the answers whose gap with other developers stays within the 95% margin.",
    )
if not f.others:
    st.caption("Turn on the comparison with other developers to order the answers by gap.")
    order, significant_only = "Most cited", False


def thousands(n: int) -> str:
    return f"{n:,}"


# --- Shared chart: data/AI profiles next to other developers ----------------------------------
def dumbbell(t: pd.DataFrame, show_others: bool) -> go.Figure:
    """One blue dot (data/AI profiles) and one grey dot (other developers) per answer.
    The line joining them is dark when the gap is significant, light otherwise."""
    t = t.iloc[::-1]  # first answer at the top
    fig = go.Figure()
    if show_others:
        for r in t.itertuples():
            fig.add_shape(
                type="line", x0=r.share_others, x1=r.share_data, y0=r.label, y1=r.label, layer="below",
                line=dict(color="#4a4a4a" if r.significant else "#dcdcdc", width=3 if r.significant else 2),
            )
        fig.add_trace(go.Scatter(
            x=t["share_others"], y=t["label"], mode="markers", name="Other developers",
            marker=dict(size=11, color=OTHERS_COLOR, line=dict(color="white", width=1.5)),
            hovertemplate="%{y}<br>Other developers: %{x:.1f}%<extra></extra>",
        ))
    hover = [
        f"{r.label}<br>Data/AI profiles: {pct(r.share_data)}"
        + (f"<br>Other developers: {pct(r.share_others)}<br>Gap: {points(r.diff)} ± {one(r.ci)}"
           + (" (significant)" if r.significant else " (within the margin)") if show_others else "")
        for r in t.itertuples()
    ]
    fig.add_trace(go.Scatter(
        x=t["share_data"], y=t["label"], mode="markers+text", name="Data/AI profiles",
        marker=dict(size=13, color=MAIN, line=dict(color="white", width=1.5)),
        text=[pct(v, 0) for v in t["share_data"]], textfont=dict(size=12),
        # the label goes on the side opposite the grey dot, so it does not sit on the line
        textposition=["middle left" if show_others and d < o else "middle right"
                      for d, o in zip(t["share_data"], t["share_others"])],
        hovertext=hover, hoverinfo="text",
    ))
    fig.update_layout(
        height=44 * len(t) + 90, margin=dict(l=10, r=30, t=10, b=40),
        xaxis=dict(title="% of respondents to the question", range=[0, 100], ticksuffix="%",
                   gridcolor="rgba(128,128,128,0.2)"),
        yaxis=dict(title=None), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="reversed"),
        showlegend=show_others,
    )
    return fig


def bars_layout(fig: go.Figure) -> go.Figure:
    fig.update_layout(barmode="group", bargap=0.35, height=360, margin=dict(l=10, r=10, t=10, b=40),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      yaxis=dict(range=[0, 100], ticksuffix="%", gridcolor="rgba(128,128,128,0.2)", title=None),
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
    return fig


def comparison_view(key: str, top: int | None = None, note: str = "") -> pd.DataFrame | None:
    """Shows one view: chart, population of both groups, detailed table."""
    t = A.view_table(key, data, others, top)
    n_data = int(t["n_data"].max()) if len(t) else 0
    n_others = int(t["n_others"].max()) if len(t) else 0
    column = A.VIEWS[key][0]
    if sample_status(n_data) == HIDDEN:
        st.warning("Fewer than 30 data/AI profiles answered with these filters: view hidden.",
                   icon=":material/visibility_off:")
        population(n_data, YEAR, who)
        return None
    t = A.arrange(t, order, significant_only)
    if t.empty:
        st.info("No significant gap with other developers on this question with these filters.",
                icon=":material/filter_alt_off:")
        population(n_data, YEAR, who)
        return None
    st.plotly_chart(dumbbell(t, f.others), key=f"ax4-{key}")
    population(n_data, YEAR, who)
    if f.others:
        population(n_others, YEAR, who_others)
        st.caption("Dark line: significant gap (outside the 95% interval) · light line: within the margin of uncertainty.")
    if note:
        st.caption(note)
    with st.expander("Show the table"):
        view = t.rename(columns={
            "label": "Answer", "share_data": "Data/AI profiles (%)", "share_others": "Other devs (%)",
            "diff": "Gap (pt)", "ci": "± (pt)", "significant": "Significant",
        })[["Answer", "Data/AI profiles (%)", "Other devs (%)", "Gap (pt)", "± (pt)", "Significant"]]
        st.dataframe(view, hide_index=True, width="stretch", column_config={
            "Data/AI profiles (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Other devs (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Gap (pt)": st.column_config.NumberColumn(format="%+.1f"),
            "± (pt)": st.column_config.NumberColumn(format="%.1f"),
        })
        st.caption(f"Question `{column}` · several answers allowed: shares do not add up to 100%.")
    return t


def for_the_major(text: str) -> None:
    st.success(f"**For the major:** {text}", icon=":material/school:")


# --- Key takeaways (computed with the current filters) ----------------------------------------
u = A.usage_summary(data, others)
check = A.view_table("verification", data, others)
gaps = A.verification_gaps(check)
errors = A.view_table("erreurs", data, others)
with st.container(border=True):
    st.markdown("**Key takeaways**")
    c1, c2, c3 = st.columns(3)
    with c1:
        p, n = u["uses_data"]
        st.metric("Use AI at work", pct(p) if sample_status(n) != HIDDEN else "—")
        population(n, YEAR, who)
        if f.others:
            st.caption(f"Other developers: {pct(u['uses_others'][0])} (n = {thousands(u['uses_others'][1])})")
    with c2:
        row = check[check["item"] == A.KEY_CHECK]
        if len(row) and sample_status(int(row["n_data"].iloc[0])) != HIDDEN:
            r = row.iloc[0]
            st.metric("Compare it with the existing code", pct(r["share_data"]),
                      f"{r['diff']:+.1f} pt vs other developers", delta_color="normal")
            population(int(r["n_data"]), YEAR, who)
        else:
            st.metric("Compare it with the existing code", "—")
    with c3:
        top_err = errors.iloc[0] if len(errors) else None
        if top_err is not None and sample_status(int(top_err["n_data"])) != HIDDEN:
            st.metric("Costliest error", top_err["label"])
            st.caption(f"Cited by {pct(top_err['share_data'])} of data/AI profiles")
            population(int(top_err["n_data"]), YEAR, who)
    if len(gaps) and f.others:
        listed = ", ".join(f"{g.label.lower()} ({points(g.diff)})" for g in gaps.itertuples())
        st.markdown(
            f"Data/AI profiles use AI as much as or more than other developers, but **check less**: {listed}. "
            "This is the argument behind the end of the message: **teach students to check AI**."
        )

# --- The views -----------------------------------------------------------------------------------
tabs = st.tabs(["Usage", "Tools", "Checking", "Costly errors", "Context", "Complex tasks"])

with tabs[0]:
    st.subheader("Which kinds of AI tools at work?")
    a, b = st.columns(2)
    with a:
        p, n = u["agents_data"]
        st.metric("Use AI agents or automated workflows", pct(p) if sample_status(n) != HIDDEN else "—")
        population(n, YEAR, who)
    with b:
        if f.others:
            p, n = u["agents_others"]
            st.metric("Among other developers", pct(p))
            population(n, YEAR, who_others)
    comparison_view("usage", note="Respondents who do not use AI are in the denominator, not in the chart.")
    for_the_major("data/AI profiles use agents and internal tools more than other developers: this is "
                  "consistent with a course that goes beyond general-purpose chats.")

with tabs[1]:
    st.subheader("Which coding assistants and agents?")
    comparison_view("outils", top=10)
    for_the_major("respondents spread over several tools (in Europe, four are each cited by more than a quarter of them), "
                  "and this question was only added to the survey in 2026: this suggests teaching a method that "
                  "carries over from one tool to the next.")

with tabs[2]:
    st.subheader("What do they do before using an AI answer?")
    comparison_view("verification")
    st.subheader("Does the gap come from a lack of experience?")
    st.caption("If data/AI profiles checked less only because they are younger, the gap would vanish at equal "
               "experience. Share comparing the answer with the existing code, by experience band:")
    by_exp = A.check_by_experience(data, others)
    shown = by_exp[by_exp["n_data"] >= 30]
    if shown.empty:
        st.warning("Fewer than 30 data/AI profiles in each band with these filters: view hidden.")
    else:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=shown["band"], y=shown["share_data"], name="Data/AI profiles", marker_color=MAIN,
                             text=[pct(v, 0) for v in shown["share_data"]], textposition="outside"))
        if f.others:
            fig.add_trace(go.Bar(x=shown["band"], y=shown["share_others"], name="Other developers",
                                 marker_color=OTHERS_COLOR, text=[pct(v, 0) for v in shown["share_others"]],
                                 textposition="outside"))
        st.plotly_chart(bars_layout(fig), key="ax4-exp")
        for r in shown.itertuples():
            verdict = "significant" if r.significant else "within the margin"
            line = f"**{r.band}**: n = {r.n_data} data/AI profiles"
            if f.others:
                line += f", {thousands(r.n_others)} other developers · gap {points(r.diff)} ({verdict})"
            st.caption(line + (" · :orange[fewer than 100 respondents]" if r.n_data < 100 else ""))
        population(int(shown["n_data"].sum()), YEAR, who)
        st.caption("Each band is a small sample: what matters is that the gap points the same way in every band.")
    st.subheader("How much do they trust AI?")
    comparison_view("confiance")
    for_the_major("teach explicit checking habits (review against the existing code, write tests, check security): "
                  "this is where data/AI profiles lag behind other developers.")

with tabs[3]:
    st.subheader("Which AI errors cost them time?")
    comparison_view("erreurs")
    for_the_major("the trap is not code that crashes, it is plausible but wrong code: have students work on AI "
                  "answers to fix, not only on exercises to solve.")

with tabs[4]:
    st.subheader("How do they manage the context given to AI?")
    comparison_view("contexte")
    for_the_major("managing context (notes, reusable prompts, a new chat, choosing the files) can be learned: "
                  "it is a skill in its own right, not a trick.")

with tabs[5]:
    st.subheader("Is AI better at complex tasks than in 2025?")
    ev = A.complex_evolution(profiles_for(2025, f), data, other_devs(2025, f), others)
    if not f.others:
        ev = ev[ev["group"] == "Data/AI profiles"]
    ok = ev[(ev["n_2025"] >= 30) & (ev["n_2026"] >= 30)]
    if ok.empty:
        st.warning("Fewer than 30 respondents with these filters: view hidden.")
    else:
        fig = go.Figure()
        for year, color in ((2025, "#9cc0ee"), (2026, MAIN)):
            fig.add_trace(go.Bar(x=ok["group"], y=ok[f"share_{year}"], name=str(year), marker_color=color,
                                 text=[pct(v, 0) for v in ok[f"share_{year}"]], textposition="outside"))
        st.plotly_chart(bars_layout(fig), key="ax4-complex")
        for r in ok.itertuples():
            verdict = "significant" if r.significant else "within the margin"
            st.caption(f"**{r.group}**: {pct(r.share_2025)} (n = {thousands(r.n_2025)}) → {pct(r.share_2026)} "
                       f"(n = {thousands(r.n_2026)}) · gap {points(r.diff)} ± {one(r.ci)} ({verdict})")
        st.caption(f"AI users who find it good or very good at complex tasks · 2025 and 2026 · {who} · "
                   "volunteer respondents to the Stack Overflow survey")
        if len(ok) == 2 and ok["significant"].all() and abs(ok["diff"].iloc[0] - ok["diff"].iloc[1]) < ok["ci"].max():
            st.caption("Similar rise among data/AI profiles and other developers: AI (or the way people judge it) "
                       "is improving for everyone, not an effect specific to data jobs.")
    st.warning("In 2026 the question was widened to AI agents and only asked to AI users: the comparison is "
               "limited to AI users in both years (see data/harmonisation.csv).", icon=":material/compare_arrows:")
    for_the_major("AI is improving fast on complex tasks: students will use it more and more where an error is "
                  "costly, which makes checking even more important.")
