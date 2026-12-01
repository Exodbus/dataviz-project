# Architecture technique

Ce document est le premier que le jury lit. Il montre où vit chaque fonctionnalité,
et comment une donnée va du fichier brut jusqu'à chaque chiffre affiché.

## Principe

**L'analyse est séparée de l'interface.**

- `src/so_ece/` contient toute la logique : téléchargement, chargement, harmonisation, population, calculs. Ce paquet n'importe pas Streamlit, et il est testé par `tests/`.
- `app/` contient l'interface Streamlit. Les pages (`app/views/`) appellent les fonctions de `so_ece` et affichent le résultat. Elles ne calculent rien elles-mêmes.

## Flux des données

```text
src/so_ece/download.py     ensure_data() : télécharge les CSV 2025 et 2026 dans data/raw/, vérifiés par SHA-256
        │                  (appelé par scripts/download.py, ou par l'app si data/raw/ est vide)
src/so_ece/load.py         read_raw(year) : lit seulement les colonnes utiles
        │
src/so_ece/harmonise.py    harmonise(df, year) : noms de colonnes et libellés 2025 -> 2026,
        │                  d'après data/harmonisation.csv
src/so_ece/population.py   add_population_columns(df) : Europe ou non, groupe de rôle, tranche d'expérience,
        │                  d'après data/europe.csv et data/roles.csv
src/so_ece/dataset.py      load_year(year) = les trois étapes ci-dessus
        │
app/ui_data.py             get_year(year), mis en cache, puis profils data/IA et autres développeurs filtrés
        │
src/so_ece/analysis/       parts, comparaisons, intervalles, groupe de contrôle, indicateurs IA (fonctions pures)
        │
app/views/*.py             affichage : indicateurs, graphiques, tableaux, avec la population sous chaque chiffre
```

## Fonctionnalités et fichiers

| Fonctionnalité | Fichiers et fonctions |
| --- | --- |
| Téléchargement reproductible | `so_ece/download.py` : `FILES` (URL + SHA-256), `ensure_data()`, `missing_files()` ; `scripts/download.py` |
| Téléchargement au premier lancement (déploiement) | `app/ui_data.py` : `ensure_raw_data()`, appelé par `app/streamlit_app.py` |
| Lecture des fichiers | `so_ece/load.py` : `COLUMNS`, `read_raw()` |
| Harmonisation 2025 -> 2026 | `data/harmonisation.csv`, `so_ece/harmonise.py` : `harmonise()`, `warnings_for()` |
| Population (Europe, rôles, expérience) | `data/europe.csv`, `data/roles.csv`, `so_ece/population.py` : `add_population_columns()`, `select_data_profiles()`, `select_other_devs()` |
| Filtres (région, rôles, expérience, période, autres développeurs) | `so_ece/population.py` : `Filters` ; `app/ui_filters.py` : `filter_bar()` |
| Parts sur les questions à choix multiples | `so_ece/analysis/multi.py` : `share()`, `shares_table()`, `admired()` (correspondance exacte après découpage sur « ; ») |
| Évolution 2025 -> 2026 avec intervalle à 95 % | `so_ece/analysis/compare.py` : `diff_ci()`, `compare_items()` |
| Groupe de contrôle (autres développeurs) | `so_ece/analysis/home.py` : `home_table()`, `net_ci()`, `relative_change()`, `trend_reading()` |
| Indicateurs IA | `so_ece/analysis/ai.py` : `share_uses_ai()`, `complex_good_share()` |
| Tableau de l'accueil | `so_ece/catalog.py` : `HOME_ITEMS` ; `so_ece/analysis/home.py` : `home_table()`, `strongest()` |
| Population sous chaque chiffre | `so_ece/labels.py` : `population_label()`, `sample_status()` ; `app/ui_components.py` : `population()` |
| Graphiques | `app/ui_charts.py` : `evolution_figure()`, `used_vs_admired_figure()`, `grouped_shares()` |
| Navigation | `app/streamlit_app.py` : `st.navigation` |
| Accueil | `app/views/accueil.py` |
| Axes 1 à 5 | `app/views/axe_*.py`, gabarit commun `app/ui_axis.py` : `header()`, `starter_view()` |
<<<<<<< HEAD
| Axe 1 : Advanced Data (SQL) | `so_ece/analysis/axe1_sql.py` : `analytical_share()`, `sql_language_share()`, `compare_populations()`, `used_vs_wanted()`, `evolution()` ; `app/views/axe_1_advanced_data.py` ; `tests/test_axe1_sql.py` ; `notebooks/axe1_exploration.ipynb` |
=======
| Axe 4 · IA au quotidien | `so_ece/analysis/axe4_ia.py` : `VIEWS`, `view_table()`, `compare_groups()`, `usage_summary()`, `check_by_experience()`, `complex_evolution()`, `verification_gaps()` ; page `app/views/axe_4_ia_quotidien.py` ; tests `tests/test_axe4_ia.py` ; exploration `notebooks/axe4_exploration.ipynb` |
| Axe 1 : Advanced Data (SQL) | `so_ece/analysis/axe1_sql.py` : `analytical_share()`, `compare_populations()`, `used_vs_wanted()`, `evolution()` ; `app/views/axe_1_advanced_data.py` ; `tests/test_axe1_sql.py` ; `notebooks/axe1_exploration.ipynb` |
>>>>>>> e4218068641678e6427b41e1db0d5a9c6c3ce284
| Exploration | `notebooks/` (un notebook par axe) |
| Vérification des chiffres de la note | `scripts/figures_note.py` |
| Axis 2: Data Frameworks | `so_ece/analysis/axe2_frameworks.py`: `tool_shares()`, `compare_populations()`, `evolution()`, `comparable_tools()`, `new_in_2026()`, `jupyter()`; `app/views/axe_2_data_frameworks.py`; `tests/test_axe2_frameworks.py`; `notebooks/axe2_exploration.ipynb` |

