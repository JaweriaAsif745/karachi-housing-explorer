# Karachi Housing Finder 🏠

A data-driven housing discovery application built with **Python, Pandas, NumPy, SQLite, and Streamlit**. This project transforms inconsistent Karachi property listings into a clean, structured database and helps homebuyers find suitable properties based on their preferred bedrooms, house size, and budget.

Developed as a Week 2 Portfolio Project for the AI Bootcamp.

## 📌 Project Overview

Raw property listings often contain inconsistent neighborhood names, duplicate records, invalid prices, extreme outliers, and missing values. These issues can lead to misleading analysis and unreliable recommendations.

The Karachi Housing Finder addresses these challenges through a repeatable data-cleaning pipeline, SQL-based neighborhood analysis, a Euclidean-distance home-matching algorithm, and an interactive Streamlit dashboard.

## ✨ Key Features

### 1. Data Cleaning & ETL Pipeline
- Removes duplicate property listings using `listing_id`.
- Standardizes inconsistent neighborhood names using an area mapping dictionary.
- Associates listings with neighborhood IDs.
- Removes zero, negative, and extreme property prices using the IQR method.
- Preserves missing `year_built` values instead of dropping otherwise valid records.
- Saves cleaned data into SQLite tables.
- Generates a JSON data quality report.

### 2. SQL Analysis
Uses SQLite queries to explore property listings and neighborhood information.

- **All Listings:** Combines listings and neighborhood details using an INNER JOIN.
- **Area Summary:** Groups listings by neighborhood and zone, with a parameterized HAVING condition.
- **Empty Areas:** Identifies neighborhoods with no available listings using a LEFT JOIN.

### 3. Closest Home Matcher
Helps buyers identify properties closest to their preferences.

Users can specify:
- Preferred number of bedrooms.
- Desired property size in square feet.
- Maximum or preferred budget in PKR Crore.

The matching algorithm:
- Applies Min-Max scaling to bedrooms, square footage, and price.
- Scales buyer preferences using the same feature ranges.
- Calculates Euclidean distance between each property and the buyer's preferences.
- Converts distance into a match percentage.
- Returns the closest properties.

### 4. Interactive Streamlit Dashboard

The dashboard provides an interactive interface for exploring Karachi housing listings.

**Visualizations include:**

- **Median Price by Neighborhood:** Compares median property prices across neighborhoods.
- **Median Price by Bedrooms:** Compares median prices for 2, 3, 4, and 5-bedroom properties.
- **Property Size vs. Price:** A scatter plot showing the relationship between square footage and price, with neighborhoods distinguished by color.

Each chart includes a short explanation to help users interpret the results accurately.

### 5. Price per Square Foot
Includes a derived property metric:

`Price per Sq Ft = (Price in Crore × 10,000,000) / Square Feet`

This supports more meaningful comparisons between properties of different sizes.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations and distance calculations |
| SQLite | Structured data storage and SQL queries |
| Streamlit | Interactive web application |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualizations |
| Pytest | Automated testing |

## 📁 Project Structure

```text
karachi-housing-finder/
│
├── app.py
├── housing_service.py
├── requirements.txt
├── README.md
├── assignment2.txt
│
├── data/
│   ├── raw/
│   │   ├── areas.csv
│   │   └── listings_raw.csv
│   │
│   └── cleaned/
│       ├── karachi_housing.db
│       └── quality_report.json
│
└── tests/
    └── test_housing.py
```

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or later
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/karachi-housing-finder.git
cd karachi-housing-finder
```

### 2. Create a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
```

If PowerShell blocks script activation, you can use the virtual environment's Python executable directly.

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Automated Tests

```bash
pytest -v tests/test_housing.py
```

The project includes three tests covering:
- ETL cleaning and repeatability.
- SQL joins and HAVING queries.
- Similar-home matching.

### 5. Launch the Streamlit Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

`http://localhost:8501`

## 📊 Data Quality & Integrity

The pipeline is designed to clean inconsistent records while preserving valid information.

Important considerations:
- Duplicate listings are removed.
- Invalid and extreme prices are excluded.
- Neighborhood names are standardized.
- Missing construction years are retained.
- Neighborhoods with zero listings remain available for SQL analysis.

The raw CSV files are kept unchanged. Cleaning operations are performed on working copies of the data.

## 🎯 Learning Outcomes

This project demonstrates practical skills in:

- Data preprocessing and quality assurance.
- Repeatable ETL pipeline development.
- Relational database design and SQLite.
- SQL joins, grouping, and filtering.
- Feature scaling and Euclidean-distance calculations.
- Exploratory data analysis and visualization.
- Building interactive data applications with Streamlit.
- Writing and running automated tests with Pytest.

## 🚀 Future Improvements

Potential extensions include:
- Adding more Karachi neighborhoods and property listings.
- Incorporating additional property features.
- Developing price prediction using Linear Regression.
- Adding map-based property exploration.
- Deploying the application for public access.

## 👩‍💻 Author

**Jaweria Asif**

BS Software Engineering | Artificial Intelligence & Machine Learning

Karachi, Pakistan

- GitHub: [JaweriaAsif745](https://github.com/JaweriaAsif745)
- LinkedIn: [Jaweria Asif](https://www.linkedin.com/in/jaweria-asif-khan/)

---

*Built as part of the Week 2 AI Bootcamp Portfolio Project.*
