"""Interactive Plotly charts for the Streamlit dashboard."""
import plotly.graph_objects as go

from src.analysis import (
    ABSENCE_ORDER, LIFESTYLE, SUBJECTS, SUPPORT_ORDER, average_by,
    factor_correlations, grade_distribution,
)

BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
YELLOW, RED = "#f2a600", "#ec4647"
INK, GRID = "#14284b", "#e6ecf5"
SUBJECT_COLORS = {"Mathematics": BLUE, "Portuguese": ORANGE}
SUPPORT_COLORS = {"Low": GREEN, "Moderate": YELLOW, "High": RED}


def style(fig, height=300, legend=False):
    """Give every chart the same fonts, margins and colours."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        font=dict(color=INK, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    return fig


def grade_bars(df):
    """Count the records in each range of final grades."""
    counts = grade_distribution(df)
    fig = go.Figure(go.Bar(
        x=counts.index, y=counts.values, text=counts.values,
        textposition="outside", cliponaxis=False,
        marker=dict(color=BLUE, cornerradius=4),
        hovertemplate="Grade %{x}<br>%{y} records<extra></extra>",
    ))
    fig.update_xaxes(title="Final grade (out of 20)", type="category",
                     tickangle=0, tickfont=dict(size=10))
    fig.update_yaxes(title="Records")
    return style(fig)


def donut(labels, values, colors, middle):
    """Draw a ring chart with a short message in the middle."""
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.6, sort=False,
        marker=dict(colors=colors, line=dict(color="white", width=2)),
        textinfo="percent", textposition="outside",
        hovertemplate="%{label}<br>%{percent}<extra></extra>",
    ))
    fig.add_annotation(text=middle, showarrow=False, font=dict(size=17))
    style(fig, legend=True)
    fig.update_layout(legend=dict(x=0.5, xanchor="center", y=-0.08, yanchor="top"))
    return fig


def pass_donut(df):
    """Show the share of records that passed."""
    passed = int(df["passed"].sum())
    failed = len(df) - passed
    return donut(
        [f"Passed ({passed})", f"Not passed ({failed})"], [passed, failed],
        [GREEN, BLUE], f"<b>{passed / len(df):.0%}</b><br>passed",
    )


def support_donut(df):
    """Show the share of records at each support level."""
    counts = df["support_level"].value_counts().reindex(SUPPORT_ORDER, fill_value=0)
    return donut(
        [f"{level} ({n})" for level, n in counts.items()], counts.tolist(),
        [SUPPORT_COLORS[level] for level in counts.index],
        f"<b>{len(df):,}</b><br>records",
    )


def absence_lines(df):
    """Compare absence levels with and without the zero final grades."""
    fig = go.Figure()
    versions = [
        ("All records", df, BLUE, "bottom center"),
        ("Without zero grades", df[~df["zero_final"]], ORANGE, "top center"),
    ]
    for name, data, color, position in versions:
        table = average_by(data, "absence_level", ABSENCE_ORDER)
        labels = table["average"].round(1).astype(str)
        if data is not df:
            labels[labels.index != "0"] = ""  # the lines overlap after 0
        fig.add_scatter(
            x=table.index, y=table["average"], name=name,
            mode="lines+markers+text", text=labels,
            textposition=position, line=dict(color=color, width=2),
            marker=dict(size=9), customdata=table["records"],
            hovertemplate="%{x} absences<br>Average %{y:.1f}"
                          "<br>%{customdata} records<extra></extra>",
        )
    fig.update_xaxes(title="Number of absences", type="category")
    fig.update_yaxes(title="Average final grade", range=[0, 20])
    return style(fig, legend=True)


def factor_bars(df):
    """Show how strongly each factor is linked with the final grade."""
    values = factor_correlations(df)
    fig = go.Figure(go.Bar(
        x=values.values, y=values.index, orientation="h",
        text=[f"{v:+.2f}" for v in values], textposition="outside",
        cliponaxis=False,
        marker=dict(color=[BLUE if v > 0 else RED for v in values], cornerradius=4),
        hovertemplate="%{y}<br>Correlation %{x:+.2f}<extra></extra>",
    ))
    fig.update_xaxes(title="Correlation with final grade", range=[-0.7, 0.7])
    return style(fig)


def lifestyle_radar(df):
    """Compare the average ratings of records that did and did not pass."""
    names = list(LIFESTYLE.values())
    fig = go.Figure()
    for label, group, color in [
        ("Passed", df[df["passed"]], GREEN),
        ("Not passed", df[~df["passed"]], BLUE),
    ]:
        if group.empty:
            continue
        ratings = group[list(LIFESTYLE)].mean().tolist()
        fig.add_scatterpolar(
            r=ratings + ratings[:1], theta=names + names[:1], name=label,
            fill="toself", opacity=0.7, line=dict(color=color, width=2),
            hovertemplate="%{theta}<br>Average %{r:.2f} of 5<extra></extra>",
        )
    style(fig, legend=True)
    fig.update_layout(
        margin=dict(l=60, r=60, t=50, b=20),
        legend=dict(x=0.5, xanchor="center", y=1.12),
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(range=[0, 5], tickvals=[1, 3, 5], gridcolor=GRID,
                            linecolor=GRID),
            angularaxis=dict(gridcolor=GRID, linecolor=GRID, rotation=90,
                             tickfont=dict(size=11)),
        ),
    )
    return fig


def average_bars(df, column, xlabel, order=None):
    """Draw the average final grade for each group in a column."""
    table = average_by(df, column, order)
    fig = go.Figure(go.Bar(
        x=table.index, y=table["average"], width=0.5,
        text=table["average"].round(1), textposition="outside",
        marker=dict(color=BLUE, cornerradius=4), customdata=table["records"],
        hovertemplate="%{x}<br>Average %{y:.2f}"
                      "<br>%{customdata} records<extra></extra>",
    ))
    fig.update_xaxes(title=xlabel, type="category")
    fig.update_yaxes(title="Average final grade", range=[0, 20])
    return style(fig)


def progress_lines(df):
    """Show the average grade in each period, with one line per subject."""
    fig = go.Figure()
    positions = {"Mathematics": "bottom center", "Portuguese": "top center"}
    for subject in SUBJECTS:
        data = df[df["subject"] == subject]
        if data.empty:
            continue
        averages = data[["G1", "G2", "G3"]].mean()
        fig.add_scatter(
            x=["First period", "Second period", "Final"], y=averages,
            name=subject, mode="lines+markers+text",
            text=averages.round(1), textposition=positions[subject],
            line=dict(color=SUBJECT_COLORS[subject], width=2), marker=dict(size=9),
            hovertemplate="%{x}<br>Average %{y:.2f}<extra></extra>",
        )
    fig.update_yaxes(title="Average grade", range=[0, 20])
    return style(fig, legend=True)


def absence_scatter(df):
    """Draw one dot per record."""
    fig = go.Figure()
    for subject in SUBJECTS:
        data = df[df["subject"] == subject]
        fig.add_scatter(
            x=data["absences"], y=data["G3"], mode="markers", name=subject,
            marker=dict(color=SUBJECT_COLORS[subject], size=8, opacity=0.55),
            text=data["record_id"],
            hovertemplate="%{text}<br>%{x} absences<br>Final grade %{y}"
                          "<extra></extra>",
        )
    fig.update_xaxes(title="Absences")
    fig.update_yaxes(title="Final grade")
    return style(fig, height=360, legend=True)


def student_lines(student, subject_average):
    """Compare one record's three grades with the subject average."""
    fig = go.Figure()
    for name, values, color in [
        ("This record", student, BLUE),
        ("Subject average", subject_average, ORANGE),
    ]:
        fig.add_scatter(
            x=["First period", "Second period", "Final"], y=values, name=name,
            mode="lines+markers", line=dict(color=color, width=2),
            marker=dict(size=9), hovertemplate="%{x}<br>%{y:.1f}<extra></extra>",
        )
    fig.update_yaxes(title="Grade", range=[0, 20.5])
    return style(fig, legend=True)
