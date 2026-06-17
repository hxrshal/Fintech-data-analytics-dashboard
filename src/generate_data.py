"""
generate_data.py
-----------------
Generates a realistic synthetic dataset for the Fintech Data Analytics
Dashboard project: accounts, categorised transactions, asset master data,
and portfolio holdings (monthly snapshots over 2 years).

Output: CSV files written to data/raw/, ready to be loaded into SQLite
via src/load_to_db.py.
"""

import numpy as np
import pandas as pd
from datetime import date, timedelta
import os

RNG = np.random.default_rng(42)
RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

START_DATE = date(2024, 1, 1)
END_DATE = date(2025, 12, 31)


# ------------------------------------------------------------------
# 1. Accounts
# ------------------------------------------------------------------
accounts = pd.DataFrame([
    {"account_id": 1, "account_name": "Primary Checking", "account_type": "Checking",
     "currency": "USD", "opening_balance": 4500.00, "created_date": "2024-01-01"},
    {"account_id": 2, "account_name": "High-Yield Savings", "account_type": "Savings",
     "currency": "USD", "opening_balance": 12000.00, "created_date": "2024-01-01"},
    {"account_id": 3, "account_name": "Brokerage Account", "account_type": "Brokerage",
     "currency": "USD", "opening_balance": 25000.00, "created_date": "2024-01-01"},
    {"account_id": 4, "account_name": "Rewards Credit Card", "account_type": "Credit Card",
     "currency": "USD", "opening_balance": 0.00, "created_date": "2024-01-01"},
])


# ------------------------------------------------------------------
# 2. Categories
# ------------------------------------------------------------------
categories = pd.DataFrame([
    {"category_id": 1,  "category_name": "Salary",              "category_group": "Income"},
    {"category_id": 2,  "category_name": "Interest Income",      "category_group": "Income"},
    {"category_id": 3,  "category_name": "Dividend Income",      "category_group": "Income"},
    {"category_id": 4,  "category_name": "Rent",                 "category_group": "Expense"},
    {"category_id": 5,  "category_name": "Groceries",            "category_group": "Expense"},
    {"category_id": 6,  "category_name": "Utilities",            "category_group": "Expense"},
    {"category_id": 7,  "category_name": "Dining Out",           "category_group": "Expense"},
    {"category_id": 8,  "category_name": "Transportation",       "category_group": "Expense"},
    {"category_id": 9,  "category_name": "Entertainment",        "category_group": "Expense"},
    {"category_id": 10, "category_name": "Insurance",            "category_group": "Expense"},
    {"category_id": 11, "category_name": "Healthcare",           "category_group": "Expense"},
    {"category_id": 12, "category_name": "Shopping",             "category_group": "Expense"},
    {"category_id": 13, "category_name": "Internal Transfer",    "category_group": "Transfer"},
    {"category_id": 14, "category_name": "Investment Purchase",  "category_group": "Investment"},
])


# ------------------------------------------------------------------
# 3. Assets
# ------------------------------------------------------------------
assets = pd.DataFrame([
    {"asset_id": 1, "ticker": "AAPL", "asset_name": "Apple Inc.",            "asset_class": "Equity"},
    {"asset_id": 2, "ticker": "MSFT", "asset_name": "Microsoft Corp.",       "asset_class": "Equity"},
    {"asset_id": 3, "ticker": "VOO",  "asset_name": "Vanguard S&P 500 ETF",  "asset_class": "ETF"},
    {"asset_id": 4, "ticker": "BND",  "asset_name": "Vanguard Total Bond ETF","asset_class": "Bond"},
    {"asset_id": 5, "ticker": "BTC",  "asset_name": "Bitcoin",               "asset_class": "Crypto"},
])


# ------------------------------------------------------------------
# 4. Transactions (daily granularity over 2 years)
# ------------------------------------------------------------------
def month_range(start, end):
    months = []
    cur = date(start.year, start.month, 1)
    while cur <= end:
        months.append(cur)
        if cur.month == 12:
            cur = date(cur.year + 1, 1, 1)
        else:
            cur = date(cur.year, cur.month + 1, 1)
    return months


tx_rows = []
tx_id = 1
months = month_range(START_DATE, END_DATE)

