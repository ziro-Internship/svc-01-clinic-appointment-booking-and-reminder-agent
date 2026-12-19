"""Read-only database lookup tools for synthetic clinic data."""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_table(table_name: str) -> pd.DataFrame:
    """Load a clinic CSV table safely."""
    allowed_tables = {
        "patients",
        "doctors",
        "services",
        "availability",
        "appointments",
        "reminders",
        "approval_requests",
    }

    if table_name not in allowed_tables:
        raise ValueError(f"Unknown table: {table_name}")

    file_path = DATA_DIR / f"{table_name}.csv"

    if not file_path.exists():
        raise FileNotFoundError(f"Table not found: {table_name}")

    return pd.read_csv(file_path)


def get_record(table_name: str, column: str, value: str) -> list[dict]:
    """Find records matching a column value."""
    df = load_table(table_name)

    if column not in df.columns:
        raise ValueError(f"Unknown column: {column}")

    matches = df[
        df[column].astype(str).str.contains(
            str(value), case=False, na=False, regex=False
        )
    ]

    return matches.head(10).to_dict(orient="records")