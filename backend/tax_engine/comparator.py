"""Old vs New Tax Regime deterministic calculation & comparison engine."""

from __future__ import annotations

from typing import Any

from tax_config.rules_registry import get_rules_for_fy
from tax_engine.cess import calculate_cess
from tax_engine.deductions import calculate_chapter_via_deductions
from tax_engine.income_aggregator import aggregate_income
from tax_engine.rebates import calculate_rebate_87a
from tax_engine.slabs import (
    compute_slab_tax,
    compute_special_rate_capital_gains_tax,
    select_slabs,
)
from tax_engine.surcharge import calculate_surcharge


def calculate_for_regime(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    regime: str,
    fy_rules: dict[str, Any],
) -> dict[str, Any]:
    """Run full deterministic tax computation for a single regime ('old' or 'new')."""
    regime_rules = fy_rules["regimes"][regime]
    cg_rules = fy_rules["capital_gains"]
    is_resident = profile.get("residential_status", "Resident") == "Resident"

    aggregated = aggregate_income(income, deductions_input, regime, regime_rules)
    normal_gross_income = aggregated["normal_gross_income"]

    chapter_via = calculate_chapter_via_deductions(
        profile=profile,
        income=income,
        deductions_input=deductions_input,
        regime=regime,
        regime_rules=regime_rules,
        normal_gross_income=normal_gross_income,
    )

    total_chapter_via = chapter_via["total_chapter_via_allowed"]
    normal_taxable_income = max(0.0, normal_gross_income - total_chapter_via)

    special_cg_total = (
        aggregated["capital_gains"]["stcg_111a"]
        + aggregated["capital_gains"]["ltcg_112a"]
        + aggregated["capital_gains"]["ltcg_other"]
    )
    total_taxable_income = round(normal_taxable_income + special_cg_total, 2)

    slabs = select_slabs(profile, regime, regime_rules)
    slab_result = compute_slab_tax(normal_taxable_income, slabs)
    slab_tax = slab_result["tax"]

    # Determine unexhausted basic exemption limit (first 0% slab's max minus normal_taxable_income)
    basic_exemption = float(slabs[0]["max"]) if slabs and slabs[0]["rate"] == 0 else 0.0
    unexhausted_exemption = max(0.0, basic_exemption - normal_taxable_income)

    cg_result = compute_special_rate_capital_gains_tax(
        capital_gains=aggregated["capital_gains"],
        cg_rules=cg_rules,
        unexhausted_basic_exemption=unexhausted_exemption,
        is_resident=is_resident,
    )
    special_cg_tax = cg_result["total_special_cg_tax"]

    rebate_result = calculate_rebate_87a(
        normal_taxable_income=normal_taxable_income,
        total_taxable_income=total_taxable_income,
        slab_tax=slab_tax,
        special_cg_tax=special_cg_tax,
        ltcg_112a_tax=cg_result["ltcg_112a_tax"],
        is_resident=is_resident,
        rebate_rules=regime_rules["rebate_87a"],
    )

    rebate_amount = rebate_result["rebate"]
    marginal_relief_87a = rebate_result["marginal_relief"]
    total_87a_reduction = rebate_amount + marginal_relief_87a

    # Deduct 87A from slab tax first, remainder (if Old Regime) from non-112A CG tax
    normal_tax_after_rebate = max(0.0, slab_tax - total_87a_reduction)
    remaining_rebate = max(0.0, total_87a_reduction - slab_tax)
    special_cg_tax_after_rebate = max(0.0, special_cg_tax - remaining_rebate)

    tax_after_rebate = round(normal_tax_after_rebate + special_cg_tax_after_rebate, 2)

    surcharge_result = calculate_surcharge(
        total_taxable_income=total_taxable_income,
        normal_tax_after_rebate=normal_tax_after_rebate,
        special_cg_tax_after_rebate=special_cg_tax_after_rebate,
        surcharge_slabs=regime_rules["surcharge_slabs"],
        cg_surcharge_cap_rate=float(cg_rules.get("cg_surcharge_cap_rate", 0.15)),
    )
    surcharge_amount = surcharge_result["surcharge"]

    tax_before_cess = round(tax_after_rebate + surcharge_amount, 2)
    cess_amount = calculate_cess(tax_before_cess, float(regime_rules.get("cess_rate", 0.04)))
    total_tax = round(tax_before_cess + cess_amount, 2)

    # Total deductions & exemptions shown to taxpayer (Salary std/HRA/LTA/PT + HP interest + Chapter VI-A)
    salary_ex = aggregated["salary_exemptions"]
    hp_interest_ded = aggregated["house_property"]["self_occupied_interest_allowed"]
    total_deductions_and_exemptions = round(
        salary_ex["hra_exemption"]
        + salary_ex["lta_other_exemptions"]
        + salary_ex["standard_deduction"]
        + salary_ex["professional_tax"]
        + hp_interest_ded
        + total_chapter_via,
        2,
    )

    gross_income = aggregated["gross_total_income"]
    effective_tax_rate = round((total_tax / gross_income) * 100, 2) if gross_income > 0 else 0.0

    return {
        "regime": regime,
        "regime_label": regime_rules["label"],
        "gross_total_income": gross_income,
        "income_breakdown": aggregated,
        "total_deductions": total_deductions_and_exemptions,
        "chapter_via_breakdown": chapter_via["items"],
        "total_chapter_via": total_chapter_via,
        "normal_taxable_income": round(normal_taxable_income, 2),
        "total_taxable_income": total_taxable_income,
        "slab_tax": round(slab_tax, 2),
        "slab_breakdown": slab_result["breakdown"],
        "special_cg_tax": round(special_cg_tax, 2),
        "capital_gains_tax_breakdown": cg_result,
        "rebate_87a": round(rebate_amount, 2),
        "marginal_relief_87a": round(marginal_relief_87a, 2),
        "tax_after_rebate": tax_after_rebate,
        "surcharge": round(surcharge_amount, 2),
        "surcharge_rate": surcharge_result["surcharge_rate"],
        "surcharge_marginal_relief": surcharge_result["marginal_relief"],
        "tax_before_cess": tax_before_cess,
        "cess": cess_amount,
        "total_tax": total_tax,
        "effective_tax_rate": effective_tax_rate,
    }


def compare_regimes(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    financial_year: str | None = None,
) -> dict[str, Any]:
    """Compare Old and New Tax Regimes for the selected financial year."""
    fy = financial_year or profile.get("financial_year", "FY 2025-26")
    fy_rules = get_rules_for_fy(fy)

    old_result = calculate_for_regime(profile, income, deductions_input, "old", fy_rules)
    new_result = calculate_for_regime(profile, income, deductions_input, "new", fy_rules)

    old_tax = old_result["total_tax"]
    new_tax = new_result["total_tax"]

    if new_tax < old_tax:
        recommended_regime = "new"
        recommended_label = "New Tax Regime"
        savings = round(old_tax - new_tax, 2)
    elif old_tax < new_tax:
        recommended_regime = "old"
        recommended_label = "Old Tax Regime"
        savings = round(new_tax - old_tax, 2)
    else:
        recommended_regime = "new"
        recommended_label = "New Tax Regime (Equal Tax Liability)"
        savings = 0.0

    return {
        "financial_year": fy_rules["financial_year"],
        "assessment_year": fy_rules["assessment_year"],
        "rules_notes": fy_rules.get("notes", ""),
        "verified": fy_rules.get("verified", True),
        "old_regime": old_result,
        "new_regime": new_result,
        "recommended_regime": recommended_regime,
        "recommended_label": recommended_label,
        "potential_savings": savings,
    }
