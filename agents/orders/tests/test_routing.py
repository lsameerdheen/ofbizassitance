"""Deterministic tests for the orders-domain Jev routing policy.

``decide`` turns one System One answer map into a ``RouteDecision``. The
network call is replaced with a crafted response, so every branch is covered
without System One, Redis, Qdrant, OFBiz or an LLM.
"""
from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    "domain,skill",
    [
        ("quote", "skills/references/05.2-quote-convert.md"),
        ("fulfilment", None),
        ("finance", None),
    ],
)
def test_each_domain_routes_to_itself(decide, domain, skill):
    decision = decide(domain=domain, action="read")
    assert decision.route == domain
    if skill:
        assert decision.skill_file == skill
    else:
        assert decision.skill_file


def test_missing_required_id_forces_clarification(decide):
    decision = decide(domain="fulfilment", action="read", nouls={"has_order_id": 0.05})
    assert decision.route == "clarify"
    assert decision.missing_fields == ["has_order_id"]


def test_human_request_escalates(decide):
    decision = decide(nouls={"wants_human": 0.90})
    assert decision.route == "escalate"
    assert decision.level == "super"
    assert decision.priority == "urgent"


def test_policy_exception_escalates(decide):
    decision = decide(nouls={"policy_exception": 0.75})
    assert decision.route == "escalate"


def test_low_domain_confidence_falls_back_to_router(decide):
    decision = decide(domain="finance", action="read", domain_confidence=0.40)
    assert decision.route == "router"
    assert decision.skill_file == "skills/SKILL.md"


def test_amount_sensitive_write_needs_approval(decide):
    decision = decide(
        domain="finance",
        action="create",
        nouls={"is_write_operation": 0.90, "amount_sensitive": 0.80},
    )
    assert decision.route == "finance"
    assert decision.level == "super"
    assert decision.approval_required is True


def test_read_is_not_amount_sensitive(decide):
    decision = decide(domain="finance", action="read")
    assert decision.approval_required is False
