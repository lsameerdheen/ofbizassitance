"""Deterministic tests for the System One routing policy.

``decide`` turns one Jev response into a ``RouteDecision``. The network call is
replaced with a crafted answer map so every branch of the policy is exercised
without System One, Redis, Postgres or an LLM.
"""
from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import support

support.bootstrap_env()
support.bootstrap_path()

import systemonedecition as routing  # noqa: E402  (path configured above)


def decide(**overrides):
    """Run ``decide`` against a synthetic Jev response; silence its debug prints."""
    result = support.make_jev_response(**overrides)
    with patch.object(routing, "processRequest", return_value=result), redirect_stdout(io.StringIO()):
        return routing.decide("synthetic request", "")


class RoutingPolicyTests(unittest.TestCase):
    def test_quote_read_with_quote_id_routes_to_quote(self):
        decision = decide(domain="quote", action="read")
        self.assertEqual(decision.route, "quote")
        self.assertEqual(decision.skill_file, "skills/references/05.2-quote-convert.md")
        self.assertEqual(decision.level, "simple")
        self.assertEqual(decision.priority, "normal")
        self.assertFalse(decision.approval_required)

    def test_each_domain_routes_to_itself(self):
        for domain in ("quote", "fulfilment", "finance"):
            with self.subTest(domain=domain):
                decision = decide(domain=domain, action="read")
                self.assertEqual(decision.route, domain)
                self.assertTrue(decision.skill_file)

    def test_missing_required_id_forces_clarification(self):
        decision = decide(
            domain="fulfilment",
            action="read",
            nouls={"has_order_id": 0.05},
        )
        self.assertEqual(decision.route, "clarify")
        self.assertEqual(decision.missing_fields, ["has_order_id"])

    def test_high_ambiguity_asks_for_domain_and_action(self):
        decision = decide(
            domain="finance",
            action="",
            domain_confidence=0.40,
            scores={"ambiguity": 0.80},
        )
        self.assertEqual(decision.route, "clarify")
        self.assertEqual(decision.missing_fields, ["domain", "action_verb"])

    def test_high_ambiguity_with_resolved_context_asks_no_internal_keys(self):
        decision = decide(
            domain="finance",
            action="read",
            scores={"ambiguity": 0.80},
        )
        self.assertEqual(decision.route, "clarify")
        # Domain/action were resolved, so they are not asked for again.
        self.assertEqual(decision.missing_fields, [])
        self.assertEqual(decision.domain, "finance")
        self.assertEqual(decision.action, "read")

    def test_human_request_escalates(self):
        decision = decide(nouls={"wants_human": 0.90})
        self.assertEqual(decision.route, "escalate")
        self.assertEqual(decision.level, "super")
        self.assertEqual(decision.priority, "urgent")

    def test_policy_exception_escalates(self):
        decision = decide(nouls={"policy_exception": 0.75})
        self.assertEqual(decision.route, "escalate")

    def test_low_domain_confidence_falls_back_to_router(self):
        decision = decide(domain="finance", action="read", domain_confidence=0.40)
        self.assertEqual(decision.route, "router")
        self.assertEqual(decision.skill_file, "skills/SKILL.md")

    def test_amount_sensitive_write_is_super_and_needs_approval(self):
        decision = decide(
            domain="finance",
            action="create",
            nouls={"is_write_operation": 0.90, "amount_sensitive": 0.80},
        )
        self.assertEqual(decision.route, "finance")
        self.assertEqual(decision.level, "super")
        self.assertTrue(decision.approval_required)

    def test_retried_write_needs_approval_without_money(self):
        decision = decide(
            domain="finance",
            action="create",
            nouls={"is_write_operation": 0.90, "prior_failure": 0.90},
        )
        self.assertTrue(decision.approval_required)

    def test_emotional_language_marks_priority_urgent(self):
        decision = decide(scores={"emotional_intensity": 0.90})
        self.assertEqual(decision.priority, "urgent")

    def test_urgency_marks_priority_urgent(self):
        decision = decide(scores={"urgency": 0.90})
        self.assertEqual(decision.priority, "urgent")


class ReplyVerifierTests(unittest.TestCase):
    def test_accepts_valid_reply(self):
        ok, violations = routing.verify({"intent": "invoice", "amount": 10})
        self.assertTrue(ok)
        self.assertEqual(violations, [])

    def test_flags_negative_invoice_amount(self):
        ok, violations = routing.verify({"intent": "invoice", "amount": -1})
        self.assertFalse(ok)
        self.assertIn("R-ORD-005: negative invoice amount", violations)

    def test_flags_return_above_returnable_quantity(self):
        ok, violations = routing.verify(
            {"intent": "return", "return_quantity": 5, "returnable_quantity": 3}
        )
        self.assertFalse(ok)
        self.assertIn("R-ORD-004: return_quantity exceeds returnable", violations)

    def test_flags_missing_intent(self):
        ok, violations = routing.verify({"amount": 1})
        self.assertFalse(ok)
        self.assertIn("missing intent", violations)

    def test_flags_non_object_reply(self):
        ok, violations = routing.verify("not json")
        self.assertFalse(ok)
        self.assertEqual(violations, ["reply is not an object"])


if __name__ == "__main__":
    unittest.main()
