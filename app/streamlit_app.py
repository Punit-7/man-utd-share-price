# ==== Part 1 · Imports, page settings and colours ====
"""Do Manchester United's results move its share price?"""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import URL, create_engine

st.set_page_config(page_title="United results vs share price", layout="wide")

# One colour per result: white win, grey draw, red loss.
RESULT_COLOURS = {"Win": "#f4f1f0", "Draw": "#85797a", "Loss": "#f0202f"}
RESULT_NAMES = {"W": "Win", "D": "Draw", "L": "Loss"}
INK, GRID = "#f4f1f0", "#2a2526"  # text colour, gridline colour


# ==== Part 2 · Database connection, cache and one chart style ====
@st.cache_resource
def get_engine():
    url = URL.create(
        "postgresql+psycopg",
        username=st.secrets["PGUSER"],
        password=st.secrets["PGPASSWORD"],
        host=st.secrets["PGHOST"],
        database=st.secrets["PGDATABASE"],
        query={"sslmode": st.secrets.get("PGSSLMODE", "require")},
    )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=3600)  # re-read the database at most once an hour
def load(sql):
    return pd.read_sql(sql, get_engine())


def style(fig, height):
    """Same look for every chart: no title, thin grey grid, a solid line at zero."""
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 8, "t": 8, "b": 8},
        font={"family": "IBM Plex Sans, sans-serif", "size": 14, "color": INK},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        hoverlabel={"font_family": "IBM Plex Sans, sans-serif"},
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, ticks="")
    fig.update_yaxes(
        gridcolor=GRID, zeroline=True, zerolinecolor="#7a6e70", zerolinewidth=1
    )
    return fig


PLOT_CONFIG = {"displayModeBar": False}

# ==== Part 3 · Load the data and write the header ====
matches = load("""
    select match_date, season, opponent, venue, goals_for, goals_against,
           result, reaction_date, abnormal_return * 100 as abnormal_pct, surprise
    from marts.fct_match_reaction
    where matches_in_window = 1
    order by match_date
""")
matches["match_date"] = pd.to_datetime(matches["match_date"])
matches["result_name"] = matches["result"].map(RESULT_NAMES)
matches["venue"] = matches["venue"].str.capitalize()
matches["score"] = (
    matches["goals_for"].astype(str) + "–" + matches["goals_against"].astype(str)
)

first, last = matches["match_date"].min(), matches["match_date"].max()
st.caption(
    f"MANU on the New York Stock Exchange · {len(matches)} Premier League matches, "
    f"{first:%b %Y} to {last:%b %Y}"
)
st.title("Do Manchester United's results move its share price?")

# ==== Part 4 · Filters in one row, then the answer in one sentence ====
seasons = sorted(matches["season"].unique())
f1, f2, _ = st.columns([3, 2, 3])
start, end = f1.select_slider(
    "Seasons",
    options=seasons,
    value=(seasons[0], seasons[-1]),
    format_func=lambda s: f"20{s[:2]}–{s[2:]}",
)
venue = f2.segmented_control("Venue", ["All", "Home", "Away"], default="All")
view = matches[matches["season"].between(start, end)]
if venue in ("Home", "Away"):
    view = view[view["venue"] == venue]

if view.empty:
    st.info("No matches for this choice. Widen the seasons or pick All.")
    st.stop()

summary = (
    view.groupby("result_name")["abnormal_pct"]
    .agg(
        matches="count",
        average="mean",
        median="median",
        up_share=lambda s: (s > 0).mean() * 100,
    )
    .reindex(["Win", "Draw", "Loss"])
    .dropna(how="all")
)

if {"Win", "Loss"} <= set(summary.index):
    gap = summary.loc["Win", "average"] - summary.loc["Loss", "average"]
    st.subheader(
        f"The day after a win, MANU moved **{summary.loc['Win', 'average']:+.2f}%** "
        f"against the S&P 500 on average. After a loss: **{summary.loc['Loss', 'average']:+.2f}%**. "
        f"That is a gap of {gap:.2f} percentage points.",
        divider="red",
    )

# ==== Part 5 · Chart 1 (every match) and the summary table ====
left, right = st.columns([3, 2], gap="large")
with left:
    st.subheader("Every match: the move on the next trading day")
    fig = px.strip(
        view,
        x="abnormal_pct",
        y="result_name",
        color="result_name",
        color_discrete_map=RESULT_COLOURS,
        category_orders={"result_name": ["Win", "Draw", "Loss"]},
        custom_data=["match_date", "opponent", "score", "venue"],
    )
    fig.update_traces(
        marker={"size": 8, "opacity": 0.65, "line": {"width": 0}},
        jitter=0.6,
        hovertemplate="%{customdata[0]|%d %b %Y} · %{customdata[1]} (%{customdata[3]})"
        "<br>%{customdata[2]} · move %{x:+.2f}%<extra></extra>",
    )
    # a short upright bar in the text colour marks each group's average
    fig.add_scatter(
        x=summary["average"],
        y=summary.index,
        mode="markers+text",
        marker={"symbol": "line-ns", "size": 30, "line": {"width": 3, "color": INK}},
        text=[f"avg {v:+.2f}%" for v in summary["average"]],
        textposition="top center",
        textfont={"size": 13, "color": INK},
        hoverinfo="skip",
    )
    style(fig, 360)
    fig.update_xaxes(
        title="Move vs the S&P 500 (%)", zeroline=True, zerolinecolor="#7a6e70"
    )
    fig.update_yaxes(title=None, zeroline=False)
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

