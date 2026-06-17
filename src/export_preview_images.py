"""
export_preview_images.py
-------------------------
Generates a few standalone PNG charts (saved to images/) so the README
can show preview screenshots of the dashboard without opening Jupyter.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

plt.rcParams['figure.figsize'] = (9, 4.5)
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3


def load(name):
    return pd.read_csv(os.path.join(PROCESSED_DIR, f"{name}.csv"))


# 1. Income vs Expenses
cashflow = load("monthly_cashflow")
cashflow["month"] = pd.to_datetime(cashflow["month"])

fig, ax = plt.subplots()
ax.plot(cashflow["month"], cashflow["income"], marker="o", label="Income", color="#2E7D32")
ax.plot(cashflow["month"], cashflow["expenses"], marker="o", label="Expenses", color="#C62828")
ax.set_title("Monthly Income vs. Expenses")
ax.set_ylabel("USD")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, "income_vs_expenses.png"), dpi=120)
plt.close()

# 2. Spending by category (pie)
spending = load("spending_by_category")
category_cols = [c for c in spending.columns if c != "month"]
totals = spending[category_cols].sum().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(totals, labels=totals.index, autopct="%1.1f%%", startangle=140,
       wedgeprops={"edgecolor": "white"})
ax.set_title("Total Spend by Category")
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, "spending_by_category.png"), dpi=120)
plt.close()

# 3. Portfolio value over time
pv = load("portfolio_value")
pv["snapshot_date"] = pd.to_datetime(pv["snapshot_date"])

fig, ax = plt.subplots()
ax.plot(pv["snapshot_date"], pv["total_market_value"], marker="o", color="#6A1B9A")
ax.fill_between(pv["snapshot_date"], pv["total_market_value"], alpha=0.1, color="#6A1B9A")
ax.set_title("Total Portfolio Market Value Over Time")
ax.set_ylabel("USD")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, "portfolio_value.png"), dpi=120)
plt.close()

# 4. Portfolio allocation
alloc = load("portfolio_allocation")

fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(alloc["allocation_pct"], labels=alloc["ticker"], autopct="%1.1f%%",
       startangle=140, wedgeprops={"edgecolor": "white"})
ax.set_title("Current Portfolio Allocation")
plt.tight_layout()
plt.savefig(os.path.join(IMAGES_DIR, "portfolio_allocation.png"), dpi=120)
plt.close()

print(f"Saved preview images to {os.path.abspath(IMAGES_DIR)}")
