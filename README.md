# Student Performance Analysis

An analysis of 1,044 real student records, with an interactive dashboard that
shows which factors are associated with final grades and which records may point
to a need for academic support.

**Live dashboard:** [vidusew-student-performanc.streamlit.app](https://vidusew-student-performanc.streamlit.app/)

![Dashboard](reports/dashboard.png)

## The problem

Teachers may only notice that a student is struggling when the final grade
arrives, which is too late to help. This project looks for earlier signs.

## Key findings

- **78.0%** of records passed: 67.1% in mathematics and 84.6% in Portuguese.
- **Past failures** had the strongest link with lower final grades among the
  factors compared (Spearman correlation -0.36 in mathematics, -0.45 in
  Portuguese).
- **Zero grades hid a pattern.** All 53 final grades of zero belong to records
  with no absences. Without them, the correlation between absences and
  mathematics grades changes from 0.02 to -0.24.
- **A simple rule found most failures early.** It uses the first two grades, past
  failures and absences. Of the 150 records at the high support level, 77% did
  not pass. At the low level, fewer than 1% did not pass.

These are associations in one dataset. They do not prove causes.

## Dataset

[UCI Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance)
by Paulo Cortez (2008), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It covers two
Portuguese secondary schools in the 2005-2006 school year: 395 mathematics
records and 649 Portuguese records. Some students appear in both files.

The cleaned file in `dataset/processed/` adds a record ID and helper columns.

## Tools

Python, pandas, NumPy, Matplotlib, Seaborn, SciPy, Plotly, Streamlit, pytest

## Run it on your computer

You need Python 3.13. In PowerShell, inside the project folder:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m src.cleaning
python -m streamlit run app.py
```

Run the tests with `python -m pytest`.

## Project structure

| Path | Purpose |
|---|---|
| `dataset/` | Original data in `raw/`, cleaned data in `processed/` |
| `notebooks/` | Step-by-step analysis |
| `src/` | Reusable Python code |
| `tests/` | Automatic checks |
| `visualizations/` | Saved charts |
| `reports/` | Dashboard screenshot |
| `app.py` | The Streamlit dashboard |

## Limits

- The data covers two schools and is about 20 years old.
- Study time is recorded in ranges, not exact hours.
- The support level is a simple rule made for this project. It was checked on the
  same data it was designed with, so it needs testing on new data.

## Future improvements

- Test the support rule on newer data from another school.
- Compare the rule with a simple predictive model.