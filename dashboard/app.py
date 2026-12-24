import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from plotly.subplots import make_subplots
from sqlalchemy import create_engine, text
from ui import money, month_label, percentage

st.set_page_config(page_title="SoFlo Real Estate Tracker", layout="wide")
load_dotenv()


# ---------- database ----------
@st.cache_resource
def get_engine():
    url = (
        f"postgresql+psycopg://{os.getenv('PGUSER')}:{os.getenv('PGPASSWORD')}"
        f"@{os.getenv('PGHOST', 'localhost')}:{os.getenv('PGPORT', '5432')}"
        f"/{os.getenv('PGDATABASE')}"
    )
    return create_engine(url)


@st.cache_data(ttl=3600)
def query(sql: str, **params) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


# ---------- header + county picker ----------
st.title("South Florida Real Estate Tracker")

counties = query("SELECT DISTINCT county FROM marts.mart_county_monthly ORDER BY 1")
sel_county = st.selectbox("County", counties["county"].tolist())

st.caption(f"Qualified sales from Florida DOR tax roll data · {sel_county} County")

df = query(
    """
    SELECT * FROM marts.mart_county_monthly
    WHERE county = :county
    ORDER BY sale_month DESC
    """,
    county=sel_county,
)

if df.empty:
    st.warning(f"No data for {sel_county}.")
    st.stop()

df["sale_month"] = pd.to_datetime(df["sale_month"])

# ---------- metrics ----------
latest = df.iloc[0]

# find the same month last year by date, not by row position
prior_rows = df[df["sale_month"] == latest.sale_month - pd.DateOffset(years=1)]
prior = prior_rows.iloc[0] if not prior_rows.empty else None

price_yoy = (
    None
    if prior is None or not prior.median_price
    else (latest.median_price / prior.median_price - 1) * 100
)

st.caption(f"Latest month: {month_label(latest.sale_month)}")

c1, c2, c3 = st.columns(3)
c1.metric("Sales (latest month)", f"{int(latest.sales_count):,}")
c2.metric(
    "Median price",
    money(latest.median_price),
    delta=None if price_yoy is None else f"{percentage(price_yoy)} YoY",
)
c3.metric(
    "30-yr mortgage rate",
    "N/A" if pd.isna(latest.avg_rate_30yr) else f"{latest.avg_rate_30yr:.2f}%",
)

# ---------- price vs rate ----------
st.subheader("Median price vs. 30-yr mortgage rate")
trend = df.sort_values("sale_month")

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(
    go.Scatter(
        x=trend["sale_month"], y=trend["median_price"], name="Median price", mode="lines+markers"
    ),
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(
        x=trend["sale_month"],
        y=trend["avg_rate_30yr"],
        name="30-yr rate",
        mode="lines",
        line={"dash": "dot"},
    ),
    secondary_y=True,
)
fig.update_yaxes(title_text="Median price ($)", tickformat="$,.0f", secondary_y=False)
fig.update_yaxes(title_text="Rate (%)", secondary_y=True)
fig.update_layout(hovermode="x unified", height=450)
st.plotly_chart(fig, width="stretch")

# ---------- volume ----------
st.subheader("Sales per month")
fig2 = px.bar(
    trend, x="sale_month", y="sales_count", labels={"sale_month": "", "sales_count": "Sales"}
)
fig2.update_layout(height=300)
st.plotly_chart(fig2, width="stretch")

with st.expander("Monthly data"):
    st.dataframe(df, width="stretch", hide_index=True)

# ---------- address search ----------
st.subheader("Sales history lookup")

q = st.text_input("Search by address or parcel ID", placeholder="e.g. 1234 NW 1st St")

if q and len(q.strip()) >= 3:
    hits = query(
        """
        select sale_month, sale_price, address, city, zip, property_type,
               living_sqft, year_built, price_per_sqft, parcel_id
        from marts.fct_sales
        where county = :county
          and (address ilike :q or parcel_id ilike :q)
        order by sale_month desc
        limit 200
        """,
        county=sel_county,
        q=f"%{q.strip()}%",
    )

    if hits.empty:
        st.warning(f"No sales found in {sel_county}.")
    else:
        st.caption(f"{len(hits):,} sales found (max 200 shown)")
        st.dataframe(
            hits,
            width="stretch",
            hide_index=True,
            column_config={
                "sale_month": st.column_config.DateColumn("Month", format="MMM YYYY"),
                "sale_price": st.column_config.NumberColumn("Price", format="dollar"),
                "price_per_sqft": st.column_config.NumberColumn("$/sq ft", format="dollar"),
                "living_sqft": st.column_config.NumberColumn("Sq ft", format="%d"),
                "year_built": st.column_config.NumberColumn("Built", format="%d"),
            },
        )
elif q:
    st.info("Type at least 3 characters.")

# ---------- ZIP table ----------
st.subheader("ZIP codes: last 12 months vs. prior 12")

types = query("SELECT DISTINCT property_type FROM marts.mart_zip_monthly ORDER BY 1")
sel_types = st.multiselect(
    "Property type",
    types["property_type"].tolist(),
    default=["Single Family", "Condo"],
)

if not sel_types:
    st.info("Pick at least one property type.")
    st.stop()

zips = query(
    """
    with bounds as (
        select max(sale_month) as mx
        from marts.mart_zip_monthly
        where county = :county
    ),
    windowed as (
        select
            z.zip,
            z.sales_count,
            z.median_price,
            case
                when z.sale_month > b.mx - interval '12 months' then 'ttm'
                when z.sale_month > b.mx - interval '24 months' then 'prior'
            end as period
        from marts.mart_zip_monthly z
        cross join bounds b
        where z.county = :county
          and z.property_type = any(:types)
    )
    select
        zip,
        sum(sales_count) filter (where period = 'ttm')               as sales_ttm,
        percentile_cont(0.5) within group (order by median_price)
            filter (where period = 'ttm')                             as median_ttm,
        percentile_cont(0.5) within group (order by median_price)
            filter (where period = 'prior')                           as median_prior
    from windowed
    where period is not null
    group by zip
    having sum(sales_count) filter (where period = 'ttm') >= 10
    """,
    county=sel_county,
    types=sel_types,
)

for col in ["median_ttm", "median_prior"]:
    zips[col] = pd.to_numeric(zips[col], errors="coerce")

zips["yoy_pct"] = (zips["median_ttm"] / zips["median_prior"] - 1) * 100
zips = zips.sort_values("yoy_pct", ascending=False, na_position="last")

st.dataframe(
    zips,
    width="stretch",
    hide_index=True,
    column_config={
        "zip": "ZIP",
        "sales_ttm": st.column_config.NumberColumn("Sales (12 mo)", format="%d"),
        "median_ttm": st.column_config.NumberColumn("Median (12 mo)", format="dollar"),
        "median_prior": st.column_config.NumberColumn("Median (prior 12)", format="dollar"),
        "yoy_pct": st.column_config.NumberColumn("YoY %", format="%.1f%%"),
    },
)