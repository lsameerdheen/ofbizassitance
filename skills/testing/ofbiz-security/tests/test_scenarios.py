"""Deterministic DeepEval-style scenarios for the security agent.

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
    ("create user login", "identity", "create", "identity", "skills/05-identity/05.1-user-login-create.md"),
    ("assign security group", "access", "assign", "access", "skills/06-access/06.1-user-security-group.md"),
    ("audit login history", "access", "read", "access", "skills/06-access/06.1-user-security-group.md"),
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
        {"intent": "user_login", "status": "success", "user_login_id": "UL1001", "approval_required": True},
        True,
        None,
    ),
    (
        {"intent": "user_login", "status": "success", "user_login_id": "UL1001"},
        False,
        "R-SEC-000",
    ),
    (
        {"intent": "user_login", "status": "success", "user_login_id": "UL1001", "approval_required": True, "current_password": "hunter2"},
        False,
        "R-SEC-CRED",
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
