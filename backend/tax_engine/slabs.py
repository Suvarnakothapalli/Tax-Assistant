"""Income tax slab and special-rate capital gains calculations."""

from __future__ import annotations

from typing import Any


def select_slabs(profile: dict[str, Any], regime: str, regime_rules: dict[str, Any]) -> list[dict[str, Any]]:
    """Select applicable income tax slabs based on regime, age, and residential status."""
    if regime == "new":
        return regime_rules["slabs"]

    age = int(profile.get("age", 30) or 30)
    is_resident = profile.get("residential_status", "Resident") == "Resident"
    slabs_map = regime_rules["slabs_by_age_group"]

    # Higher age-based basic exemption limits apply only to Resident individuals
    if is_resident and age >= 80:
        return slabs_map["super_senior_80_plus"]
    if is_resident and age >= 60:
        return slabs_map["senior_60_to_80"]
    return slabs_map["below_60"]


def compute_slab_tax(taxable_normal_income: float, slabs: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute progressive slab tax and return per-slab breakdown."""
    income = max(0.0, taxable_normal_income)
    total_tax = 0.0
    breakdown: list[dict[str, Any]] = []

    for slab in slabs:
        low = float(slab["min"])
        high = float(slab["max"]) if slab["max"] is not None else None
        rate = float(slab["rate"])

        if income <= low:
            taxable_in_slab = 0.0
        elif high is None:
            taxable_in_slab = income - low
        else:
            taxable_in_slab = min(income, high) - low

        slab_tax = taxable_in_slab * rate
        total_tax += slab_tax
        breakdown.append(
            {
                "min": low,
                "max": high,
                "rate": rate,
                "taxable_amount": round(taxable_in_slab, 2),
                "tax": round(slab_tax, 2),
            }
        )

    return {
        "tax": round(total_tax, 2),
        "breakdown": breakdown,
    }


def compute_special_rate_capital_gains_tax(
    capital_gains: dict[str, float],
    cg_rules: dict[str, Any],
    unexhausted_basic_exemption: float,
    is_resident: bool,
) -> dict[str, Any]:
    """
    Compute tax on special-rate capital gains:
    - STCG u/s 111A (15% or 20% depending on FY)
    - LTCG u/s 112A (10% or 12.5% on gains exceeding exemption Rs 1L / 1.25L)
    - LTCG u/s 112 (20% or 12.5%)
    Resident individuals can adjust unexhausted basic exemption limit against special-rate CG.
    """
    stcg_111a = float(capital_gains.get("stcg_111a", 0.0))
    ltcg_112a = float(capital_gains.get("ltcg_112a", 0.0))
    ltcg_other = float(capital_gains.get("ltcg_other", 0.0))

    remaining_exemption = unexhausted_basic_exemption if is_resident else 0.0

    # Adjust unexhausted basic exemption against STCG 111A, then LTCG other, then LTCG 112A
    adj_stcg_111a = max(0.0, stcg_111a - remaining_exemption)
    remaining_exemption = max(0.0, remaining_exemption - stcg_111a)

    adj_ltcg_other = max(0.0, ltcg_other - remaining_exemption)
    remaining_exemption = max(0.0, remaining_exemption - ltcg_other)

    adj_ltcg_112a = max(0.0, ltcg_112a - remaining_exemption)

    ltcg_112a_exemption = float(cg_rules.get("ltcg_112a_exemption", 125000))
    taxable_ltcg_112a = max(0.0, adj_ltcg_112a - ltcg_112a_exemption)

    stcg_111a_tax = adj_stcg_111a * float(cg_rules["stcg_111a_rate"])
    ltcg_112a_tax = taxable_ltcg_112a * float(cg_rules["ltcg_112a_rate"])
    ltcg_other_tax = adj_ltcg_other * float(cg_rules["ltcg_other_112_rate"])

    total_cg_tax = stcg_111a_tax + ltcg_112a_tax + ltcg_other_tax

    return {
        "stcg_111a_tax": round(stcg_111a_tax, 2),
        "ltcg_112a_tax": round(ltcg_112a_tax, 2),
        "ltcg_other_tax": round(ltcg_other_tax, 2),
        "total_special_cg_tax": round(total_cg_tax, 2),
        "taxable_ltcg_112a": round(taxable_ltcg_112a, 2),
    }
