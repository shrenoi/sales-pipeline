from pathlib import Path
import pandas as pd
from loguru import logger

RAW_DIR = Path("data/raw")
STAGING_DIR = Path("data/staging")
SOURCE_FILE = RAW_DIR / "Global_Superstore2.csv"
OUTPUT_FILE = STAGING_DIR / "orders_raw.parquet"

EXPECTED_COLUMNS = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode",
    "Customer ID", "Customer Name", "Segment", "City", "State",
    "Country", "Postal Code", "Market", "Region", "Product ID",
    "Category", "Sub-Category", "Product Name", "Sales", "Quantity",
    "Discount", "Profit", "Shipping Cost", "Order Priority"
]

def ingest():
    logger.info("Starting ingestion...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"Source file not found: {SOURCE_FILE}")

    df = pd.read_csv(SOURCE_FILE, encoding="latin-1")
    logger.info(f"Loaded {len(df):,} rows, {df.shape[1]} columns")

    # Check expected columns
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")
    logger.info("Column validation passed")

    # Basic stats
    logger.info(f"Date range: {df['Order Date'].min()} → {df['Order Date'].max()}")
    logger.info(f"Null values:\n{df.isnull().sum()[df.isnull().sum() > 0]}")

    # Save to staging
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)
    logger.info(f"Saved staging file → {OUTPUT_FILE}")

    return df

if __name__ == "__main__":
    ingest()