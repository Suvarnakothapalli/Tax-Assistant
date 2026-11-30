"""Income details, deductions, tax calculation, regime comparison, and history REST endpoints."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, request

from database.db import get_db
from database.models import (
    DEFAULT_DEDUCTIONS,
    DEFAULT_INCOME,
    delete_history_entry,
    get_deductions,
    get_income_details,
    get_latest_tax_calculation,
    get_profile,
    list_calculation_history,
    save_tax_calculation,
    upsert_deductions,
    upsert_income_details,
)
from services.auth_service import require_auth
from tax_config.rules_registry import UnconfiguredFinancialYearError, get_rules_for_fy, list_financial_years
from tax_engine.comparator import compare_regimes
from tax_engine.optimizer import generate_tax_opportunities

tax_bp = Blueprint("tax", __name__, url_prefix="/api/tax")


def _active_fy(profile: dict[str, Any] | None) -> str:
    req_fy = request.args.get("financial_year")
    if req_fy:
        return req_fy
    if profile and profile.get("financial_year"):
        return profile["financial_year"]
    return "FY 2025-26"


def _validate_non_negative_fields(payload: dict[str, Any], numeric_keys: list[str]) -> list[str]:
    errors = []
    for key in numeric_keys:
        if key in payload and payload[key] is not None and payload[key] != "":
            try:
                val = float(payload[key])
                if val < 0:
                    errors.append(f"Field '{key}' cannot be negative.")
            except (TypeError, ValueError):
                errors.append(f"Field '{key}' must be a valid number.")
    return errors


@tax_bp.get("/financial-years")
@require_auth
def financial_years():
    return jsonify({"financial_years": list_financial_years()}), 200


@tax_bp.get("/rules")
@require_auth
def get_fy_rules():
    profile = get_profile(get_db(), g.current_user["id"])
    fy = _active_fy(profile)
    try:
        rules = get_rules_for_fy(fy)
        return jsonify({"configured": True, "verified": True, "rules": rules}), 200
    except UnconfiguredFinancialYearError as exc:
        return jsonify(
            {
                "configured": False,
                "verified": False,
                "financial_year": exc.financial_year,
                "notice": exc.notice,
            }
        ), 200


@tax_bp.get("/income")
@require_auth
def fetch_income():
    db = get_db()
    profile = get_profile(db, g.current_user["id"])
    fy = _active_fy(profile)
    income = get_income_details(db, g.current_user["id"], fy)
    return jsonify({"income": income, "financial_year": fy}), 200


@tax_bp.put("/income")
@require_auth
def save_income():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id)
    data = request.get_json(silent=True) or {}
    fy = str(data.get("financial_year") or _active_fy(profile))

    numeric_keys = [k for k in DEFAULT_INCOME if k != "is_metro_city"]
    errors = _validate_non_negative_fields(data, numeric_keys)
    if float(data.get("basic_plus_da", 0) or 0) > float(data.get("gross_salary", 0) or 0):
        errors.append("Basic + DA cannot exceed Gross Salary.")
    if float(data.get("hra_received", 0) or 0) > float(data.get("gross_salary", 0) or 0):
        errors.append("HRA received cannot exceed Gross Salary.")
    if errors:
        return jsonify({"error": errors[0], "errors": errors}), 400

    saved = upsert_income_details(db, user_id, fy, data)
    return jsonify({"income": saved, "message": f"Income details saved for {fy}."}), 200


@tax_bp.get("/deductions")
@require_auth
def fetch_deductions():
    db = get_db()
    profile = get_profile(db, g.current_user["id"])
    fy = _active_fy(profile)
    deductions = get_deductions(db, g.current_user["id"], fy)
    return jsonify({"deductions": deductions, "financial_year": fy}), 200


@tax_bp.put("/deductions")
@require_auth
def save_deductions():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id)
    data = request.get_json(silent=True) or {}
    fy = str(data.get("financial_year") or _active_fy(profile))

    numeric_keys = [k for k in DEFAULT_DEDUCTIONS if k != "parents_senior_citizen"]
    errors = _validate_non_negative_fields(data, numeric_keys)
    if errors:
        return jsonify({"error": errors[0], "errors": errors}), 400

    saved = upsert_deductions(db, user_id, fy, data)
    return jsonify({"deductions": saved, "message": f"Deductions saved for {fy}."}), 200


@tax_bp.post("/calculate")
@require_auth
def calculate_tax():
    """
    Run deterministic tax calculation & Old vs New regime comparison.
    Accepts optional inline overrides (`income`, `deductions`, `profile`, `save_history`, `label`)
    or reads the user's persisted records for the selected financial year.
    """
    db = get_db()
    user_id = g.current_user["id"]
    data = request.get_json(silent=True) or {}

    profile = get_profile(db, user_id) or {}
    if isinstance(data.get("profile"), dict):
        profile = {**profile, **data["profile"]}

    fy = str(data.get("financial_year") or profile.get("financial_year") or "FY 2025-26")

    income = get_income_details(db, user_id, fy)
    if isinstance(data.get("income"), dict):
        numeric_keys = [k for k in DEFAULT_INCOME if k != "is_metro_city"]
        errs = _validate_non_negative_fields(data["income"], numeric_keys)
        if errs:
            return jsonify({"error": errs[0], "errors": errs}), 400
        income = {**income, **data["income"]}

    deductions = get_deductions(db, user_id, fy)
    if isinstance(data.get("deductions"), dict):
        numeric_keys = [k for k in DEFAULT_DEDUCTIONS if k != "parents_senior_citizen"]
        errs = _validate_non_negative_fields(data["deductions"], numeric_keys)
        if errs:
            return jsonify({"error": errs[0], "errors": errs}), 400
        deductions = {**deductions, **data["deductions"]}

    try:
        comparison = compare_regimes(profile, income, deductions, fy)
    except UnconfiguredFinancialYearError as exc:
        return jsonify(
            {
                "unconfigured_fy": True,
                "financial_year": exc.financial_year,
                "notice": exc.notice,
                "error": exc.notice,
            }
        ), 422

    opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
    save_to_db = bool(data.get("persist", True))
    save_history = bool(data.get("save_history", True))
    label = str(data.get("label", ""))

    if save_to_db:
        save_tax_calculation(
            db,
            user_id=user_id,
            financial_year=fy,
            comparison=comparison,
            opportunities=opportunities,
            save_history=save_history,
            label=label,
        )

    return jsonify({"comparison": comparison, "opportunities": opportunities}), 200


@tax_bp.get("/compare")
@require_auth
def compare_saved():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id) or {}
    fy = _active_fy(profile)
    income = get_income_details(db, user_id, fy)
    deductions = get_deductions(db, user_id, fy)

    try:
        comparison = compare_regimes(profile, income, deductions, fy)
    except UnconfiguredFinancialYearError as exc:
        return jsonify(
            {
                "unconfigured_fy": True,
                "financial_year": exc.financial_year,
                "notice": exc.notice,
                "error": exc.notice,
            }
        ), 422

    opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
    return jsonify({"comparison": comparison, "opportunities": opportunities}), 200


@tax_bp.get("/opportunities")
@require_auth
def fetch_opportunities():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id) or {}
    fy = _active_fy(profile)
    income = get_income_details(db, user_id, fy)
    deductions = get_deductions(db, user_id, fy)

    try:
        comparison = compare_regimes(profile, income, deductions, fy)
    except UnconfiguredFinancialYearError as exc:
        return jsonify(
            {
                "unconfigured_fy": True,
                "financial_year": exc.financial_year,
                "notice": exc.notice,
                "opportunities": [],
            }
        ), 422

    opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
    return jsonify({"financial_year": fy, "comparison": comparison, "opportunities": opportunities}), 200


@tax_bp.get("/dashboard")
@require_auth
def dashboard_summary():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id) or {}
    fy = _active_fy(profile)
    income = get_income_details(db, user_id, fy)
    deductions = get_deductions(db, user_id, fy)
    history = list_calculation_history(db, user_id, limit=6)

    rule_notice = None
    comparison = None
    opportunities: list[dict[str, Any]] = []

    try:
        comparison = compare_regimes(profile, income, deductions, fy)
        opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
        # Keep tax_calculations synced when rules are verified and user has income
        if comparison["old_regime"]["gross_total_income"] > 0:
            latest = get_latest_tax_calculation(db, user_id, fy)
            if not latest:
                save_tax_calculation(
                    db,
                    user_id,
                    fy,
                    comparison,
                    opportunities,
                    save_history=False,
                )
    except UnconfiguredFinancialYearError as exc:
        rule_notice = exc.notice

    return jsonify(
        {
            "profile": profile,
            "financial_year": fy,
            "financial_years": list_financial_years(),
            "income": income,
            "deductions": deductions,
            "comparison": comparison,
            "opportunities": opportunities,
            "recent_history": history,
            "rule_notice": rule_notice,
        }
    ), 200


@tax_bp.get("/history")
@require_auth
def fetch_history():
    history = list_calculation_history(get_db(), g.current_user["id"], limit=100)
    return jsonify({"history": history}), 200


@tax_bp.delete("/history/<int:history_id>")
@require_auth
def remove_history(history_id: int):
    deleted = delete_history_entry(get_db(), g.current_user["id"], history_id)
    if not deleted:
        return jsonify({"error": "History entry not found."}), 404
    return jsonify({"message": "Calculation history entry deleted."}), 200
