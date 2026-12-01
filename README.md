# Which technologies should ECE's Data & AI major teach?

Streamlit app analysing the **Stack Overflow Developer Survey 2026**, compared with the 2025 edition.
Final project of the Data Visualisation course (ECE).

**Sponsor:** ECE, which is redesigning its Data & AI major (Advanced Data, Data Frameworks, Machine Learning, and a new "AI in everyday work" course).

**Message:** *"Keep Python and SQL, modernise analytical SQL and tooling, and teach students to check AI."*

**Live app:** https://ece-data-ia.streamlit.app

| Main dashboard | Axis 2: Data Frameworks |
| --- | --- |
| ![Main dashboard](docs/screenshots/dashboard.png) | ![Axis 2](docs/screenshots/axis-2.png) |

## Installation

The project uses [uv](https://docs.astral.sh/uv/) for the Python environment.

- Linux, macOS or WSL: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

```bash
git clone https://github.com/Exodbus/dataviz-project.git
cd dataviz-project
uv sync
uv run python scripts/download.py   # 2025 and 2026 data (≈ 250 MB), checked with SHA-256
```

## Data

The data is never committed: it is downloaded into `data/raw/`, which is in the `.gitignore`.

- 2026: [official Stack Overflow archive](https://github.com/StackExchange/Survey/tree/main/packages/archive/2026), `survey_results_public.csv` and `survey_results_schema.csv`.
- 2025: same archive, `2025` folder, `results.csv` and `schema.csv`.

## Organisation

```text
src/so_ece/
  paths.py        project paths
  download.py     download checked with SHA-256
  load.py         reads the useful columns of both surveys
  harmonise.py    moves the 2025 data to the 2026 vocabulary
  population.py   region, role group, experience
  dataset.py      load_year(): raw -> harmonised -> population columns
  labels.py       display formats and sample-size thresholds
  catalog.py      technologies tracked on the home page
  analysis/       shares, comparisons, AI indicators, one module per axis
data/
  harmonisation.csv   2025 <-> 2026 mappings
  europe.csv          countries counted as Europe
  roles.csv           data/AI roles and their groups
app/                  Streamlit interface (no computation here)
scripts/              download and check of the key figures
notebooks/            exploration notebooks, one per axis
tests/                tests of the analysis logic
docs/architecture.md  technical architecture
```

## 2025 / 2026 harmonisation

The two surveys do not always use the same column names or the same answers. For example, `LanguageHaveWorkedWith` in 2025 is called `LanguagesHaveWorkedWith` in 2026, and `Docker` became `Docker / Docker Compose`.

All these mappings are in `data/harmonisation.csv`, not in the code. When a question changed between the two years (Docker, AI on complex tasks), the app shows a warning.

For shares, answers are split on ";" and then compared word for word. Otherwise "MicroPython" would be counted as "Python".

## Population

- Default region: Europe (EU-27, United Kingdom, Switzerland, Norway, Iceland), listed in `data/europe.csv`.
- Data/AI profiles: the roles in `data/roles.csv`, in 6 groups (DBAs are grouped with data engineers, too few on their own).
- Professional experience in three bands: 0-5 years, 6-10 years, over 10 years.
- Fewer than 30 respondents: figure hidden; between 30 and 100: shown with a warning (`src/so_ece/labels.py`).
- Respondents are volunteers: no share is presented as that of all developers.

`load_year(2026)` (`src/so_ece/dataset.py`) reads, harmonises and adds these columns in one go.

## Comparisons, AI indicators and tests

The computations shared by the home page and the axes are in `src/so_ece/analysis/`, without Streamlit:

- `compare.py`: difference between two shares (2025 → 2026, or data/AI profiles against other developers), with its 95 % interval.
- `ai.py`: share who use AI, and share who rate it good at complex tasks (limited to AI users in both years, because the 2026 question is only asked to them).
- `home.py`: home page table. Each change is compared with that of other developers (control group): a rise is called "specific to data/AI profiles" only if the net difference is itself significant.
- `src/so_ece/catalog.py`: the technologies tracked on the home page (Docker excluded, its label changed).

A difference is significant if it exceeds its 95 % interval. Otherwise it is shown as "within the margin of error".

Run the tests with `uv run pytest`; `uv run python scripts/figures_note.py` recomputes the key figures of the scoping note.

## Notebooks

`notebooks/00_prise_en_main.ipynb` shows how to load a population and compute a share, a change and the control group with the foundation's functions. Each member adds the notebook of their axis; the rules are in `notebooks/README.md`.

## The 5 axes

| Axis | Page | Owner | Key finding (data/AI profiles, Europe, 2026) |
| --- | --- | --- | --- |
| 1. Advanced Data (SQL) | `app/views/axe_1_advanced_data.py` | Corentin | 45.3% use at least one analytical database (DuckDB, BigQuery, Snowflake, Databricks SQL), against 14.5% of other developers; PostgreSQL stays first (58.0%). |
| 2. Data Frameworks | `app/views/axe_2_data_frameworks.py` | Erwan | 49.8% use uv, against 21.4% of other developers; Jupyter falls from 43.7% to 32.0% between 2025 and 2026. |
| 3. ML and LLM | `app/views/axe_3_ml_llm.py` | Alexandre | LangChain (53.1%) leads agent frameworks and MLflow (44.4%) model tracking; 83.4% learned AI this year, mostly by using AI tools. |
| 4. AI in everyday work | `app/views/axe_4_ia_quotidien.py` | Lyam | 87.3% use AI at work but check less than other developers: tests and security (−9.0 pt), comparison with the existing code (−8.7 pt). |
| 5. Target jobs | `app/views/axe_5_metiers.py` | Paul | Juniors (5 years of experience or less) are as present as among other developers (21.6% against 22.1%); per-role samples stay small (28 to 134). |

Figures with the default filters; they change with the filters in the app.

## Run the app

```bash
uv run streamlit run app/streamlit_app.py   # http://localhost:8501
```

If the data has not been downloaded, the app does it itself on first launch. The interface is in `app/` and performs no computation: the computations stay in `src/so_ece/`. The architecture (data flow, cache, session) is described in `docs/architecture.md`.

| Filter | Values | Default |
| --- | --- | --- |
| Region | Europe or World | Europe |
| Data/AI roles | the 6 groups of `data/roles.csv` | all |
| Experience | 0-5 years, 6-10 years, over 10 years | all |
| Period | 2026, 2025, or 2025 → 2026 comparison | comparison |
| Other developers | control group (same region, same experience) | on |
