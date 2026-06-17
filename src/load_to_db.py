"""
load_to_db.py
--------------
Loads the generated CSV datasets (data/raw/) into a normalised SQLite
database (db/fintech.db) using the schema defined in db/schema.sql.

This represents the "MySQL schema" design from the project description,
implemented with SQLite for easy local setup (no DB server required).
The schema and SQL are standard and port directly to MySQL/Postgres if needed.
"""

import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DB_PATH = os.path.join(BASE_DIR, "db", "fintech.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "db", "schema.sql")


def main():
    # Start fresh each run
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)

    # 1. Create schema
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())

    # 2. Load each CSV into its corresponding table
    table_files = {
        "accounts": "accounts.csv",
        "categories": "categories.csv",
        "assets": "assets.csv",
        "transactions": "transactions.csv",
        "portfolio_holdings": "portfolio_holdings.csv",
    }

    for table, filename in table_files.items():
        df = pd.read_csv(os.path.join(RAW_DIR, filename))
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"Loaded {len(df):>5} rows into '{table}'")

    conn.commit()
    conn.close()
    print(f"\nDatabase created at: {os.path.abspath(DB_PATH)}")


if __name__ == "__main__":
    main()
