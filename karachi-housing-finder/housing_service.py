"""Data cleaning, SQLite queries, and nearest-home matching for Karachi Housing Finder."""

import json
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

AREA_MAP = {
    "dha phase 6": "DHA Phase 6",
    "dha-6": "DHA Phase 6",
    "clifton": "Clifton",
    "pechs": "PECHS",
    "gulshan-e-iqbal": "Gulshan-e-Iqbal",
    "gulshan": "Gulshan-e-Iqbal",
    "north nazimabad": "North Nazimabad",
    "bahria town": "Bahria Town",
}
MATCH_FEATURE_COLS = ["bedrooms", "sqft", "price_crore"]
LISTING_COLUMNS = [
    "listing_id", "title", "area_id", "area_name", "bedrooms", "baths",
    "sqft", "price_crore", "year_built", "price_per_sqft_pkr",
]


def run_housing_etl(
    areas_df: pd.DataFrame, raw_listings_df: pd.DataFrame, db_path: Path
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw listings, replace SQLite tables, and write a quality report."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    clean = raw_listings_df.copy()
    report: dict[str, Any] = {"raw_listings": int(len(clean))}

    before = len(clean)
    clean = clean.drop_duplicates(subset=["listing_id"], keep="first").copy()
    report["duplicates_removed"] = int(before - len(clean))

    clean["area_name"] = (
        clean["area_raw"].astype("string").str.strip().str.lower().map(AREA_MAP)
    )
    area_lookup = dict(zip(areas_df["area_name"], areas_df["area_id"]))
    clean["area_id"] = clean["area_name"].map(area_lookup)

    # Do not silently lose records with missing optional year_built values.
    clean["price_crore"] = pd.to_numeric(clean["price_crore"], errors="coerce")
    clean["bedrooms"] = pd.to_numeric(clean["bedrooms"], errors="coerce")
    clean["baths"] = pd.to_numeric(clean["baths"], errors="coerce")
    clean["sqft"] = pd.to_numeric(clean["sqft"], errors="coerce")
    clean["year_built"] = pd.to_numeric(clean["year_built"], errors="coerce")

    invalid_price = clean["price_crore"].le(0) | clean["price_crore"].isna()
    report["negative_prices_dropped"] = int(invalid_price.sum())
    clean = clean.loc[~invalid_price].copy()

    q1 = float(clean["price_crore"].quantile(0.25))
    q3 = float(clean["price_crore"].quantile(0.75))
    iqr = q3 - q1
    upper_bound = q3 + 1.5 * iqr
    outlier_mask = clean["price_crore"] > upper_bound
    report["outlier_prices_dropped"] = int(outlier_mask.sum())
    clean = clean.loc[~outlier_mask].copy()

    report["missing_year_built_kept"] = int(clean["year_built"].isna().sum())
    # Unmapped neighborhoods are data-quality failures, not silently discarded rows.
    if clean["area_id"].isna().any():
        unknown = clean.loc[clean["area_id"].isna(), "area_raw"].astype(str).unique().tolist()
        raise ValueError(f"Unmapped neighborhood values: {unknown}")

    clean["price_per_sqft_pkr"] = np.where(
        clean["sqft"].gt(0), clean["price_crore"] * 10_000_000 / clean["sqft"], np.nan
    )
    clean = clean[LISTING_COLUMNS].reset_index(drop=True)
    report["clean_listings"] = int(len(clean))
    report["price_outlier_upper_bound_crore"] = round(float(upper_bound), 6)

    with sqlite3.connect(db_path) as conn:
        areas_df.to_sql("areas", conn, if_exists="replace", index=False)
        clean.to_sql("listings", conn, if_exists="replace", index=False)

    report_path = db_path.parent / "quality_report.json"
    report_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return clean, report


def query_all_listings(db_path: Path) -> pd.DataFrame:
    sql = """
        SELECT l.listing_id, l.title, a.area_name, a.zone,
               l.bedrooms, l.baths, l.sqft, l.price_crore, l.year_built,
               l.price_per_sqft_pkr
        FROM listings AS l
        INNER JOIN areas AS a ON l.area_id = a.area_id
        ORDER BY l.listing_id ASC
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def query_area_summary(db_path: Path, min_listings: int = 1) -> pd.DataFrame:
    sql = """
        SELECT a.area_name, a.zone,
               COUNT(l.listing_id) AS listing_count,
               ROUND(AVG(l.price_crore), 2) AS avg_price_crore,
               ROUND(AVG(l.sqft), 0) AS avg_sqft
        FROM areas AS a
        INNER JOIN listings AS l ON a.area_id = l.area_id
        GROUP BY a.area_name, a.zone
        HAVING COUNT(l.listing_id) >= ?
        ORDER BY avg_price_crore DESC
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=(int(min_listings),))


def query_empty_areas(db_path: Path) -> pd.DataFrame:
    sql = """
        SELECT a.area_id, a.area_name, a.zone
        FROM areas AS a
        LEFT JOIN listings AS l ON a.area_id = l.area_id
        WHERE l.listing_id IS NULL
        ORDER BY a.area_name
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def find_similar_homes(
    listings_df: pd.DataFrame,
    target_bedrooms: int,
    target_sqft: int,
    target_price_crore: float,
    top_n: int = 5,
) -> pd.DataFrame:
    """Rank homes by min-max-scaled Euclidean distance from buyer preferences."""
    if top_n < 0:
        raise ValueError("top_n must be non-negative")
    if listings_df.empty or top_n == 0:
        result = listings_df.head(0).copy()
        result["distance"] = pd.Series(dtype=float)
        result["match_pct"] = pd.Series(dtype=float)
        return result

    raw_matrix = listings_df[MATCH_FEATURE_COLS].to_numpy(dtype=np.float64)
    col_min = raw_matrix.min(axis=0)
    col_max = raw_matrix.max(axis=0)
    safe_span = np.where((col_max - col_min) == 0, 1.0, col_max - col_min)
    norm_matrix = (raw_matrix - col_min) / safe_span

    target_raw = np.array(
        [float(target_bedrooms), float(target_sqft), float(target_price_crore)],
        dtype=np.float64,
    )
    target_norm = (target_raw - col_min) / safe_span
    distances = np.linalg.norm(norm_matrix - target_norm, axis=1)
    max_dist = float(np.sqrt(len(MATCH_FEATURE_COLS)))
    match_scores = np.round(np.clip(1.0 - distances / max_dist, 0.0, 1.0) * 100, 1)

    ranked = listings_df.copy()
    ranked["distance"] = distances
    ranked["match_pct"] = match_scores
    return ranked.sort_values(
        ["distance", "listing_id"], ascending=[True, True], kind="stable"
    ).head(top_n).reset_index(drop=True)
