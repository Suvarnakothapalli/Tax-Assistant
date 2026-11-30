"""Deterministic tax-saving opportunity detection using actual user inputs and FY rules."""

from __future__ import annotations

from typing import Any

from tax_engine.comparator import compare_regimes


def _simulate_delta_savings(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    financial_year: str,
    target_regime: str,
    income_patch: dict[str, Any] | None = None,
    deductions_patch: dict[str, Any] | None = None,
) -> float:
    """Re-run the deterministic comparator to compute exact rupee tax savings."""
    base = compare_regimes(profile, income, deductions_input, financial_year)
    base_tax = base[f"{target_regime}_regime"]["total_tax"]

    new_income = dict(income)
    if income_patch:
        new_income.update(income_patch)

    new_deductions = dict(deductions_input)
    if deductions_patch:
        new_deductions.update(deductions_patch)

    simulated = compare_regimes(profile, new_income, new_deductions, financial_year)
    new_tax = simulated[f"{target_regime}_regime"]["total_tax"]
    return round(max(0.0, base_tax - new_tax), 2)


def generate_tax_opportunities(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    comparison_result: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Identify legitimate tax-saving opportunities based on user-entered data and FY rules.
    Only report estimated savings when deterministically calculable via rule simulation.
    """
    fy = comparison_result["financial_year"]
    old_res = comparison_result["old_regime"]
    new_res = comparison_result["new_regime"]
    recommended = comparison_result["recommended_regime"]
    gross_income = old_res["gross_total_income"]

    if gross_income <= 0:
        return []

    opportunities: list[dict[str, Any]] = []

    age = int(profile.get("age", 30) or 30)
    is_resident = profile.get("residential_status", "Resident") == "Resident"
    is_senior = is_resident and age >= 60
    parents_senior = bool(deductions_input.get("parents_senior_citizen", False))
    gross_salary = float(income.get("gross_salary", 0) or 0)
    basic_plus_da = float(income.get("basic_plus_da", 0) or 0)
    savings_interest = float(income.get("savings_interest", 0) or 0)
    fd_interest = float(income.get("fd_interest", 0) or 0)

    # 1. Regime Switch Opportunity (if not yet optimal or clear gap)
    if comparison_result["potential_savings"] > 0:
        other_regime = "Old Tax Regime" if recommended == "new" else "New Tax Regime"
        opportunities.append(
            {
                "id": "regime-selection",
                "title": f"Opt for the {comparison_result['recommended_label']}",
                "section": "Section 115BAC",
                "applicable_regime": "Comparison",
                "priority": "High",
                "estimated_savings": comparison_result["potential_savings"],
                "savings_calculable": True,
                "reason": (
                    f"Based on your current income of ₹{gross_income:,.0f} and entered deductions, "
                    f"choosing the {comparison_result['recommended_label']} over the {other_regime} "
                    f"lowers your total tax liability by ₹{comparison_result['potential_savings']:,.0f}."
                ),
            }
        )

    # 2. Employer NPS u/s 80CCD(2) — Works in BOTH Old & New Regimes!
    if gross_salary > 0:
        current_80ccd2 = float(deductions_input.get("section_80ccd_2", 0) or 0)
        if basic_plus_da > 0:
            is_govt = bool(profile.get("is_govt_employee", False))
            # Check rule cap for recommended regime
            item = next(
                (i for i in comparison_result[f"{recommended}_regime"]["chapter_via_breakdown"] if i["section"] == "80CCD(2)"),
                None,
            )
            max_cap = float(item["cap"]) if item and item["cap"] is not None else 0.0
            if current_80ccd2 < max_cap:
                savings = _simulate_delta_savings(
                    profile,
                    income,
                    deductions_input,
                    fy,
                    recommended,
                    deductions_patch={"section_80ccd_2": max_cap},
                )
                gap = max_cap - current_80ccd2
                if savings > 0:
                    opportunities.append(
                        {
                            "id": "nps-80ccd2",
                            "title": "Utilize Employer NPS Contribution (u/s 80CCD(2))",
                            "section": "80CCD(2)",
                            "applicable_regime": "Both Regimes",
                            "priority": "High",
                            "estimated_savings": savings,
                            "savings_calculable": True,
                            "reason": (
                                f"Unlike most deductions, Section 80CCD(2) is available in BOTH Old and New regimes. "
                                f"You can allocate up to ₹{gap:,.0f} more via employer NPS restructuring "
                                f"(limit ₹{max_cap:,.0f} for {'Govt' if is_govt else 'eligible'} employees) "
                                f"to save ₹{savings:,.0f} under your recommended regime."
                            ),
                        }
                    )
        else:
            opportunities.append(
                {
                    "id": "nps-80ccd2-info",
                    "title": "Evaluate Employer NPS Contribution (u/s 80CCD(2))",
                    "section": "80CCD(2)",
                    "applicable_regime": "Both Regimes",
                    "priority": "Medium",
                    "estimated_savings": None,
                    "savings_calculable": False,
                    "reason": (
                        "Section 80CCD(2) allows employer NPS deductions even under the New Tax Regime. "
                        "Enter your Basic + DA amount in Income Details so the exact cap and tax savings can be calculated."
                    ),
                }
            )

    # 3. Old Regime Section 80C headroom
    curr_80c = float(deductions_input.get("section_80c", 0) or 0)
    if curr_80c < 150000 and old_res["slab_tax"] > 0:
        savings_old_80c = _simulate_delta_savings(
            profile, income, deductions_input, fy, "old", deductions_patch={"section_80c": 150000}
        )
        if savings_old_80c > 0:
            opportunities.append(
                {
                    "id": "sec-80c",
                    "title": "Maximize Section 80C Investments (EPF / PPF / ELSS)",
                    "section": "80C",
                    "applicable_regime": "Old Regime Only",
                    "priority": "High" if recommended == "old" else "Medium",
                    "estimated_savings": savings_old_80c,
                    "savings_calculable": True,
                    "reason": (
                        f"You have ₹{150000 - curr_80c:,.0f} of unused Section 80C headroom under the Old Regime. "
                        f"Contributing the full ₹1,50,000 reduces Old Regime tax by ₹{savings_old_80c:,.0f}."
                    ),
                }
            )

    # 4. Old Regime Section 80CCD(1B) NPS headroom
    curr_80ccd1b = float(deductions_input.get("section_80ccd_1b", 0) or 0)
    if curr_80ccd1b < 50000 and old_res["slab_tax"] > 0:
        savings_old_nps = _simulate_delta_savings(
            profile, income, deductions_input, fy, "old", deductions_patch={"section_80ccd_1b": 50000}
        )
        if savings_old_nps > 0:
            opportunities.append(
                {
                    "id": "sec-80ccd1b",
                    "title": "Claim Additional NPS Deduction u/s 80CCD(1B)",
                    "section": "80CCD(1B)",
                    "applicable_regime": "Old Regime Only",
                    "priority": "Medium",
                    "estimated_savings": savings_old_nps,
                    "savings_calculable": True,
                    "reason": (
                        f"Voluntary NPS contributions up to ₹50,000 qualify exclusively u/s 80CCD(1B) above the ₹1.5L 80C limit "
                        f"in the Old Regime, offering ₹{savings_old_nps:,.0f} in Old Regime tax savings."
                    ),
                }
            )

    # 5. Section 80D Health Insurance
    cap_self = 50000.0 if is_senior else 25000.0
    cap_parents = 50000.0 if parents_senior else 25000.0
    curr_self_d = float(deductions_input.get("section_80d_self", 0) or 0)
    curr_parents_d = float(deductions_input.get("section_80d_parents", 0) or 0)
    if (curr_self_d < cap_self or curr_parents_d < cap_parents) and old_res["slab_tax"] > 0:
        savings_80d = _simulate_delta_savings(
            profile,
            income,
            deductions_input,
            fy,
            "old",
            deductions_patch={"section_80d_self": cap_self, "section_80d_parents": cap_parents},
        )
        if savings_80d > 0:
            opportunities.append(
                {
                    "id": "sec-80d",
                    "title": "Health Insurance & Preventive Check-up u/s 80D",
                    "section": "80D",
                    "applicable_regime": "Old Regime Only",
                    "priority": "Medium",
                    "estimated_savings": savings_80d,
                    "savings_calculable": True,
                    "reason": (
                        f"Up to ₹{cap_self:,.0f} for self/family and ₹{cap_parents:,.0f} for parents is deductible "
                        f"under the Old Regime (including ₹5,000 preventive health check-up within limits), saving up to ₹{savings_80d:,.0f} in Old Regime tax."
                    ),
                }
            )

    # 6. Section 80TTA / 80TTB unclaimed interest deduction
    curr_tta = float(deductions_input.get("section_80tta_ttb", 0) or 0)
    eligible_int = (savings_interest + fd_interest) if is_senior else savings_interest
    cap_int = 50000.0 if is_senior else 10000.0
    target_int = min(eligible_int, cap_int)
    sec_label = "80TTB" if is_senior else "80TTA"
    if target_int > curr_tta and old_res["slab_tax"] > 0:
        savings_int = _simulate_delta_savings(
            profile,
            income,
            deductions_input,
            fy,
            "old",
            deductions_patch={"section_80tta_ttb": target_int},
        )
        if savings_int > 0:
            opportunities.append(
                {
                    "id": "sec-80tta-ttb",
                    "title": f"Claim Interest Deduction u/s {sec_label}",
                    "section": sec_label,
                    "applicable_regime": "Old Regime Only",
                    "priority": "Medium",
                    "estimated_savings": savings_int,
                    "savings_calculable": True,
                    "reason": (
                        f"You reported ₹{eligible_int:,.0f} in eligible bank interest. Claiming the full "
                        f"₹{target_int:,.0f} deduction u/s {sec_label} reduces Old Regime tax by ₹{savings_int:,.0f}."
                    ),
                }
            )

    # 7. HRA vs Rent check
    hra_received = float(income.get("hra_received", 0) or 0)
    rent_paid = float(income.get("rent_paid", 0) or 0)
    if hra_received > 0 and rent_paid == 0:
        opportunities.append(
            {
                "id": "hra-check",
                "title": "Verify HRA Exemption Eligibility (u/s 10(13A))",
                "section": "10(13A)",
                "applicable_regime": "Old Regime Only",
                "priority": "Low",
                "estimated_savings": None,
                "savings_calculable": False,
                "reason": (
                    f"You receive HRA of ₹{hra_received:,.0f} but entered ₹0 rent paid. "
                    "If you live in rented accommodation, entering actual rent paid and Basic+DA unlocks HRA exemption under the Old Regime."
                ),
            }
        )

    # 8. LTCG 112A Tax-Loss / Gain Harvesting note (non-numeric if not directly calculable)
    ltcg_112a = float(income.get("ltcg_112a", 0) or 0)
    if ltcg_112a > 125000:
        opportunities.append(
            {
                "id": "ltcg-harvesting",
                "title": "Plan Equity LTCG Realization Across Financial Years",
                "section": "112A",
                "applicable_regime": "Both Regimes",
                "priority": "Low",
                "estimated_savings": None,
                "savings_calculable": False,
                "reason": (
                    f"Your equity LTCG u/s 112A (₹{ltcg_112a:,.0f}) exceeds the annual tax-free exemption limit. "
                    "Spreading future equity redemptions across financial years helps utilize each year's ₹1,25,000 exemption."
                ),
            }
        )

    return opportunities
