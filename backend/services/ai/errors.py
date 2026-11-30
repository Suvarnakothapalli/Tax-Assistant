"""Structured exception types for AI provider configuration and API errors."""

from __future__ import annotations


class AIAdvisorError(Exception):
    """Base error for AI provider integration failures."""

    def __init__(
        self,
        message: str,
        error_code: str = "ai_error",
        http_status: int = 502,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.http_status = http_status


class AIUnsupportedProviderError(AIAdvisorError):
    """Raised when AI_PROVIDER is not a registered adapter."""

    def __init__(self, provider: str, supported: list[str]):
        super().__init__(
            message=f"Unsupported AI provider '{provider}'. Supported providers: {', '.join(supported)}.",
            error_code="unsupported_provider",
            http_status=400,
        )


class AIMissingCredentialsError(AIAdvisorError):
    """Raised when an external AI provider is selected without valid API credentials or model."""

    def __init__(self, message: str, error_code: str = "missing_api_key"):
        super().__init__(message=message, error_code=error_code, http_status=503)


class AIInvalidCredentialsError(AIAdvisorError):
    """Raised when the external AI provider rejects the configured API key (401/403)."""

    def __init__(self, provider: str):
        super().__init__(
            message=f"Authentication failed with AI provider '{provider}'. Verify AI_API_KEY in backend/.env.",
            error_code="invalid_api_key",
            http_status=502,
        )


class AIRateLimitError(AIAdvisorError):
    """Raised when the external AI provider returns a rate limit or quota error (429)."""

    def __init__(self, provider: str):
        super().__init__(
            message=f"AI provider '{provider}' rate limit or quota exceeded. Please wait and retry.",
            error_code="rate_limited",
            http_status=429,
        )


class AIProviderRequestError(AIAdvisorError):
    """Raised on upstream provider 4xx/5xx errors, invalid responses, or network timeouts."""

    def __init__(self, message: str, http_status: int = 502):
        super().__init__(
            message=message,
            error_code="provider_error",
            http_status=http_status,
        )
