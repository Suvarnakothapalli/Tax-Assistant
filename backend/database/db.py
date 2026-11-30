"""SQLite connection management and schema initialization."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import current_app, g


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_demo INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    pan TEXT DEFAULT '',
    age INTEGER NOT NULL DEFAULT 30,
    financial_year TEXT NOT NULL DEFAULT 'FY 2025-26',
    residential_status TEXT NOT NULL DEFAULT 'Resident',
    employment_type TEXT NOT NULL DEFAULT 'Salaried',
    is_govt_employee INTEGER NOT NULL DEFAULT 0,
    preferred_regime TEXT NOT NULL DEFAULT 'auto',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS income_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    financial_year TEXT NOT NULL,
    gross_salary REAL NOT NULL DEFAULT 0,
    basic_plus_da REAL NOT NULL DEFAULT 0,
    hra_received REAL NOT NULL DEFAULT 0,
    rent_paid REAL NOT NULL DEFAULT 0,
    is_metro_city INTEGER NOT NULL DEFAULT 1,
    lta_other_exemptions REAL NOT NULL DEFAULT 0,
    professional_tax REAL NOT NULL DEFAULT 0,
    rental_income REAL NOT NULL DEFAULT 0,
    municipal_taxes REAL NOT NULL DEFAULT 0,
    home_loan_interest_let_out REAL NOT NULL DEFAULT 0,
    home_loan_interest_self_occupied REAL NOT NULL DEFAULT 0,
    business_income REAL NOT NULL DEFAULT 0,
    stcg_111a REAL NOT NULL DEFAULT 0,
    stcg_other REAL NOT NULL DEFAULT 0,
    ltcg_112a REAL NOT NULL DEFAULT 0,
    ltcg_other REAL NOT NULL DEFAULT 0,
    savings_interest REAL NOT NULL DEFAULT 0,
    fd_interest REAL NOT NULL DEFAULT 0,
    dividend_income REAL NOT NULL DEFAULT 0,
    other_income REAL NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, financial_year),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS deductions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    financial_year TEXT NOT NULL,
    section_80c REAL NOT NULL DEFAULT 0,
    section_80ccd_1b REAL NOT NULL DEFAULT 0,
    section_80ccd_2 REAL NOT NULL DEFAULT 0,
    section_80d_self REAL NOT NULL DEFAULT 0,
    section_80d_parents REAL NOT NULL DEFAULT 0,
    parents_senior_citizen INTEGER NOT NULL DEFAULT 0,
    section_80e REAL NOT NULL DEFAULT 0,
    section_80g REAL NOT NULL DEFAULT 0,
    section_80tta_ttb REAL NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, financial_year),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tax_calculations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    financial_year TEXT NOT NULL,
    gross_income REAL NOT NULL DEFAULT 0,
    old_taxable_income REAL NOT NULL DEFAULT 0,
    old_deductions REAL NOT NULL DEFAULT 0,
    old_tax_before_cess REAL NOT NULL DEFAULT 0,
    old_cess REAL NOT NULL DEFAULT 0,
    old_total_tax REAL NOT NULL DEFAULT 0,
    new_taxable_income REAL NOT NULL DEFAULT 0,
    new_deductions REAL NOT NULL DEFAULT 0,
    new_tax_before_cess REAL NOT NULL DEFAULT 0,
    new_cess REAL NOT NULL DEFAULT 0,
    new_total_tax REAL NOT NULL DEFAULT 0,
    recommended_regime TEXT NOT NULL,
    potential_savings REAL NOT NULL DEFAULT 0,
    result_json TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, financial_year),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS calculation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    financial_year TEXT NOT NULL,
    label TEXT NOT NULL DEFAULT '',
    gross_income REAL NOT NULL DEFAULT 0,
    old_total_tax REAL NOT NULL DEFAULT 0,
    new_total_tax REAL NOT NULL DEFAULT 0,
    recommended_regime TEXT NOT NULL,
    potential_savings REAL NOT NULL DEFAULT 0,
    snapshot_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);
"""


def get_db_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Create a SQLite connection with row factory and foreign keys enabled."""
    path = db_path or current_app.config["DATABASE_PATH"]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db() -> sqlite3.Connection:
    """Get or open a request-scoped SQLite connection."""
    if "db" not in g:
        g.db = get_db_connection()
    return g.db


def close_db(e: BaseException | None = None) -> None:
    """Close request-scoped SQLite connection on teardown."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_schema(db_path: str | None = None) -> None:
    """Execute schema creation statements safely."""
    conn = get_db_connection(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()
