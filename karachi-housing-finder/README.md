# Karachi Housing Finder

A small ETL + SQLite + nearest-home matching + Streamlit project for Karachi property listings.

## Setup

1. Place the original `areas.csv` and `listings_raw.csv` in `data/raw/` (keep both files unchanged).
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Run tests from the project root: `pytest -v tests/test_housing.py`.
5. Launch the dashboard: `streamlit run app.py`.

The app creates `data/cleaned/karachi_housing.db` and `data/cleaned/quality_report.json` on first run. The raw CSV files are only read, never written.

## Features

- Repeatable cleaning pipeline with duplicate, invalid-price, and IQR-outlier accounting.
- Missing `year_built` values are retained and counted.
- SQLite INNER JOIN, parameterized HAVING, and LEFT JOIN anti-join queries.
- Min-max-scaled Euclidean nearest-home matcher.
- Median-price bar charts, neighborhood-colored size/price scatter plot, and plain-English chart captions.
- Derived `price_per_sqft_pkr` field.

## GitHub submission

Do not commit `.venv/`, `__pycache__/`, generated database files, or private credentials. Keep the original raw CSVs in `data/raw/` if the instructor expects the dataset to be included and its license/class instructions permit it.
