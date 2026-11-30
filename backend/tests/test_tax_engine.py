"""Unit tests for the deterministic Indian Income Tax calculation engine."""

import pytest

from tax_config.rules_registry import UnconfiguredFinancialYearError, list_financial_years
from tax_engine.comparator import compare_regimes
from tax_engine.income_aggregator import calculate_hra_exemption
from tax_engine.optimizer import generate_tax_opportunities


def test_hra_exemption_metro_calculation():
    income = {
        "gross_salary": 1200000,
        "basic_plus_da": 600000,
        "hra_received": 240000,
        "rent_paid": 240000,
        "is_metro_city": True,
    }
    # min(240000, 50% of 600000 = 300000, 240000 - 10% of 600000 = 180000) = 180000
    assert calculate_hra_exemption(income) == 180000.0


def test_fy_2025_26_new_regime_87a_rebate_up_to_12_lakhs():
    profile = {"age": 30, "residential_status": "Resident", "financial_year": "FY 2025-26"}
    # Gross salary 12,75,000 -> after 75,000 standard deduction = 12,00,000 taxable -> 0 tax due to 87A rebate
    income = {"gross_salary": 1275000, "basic_plus_da": 600000}
    deductions = {}

    res = compare_regimes(profile, income, deductions, "FY 2025-26")
    new_r = res["new_regime"]

    assert new_r["total_taxable_income"] == 1200000.0
    assert new_r["slab_tax"] == 60000.0
    assert new_r["rebate_87a"] == 60000.0
    assert new_r["total_tax"] == 0.0
    assert res["recommended_regime"] == "new"


def test_fy_2025_26_new_regime_marginal_relief_above_12_lakhs():
    profile = {"age": 30, "residential_status": "Resident", "financial_year": "FY 2025-26"}
    # Gross salary 12,85,000 -> taxable 12,10,000 -> normal excess over 12L = 10,000; slab tax = 61,500
    # Marginal relief should cap tax before cess at 10,000 (+ 4% cess = 10,400)
    income = {"gross_salary": 1285000}
    res = compare_regimes(profile, income, {}, "FY 2025-26")
    new_r = res["new_regime"]

    assert new_r["total_taxable_income"] == 1210000.0
    assert new_r["tax_before_cess"] == 10000.0
    assert new_r["cess"] == 400.0
    assert new_r["total_tax"] == 10400.0


def test_deductions_distinct_between_old_and_new_regimes():
    profile = {"age": 35, "residential_status": "Resident", "financial_year": "FY 2024-25"}
    income = {
        "gross_salary": 1800000,
        "basic_plus_da": 800000,
        "hra_received": 320000,
        "rent_paid": 360000,
        "is_metro_city": True,
        "home_loan_interest_self_occupied": 200000,
        "savings_interest": 15000,
    }
    deductions = {
        "section_80c": 150000,
        "section_80ccd_1b": 50000,
        "section_80ccd_2": 80000,
        "section_80d_self": 25000,
        "section_80d_parents": 30000,
        "parents_senior_citizen": True,
        "section_80tta_ttb": 10000,
    }

    res = compare_regimes(profile, income, deductions, "FY 2024-25")
    old_r = res["old_regime"]
    new_r = res["new_regime"]

    # New regime allows only 75,000 std ded + 80,000 (80CCD(2) within 14% of 8L = 1,12,000) = 1,55,000
    assert new_r["total_deductions"] == 155000.0
    # Old regime allows HRA (280k) + std ded (50k) + HP 24(b) (200k) + 80C (150k) + 80CCD1B (50k) + 80CCD2 (80k) + 80D (55k) + 80TTA (10k)
    assert old_r["total_deductions"] > 800000.0
    assert res["recommended_regime"] == "old"


def test_unconfigured_financial_year_raises_notice():
    profile = {"age": 30, "residential_status": "Resident", "financial_year": "FY 2026-27"}
    with pytest.raises(UnconfiguredFinancialYearError) as exc_info:
        compare_regimes(profile, {"gross_salary": 1000000}, {}, "FY 2026-27")
    assert "not yet been verified" in exc_info.value.notice or "not configured" in exc_info.value.notice


def test_financial_year_list_includes_verified_and_unverified():
    fys = list_financial_years()
    fy_map = {item["financial_year"]: item for item in fys}
    assert fy_map["FY 2023-24"]["verified"] is True
    assert fy_map["FY 2024-25"]["verified"] is True
    assert fy_map["FY 2025-26"]["verified"] is True
    assert fy_map["FY 2026-27"]["verified"] is False


def test_senior_citizen_old_regime_slabs_and_80ttb():
    profile = {"age": 65, "residential_status": "Resident", "financial_year": "FY 2025-26"}
    income = {"gross_salary": 0, "fd_interest": 400000, "savings_interest": 30000}
    deductions = {"section_80tta_ttb": 50000}

    res = compare_regimes(profile, income, deductions, "FY 2025-26")
    old_r = res["old_regime"]
    # Gross = 4,30,000, 80TTB = 50,000 -> taxable = 3,80,000 -> senior slab 3L-5L @5% = 4,000 -> 87A rebate = 4,000 -> 0 tax
    assert old_r["total_taxable_income"] == 380000.0
    assert old_r["slab_tax"] == 4000.0
    assert old_r["total_tax"] == 0.0


def test_optimizer_calculates_real_savings():
    profile = {"age": 30, "residential_status": "Resident", "financial_year": "FY 2025-26"}
    income = {"gross_salary": 1800000, "basic_plus_da": 900000}
    deductions = {"section_80ccd_2": 0}
    comp = compare_regimes(profile, income, deductions, "FY 2025-26")
    opps = generate_tax_opportunities(profile, income, deductions, comp)
    nps_opp = next((o for o in opps if o["id"] == "nps-80ccd2"), None)
    assert nps_opp is not None
    assert nps_opp["savings_calculable"] is True
    assert nps_opp["estimated_savings"] > 0
