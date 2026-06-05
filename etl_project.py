"""
ETL Pipeline Project - Sales Data Analysis
Author: Nishu Yadav
Description: Extracts raw sales data, transforms it using Pandas,
             and loads it into a SQLite database (no MySQL server needed)
"""

import pandas as pd
import sqlite3
from datetime import datetime

# ──────────────────────────────────────────
# EXTRACT — Generate raw sample data
# ──────────────────────────────────────────
def extract():
    data = {
        "order_id":    [101, 102, 103, 104, 105, 106, 107, 108],
        "customer":    ["Alice", "Bob", "Alice", "Charlie", "Bob", "Alice", "Dave", "Charlie"],
        "product":     ["Laptop", "Mouse", "Keyboard", "Laptop", "Monitor", "Mouse", "Keyboard", "Monitor"],
        "amount":      [75000, 500, 1200, 80000, 15000, 450, 1100, 14000],
        "date":        ["2024-01-05", "2024-01-07", "2024-01-10", "2024-02-01",
                        "2024-02-14", "2024-03-01", "2024-03-15", "2024-03-20"],
        "status":      ["completed", "completed", "pending", "completed",
                        "cancelled", "completed", "pending", "completed"]
    }
    df = pd.DataFrame(data)
    print("✅ EXTRACT: Raw data loaded")
    print(df.to_string(index=False))
    return df

# ──────────────────────────────────────────
# TRANSFORM — Clean and enrich the data
# ──────────────────────────────────────────
def transform(df):
    # Convert date column to datetime
    df["date"] = pd.to_datetime(df["date"])

    # Filter only completed orders
    df_clean = df[df["status"] == "completed"].copy()

    # Add derived columns
    df_clean["month"] = df_clean["date"].dt.month_name()
    df_clean["revenue_category"] = df_clean["amount"].apply(
        lambda x: "High Value" if x >= 10000 else "Low Value"
    )

    # Aggregate: total revenue per customer
    df_summary = df_clean.groupby("customer").agg(
        total_orders=("order_id", "count"),
        total_revenue=("amount", "sum")
    ).reset_index()

    print("\n✅ TRANSFORM: Data cleaned and aggregated")
    print(df_summary.to_string(index=False))
    return df_clean, df_summary

# ──────────────────────────────────────────
# LOAD — Load into SQLite database
# ──────────────────────────────────────────
def load(df_clean, df_summary):
    conn = sqlite3.connect("sales_pipeline.db")

    df_clean.to_sql("orders", conn, if_exists="replace", index=False)
    df_summary.to_sql("customer_summary", conn, if_exists="replace", index=False)

    # Verify load
    result = pd.read_sql("SELECT * FROM customer_summary ORDER BY total_revenue DESC", conn)
    print("\n✅ LOAD: Data loaded into SQLite database (sales_pipeline.db)")
    print(result.to_string(index=False))
    conn.close()

# ──────────────────────────────────────────
# MAIN — Run the pipeline
# ──────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("   ETL PIPELINE STARTED —", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 50)

    raw_df = extract()
    clean_df, summary_df = transform(raw_df)
    load(clean_df, summary_df)

    print("\n" + "=" * 50)
    print("   PIPELINE COMPLETE ✅")
    print("=" * 50)