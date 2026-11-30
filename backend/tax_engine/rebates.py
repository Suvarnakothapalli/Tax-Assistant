"""Section 87A rebate and marginal relief calculation."""

from __future__ import annotations

from typing import Any


def calculate_rebate_87a(
    normal_taxable_income: float,
    total_taxable_income: float,
    slab_tax: float,
    special_cg_tax: float,
    ltcg_112a_tax: float,
    is_resident: bool,
    rebate_rules: dict[str, Any],
) -> dict[str, Any]:
    """
    Compute Section 87A rebate and New Regime marginal relief.

    Under Indian Income Tax:
    - 87A rebate applies only to Resident Individuals.
    - Under New Regime, rebate applies to normal slab-rate income up to income_limit
      (Rs 7L for FY 2023-24/2024-25; Rs 12L for FY 2025-26), with marginal relief if
      slab tax exceeds (normal_taxable_income - income_limit).
    - Note: LTCG u/s 112A is statutorily excluded from 87A rebate, and under New Regime
      special-rate capital gains (111A/112A/112) do not receive 87A rebate.
    """
    if rebate_rules.get("resident_only", True) and not is_resident:
        return {"rebate": 0.0, "marginal_relief": 0.0}

    income_limit = float(rebate_rules["income_limit"])
    max_rebate = float(rebate_rules["max_rebate"])
    supports_marginal_relief = bool(rebate_rules.get("marginal_relief", False))
    excludes_special_cg = bool(rebate_rules.get("excludes_special_rate_cg", False))

    if excludes_special_cg:
        # New Regime: 87A evaluated against normal slab-rate income & slab tax
        if normal_taxable_income <= income_limit:
            rebate = min(slab_tax, max_rebate)
            return {"rebate": round(rebate, 2), "marginal_relief": 0.0}

        if supports_marginal_relief:
            excess_income = normal_taxable_income - income_limit
            if slab_tax > excess_income:
                relief = slab_tax - excess_income
                return {"rebate": 0.0, "marginal_relief": round(relief, 2)}

        return {"rebate": 0.0, "marginal_relief": 0.0}

    # Old Regime: total taxable income <= Rs 5,00,000; LTCG 112A tax excluded from 87A
    if total_taxable_income <= income_limit:
        eligible_tax = max(0.0, slab_tax + special_cg_tax - ltcg_112a_tax)
        rebate = min(eligible_tax, max_rebate)
        return {"rebate": round(rebate, 2), "marginal_relief": 0.0}

    return {"rebate": 0.0, "marginal_relief": 0.0}
