"""Deterministic DeepEval-style scenarios for the marketing agent.

Uses ``BaseMetric`` over ``LLMTestCase`` with no judge model. Metrics score
the deterministic routing/verifier outputs produced by the code under test.
"""
from __future__ import annotations

import pytest

deepeval = pytest.importorskip("deepeval")
from deepeval.metrics import BaseMetric  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

import support  # noqa: E402

support.bootstrap_path()

import systemonedecition as routing  # noqa: E402


class RouteMatchMetric(BaseMetric):
    def __init__(self, expected_route: str, expected_skill: str | None = None, threshold: float = 1.0):
        self.expected_route = expected_route
        self.expected_skill = expected_skill
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""

    @property
    def __name__(self):
        return "RouteMatch"

    def measure(self, test_case: LLMTestCase, *args, **kwargs):
        actual = (test_case.actual_output or "").strip()
        expected = self.expected_route
        skill_ok = True
        if self.expected_skill:
            skill_ok = f"skill={self.expected_skill}" in actual
        route_ok = f"route={expected}" in actual
        self.score = 1.0 if (route_ok and skill_ok) else 0.0
        self.reason = actual
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs):
        return self.measure(test_case, *args, **kwargs)

    def is_successful(self) -> bool:
        return bool(getattr(self, "success", False))


class VerifyPassMetric(BaseMetric):
    def __init__(self, should_pass: bool, expected_rule: str | None = None, threshold: float = 1.0):
        self.should_pass = should_pass
        self.expected_rule = expected_rule
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""

    @property
    def __name__(self):
        return "VerifyPass"

    def measure(self, test_case: LLMTestCase, *args, **kwargs):
        actual = (test_case.actual_output or "")
        passed = actual.startswith("PASS")
        rule_ok = True if self.expected_rule is None else (self.expected_rule in actual)
        self.score = 1.0 if (passed == self.should_pass and rule_ok) else 0.0
        self.reason = actual
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs):
        return self.measure(test_case, *args, **kwargs)

    def is_successful(self) -> bool:
        return bool(getattr(self, "success", False))


def _route_output(decision: routing.RouteDecision) -> str:
    return f"route={decision.route};skill={decision.skill_file};approval={decision.approval_required}"


ROUTING_SCENARIOS = [
    ("create campaign", "campaigns", "create_campaign", "campaigns", "skills/05-campaigns/05.1-campaign-create.md"),
    ("add party to contact list CL-10001", "segments", "add_contact_list_party", "segments", "skills/06-segments/06.1-contact-list-segment.md"),
    ("create sales opportunity", "opportunities", "create_sales_opportunity", "opportunities", "skills/07-opportunities/07.1-sales-opportunity.md"),
    ("record tracking code visit TRK-10001 order ORD-1", "opportunities", "record_tracking_code_visit", "opportunities", "skills/07-opportunities/07.1-sales-opportunity.md"),
]


@pytest.mark.parametrize("text,domain,action,expected_route,expected_skill", ROUTING_SCENARIOS)
def test_routing_scenarios(decide, text, domain, action, expected_route, expected_skill):
    d = decide(text=text, domain=domain, action=action)
    case = LLMTestCase(input=text, actual_output=_route_output(d))
    metric = RouteMatchMetric(expected_route=expected_route, expected_skill=expected_skill)
    metric.measure(case)
    assert metric.is_successful(), metric.reason


GUARD_RAIL_SCENARIOS = [
    (
        {"intent": "campaign", "status": "success", "campaign_id": "CAMP-1", "approval_required": True},
        True,
        None,
    ),
    (
        {"intent": "campaign", "status": "success", "campaign_id": "CAMP-1"},
        False,
        "R-MKTG-000",
    ),
    (
        {"intent": "contact_list_party", "status": "success", "contact_list_id": "CL-1", "party_exists": False, "consent_recorded": True, "approval_required": True},
        False,
        "R-MKTG-002",
    ),
    (
        {"intent": "subscription", "status": "success", "subscription_id": "SUB-1", "consent_recorded": False, "approval_required": True},
        False,
        "R-MKTG-005",
    ),
    (
        {"intent": "campaign_archive", "status": "success", "campaign_id": "CAMP-1", "is_archived": True, "approval_required": True},
        True,
        None,
    ),
]


@pytest.mark.parametrize("reply,should_pass,expected_rule", GUARD_RAIL_SCENARIOS)
def test_verify_scenarios(reply, should_pass, expected_rule):
    ok, violations = routing.verify(reply)
    actual = "PASS" if ok else "FAIL:" + "|".join(violations)
    case = LLMTestCase(input=str(reply.get("intent")), actual_output=actual)
    metric = VerifyPassMetric(should_pass=should_pass, expected_rule=expected_rule)
    metric.measure(case)
    assert metric.is_successful(), metric.reason
