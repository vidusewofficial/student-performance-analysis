"""Student Performance Dashboard. Run: streamlit run app.py"""
import streamlit as st

from src import dashboard_charts as charts
from src.analysis import (
    ABSENCE_ORDER, STUDY_ORDER, SUPPORT_ORDER, add_support_level, average_by,
    factor_correlations, summarise,
)
from src.data_loader import load_clean

# ---------- Settings you can change ----------
BRAND = "ViduSew"
TAGLINE = "Learn · Analyze · Excel"
AUTHOR = "Vidushi Sewmika"
SOURCE_URL = "https://archive.ics.uci.edu/dataset/320/student+performance"

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon=":material/school:",
    layout="wide",
)

# ---------- Look and feel ----------
st.markdown("""
<style>
.block-container {padding: 3.2rem 1.6rem 2rem;}
[data-testid="stSidebar"] {background: linear-gradient(180deg, #0b2148, #0d3273);}
.icon {font-family: "Material Symbols Rounded"; font-weight: 400; line-height: 1;}

.brand {text-align: center; color: white; margin-bottom: .8rem;}
.brand .icon {font-size: 3.4rem;}
.brand b {display: block; font-size: 1.35rem;}
.brand small {color: #b9c9e6;}

.st-key-page [role="radiogroup"] {gap: .3rem; width: 100%;}
.st-key-page label {width: 100%; padding: .55rem .8rem; border-radius: 10px;}
.st-key-page label:hover {background: rgba(255,255,255,.08);}
.st-key-page label:has(input:checked) {
    background: linear-gradient(90deg, #1766d8, #2f8cf5);}

.banner {display: flex; justify-content: space-between; align-items: center;
    flex-wrap: wrap; gap: 1rem; padding: 1.2rem 1.6rem; border-radius: 16px;
    background: linear-gradient(100deg, #ffffff 30%, #cfe0fa 75%, #a9c7f3);}
.banner h1 {font-size: 2rem; padding: 0; margin: 0; color: #0b2148;}
.banner p {margin: 0; color: #33486e;}
.person {background: #0b2148; color: white; border-radius: 12px;
    padding: .5rem 1rem; line-height: 1.35;}

.card {display: flex; align-items: center; gap: .8rem; color: white;
    border-radius: 14px; padding: 1rem; min-height: 124px;
    box-shadow: 0 6px 16px rgba(20,40,75,.18);}
.card .icon {font-size: 2.5rem;}
.card .value {font-size: 1.8rem; font-weight: 700; line-height: 1.2;}
.card .note {font-size: .85rem;}

[class*="st-key-panel"] {background: white; border-radius: 14px;
    border: 1px solid #e1e9f5; padding: 1rem 1.1rem;
    box-shadow: 0 4px 14px rgba(20,40,75,.07);}
</style>
""", unsafe_allow_html=True)


# ---------- Helper functions ----------
@st.cache_data
def get_data():
    """Load the data once, then reuse it."""
    return add_support_level(load_clean())


