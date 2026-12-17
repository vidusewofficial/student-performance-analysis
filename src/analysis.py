"""Calculations shared by the dashboard and the saved charts."""
import numpy as np

SUBJECTS = ["Mathematics", "Portuguese"]
STUDY_ORDER = ["Under 2 h", "2 to 5 h", "5 to 10 h", "Over 10 h"]
ABSENCE_ORDER = ["0", "1-5", "6-10", "11+"]
SUPPORT_ORDER = ["Low", "Moderate", "High"]

FACTORS = {
    "failures": "Past failures",
    "Medu": "Mother's education",
    "Fedu": "Father's education",
    "studytime": "Study time",
    "Dalc": "Workday alcohol",
    "goout": "Going out",
    "absences": "Absences",
    "health": "Health",
}

LIFESTYLE = {
    "famrel": "Family relations",
    "freetime": "Free time",
    "goout": "Going out",
    "health": "Health",
    "Walc": "Weekend<br>alcohol",
}


def summarise(df):
    """Return the headline numbers for a table of student records."""
    return {
        "records": len(df),
        "passed": int(df["passed"].sum()),
        "not_passed": int((~df["passed"]).sum()),
        "pass_rate": df["passed"].mean() * 100,
        "average_grade": df["G3"].mean(),
        "average_absences": df["absences"].mean(),
        "grade_change": df["G3"].mean() - df["G1"].mean(),
    }


def add_support_level(df):
    """Add support points and a support level, without using the final grade."""
    df = df.copy()
    early_average = (df["G1"] + df["G2"]) / 2
    df["support_points"] = (
        (early_average < 10) * 2
        + (df["failures"] >= 1) * 1
        + (df["absences"] > 10) * 1
    )
    df["support_level"] = np.select(
        [df["support_points"] >= 3, df["support_points"] >= 1],
        ["High", "Moderate"],
        default="Low",
    )
    return df


def average_by(df, column, order=None):
    """Return the average final grade and record count for each group."""
    table = df.groupby(column)["G3"].agg(average="mean", records="count")
    if order:
        table = table.reindex([name for name in order if name in table.index])
    return table


def factor_correlations(df):
    """Return each factor's Spearman correlation with the final grade."""
    matrix = df[list(FACTORS) + ["G3"]].corr(method="spearman")
    return matrix["G3"].drop("G3").rename(FACTORS).dropna().sort_values()


def grade_distribution(df):
    """Count final grades in ranges of two marks: 0-1, 2-3 and so on."""
    start = (df["G3"] // 2 * 2).clip(upper=18)
    labels = {n: f"{n}-{n + 1}" for n in range(0, 18, 2)}
    labels[18] = "18-20"
    counts = start.value_counts().reindex(list(labels), fill_value=0)
    return counts.rename(labels)
