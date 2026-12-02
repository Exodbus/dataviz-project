# Technical architecture

This is the first document the jury reads. It shows where each feature lives,
and how a piece of data travels from the raw file to every number displayed.

## Principle

**The analysis is separated from the interface.**

- `src/so_ece/` contains all the logic: download, loading, harmonisation, population, computations. This package does not import Streamlit, and it is tested by `tests/`.
- `app/` contains the Streamlit interface. The pages (`app/views/`) call the `so_ece` functions and display the result. They compute nothing themselves.

## Data flow

```text
src/so_ece/download.py     ensure_data(): downloads the 2025 and 2026 CSVs into data/raw/, checked with SHA-256
        │                  (called by scripts/download.py, or by the app if data/raw/ is empty)
src/so_ece/load.py         read_raw(year): reads only the useful columns
        │
src/so_ece/harmonise.py    harmonise(df, year): 2025 -> 2026 column names and answer labels,
        │                  from data/harmonisation.csv
src/so_ece/population.py   add_population_columns(df): Europe or not, role group, experience band,
        │                  from data/europe.csv and data/roles.csv
src/so_ece/dataset.py      load_year(year) = the three steps above
        │
app/ui_data.py             get_year(year), cached, then filtered data/AI profiles and other developers
        │
src/so_ece/analysis/       shares, comparisons, intervals, control group, AI indicators (pure functions)
        │
app/views/*.py             display: indicators, charts, tables, with the population under every number
```

## Features and files

| Feature | Files and functions |
| --- | --- |
| Reproducible download | `so_ece/download.py`: `FILES` (URL + SHA-256), `ensure_data()`, `missing_files()`; `scripts/download.py` |
| Download on first launch (deployment) | `app/ui_data.py`: `ensure_raw_data()`, called by `app/streamlit_app.py` |
| Reading the files | `so_ece/load.py`: `COLUMNS`, `read_raw()` |
| 2025 -> 2026 harmonisation | `data/harmonisation.csv`, `so_ece/harmonise.py`: `harmonise()`, `warnings_for()` |
| Population (Europe, roles, experience) | `data/europe.csv`, `data/roles.csv`, `so_ece/population.py`: `add_population_columns()`, `select_data_profiles()`, `select_other_devs()` |
| Filters (region, roles, experience, period, other developers) | `so_ece/population.py`: `Filters`; `app/ui_filters.py`: `filter_bar()` |
| Shares on multiple-choice questions | `so_ece/analysis/multi.py`: `share()`, `shares_table()`, `admired()` (exact matching after splitting on ";") |
| 2025 -> 2026 change with a 95 % interval | `so_ece/analysis/compare.py`: `diff_ci()`, `compare_items()` |
| Control group (other developers) | `so_ece/analysis/home.py`: `home_table()`, `net_ci()`, `relative_change()`, `trend_reading()` |
| AI indicators | `so_ece/analysis/ai.py`: `share_uses_ai()`, `complex_good_share()` |
| Home page table | `so_ece/catalog.py`: `HOME_ITEMS`; `so_ece/analysis/home.py`: `home_table()`, `strongest()` |
| Population under every number | `so_ece/labels.py`: `population_label()`, `sample_status()`, `HIDDEN`, `WARNING`; `app/ui_components.py`: `population()` |
| Charts | `app/ui_charts.py`: `evolution_figure()`, `used_vs_admired_figure()`, `grouped_shares()` |
| Navigation | `app/streamlit_app.py`: `st.navigation` |
| Home page | `app/views/accueil.py` |
| Axes 1 to 5 | `app/views/axe_*.py`, shared template `app/ui_axis.py`: `header()`, `starter_view()` |
| Axis 1: Advanced Data (SQL) | `so_ece/analysis/axe1_sql.py`: `analytical_share()`, `compare_populations()`, `used_vs_wanted()`, `evolution()`; `app/views/axe_1_advanced_data.py`; `tests/test_axe1_sql.py`; `notebooks/axe1_exploration.ipynb` |
| Axis 2: Data Frameworks | `so_ece/analysis/axe2_frameworks.py`: `tool_shares()`, `compare_populations()`, `evolution()`, `comparable_tools()`, `new_in_2026()`, `jupyter()`; `app/views/axe_2_data_frameworks.py`; `tests/test_axe2_frameworks.py`; `notebooks/axe2_exploration.ipynb` |
| Axis 3: ML and LLM | `so_ece/analysis/axe3_ml_llm.py`: `models_used()`, `several_answers_share()`, `learned_ai_share()`, `learned_vs_others()`, `learn_ai_how()`, `learning_summary()`, `agent_frameworks()`, `agent_frameworks_evolution()`, `significant_changes()`, `model_tracking()`; `app/views/axe_3_ml_llm.py`; `tests/test_axe3_ml_llm.py`; `notebooks/axe3_exploration.ipynb` |
| Axis 4: AI in everyday work | `so_ece/analysis/axe4_ia.py`: `VIEWS`, `view_table()`, `compare_groups()`, `usage_summary()`, `check_by_experience()`, `complex_evolution()`, `verification_gaps()`; `app/views/axe_4_ia_quotidien.py`; `tests/test_axe4_ia.py`; `notebooks/axe4_exploration.ipynb` |
| Axis 5: Target jobs | `so_ece/analysis/axe5_metiers.py`: `parts_par_role()`, `carte()`, `experience()`, `experience_par_role()`; `app/views/axe_5_metiers.py`; `tests/test_axe5_metiers.py`; `notebooks/axe5_exploration.ipynb` |
| Exploration | `notebooks/` (one notebook per axis) |
| Check of the scoping note figures | `scripts/figures_note.py` |

