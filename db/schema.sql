-- ============================================================
-- Fintech Data Analytics Dashboard - Database Schema (SQLite)
-- Normalised schema for storing time-series financial data:
-- accounts, categorised transactions, and portfolio holdings.
-- ============================================================

PRAGMA foreign_keys = ON;

-- Customer-facing accounts (e.g. Checking, Savings, Brokerage)
CREATE TABLE IF NOT EXISTS accounts (
    account_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    account_name    TEXT NOT NULL,
    account_type    TEXT NOT NULL CHECK (account_type IN ('Checking', 'Savings', 'Brokerage', 'Credit Card')),
    currency        TEXT NOT NULL DEFAULT 'USD',
    opening_balance REAL NOT NULL DEFAULT 0,
    created_date    DATE NOT NULL
);

-- Lookup table for transaction categories
CREATE TABLE IF NOT EXISTS categories (
    category_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name  TEXT NOT NULL UNIQUE,
    category_group TEXT NOT NULL CHECK (category_group IN ('Income', 'Expense', 'Transfer', 'Investment'))
);

-- Time-series transaction records
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id       INTEGER NOT NULL REFERENCES accounts(account_id),
    category_id      INTEGER NOT NULL REFERENCES categories(category_id),
    transaction_date DATE NOT NULL,
    amount           REAL NOT NULL,           -- positive = inflow, negative = outflow
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('Debit', 'Credit')),
    description      TEXT
);

-- Master list of investable assets
CREATE TABLE IF NOT EXISTS assets (
    asset_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker       TEXT NOT NULL UNIQUE,
    asset_name   TEXT NOT NULL,
    asset_class  TEXT NOT NULL CHECK (asset_class IN ('Equity', 'Bond', 'ETF', 'Crypto', 'Cash'))
);

-- Time-series portfolio holdings (one row per account/asset/date snapshot)
CREATE TABLE IF NOT EXISTS portfolio_holdings (
    holding_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id    INTEGER NOT NULL REFERENCES accounts(account_id),
    asset_id      INTEGER NOT NULL REFERENCES assets(asset_id),
    snapshot_date DATE NOT NULL,
    quantity      REAL NOT NULL,
    price         REAL NOT NULL,
    market_value  REAL NOT NULL
);

-- Helpful indexes for time-series queries
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account_id);
CREATE INDEX IF NOT EXISTS idx_holdings_date ON portfolio_holdings(snapshot_date);
CREATE INDEX IF NOT EXISTS idx_holdings_account ON portfolio_holdings(account_id);
