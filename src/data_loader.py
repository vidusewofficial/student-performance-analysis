
"""Find and load the project's data files."""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "dataset" / "raw"
PROCESSED_FILE = PROJECT_DIR / "dataset" / "processed" / "students_clean.csv"

RAW_FILES = {
    "Mathematics": "student-mat.csv",
    "Portuguese": "student-por.csv",
}


def load_raw():
    """Load both original files and stack them into one table."""
    tables = []

    for subject, filename in RAW_FILES.items():
        path = RAW_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Cannot find {path}. Download the dataset first."
            )

        table = pd.read_csv(path, sep=";")
        table.insert(0, "subject", subject)
        tables.append(table)

    return pd.concat(tables, ignore_index=True)


def load_clean():
    """Load the cleaned file created in Phase 07."""
    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            "The cleaned data is missing. Create students_clean.csv first."
        )

    return pd.read_csv(PROCESSED_FILE)
