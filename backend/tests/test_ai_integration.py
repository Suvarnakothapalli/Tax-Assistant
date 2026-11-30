"""Tests for AI provider adapters, connection status, error handling, and JWT secret validation."""

import json
import tempfile
import urllib.error
from io import BytesIO
from pathlib import Path

import pytest

from app import create_app
from config import resolve_secret_key
from services.ai.adapters import AnthropicAdapter, GeminiAdapter, GroqAdapter, OpenAIAdapter
from services.ai.base_adapter import TaxAdvisorContext
from services.ai.errors import (
    AIInvalidCredentialsError,
    AIMissingCredentialsError,
    AIProviderRequestError,
    AIRateLimitError,
)


@pytest.fixture()
def make_client():
    def _factory(extra_config=None):
        tmpdir = tempfile.TemporaryDirectory()
        db_path = str(Path(tmpdir.name) / "test_ai.db")
        cfg = {"TESTING": True, "DATABASE_PATH": db_path, "SECRET_KEY": "test-secret-key-for-pytest-suite"}
        if extra_config:
            cfg.update(extra_config)
        app = create_app(cfg)
        client = app.test_client()
        client._tmpdir = tmpdir  # keep tempdir alive during test
        return client

    return _factory


def _auth_headers(client):
    resp = client.post(
        "/api/auth/register",
        json={"name": "Test User", "email": "aiuser@example.com", "password": "Password123"},
    )
    assert resp.status_code == 201
    token = resp.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_secret_key_production_validation():
    with pytest.raises(RuntimeError):
        resolve_secret_key("", "production", testing=False)
    with pytest.raises(RuntimeError):
        resolve_secret_key("replace-with-a-strong-random-secret-key", "production", testing=False)
    with pytest.raises(RuntimeError):
        resolve_secret_key("short-key", "production", testing=False)

    valid = "a" * 40
    assert resolve_secret_key(valid, "production", testing=False) == valid

    dev_ephemeral = resolve_secret_key("replace-with-a-strong-random-secret-key", "development", testing=False)
    assert len(dev_ephemeral) >= 32
    assert dev_ephemeral != "dev-tax-assistant-secret-key-change-in-prod"


def test_health_and_status_expose_sanitized_ai_state_without_keys(make_client):
    client = make_client({"AI_PROVIDER": "mock", "AI_API_KEY": "super-secret-should-never-appear"})
    health = client.get("/api/health").get_json()
    assert health["status"] == "ok"
    assert health["ai"]["provider"] == "mock"
    assert health["ai"]["connected"] is False
    assert "super-secret" not in json.dumps(health)

    headers = _auth_headers(client)
    status_resp = client.get("/api/advisor/status", headers=headers)
    assert status_resp.status_code == 200
    status_data = status_resp.get_json()
    assert status_data["status"] == "mock_active"
    assert "super-secret" not in json.dumps(status_data)


def test_missing_and_placeholder_api_keys_return_503(make_client):
    for bad_key in ("", "your-api-key-here", "replace-with-your-api-key"):
        client = make_client({"AI_PROVIDER": "openai", "AI_API_KEY": bad_key, "AI_MODEL": "gpt-4o-mini"})
        headers = _auth_headers(client)

        status_data = client.get("/api/advisor/status", headers=headers).get_json()
        assert status_data["connected"] is False
        assert status_data["status"] == "misconfigured"
        assert status_data["api_key_configured"] is False

        ask_resp = client.post("/api/advisor/ask", headers=headers, json={"question": "Summary?"})
        assert ask_resp.status_code == 503
        assert ask_resp.get_json()["error_code"] == "missing_api_key"


def test_unsupported_provider_returns_400(make_client):
    client = make_client({"AI_PROVIDER": "unknown_llm", "AI_API_KEY": "sk-dummy-test"})
    headers = _auth_headers(client)
    ask_resp = client.post("/api/advisor/ask", headers=headers, json={"question": "Summary?"})
    assert ask_resp.status_code == 400
    assert ask_resp.get_json()["error_code"] == "unsupported_provider"