## Axe 4 · IA au quotidien

Question de l'ECE : que faut-il apprendre pour bien utiliser l'IA ? Toutes les vues portent sur 2026
(les questions n'existent pas en 2025), sauf les tâches complexes, comparées sur les deux années.

- **Flux :** `ui_data.profiles_for(2026, f)` et `ui_data.other_devs(2026, f)` → `axe4_ia.view_table(clé, data, others)`
  → un tableau par vue (part chez les profils data/IA, part chez les autres développeurs, écart, intervalle à 95 %)
  → graphique en haltères dans la page, population des deux groupes dessous, tableau détaillé dans un volet.
- **Vues** (dictionnaire `VIEWS`) : usage (`AISelect`), outils (`AICodeAgentHaveWorkedWith`), vérification (`AIWorkNext`),
  confiance (`AITrust`), erreurs coûteuses (`Disruption`), contexte (`ContextWork`), plus `check_by_experience()`
  (l'écart de vérification à expérience égale) et `complex_evolution()` (`AIComplex`, 2025 → 2026).
- **Dénominateur :** les réponses sans information (« I don't use AI tools », « Other ») ne sont pas tracées mais restent
  dans n. Les libellés sont traduits par `LABELS_FR` ; les noms d'outils restent en anglais.
- **Rigueur :** vue masquée sous 30 profils data/IA, tranche d'expérience masquée sous 30, avertissement d'harmonisation
  de `AIComplex` lu dans `data/harmonisation.csv`. Le bandeau « À retenir » est recalculé avec les filtres en cours.
- **Lecture des tâches complexes :** la hausse 2025 → 2026 est la même chez les autres développeurs (+20,3 contre +21,3 points) :
  la page le dit, c'est une tendance générale et pas un effet propre aux profils data.

## Ce qui est en cache, ce qui est en session

| Où | Quoi | Pourquoi |
| --- | --- | --- |
| `st.cache_data` | `get_year(year)` : chaque année téléchargée si besoin, chargée et harmonisée | Lire et harmoniser 80 000 lignes prend quelques secondes : une seule fois par serveur |
| `st.cache_data` | `data_profiles(...)`, `other_devs_cached(...)`, `france_all_devs(...)`, `home_cached(...)` | Les sous-populations et le tableau de l'accueil ne sont recalculés que si les filtres changent |
| `st.cache_resource` | `_download_lock()` | Empêche deux visiteurs de lancer le téléchargement en même temps au premier lancement |
| `st.query_params` (URL) | Région, rôles, expérience, période, autres développeurs | Une vue filtrée se partage par un lien |
| `st.session_state` | `filtres` : les filtres en cours (`ui_filters.current_filters()`) | La navigation entre pages repart d'une URL vide : les filtres sont relus en session puis réécrits dans l'URL |
| `st.session_state` | `fiche_ouverte` : dernière fiche technologie ouverte | Évite que la fiche se rouvre à chaque rerun tant que la sélection ne change pas |
| `lru_cache` (hors Streamlit) | Tables de référence (`europe.csv`, `roles.csv`, `harmonisation.csv`) | Lues une fois par processus |

<<<<<<< HEAD
=======


## Règles de rigueur dans le code

- **Population sous chaque chiffre :** `population()` affiche n, année, population, région et le rappel « répondants volontaires ».
- **Seuils :** `sample_status()` masque sous 30 répondants et avertit sous 100.
- **Dénominateur :** une part se calcule toujours sur les répondants à la question (`respondents()`), jamais sur tous les répondants.
- **Correspondance exacte :** `has_item()` compare les réponses mot pour mot ; une recherche de texte compterait « MicroPython » comme « Python ».
- **Groupe de contrôle :** chaque évolution des profils data/IA est comparée à celle des autres développeurs de la même région et de la même expérience. L'écart net (profils data/IA − autres) a son propre intervalle à 95 % (`net_ci()`). `trend_reading()` ne parle d'évolution « propre aux profils data/IA » ou « plus marquée chez eux » que si cet écart net est significatif ; sinon l'évolution est classée « aussi chez les autres devs » (tendance générale ou effet d'échantillon). La fiche montre aussi l'évolution en proportion de l'usage de départ, car un écart en points dépend du niveau d'usage.
- **Avertissements d'harmonisation :** `warnings_for()` lit les notes `warning:` de `data/harmonisation.csv` (Docker, tâches complexes).
- **Tâches complexes :** `complex_good_share()` limite 2025 aux utilisateurs d'IA, car en 2026 la question ne leur est posée qu'à eux.
- **Questions absentes d'une année :** les vues d'axes l'indiquent au lieu d'afficher un graphique vide.

## Axe 1 : Advanced Data (SQL)

`so_ece/analysis/axe1_sql.py` calcule, sans Streamlit, la part de chaque base chez les profils data/IA et chez les autres devs, l'indicateur « au moins une base analytique », SQL comme langage et l'évolution 2025 → 2026. La marge suit la règle du cours, 2 × √(p(1−p)/n), et un écart n'est retenu que si les deux intervalles ne se chevauchent pas, avec au moins 30 citations. La page `app/views/axe_1_advanced_data.py` ouvre sur un encadré « À retenir » dont les chiffres suivent les filtres, puis affiche ces tableaux en dot plots Plotly. Son filtre propre, les familles de bases affichées, est un `st.segmented_control` (clé `axe1_familles` dans `st.session_state`), pas mis dans l'URL. La page est en anglais : elle remplace `header()`, `kpi()`, `population()` et `pct()` du socle par des versions anglaises définies dans la page ; seule la barre de filtres commune reste en français.


## Axe 2 : Data Frameworks
>>>>>>> e4218068641678e6427b41e1db0d5a9c6c3ce284


## Axis 3: ML and LLM

Four files, on the `axis-3` branch:

- `notebooks/axe3_exploration.ipynb`: the exploration. Which questions exist in each year, model providers, learning AI, agent frameworks and model tracking, with the expected figures from the scoping note next to each result.
- `src/so_ece/analysis/axe3_ml_llm.py`: the computations kept for the app, without Streamlit. One table per view: `models_used()`, `learn_ai_how()`, `agent_frameworks()`, `model_tracking()`; the indicator `learned_ai_share()` (every "Yes" answer to `LearnAI`) and its summary `learning_summary()`; the change `agent_frameworks_evolution()`, with the control group.
- `tests/test_axe3_ml_llm.py`: checks exact matching, non-answers left out of the denominator, the counting of "Yes" answers, the empty population, and that the change ignores tools offered in only one year.
- `app/views/axe_3_ml_llm.py`: the page. It computes nothing; it shows data/AI profiles next to other developers (`grouped_shares()`, `kpi()`, `evolution_figure()`) and puts the population under each view. The "Argument for the school" callout is computed, not hard-coded.

<<<<<<< HEAD
`so_ece/analysis/axe1_sql.py` calcule, sans Streamlit, la part de chaque base chez les profils data/IA et chez les autres devs, l'indicateur « au moins une base analytique », SQL comme langage et l'évolution 2025 → 2026. La marge suit la règle du cours, 2 × √(p(1−p)/n), et un écart n'est retenu que si les deux intervalles ne se chevauchent pas, avec au moins 30 citations. La page `app/views/axe_1_advanced_data.py` ouvre sur un encadré « À retenir » dont les chiffres suivent les filtres, puis affiche ces tableaux en dot plots Plotly. Son filtre propre, les familles de bases affichées, est un `st.segmented_control` (clé `axe1_familles` dans `st.session_state`), pas mis dans l'URL.


## Axis 2: Data Frameworks

The computations live in `so_ece/analysis/axe2_frameworks.py`, without Streamlit. The tools of `CloudPlatHaveWorkedWith` are sorted into three groups (`GROUPS`): cloud, containers and Python tooling.

- `tool_shares()` gives the share of each tool, computed on those who answered the question.
- `compare_populations()` puts data/AI profiles next to other developers, in the same year.
- `evolution()` compares 2025 and 2026 with the 95% margin from `compare_items()`, only for tools already offered in 2025 (`comparable_tools()`).
- `new_in_2026()` lists the tools missing in 2025, such as uv and Conda. The page shows a message for them, instead of a fake rise from 0%.
- `jupyter()` follows Jupyter in `DevIDEHaveWorkedWith`.

The page `app/views/axe_2_data_frameworks.py` shows these results in three tabs: the finding (uv and Conda among data profiles and among other developers), the exploration of the chosen group, and the data with the n.

Its two filters, the tool group and the tools shown, stay on the page and are not put in the URL. Their key holds a counter kept in `st.session_state` (`axis2_version`): the Reset button increases it, and the filters go back to their default value.

The Docker warning comes from `warnings_for()`, and the change table reads Docker as "wording changed" rather than as a real drop. Spark, Airflow, Kafka and dbt are not in the questionnaire, and the page says so.

## Axis 3: ML and LLM

Four files, on the `axis-3` branch:

- `notebooks/axe3_exploration.ipynb`: the exploration. Which questions exist in each year, model providers, learning AI, agent frameworks and model tracking, with the expected figures from the scoping note next to each result.
- `src/so_ece/analysis/axe3_ml_llm.py`: the computations kept for the app, without Streamlit. One table per view: `models_used()`, `learn_ai_how()`, `agent_frameworks()`, `model_tracking()`; the indicator `learned_ai_share()` (every "Yes" answer to `LearnAI`) and its summary `learning_summary()`; the change `agent_frameworks_evolution()`, with the control group.
- `tests/test_axe3_ml_llm.py`: checks exact matching, non-answers left out of the denominator, the counting of "Yes" answers, the empty population, and that the change ignores tools offered in only one year.
- `app/views/axe_3_ml_llm.py`: the page. It computes nothing; it shows data/AI profiles next to other developers (`grouped_shares()`, `kpi()`, `evolution_figure()`) and puts the population under each view. The "Argument for the school" callout is computed, not hard-coded.

Only the agent frameworks question exists in 2025 (`AIAgentOrchestration`, renamed by `data/harmonisation.csv`). Since the answer lists changed, the change only covers the 7 tools offered in both years (`ORCH_BOTH_YEARS`), with the interval on the difference from `compare.py`. Model tracking (n = 90 in Europe) is shown with a warning, and a callout reminds that scikit-learn and PyTorch are not in the questionnaire.

=======
Only the agent frameworks question exists in 2025 (`AIAgentOrchestration`, renamed by `data/harmonisation.csv`). Since the answer lists changed, the change only covers the 7 tools offered in both years (`ORCH_BOTH_YEARS`), with the interval on the difference from `compare.py`. Model tracking (n = 90 in Europe) is shown with a warning, and a callout reminds that scikit-learn and PyTorch are not in the questionnaire.

>>>>>>> e4218068641678e6427b41e1db0d5a9c6c3ce284
The page adds nothing to the cache or the session: it has no widget of its own and only follows the shared filters.