## What is cached, what is in the session

| Where | What | Why |
| --- | --- | --- |
| `st.cache_data` | `get_year(year)`: each year downloaded if needed, loaded and harmonised | Reading and harmonising 80,000 rows takes a few seconds: only once per server |
| `st.cache_data` | `data_profiles(...)`, `other_devs_cached(...)`, `france_all_devs(...)`, `home_cached(...)` | The sub-populations and the home page table are only recomputed when the filters change |
| `st.cache_resource` | `_download_lock()` | Prevents two visitors from starting the download at the same time on first launch |
| `st.query_params` (URL) | `region`, `role`, `exp`, `period`, `others` | A filtered view can be shared by a link |
| `st.session_state` | `filters`: the current filters (`ui_filters.current_filters()`) | Navigating between pages starts again from an empty URL: the filters are read back from the session, then written again into the URL |
| `st.session_state` | `axe3_top`: answers shown per chart on axis 3 (axes 1 and 2 keep their own filters too) | Survives reruns without going into the shared URL |
| `st.session_state` | `open_card`: last technology card opened | Prevents the card from reopening on every rerun while the selection does not change |
| `lru_cache` (outside Streamlit) | Reference tables (`europe.csv`, `roles.csv`, `harmonisation.csv`) | Read once per process |

## Rigour rules in the code

- **Population under every number:** `population()` shows n, year, population, region and the "volunteer respondents" reminder.
- **Thresholds:** `sample_status()` returns `HIDDEN` below 30 respondents and `WARNING` below 100. Pages compare against these constants, never against a literal string.
- **Denominator:** a share is always computed on the respondents to the question (`respondents()`), never on all respondents.
- **Exact matching:** `has_item()` compares answers word for word; a text search would count "MicroPython" as "Python".
- **Control group:** each change among data/AI profiles is compared with that of other developers from the same region with the same experience. The net difference (data/AI profiles − others) has its own 95 % interval (`net_ci()`). `trend_reading()` only calls a change "specific to data/AI profiles" or "stronger among data/AI profiles" if this net difference is significant; otherwise the change is classed "also among other devs" (general trend or sample effect). The card also shows the change relative to the starting usage, because a difference in points depends on the level of usage.
- **Harmonisation warnings:** `warnings_for()` reads the `warning:` notes in `data/harmonisation.csv` (Docker, complex tasks).
- **Complex tasks:** `complex_good_share()` limits 2025 to AI users, because in 2026 the question is only asked to them.
- **Questions missing in a year:** the axis views say so instead of showing an empty chart.

## Axis 1: Advanced Data (SQL)

`so_ece/analysis/axe1_sql.py` computes, without Streamlit, the share of each database among data/AI profiles and among other devs, the "at least one analytical database" indicator, SQL as a language and the 2025 → 2026 change. The margin follows the course rule, 2 × √(p(1−p)/n), and a difference is only kept if it exceeds the margin of the difference, 2 × √(p₁(1−p₁)/n₁ + p₂(1−p₂)/n₂) (the test of `compare.py`, with the course factor 2), with at least 30 citations. The page `app/views/axe_1_advanced_data.py` opens with a "Key takeaways" box whose figures follow the filters, then shows these tables as Plotly dot plots. Its own filter, the database families shown, is a `st.segmented_control` (key `axe1_familles` in `st.session_state`), not stored in the URL. The page defines its own `kpi()`, `population()`, `pct()` and `describe()`, and takes the filter bar from the foundation.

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

