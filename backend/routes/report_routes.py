"""PDF report generation and download endpoint."""

from __future__ import annotations

from flask import Blueprint, Response, g, jsonify, request

from database.db import get_db
from database.models import get_deductions, get_history_entry, get_income_details, get_profile
from services.auth_service import require_auth
from services.pdf_report_service import generate_tax_report_pdf
from tax_config.rules_registry import UnconfiguredFinancialYearError
from tax_engine.comparator import compare_regimes
from tax_engine.optimizer import generate_tax_opportunities

report_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@report_bp.get("/summary-data")
@require_auth
def report_summary_data():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id) or {}
    fy = request.args.get("financial_year") or profile.get("financial_year") or "FY 2025-26"
    income = get_income_details(db, user_id, fy)
    deductions = get_deductions(db, user_id, fy)

    try:
        comparison = compare_regimes(profile, income, deductions, fy)
    except UnconfiguredFinancialYearError as exc:
        return jsonify({"unconfigured_fy": True, "financial_year": fy, "notice": exc.notice}), 422

    opportunities = generate_tax_opportunities(profile, income, deductions, comparison)
    return jsonify(
        {
            "profile": profile,
            "income": income,
            "deductions": deductions,
            "comparison": comparison,
            "opportunities": opportunities,
        }
    ), 200


@report_bp.get("/pdf")
@require_auth
def download_pdf():
    db = get_db()
    user_id = g.current_user["id"]
    profile = get_profile(db, user_id) or {}
    history_id = request.args.get("history_id", type=int)

    if history_id:
        entry = get_history_entry(db, user_id, history_id)
        if not entry:
            return jsonify({"error": "History snapshot not found."}), 404
        snapshot = entry["snapshot"]
        comparison = snapshot["comparison"]
        opportunities = snapshot.get("opportunities", [])
        income = get_income_details(db, user_id, entry["financial_year"])
        fy = entry["financial_year"]
    else:
        fy = request.args.get("financial_year") or profile.get("financial_year") or "FY 2025-26"
        income = get_income_details(db, user_id, fy)
        deductions = get_deductions(db, user_id, fy)
        try:
            comparison = compare_regimes(profile, income, deductions, fy)
        except UnconfiguredFinancialYearError as exc:
            return jsonify({"unconfigured_fy": True, "financial_year": fy, "notice": exc.notice}), 422
        opportunities = generate_tax_opportunities(profile, income, deductions, comparison)

    pdf_bytes = generate_tax_report_pdf(profile, income, comparison, opportunities)
    safe_fy = fy.replace(" ", "_")
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="Tax_Report_{safe_fy}.pdf"',
            "Cache-Control": "no-store",
        },
    )
