"""Offline API contract tests for every domain agent FastAPI app."""
from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

import support

DOMAIN_IDS = sorted(support.DOMAINS)


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_healthz(domain):
    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    if "domain" in body:
        assert body["domain"] == domain


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_auth_accepts_base64_admin_ofbiz(domain):
    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.post(
            "/auth", headers={"Authorization": support.BASIC_ADMIN_OFBIZ}
        )

    assert response.status_code == 200, response.text
    body = response.json()
    result = body.get("response", body)
    assert result.get("authendicated") == "True"
    assert result.get("accesstoken") == "access-token"
    assert result.get("refreshtoken") == "refresh-token"

    assert len(workflow.calls) == 1
    call = workflow.calls[0]
    assert call["action_type"] == "AUTHENTICATE"
    assert call["ofbiztoken"] == support.BASIC_ADMIN_OFBIZ


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_auth_rejects_failed_mcp_authentication(domain):
    with support.load_server(domain, auth_ok=False) as (module, workflow):
        client = TestClient(module.app)
        response = client.post(
            "/auth", headers={"Authorization": support.BASIC_ADMIN_OFBIZ}
        )

    assert response.status_code == 401
    assert workflow.calls[0]["action_type"] == "AUTHENTICATE"


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_chat_requires_token_headers(domain):
    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.post("/chat", json={"user_id": "admin", "message": "hello"})

    assert response.status_code == 401
    assert workflow.calls == []


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_refresh_requires_token_headers(domain):
    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.post(
            "/refresh", json={"user_id": "admin", "message": "refresh"}
        )

    assert response.status_code == 401
    assert workflow.calls == []


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_chat_invokes_domain_business_operation(domain):
    spec = support.DOMAINS[domain]
    headers = {"ofbiztoken": "access-token", "refreshtoken": "refresh-token"}
    payload = {
        "user_id": "admin",
        "message": spec["prompt"],
        "session_id": f"sess_{domain}",
    }

    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.post("/chat", headers=headers, json=payload)

    assert response.status_code == 200, response.text
    text = json.dumps(response.json())
    assert spec["operation"] in text

    assert len(workflow.calls) == 1
    call = workflow.calls[0]
    assert call["action_type"] == "ASSISTANT"
    assert call["question"] == spec["prompt"]
    assert call["user_id"] == "admin"
    assert call["ofbiztoken"] == "access-token"
    assert call["refreshtoken"] == "refresh-token"
    if "thread_id" in call:
        assert domain in call["thread_id"]


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_refresh_forwards_tokens_to_workflow(domain):
    headers = {"ofbiztoken": "access-token", "refreshtoken": "refresh-token"}
    payload = {"user_id": "admin", "message": "refresh"}

    with support.load_server(domain) as (module, workflow):
        client = TestClient(module.app)
        response = client.post("/refresh", headers=headers, json=payload)

    assert response.status_code == 200, response.text
    text = json.dumps(response.json())
    assert "refreshed-access-token" in text or "Token refreshed" in text

    assert len(workflow.calls) == 1
    call = workflow.calls[0]
    assert call["action_type"] == "REFRESHTOKEN"
    assert call["ofbiztoken"] == "access-token"
    assert call["refreshtoken"] == "refresh-token"