with right:
    st.subheader("The numbers behind it")
    table = summary.reset_index().rename(columns={"result_name": "Result"})
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "matches": st.column_config.NumberColumn("Matches", format="%d"),
            "average": st.column_config.NumberColumn("Average move", format="%+.2f%%"),
            "median": st.column_config.NumberColumn("Median move", format="%+.2f%%"),
            "up_share": st.column_config.NumberColumn("Beat market", format="%.0f%%"),
        },
    )
    st.caption(
        "Beat market = share of those days on which MANU did better than the S&P 500. "
        "Move = MANU's return minus the S&P 500's return on the first trading day after "
        "the match. Days that follow two matches (for example over Christmas) are left out, "
        "because one move cannot be split between two results."
    )

# ==== Part 6 · Chart 2 (surprise vs move) ====
st.subheader("Do bigger surprises bring bigger moves?")
st.caption(
    "Surprise = points United won minus the points the bookmaker expected from the odds. "
    "A shock win is far right, a shock loss far left."
)
fig = px.scatter(
    view,
    x="surprise",
    y="abnormal_pct",
    color="result_name",
    color_discrete_map=RESULT_COLOURS,
    custom_data=["match_date", "opponent", "score"],
)
fig.update_traces(
    marker={"size": 8, "opacity": 0.75, "line": {"width": 0}},
    hovertemplate="%{customdata[0]|%d %b %Y} · %{customdata[1]} %{customdata[2]}"
    "<br>surprise %{x:+.2f} · move %{y:+.2f}%<extra></extra>",
)
if len(view) > 2:  # straight line of best fit, drawn in the text colour
    slope, intercept = np.polyfit(
        view["surprise"].astype(float), view["abnormal_pct"].astype(float), 1
    )
    xs = np.array([view["surprise"].min(), view["surprise"].max()], dtype=float)
    fig.add_scatter(
        x=xs,
        y=intercept + slope * xs,
        mode="lines",
        hoverinfo="skip",
        line={"color": INK, "width": 2},
    )
    st.markdown(
        f"White line: each extra point of surprise goes with a **{slope:+.2f}%** move."
    )
style(fig, 420)
fig.update_xaxes(title="Surprise (points)", zeroline=True, zerolinecolor="#7a6e70")
fig.update_yaxes(title="Move vs the S&P 500 (%)")
st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

# ==== Part 7 · Biggest moves, AI scores and sources ====
st.subheader("The ten biggest moves after a match")
biggest = view.loc[
    view["abnormal_pct"].abs().sort_values(ascending=False).index[:10],
    ["match_date", "opponent", "venue", "score", "result_name", "abnormal_pct"],
]
st.dataframe(
    biggest,
    hide_index=True,
    width="stretch",
    column_config={
        "match_date": st.column_config.DateColumn("Match", format="D MMM YYYY"),
        "opponent": "Opponent",
        "venue": "Venue",
        "score": "Score",
        "result_name": "Result",
        "abnormal_pct": st.column_config.NumberColumn(
            "Move vs market", format="%+.2f%%"
        ),
    },
)

st.divider()
st.subheader("Can a free AI model read football news?")
a, b = st.columns(2, gap="large")
reports = load("select split, true_result, ai_result from marts.fct_ai_match_reports")
test = reports[reports["split"] == "test"]
with a:
    if len(test):
        right = int((test["true_result"] == test["ai_result"]).sum())
        st.markdown(
            f"**{right} of {len(test)}** match reports read correctly "
            f"({right / len(test):.0%})."
        )
        st.caption(
            "Llama 3.2 (3B) read the Guardian headline and summary and said W, D or L. "
            "Checked against the real score. Test seasons 2017-18 onwards only. "
            "Guessing at random gets about 33%."
        )
    else:
        st.caption("No AI results for match reports yet.")
tone = load(
    "select avg_tone, abnormal_return from marts.fct_ai_headline_tone where avg_tone <> 0"
)
with b:
    if len(tone):
        same = ((tone["avg_tone"] > 0) == (tone["abnormal_return"] > 0)).mean()
        st.markdown(
            f"**{same:.0%}** of days: the AI's headline tone pointed the same way "
            "as the share move."
        )
        st.caption(f"{len(tone)} trading days with news. A coin flip gets about 50%.")
    else:
        st.caption("No AI tone results yet.")

st.divider()
st.caption(
    "Sources: prices from Yahoo Finance (yfinance), results and odds from football-data.co.uk, "
    "news from the Guardian Open Platform. A portfolio project, not investment advice."
)