def card(column, icon, title, value, note, colors):
    """Draw one coloured summary card."""
    column.markdown(
        f'<div class="card" style="background:linear-gradient(120deg,{colors})">'
        f'<span class="icon">{icon}</span><div>{title}'
        f'<div class="value">{value}</div><div class="note">{note}</div>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


def panel(place, key, icon, title, chart, note=""):
    """Draw one white panel with a title, a chart and an optional note."""
    with place.container(key=f"panel_{key}"):
        st.markdown(f"##### :material/{icon}: {title}")
        st.plotly_chart(chart, key=f"chart_{key}", config={"displayModeBar": False})
        if note:
            st.caption(note)


# ---------- Pages ----------
def dashboard_page(df):
    numbers = summarise(df)
    cards = st.columns(5)
    card(cards[0], "groups", "Student records", f"{numbers['records']:,}",
         "in this selection", "#0b4fb8,#1f78dd")
    card(cards[1], "school", "Passed", f"{numbers['passed']:,}",
         f"{numbers['pass_rate']:.1f}% of records", "#04724f,#0a8a64")
    card(cards[2], "trending_down", "Not passed", f"{numbers['not_passed']:,}",
         f"{100 - numbers['pass_rate']:.1f}% of records", "#5a37c8,#7352dc")
    card(cards[3], "bar_chart", "Avg. final grade",
         f"{numbers['average_grade']:.2f}",
         f"{numbers['grade_change']:+.2f} since period 1", "#0b5cad,#1c7ac9")
    card(cards[4], "event_busy", "Avg. absences",
         f"{numbers['average_absences']:.1f}", "per record", "#0a6670,#128291")

    st.write("")
    top = st.columns([1.2, 0.95, 1.2])
    panel(top[0], "grades", "bar_chart", "Final Grade Distribution",
          charts.grade_bars(df), "A grade of 10 or more is a pass.")
    panel(top[1], "pass", "pie_chart", "Pass Rate", charts.pass_donut(df),
          "Pass mark: 10 out of 20.")
    panel(top[2], "absence", "show_chart", "Performance vs. Absences",
          charts.absence_lines(df), "Zero grades may be missed exams.")

    bottom = st.columns([1.2, 1.1, 1.05])
    panel(bottom[0], "factors", "star", "Factors Linked to Grades",
          charts.factor_bars(df), "A link does not prove a cause.")
    panel(bottom[1], "lifestyle", "emoji_events", "Student Lifestyle Profile",
          charts.lifestyle_radar(df), "Average ratings from 1 to 5.")
    panel(bottom[2], "support", "favorite", "Academic Support Level",
          charts.support_donut(df), "See the rule on the About page.")


def students_page(df):
    st.subheader("Explore individual records")
    levels = st.multiselect("Support level", SUPPORT_ORDER, default=SUPPORT_ORDER)
    table = df[df["support_level"].isin(levels)]
    if table.empty:
        st.info("No records have this support level. Choose another level.")
        return

    record = st.selectbox("Choose a record", table["record_id"])
    student = table[table["record_id"] == record].iloc[0]
    subject = df[df["subject"] == student["subject"]]

    facts = st.columns(5)
    facts[0].metric("Final grade", f"{student['G3']} / 20")
    facts[1].metric("Absences", int(student["absences"]))
    facts[2].metric("Study time", student["study_label"])
    facts[3].metric("Past failures", int(student["failures"]))
    facts[4].metric("Support level", student["support_level"])

    grades = ["G1", "G2", "G3"]
    panel(st, "student", "show_chart", f"{record}: {student['subject']}",
          charts.student_lines(student[grades].tolist(),
                               subject[grades].mean().tolist()))

    st.subheader(f"{len(table):,} records")
    st.dataframe(
        table[["record_id", "subject", "school", "sex", "age", "G1", "G2", "G3",
               "absences", "failures", "support_level"]],
        hide_index=True,
    )


def performance_page(df):
    left, right = st.columns(2)
    panel(left, "subject", "menu_book", "Average Final Grade by Subject",
          charts.average_bars(df, "subject", "Subject"))
    panel(right, "progress", "show_chart", "Progress Through the Year",
          charts.progress_lines(df))

    groups = {
        "School": "school", "Sex": "sex", "Home area": "address",
        "Wants higher education": "higher", "Internet at home": "internet",
        "Extra school support": "schoolsup",
    }
    choice = st.selectbox("Compare groups by", list(groups))
    panel(st, "group", "groups", f"Average Final Grade by {choice}",
          charts.average_bars(df, groups[choice], choice),
          "Schools: GP and MS. Home area: U is urban and R is rural.")


def analytics_page(df):
    left, right = st.columns(2)
    panel(left, "study", "schedule", "Average Grade by Study Time",
          charts.average_bars(df, "study_label", "Weekly study time", STUDY_ORDER))
    panel(right, "absences", "event_busy", "Average Grade by Absences",
          charts.average_bars(df, "absence_level", "Absences", ABSENCE_ORDER))
    panel(st, "scatter", "scatter_plot", "Absences and Final Grades",
          charts.absence_scatter(df), "Each dot is one record.")


def reports_page(df):
    numbers = summarise(df)
    support = df["support_level"].value_counts()
    subjects = average_by(df, "subject")["average"]
    factors = factor_correlations(df)

    st.subheader("Summary of the current selection")
    lines = [
        f"**{numbers['pass_rate']:.1f}%** of {numbers['records']:,} records "
        f"passed, with an average final grade of "
        f"**{numbers['average_grade']:.2f}** out of 20.",
        f"**{support.get('High', 0)}** records are at the high support level.",
    ]
    if len(subjects) == 2:
        lines.append(
            f"**{subjects.idxmax()}** has the higher average "
            f"({subjects.max():.2f}, compared with {subjects.min():.2f}).")
    if len(factors):
        strongest = factors.abs().idxmax()
        lines.append(
            f"**{strongest}** has the strongest link with the final grade "
            f"among the factors shown ({factors[strongest]:+.2f}).")
    st.markdown("\n".join(f"- {line}" for line in lines))
    st.caption("These sentences are recalculated when you change a filter.")

    st.subheader("Download")
    st.download_button(
        "Download the selected records (CSV)", df.to_csv(index=False),
        file_name="selected_students.csv", mime="text/csv",
        icon=":material/download:",
    )

    st.subheader("Dataset summary")
    st.dataframe(df[["age", "absences", "G1", "G2", "G3"]].describe().round(2))


def about_page(df):
    st.subheader("About this project")
    st.markdown(f"""
This dashboard explores the academic performance of students at two Portuguese
secondary schools. It shows which factors are associated with results, and which
records may point to a need for support.

**Data.** [UCI Student Performance]({SOURCE_URL}) by Paulo Cortez, licensed under
CC BY 4.0. The data was collected in the 2005–2006 school year. It holds 395
mathematics records and 649 Portuguese records. Some students appear in both.

**Academic support level.** Each record gets points from information that is
available before the final grade:

| Sign | Points |
|---|---|
| Average of the first two grades is below 10 | 2 |
| At least one past failure | 1 |
| More than 10 absences | 1 |

Low is 0 points, Moderate is 1 or 2, and High is 3 or 4. This is a simple rule
made for this project. It is not an official or medical assessment.

**Limits.** The results describe these students only, and associations do not
prove causes.
""")


PAGES = {
    "Dashboard": ("home", dashboard_page),
    "Students": ("group", students_page),
    "Performance": ("bar_chart", performance_page),
    "Analytics": ("pie_chart", analytics_page),
    "Reports": ("description", reports_page),
    "About": ("info", about_page),
}

# ---------- Load the data ----------
try:
    data = get_data()
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        f'<div class="brand"><span class="icon">school</span><b>{BRAND}</b>'
        f"<small>{TAGLINE}</small></div>", unsafe_allow_html=True)
    page = st.radio(
        "Page", list(PAGES), key="page", label_visibility="collapsed",
        width="stretch",
        format_func=lambda name: f":material/{PAGES[name][0]}: {name}")
    st.divider()
    st.markdown("**Filters**")
    all_subjects = sorted(data["subject"].unique())
    subjects = st.multiselect(
        "Subject", all_subjects, default=all_subjects, key="subjects")
    school = st.selectbox("School", ["All", "GP", "MS"])
    sex = st.selectbox("Sex", ["All", "F", "M"])
    study = st.selectbox("Weekly study time", ["All"] + STUDY_ORDER)
    st.caption("*Better Data. Brighter Future.*")

# ---------- Apply the filters ----------
selected = data[data["subject"].isin(subjects)]
if school != "All":
    selected = selected[selected["school"] == school]
if sex != "All":
    selected = selected[selected["sex"] == sex]
if study != "All":
    selected = selected[selected["study_label"] == study]

# ---------- Page header and content ----------
st.markdown(
    f'<div class="banner"><div><h1>Student Performance Dashboard</h1>'
    f"<p>Insights for a Brighter Learning Journey</p></div>"
    f'<div class="person"><b>{AUTHOR}</b><br><small>Data from 2005–2006</small>'
    f"</div></div>", unsafe_allow_html=True)
st.write("")

if selected.empty:
    st.warning("No records match these filters. Change a filter in the sidebar.")
    st.stop()

PAGES[page][1](selected)
