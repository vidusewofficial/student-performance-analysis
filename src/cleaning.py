"""Clean and check the student data, then save it. Run: python -m src.cleaning"""
import pandas as pd

from src.data_loader import PROCESSED_FILE, load_raw

PASS_MARK = 10

# The lowest and highest value the dataset's documentation allows
VALID_RANGES = {
    "age": (15, 22),
    "studytime": (1, 4),
    "failures": (0, 4),
    "famrel": (1, 5),
    "freetime": (1, 5),
    "goout": (1, 5),
    "Dalc": (1, 5),
    "Walc": (1, 5),
    "health": (1, 5),
    "absences": (0, 93),
    "G1": (0, 20),
    "G2": (0, 20),
    "G3": (0, 20),
}

STUDY_LABELS = {1: "Under 2 h", 2: "2 to 5 h", 3: "5 to 10 h", 4: "Over 10 h"}
ABSENCE_LABELS = ["0", "1-5", "6-10", "11+"]


def find_problems(df):
    """Return a list of problems. An empty list means the data is valid."""
    problems = []
    missing = int(df.isna().sum().sum())
    if missing:
        problems.append(f"{missing} missing values")
    duplicates = int(df.duplicated().sum())
    if duplicates:
        problems.append(f"{duplicates} duplicated rows")
    for column, (low, high) in VALID_RANGES.items():
        outside = int((~df[column].between(low, high)).sum())
        if outside:
            problems.append(f"{outside} values outside {low}-{high} in {column}")
    return problems


def clean(raw):
    """Return a cleaned copy of the raw table. The raw table is not changed."""
    df = raw.copy()

    # Tidy the text columns: remove stray spaces
    for column in df.select_dtypes(include="str").columns:
        df[column] = df[column].str.strip()

    df = df.drop_duplicates().reset_index(drop=True)

    # Give every record an ID, such as MAT-001 or POR-001
    number = df.groupby("subject").cumcount() + 1
    prefix = df["subject"].str[:3].str.upper()
    df.insert(0, "record_id", prefix + "-" + number.astype(str).str.zfill(3))

    # Add helper columns used in the analysis
    df["passed"] = df["G3"] >= PASS_MARK
    df["zero_final"] = df["G3"] == 0
    df["study_label"] = df["studytime"].map(STUDY_LABELS)
    df["absence_level"] = pd.cut(
        df["absences"], bins=[-1, 0, 5, 10, 93], labels=ABSENCE_LABELS
    ).astype(str)
    return df


def main():
    raw = load_raw()
    problems = find_problems(raw)
    if problems:
        raise ValueError("Problems in the raw data: " + "; ".join(problems))
    df = clean(raw)
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_FILE, index=False)
    print(f"Saved {len(df)} records to {PROCESSED_FILE.name}")


if __name__ == "__main__":
    main()
