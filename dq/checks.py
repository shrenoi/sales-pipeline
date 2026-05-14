import duckdb
import pandas as pd
from pathlib import Path
from loguru import logger

DB_PATH = Path("data/warehouse/sales.duckdb")


def run_checks():
    logger.info("Running data quality checks...")

    con = duckdb.connect(str(DB_PATH))
    df = con.execute("SELECT * FROM fact_orders").df()
    con.close()

    results = []

    def check(name, passed, detail=""):
        status = "PASS" if passed else "FAIL"
        results.append({"check": name, "status": status, "detail": detail})
        log = logger.info if passed else logger.warning
        log(f"[{status}] {name} {f'— {detail}' if detail else ''}")

    # --- Completeness ---
    check(
        "No nulls in key columns",
        df[["order_id", "sales", "profit", "quantity"]].isnull().sum().sum() == 0
    )

    # --- Validity ---
    neg_sales = (df["sales"] < 0).sum()
    check("Sales always positive", neg_sales == 0, f"{neg_sales} negative values")

    neg_qty = (df["quantity"] <= 0).sum()
    check("Quantity always > 0", neg_qty == 0, f"{neg_qty} invalid rows")

    ship_days_neg = (df["ship_days"] < 0).sum()
    check("Ship days non-negative", ship_days_neg == 0, f"{ship_days_neg} rows with negative ship days")

    # --- Margin sanity ---
    extreme_margin = df["profit_margin"].abs()
    extreme_count = (extreme_margin > 5).sum()
    check("Profit margin within [-5, 5]", extreme_count == 0, f"{extreme_count} extreme margin rows")

    # --- Completeness: row count ---
    check("Row count above threshold", len(df) > 50000, f"actual: {len(df):,}")

    # --- Uniqueness ---
    dupes = df.duplicated(subset=["order_id", "product_id"]).sum()
    check("No duplicate order+product combos", dupes == 0, f"{dupes} duplicates")

    # --- Referential: years in expected range ---
    unexpected_years = df[~df["order_year"].isin([2011, 2012, 2013, 2014])]
    check(
        "Order years in valid range",
        len(unexpected_years) == 0,
        f"{len(unexpected_years)} rows outside 2011–2014"
    )

    # --- Summary ---
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = total - passed

    logger.info(f"DQ complete: {passed}/{total} passed, {failed} failed")

    if failed > 0:
        logger.warning("Pipeline has DQ warnings — review before using dashboard")
    else:
        logger.success("All checks passed ✓")

    return results


if __name__ == "__main__":
    run_checks()