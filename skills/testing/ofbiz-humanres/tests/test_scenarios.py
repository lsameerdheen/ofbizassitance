"""Deterministic DeepEval-style scenarios for the humanres agent.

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
        route_ok = f"route={self.expected_route}" in actual
        skill_ok = True
        if self.expected_skill:
            skill_ok = f"skill={self.expected_skill}" in actual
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
        actual = test_case.actual_output or ""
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
    ("create employment record", "employment", "create", "employment", "skills/05-employment/05.1-employment-create.md"),
    ("create performance review", "performance", "create", "performance", "skills/06-performance/06.1-perf-review.md"),
    ("request employee leave", "leave", "create", "leave", "skills/07-leave/07.1-leave-request.md"),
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
        {"intent": "pay_history", "status": "success", "party_id": "E10000", "amount": 1000, "pay_grade_id": "PG-100", "approval_required": True},
        True,
        None,
    ),
    (
        {"intent": "pay_history", "status": "success", "party_id": "E10000", "amount": 1000, "pay_grade_id": "PG-100"},
        False,
        "R-HR-000",
    ),
    (
        {"intent": "employment", "status": "success"},
        False,
        "party_id is required",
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
