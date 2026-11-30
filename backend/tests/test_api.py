"""Integration tests for Flask REST APIs, user isolation, calculations, advisor, and PDF export."""

import tempfile
from pathlib import Path

import pytest

from app import create_app


@pytest.fixture()
def client():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = str(Path(tmpdir) / "test_tax.db")
        app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": db_path,
                "SECRET_KEY": "test-secret",
                "AI_PROVIDER": "mock",
                "AI_API_KEY": "",
            }
        )
        with app.test_client() as test_client:
            yield test_client


def _register_and_auth(client, name: str, email: str, password: str = "Secret123"):
    resp = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert resp.status_code == 201
    token = resp.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_and_protected_routes(client):
    unauth = client.get("/api/tax/dashboard")
    assert unauth.status_code == 401

    headers = _register_and_auth(client, "Priya Nair", "priya@example.com")
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == "priya@example.com"


def test_user_data_isolation_and_full_workflow(client):
    h1 = _register_and_auth(client, "User One", "one@example.com")
    h2 = _register_and_auth(client, "User Two", "two@example.com")

    # User 1 saves income, deductions, and computes tax
    res_inc = client.put(
        "/api/tax/income",
        headers=h1,
        json={"financial_year": "FY 2025-26", "gross_salary": 1500000, "basic_plus_da": 750000},
    )
    assert res_inc.status_code == 200

    res_ded = client.put(
        "/api/tax/deductions",
        headers=h1,
        json={"financial_year": "FY 2025-26", "section_80c": 150000, "section_80ccd_2": 50000},
    )
    assert res_ded.status_code == 200

    calc = client.post(
        "/api/tax/calculate",
        headers=h1,
        json={"financial_year": "FY 2025-26", "label": "FY25-26 Initial"},
    )
    assert calc.status_code == 200
    calc_data = calc.get_json()
    assert calc_data["comparison"]["new_regime"]["total_tax"] >= 0
    assert len(calc_data["opportunities"]) >= 1

    # History exists for User 1, but NOT for User 2
    hist1 = client.get("/api/tax/history", headers=h1).get_json()["history"]
    hist2 = client.get("/api/tax/history", headers=h2).get_json()["history"]
    assert len(hist1) == 1
    assert len(hist2) == 0

    # User 2 cannot delete User 1's history entry
    entry_id = hist1[0]["id"]
    del_attempt = client.delete(f"/api/tax/history/{entry_id}", headers=h2)
    assert del_attempt.status_code == 404

    # AI Advisor mock endpoint works without external API keys
    adv = client.post(
        "/api/advisor/ask",
        headers=h1,
        json={"question": "Which regime is better for me?"},
    )
    assert adv.status_code == 200
    adv_json = adv.get_json()
    assert adv_json["mode"] == "mock"
    assert adv_json["is_external_ai_connected"] is False

    # PDF Report downloads cleanly
    pdf_resp = client.get("/api/reports/pdf?financial_year=FY%202025-26", headers=h1)
    assert pdf_resp.status_code == 200
    assert pdf_resp.mimetype == "application/pdf"
    assert pdf_resp.data.startswith(b"%PDF")


def test_unconfigured_fy_returns_notice_instead_of_inventing_tax(client):
    headers = _register_and_auth(client, "Rohan Mehta", "rohan@example.com")
    resp = client.post(
        "/api/tax/calculate",
        headers=headers,
        json={"financial_year": "FY 2026-27"},
    )
    assert resp.status_code == 422
    payload = resp.get_json()
    assert payload["unconfigured_fy"] is True
    assert "notice" in payload
