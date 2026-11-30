"""User-scoped SQLite data access functions for all domain tables."""

from __future__ import annotations

import json
import sqlite3
from typing import Any


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


# --- Users ---

def create_user(conn: sqlite3.Connection, name: str, email: str, password_hash: str, is_demo: bool = False) -> dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO users (name, email, password_hash, is_demo) VALUES (?, ?, ?, ?)",
        (name.strip(), email.strip().lower(), password_hash, 1 if is_demo else 0),
    )
    user_id = cur.lastrowid
    # Initialize default profile row for new user
    conn.execute(
        """
        INSERT INTO profiles (user_id, full_name, email, age, financial_year, residential_status, employment_type)
        VALUES (?, ?, ?, 30, 'FY 2025-26', 'Resident', 'Salaried')
        """,
        (user_id, name.strip(), email.strip().lower()),
    )
    conn.commit()
    return get_user_by_id(conn, user_id)  # type: ignore[return-value]


def get_user_by_email(conn: sqlite3.Connection, email: str) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, name, email, password_hash, is_demo, created_at FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    return _row_to_dict(row)


def get_user_by_id(conn: sqlite3.Connection, user_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, name, email, is_demo, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return _row_to_dict(row)


# --- Profiles ---

def get_profile(conn: sqlite3.Connection, user_id: int) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    data = _row_to_dict(row)
    if data:
        data["is_govt_employee"] = bool(data.get("is_govt_employee", 0))
    return data


def upsert_profile(conn: sqlite3.Connection, user_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    existing = get_profile(conn, user_id)
    full_name = str(payload.get("full_name", existing["full_name"] if existing else "")).strip()
    email = str(payload.get("email", existing["email"] if existing else "")).strip().lower()
    pan = str(payload.get("pan", existing["pan"] if existing else "")).strip().upper()
    age = int(payload.get("age", existing["age"] if existing else 30))
    financial_year = str(payload.get("financial_year", existing["financial_year"] if existing else "FY 2025-26"))
    residential_status = str(payload.get("residential_status", existing["residential_status"] if existing else "Resident"))
    employment_type = str(payload.get("employment_type", existing["employment_type"] if existing else "Salaried"))
    is_govt_employee = 1 if payload.get("is_govt_employee", existing["is_govt_employee"] if existing else False) else 0
    preferred_regime = str(payload.get("preferred_regime", existing["preferred_regime"] if existing else "auto"))

    conn.execute(
        """
        INSERT INTO profiles (
            user_id, full_name, email, pan, age, financial_year,
            residential_status, employment_type, is_govt_employee, preferred_regime, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id) DO UPDATE SET
            full_name = excluded.full_name,
            email = excluded.email,
            pan = excluded.pan,
            age = excluded.age,
            financial_year = excluded.financial_year,
            residential_status = excluded.residential_status,
            employment_type = excluded.employment_type,
            is_govt_employee = excluded.is_govt_employee,
            preferred_regime = excluded.preferred_regime,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            user_id,
            full_name,
            email,
            pan,
            age,
            financial_year,
            residential_status,
            employment_type,
            is_govt_employee,
            preferred_regime,
        ),
    )
    conn.execute("UPDATE users SET name = ? WHERE id = ?", (full_name, user_id))
    conn.commit()
    return get_profile(conn, user_id)  # type: ignore[return-value]


# --- Income Details ---

DEFAULT_INCOME: dict[str, Any] = {
    "gross_salary": 0.0,
    "basic_plus_da": 0.0,
    "hra_received": 0.0,
    "rent_paid": 0.0,
    "is_metro_city": True,
    "lta_other_exemptions": 0.0,
    "professional_tax": 0.0,
    "rental_income": 0.0,
    "municipal_taxes": 0.0,
    "home_loan_interest_let_out": 0.0,
    "home_loan_interest_self_occupied": 0.0,
    "business_income": 0.0,
    "stcg_111a": 0.0,
    "stcg_other": 0.0,
    "ltcg_112a": 0.0,
    "ltcg_other": 0.0,
    "savings_interest": 0.0,
    "fd_interest": 0.0,
    "dividend_income": 0.0,
    "other_income": 0.0,
}


def get_income_details(conn: sqlite3.Connection, user_id: int, financial_year: str) -> dict[str, Any]:
    row = conn.execute(
        "SELECT * FROM income_details WHERE user_id = ? AND financial_year = ?",
        (user_id, financial_year),
    ).fetchone()
    if not row:
        return {"user_id": user_id, "financial_year": financial_year, **DEFAULT_INCOME}
    data = dict(row)
    data["is_metro_city"] = bool(data.get("is_metro_city", 1))
    return data


def upsert_income_details(
    conn: sqlite3.Connection, user_id: int, financial_year: str, payload: dict[str, Any]
) -> dict[str, Any]:
    vals = {
        k: (1 if payload.get(k, DEFAULT_INCOME[k]) else 0)
        if k == "is_metro_city"
        else float(payload.get(k, 0) or 0)
        for k in DEFAULT_INCOME
    }
    conn.execute(
        """
        INSERT INTO income_details (
            user_id, financial_year,
            gross_salary, basic_plus_da, hra_received, rent_paid, is_metro_city,
            lta_other_exemptions, professional_tax,
            rental_income, municipal_taxes, home_loan_interest_let_out, home_loan_interest_self_occupied,
            business_income, stcg_111a, stcg_other, ltcg_112a, ltcg_other,
            savings_interest, fd_interest, dividend_income, other_income, updated_at
        ) VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
        )
        ON CONFLICT(user_id, financial_year) DO UPDATE SET
            gross_salary = excluded.gross_salary,
            basic_plus_da = excluded.basic_plus_da,
            hra_received = excluded.hra_received,
            rent_paid = excluded.rent_paid,
            is_metro_city = excluded.is_metro_city,
            lta_other_exemptions = excluded.lta_other_exemptions,
            professional_tax = excluded.professional_tax,
            rental_income = excluded.rental_income,
            municipal_taxes = excluded.municipal_taxes,
            home_loan_interest_let_out = excluded.home_loan_interest_let_out,
            home_loan_interest_self_occupied = excluded.home_loan_interest_self_occupied,
            business_income = excluded.business_income,
            stcg_111a = excluded.stcg_111a,
            stcg_other = excluded.stcg_other,
            ltcg_112a = excluded.ltcg_112a,
            ltcg_other = excluded.ltcg_other,
            savings_interest = excluded.savings_interest,
            fd_interest = excluded.fd_interest,
            dividend_income = excluded.dividend_income,
            other_income = excluded.other_income,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            user_id,
            financial_year,
            vals["gross_salary"],
            vals["basic_plus_da"],
            vals["hra_received"],
            vals["rent_paid"],
            vals["is_metro_city"],
            vals["lta_other_exemptions"],
            vals["professional_tax"],
            vals["rental_income"],
            vals["municipal_taxes"],
            vals["home_loan_interest_let_out"],
            vals["home_loan_interest_self_occupied"],
            vals["business_income"],
            vals["stcg_111a"],
            vals["stcg_other"],
            vals["ltcg_112a"],
            vals["ltcg_other"],
            vals["savings_interest"],
            vals["fd_interest"],
            vals["dividend_income"],
            vals["other_income"],
        ),
    )
    conn.commit()
    return get_income_details(conn, user_id, financial_year)


