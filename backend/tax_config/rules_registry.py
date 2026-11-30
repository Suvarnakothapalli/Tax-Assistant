"""Financial-year tax rules registry loader and validator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CONFIG_DIR = Path(__file__).resolve().parent


class UnconfiguredFinancialYearError(ValueError):
    """Raised when a requested financial year lacks configured/verified tax rules."""

    def __init__(self, financial_year: str, notice: str):
        super().__init__(notice)
        self.financial_year = financial_year
        self.notice = notice


def _load_all_rule_files() -> dict[str, dict[str, Any]]:
    """Read every fy_*.json rule file in tax_config directory."""
    registry: dict[str, dict[str, Any]] = {}
    for file_path in sorted(CONFIG_DIR.glob("fy_*.json")):
        with file_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        fy = data.get("financial_year")
        if fy:
            registry[fy] = data
    return registry


def list_financial_years() -> list[dict[str, Any]]:
    """Return metadata for all financial years known to the configuration registry."""
    registry = _load_all_rule_files()
    result = []
    for fy, data in registry.items():
        result.append(
            {
                "financial_year": fy,
                "assessment_year": data.get("assessment_year", ""),
                "configured": bool(data.get("configured", False)),
                "verified": bool(data.get("verified", False)),
                "notes": data.get("notes", ""),
                "notice": data.get("notice", ""),
            }
        )
    return result


def get_rules_for_fy(financial_year: str) -> dict[str, Any]:
    """Return validated tax rules for a financial year or raise an informative notice error."""
    registry = _load_all_rule_files()
    if financial_year not in registry:
        raise UnconfiguredFinancialYearError(
            financial_year,
            f"Tax rules for {financial_year} are not configured in tax_config. "
            "Please add and verify a rule file before computing tax for this year.",
        )

    rules = registry[financial_year]
    if not rules.get("configured", False) or not rules.get("verified", False):
        notice = rules.get("notice") or (
            f"Tax rules for {financial_year} have not been verified yet. "
            "No tax values will be invented for unverified financial years."
        )
        raise UnconfiguredFinancialYearError(financial_year, notice)

    return rules
