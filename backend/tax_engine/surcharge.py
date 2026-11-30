"""Surcharge and marginal relief calculations."""

from __future__ import annotations

from typing import Any


def _find_surcharge_rate(income: float, surcharge_slabs: list[dict[str, Any]]) -> tuple[float, float | None]:
    """Return (applicable_rate, threshold_crossed) for the given total taxable income."""
    for slab in surcharge_slabs:
        low = float(slab["min"])
        high = float(slab["max"]) if slab["max"] is not None else None
        if income > low and (high is None or income <= high):
            return float(slab["rate"]), low
    return 0.0, None


def calculate_surcharge(
    total_taxable_income: float,
    normal_tax_after_rebate: float,
    special_cg_tax_after_rebate: float,
    surcharge_slabs: list[dict[str, Any]],
    cg_surcharge_cap_rate: float = 0.15,
) -> dict[str, Any]:
    """
    Compute surcharge with:
    - Special-rate Capital Gains surcharge capped at 15% (per Finance Act).
    - Marginal relief so that (tax + surcharge) does not exceed
      (tax at threshold + surcharge at threshold + excess income over threshold).
    """
    total_tax = normal_tax_after_rebate + special_cg_tax_after_rebate
    if total_tax <= 0 or total_taxable_income <= 5000000:
        return {"surcharge": 0.0, "surcharge_rate": 0.0, "marginal_relief": 0.0}

    rate, threshold = _find_surcharge_rate(total_taxable_income, surcharge_slabs)
    if rate <= 0 or threshold is None:
        return {"surcharge": 0.0, "surcharge_rate": 0.0, "marginal_relief": 0.0}

    cg_rate = min(rate, cg_surcharge_cap_rate)
    raw_surcharge = normal_tax_after_rebate * rate + special_cg_tax_after_rebate * cg_rate

    # Approximate marginal relief at threshold (excess income above threshold)
    prev_rate, _ = _find_surcharge_rate(threshold, surcharge_slabs)
    prev_cg_rate = min(prev_rate, cg_surcharge_cap_rate)

    # Tax payable at threshold cannot be exactly reconstructed without slab re-eval,
    # so we compute tax reduction conservatively using effective proportion at threshold.
    excess_income = total_taxable_income - threshold
    ratio = threshold / total_taxable_income if total_taxable_income > 0 else 1.0
    approx_tax_at_threshold = (
        normal_tax_after_rebate * ratio * (1.0 + prev_rate)
        + special_cg_tax_after_rebate * ratio * (1.0 + prev_cg_rate)
    )
    max_payable_with_relief = approx_tax_at_threshold + excess_income
    total_with_surcharge = total_tax + raw_surcharge

    marginal_relief = 0.0
    final_surcharge = raw_surcharge
    if total_with_surcharge > max_payable_with_relief:
        marginal_relief = total_with_surcharge - max_payable_with_relief
        final_surcharge = max(0.0, raw_surcharge - marginal_relief)

    return {
        "surcharge": round(final_surcharge, 2),
        "surcharge_rate": rate,
        "marginal_relief": round(marginal_relief, 2),
    }
