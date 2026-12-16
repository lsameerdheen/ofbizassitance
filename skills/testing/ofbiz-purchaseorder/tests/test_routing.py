"""Deterministic tests for the P2P routing policy (``decide``)."""
from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import support

support.bootstrap_path()

import systemonedecition as routing  # noqa: E402


def decide(**overrides):
    result = support.make_jev_response(**overrides)
    with patch.object(routing, "processRequest", return_value=result), redirect_stdout(io.StringIO()):
        return routing.decide("synthetic P2P request", "")


class RoutingPolicyTests(unittest.TestCase):
    def test_requisition_routes_to_requisition_skill(self):
        d = decide(domain="requisition", action="create")
        self.assertEqual(d.route, "requisition")
        self.assertEqual(d.skill_file, "skills/05-requisition/05.1-requisition-create.md")

    def test_each_domain_routes_to_itself(self):
        expected = {
            "requisition": "skills/05-requisition/05.1-requisition-create.md",
            "purchasing": "skills/06-purchase-order/06.2-po-create.md",
            "receiving": "skills/07-receiving/07.1-goods-receipt.md",
            "payables": "skills/08-payables/08.1-vendor-invoice.md",
        }
        for domain, skill in expected.items():
            with self.subTest(domain=domain):
                d = decide(domain=domain, action="read")
                self.assertEqual(d.route, domain)
                self.assertEqual(d.skill_file, skill)

    def test_missing_po_id_forces_clarification(self):
        d = decide(domain="purchasing", action="read", nouls={"has_po_id": 0.05})
        self.assertEqual(d.route, "clarify")
        self.assertEqual(d.missing_fields, ["has_po_id"])

    def test_debit_memo_may_be_identified_by_invoice_only(self):
        d = decide(domain="payables", action="create", nouls={"has_po_id": 0.05})
        self.assertEqual(d.route, "payables")

    def test_rtv_may_be_identified_by_receipt_only(self):
        d = decide(domain="receiving", action="return", nouls={"has_po_id": 0.05})
        self.assertEqual(d.route, "receiving")

    def test_high_ambiguity_asks_for_domain_and_action(self):
        d = decide(domain="payables", action="", domain_confidence=0.40,
                   scores={"ambiguity": 0.80})
        self.assertEqual(d.route, "clarify")
        self.assertEqual(d.missing_fields, ["domain", "action_verb"])

    def test_human_request_escalates(self):
        d = decide(nouls={"wants_human": 0.90})
        self.assertEqual(d.route, "escalate")
        self.assertEqual(d.priority, "urgent")

    def test_policy_exception_escalates(self):
        d = decide(nouls={"policy_exception": 0.75})
        self.assertEqual(d.route, "escalate")

    def test_low_domain_confidence_falls_back_to_router(self):
        d = decide(domain="payables", action="read", domain_confidence=0.40)
        self.assertEqual(d.route, "router")
        self.assertEqual(d.skill_file, "skills/SKILL.md")

    def test_receiving_write_requires_approval(self):
        d = decide(domain="receiving", action="receive",
                   nouls={"is_write_operation": 0.95})
        self.assertTrue(d.approval_required)

    def test_amount_sensitive_write_requires_approval(self):
        d = decide(domain="purchasing", action="create",
                   nouls={"is_write_operation": 0.95, "amount_sensitive": 0.95})
        self.assertTrue(d.approval_required)

    def test_plain_read_does_not_require_approval(self):
        d = decide(domain="purchasing", action="read")
        self.assertFalse(d.approval_required)


if __name__ == "__main__":
    unittest.main()
