"""Base interface and deterministic prompt context for AI Tax Advisor providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TaxAdvisorContext:
    """Deterministic taxpayer and calculation context passed to AI adapters."""

    profile: dict[str, Any]
    income: dict[str, Any]
    deductions: dict[str, Any]
    comparison: dict[str, Any] | None
    opportunities: list[dict[str, Any]]

    def to_prompt_summary(self) -> str:
        """Build a compact, PII-minimized deterministic summary for external LLM prompts."""
        fy = self.profile.get("financial_year", "FY 2025-26")
        age = self.profile.get("age", 30)
        residency = self.profile.get("residential_status", "Resident")
        emp_type = self.profile.get("employment_type", "Salaried")

        if self.comparison is None:
            return (
                f"Financial Year: {fy}\n"
                f"Taxpayer Category: Age {age}, {residency}, {emp_type}\n"
                "Status: Tax rules for this financial year are unverified/unconfigured or no tax data was computed."
            )

        old_r = self.comparison["old_regime"]
        new_r = self.comparison["new_regime"]
        opp_lines = "\n".join(
            f"- {o['title']} ({o['applicable_regime']}, "
            f"est. savings: ₹{round(o['estimated_savings']):,})" if o.get("savings_calculable") and o.get("estimated_savings")
            else f"- {o['title']} ({o['applicable_regime']})"
            for o in self.opportunities[:6]
        ) or "- None detected"

        return (
            f"Financial Year: {self.comparison['financial_year']} ({self.comparison['assessment_year']})\n"
            f"Taxpayer Category: Age {age}, {residency}, {emp_type}\n"
            f"Gross Total Income: ₹{round(old_r['gross_total_income']):,}\n"
            f"Old Regime -> Deductions: ₹{round(old_r['total_deductions']):,}, "
            f"Taxable Income: ₹{round(old_r['total_taxable_income']):,}, "
            f"Total Tax: ₹{round(old_r['total_tax']):,} (Eff. {old_r['effective_tax_rate']}%)\n"
            f"New Regime -> Deductions: ₹{round(new_r['total_deductions']):,}, "
            f"Taxable Income: ₹{round(new_r['total_taxable_income']):,}, "
            f"Total Tax: ₹{round(new_r['total_tax']):,} (Eff. {new_r['effective_tax_rate']}%)\n"
            f"Deterministic Recommendation: {self.comparison['recommended_label']} "
            f"(Potential Savings: ₹{round(self.comparison['potential_savings']):,})\n"
            f"Deterministic Opportunities:\n{opp_lines}"
        )


def build_advisor_system_prompt(context: TaxAdvisorContext) -> str:
    """Create the system prompt instructing external AI models never to invent tax math."""
    return (
        "You are an Indian Income Tax planning assistant. "
        "Always rely strictly on the deterministic calculation numbers supplied below; "
        "never alter or invent tax slab arithmetic, and clearly distinguish Old Regime vs New Regime deductions.\n\n"
        "=== VERIFIED TAXPAYER CONTEXT ===\n"
        f"{context.to_prompt_summary()}"
    )


class AIProviderAdapter(ABC):
    """Abstract adapter contract implemented by Mock and external AI providers."""

    provider_id: str = "base"
    display_name: str = "Base AI Adapter"
    is_external: bool = False

    @abstractmethod
    def validate_configuration(self) -> None:
        """Raise AIMissingCredentialsError if required configuration is missing."""

    @abstractmethod
    def get_status(self) -> dict[str, Any]:
        """Return sanitized provider connection status without leaking secrets."""

    @abstractmethod
    def generate_tax_advice(self, context: TaxAdvisorContext, question: str) -> dict[str, Any]:
        """Generate structured advisor response matching the /api/advisor/ask contract."""
