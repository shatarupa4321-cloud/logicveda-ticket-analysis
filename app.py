
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="CivicPulse Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 CivicPulse | Service Intelligence")
st.caption("Ticket performance, service trends and repeat issue analysis")


# ----------------------------------
# LOAD SANITIZED DASHBOARD DATA
# ----------------------------------

DATA_FILE = (
    Path(__file__).parent
    / "data"
    / "dashboard"
    / "tickets_dashboard.csv"
)

if not DATA_FILE.exists():
    st.error("Dashboard dataset not found.")
    st.stop()

df = pd.read_csv(DATA_FILE)

# Check required columns
required_columns = [
    "TICKET_ID",
    "CREATED",
    "ISSUE",
    "AREA",
    "STATE",
    "IS_REPEAT"
]

missing = set(required_columns) - set(df.columns)

if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()


# ----------------------------------
# DATA CLEANING
# ----------------------------------

df["CREATED"] = pd.to_datetime(
    df["CREATED"],
    errors="coerce"
)

df["IS_REPEAT"] = (
    df["IS_REPEAT"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("true")
)

df = df.dropna(subset=["CREATED", "TICKET_ID"]).copy()

for col in ["ISSUE", "AREA", "STATE"]:
    df[col] = (
        df[col]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
        .str.upper()
    )


# ----------------------------------
# SIDEBAR FILTERS
# ----------------------------------

st.sidebar.title("⚙️ Dashboard Filters")

min_date = df["CREATED"].min().date()
max_date = df["CREATED"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

category_options = [
    "All Categories"
] + sorted(df["ISSUE"].unique().tolist())

area_options = [
    "All Areas"
] + sorted(df["AREA"].unique().tolist())

selected_category = st.sidebar.selectbox(
    "Ticket Category",
    category_options
)

selected_area = st.sidebar.selectbox(
    "Service Area",
    area_options
)

st.sidebar.caption(f"Loaded {len(df):,} ticket records")


# ----------------------------------
# APPLY FILTERS
# ----------------------------------

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.warning("Please select a start and end date.")
    st.stop()

start_date, end_date = date_range

filtered = df[
    (df["CREATED"].dt.date >= start_date) &
    (df["CREATED"].dt.date <= end_date)
].copy()

if selected_category != "All Categories":
    filtered = filtered[
        filtered["ISSUE"] == selected_category
    ]

if selected_area != "All Areas":
    filtered = filtered[
        filtered["AREA"] == selected_area
    ]


# ----------------------------------
# DISPLAY DASHBOARD
# ----------------------------------

st.divider()
st.subheader("Service Performance")

if filtered.empty:
    st.warning("No tickets found for these filters.")
    st.stop()


# ----------------------------------
# KPI METRICS
# ----------------------------------

total = filtered["TICKET_ID"].nunique()

open_count = filtered.loc[
    filtered["STATE"] == "OPEN",
    "TICKET_ID"
].nunique()

closed_count = filtered.loc[
    filtered["STATE"].isin(["CLOSED", "RESOLVED"]),
    "TICKET_ID"
].nunique()

repeat_count = filtered.loc[
    filtered["IS_REPEAT"],
    "TICKET_ID"
].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tickets", f"{total:,}")
col2.metric("Open Tickets", f"{open_count:,}")
col3.metric("Closed / Resolved", f"{closed_count:,}")
col4.metric("Repeat Tickets", f"{repeat_count:,}")


# ----------------------------------
# DAILY TICKET TREND
# ----------------------------------

st.divider()
st.subheader("📈 Daily Ticket Trend")

daily = (
    filtered.groupby(filtered["CREATED"].dt.date)["TICKET_ID"]
    .nunique()
    .rename("Tickets")
)

all_dates = pd.date_range(
    start=start_date,
    end=end_date,
    freq="D"
)

daily = daily.reindex(all_dates.date, fill_value=0)

trend = pd.DataFrame({
    "Date": all_dates,
    "Tickets": daily.values
})

fig = px.line(
    trend,
    x="Date",
    y="Tickets",
    markers=True,
    template="plotly_dark",
    title="Daily Ticket Volume"
)

fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Number of Tickets",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)


# ----------------------------------
# TOP 10 SERVICE AREAS
# ----------------------------------

st.divider()
st.subheader("🏆 Top 10 Service Areas")

area_rank = (
    filtered.groupby("AREA")["TICKET_ID"]
    .nunique()
    .reset_index(name="Ticket Count")
    .sort_values("Ticket Count", ascending=False)
    .head(10)
)

area_rank.insert(
    0,
    "Rank",
    range(1, len(area_rank) + 1)
)

col1, col2 = st.columns([1.2, 1])

with col1:
    st.dataframe(
        area_rank,
        use_container_width=True,
        hide_index=True
    )

with col2:
    fig_area = px.bar(
        area_rank.sort_values("Ticket Count"),
        x="Ticket Count",
        y="AREA",
        orientation="h",
        template="plotly_dark",
        title="Tickets by Area"
    )

    st.plotly_chart(
        fig_area,
        use_container_width=True
    )


# ----------------------------------
# ISSUE CATEGORY ANALYSIS
# ----------------------------------

st.divider()
st.subheader("📌 Issue Category Analysis")

category_rank = (
    filtered.groupby("ISSUE")["TICKET_ID"]
    .nunique()
    .reset_index(name="Ticket Count")
    .sort_values("Ticket Count", ascending=False)
)

fig_category = px.bar(
    category_rank,
    x="ISSUE",
    y="Ticket Count",
    template="plotly_dark",
    title="Tickets by Issue Category"
)

fig_category.update_layout(
    xaxis_title="Issue Category",
    yaxis_title="Number of Tickets"
)

st.plotly_chart(
    fig_category,
    use_container_width=True
)


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "CivicPulse | Ticket Analytics | Data-driven Service Intelligence"
)
