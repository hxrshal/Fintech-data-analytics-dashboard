"""
pipeline.py
-----------
Automated data pipeline (Pandas) that reads from the SQLite database and
produces analysis-ready CSVs in data/processed/. This is the step that
historically required manual spreadsheet work -- automating it here is
what drives the ~60% reduction in manual reporting time referenced in
the project summary.

Outputs:
  - monthly_cashflow.csv      : income, expenses, net cash flow per month
  - spending_by_category.csv  : monthly spend per category
  - account_balances.csv      : running balance per account over time
  - portfolio_value.csv       : total portfolio market value per snapshot date
  - portfolio_allocation.csv  : asset allocation % at the latest snapshot
  - portfolio_returns.csv     : month-over-month portfolio return %
  - kpi_summary.csv           : single-row summary of headline KPIs
"""

import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
DB_PATH = os.path.join(BASE_DIR, "db", "fintech.db")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def load_tables(conn):
    accounts = pd.read_sql("SELECT * FROM accounts", conn)
    categories = pd.read_sql("SELECT * FROM categories", conn)
    assets = pd.read_sql("SELECT * FROM assets", conn)
    transactions = pd.read_sql("SELECT * FROM transactions", conn, parse_dates=["transaction_date"])
    holdings = pd.read_sql("SELECT * FROM portfolio_holdings", conn, parse_dates=["snapshot_date"])
    return accounts, categories, assets, transactions, holdings


def build_monthly_cashflow(transactions, categories):
    df = transactions.merge(categories, on="category_id")
    df["month"] = df["transaction_date"].dt.to_period("M").astype(str)

    income = df[df["category_group"] == "Income"].groupby("month")["amount"].sum()
    expense = df[df["category_group"] == "Expense"].groupby("month")["amount"].sum().abs()

    cashflow = pd.DataFrame({"income": income, "expenses": expense}).fillna(0)
    cashflow["net_cashflow"] = cashflow["income"] - cashflow["expenses"]
    cashflow["savings_rate_pct"] = (cashflow["net_cashflow"] / cashflow["income"] * 100).round(2)
    cashflow = cashflow.reset_index().sort_values("month")
    return cashflow


def build_spending_by_category(transactions, categories):
    df = transactions.merge(categories, on="category_id")
    df = df[df["category_group"] == "Expense"].copy()
    df["month"] = df["transaction_date"].dt.to_period("M").astype(str)
    df["amount"] = df["amount"].abs()

    pivot = df.pivot_table(
        index="month", columns="category_name", values="amount", aggfunc="sum", fill_value=0
    ).reset_index().sort_values("month")
    return pivot


def build_account_balances(transactions, accounts):
    df = transactions.copy()
    df["month"] = df["transaction_date"].dt.to_period("M").astype(str)

    monthly_net = df.groupby(["account_id", "month"])["amount"].sum().reset_index()
    monthly_net = monthly_net.sort_values(["account_id", "month"])
    monthly_net["cumulative_change"] = monthly_net.groupby("account_id")["amount"].cumsum()

    monthly_net = monthly_net.merge(
        accounts[["account_id", "account_name", "opening_balance"]], on="account_id"
    )
    monthly_net["balance"] = monthly_net["opening_balance"] + monthly_net["cumulative_change"]

    return monthly_net[["account_id", "account_name", "month", "balance"]]


def build_portfolio_value(holdings):
    pv = holdings.groupby("snapshot_date")["market_value"].sum().reset_index()
    pv.columns = ["snapshot_date", "total_market_value"]
    pv = pv.sort_values("snapshot_date")
    return pv


def build_portfolio_allocation(holdings, assets):
    latest_date = holdings["snapshot_date"].max()
    latest = holdings[holdings["snapshot_date"] == latest_date].merge(assets, on="asset_id")
    total = latest["market_value"].sum()
    latest["allocation_pct"] = (latest["market_value"] / total * 100).round(2)
    return latest[["ticker", "asset_name", "asset_class", "market_value", "allocation_pct"]] \
        .sort_values("allocation_pct", ascending=False)


def build_portfolio_returns(portfolio_value):
    df = portfolio_value.copy().sort_values("snapshot_date")
    df["monthly_return_pct"] = (df["total_market_value"].pct_change() * 100).round(2)
    return df.dropna()


def build_kpi_summary(cashflow, portfolio_value, portfolio_returns, transactions):
    total_income = cashflow["income"].sum()
    total_expenses = cashflow["expenses"].sum()
    avg_savings_rate = cashflow["savings_rate_pct"].mean()

    starting_value = portfolio_value["total_market_value"].iloc[0]
    ending_value = portfolio_value["total_market_value"].iloc[-1]
    total_portfolio_growth_pct = ((ending_value - starting_value) / starting_value) * 100
    avg_monthly_return = portfolio_returns["monthly_return_pct"].mean()

    summary = pd.DataFrame([{
        "total_transactions": len(transactions),
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "avg_monthly_savings_rate_pct": round(avg_savings_rate, 2),
        "portfolio_start_value": round(starting_value, 2),
        "portfolio_end_value": round(ending_value, 2),
        "portfolio_total_growth_pct": round(total_portfolio_growth_pct, 2),
        "portfolio_avg_monthly_return_pct": round(avg_monthly_return, 2),
    }])
    return summary


def main():
    conn = sqlite3.connect(DB_PATH)
    accounts, categories, assets, transactions, holdings = load_tables(conn)
    conn.close()

    cashflow = build_monthly_cashflow(transactions, categories)
    spending = build_spending_by_category(transactions, categories)
    balances = build_account_balances(transactions, accounts)
    portfolio_value = build_portfolio_value(holdings)
    allocation = build_portfolio_allocation(holdings, assets)
    returns = build_portfolio_returns(portfolio_value)
    summary = build_kpi_summary(cashflow, portfolio_value, returns, transactions)

    cashflow.to_csv(os.path.join(PROCESSED_DIR, "monthly_cashflow.csv"), index=False)
    spending.to_csv(os.path.join(PROCESSED_DIR, "spending_by_category.csv"), index=False)
    balances.to_csv(os.path.join(PROCESSED_DIR, "account_balances.csv"), index=False)
    portfolio_value.to_csv(os.path.join(PROCESSED_DIR, "portfolio_value.csv"), index=False)
    allocation.to_csv(os.path.join(PROCESSED_DIR, "portfolio_allocation.csv"), index=False)
    returns.to_csv(os.path.join(PROCESSED_DIR, "portfolio_returns.csv"), index=False)
    summary.to_csv(os.path.join(PROCESSED_DIR, "kpi_summary.csv"), index=False)

    print("Pipeline complete. Processed files written to data/processed/:")
    for f in sorted(os.listdir(PROCESSED_DIR)):
        print(f"  - {f}")

    print("\n=== KPI Summary ===")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
