from base64 import b64encode
from html import escape

import duckdb
import plotly.graph_objects as go
import streamlit as st

DATA = "'data/frankfurt_clean.parquet'"
BLUE, INK, MUTED, GRID = "#0071e3", "#1d1d1f", "#6e6e73", "#e8e8ed"
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif"
GROUPS = ["S-Bahn", "Regional", "Long distance"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Punctual = not cancelled and less than 6 minutes late
PUNCTUAL = ("100.0 * COUNT(*) FILTER (WHERE NOT is_canceled AND delay_in_min < 6) "
            "/ NULLIF(COUNT(*) FILTER (WHERE NOT is_canceled), 0)")
DELAY = "AVG(delay_in_min) FILTER (WHERE NOT is_canceled)"

st.set_page_config(page_title="Frankfurt Hbf Punctuality", layout="wide")

st.markdown("""
<style>
html, body, .stApp, .stMarkdown, button, input {font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1180px; padding-top: 2.5rem; padding-bottom: 4rem;}
.eyebrow {color: #0071e3; font-weight: 600; font-size: 15px;}
.hero {font-size: 44px; font-weight: 700; letter-spacing: -0.025em; line-height: 1.1; margin: 6px 0 10px; color: #1d1d1f;}
.sub {color: #6e6e73; font-size: 17px; margin-bottom: 18px;}
.grid {display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 10px 0;}
.grid.three {grid-template-columns: repeat(3, 1fr);}
.card {background: #fff; border-radius: 18px; padding: 20px 22px; box-shadow: 0 2px 14px rgba(0,0,0,.05);}
.label {color: #6e6e73; font-size: 13px; font-weight: 600;}
.value {font-size: 38px; font-weight: 700; letter-spacing: -0.02em; color: #1d1d1f;}
.note {color: #6e6e73; font-size: 13px;}
.insight {font-size: 18px; font-weight: 600; line-height: 1.35; margin-top: 6px; color: #1d1d1f;}
div[class*="st-key-card"] {background: #fff; border-radius: 18px; padding: 20px 22px; box-shadow: 0 2px 14px rgba(0,0,0,.05);}
.title {font-size: 19px; font-weight: 700; color: #1d1d1f;}
.scene {position: relative; height: 112px; overflow: hidden; border-radius: 18px; margin: 4px 0 18px;
        background: linear-gradient(#dcecff, #f4f9ff); box-shadow: 0 2px 14px rgba(0,0,0,.05);}
.rail {position: absolute; left: 0; right: 0; bottom: 14px; height: 4px; background: #8e8e93;}
.sleepers {position: absolute; left: 0; right: 0; bottom: 8px; height: 6px;
        background: repeating-linear-gradient(90deg, #b9b9bf 0 10px, transparent 10px 26px);}
.train {position: absolute; bottom: 16px; left: 0; width: 430px; animation: drive 11s linear infinite;}
@keyframes drive {from {left: -440px;} to {left: 100%;}}
.ten {display: grid; grid-template-columns: repeat(10, 70px); gap: 8px 14px; margin-top: 14px;}
.ten img {width: 70px; animation: arrive .7s ease-out both;}
.ten img.late {filter: grayscale(1); opacity: .28;}
@keyframes arrive {from {transform: translateX(-28px);} to {transform: translateX(0);}}
.card {animation: rise .6s ease-out both;}
@keyframes rise {from {opacity: 0; transform: translateY(12px);} to {opacity: 1; transform: translateY(0);}}
@media (prefers-reduced-motion: reduce) {.train, .ten img, .card {animation: none !important;} .train {left: 40px;}}
@media (max-width: 800px) {.ten {grid-template-columns: repeat(5, 60px) !important;} .grid, .grid.three {grid-template-columns: repeat(2, 1fr);} .hero {font-size: 32px;}}
</style>
""", unsafe_allow_html=True)


def picture(svg):
    return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode()


def car(x, nose=False):
    body = (f'<path d="M{x} 8 H{x + 92} Q{x + 138} 12 {x + 148} 50 Q{x + 148} 58 {x + 138} 58 H{x} Z"' if nose
            else f'<rect x="{x}" y="8" width="136" height="50" rx="8"')
    windows = "".join(f'<rect x="{x + 10 + i * 25}" y="18" width="18" height="15" rx="3" fill="#1d3557"/>'
                      for i in range(4 if nose else 5))
    wheels = "".join(f'<circle cx="{x + c}" cy="60" r="7" fill="#3a3a3c"/>' for c in (22, 40, 96, 114))
    return (body + ' fill="#ffffff" stroke="#c7c7cc" stroke-width="1.5"/>' + windows
            + f'<rect x="{x}" y="41" width="{140 if nose else 136}" height="7" fill="#d5001c"/>' + wheels)


def svg(width, cars):
    return picture(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 68">{cars}</svg>')


TRAIN = svg(430, car(0) + car(140) + car(280, nose=True))
SMALL_TRAIN = svg(150, car(0, nose=True))


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def title(text, note):
    html(f'<div class="title">{text}</div><div class="note">{note}</div>')


def show(fig, height):
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                      paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family=FONT, color=MUTED, size=13),
                      hoverlabel=dict(bgcolor="white", font=dict(color=INK)))
    fig.update_xaxes(showgrid=False, zeroline=False, fixedrange=True, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, fixedrange=True, automargin=True)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


