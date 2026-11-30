"""Application configuration loaded from environment variables with security validation."""

from __future__ import annotations

import logging
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)

_PLACEHOLDER_SECRETS = {
    "",
    "replace-with-a-strong-random-secret-key",
    "dev-tax-assistant-secret-key-change-in-prod",
    "changeme",
    "secret",
    "your-secret-key",
}

_EPHEMERAL_DEV_SECRET: str | None = None


def is_placeholder_secret(value: str | None) -> bool:
    """Return True if a secret value is missing or matches an insecure placeholder."""
    normalized = (value or "").strip().lower()
    return normalized in _PLACEHOLDER_SECRETS


def resolve_secret_key(env_secret: str | None, flask_env: str, testing: bool = False) -> str:
    """
    Resolve a safe JWT signing secret.

    - In production (any non-development, non-testing environment), requires an explicit
      non-placeholder SECRET_KEY of at least 32 characters and raises RuntimeError otherwise.
    - In testing, requires an explicit secret (or generates an ephemeral test key).
    - In local development, uses an explicit valid SECRET_KEY if provided, or generates an
      ephemeral per-process CSPRNG key instead of a hardcoded static string.
    """
    global _EPHEMERAL_DEV_SECRET

    candidate = (env_secret or "").strip()
    env_name = (flask_env or "development").strip().lower()
    is_dev = env_name == "development"

    if testing:
        if candidate and not is_placeholder_secret(candidate):
            return candidate
        return secrets.token_urlsafe(32)

    if not is_dev:
        if is_placeholder_secret(candidate) or len(candidate) < 32:
            raise RuntimeError(
                "Unsafe configuration: SECRET_KEY must be set in backend/.env (at least 32 random "
                "characters, not a placeholder) when running outside FLASK_ENV=development."
            )
        return candidate

    # Development environment
    if candidate and not is_placeholder_secret(candidate):
        if len(candidate) < 16:
            logger.warning("SECRET_KEY is shorter than 16 characters; use a stronger random key.")
        return candidate

    if candidate and is_placeholder_secret(candidate):
        logger.warning(
            "Placeholder SECRET_KEY detected in development; ignoring placeholder and using an "
            "ephemeral per-process signing key."
        )
    else:
        logger.warning(
            "SECRET_KEY is not set in backend/.env; using an ephemeral per-process signing key "
            "(sessions reset on restart). Set SECRET_KEY in backend/.env for persistent tokens."
        )

    if _EPHEMERAL_DEV_SECRET is None:
        _EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(32)
    return _EPHEMERAL_DEV_SECRET


class Config:
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development").strip().lower()
    SECRET_KEY: str = os.getenv("SECRET_KEY", "").strip()
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", str(BASE_DIR / "tax_assistant.db"))
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]
    JWT_EXPIRY_HOURS: int = int(os.getenv("JWT_EXPIRY_HOURS", "24"))

    # Isolated External AI Provider Settings (backend-only; never exposed to frontend)
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "mock").strip().lower()
    AI_API_KEY: str = os.getenv("AI_API_KEY", "").strip()
    AI_MODEL: str = os.getenv("AI_MODEL", "").strip()
    AI_BASE_URL: str = os.getenv("AI_BASE_URL", "").strip()
    AI_TIMEOUT_SECONDS: float = float(os.getenv("AI_TIMEOUT_SECONDS", "30"))
