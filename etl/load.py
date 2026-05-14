from pathlib import Path
import pandas as pd
import duckdb
from loguru import logger

TRANSFORMED_FILE = Path("data/staging/orders_clean.parquet")
DB_PATH = Path("data/warehouse/sales.duckdb")


def load():
    logger.info("Starting load into DuckDB...")

    df = pd.read_parquet(TRANSFORMED_FILE)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(DB_PATH))

    # --- Fact table ---
    con.execute("DROP TABLE IF EXISTS fact_orders")
    con.execute("""
        CREATE TABLE fact_orders AS
        SELECT
            order_id, order_date, ship_date, ship_days,
            order_year, order_month, order_quarter,
            customer_id, product_id, category, sub_category,
            region, market, country,
            sales, quantity, discount, profit,
            shipping_cost, profit_margin, revenue_band
        FROM df
    """)
    logger.info(f"Loaded fact_orders: {con.execute('SELECT COUNT(*) FROM fact_orders').fetchone()[0]:,} rows")

    # --- Dimension: customers ---
    con.execute("DROP TABLE IF EXISTS dim_customers")
    con.execute("""
        CREATE TABLE dim_customers AS
        SELECT DISTINCT
            customer_id, customer_name, segment
        FROM df
    """)
    logger.info(f"Loaded dim_customers: {con.execute('SELECT COUNT(*) FROM dim_customers').fetchone()[0]:,} rows")

    # --- Dimension: products ---
    con.execute("DROP TABLE IF EXISTS dim_products")
    con.execute("""
        CREATE TABLE dim_products AS
        SELECT DISTINCT
            product_id, product_name, category, sub_category
        FROM df
    """)
    logger.info(f"Loaded dim_products: {con.execute('SELECT COUNT(*) FROM dim_products').fetchone()[0]:,} rows")

    # --- Aggregated: monthly sales summary ---
    con.execute("DROP TABLE IF EXISTS agg_monthly_sales")
    con.execute("""
        CREATE TABLE agg_monthly_sales AS
        SELECT
            order_year,
            order_quarter,
            order_month,
            region,
            category,
            ROUND(SUM(sales), 2)        AS total_sales,
            ROUND(SUM(profit), 2)       AS total_profit,
            ROUND(AVG(profit_margin), 4) AS avg_margin,
            COUNT(DISTINCT order_id)    AS order_count
        FROM fact_orders
        GROUP BY order_year, order_quarter, order_month, region, category
        ORDER BY order_year, order_month
    """)
    logger.info(f"Loaded agg_monthly_sales: {con.execute('SELECT COUNT(*) FROM agg_monthly_sales').fetchone()[0]:,} rows")

    con.close()
    logger.info(f"DuckDB warehouse saved → {DB_PATH}")


if __name__ == "__main__":
    load()