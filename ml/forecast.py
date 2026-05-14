import duckdb
import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
import pickle

DB_PATH = Path("data/warehouse/sales.duckdb")
MODEL_PATH = Path("ml/model.pkl")
FORECAST_PATH = Path("data/warehouse/forecast.parquet")


def load_data():
    con = duckdb.connect(str(DB_PATH))
    df = con.execute("SELECT * FROM agg_monthly_sales").df()
    con.close()
    return df


def prepare_features(df):
    le = LabelEncoder()
    df = df.copy()
    df["region_enc"]   = le.fit_transform(df["region"])
    df["category_enc"] = le.fit_transform(df["category"])

    features = [
        "order_year", "order_month", "order_quarter",
        "region_enc", "category_enc",
        "total_profit", "avg_margin", "order_count"
    ]
    target = "total_sales"
    return df[features], df[target], df


def train():
    logger.info("Loading data from warehouse...")
    df = load_data()

    X, y, df_full = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    logger.info(f"Training on {len(X_train):,} rows, testing on {len(X_test):,} rows")

    model = GradientBoostingRegressor(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        random_state=42
    )
    model.fit(X_train, y_train)

    # --- Evaluate ---
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2  = r2_score(y_test, preds)
    logger.info(f"MAE: ${mae:,.2f} | R²: {r2:.4f}")

    # --- Save model ---
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    logger.info(f"Model saved → {MODEL_PATH}")

    # --- Generate future forecast (next 4 quarters) ---
    forecast_rows = []
    regions    = df["region"].unique()
    categories = df["category"].unique()

    le_region   = LabelEncoder().fit(df["region"])
    le_category = LabelEncoder().fit(df["category"])

    for region in regions:
        for category in categories:
            for month in [1, 4, 7, 10]:  # one month per quarter
                row = {
                    "order_year"    : 2015,
                    "order_month"   : month,
                    "order_quarter" : (month // 3) + 1,
                    "region_enc"    : le_region.transform([region])[0],
                    "category_enc"  : le_category.transform([category])[0],
                    "total_profit"  : df["total_profit"].mean(),
                    "avg_margin"    : df["avg_margin"].mean(),
                    "order_count"   : df["order_count"].mean(),
                }
                pred = model.predict(pd.DataFrame([row]))[0]
                forecast_rows.append({
                    "year"          : 2015,
                    "month"         : month,
                    "quarter"       : row["order_quarter"],
                    "region"        : region,
                    "category"      : category,
                    "forecast_sales": round(pred, 2)
                })

    forecast_df = pd.DataFrame(forecast_rows)
    forecast_df.to_parquet(FORECAST_PATH, index=False)
    logger.info(f"Forecast saved → {FORECAST_PATH} ({len(forecast_df)} rows)")

    return mae, r2


if __name__ == "__main__":
    train()