"""Streamlit dashboard for Karachi Housing Finder."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from housing_service import (
    find_similar_homes, query_all_listings, query_area_summary,
    query_empty_areas, run_housing_etl,
)

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "cleaned" / "karachi_housing.db"

st.set_page_config(page_title="Karachi Housing Finder", page_icon="🏠", layout="wide")
st.title("Karachi Housing Finder")
st.caption("Explore cleaned Karachi property listings and compare homes using transparent matching and median-price charts.")

areas_file = RAW_DIR / "areas.csv"
listings_file = RAW_DIR / "listings_raw.csv"
if not areas_file.exists() or not listings_file.exists():
    st.error("Starter data is missing. Put areas.csv and listings_raw.csv inside data/raw/. The raw files are never modified.")
    st.stop()

areas_raw_df = pd.read_csv(areas_file)
listings_raw_df = pd.read_csv(listings_file)
if "housing_report" not in st.session_state or not DB_PATH.exists():
    _, st.session_state["housing_report"] = run_housing_etl(areas_raw_df, listings_raw_df, DB_PATH)
report = st.session_state["housing_report"]
listings_df = query_all_listings(DB_PATH)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Raw listings", report["raw_listings"])
m2.metric("Duplicates removed", report["duplicates_removed"])
m3.metric("Invalid / outlier prices", report["negative_prices_dropped"] + report["outlier_prices_dropped"])
m4.metric("Clean homes", report["clean_listings"])
st.divider()

view = st.radio("Explore", ["Find similar homes", "Neighborhood SQL explorer", "Market charts", "Raw vs clean audit"], horizontal=True)
sns.set_theme(style="whitegrid")

if view == "Find similar homes":
    st.subheader("Tell us what you are looking for")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        bedrooms = st.selectbox("Bedrooms", [2, 3, 4, 5], index=1)
    with c2:
        sqft = st.slider("Area (sq ft)", 900, 4500, 1800, 100)
    with c3:
        budget = st.slider("Budget (PKR crore)", 1.0, 12.0, 3.8, 0.2)
    with c4:
        area_names = ["All neighborhoods"] + sorted(listings_df["area_name"].dropna().unique().tolist())
        area_filter = st.selectbox("Neighborhood", area_names)
    candidates = listings_df if area_filter == "All neighborhoods" else listings_df[listings_df["area_name"] == area_filter]
    matches = find_similar_homes(candidates, bedrooms, sqft, budget, top_n=5)
    st.subheader("Closest matching homes")
    if matches.empty:
        st.info("No listings match this filter.")
    else:
        st.dataframe(matches, use_container_width=True, hide_index=True)
        st.caption("Match percentage is a distance-based similarity score across bedrooms, area, and price; it is not a probability or guarantee.")

elif view == "Neighborhood SQL explorer":
    st.subheader("Neighborhood summary (INNER JOIN + GROUP BY + HAVING)")
    minimum = st.radio("Minimum listings", [1, 3, 4], horizontal=True)
    st.dataframe(query_area_summary(DB_PATH, min_listings=minimum), use_container_width=True, hide_index=True)
    st.subheader("Neighborhoods with zero listings (LEFT JOIN)")
    empty = query_empty_areas(DB_PATH)
    if empty.empty:
        st.success("Every neighborhood has at least one listing.")
    else:
        st.dataframe(empty, use_container_width=True, hide_index=True)

elif view == "Market charts":
    st.subheader("Median price by neighborhood")
    area_median = listings_df.groupby("area_name", as_index=False)["price_crore"].median().sort_values("price_crore", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.barplot(data=area_median, x="area_name", y="price_crore", hue="area_name", legend=False, ax=ax)
    ax.set_ylim(0, max(float(area_median["price_crore"].max()) * 1.2, 0.1))
    ax.set_xlabel("Neighborhood")
    ax.set_ylabel("Median price (PKR crore)")
    ax.tick_params(axis="x", rotation=25)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=3)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("How to read: Each bar shows the middle listed price in that neighborhood. The vertical axis starts at zero; taller bars indicate higher median prices.")

    st.subheader("Median price by bedrooms")
    bed_order = [2, 3, 4, 5]
    bed_median = listings_df.groupby("bedrooms")["price_crore"].median().reindex(bed_order).dropna().rename("price_crore").reset_index()
    bed_median["bed_label"] = bed_median["bedrooms"].astype(int).astype(str) + " Bed"
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(data=bed_median, x="bed_label", y="price_crore", color=sns.color_palette()[0], ax=ax)
    ax.set_ylim(0, max(float(bed_median["price_crore"].max()) * 1.2, 0.1))
    ax.set_xlabel("Bedrooms")
    ax.set_ylabel("Median price (PKR crore)")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=3)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("How to read: Compare the median asking price for 2-, 3-, 4-, and 5-bedroom homes. A higher bar means a higher typical listed price in that group.")

    st.subheader("Home size vs price")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.scatterplot(data=listings_df, x="sqft", y="price_crore", hue="area_name", s=110, ax=ax)
    ax.set_xlabel("Area (sq ft)")
    ax.set_ylabel("Price (PKR crore)")
    ax.legend(title="Neighborhood", loc="best")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("How to read: Each dot represents one home. Farther right means more floor area; higher means a higher asking price. Colors identify neighborhoods.")

else:
    st.subheader("Raw listings (read-only preview)")
    st.dataframe(listings_raw_df, use_container_width=True, hide_index=True)
    st.subheader("ETL quality report")
    st.json(report)
    if st.button("Re-run ETL", type="primary"):
        _, fresh_report = run_housing_etl(areas_raw_df, listings_raw_df, DB_PATH)
        st.session_state["housing_report"] = fresh_report
        st.success("ETL completed. Raw source files were not changed.")
        st.rerun()
