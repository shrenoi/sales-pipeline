# Sales Intelligence Pipeline

An end-to-end data engineering project built to demonstrate production-grade pipeline
skills: ingestion, transformation, data quality validation, warehouse modelling,
ML forecasting, and a live BI dashboard.

---

## Architecture
```
Raw CSV (Kaggle)
│
▼
Ingest        →  schema validation, parquet staging
│
▼
Transform     →  cleaning, feature engineering, type casting
│
▼
Load          →  DuckDB warehouse, star schema
→  fact_orders, dim_customers, dim_products, agg_monthly_sales
│
▼
DQ Checks     →  8 automated checks, completeness, validity, uniqueness
│
▼
ML Forecast   →  GradientBoostingRegressor, R² 0.84
→  2015 quarterly forecast by region + category
│
▼
Dashboard     →  Streamlit + Plotly, live filters
```
---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 |
| Data processing | pandas, PyArrow |
| Warehouse | DuckDB |
| Data quality | Custom automated checks |
| ML | scikit-learn (GradientBoostingRegressor) |
| Dashboard | Streamlit, Plotly |
| Logging | Loguru |
| Dataset | Kaggle Global Superstore |

---

## Results

| Metric | Value |
|---|---|
| Records processed | 51,252 |
| Duplicates removed | 38 |
| DQ checks | 8/8 passed |
| ML MAE | ~$1,540 |
| ML R² | 0.84 |
| Pipeline runtime | 6.59s |

---

## Quickstart

### 1. Clone and set up

```bash
git clone https://github.com/YOUR_USERNAME/sales-pipeline.git
cd sales-pipeline
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add the dataset

Download Global_Superstore2.csv from Kaggle and place it in data/raw/.

### 3. Run the pipeline

```bash
python run_pipeline.py
```

### 4. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

---

## Project Structure
sales-pipeline/
├── etl/
│   ├── ingest.py        # Raw CSV → parquet staging
│   ├── transform.py     # Cleaning, feature engineering
│   └── load.py          # DuckDB warehouse + star schema
├── dq/
│   └── checks.py        # 8 automated data quality checks
├── ml/
│   └── forecast.py      # Sales forecasting model
├── dashboard/
│   └── app.py           # Streamlit BI dashboard
├── data/
│   ├── raw/             # Source CSV (not committed)
│   ├── staging/         # Intermediate parquet files
│   └── warehouse/       # DuckDB + forecast parquet
├── run_pipeline.py      # Single-command pipeline runner
└── requirements.txt

---

## Key Engineering Decisions

- Parquet for staging — typed, compressed, faster than CSV for downstream steps
- DuckDB as warehouse — serverless, SQL-native, no infra needed for local dev; swap to Snowflake or BigQuery in production with minimal changes
- Star schema — fact + dimension tables mirror real warehouse modelling patterns
- DQ before ML — data quality gates run before the model trains, preventing silent failures from propagating to forecasts
- Margin capping — profit margins clipped to [-5, 5] after DQ investigation revealed legitimate high-discount orders skewing the distribution

---

## Resume Bullet

Built an end-to-end sales intelligence pipeline in Python processing 51K+ records — ETL with pandas/PyArrow, DuckDB star schema warehouse, 8 automated DQ checks, GradientBoosting forecast model (R² 0.84, MAE ~$1,540), and a Streamlit dashboard with live regional and category filters. Full pipeline runs in under 7 seconds.

Paste that directly into your README.md file and save. The architecture block will render cleanly on GitHub since it avoids nested code fences.You said: pls why does it look like this pls fixpls why does it look like this pls fix3:47 PMClaude responded: The tree structure is breaking because it's not inside a code block in your README.The tree structure is breaking because it's not inside a code block in your README. Replace the entire Project Structure section with this — the key is the triple backticks wrapping the tree:
## Project Structure

```
sales-pipeline/
├── etl/
│   ├── ingest.py        # Raw CSV → parquet staging
│   ├── transform.py     # Cleaning, feature engineering
│   └── load.py          # DuckDB warehouse + star schema
├── dq/
│   └── checks.py        # 8 automated data quality checks
├── ml/
│   └── forecast.py      # Sales forecasting model
├── dashboard/
│   └── app.py           # Streamlit BI dashboard
├── data/
│   ├── raw/             # Source CSV (not committed)
│   ├── staging/         # Intermediate parquet files
│   └── warehouse/       # DuckDB + forecast parquet
├── run_pipeline.py      # Single-command pipeline runner
└── requirements.txt
```

---


## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 |
| Data processing | pandas, PyArrow |
| Warehouse | DuckDB |
| Data quality | Custom automated checks |
| ML | scikit-learn (GradientBoostingRegressor) |
| Dashboard | Streamlit, Plotly |
| Logging | Loguru |
| Dataset | Kaggle Global Superstore |

---

## Results

| Metric | Value |
|---|---|
| Records processed | 51,252 |
| Duplicates removed | 38 |
| DQ checks | 8/8 passed |
| ML MAE | ~$1,540 |
| ML R² | 0.84 |
| Pipeline runtime | 6.59s |

---

## Quickstart

### 1. Clone and set up

```bash
git clone https://github.com/shrenoi/sales-pipeline.git
cd sales-pipeline
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add the dataset

Download Global_Superstore2.csv from Kaggle and place it in data/raw/.

### 3. Run the pipeline

```bash
python run_pipeline.py
```

### 4. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

---

## Project Structure
```
sales-pipeline/
├── etl/
│   ├── ingest.py        # Raw CSV → parquet staging
│   ├── transform.py     # Cleaning, feature engineering
│   └── load.py          # DuckDB warehouse + star schema
├── dq/
│   └── checks.py        # 8 automated data quality checks
├── ml/
│   └── forecast.py      # Sales forecasting model
├── dashboard/
│   └── app.py           # Streamlit BI dashboard
├── data/
│   ├── raw/             # Source CSV (not committed)
│   ├── staging/         # Intermediate parquet files
│   └── warehouse/       # DuckDB + forecast parquet
├── run_pipeline.py      # Single-command pipeline runner
└── requirements.txt
```
---

## Key Engineering Decisions

- Parquet for staging: typed, compressed, faster than CSV for downstream steps
- DuckDB as warehouse: serverless, SQL-native, no infra needed for local dev; swap to Snowflake or BigQuery in production with minimal changes
- Star schema: fact + dimension tables mirror real warehouse modelling patterns
- DQ before ML: data quality gates run before the model trains, preventing silent failures from propagating to forecasts
- Margin capping: profit margins clipped to [-5, 5] after DQ investigation revealed legitimate high-discount orders skewing the distribution

---