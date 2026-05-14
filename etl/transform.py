from pathlib import Path
import pandas as pd
from loguru import logger

STAGING_FILE = Path("data/staging/orders_raw.parquet")
TRANSFORMED_FILE = Path("data/staging/orders_clean.parquet")


def transform():
    logger.info("Starting transformation...")

    df = pd.read_parquet(STAGING_FILE)
    logger.info(f"Loaded {len(df):,} rows from staging")

    # --- 1. Fix dtypes ---
    df["Order Date"] = pd.to_datetime(df["Order Date"], dayfirst=True)
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], dayfirst=True)
    logger.info("Parsed date columns")

    # --- 2. Clean column names ---
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    # --- 3. Drop duplicates ---
    before = len(df)
    df = df.drop_duplicates(subset=["order_id", "product_id"])
    logger.info(f"Dropped {before - len(df):,} duplicate rows")

    # --- 4. Handle nulls ---
    df["postal_code"] = df["postal_code"].fillna("UNKNOWN").astype(str)
    df = df.dropna(subset=["sales", "profit", "quantity"])
    logger.info(f"Rows after null handling: {len(df):,}")

    # --- 5. Feature engineering ---
    df["order_year"]    = df["order_date"].dt.year
    df["order_month"]   = df["order_date"].dt.month
    df["order_quarter"] = df["order_date"].dt.quarter
    df["ship_days"]     = (df["ship_date"] - df["order_date"]).dt.days
    df["profit_margin"] = (df["profit"] / df["sales"].replace(0, pd.NA)).round(4)
    df["profit_margin"] = df["profit_margin"].clip(lower=-5, upper=5)  
    df["revenue_band"]  = pd.cut(
        df["sales"],
        bins=[0, 100, 500, 1000, float("inf")],
        labels=["low", "medium", "high", "premium"]
    )
    logger.info("Feature engineering done")

    # --- 6. Save cleaned parquet ---
    df.to_parquet(TRANSFORMED_FILE, index=False)
    logger.info(f"Saved clean file → {TRANSFORMED_FILE}")

    return df


if __name__ == "__main__":
    transform()