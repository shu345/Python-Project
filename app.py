from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Netflix Viewing Insights",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="expanded",
)

CHART_COLORS = ["#e50914", "#f5a623", "#24b8a8", "#5a8dee", "#e66b8c", "#9a7bea"]
DATA_PATH = Path(__file__).with_name("Netflix.csv")
REQUIRED_COLUMNS = {
    "Customer_ID",
    "Region",
    "Subscription_Plan",
    "Rating",
    "Category",
    "Watch_Date",
    "Watch_Time_Minutes",
    "Monthly_Revenue",
    "Title",
    "Watch_Count",
}


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
        :root { --ink: #f5f5f1; --muted: #a3a3a3; --paper: #111; --panel: #1c1c1c; --line: #303030; --red: #e50914; }
        html, body, [class*="css"] { font-family: 'Manrope', sans-serif; color: var(--ink); }
        .stApp { background: var(--paper); }
        header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], .stAppDeployButton { display: none; }
        [data-testid="stSidebar"] { background: #181818; border-right: 1px solid var(--line); }
        [data-testid="stSidebar"] h2 { font-size: 1.08rem; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #e50914; font: 500 0.68rem 'DM Mono', monospace; }
        .block-container { max-width: 1440px; padding-top: 0.65rem; padding-bottom: 3rem; }
        .brandbar { display: flex; align-items: center; gap: 0.7rem; padding: 0.25rem 0 1.05rem; border-bottom: 1px solid var(--line); margin-bottom: 1.2rem; }
        .brand-mark { display: grid; place-items: center; width: 2rem; height: 2rem; background: var(--red); color: white; font: 800 1.45rem 'Manrope', sans-serif; border-radius: 3px; box-shadow: 3px 0 12px #e5091455; }
        .brand-name { color: #f5f5f1; font: 800 0.9rem 'DM Mono', monospace; letter-spacing: 0.08em; }
        .brand-name span { color: #e50914; }
        .brand-status { margin-left: auto; color: #aaa; font: 400 0.68rem 'DM Mono', monospace; letter-spacing: 0.06em; }
        .brand-status:before { content: ''; display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #46c37b; margin: 0 0.45rem 1px 0; }
        .feature-panel { position: relative; min-height: 210px; display: flex; align-items: center; overflow: hidden; padding: 2rem 2.4rem; margin: 0.2rem 0 1.35rem; border: 1px solid #3a2526; border-left: 4px solid var(--red); background: linear-gradient(105deg, #27191a 0%, #1b1718 48%, #151515 100%); }
        .feature-copy { position: relative; z-index: 1; max-width: 78%; }
        .feature-kicker { color: #ff5a62; font: 500 0.7rem 'DM Mono', monospace; letter-spacing: 0.13em; text-transform: uppercase; }
        .feature-title { color: #fff; font-size: clamp(1.8rem, 4vw, 3.1rem); line-height: 1.04; font-weight: 800; margin: 0.5rem 0; }
        .feature-meta { color: #c2c2c2; font-size: 0.88rem; }
        .feature-count { display: inline-block; margin-top: 1rem; padding: 0.45rem 0.65rem; border: 1px solid #ffffff33; color: #f5f5f1; font: 500 0.72rem 'DM Mono', monospace; }
        .feature-number { position: absolute; right: 3%; bottom: -3.8rem; color: #e5091416; font: 800 17rem 'Manrope', sans-serif; line-height: 1; user-select: none; }
        .page-subtitle { color: var(--muted); font-size: 0.94rem; margin: 0 0 1.15rem; }
        [data-testid="stMetric"] { min-height: 112px; background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 0.9rem 1rem; }
        [data-testid="stMetricLabel"] { color: var(--muted); font-size: 0.76rem; }
        [data-testid="stMetricValue"] { color: #fff; font-size: 1.55rem; font-weight: 800; }
        [data-testid="stVegaLiteChart"] { background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 0.4rem; }
        h2, h3 { letter-spacing: 0; }
        h3 { color: #f5f5f1; font-size: 1rem; }
        .section-label { margin: 1.3rem 0 0.45rem; color: #e50914; font: 500 0.7rem 'DM Mono', monospace; text-transform: uppercase; letter-spacing: 0.1em; }
        @media (max-width: 700px) {
            .block-container { padding: 0.8rem 0.8rem 2rem; }
            .brand-status { font-size: 0.58rem; }
            .feature-panel { min-height: 175px; padding: 1.4rem 1.2rem; }
            .feature-copy { max-width: 90%; }
            .feature-number { right: -2%; bottom: -1.6rem; font-size: 9rem; }
            [data-testid="stMetricValue"] { font-size: 1.2rem; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_data(source):
    frame = pd.read_csv(source)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    frame["Watch_Date"] = pd.to_datetime(frame["Watch_Date"], errors="coerce")
    for column in ("Monthly_Revenue", "Rating", "Watch_Time_Minutes"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["Watch_Count"] = pd.to_numeric(frame["Watch_Count"], errors="coerce").fillna(0)
    return frame.dropna(subset=["Watch_Date"])


st.sidebar.markdown("## Viewing desk")
st.sidebar.caption("NETFLIX · AUDIENCE & REVENUE")
uploaded_file = st.sidebar.file_uploader("Use another CSV", type="csv")

if uploaded_file is None:
    if not DATA_PATH.exists():
        st.error("Netflix.csv was not found. Add it beside app.py or upload a CSV in the sidebar.")
        st.stop()
    data_source = DATA_PATH
else:
    data_source = uploaded_file

try:
    netflix = load_data(data_source)
except (ValueError, pd.errors.ParserError, OSError) as error:
    st.error(f"Could not load this dataset: {error}")
    st.stop()

st.sidebar.markdown("### Narrow the view")
regions = st.sidebar.multiselect("Region", sorted(netflix["Region"].dropna().unique()), default=sorted(netflix["Region"].dropna().unique()))
plans = st.sidebar.multiselect(
    "Subscription plan",
    sorted(netflix["Subscription_Plan"].dropna().unique()),
    default=sorted(netflix["Subscription_Plan"].dropna().unique()),
)
categories = st.sidebar.multiselect("Category", sorted(netflix["Category"].dropna().unique()), default=sorted(netflix["Category"].dropna().unique()))
start_date = netflix["Watch_Date"].min().date()
end_date = netflix["Watch_Date"].max().date()
date_range = st.sidebar.date_input("Watch date", value=(start_date, end_date), min_value=start_date, max_value=end_date)

filtered = netflix[
    netflix["Region"].isin(regions)
    & netflix["Subscription_Plan"].isin(plans)
    & netflix["Category"].isin(categories)
]
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[filtered["Watch_Date"].dt.date.between(date_range[0], date_range[1])]

st.markdown(
    '<div class="brandbar"><div class="brand-mark">N</div><div class="brand-name">NETFLIX <span>INSIGHTS</span></div><div class="brand-status">LIVE DATA VIEW</div></div>',
    unsafe_allow_html=True,
)

if filtered.empty:
    st.info("No records match these filters. Widen the date range or choose more categories.")
    st.stop()

top_titles = (
    filtered.dropna(subset=["Title"])
    .groupby(["Title", "Category"], as_index=False)["Watch_Count"]
    .sum()
    .sort_values("Watch_Count", ascending=False)
)
if not top_titles.empty:
    featured = top_titles.iloc[0]
    featured_title = escape(str(featured["Title"]))
    featured_category = escape(str(featured["Category"]))
    featured_watches = int(featured["Watch_Count"])
    st.markdown(
        f'<section class="feature-panel"><div class="feature-copy"><div class="feature-kicker">Trending now · Top title</div><div class="feature-title">{featured_title}</div><div class="feature-meta">{featured_category} · Most watched in the selected view</div><div class="feature-count">{featured_watches:,} total plays</div></div><div class="feature-number">01</div></section>',
        unsafe_allow_html=True,
    )
else:
    st.info("No title information is available for the current selection.")

st.markdown('<div class="page-subtitle">Explore what viewers watch and where subscription revenue comes from.</div>', unsafe_allow_html=True)

revenue_total = filtered["Monthly_Revenue"].sum()
customer_count = filtered["Customer_ID"].nunique()
average_rating = filtered["Rating"].mean()
watch_hours = filtered["Watch_Time_Minutes"].sum() / 60

metric_columns = st.columns(4)
metric_columns[0].metric("Monthly revenue", f"₹{revenue_total:,.0f}")
metric_columns[1].metric("Unique viewers", f"{customer_count:,}")
metric_columns[2].metric("Average rating", f"{average_rating:.1f} / 5" if pd.notna(average_rating) else "—")
metric_columns[3].metric("Watch time", f"{watch_hours:,.0f} hrs")

st.markdown('<div class="section-label">Revenue & engagement</div>', unsafe_allow_html=True)
left, right = st.columns(2, gap="medium")

region_revenue = filtered.groupby("Region", as_index=False)["Monthly_Revenue"].sum().sort_values("Monthly_Revenue", ascending=False)
left.markdown("### Revenue by region")
left.vega_lite_chart(
    region_revenue,
    {
        "mark": {"type": "bar", "cornerRadiusEnd": 3},
        "encoding": {
            "x": {"field": "Region", "type": "nominal", "sort": "-y", "axis": {"title": None, "labelAngle": 0}},
            "y": {"field": "Monthly_Revenue", "type": "quantitative", "axis": {"title": "Monthly revenue (₹)", "format": "~s"}},
            "color": {"field": "Region", "type": "nominal", "scale": {"range": CHART_COLORS}, "legend": None},
            "tooltip": [
                {"field": "Region", "type": "nominal", "title": "Region"},
                {"field": "Monthly_Revenue", "type": "quantitative", "title": "Revenue (₹)", "format": ",.0f"},
            ],
        },
        "height": 275,
        "config": {"view": {"stroke": None}, "axis": {"gridColor": "#e8e8e1", "labelColor": "#68736e", "titleColor": "#68736e"}},
    },
    use_container_width=True,
)

plan_rating = filtered.groupby("Subscription_Plan", as_index=False)["Rating"].sum()
right.markdown("### Rating points by subscription")
right.vega_lite_chart(
    plan_rating,
    {
        "mark": {"type": "arc", "innerRadius": 72, "stroke": "#fffefa", "strokeWidth": 2},
        "encoding": {
            "theta": {"field": "Rating", "type": "quantitative", "stack": True},
            "color": {"field": "Subscription_Plan", "type": "nominal", "scale": {"range": CHART_COLORS}, "title": "Subscription"},
            "tooltip": [
                {"field": "Subscription_Plan", "type": "nominal", "title": "Subscription"},
                {"field": "Rating", "type": "quantitative", "title": "Rating points", "format": ",.0f"},
            ],
        },
        "height": 275,
        "config": {"view": {"stroke": None}, "legend": {"labelColor": "#68736e", "titleColor": "#68736e"}},
    },
    use_container_width=True,
)

left, right = st.columns(2, gap="medium")
category_revenue = filtered.groupby("Category", as_index=False)["Monthly_Revenue"].sum().sort_values("Monthly_Revenue", ascending=False)
left.markdown("### Revenue by category")
left.vega_lite_chart(
    category_revenue,
    {
        "mark": {"type": "bar", "cornerRadiusEnd": 3},
        "encoding": {
            "y": {"field": "Category", "type": "nominal", "sort": "-x", "axis": {"title": None}},
            "x": {"field": "Monthly_Revenue", "type": "quantitative", "axis": {"title": "Monthly revenue (₹)", "format": "~s"}},
            "color": {"field": "Category", "type": "nominal", "scale": {"range": CHART_COLORS}, "legend": None},
            "tooltip": [
                {"field": "Category", "type": "nominal", "title": "Category"},
                {"field": "Monthly_Revenue", "type": "quantitative", "title": "Revenue (₹)", "format": ",.0f"},
            ],
        },
        "height": 275,
        "config": {"view": {"stroke": None}, "axis": {"gridColor": "#e8e8e1", "labelColor": "#68736e", "titleColor": "#68736e"}},
    },
    use_container_width=True,
)

monthly_revenue = filtered.assign(Month=filtered["Watch_Date"].dt.to_period("M").dt.to_timestamp())
monthly_revenue = monthly_revenue.groupby("Month", as_index=False)["Monthly_Revenue"].sum().sort_values("Month")
right.markdown("### Revenue by month")
right.vega_lite_chart(
    monthly_revenue,
    {
        "mark": {"type": "line", "point": {"filled": True, "size": 65}, "color": CHART_COLORS[0], "strokeWidth": 3},
        "encoding": {
            "x": {"field": "Month", "type": "temporal", "axis": {"title": None, "format": "%b %Y", "labelAngle": -35}},
            "y": {"field": "Monthly_Revenue", "type": "quantitative", "axis": {"title": "Monthly revenue (₹)", "format": "~s"}},
            "tooltip": [
                {"field": "Month", "type": "temporal", "title": "Month", "format": "%b %Y"},
                {"field": "Monthly_Revenue", "type": "quantitative", "title": "Revenue (₹)", "format": ",.0f"},
            ],
        },
        "height": 275,
        "config": {"view": {"stroke": None}, "axis": {"gridColor": "#e8e8e1", "labelColor": "#68736e", "titleColor": "#68736e"}},
    },
    use_container_width=True,
)

with st.expander("Explore filtered records"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="netflix_filtered.csv",
        mime="text/csv",
    )