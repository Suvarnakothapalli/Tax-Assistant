"""Standalone SQLite initialization and optional demonstration account seeder."""

from __future__ import annotations

from werkzeug.security import generate_password_hash

from config import Config
from database.db import get_db_connection, init_schema
from database.models import (
    get_user_by_email,
    save_tax_calculation,
    upsert_deductions,
    upsert_income_details,
    upsert_profile,
)
from tax_engine.comparator import compare_regimes
from tax_engine.optimizer import generate_tax_opportunities


def seed_demo_user(db_path: str | None = None) -> None:
    """
    Create an optional demonstration account (demo@taxassistant.in / Demo@1234)
    so reviewers can explore a pre-populated salaried taxpayer scenario immediately.
    Real registered accounts start with empty records.
    """
    conn = get_db_connection(db_path or Config.DATABASE_PATH)
    try:
        demo_email = "demo@taxassistant.in"
        existing = get_user_by_email(conn, demo_email)
        if existing:
            return

        pw_hash = generate_password_hash("Demo@1234")
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, is_demo) VALUES (?, ?, ?, 1)",
            ("Aarav Sharma (Demo)", demo_email, pw_hash),
        )
        user_id = cur.lastrowid
        conn.commit()

        fy = "FY 2025-26"
        profile = upsert_profile(
            conn,
            user_id,
            {
                "full_name": "Aarav Sharma (Demo)",
                "email": demo_email,
                "pan": "ABCDE1234F",
                "age": 32,
                "financial_year": fy,
                "residential_status": "Resident",
                "employment_type": "Salaried",
                "is_govt_employee": False,
                "preferred_regime": "auto",
            },
        )
        income = upsert_income_details(
            conn,
            user_id,
            fy,
            {
                "gross_salary": 1650000,
                "basic_plus_da": 800000,
                "hra_received": 320000,
                "rent_paid": 300000,
                "is_metro_city": True,
                "lta_other_exemptions": 25000,
                "professional_tax": 2400,
                "rental_income": 0,
                "municipal_taxes": 0,
                "home_loan_interest_let_out": 0,
                "home_loan_interest_self_occupied": 180000,
                "business_income": 0,
                "stcg_111a": 35000,
                "stcg_other": 0,
                "ltcg_112a": 145000,
                "ltcg_other": 0,
                "savings_interest": 14500,
                "fd_interest": 22000,
                "dividend_income": 8500,
                "other_income": 0,
            },
        )
        deductions = upsert_deductions(
            conn,
            user_id,
            fy,
            {
                "section_80c": 125000,
                "section_80ccd_1b": 30000,
                "section_80ccd_2": 48000,
                "section_80d_self": 20000,
                "section_80d_parents": 30000,
                "parents_senior_citizen": True,
                "section_80e": 0,
                "section_80g": 10000,
                "section_80tta_ttb": 10000,
            },
        )

        comparison = compare_regimes(profile, income, deductions, fy)
        opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
        save_tax_calculation(
            conn,
            user_id,
            fy,
            comparison,
            opportunities,
            save_history=True,
            label="Demo Baseline Computation",
        )
    finally:
        conn.close()


def initialize_database(db_path: str | None = None, seed_demo: bool = True) -> None:
    target = db_path or Config.DATABASE_PATH
    init_schema(target)
    if seed_demo:
        seed_demo_user(target)


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized at {Config.DATABASE_PATH}")
