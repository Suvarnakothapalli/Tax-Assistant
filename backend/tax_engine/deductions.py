"""Chapter VI-A deduction calculations for Old and New Tax Regimes."""

from __future__ import annotations

from typing import Any


def _num(data: dict[str, Any], key: str) -> float:
    val = data.get(key, 0) or 0
    return max(0.0, float(val))


def calculate_chapter_via_deductions(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    regime: str,
    regime_rules: dict[str, Any],
    normal_gross_income: float,
) -> dict[str, Any]:
    """
    Compute regime-eligible Chapter VI-A deductions with statutory caps.
    Note: Chapter VI-A deductions cannot exceed normal_gross_income (cannot be claimed against special-rate CG).
    """
    age = int(profile.get("age", 30) or 30)
    is_resident = profile.get("residential_status", "Resident") == "Resident"
    is_senior = is_resident and age >= 60
    parents_senior = bool(deductions_input.get("parents_senior_citizen", False))
    is_govt_employee = bool(profile.get("is_govt_employee", False))

    basic_plus_da = _num(income, "basic_plus_da")
    gross_salary = _num(income, "gross_salary")
    savings_interest = _num(income, "savings_interest")
    fd_interest = _num(income, "fd_interest")

    # Employer NPS u/s 80CCD(2) is allowed in BOTH Old and New regimes (for salaried individuals)
    nps_employer_claimed = _num(deductions_input, "section_80ccd_2")
    pct_key = "employer_nps_80ccd2_govt_pct" if is_govt_employee else "employer_nps_80ccd2_pct"
    nps_pct = float(regime_rules.get(pct_key, 0.10))
    # Cap is % of Basic+DA (if Basic+DA not separately entered, fall back to 0 to stay conservative/accurate)
    nps_employer_cap = round(nps_pct * basic_plus_da, 2) if (gross_salary > 0 and basic_plus_da > 0) else 0.0
    nps_employer_allowed = min(nps_employer_claimed, nps_employer_cap)

    items: list[dict[str, Any]] = []

    if regime == "new":
        # Under Section 115BAC (New Regime), only 80CCD(2) is eligible among common Chapter VI-A sections
        items.append(
            {
                "section": "80CCD(2)",
                "label": "Employer NPS Contribution",
                "claimed": round(nps_employer_claimed, 2),
                "cap": nps_employer_cap,
                "allowed": round(nps_employer_allowed, 2),
                "eligibility": "Both Regimes",
                "note": f"Up to {int(nps_pct * 100)}% of Basic + DA" if basic_plus_da > 0 else "Enter Basic + DA on Income page to compute cap",
            }
        )

        # Explicitly record Old-Regime-only items as disallowed (0 allowed) for full transparency
        old_only_entries = [
            ("80C", "PPF / ELSS / LIC / EPF / Principal", _num(deductions_input, "section_80c"), 150000.0),
            ("80CCD(1B)", "Additional NPS (Self)", _num(deductions_input, "section_80ccd_1b"), 50000.0),
            ("80D", "Health Insurance (Self + Parents)", _num(deductions_input, "section_80d_self") + _num(deductions_input, "section_80d_parents"), None),
            ("80E", "Education Loan Interest", _num(deductions_input, "section_80e"), None),
            ("80G", "Eligible Donations", _num(deductions_input, "section_80g"), None),
            ("80TTA / 80TTB", "Savings / Deposit Interest", _num(deductions_input, "section_80tta_ttb"), None),
        ]
        for sec, label, claimed, cap in old_only_entries:
            items.append(
                {
                    "section": sec,
                    "label": label,
                    "claimed": round(claimed, 2),
                    "cap": cap,
                    "allowed": 0.0,
                    "eligibility": "Old Regime Only",
                    "note": "Not allowed under New Tax Regime (u/s 115BAC)",
                }
            )
    else:
        caps = regime_rules.get("deduction_caps", {})
        c_80c = _num(deductions_input, "section_80c")
        cap_80c = float(caps.get("section_80c", 150000))
        a_80c = min(c_80c, cap_80c)

        c_80ccd1b = _num(deductions_input, "section_80ccd_1b")
        cap_80ccd1b = float(caps.get("section_80ccd_1b", 50000))
        a_80ccd1b = min(c_80ccd1b, cap_80ccd1b)

        c_80d_self = _num(deductions_input, "section_80d_self")
        cap_80d_self = float(
            caps.get("section_80d_self_senior", 50000)
            if is_senior
            else caps.get("section_80d_self_below_60", 25000)
        )
        a_80d_self = min(c_80d_self, cap_80d_self)

        c_80d_parents = _num(deductions_input, "section_80d_parents")
        cap_80d_parents = float(
            caps.get("section_80d_parents_senior", 50000)
            if parents_senior
            else caps.get("section_80d_parents_below_60", 25000)
        )
        a_80d_parents = min(c_80d_parents, cap_80d_parents)

        c_80e = _num(deductions_input, "section_80e")
        a_80e = c_80e  # No statutory upper cap u/s 80E

        c_80g = _num(deductions_input, "section_80g")
        # User enters eligible qualifying deduction amount (50% or 100% as applicable, up to 10% AGI where relevant)
        a_80g = c_80g

        c_80tta_ttb = _num(deductions_input, "section_80tta_ttb")
        if is_senior:
            # Resident senior citizens claim 80TTB up to Rs 50,000 on savings + FD interest
            cap_interest = float(caps.get("section_80ttb", 50000))
            eligible_interest = savings_interest + fd_interest
            sec_interest = "80TTB"
        else:
            # Non-senior individuals claim 80TTA up to Rs 10,000 on savings bank interest only
            cap_interest = float(caps.get("section_80tta", 10000))
            eligible_interest = savings_interest
            sec_interest = "80TTA"
        a_80tta_ttb = min(c_80tta_ttb, cap_interest, eligible_interest)

        items = [
            {
                "section": "80C",
                "label": "PPF / ELSS / LIC / EPF / Principal",
                "claimed": round(c_80c, 2),
                "cap": cap_80c,
                "allowed": round(a_80c, 2),
                "eligibility": "Old Regime Only",
                "note": "Combined statutory cap of ₹1,50,000",
            },
            {
                "section": "80CCD(1B)",
                "label": "Additional NPS (Self)",
                "claimed": round(c_80ccd1b, 2),
                "cap": cap_80ccd1b,
                "allowed": round(a_80ccd1b, 2),
                "eligibility": "Old Regime Only",
                "note": "Additional ₹50,000 over and above 80C",
            },
            {
                "section": "80CCD(2)",
                "label": "Employer NPS Contribution",
                "claimed": round(nps_employer_claimed, 2),
                "cap": nps_employer_cap,
                "allowed": round(nps_employer_allowed, 2),
                "eligibility": "Both Regimes",
                "note": f"Up to {int(nps_pct * 100)}% of Basic + DA" if basic_plus_da > 0 else "Enter Basic + DA on Income page to compute cap",
            },
            {
                "section": "80D",
                "label": "Health Insurance (Self + Parents)",
                "claimed": round(c_80d_self + c_80d_parents, 2),
                "cap": cap_80d_self + cap_80d_parents,
                "allowed": round(a_80d_self + a_80d_parents, 2),
                "eligibility": "Old Regime Only",
                "note": f"Self cap ₹{int(cap_80d_self):,} + Parents cap ₹{int(cap_80d_parents):,}",
            },
            {
                "section": "80E",
                "label": "Education Loan Interest",
                "claimed": round(c_80e, 2),
                "cap": None,
                "allowed": round(a_80e, 2),
                "eligibility": "Old Regime Only",
                "note": "100% of interest on eligible higher-education loan",
            },
            {
                "section": "80G",
                "label": "Eligible Donations",
                "claimed": round(c_80g, 2),
                "cap": None,
                "allowed": round(a_80g, 2),
                "eligibility": "Old Regime Only",
                "note": "Enter net deductible 80G amount (50% or 100% eligible)",
            },
            {
                "section": sec_interest,
                "label": "Savings / Deposit Interest",
                "claimed": round(c_80tta_ttb, 2),
                "cap": cap_interest,
                "allowed": round(a_80tta_ttb, 2),
                "eligibility": "Old Regime Only",
                "note": f"Capped at ₹{int(cap_interest):,} and actual eligible interest ₹{int(eligible_interest):,}",
            },
        ]

    raw_total_chapter_via = sum(item["allowed"] for item in items)
    # Chapter VI-A cannot reduce normal gross income below 0
    total_chapter_via_allowed = round(min(normal_gross_income, raw_total_chapter_via), 2)

    return {
        "items": items,
        "total_chapter_via_allowed": total_chapter_via_allowed,
        "uncapped_chapter_via": round(raw_total_chapter_via, 2),
    }