first, last = duckdb.sql(f"SELECT MIN(time)::DATE, MAX(time)::DATE FROM {DATA}").fetchall()[0]

html('<div class="eyebrow">Frankfurt (Main) Hauptbahnhof</div>'
     '<div class="hero">How punctual are the trains?</div>'
     f'<div class="sub">{first:%d %B %Y} to {last:%d %B %Y}. Punctual means less than 6 minutes late.</div>')

html(f'<div class="scene"><div class="sleepers"></div><div class="rail"></div>'
     f'<img class="train" src="{TRAIN}" alt="Train driving along the track"></div>')

# Filters
left, right = st.columns([3, 2])
groups = left.segmented_control("Train group", GROUPS, selection_mode="multi", default=GROUPS)
dates = right.date_input("Dates", (first, last), min_value=first, max_value=last)
if not groups or len(dates) != 2:
    st.info("Choose at least one train group, and a start and end date.")
    st.stop()

WHERE = "WHERE list_contains(?, train_group) AND time::DATE BETWEEN ? AND ?"
PARAMS = [list(groups), dates[0], dates[1]]


def query(sql):
    return duckdb.execute(sql, PARAMS).df()


total = query(f"""SELECT COUNT(*) AS stops, {PUNCTUAL} AS pct, {DELAY} AS delay,
    100.0 * AVG(is_canceled::INT) AS cancel FROM {DATA} {WHERE}""").iloc[0]
if total.stops == 0 or total.isna().any():
    st.info("No trains for this selection.")
    st.stop()

by_group = query(f"SELECT train_group AS name, {PUNCTUAL} AS pct, {DELAY} AS delay "
                 f"FROM {DATA} {WHERE} GROUP BY 1 ORDER BY pct DESC")
by_hour = query(f"SELECT hour(time) AS hour, {PUNCTUAL} AS pct, COUNT(*) AS stops "
                f"FROM {DATA} {WHERE} GROUP BY 1 ORDER BY 1")
by_day = query(f"SELECT isodow(time) AS day, {PUNCTUAL} AS pct FROM {DATA} {WHERE} GROUP BY 1 ORDER BY 1")
trend = query(f"SELECT time::DATE AS date, {PUNCTUAL} AS pct FROM {DATA} {WHERE} GROUP BY 1 ORDER BY 1")
heat = query(f"SELECT isodow(time) AS day, hour(time) AS hour, {PUNCTUAL} AS pct "
             f"FROM {DATA} {WHERE} GROUP BY 1, 2")
lines = query(f"""SELECT CASE WHEN regexp_full_match(line_number, '[0-9]+')
                 THEN train_type || line_number ELSE line_number END AS line, COUNT(*) AS stops, {PUNCTUAL} AS pct, {DELAY} AS delay
    FROM {DATA} {WHERE} AND line_number <> '' GROUP BY 1 HAVING COUNT(*) >= 200
    ORDER BY pct LIMIT 10""")

# KPI cards
cards = [("Train stops", f"{int(total.stops):,}", "arrivals and departures"),
         ("Punctual", f"{total.pct:.1f}%", "of trains that ran"),
         ("Average delay", f"{total.delay:.1f} min", "of trains that ran"),
         ("Cancelled", f"{total.cancel:.1f}%", "of all stops")]
html('<div class="grid">' + "".join(
    f'<div class="card"><div class="label">{a}</div><div class="value">{b}</div><div class="note">{c}</div></div>'
    for a, b, c in cards) + "</div>")

# Ten trains picture
on_time = int(total.pct / 5 + 0.5)  # each picture stands for 5 trains
trains = "".join(f'<img class="{"" if i < on_time else "late"}" src="{SMALL_TRAIN}" alt="" '
                 f'style="animation-delay:{i * 0.08:.2f}s">' for i in range(20))
html(f'<div class="card" style="margin:6px 0"><div class="title">About {total.pct:.0f} of 100 trains are punctual</div>'
     f'<div class="note">Each picture is 5 trains (rounded). Grey means 6 minutes late or more. Cancelled trains are not counted.</div>'
     f'<div class="ten">{trains}</div></div>')

# Findings, calculated from the current selection (busy hours only)
busy = by_hour[by_hour.stops >= by_hour.stops.max() * 0.25]
worst_hour = busy.loc[busy.pct.idxmin()]
best_day = by_day.loc[by_day.pct.idxmax()]
worst_day = by_day.loc[by_day.pct.idxmin()]
findings = [("Hardest time of day",
             f"{int(worst_hour.hour):02d}:00 to {int(worst_hour.hour):02d}:59 is weakest: "
             f"{worst_hour.pct:.0f}% punctual.")]
