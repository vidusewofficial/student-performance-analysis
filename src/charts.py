"""Draw and save the group charts for the report. Run: python -m src.charts"""
import matplotlib.pyplot as plt
import seaborn as sns

from src.analysis import (
    ABSENCE_ORDER, STUDY_ORDER, SUPPORT_ORDER, add_support_level, average_by,
)
from src.data_loader import PROJECT_DIR, load_clean

CHART_DIR = PROJECT_DIR / "visualizations"
BLUE = "#257de0"


def set_style():
    """Use the same look for every chart."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.figsize": (8, 4.5),
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def save_chart(fig, name):
    """Save a figure as a PNG in the visualizations folder."""
    CHART_DIR.mkdir(exist_ok=True)
    path = CHART_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def average_grade_bars(df, column, title, xlabel, order=None):
    """Draw the average final grade for each group in a column."""
    table = average_by(df, column, order)
    fig, ax = plt.subplots()
    bars = ax.bar(table.index, table["average"], color=BLUE, width=0.6)
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set(title=title, xlabel=xlabel, ylabel="Average final grade", ylim=(0, 20))
    ax.grid(axis="x", visible=False)
    return fig


def main():
    set_style()
    df = add_support_level(load_clean())
    # file name: (column, title, x-axis label, order of the bars)
    charts = {
        "group_subject": ("subject", "Average grade by subject", "Subject", None),
        "group_study_time": ("study_label", "Average grade by study time",
                             "Weekly study time", STUDY_ORDER),
        "group_absences": ("absence_level", "Average grade by absences",
                           "Absences", ABSENCE_ORDER),
        "group_support": ("support_level", "Average grade by support level",
                          "Support level", SUPPORT_ORDER),
    }
    for name, (column, title, xlabel, order) in charts.items():
        fig = average_grade_bars(df, column, title, xlabel, order)
        print("Saved", save_chart(fig, name).name)


if __name__ == "__main__":
    main()
