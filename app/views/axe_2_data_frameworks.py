"""Axe 2 : Data Frameworks. Cloud, conteneurs, outillage Python et notebooks."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from so_ece.analysis.axe2_frameworks import (
    ABSENTS_DU_QUESTIONNAIRE,
    GROUPES,
    comparer_populations,
    evolution,
    jupyter,
    nouveaux_en_2026,
    parts_outils,
)
from so_ece.harmonise import warnings_for
from so_ece.labels import HIDDEN, delta, pct, points, sample_status
from ui_axis import header
from ui_charts import MAIN, grouped_shares
from ui_components import harmonisation_warnings, kpi, population
from ui_data import other_devs, profiles_for

GRIS = "#BDB7AC"

f = header(
    "2. Data Frameworks",
    "Quelles plateformes et quel outillage enseigner (cloud, conteneurs, uv, conda, notebooks) ?",
    "axis-2",
    "Erwan",
)

annee = f.level_year
data = profiles_for(annee, f)
autres = other_devs(annee, f) if f.others else None
data25, data26 = profiles_for(2025, f), profiles_for(2026, f)
qui_autres = f"autres développeurs · {f.region}"

# Filtres de l'axe. Le compteur dans la clé sert au bouton Réinitialiser.
if "axe2_version" not in st.session_state:
    st.session_state.axe2_version = 0


def remettre_a_zero():
    st.session_state.axe2_version += 1


v = st.session_state.axe2_version
with st.container(border=True):
    c1, c2, c3 = st.columns([1.6, 3, 1], vertical_alignment="bottom")
    groupe = c1.radio("Groupe d'outils", list(GROUPES), horizontal=True, key=f"axe2_groupe_{v}")
    outils = c2.multiselect("Outils affichés", GROUPES[groupe], default=GROUPES[groupe], key=f"axe2_outils_{v}_{groupe}",
                            placeholder="Choisissez au moins un outil")
    c3.button("Réinitialiser", on_click=remettre_a_zero, width="stretch")

# En 2025, uv et Conda n'étaient pas proposés : on les retire
if annee == 2025:
    absents = nouveaux_en_2026(data25, outils)
    if absents:
        st.info(f"{', '.join(absents)} : pas proposé dans le sondage 2025, donc pas affiché pour cette année.")
    outils = [o for o in outils if o not in absents]

# Indicateurs
py = parts_outils(data, GROUPES["Outillage Python"]).set_index("outil")
cloud = parts_outils(data, GROUPES["Cloud"])
k1, k2, k3 = st.columns(3)
with k1:
    if "uv" in py.index and annee == 2026:
        kpi("Utilisent uv", py.loc["uv", "part"], int(py.loc["uv", "n"]), annee, f.describe())
    else:
        kpi("Utilisent pip", py.loc["pip", "part"], int(py.loc["pip", "n"]), annee, f.describe())
with k2:
    with st.container(border=True):
        j = jupyter(data25, data26)
        masque = min(j["n_a"], j["n_b"]) < 30
        st.metric("Jupyter, 2025 à 2026", "—" if masque else pct(j["share_b"]),
                  delta=None if masque else delta(j["diff"]),
                  help="Part des répondants à la question sur les éditeurs. Écart en points entre 2025 et 2026.")
        population(int(j["n_a"]), 2025, f.describe())
        population(int(j["n_b"]), 2026, f.describe())
with k3:
    premier = cloud.iloc[0]
    titre = f"1er cloud : {premier['outil']}" if sample_status(int(premier["n"])) != HIDDEN else "1er cloud"
    kpi(titre, premier["part"], int(premier["n"]), annee, f.describe())

constat, explorer, donnees = st.tabs(["Le constat", "Explorer", "Données"])

# Le constat : l'outillage Python, profils data face aux autres développeurs
with constat:
    if annee == 2025:
        st.info("uv et Conda ne sont pas dans le sondage 2025 : choisissez la période 2026 pour voir ce constat.")
    elif autres is None:
        st.info("Activez « Comparer aux autres développeurs » pour voir ce constat.")
    else:
        t = comparer_populations(data, autres, GROUPES["Outillage Python"]).set_index("outil")
        n_data, n_autres = int(t["n_data"].iloc[0]), int(t["n_autres"].iloc[0])
        if sample_status(n_data) == HIDDEN:
            st.warning("Moins de 30 profils data ont répondu avec ces filtres : graphique masqué.")
        else:
            st.subheader(f"uv : {pct(t.loc['uv', 'part_data'])} des profils data, "
                         f"contre {pct(t.loc['uv', 'part_autres'])} des autres développeurs")
            ordre = t.sort_values("part_data").index
            fig = go.Figure()
            fig.add_bar(y=ordre, x=t.loc[ordre, "part_autres"], orientation="h", name="Autres développeurs",
                        marker_color=GRIS, text=[pct(x) for x in t.loc[ordre, "part_autres"]], textposition="outside")
            fig.add_bar(y=ordre, x=t.loc[ordre, "part_data"], orientation="h", name="Profils data/IA",
                        marker_color=MAIN, text=[pct(x) for x in t.loc[ordre, "part_data"]], textposition="outside")
            fig.update_layout(barmode="group", height=330, margin=dict(l=10, r=10, t=10, b=30),
                              xaxis=dict(title="% des répondants à la question", range=[0, 100], showgrid=False),
                              legend=dict(orientation="h", y=1.08, x=0, traceorder="reversed"))
            st.plotly_chart(fig)
            population(n_data, annee, f.describe())
            population(n_autres, annee, qui_autres)
            st.caption("uv et Conda n'étaient pas proposés en 2025 : on compare les deux populations sur la même année, "
                       "pas l'évolution.")

    st.subheader("Ce que le sondage ne dit pas")
    st.info(f"{', '.join(ABSENTS_DU_QUESTIONNAIRE)} ne font pas partie du questionnaire : "
            "l'app ne peut rien dire sur ces outils.", icon=":material/help:")

# Explorer : le groupe choisi par le lecteur
with explorer:
    if not outils:
        st.info("Choisissez au moins un outil.")
    else:
        st.subheader(f"{groupe} : part des répondants qui utilisent chaque outil ({annee})")
        series = [(f"Profils data/IA {annee}", data, f.describe())]
        if autres is not None:
            series.append((f"Autres développeurs {annee}", autres, qui_autres))
        longs = []
        for nom, df, qui in series:
            p = parts_outils(df, outils)
            if sample_status(int(p["n"].iloc[0])) != HIDDEN:
                longs.append(p.rename(columns={"outil": "item", "part": "share"}).assign(series=nom))
        if longs:
            st.plotly_chart(grouped_shares(pd.concat(longs)))
        else:
            st.warning("Moins de 30 répondants avec ces filtres : graphique masqué.")
        for nom, df, qui in series:
            population(int(parts_outils(df, outils)["n"].iloc[0]), annee, qui)

        if f.compare:
            st.subheader(f"{groupe} : évolution entre 2025 et 2026, profils data/IA")
            evo = evolution(data25, data26, outils)
            nouveaux = nouveaux_en_2026(data25, outils)
            if nouveaux:
                st.caption(f"Pas d'évolution pour {', '.join(nouveaux)} : pas proposé en 2025.")
            if not evo.empty:
                if min(evo["n_a"].iloc[0], evo["n_b"].iloc[0]) < 30:
                    st.warning("Moins de 30 répondants une des deux années : évolution masquée.")
                else:
                    st.dataframe(
                        pd.DataFrame({
                            "Outil": evo["item"],
                            "2025": evo["share_a"].map(pct),
                            "2026": evo["share_b"].map(pct),
                            "Écart": evo["diff"].map(points),
                            "Marge (95 %)": evo["ci"].map(lambda x: f"± {x:.1f}".replace(".", ",")),
                            "Lecture": ["écart réel" if s else "dans la marge" for s in evo["significant"]],
                        }),
                        hide_index=True, width="stretch",
                    )
                    population(int(evo["n_a"].iloc[0]), 2025, f.describe())
                    population(int(evo["n_b"].iloc[0]), 2026, f.describe())
                    for outil in evo["item"]:
                        harmonisation_warnings(warnings_for("CloudPlatHaveWorkedWith", outil))

        st.subheader("Éditeurs : Jupyter entre 2025 et 2026")
        j = jupyter(data25, data26)
        if min(j["n_a"], j["n_b"]) < 30:
            st.warning("Moins de 30 répondants une des deux années : masqué.")
        else:
            lecture = "écart réel" if j["significant"] else "dans la marge"
            marge = f"{j['ci']:.1f}".replace(".", ",")
            st.markdown(f"Jupyter passe de **{pct(j['share_a'])}** en 2025 à **{pct(j['share_b'])}** en 2026 "
                        f"({points(j['diff'])}, marge ± {marge} pt : {lecture}).")
            population(int(j["n_a"]), 2025, f.describe())
            population(int(j["n_b"]), 2026, f.describe())

# Données : les chiffres derrière les graphiques
with donnees:
    tableau = parts_outils(data, outils) if outils else pd.DataFrame(columns=["outil", "part", "n"])
    st.dataframe(
        pd.DataFrame({
            "Outil": tableau["outil"],
            f"Profils data/IA {annee}": tableau["part"].map(pct),
            "Répondants": tableau["n"],
            "Statut": tableau["n"].map(sample_status),
        }),
        hide_index=True, width="stretch",
    )
    if len(tableau):
        population(int(tableau["n"].iloc[0]), annee, f.describe())
