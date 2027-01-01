import tempfile
import unittest
from pathlib import Path

from assistant.enterprise import (
    ConfirmationStore,
    MetricsStore,
    TicketStore,
    build_alerts,
    build_audit,
    needs_confirmation,
    normalize_role,
    redact_payload,
    role_allows_domain,
    role_allows_write,
    extract_document_fields,
    enrich_message_with_document,
    format_alerts_reply,
)


class TestEnterprisePolicies(unittest.TestCase):
    def test_roles_and_scoping(self):
        self.assertEqual(normalize_role("admin"), "admin")
        self.assertEqual(normalize_role(None, "admin"), "admin")
        self.assertEqual(normalize_role(None, "alice"), "viewer")
        self.assertTrue(role_allows_domain("guest", "product"))
        self.assertFalse(role_allows_domain("guest", "accounting"))
        self.assertTrue(role_allows_write("operator"))
        self.assertFalse(role_allows_write("viewer"))

    def test_redaction_levels(self):
        payload = {"grandTotal": 50.85, "email": "a@example.com", "orderId": "DEMO10090"}
        admin = redact_payload(payload, "none")
        self.assertEqual(admin["grandTotal"], 50.85)
        viewer = redact_payload(payload, "sensitive")
        self.assertEqual(viewer["grandTotal"], "***")
        self.assertEqual(viewer["email"], "***")
        self.assertEqual(viewer["orderId"], "DEMO10090")
        self.assertEqual(redact_payload("USD 15.99 to a@example.com", "sensitive"), "USD *** to ***@***")

    def test_confirmation_intent_vs_advice(self):
        self.assertEqual(needs_confirmation("Cancel order DEMO10090", role="operator", require_write_confirmation=False), "high")
        self.assertIsNone(
            needs_confirmation("determine whether the order should be cancelled", role="admin", require_write_confirmation=False)
        )
        self.assertIsNone(
            needs_confirmation("I might have to cancel the entire contract entirely", role="admin", require_write_confirmation=False)
        )
        self.assertIsNone(needs_confirmation("cancel order DEMO10090", role="viewer", require_write_confirmation=False))
        self.assertEqual(
            needs_confirmation("create a new sales order", role="admin", require_write_confirmation=True), "normal"
        )
        self.assertIsNone(
            needs_confirmation("list sales orders", role="admin", require_write_confirmation=True)
        )

    def test_confirmation_store(self):
        store = ConfirmationStore()
        spec = store.create(query="delete invoice demo10001", domain="accounting", decision={"action": "delete"}, risk="high", fields=["demo10001"])
        self.assertTrue(spec["confirmation_id"].startswith("confirm_"))
        self.assertEqual(store.get(spec["confirmation_id"])["query"], "delete invoice demo10001")
        popped = store.pop(spec["confirmation_id"])
        self.assertEqual(popped["query"], "delete invoice demo10001")
        self.assertIsNone(store.get(spec["confirmation_id"]))

    def test_document_extraction(self):
        fields = extract_document_fields([{
            "name": "po.txt", "type": "text/plain", "size": 80,
            "text": "Purchase Order: Order ID WSCO10005, Product GZ-1000, quantity 3, price USD 15.99, contact buyer@demo.com",
        }])
        self.assertEqual(fields["orderId"], "WSCO10005")
        self.assertEqual(fields["productId"], "GZ-1000")
        self.assertEqual(fields["quantity"], "3")
        self.assertEqual(fields["email"], "buyer@demo.com")
        self.assertIn("orderId=WSCO10005", enrich_message_with_document("create an order", fields))

    def test_alerts_and_audit(self):
        alerts = build_alerts(
            shipments=[{"shipmentId": "9998", "statusId": "SHIPMENT_INPUT", "primaryOrderId": "DEMO10090"}],
            invoices=[{"invoiceId": "demo10001", "statusId": "READY", "dueDate": "2026-01-01"}],
            inventory=[{"inventoryItemId": "inv1", "productId": "GZ-1000", "availableToPromiseTotal": 0}],
        )
        self.assertEqual(len(alerts), 3)
        self.assertEqual(alerts[-1]["severity"], "critical")
        self.assertIn("9998", format_alerts_reply(alerts))
        audit = build_audit(
            request_id="r1", user_id="admin", role="admin", domain="shipment", routed_to="http://shipment:8092/chat",
            decision={"priority": "urgent", "confidence": 0.9},
            result={"ofbiz_operations": [{"service": "performFindList"}], "shipmentId": "9998"},
            reply_text="Shipment 9998 for DEMO10090", latency_ms=42,
        )
        self.assertEqual(audit["services"], ["performFindList"])
        self.assertIn("shipmentId=9998", audit["evidence"])
        self.assertIn("DEMO10090", audit["evidence"])

    def test_ticket_and_metrics_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            tickets = TicketStore(Path(tmp) / "tickets.json")
            t = tickets.create(user_id="admin", domain="shipment", priority="urgent", summary="angry delay", action_id="a1", outbox_path=None)
            self.assertEqual(tickets.list()[0]["ticket_id"], t["ticket_id"])
            updated = tickets.update(t["ticket_id"], "in_progress", "agent took over")
            self.assertEqual(updated["status"], "in_progress")
            metrics = MetricsStore(Path(tmp) / "metrics.json")
            metrics.record_request(domain="orders", role="admin", attachments=1)
            metrics.record_feedback("up", "grounded answer")
            metrics.record_usage("command:alerts")
            metrics.record_confirmation("previewed")
            summary = MetricsStore(Path(tmp) / "metrics.json").summary()
            self.assertEqual(summary["requests"], 1)
            self.assertEqual(summary["feedback"]["positive"], 1)
            self.assertEqual(summary["usage"]["command:alerts"], 1)
            self.assertEqual(summary["confirmations"]["previewed"], 1)


if __name__ == "__main__":
    unittest.main()
