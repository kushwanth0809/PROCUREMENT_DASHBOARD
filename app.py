import streamlit as st
import pandas as pd
import snowflake.connector

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Procurement Analytics Dashboard",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Executive Procurement Analytics Dashboard")
st.markdown("Analyze vendor spend, discounts, and procurement trends")

# --------------------------------------------------
# CONNECT TO SNOWFLAKE (LOCAL)
# --------------------------------------------------
def get_connection():
    return snowflake.connector.connect(
        user=st.secrets["snowflake"]["user"],
        password=st.secrets["snowflake"]["password"],
        account=st.secrets["snowflake"]["account"],
        warehouse=st.secrets["snowflake"]["warehouse"],
        database=st.secrets["snowflake"]["database"],
        schema=st.secrets["snowflake"]["schema"],
        role=st.secrets["snowflake"]["role"]
    )

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data(ttl=600)
def load_data():
    conn = get_connection()
    query = """
        SELECT *
        FROM VW_PROCUREMENT_ANALYSIS
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

df = load_data()

if df.empty:
    st.warning("No data available.")
    st.stop()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.header("🔍 Filters")

year = st.sidebar.selectbox(
    "Year",
    sorted(df["YEAR"].unique())
)

vendor = st.sidebar.selectbox(
    "Vendor",
    ["All"] + sorted(df["VENDOR_NAME"].unique())
)

city = st.sidebar.selectbox(
    "City",
    ["All"] + sorted(df["CITY"].unique())
)

category = st.sidebar.selectbox(
    "Category",
    ["All"] + sorted(df["CATEGORY"].unique())
)

# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------
fdf = df[df["YEAR"] == year]

if vendor != "All":
    fdf = fdf[fdf["VENDOR_NAME"] == vendor]

if city != "All":
    fdf = fdf[fdf["CITY"] == city]

if category != "All":
    fdf = fdf[fdf["CATEGORY"] == category]

# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------
st.markdown("## 📌 Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("💰 Total Spend", f"₹ {fdf['NET_AMOUNT'].sum():,.2f}")
c2.metric("📦 Total Quantity", int(fdf["QUANTITY"].sum()))
c3.metric("🏷️ Total Discount", f"₹ {fdf['DISCOUNT_AMOUNT'].sum():,.2f}")
c4.metric("🧾 Avg Invoice Value", f"₹ {fdf['NET_AMOUNT'].mean():,.2f}")

st.markdown("---")

# --------------------------------------------------
# CHARTS
# --------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Spend by Vendor")
    vendor_spend = (
        fdf.groupby("VENDOR_NAME")["NET_AMOUNT"]
        .sum()
        .reset_index()
        .sort_values("NET_AMOUNT", ascending=False)
    )
    st.bar_chart(vendor_spend, x="VENDOR_NAME", y="NET_AMOUNT")

with col2:
    st.subheader("📈 Spend Trend Over Time")
    daily_spend = (
        fdf.groupby("TRANSACTION_DATE")["NET_AMOUNT"]
        .sum()
        .reset_index()
        .sort_values("TRANSACTION_DATE")
    )
    st.line_chart(daily_spend, x="TRANSACTION_DATE", y="NET_AMOUNT")

st.markdown("---")

st.subheader("🏙️ Spend by City")
city_spend = (
    fdf.groupby("CITY")["NET_AMOUNT"]
    .sum()
    .reset_index()
    .sort_values("NET_AMOUNT", ascending=False)
)
st.bar_chart(city_spend, x="CITY", y="NET_AMOUNT")

with st.expander("📄 View Raw Data"):
    st.dataframe(fdf)
