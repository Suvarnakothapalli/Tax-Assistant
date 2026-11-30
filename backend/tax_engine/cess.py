"""Health & Education Cess calculation."""

from __future__ import annotations


def calculate_cess(tax_plus_surcharge: float, cess_rate: float = 0.04) -> float:
    """Compute 4% Health and Education Cess on (tax after rebate + surcharge)."""
    if tax_plus_surcharge <= 0:
        return 0.0
    return round(tax_plus_surcharge * cess_rate, 2)
