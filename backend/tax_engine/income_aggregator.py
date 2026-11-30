"""Aggregates income across the 5 heads of Indian Income Tax for a specific regime."""

from __future__ import annotations

from typing import Any


def _num(data: dict[str, Any], key: str) -> float:
    """Safely parse a numeric input as a non-negative float."""
    val = data.get(key, 0) or 0
    return max(0.0, float(val))


def calculate_hra_exemption(income: dict[str, Any]) -> float:
    """
    Compute HRA exemption u/s 10(13A) (eligible under Old Regime only).
    Exemption = min(Actual HRA received, 50% (metro) or 40% (non-metro) of Basic+DA, Rent paid - 10% of Basic+DA).
    """
    hra_received = _num(income, "hra_received")
    basic_plus_da = _num(income, "basic_plus_da")
    rent_paid = _num(income, "rent_paid")
    is_metro = bool(income.get("is_metro_city", False))

    if hra_received <= 0 or basic_plus_da <= 0 or rent_paid <= 0:
        return 0.0

    salary_pct = 0.50 if is_metro else 0.40
    pct_limit = salary_pct * basic_plus_da
    excess_rent = max(0.0, rent_paid - 0.10 * basic_plus_da)
    return round(min(hra_received, pct_limit, excess_rent), 2)


def aggregate_income(
    income: dict[str, Any],
    deductions_input: dict[str, Any],
    regime: str,
    regime_rules: dict[str, Any],
) -> dict[str, Any]:
    """
    Compute head-wise gross and net income before Chapter VI-A deductions for `regime` ('old' or 'new').
    Returns a detailed dictionary separating slab-rate income and special-rate capital gains.
    """
    # 1. Salary Head
    gross_salary = _num(income, "gross_salary")
    is_salaried = gross_salary > 0

    hra_exemption = 0.0
    lta_exemption = 0.0
    professional_tax = 0.0
    standard_deduction = 0.0

    if is_salaried:
        std_cap = float(regime_rules.get("standard_deduction_salary", 50000))
        standard_deduction = min(gross_salary, std_cap)

        if regime == "old":
            hra_exemption = min(gross_salary, calculate_hra_exemption(income))
            remaining_salary = max(0.0, gross_salary - hra_exemption)
            lta_exemption = min(remaining_salary, _num(income, "lta_other_exemptions"))
            remaining_salary = max(0.0, remaining_salary - lta_exemption)
            standard_deduction = min(remaining_salary, std_cap)
            remaining_salary = max(0.0, remaining_salary - standard_deduction)
            pt_cap = float(regime_rules.get("professional_tax_max", 2500))
            professional_tax = min(remaining_salary, _num(income, "professional_tax"), pt_cap)
        else:
            # New Regime: only standard deduction u/s 16(ia) is permitted from salary
            pass

    net_salary = max(
        0.0,
        gross_salary - hra_exemption - lta_exemption - standard_deduction - professional_tax,
    )

    # 2. House Property Head
    rental_income = _num(income, "rental_income")
    municipal_taxes = _num(income, "municipal_taxes")
    home_loan_interest_let_out = _num(income, "home_loan_interest_let_out")
    home_loan_interest_self_occupied = _num(income, "home_loan_interest_self_occupied")

    net_annual_value = max(0.0, rental_income - municipal_taxes)
    let_out_std_deduction = round(0.30 * net_annual_value, 2) if net_annual_value > 0 else 0.0
    let_out_income = net_annual_value - let_out_std_deduction - home_loan_interest_let_out

    if regime == "old":
        # Self-occupied interest loss capped at Rs 2,00,000 u/s 24(b)
        self_occupied_interest_allowed = min(home_loan_interest_self_occupied, 200000.0)
        raw_hp_income = let_out_income - self_occupied_interest_allowed
        # Total House Property loss set-off against other heads capped at Rs 2,00,000 u/s 71(3A)
        net_house_property = max(raw_hp_income, -200000.0)
    else:
        # New Regime: self-occupied interest is disallowed; let-out loss cannot be set off against other heads
        self_occupied_interest_allowed = 0.0
        net_house_property = max(0.0, let_out_income)

    # 3. Business / Profession Head
    business_income = _num(income, "business_income")

    # 4. Capital Gains Head
    stcg_111a = _num(income, "stcg_111a")
    stcg_other = _num(income, "stcg_other")
    ltcg_112a = _num(income, "ltcg_112a")
    ltcg_other = _num(income, "ltcg_other")
    total_capital_gains = stcg_111a + stcg_other + ltcg_112a + ltcg_other

    # 5. Other Sources Head
    savings_interest = _num(income, "savings_interest")
    fd_interest = _num(income, "fd_interest")
    dividend_income = _num(income, "dividend_income")
    other_income = _num(income, "other_income")
    total_other_sources = savings_interest + fd_interest + dividend_income + other_income

    gross_total_income_display = (
        gross_salary
        + max(0.0, rental_income)
        + business_income
        + total_capital_gains
        + total_other_sources
    )

    # Normal income taxed at slab rates (before Chapter VI-A deductions)
    normal_gross_income = max(
        0.0,
        net_salary + net_house_property + business_income + stcg_other + total_other_sources,
    )

    return {
        "gross_salary": round(gross_salary, 2),
        "salary_exemptions": {
            "hra_exemption": round(hra_exemption, 2),
            "lta_other_exemptions": round(lta_exemption, 2),
            "standard_deduction": round(standard_deduction, 2),
            "professional_tax": round(professional_tax, 2),
        },
        "net_salary": round(net_salary, 2),
        "house_property": {
            "rental_income": round(rental_income, 2),
            "municipal_taxes": round(municipal_taxes, 2),
            "std_deduction_30pct": round(let_out_std_deduction, 2),
            "let_out_interest": round(home_loan_interest_let_out, 2),
            "self_occupied_interest_allowed": round(self_occupied_interest_allowed, 2),
            "net_house_property": round(net_house_property, 2),
        },
        "business_income": round(business_income, 2),
        "capital_gains": {
            "stcg_111a": round(stcg_111a, 2),
            "stcg_other": round(stcg_other, 2),
            "ltcg_112a": round(ltcg_112a, 2),
            "ltcg_other": round(ltcg_other, 2),
            "total": round(total_capital_gains, 2),
        },
        "other_sources": {
            "savings_interest": round(savings_interest, 2),
            "fd_interest": round(fd_interest, 2),
            "dividend_income": round(dividend_income, 2),
            "other_income": round(other_income, 2),
            "total": round(total_other_sources, 2),
        },
        "gross_total_income": round(gross_total_income_display, 2),
        "normal_gross_income": round(normal_gross_income, 2),
    }
