"""AI Tax Advisor REST endpoints with provider status and structured error handling."""

from __future__ import annotations

from flask import Blueprint, g, jsonify, request

from database.db import get_db
from database.models import get_deductions, get_income_details, get_profile
from services.ai.errors import AIAdvisorError
from services.ai_advisor_service import get_ai_connection_status, get_tax_recommendations
from services.auth_service import require_auth
from tax_config.rules_registry import UnconfiguredFinancialYearError
from tax_engine.comparator import compare_regimes
from tax_engine.optimizer import generate_tax_opportunities

advisor_bp = Blueprint("advisor", __name__, url_prefix="/api/advisor")


@advisor_bp.get("/status")
@require_auth
def advisor_status():
    """Return sanitized AI provider connection status (never includes API keys)."""
    return jsonify(get_ai_connection_status()), 200


@advisor_bp.post("/ask")
@require_auth
def ask_advisor():
    db = get_db()
    user_id = g.current_user["id"]
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()

    profile = get_profile(db, user_id) or {}
    fy = str(data.get("financial_year") or profile.get("financial_year") or "FY 2025-26")
    income = get_income_details(db, user_id, fy)
    deductions = get_deductions(db, user_id, fy)

    comparison = None
    opportunities = []
    try:
        comparison = compare_regimes(profile, income, deductions, fy)
        opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
    except UnconfiguredFinancialYearError:
        comparison = None
        opportunities = []

    try:
        result = get_tax_recommendations(
            profile=profile,
            income=income,
            deductions=deductions,
            comparison=comparison,
            opportunities=opportunities,
            question=question,
        )
        return jsonify(result), 200
    except AIAdvisorError as exc:
        return (
            jsonify(
                {
                    "error": exc.message,
                    "error_code": exc.error_code,
                    "ai_status": get_ai_connection_status(),
                }
            ),
            exc.http_status,
        )
