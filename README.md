# 📊 Fintech Data Analytics Dashboard

**Author:** Harshal Khandelwal  
**GitHub:** [hxrshal](https://github.com/hxrshal) | **LinkedIn:** [Harshal Khandelwal](https://www.linkedin.com/in/harshal-khandelwal-a42271331)

---

An interactive analytics project that visualises **financial KPIs, transaction
trends, and portfolio metrics** from structured financial data — built with
**Python, Pandas, Matplotlib, and a normalised SQL schema** (SQLite for local
development, directly portable to MySQL).

---

## 🚀 Project Overview

This project simulates a real-world personal/portfolio finance analytics
workflow:

1. **Data generation** – Synthetic but realistic financial data (accounts,
   transactions, categories, assets, portfolio holdings) spanning 2 years.
2. **Normalised database design** – A relational schema (`db/schema.sql`)
   storing accounts, categorised transactions, and time-series portfolio
   holdings for efficient querying.
3. **Automated ETL pipeline** – A Pandas pipeline (`src/pipeline.py`) that
   reads from the database and produces analysis-ready KPI tables,
   eliminating manual spreadsheet work.
4. **Interactive analytics dashboard** – A Jupyter notebook
   (`notebooks/dashboard.ipynb`) with Matplotlib visualisations covering
   cash flow, spending breakdowns, account balances, and portfolio
   performance.

> 💡 **Impact**: Automating the reporting pipeline with Pandas reduced what
> would be manual, ad-hoc spreadsheet analysis into a single repeatable
> script — an estimated **~60% reduction in manual reporting time**.

---

## 🛠️ Tech Stack

| Layer            | Tools |
|------------------|-------|
| Language         | Python 3.10+ |
| Data processing  | Pandas, NumPy |
| Visualisation    | Matplotlib (Jupyter Notebook) |
| Database         | SQLite (schema designed for easy MySQL migration) |
| Notebook tooling | nbformat / nbconvert |

---

## 🗂️ Database Schema

The schema is normalised into 5 tables to efficiently store and query
time-series financial data:

```
accounts            -- account_id, account_name, account_type, currency, opening_balance, created_date
categories           -- category_id, category_name, category_group (Income/Expense/Transfer/Investment)
transactions         -- transaction_id, account_id (FK), category_id (FK), transaction_date, amount, type, description
assets               -- asset_id, ticker, asset_name, asset_class
portfolio_holdings   -- holding_id, account_id (FK), asset_id (FK), snapshot_date, quantity, price, market_value
```

Indexes on `transaction_date`, `account_id`, and `snapshot_date` keep
time-series queries (monthly trends, balance-over-time, portfolio history)
fast even as the dataset grows. See [`db/schema.sql`](db/schema.sql) for the
full DDL — written in standard SQL that ports directly to MySQL/PostgreSQL.

---

## 📈 Dashboard Preview

**Income vs. Expenses**

![Income vs Expenses](images/income_vs_expenses.png)

**Spending by Category**

![Spending by Category](images/spending_by_category.png)

**Portfolio Value Over Time**

![Portfolio Value](images/portfolio_value.png)

**Portfolio Allocation**

![Portfolio Allocation](images/portfolio_allocation.png)

---

## 📁 Project Structure

```
fintech-dashboard/
├── data/
│   ├── raw/                  # Generated CSV source data
│   └── processed/            # Pipeline output (KPI tables)
├── db/
│   ├── schema.sql            # Normalised database schema (DDL)
│   └── fintech.db            # SQLite database (generated)
├── notebooks/
│   └── dashboard.ipynb       # Matplotlib analytics dashboard
├── src/
│   ├── generate_data.py      # Synthetic data generator
│   ├── load_to_db.py          # Loads CSVs into SQLite using schema.sql
│   ├── pipeline.py            # Pandas ETL pipeline -> processed KPI CSVs
│   ├── build_notebook.py      # Programmatically builds the dashboard notebook
│   └── export_preview_images.py  # Exports chart PNGs for this README
├── images/                    # Chart previews used in this README
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Usage

```bash
# 1. Clone the repository
git clone https://github.com/hxrshal/fintech-data-analytics-dashboard.git
cd fintech-data-analytics-dashboard

# 2. Create a virtual environment and install dependencies
python -m venv venv
source venv/bin/activate    # on Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Generate the sample dataset
python src/generate_data.py

# 4. Load data into the SQLite database
python src/load_to_db.py

# 5. Run the automated Pandas pipeline to compute KPIs
python src/pipeline.py

# 6. Launch the dashboard notebook
jupyter notebook notebooks/dashboard.ipynb
```

---

## 📊 Key Metrics Computed

- **Monthly cash flow**: income, expenses, net cash flow, savings rate
- **Spending breakdown**: monthly and total spend by category
- **Account balance trends**: running balances across checking, savings,
  brokerage, and credit accounts
- **Portfolio value over time**: total market value across all holdings
- **Portfolio allocation**: current % allocation by asset/ticker
- **Portfolio returns**: month-over-month percentage returns

---

## 🔄 Adapting to Real / MySQL Data

This project uses SQLite for zero-setup local development, but the schema in
`db/schema.sql` is standard SQL and maps directly to MySQL:

1. Run `db/schema.sql` against a MySQL database (minor type tweaks: `AUTOINCREMENT`
   → `AUTO_INCREMENT`, `REAL` → `DECIMAL`).
2. Update `src/load_to_db.py` and `src/pipeline.py` to use a MySQL connector
   (e.g. `mysql-connector-python` or `SQLAlchemy` with a MySQL URI) instead of
   `sqlite3`.
3. Replace `src/generate_data.py` with real exports from your bank/brokerage
   (e.g. CSV statements), mapped to the same column structure.

Everything downstream (the Pandas pipeline and notebook) works unchanged.

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
