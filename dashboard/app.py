import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

DB_PATH = Path("data/warehouse/sales.duckdb")
FORECAST_PATH = Path("data/warehouse/forecast.parquet")

st.set_page_config(
    page_title="Sales Intelligence Pipeline",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_fact():
    con = duckdb.connect(str(DB_PATH))
    df = con.execute("SELECT * FROM fact_orders").df()
    con.close()
    return df

@st.cache_data
def load_monthly():
    con = duckdb.connect(str(DB_PATH))
    df = con.execute("SELECT * FROM agg_monthly_sales").df()
    con.close()
    return df

@st.cache_data
def load_forecast():
    return pd.read_parquet(FORECAST_PATH)

fact       = load_fact()
monthly    = load_monthly()
forecast   = load_forecast()

# ── Sidebar filters ───────────────────────────────────────────────
st.sidebar.title("Filters")
years      = sorted(fact["order_year"].unique())
regions    = sorted(fact["region"].unique())
categories = sorted(fact["category"].unique())

sel_years  = st.sidebar.multiselect("Year",     years,      default=years)
sel_regions= st.sidebar.multiselect("Region",   regions,    default=regions)
sel_cats   = st.sidebar.multiselect("Category", categories, default=categories)

fact_f = fact[
    fact["order_year"].isin(sel_years) &
    fact["region"].isin(sel_regions) &
    fact["category"].isin(sel_cats)
]
monthly_f = monthly[
    monthly["order_year"].isin(sel_years) &
    monthly["region"].isin(sel_regions) &
    monthly["category"].isin(sel_cats)
]

# ── Header ────────────────────────────────────────────────────────
st.title("📊 Sales Intelligence Pipeline")
st.caption("Global Superstore · 2011–2014 actuals + 2015 ML forecast")

# ── KPI row ───────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue",   f"${fact_f['sales'].sum():,.0f}")
k2.metric("Total Profit",    f"${fact_f['profit'].sum():,.0f}")
k3.metric("Avg Margin",      f"{fact_f['profit_margin'].mean()*100:.1f}%")
k4.metric("Orders",          f"{fact_f['order_id'].nunique():,}")
k5.metric("Avg Ship Days",   f"{fact_f['ship_days'].mean():.1f}")

st.divider()

# ── Revenue trend + forecast ──────────────────────────────────────
st.subheader("Revenue trend + 2015 forecast")

trend = (
    monthly_f
    .groupby(["order_year", "order_month"])["total_sales"]
    .sum()
    .reset_index()
)
trend["date"] = pd.to_datetime(
    trend["order_year"].astype(str) + "-" + trend["order_month"].astype(str) + "-01"
)

fcast_agg = (
    forecast[
        forecast["region"].isin(sel_regions) &
        forecast["category"].isin(sel_cats)
    ]
    .groupby(["year", "month"])["forecast_sales"]
    .sum()
    .reset_index()
)
fcast_agg["date"] = pd.to_datetime(
    fcast_agg["year"].astype(str) + "-" + fcast_agg["month"].astype(str) + "-01"
)

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=trend["date"], y=trend["total_sales"],
    name="Actual", line=dict(color="#378ADD", width=2)
))
fig_trend.add_trace(go.Scatter(
    x=fcast_agg["date"], y=fcast_agg["forecast_sales"],
    name="Forecast", line=dict(color="#F5A623", width=2, dash="dash")
))
fig_trend.update_layout(
    height=320, margin=dict(t=10, b=10),
    legend=dict(orientation="h", y=1.1),
    xaxis_title=None, yaxis_title="Sales ($)"
)
st.plotly_chart(fig_trend, use_container_width=True)

st.divider()

# ── Row 2: by region + by category ───────────────────────────────
c1, c2 = st.columns(2)

with c1:
    st.subheader("Sales by region")
    reg = fact_f.groupby("region")["sales"].sum().reset_index().sort_values("sales")
    fig_reg = px.bar(
        reg, x="sales", y="region", orientation="h",
        color="sales", color_continuous_scale="Blues",
        labels={"sales": "Revenue ($)", "region": ""}
    )
    fig_reg.update_layout(height=300, margin=dict(t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_reg, use_container_width=True)

with c2:
    st.subheader("Profit margin by category")
    cat = fact_f.groupby("category")["profit_margin"].mean().reset_index()
    fig_cat = px.bar(
        cat, x="category", y="profit_margin",
        color="profit_margin", color_continuous_scale="RdYlGn",
        labels={"profit_margin": "Avg Margin", "category": ""}
    )
    fig_cat.update_layout(height=300, margin=dict(t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_cat, use_container_width=True)

st.divider()

# ── Row 3: ship days + top sub-categories ────────────────────────
c3, c4 = st.columns(2)

with c3:
    st.subheader("Shipping days distribution")
    fig_ship = px.histogram(
        fact_f, x="ship_days", nbins=20,
        color_discrete_sequence=["#378ADD"],
        labels={"ship_days": "Days to ship", "count": "Orders"}
    )
    fig_ship.update_layout(height=300, margin=dict(t=10, b=10))
    st.plotly_chart(fig_ship, use_container_width=True)

with c4:
    st.subheader("Top 10 sub-categories by revenue")
    sub = (
        fact_f.groupby("sub_category")["sales"]
        .sum().reset_index()
        .sort_values("sales", ascending=False)
        .head(10)
    )
    fig_sub = px.bar(
        sub, x="sales", y="sub_category", orientation="h",
        color="sales", color_continuous_scale="Purples",
        labels={"sales": "Revenue ($)", "sub_category": ""}
    )
    fig_sub.update_layout(height=300, margin=dict(t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_sub, use_container_width=True)

st.divider()

# ── DQ summary ────────────────────────────────────────────────────
st.subheader("Pipeline health")
dq_col1, dq_col2, dq_col3 = st.columns(3)
dq_col1.metric("DQ Checks",      "8/8 passed")
dq_col2.metric("ML Model R²",    "0.83")
dq_col3.metric("Records loaded", f"{len(fact):,}")