"""
Provider-based AI Tax Advisor service orchestrator.

Reads AI_PROVIDER, AI_API_KEY, AI_MODEL, AI_BASE_URL, and AI_TIMEOUT_SECONDS from
Flask app config / environment variables on the backend only.
Never exposes API credentials in responses or frontend code.
"""

from __future__ import annotations

from typing import Any, Callable

from flask import current_app, has_app_context

from config import Config
from services.ai.adapters import (
    AnthropicAdapter,
    GeminiAdapter,
    GroqAdapter,
    MockAIProviderAdapter,
    OpenAIAdapter,
)
from services.ai.base_adapter import AIProviderAdapter, TaxAdvisorContext
from services.ai.errors import AIUnsupportedProviderError

SUPPORTED_PROVIDERS = ["mock", "groq", "openai", "gemini", "anthropic"]


def _get_setting(key: str, default: Any = "") -> Any:
    if has_app_context():
        return current_app.config.get(key, default)
    return getattr(Config, key, default)


def get_ai_adapter(
    transport: Callable[[str, dict[str, str], dict[str, Any], float], dict[str, Any]] | None = None,
) -> AIProviderAdapter:
    """Resolve and instantiate the configured AI provider adapter."""
    provider = str(_get_setting("AI_PROVIDER", "mock") or "mock").strip().lower()
    api_key = str(_get_setting("AI_API_KEY", "") or "").strip()
    model = str(_get_setting("AI_MODEL", "") or "").strip()
    base_url = str(_get_setting("AI_BASE_URL", "") or "").strip()
    timeout_seconds = float(_get_setting("AI_TIMEOUT_SECONDS", 30.0) or 30.0)

    if provider == "mock":
        return MockAIProviderAdapter()
    if provider == "groq":
        return GroqAdapter(
            api_key=api_key,
            model=model,
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )
    if provider == "openai":
        return OpenAIAdapter(
            api_key=api_key,
            model=model,
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )
    if provider == "gemini":
        return GeminiAdapter(
            api_key=api_key,
            model=model,
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )
    if provider == "anthropic":
        return AnthropicAdapter(
            api_key=api_key,
            model=model,
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    raise AIUnsupportedProviderError(provider, SUPPORTED_PROVIDERS)


def get_ai_connection_status() -> dict[str, Any]:
    """
    Return a sanitized, frontend-safe summary of the backend AI integration status.
    Never exposes API keys or secrets.
    """
    provider = str(_get_setting("AI_PROVIDER", "mock") or "mock").strip().lower()
    try:
        adapter = get_ai_adapter()
        status = adapter.get_status()
        status["supported_providers"] = SUPPORTED_PROVIDERS
        return status
    except AIUnsupportedProviderError as exc:
        return {
            "provider": provider,
            "provider_label": f"Unsupported Provider ({provider})",
            "model": _get_setting("AI_MODEL", "") or None,
            "mode": "external",
            "connected": False,
            "api_key_configured": bool(_get_setting("AI_API_KEY", "")),
            "status": "misconfigured",
            "message": exc.message,
            "supported_providers": SUPPORTED_PROVIDERS,
        }


def get_tax_recommendations(
    profile: dict[str, Any],
    income: dict[str, Any],
    deductions: dict[str, Any],
    comparison: dict[str, Any] | None,
    opportunities: list[dict[str, Any]],
    question: str | None = None,
    transport: Callable[[str, dict[str, str], dict[str, Any], float], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Dispatch tax recommendation queries to the configured AI provider adapter."""
    adapter = get_ai_adapter(transport=transport)
    context = TaxAdvisorContext(
        profile=profile,
        income=income,
        deductions=deductions,
        comparison=comparison,
        opportunities=opportunities,
    )
    return adapter.generate_tax_advice(context, question or "")
