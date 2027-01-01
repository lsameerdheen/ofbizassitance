import tempfile
import unittest
from pathlib import Path

from assistant.enterprise_ops import EnterpriseOps, ACCESSIBILITY_PRESETS


class TestEnterpriseOps(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ops = EnterpriseOps(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_role_aware_buttons_and_prompts(self):
        guest = self.ops.predefined_buttons("guest")
        admin = self.ops.predefined_buttons("admin")
        self.assertTrue(all(b["operation"] == "read" for b in guest))
        self.assertGreater(len(admin), len(guest))
        self.assertTrue(any(p["id"] == "p_bulk" for p in self.ops.prompt_library("admin")))
        self.assertFalse(any(p["id"] == "p_bulk" for p in self.ops.prompt_library("viewer")))
        self.assertIn("list sales invoices", self.ops.suggestions("viewer"))
        matched = self.ops.suggestions("admin", "shipment")
        self.assertTrue(matched and all("shipment" in q.lower() for q in matched))

    def test_alert_rules_notifications_and_schedules(self):
        rule = self.ops.add_alert_rule(name="Low stock", category="inventory", severity="critical",
                                       threshold=1, role="admin", user_id="admin")
        alerts = [{"id": "a1", "category": "inventory", "severity": "critical", "title": "Low ATP", "recordId": "GZ-2644"}]
        emitted = self.ops.evaluate_alert_rules(alerts)
        self.assertEqual(len(emitted), 1)
        self.assertEqual(emitted[0]["rule_id"], rule["id"])
        sched = self.ops.add_schedule(query="check inventory", interval_minutes=5, delivery="outbox",
                                      role="admin", user_id="admin")
        self.assertEqual(sched["interval_minutes"], 5)
        self.assertEqual(self.ops.state.snapshot()["schedules"][0]["id"], sched["id"])

    def test_templates_and_translation_preserve_ids(self):
        tpl = self.ops.add_template(name="Shipment", query="Show shipment {{orderId}}", role="admin", user_id="admin")
        self.assertEqual(tpl["parameters"], ["orderId"])
        self.assertEqual(self.ops.list_templates("admin")[0]["id"], tpl["id"])
        text, lang = self.ops.translate_reply("Sales Orders for DEMO10090 are Approved", "es")
        self.assertEqual(lang, "es")
        self.assertIn("DEMO10090", text)
        self.assertIn("Pedidos de venta", text)

    def test_bulk_limits_rollback_and_delegation(self):
        denied = self.ops.bulk_preview(operation="approve", ids=["DEMO10001"], role="viewer", user_id="alice")
        self.assertEqual(denied["status"], "access_denied")
        limited = self.ops.bulk_preview(operation="approve", ids=[f"DEMO{i}" for i in range(1, 6)],
                                        role="manager", user_id="manager", domain="accounting")
        # manager max_bulk is 50, so 5 is allowed
        self.assertEqual(limited["status"], "preview")
        job = limited["job"]
        self.assertEqual(job["count"], 5)
        delegation = self.ops.delegate(ticket_id="OFC-1", to_user="alice", due_hours=4,
                                       role="admin", user_id="admin")
        self.assertEqual(delegation["status"], "success")
        self.assertEqual(self.ops.sla_status()["open"], 1)

    def test_lineage_anomalies_comparison_export_and_action_log(self):
        lineage = self.ops.build_lineage(request_id="r1", query="orders DEMO10090", role="admin",
                                         domain="orders", routed_to="http://orders:8089/chat",
                                         decision={"priority": "normal", "confidence": 0.9},
                                         result={"salesOrders": [{"orderId": "DEMO10090"}]},
                                         reply_text="Order DEMO10090 is approved")
        self.assertIn("DEMO10090", lineage["record_ids"])
        self.assertEqual(len(lineage["steps"]), 6)
        alerts = [{"id": "x", "category": "inventory", "severity": "critical", "title": "Low ATP", "detail": "GZ-1000", "recordId": "GZ-1000"}]
        items = self.ops.detect_anomalies(alerts, role="admin", user_id="admin")
        self.assertEqual(len(items), 1)
        reviewed = self.ops.review_anomaly(items[0]["id"], "acknowledged", "admin", "admin")
        self.assertEqual(reviewed["status"], "acknowledged")
        cmp = self.ops.comparison(left="DEMO10090", right="DEMO10091", role="admin", user_id="admin")
        self.assertEqual(cmp["left_ids"], ["DEMO10090"])
        exp = self.ops.governed_export(content="orderId,status\nDEMO10090,APPROVED\n",
                                       filename="orders.csv", role="admin", user_id="admin", request_id="r1")
        self.assertTrue(exp["export_record"]["watermarked"])
        self.assertIn("INTERNAL USE ONLY", exp["content"])
        self.assertGreater(len(self.ops.action_log("admin")), 3)
        self.assertEqual(self.ops.connectors("viewer")["status"], "access_denied")
        self.assertEqual(self.ops.connectors("admin")["status"], "success")
        self.assertIn("low_vision", ACCESSIBILITY_PRESETS)
        flags = self.ops.guardrails("Cancel order DEMO10090 costs USD 50.85", "admin")
        self.assertTrue(any(f["type"] == "financial" for f in flags))
        self.assertTrue(any(f["type"] == "irreversible" for f in flags))


if __name__ == "__main__":
    unittest.main()
