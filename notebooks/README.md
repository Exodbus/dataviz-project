# Exploration notebooks

One notebook per member and per axis, versioned in the repository: the brief asks us to keep a record of the exploration phase.

| Notebook | Author | Axis |
| --- | --- | --- |
| `00_prise_en_main.ipynb` | shared foundation | example of how to use the foundation |
| `axe1_exploration.ipynb` | Corentin | 1. Advanced Data (SQL) |
| `axe2_exploration.ipynb` | Erwan | 2. Data Frameworks |
| `axe3_exploration.ipynb` | Alexandre | 3. ML and LLM |
| `axe4_exploration.ipynb` | Lyam | 4. AI in everyday work |
| `axe5_exploration.ipynb` | Paul | 5. Target jobs |

Rules:

- Load the data with `so_ece.dataset.load_year()`, never with a `pd.read_csv` on your own path: the notebook must run for everyone.
- Clear the outputs before committing (in VS Code: "Clear All Outputs"), to keep readable diffs in the history.
- The computations kept for the app then move into `src/so_ece/analysis/`, with a test.

Open a notebook: in VS Code, choose the project's `.venv` kernel, or run `uv run --with jupyter jupyter lab`.