for m in months:
    # --- Recurring income: Salary on the 1st into Checking
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 1,
        "transaction_date": m.replace(day=1), "amount": round(RNG.normal(6200, 150), 2),
        "transaction_type": "Credit", "description": "Monthly Salary"
    })
    tx_id += 1

    # --- Recurring expense: Rent on the 3rd
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 4,
        "transaction_date": m.replace(day=3), "amount": -1850.00,
        "transaction_type": "Debit", "description": "Apartment Rent"
    })
    tx_id += 1

    # --- Utilities ~5th
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 6,
        "transaction_date": m.replace(day=5), "amount": -round(RNG.normal(180, 25), 2),
        "transaction_type": "Debit", "description": "Electricity & Internet"
    })
    tx_id += 1

    # --- Insurance ~7th
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 10,
        "transaction_date": m.replace(day=7), "amount": -210.00,
        "transaction_type": "Debit", "description": "Health & Auto Insurance"
    })
    tx_id += 1

    # --- Savings interest income (small, monthly)
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 2, "category_id": 2,
        "transaction_date": m.replace(day=28) if m.month != 2 else m.replace(day=25),
        "amount": round(12000 * (0.045 / 12) * (1 + RNG.normal(0, 0.05)), 2),
        "transaction_type": "Credit", "description": "Savings Interest"
    })
    tx_id += 1

    # --- Transfer from checking to savings (variable)
    transfer_amt = round(max(200, RNG.normal(500, 150)), 2)
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 13,
        "transaction_date": m.replace(day=10), "amount": -transfer_amt,
        "transaction_type": "Debit", "description": "Transfer to Savings"
    })
    tx_id += 1
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 2, "category_id": 13,
        "transaction_date": m.replace(day=10), "amount": transfer_amt,
        "transaction_type": "Credit", "description": "Transfer from Checking"
    })
    tx_id += 1

    # --- Brokerage contribution (investment purchase)
    invest_amt = round(max(300, RNG.normal(800, 200)), 2)
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 3, "category_id": 14,
        "transaction_date": m.replace(day=12), "amount": invest_amt,
        "transaction_type": "Credit", "description": "Brokerage Contribution"
    })
    tx_id += 1

    # --- Dividend income (quarterly, every 3rd month)
    if m.month % 3 == 0:
        tx_rows.append({
            "transaction_id": tx_id, "account_id": 3, "category_id": 3,
            "transaction_date": m.replace(day=15), "amount": round(RNG.normal(120, 30), 2),
            "transaction_type": "Credit", "description": "Dividend Payout"
        })
        tx_id += 1

    # --- Variable, random discretionary spending across the month
    n_random_tx = RNG.integers(15, 25)
    discretionary_categories = [5, 7, 8, 9, 11, 12]  # Groceries, Dining, Transport, Entertainment, Health, Shopping
    weights = [0.30, 0.22, 0.15, 0.13, 0.08, 0.12]

    for _ in range(n_random_tx):
        cat = RNG.choice(discretionary_categories, p=weights)
        day = int(RNG.integers(1, 29))
        # Spending amount depends loosely on category
        base_amounts = {5: 65, 7: 45, 8: 35, 9: 55, 11: 80, 12: 70}
        amount = -round(abs(RNG.normal(base_amounts[cat], base_amounts[cat] * 0.4)), 2)
        descriptions = {
            5: "Grocery Store", 7: "Restaurant", 8: "Ride Share / Fuel",
            9: "Streaming / Movies", 11: "Pharmacy", 12: "Online Shopping"
        }
        # Half of credit-card spend goes through the Credit Card account
        acct = 4 if RNG.random() < 0.5 else 1
        tx_rows.append({
            "transaction_id": tx_id, "account_id": acct, "category_id": int(cat),
            "transaction_date": m.replace(day=day), "amount": amount,
            "transaction_type": "Debit", "description": descriptions[cat]
        })
        tx_id += 1

    # --- Monthly credit card payment from checking (pay off card)
    tx_rows.append({
        "transaction_id": tx_id, "account_id": 1, "category_id": 13,
        "transaction_date": m.replace(day=20), "amount": -round(RNG.normal(450, 100), 2),
        "transaction_type": "Debit", "description": "Credit Card Payment"
    })
    tx_id += 1

transactions = pd.DataFrame(tx_rows)
transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"]).dt.date
transactions = transactions.sort_values("transaction_date").reset_index(drop=True)
transactions["transaction_id"] = range(1, len(transactions) + 1)


# ------------------------------------------------------------------
# 5. Portfolio holdings (monthly snapshots, brokerage account = 3)
# ------------------------------------------------------------------
# Simulate a price random walk for each asset, starting from realistic prices
start_prices = {"AAPL": 185.0, "MSFT": 375.0, "VOO": 430.0, "BND": 72.0, "BTC": 42000.0}
monthly_drift = {"AAPL": 0.012, "MSFT": 0.015, "VOO": 0.010, "BND": 0.002, "BTC": 0.025}
monthly_vol = {"AAPL": 0.06, "MSFT": 0.05, "VOO": 0.035, "BND": 0.01, "BTC": 0.18}

# Quantities held grow slightly each month as new contributions are invested
base_qty = {"AAPL": 8, "MSFT": 5, "VOO": 12, "BND": 20, "BTC": 0.15}
qty_growth_per_month = {"AAPL": 0.15, "MSFT": 0.08, "VOO": 0.25, "BND": 0.3, "BTC": 0.002}

holdings_rows = []
holding_id = 1
prices = start_prices.copy()

for i, m in enumerate(months):
    for _, asset in assets.iterrows():
        ticker = asset["ticker"]
        if i > 0:
            shock = RNG.normal(monthly_drift[ticker], monthly_vol[ticker])
            prices[ticker] = max(prices[ticker] * (1 + shock), 0.01)

        qty = base_qty[ticker] + qty_growth_per_month[ticker] * i
        market_value = round(qty * prices[ticker], 2)

        holdings_rows.append({
            "holding_id": holding_id,
            "account_id": 3,
            "asset_id": int(asset["asset_id"]),
            "snapshot_date": m,
            "quantity": round(qty, 6),
            "price": round(prices[ticker], 2),
            "market_value": market_value
        })
        holding_id += 1

portfolio_holdings = pd.DataFrame(holdings_rows)


# ------------------------------------------------------------------
# 6. Write to CSV
# ------------------------------------------------------------------
accounts.to_csv(os.path.join(RAW_DIR, "accounts.csv"), index=False)
categories.to_csv(os.path.join(RAW_DIR, "categories.csv"), index=False)
assets.to_csv(os.path.join(RAW_DIR, "assets.csv"), index=False)
transactions.to_csv(os.path.join(RAW_DIR, "transactions.csv"), index=False)
portfolio_holdings.to_csv(os.path.join(RAW_DIR, "portfolio_holdings.csv"), index=False)

print(f"Generated {len(accounts)} accounts")
print(f"Generated {len(categories)} categories")
print(f"Generated {len(assets)} assets")
print(f"Generated {len(transactions)} transactions")
print(f"Generated {len(portfolio_holdings)} portfolio holding snapshots")
print(f"\nCSV files written to: {os.path.abspath(RAW_DIR)}")
