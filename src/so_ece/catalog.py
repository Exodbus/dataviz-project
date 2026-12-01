"""Technologies tracked on the home page, with their column and category.

Docker is left out on purpose: its label changed between 2025 and 2026 (see harmonisation.csv).
"""

HOME_ITEMS = [
    # (column, exact answer, short label, category)
    ("LanguagesHaveWorkedWith", "Python", "Python", "Languages"),
    ("LanguagesHaveWorkedWith", "SQL", "SQL", "Languages"),
    ("LanguagesHaveWorkedWith", "R", "R", "Languages"),
    ("LanguagesHaveWorkedWith", "Bash/Shell (all shells)", "Bash/Shell", "Languages"),
    ("LanguagesHaveWorkedWith", "Rust", "Rust", "Languages"),
    ("DatabasesHaveWorkedWith", "PostgreSQL", "PostgreSQL", "Databases"),
    ("DatabasesHaveWorkedWith", "SQLite", "SQLite", "Databases"),
    ("DatabasesHaveWorkedWith", "MySQL", "MySQL", "Databases"),
    ("DatabasesHaveWorkedWith", "Microsoft SQL Server", "SQL Server", "Databases"),
    ("DatabasesHaveWorkedWith", "DuckDB", "DuckDB", "Databases"),
    ("DatabasesHaveWorkedWith", "BigQuery", "BigQuery", "Databases"),
    ("DatabasesHaveWorkedWith", "Databricks SQL", "Databricks SQL", "Databases"),
    ("DatabasesHaveWorkedWith", "MongoDB", "MongoDB", "Databases"),
    ("DatabasesHaveWorkedWith", "Redis", "Redis", "Databases"),
    ("CloudPlatHaveWorkedWith", "Amazon Web Services (AWS)", "AWS", "Cloud"),
    ("CloudPlatHaveWorkedWith", "Microsoft Azure", "Azure", "Cloud"),
    ("CloudPlatHaveWorkedWith", "Google Cloud", "Google Cloud", "Cloud"),
    ("CloudPlatHaveWorkedWith", "Kubernetes", "Kubernetes", "Cloud"),
    ("DevIDEHaveWorkedWith", "Visual Studio Code", "VS Code", "Editors"),
    ("DevIDEHaveWorkedWith", "Jupyter Notebook/JupyterLab", "Jupyter", "Editors"),
    ("DevIDEHaveWorkedWith", "PyCharm", "PyCharm", "Editors"),
    ("DevIDEHaveWorkedWith", "Cursor", "Cursor", "Editors"),
]

WANT_COLUMN = {
    "LanguagesHaveWorkedWith": "LanguagesWantToWorkWith",
    "DatabasesHaveWorkedWith": "DatabasesWantToWorkWith",
    "CloudPlatHaveWorkedWith": "CloudPlatWantToWorkWith",
    "DevIDEHaveWorkedWith": "DevIDEWantToWorkWith",
}
