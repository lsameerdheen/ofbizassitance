import json
import os
import unittest
from unittest.mock import AsyncMock, patch

# make imports local-friendly
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from assistant.ofbizassistant import app, _safe_decide, controller
from assistant.systemonedecision import RouteDecision


class TestAssistantAuth(unittest.TestCase):
    def test_auth_forwards_to_ofbiz(self):
        client = TestClient(app)
        with patch("assistant.ofbizassistant.GenerateToken", new=AsyncMock(return_value={
            "statusCode": 200, "accesstoken": "tok", "refreshtoken": "rtok", "authendicated": "True"
        })):
            r = client.post("/auth", headers={"Authorization": "Basic YWRtaW46b2ZiaXo="})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["response"]["accesstoken"], "tok")
        self.assertEqual(body["response"]["refreshtoken"], "rtok")

    def test_validate_and_refresh(self):
        client = TestClient(app)
        with patch("assistant.ofbizassistant.ValidateToken", new=AsyncMock(return_value={"statusCode": 200, "valid": True})):
            v = client.post("/validateToken", headers={"ofbiztoken": "tok"})
        self.assertEqual(v.status_code, 200)
        self.assertTrue(v.json()["valid"])
        with patch("assistant.ofbizassistant.RefreshToken", new=AsyncMock(return_value={"statusCode": 200, "accesstoken": "new", "refreshtoken": "rt2"})):
            r = client.post("/refresh", headers={"refreshtoken": "rtok"}, json={"message": "", "user_id": "u"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["response"]["accesstoken"], "new")


class TestDecisionAndController(unittest.TestCase):
    def test_safe_decide_fallback_detects_angry_delay(self):
        with patch("assistant.ofbizassistant.decide", side_effect=ConnectionError("system one offline")):
            d = _safe_decide("I am deeply disappointed with the shipment delay for order #10024. I might cancel the entire contract.")
        self.assertTrue(d.needs_human or d.route == "escalate")
        self.assertEqual(d.domain, "fulfilment")

    def test_safe_decide_fallback_word_boundaries(self):
        # "disappointed" contains "ap" and "parts" contains "ar"; neither is finance.
        with patch("assistant.ofbizassistant.decide", side_effect=ConnectionError("system one offline")):
            d = _safe_decide("I am deeply disappointed with the delay. Can replacement parts be expedited or cancel the order?")
        self.assertEqual(d.domain, "fulfilment")
        # Explicit AR/AP query is finance even with "pending" or order mentions.
        with patch("assistant.ofbizassistant.decide", side_effect=ConnectionError("system one offline")):
            d2 = _safe_decide("List pending ARs and APs")
        self.assertEqual(d2.domain, "finance")

    def test_controller_escalates_and_creates_email(self):
        decision = RouteDecision(route="escalate", needs_human=True, domain="fulfilment", action="escalate", priority="urgent",
                                 confidence=0.9, sentiment={"emotional_intensity": 0.9}, scores={"urgency": 0.9})
        async def run():
            return await controller(user_text="angry delay", decision=decision, token=None, user_id="admin", session_id="s1")
        import asyncio
        res = asyncio.run(run())
        self.assertEqual(res["status"], "escalated")
        self.assertIn("action_id", res)
        self.assertTrue(os.path.exists(res["handoff"]["delivery"]["path"]))

    def test_controller_clarify(self):
        decision = RouteDecision(route="clarify", domain="fulfilment", action="read", missing_fields=["has_order_id"], user_message="Need order id")
        import asyncio
        res = asyncio.run(controller(user_text="check order", decision=decision, token=None, user_id="admin", session_id="s1"))
        self.assertEqual(res["status"], "clarification_needed")


class TestChatFlow(unittest.TestCase):
    def test_chat_escalation_scenario(self):
        client = TestClient(app)
        angry = "I am deeply disappointed with the shipment delay for order #10024. Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. I just want to know if my replacement parts can be expedited, although if that is impossible, I might have to cancel the entire contract entirely. Please advise immediately."
        escalated = RouteDecision(route="escalate", needs_human=True, domain="fulfilment", action="escalate",
                                  priority="urgent", confidence=0.92,
                                  sentiment={"emotional_intensity": 0.9, "wants_human": False, "prior_failure": False},
                                  scores={"urgency": 0.9, "ambiguity": 0.2, "complexity": 0.6},
                                  user_message="This request needs human handling.")
        with patch("assistant.ofbizassistant.ValidateToken", new=AsyncMock(return_value={"statusCode":200,"valid":True})), \
             patch("assistant.ofbizassistant._safe_decide", return_value=escalated):
            r = client.post("/chat", headers={"ofbiztoken": "tok"}, json={"message": angry, "user_id": "admin", "session_id": "sess1"})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["result"]["status"], "escalated")
        self.assertIn("action_id", body["result"])
        self.assertEqual(body["decision"]["domain"], "fulfilment")

    def test_chat_pending_action_resume(self):
        client = TestClient(app)
        escalated = RouteDecision(route="escalate", needs_human=True, domain="fulfilment", action="escalate",
                                  priority="urgent", confidence=0.9, sentiment={"emotional_intensity": 0.9}, scores={"urgency": 0.9})
        with patch("assistant.ofbizassistant.ValidateToken", new=AsyncMock(return_value={"statusCode":200,"valid":True})), \
             patch("assistant.ofbizassistant._safe_decide", return_value=escalated):
            r = client.post("/chat", headers={"ofbiztoken": "tok"}, json={"message": "angry delay", "user_id": "admin"})
        action_id = r.json()["result"]["action_id"]
        with patch("assistant.ofbizassistant.ValidateToken", new=AsyncMock(return_value={"statusCode":200,"valid":True})):
            r2 = client.post("/chat", headers={"ofbiztoken": "tok"}, json={"message": "Please proceed with expedited replacement.", "user_id": "admin", "action_id": action_id})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["result"]["status"], "awaiting_human_or_user")


if __name__ == "__main__":
    unittest.main()
