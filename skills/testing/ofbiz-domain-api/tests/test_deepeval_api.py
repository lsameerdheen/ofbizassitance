"""Deterministic DeepEval contract scenarios for the offline domain APIs."""
from __future__ import annotations

import json

import pytest

import support

pytest.importorskip("deepeval")
from deepeval.metrics import BaseMetric  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

DOMAIN_IDS = sorted(support.DOMAINS)


class AllMarkersPresentMetric(BaseMetric):
    """Passes when every expected marker appears in the API response text."""

    def __init__(self, threshold: float = 1.0) -> None:
        self.threshold = threshold
        self.score = None
        self.success = None
        self.reason = None

    @property
    def __name__(self) -> str:
        return "AllMarkersPresent"

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        actual = test_case.actual_output or ""
        markers = test_case.expected_output or ""
        missing = [marker for marker in markers.split("|") if marker and marker not in actual]
        self.score = 0.0 if missing else 1.0
        self.reason = f"missing markers: {missing}" if missing else "all markers present"
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_auth_api_contract_scenario(domain):
    from fastapi.testclient import TestClient

    with support.load_server(domain) as (module, workflow):
        response = TestClient(module.app).post(
            "/auth", headers={"Authorization": support.BASIC_ADMIN_OFBIZ}
        )

    case = LLMTestCase(
        input=f"{domain}: admin/ofbiz basic auth",
        actual_output=json.dumps(response.json()),
        expected_output="authendicated|accesstoken|refreshtoken",
    )
    metric = AllMarkersPresentMetric()
    metric.measure(case)
    assert response.status_code == 200
    assert metric.is_successful(), metric.reason


@pytest.mark.parametrize("domain", DOMAIN_IDS)
def test_business_operation_api_contract_scenario(domain):
    from fastapi.testclient import TestClient

    spec = support.DOMAINS[domain]
    with support.load_server(domain) as (module, workflow):
        response = TestClient(module.app).post(
            "/chat",
            headers={"ofbiztoken": "access-token", "refreshtoken": "refresh-token"},
            json={"user_id": "admin", "message": spec["prompt"]},
        )

    case = LLMTestCase(
        input=spec["prompt"],
        actual_output=json.dumps(response.json()),
        expected_output=f"{domain}|{spec['operation']}|operation completed",
    )
    metric = AllMarkersPresentMetric()
    metric.measure(case)
    assert response.status_code == 200
    assert metric.is_successful(), metric.reason
