"""DeepEval contract scenarios for token validation and refresh on all domain APIs.

Complements ``test_deepeval_api.py`` (which covers successful /auth and
/chat business operations) with the missing security/refresh contracts:
rejected Basic credentials, rejected unauthenticated /chat, and successful
/refresh with a refresh token. Basic credentials are sent as base64
``admin:ofbiz`` (``Basic YWRtaW46b2ZiaXo=``).
"""
from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

import support

pytest.importorskip("deepeval")
from deepeval.metrics import BaseMetric  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

DOMAIN_IDS = sorted(support.DOMAINS)


class StatusAndMarkersMetric(BaseMetric):
    """Passes when the HTTP status and all expected response markers match."""

    def __init__(self, expected_status: int, expected_markers: str = "", threshold: float = 1.0) -> None:
        self.expected_status = expected_status
        self.expected_markers = expected_markers
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""

    @property
    def __name__(self) -> str:
        return "StatusAndMarkers"

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        actual = test_case.actual_output or ""
        try:
            payload = json.loads(actual)
        except ValueError:
            payload = {}
        status = payload.get("status_code")
        body = json.dumps(payload.get("body", {}))
        markers = [m for m in self.expected_markers.split("|") if m]
        missing = [m for m in markers if m not in body]
        ok = status == self.expected_status and not missing
        self.score = 1.0 if ok else 0.0
        self.reason = f"status={status}, missing={missing}"
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_invalid_basic_auth_is_rejected_scenario(domain):
    with support.load_server(domain, auth_ok=False) as (module, workflow):
        response = TestClient(module.app).post(
            "/auth", headers={"Authorization": support.BASIC_ADMIN_OFBIZ}
        )

    case = LLMTestCase(
        input=f"{domain}: rejected basic auth credentials",
        actual_output=json.dumps({"status_code": response.status_code, "body": response.json()}),
    )
    metric = StatusAndMarkersMetric(expected_status=401)
    metric.measure(case)
    assert metric.is_successful(), metric.reason


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_chat_without_token_is_rejected_scenario(domain):
    with support.load_server(domain) as (module, workflow):
        response = TestClient(module.app).post(
            "/chat", json={"user_id": "admin", "message": support.DOMAINS[domain]["prompt"]}
        )

    case = LLMTestCase(
        input=f"{domain}: /chat without ofbiztoken",
        actual_output=json.dumps({"status_code": response.status_code, "body": response.json()}),
    )
    metric = StatusAndMarkersMetric(expected_status=401)
    metric.measure(case)
    assert metric.is_successful(), metric.reason


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_refresh_token_scenario(domain):
    headers = {"ofbiztoken": "access-token", "refreshtoken": "refresh-token"}
    with support.load_server(domain) as (module, workflow):
        response = TestClient(module.app).post(
            "/refresh", headers=headers, json={"user_id": "admin", "message": "refresh"}
        )

    case = LLMTestCase(
        input=f"{domain}: refresh access token with refresh token",
        actual_output=json.dumps({"status_code": response.status_code, "body": response.json()}),
        expected_output="refreshed-access-token|Token refreshed",
    )
    metric = StatusAndMarkersMetric(expected_status=200, expected_markers=case.expected_output)
    metric.measure(case)
    assert metric.is_successful(), metric.reason