Four files:

- `notebooks/axe3_exploration.ipynb`: the exploration. Which questions exist in each year, model providers, learning AI, agent frameworks and model tracking, with the expected figures from the scoping note next to each result.
- `src/so_ece/analysis/axe3_ml_llm.py`: the computations kept for the app, without Streamlit. One table per view: `models_used()`, `learn_ai_how()`, `agent_frameworks()`, `model_tracking()`; the indicator `learned_ai_share()` (every "Yes" answer to `LearnAI`), its comparison with other developers `learned_vs_others()` and its summary `learning_summary()`; the change `agent_frameworks_evolution()`, with the control group, and `significant_changes()`; `several_answers_share()` (share who ticked at least two providers).
- `tests/test_axe3_ml_llm.py`: checks exact matching, non-answers left out of the denominator, the counting of "Yes" answers, the empty population, and that the change ignores tools offered in only one year.
- `app/views/axe_3_ml_llm.py`: the page. It computes nothing; it shows data/AI profiles next to other developers (`grouped_shares()`, `kpi()`, `evolution_figure()`) and puts the population under each view. Each title states what to remember and is built from the numbers, so it follows the filters ("LangChain (53.1%) leads agent frameworks, ahead of LangGraph (39.9%)"); with fewer than 30 respondents it falls back to a neutral title. The callout on learning AI is computed too and worded with caution: it shows each share with its own n (583 answered whether they learned AI, 477 said how) and says what the survey does not measure.

Only the agent frameworks question exists in 2025 (`AIAgentOrchestration`, renamed by `data/harmonisation.csv`). Since the answer lists changed, the change only covers the 7 tools offered in both years (`ORCH_BOTH_YEARS`), with the interval on the difference from `compare.py`. Model tracking (n = 90 in Europe) is shown with a warning, and a callout reminds that scikit-learn and PyTorch are not in the questionnaire.

Its own filter, the number of answers shown per chart (Top 5, Top 10, All), is a `st.segmented_control` kept in `st.session_state["axe3_top"]`, not in the URL: it only changes the display, not the numbers.

## Axis 4: AI in everyday work

ECE question: what must be learned to use AI well? All the views cover 2026
(the questions do not exist in 2025), except complex tasks, compared over both years.

- **Flow:** `ui_data.profiles_for(2026, f)` and `ui_data.other_devs(2026, f)` → `axe4_ia.view_table(key, data, others)`
  → one table per view (share among data/AI profiles, share among other developers, difference, 95 % interval)
  → dumbbell chart in the page, population of both groups underneath, detailed table in an expander.
- **Views** (`VIEWS` dictionary): usage (`AISelect`), tools (`AICodeAgentHaveWorkedWith`), checking (`AIWorkNext`),
  trust (`AITrust`), costly errors (`Disruption`), context (`ContextWork`), plus `check_by_experience()`
  (the checking gap at equal experience) and `complex_evolution()` (`AIComplex`, 2025 → 2026).
- **Denominator:** answers without information ("I don't use AI tools", "Other") are not plotted but stay
  in n. Answers get a short English label from `LABELS`; tool names stay as they are.
- **Rigour:** view hidden below 30 data/AI profiles, experience band hidden below 30, harmonisation warning
  for `AIComplex` read from `data/harmonisation.csv`. The "Key takeaways" banner is recomputed with the current filters.
- **Reading complex tasks:** the 2025 → 2026 rise is the same among other developers (+20.3 against +21.3 points):
  the page says so, it is a general trend and not an effect specific to data profiles.


## Axis 5: Target jobs

`so_ece/analysis/axe5_metiers.py` computes, without Streamlit, the share of each home page technology (`HOME_ITEMS`) in each role group, among those who answered the question (`parts_par_role()`), then the role × technology table with the cells under 30 respondents emptied (`carte()`). `experience()` and `experience_par_role()` give the share with 5 years of experience or less (the foundation's first band, `EXP_BANDS[0]`) and the median, among those who answered. The page `app/views/axe_5_metiers.py` only displays these results. Its own filter, the technologies shown, is a page widget (key `axe5_technos` in `st.session_state`), not stored in the URL. No salaries: in Europe, the numbers per role are too small for a reliable median salary.