def test_external_adapter_error_mapping_and_secret_scrubbing(monkeypatch):
    ctx = TaxAdvisorContext(profile={"financial_year": "FY 2025-26"}, income={}, deductions={}, comparison=None, opportunities=[])
    secret = "sk-local-test-secret-99999"

    # 1. Invalid API key (HTTP 401)
    def raise_401(_req, timeout=20):
        raise urllib.error.HTTPError("https://example.test", 401, "Unauthorized", {}, BytesIO(b"bad key"))

    monkeypatch.setattr(urllib.request, "urlopen", raise_401)
    adapter = OpenAIAdapter(api_key=secret, model="gpt-4o-mini")
    with pytest.raises(AIInvalidCredentialsError) as exc401:
        adapter.generate_tax_advice(ctx, "Which regime?")
    assert exc401.value.error_code == "invalid_api_key"
    assert secret not in exc401.value.message

    # 2. Rate limit (HTTP 429)
    def raise_429(_req, timeout=20):
        raise urllib.error.HTTPError("https://example.test", 429, "Too Many Requests", {}, BytesIO(b"rate limit"))

    monkeypatch.setattr(urllib.request, "urlopen", raise_429)
    with pytest.raises(AIRateLimitError) as exc429:
        adapter.generate_tax_advice(ctx, "Which regime?")
    assert exc429.value.http_status == 429

    # 3. Upstream failure echoes secret -> scrubbed
    def raise_400(_req, timeout=20):
        raise urllib.error.HTTPError(
            "https://example.test", 400, "Bad Request", {}, BytesIO(f"bad key {secret}".encode())
        )

    monkeypatch.setattr(urllib.request, "urlopen", raise_400)
    with pytest.raises(AIProviderRequestError) as exc400:
        adapter.generate_tax_advice(ctx, "Which regime?")
    assert secret not in exc400.value.message
    assert "[REDACTED]" in exc400.value.message

    # 4. Network timeout
    def raise_timeout(_req, timeout=20):
        raise TimeoutError("timed out")

    monkeypatch.setattr(urllib.request, "urlopen", raise_timeout)
    with pytest.raises(AIProviderRequestError) as exc_to:
        adapter.generate_tax_advice(ctx, "Which regime?")
    assert exc_to.value.http_status == 504


def test_external_adapters_format_and_parse_locally_without_network():
    ctx = TaxAdvisorContext(profile={"financial_year": "FY 2025-26"}, income={}, deductions={}, comparison=None, opportunities=[])

    oa = OpenAIAdapter(
        api_key="sk-test-only",
        model="gpt-4o-mini",
        transport=lambda url, h, p, t: {"choices": [{"message": {"content": "OpenAI reply"}}]},
    )
    assert oa.generate_tax_advice(ctx, "Help")["reply"] == "OpenAI reply"

    ga = GeminiAdapter(
        api_key="gem-test-only",
        model="gemini-2.5-flash",
        transport=lambda url, h, p, t: {"candidates": [{"content": {"parts": [{"text": "Gemini reply"}]}}]},
    )
    res_g = ga.generate_tax_advice(ctx, "Help")
    assert res_g["reply"] == "Gemini reply"
    assert res_g["is_external_ai_connected"] is True

    aa = AnthropicAdapter(
        api_key="ant-test-only",
        model="claude-3-7-sonnet-latest",
        transport=lambda url, h, p, t: {"content": [{"type": "text", "text": "Claude reply"}]},
    )
    assert aa.generate_tax_advice(ctx, "Help")["reply"] == "Claude reply"


def test_groq_adapter_uses_openai_compatible_endpoint_and_handles_errors(make_client):
    ctx = TaxAdvisorContext(profile={"financial_year": "FY 2025-26"}, income={}, deductions={}, comparison=None, opportunities=[])
    captured = {}

    def fake_transport(url, headers, payload, timeout):
        captured["url"] = url
        captured["headers"] = headers
        captured["payload"] = payload
        captured["timeout"] = timeout
        return {"choices": [{"message": {"content": "Groq tax advice"}}]}

    groq = GroqAdapter(
        api_key="gsk-test-local-only",
        model="llama-3.3-70b-versatile",
        timeout_seconds=30,
        transport=fake_transport,
    )
    res = groq.generate_tax_advice(ctx, "Compare Old vs New")
    assert captured["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer gsk-test-local-only"
    assert captured["payload"]["model"] == "llama-3.3-70b-versatile"
    assert captured["timeout"] == 30.0
    assert res["provider"] == "groq"
    assert res["mode"] == "external"
    assert res["is_external_ai_connected"] is True
    assert res["reply"] == "Groq tax advice"

    # Placeholder key via Flask endpoint returns 503 and registers groq in supported_providers
    client = make_client(
        {
            "AI_PROVIDER": "groq",
            "AI_API_KEY": "your-groq-api-key-here",
            "AI_MODEL": "llama-3.3-70b-versatile",
            "AI_BASE_URL": "https://api.groq.com/openai/v1",
            "AI_TIMEOUT_SECONDS": 30,
        }
    )
    headers = _auth_headers(client)
    status_data = client.get("/api/advisor/status", headers=headers).get_json()
    assert status_data["provider"] == "groq"
    assert "groq" in status_data["supported_providers"]
    assert status_data["status"] == "misconfigured"
    assert status_data["connected"] is False
    assert "your-groq-api-key-here" not in json.dumps(status_data)

    ask_resp = client.post("/api/advisor/ask", headers=headers, json={"question": "Summary?"})
    assert ask_resp.status_code == 503
    assert ask_resp.get_json()["error_code"] == "missing_api_key"
