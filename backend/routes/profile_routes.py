"""Taxpayer profile REST endpoints."""

from __future__ import annotations

import re

from flask import Blueprint, g, jsonify, request

from database.db import get_db
from database.models import get_profile, upsert_profile
from services.auth_service import require_auth
from tax_config.rules_registry import list_financial_years

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")

PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
VALID_RESIDENCY = {"Resident", "Non-Resident (NRI)", "Resident but Not Ordinarily Resident (RNOR)"}
VALID_EMPLOYMENT = {"Salaried", "Self-Employed / Business", "Freelancer / Professional", "Pensioner"}


@profile_bp.get("")
@require_auth
def fetch_profile():
    db = get_db()
    profile = get_profile(db, g.current_user["id"])
    return jsonify({"profile": profile, "financial_years": list_financial_years()}), 200


@profile_bp.put("")
@require_auth
def update_profile():
    data = request.get_json(silent=True) or {}
    errors: list[str] = []

    full_name = str(data.get("full_name", "")).strip()
    if len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")

    email = str(data.get("email", "")).strip().lower()
    if "@" not in email:
        errors.append("Valid email address is required.")

    pan = str(data.get("pan", "")).strip().upper()
    if pan and not PAN_RE.match(pan):
        errors.append("PAN format must be 5 letters, 4 digits, 1 letter (e.g., ABCDE1234F).")

    try:
        age = int(data.get("age", 30))
        if age < 18 or age > 120:
            errors.append("Age must be between 18 and 120.")
    except (TypeError, ValueError):
        errors.append("Age must be a valid integer.")
        age = 30

    residential_status = str(data.get("residential_status", "Resident"))
    if residential_status not in VALID_RESIDENCY:
        errors.append("Invalid residential status selected.")

    employment_type = str(data.get("employment_type", "Salaried"))
    if employment_type not in VALID_EMPLOYMENT:
        errors.append("Invalid employment type selected.")

    financial_year = str(data.get("financial_year", "FY 2025-26"))
    known_fys = {fy["financial_year"] for fy in list_financial_years()}
    if financial_year not in known_fys:
        errors.append(f"Unsupported financial year '{financial_year}'.")

    if errors:
        return jsonify({"error": errors[0], "errors": errors}), 400

    updated = upsert_profile(
        get_db(),
        g.current_user["id"],
        {
            "full_name": full_name,
            "email": email,
            "pan": pan,
            "age": age,
            "financial_year": financial_year,
            "residential_status": residential_status,
            "employment_type": employment_type,
            "is_govt_employee": bool(data.get("is_govt_employee", False)),
            "preferred_regime": str(data.get("preferred_regime", "auto")),
        },
    )
    return jsonify({"profile": updated, "message": "Taxpayer profile updated."}), 200