# --- Deductions ---

DEFAULT_DEDUCTIONS: dict[str, Any] = {
    "section_80c": 0.0,
    "section_80ccd_1b": 0.0,
    "section_80ccd_2": 0.0,
    "section_80d_self": 0.0,
    "section_80d_parents": 0.0,
    "parents_senior_citizen": False,
    "section_80e": 0.0,
    "section_80g": 0.0,
    "section_80tta_ttb": 0.0,
}


def get_deductions(conn: sqlite3.Connection, user_id: int, financial_year: str) -> dict[str, Any]:
    row = conn.execute(
        "SELECT * FROM deductions WHERE user_id = ? AND financial_year = ?",
        (user_id, financial_year),
    ).fetchone()
    if not row:
        return {"user_id": user_id, "financial_year": financial_year, **DEFAULT_DEDUCTIONS}
    data = dict(row)
    data["parents_senior_citizen"] = bool(data.get("parents_senior_citizen", 0))
    return data


def upsert_deductions(
    conn: sqlite3.Connection, user_id: int, financial_year: str, payload: dict[str, Any]
) -> dict[str, Any]:
    vals = {
        k: (1 if payload.get(k, DEFAULT_DEDUCTIONS[k]) else 0)
        if k == "parents_senior_citizen"
        else float(payload.get(k, 0) or 0)
        for k in DEFAULT_DEDUCTIONS
    }
    conn.execute(
        """
        INSERT INTO deductions (
            user_id, financial_year,
            section_80c, section_80ccd_1b, section_80ccd_2,
            section_80d_self, section_80d_parents, parents_senior_citizen,
            section_80e, section_80g, section_80tta_ttb, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id, financial_year) DO UPDATE SET
            section_80c = excluded.section_80c,
            section_80ccd_1b = excluded.section_80ccd_1b,
            section_80ccd_2 = excluded.section_80ccd_2,
            section_80d_self = excluded.section_80d_self,
            section_80d_parents = excluded.section_80d_parents,
            parents_senior_citizen = excluded.parents_senior_citizen,
            section_80e = excluded.section_80e,
            section_80g = excluded.section_80g,
            section_80tta_ttb = excluded.section_80tta_ttb,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            user_id,
            financial_year,
            vals["section_80c"],
            vals["section_80ccd_1b"],
            vals["section_80ccd_2"],
            vals["section_80d_self"],
            vals["section_80d_parents"],
            vals["parents_senior_citizen"],
            vals["section_80e"],
            vals["section_80g"],
            vals["section_80tta_ttb"],
        ),
    )
    conn.commit()
    return get_deductions(conn, user_id, financial_year)


# --- Tax Calculations & History ---

def save_tax_calculation(
    conn: sqlite3.Connection,
    user_id: int,
    financial_year: str,
    comparison: dict[str, Any],
    opportunities: list[dict[str, Any]],
    save_history: bool = True,
    label: str = "",
) -> dict[str, Any]:
    old_r = comparison["old_regime"]
    new_r = comparison["new_regime"]
    full_payload = {
        "comparison": comparison,
        "opportunities": opportunities,
    }
    serialized = json.dumps(full_payload)

    conn.execute(
        """
        INSERT INTO tax_calculations (
            user_id, financial_year, gross_income,
            old_taxable_income, old_deductions, old_tax_before_cess, old_cess, old_total_tax,
            new_taxable_income, new_deductions, new_tax_before_cess, new_cess, new_total_tax,
            recommended_regime, potential_savings, result_json, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id, financial_year) DO UPDATE SET
            gross_income = excluded.gross_income,
            old_taxable_income = excluded.old_taxable_income,
            old_deductions = excluded.old_deductions,
            old_tax_before_cess = excluded.old_tax_before_cess,
            old_cess = excluded.old_cess,
            old_total_tax = excluded.old_total_tax,
            new_taxable_income = excluded.new_taxable_income,
            new_deductions = excluded.new_deductions,
            new_tax_before_cess = excluded.new_tax_before_cess,
            new_cess = excluded.new_cess,
            new_total_tax = excluded.new_total_tax,
            recommended_regime = excluded.recommended_regime,
            potential_savings = excluded.potential_savings,
            result_json = excluded.result_json,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            user_id,
            financial_year,
            old_r["gross_total_income"],
            old_r["total_taxable_income"],
            old_r["total_deductions"],
            old_r["tax_before_cess"],
            old_r["cess"],
            old_r["total_tax"],
            new_r["total_taxable_income"],
            new_r["total_deductions"],
            new_r["tax_before_cess"],
            new_r["cess"],
            new_r["total_tax"],
            comparison["recommended_regime"],
            comparison["potential_savings"],
            serialized,
        ),
    )

    if save_history:
        history_label = label.strip() or f"{financial_year} Assessment"
        conn.execute(
            """
            INSERT INTO calculation_history (
                user_id, financial_year, label, gross_income,
                old_total_tax, new_total_tax, recommended_regime, potential_savings, snapshot_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                financial_year,
                history_label,
                old_r["gross_total_income"],
                old_r["total_tax"],
                new_r["total_tax"],
                comparison["recommended_regime"],
                comparison["potential_savings"],
                serialized,
            ),
        )

    conn.commit()
    return full_payload


def get_latest_tax_calculation(
    conn: sqlite3.Connection, user_id: int, financial_year: str
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM tax_calculations WHERE user_id = ? AND financial_year = ?",
        (user_id, financial_year),
    ).fetchone()
    if not row:
        return None
    data = dict(row)
    data["result"] = json.loads(data.pop("result_json"))
    return data


def list_calculation_history(conn: sqlite3.Connection, user_id: int, limit: int = 50) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT id, user_id, financial_year, label, gross_income,
               old_total_tax, new_total_tax, recommended_regime, potential_savings,
               snapshot_json, created_at
        FROM calculation_history
        WHERE user_id = ?
        ORDER BY datetime(created_at) DESC, id DESC
        LIMIT ?
        """,
        (user_id, limit),
    ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["snapshot"] = json.loads(item.pop("snapshot_json"))
        result.append(item)
    return result


def get_history_entry(conn: sqlite3.Connection, user_id: int, history_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM calculation_history WHERE id = ? AND user_id = ?",
        (history_id, user_id),
    ).fetchone()
    if not row:
        return None
    item = dict(row)
    item["snapshot"] = json.loads(item.pop("snapshot_json"))
    return item


def delete_history_entry(conn: sqlite3.Connection, user_id: int, history_id: int) -> bool:
    cur = conn.execute(
        "DELETE FROM calculation_history WHERE id = ? AND user_id = ?",
        (history_id, user_id),
    )
    conn.commit()
    return cur.rowcount > 0