if len(by_day) > 1:
    findings.append(("Weekdays",
                     f"{DAYS[int(best_day.day) - 1]} is best ({best_day.pct:.0f}%), "
                     f"{DAYS[int(worst_day.day) - 1]} is worst ({worst_day.pct:.0f}%)."))
if len(by_group) > 1:
    a, b = by_group.iloc[0], by_group.iloc[-1]
    findings.append(("Train groups",
                     f"{a['name']} reaches {a.pct:.0f}%, {b['name']} only {b.pct:.0f}%."))
html('<div class="grid three">' + "".join(
    f'<div class="card"><div class="label">{escape(a)}</div><div class="insight">{escape(b)}</div></div>'
    for a, b in findings) + "</div>")

# Daily trend
with st.container(key="card_trend"):
    title("Day by day", "Share of punctual trains for each day")
    fig = go.Figure(go.Scatter(x=trend.date, y=trend.pct, mode="lines", line=dict(color=BLUE, width=2),
                               hovertemplate="%{x|%a %d %b}: %{y:.1f}%<extra></extra>"))
    fig.update_yaxes(ticksuffix="%")
    show(fig, 260)

left, right = st.columns(2)
with left, st.container(key="card_hour"):
    title("Time of day", "Punctual share by hour")
    fig = go.Figure(go.Scatter(x=by_hour.hour, y=by_hour.pct, mode="lines+markers",
                               line=dict(color=BLUE, width=2), marker=dict(size=8),
                               customdata=by_hour.stops,
                               hovertemplate="%{x}:00<br>%{y:.1f}% punctual<br>%{customdata:,} stops<extra></extra>"))
    fig.update_xaxes(dtick=3, range=[-0.6, 23.6])
    fig.update_yaxes(ticksuffix="%")
    show(fig, 300)

with right, st.container(key="card_group"):
    title("Train groups", "Punctual share and average delay")
    fig = go.Figure(go.Bar(x=by_group.pct, y=by_group["name"], orientation="h", marker_color=BLUE, width=0.45,
                           text=[f"{p:.0f}%  |  {d:.1f} min" for p, d in zip(by_group.pct, by_group.delay)],
                           textposition="outside", textfont=dict(color=INK), cliponaxis=False,
                           hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
    fig.update_xaxes(range=[0, 135], visible=False)
    fig.update_yaxes(autorange="reversed", showgrid=False, ticklabelstandoff=10)
    show(fig, 300)

# Heatmap: darker means more delays
with st.container(key="card_heat"):
    title("Weekday and hour", "Darker blue means fewer punctual trains")
    table = heat.pivot(index="day", columns="hour", values="pct")
    fig = go.Figure(go.Heatmap(z=table.values, x=table.columns, y=[DAYS[int(d) - 1] for d in table.index],
                               colorscale=[[0, "#0d366b"], [0.5, "#5598e7"], [1, "#e4f0fd"]],
                               xgap=3, ygap=3, colorbar=dict(ticksuffix="%", thickness=10, outlinewidth=0),
                               hovertemplate="%{y} %{x}:00<br>%{z:.1f}% punctual<extra></extra>"))
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(autorange="reversed", showgrid=False, ticklabelstandoff=10)
    show(fig, 320)

# Worst lines
with st.container(key="card_lines"):
    title("Least punctual lines", "Lines with at least 200 stops in this selection")
    if lines.empty:
        st.info("No line has 200 stops in this selection.")
    else:
        fig = go.Figure(go.Bar(x=lines.pct, y=lines.line, orientation="h", marker_color=BLUE, width=0.55,
                               text=[f"{p:.0f}%" for p in lines.pct], textposition="outside",
                               textfont=dict(color=INK), cliponaxis=False,
                               customdata=lines[["stops", "delay"]],
                               hovertemplate="%{y}: %{x:.1f}% punctual<br>%{customdata[0]:,.0f} stops, "
                                             "%{customdata[1]:.1f} min average delay<extra></extra>"))
        fig.update_xaxes(range=[0, 108], visible=False)
        fig.update_yaxes(autorange="reversed", showgrid=False, type="category", ticklabelstandoff=10)
        show(fig, 40 * len(lines) + 30)
        with st.expander("Show as table"):
            st.dataframe(lines.rename(columns={"line": "Line", "stops": "Stops", "pct": "Punctual %",
                                               "delay": "Avg delay (min)"}).round(1), hide_index=True)

html('<div class="note">Data: piebro/deutsche-bahn-data (CC BY 4.0), based on Deutsche Bahn APIs, '
     'filtered and cleaned. Built with DuckDB, Streamlit and Plotly. Independent student project, not affiliated with Deutsche Bahn.</div>')
