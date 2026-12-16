"""Tests for the synchronous orchestration shell in ``agent.orchestrate``.

The compiled deep agent is replaced by a recorder so these tests cover the
contract: short-circuits, the compact packet, thread config, and guard-rail
verification — not the LLM.
"""
from __future__ import annotations

import ast
import json
import unittest
from unittest.mock import patch

import support

agent = support.load_agent_module()
from systemonedecition import RouteDecision  # noqa: E402


class _Msg:
    def __init__(self, content):
        self.content = content


class RecordingAgent:
    """Minimal stand-in for the compiled LangGraph agent."""

    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def invoke(self, state, config=None, **_kwargs):
        self.calls.append({"state": state, "config": config})
        return {"messages": [_Msg(json.dumps(self.reply))]}


def decision(**kwargs):
    return RouteDecision(**kwargs)


class OrchestrateTests(unittest.TestCase):
    def test_clarify_short_circuits_before_the_agent(self):
        fake = RecordingAgent({"intent": "unused"})
        with patch.object(
            agent,
            "decide",
            return_value=decision(route="clarify", missing_fields=["has_order_id"]),
        ):
            result = agent.orchestrate("where is my order", agent=fake, thread_id="t1")

        self.assertEqual(result["status"], "clarification_needed")
        self.assertEqual(result["route"], "clarify")
        # Internal field keys are translated to user-facing labels.
        self.assertIn("sales order ID", result["user_message"])
        self.assertNotIn("has_order_id", result["user_message"])
        self.assertEqual(fake.calls, [])

    def test_escalate_short_circuits_before_the_agent(self):
        fake = RecordingAgent({"intent": "unused"})
        with patch.object(agent, "decide", return_value=decision(route="escalate")):
            result = agent.orchestrate("get me a human", agent=fake, thread_id="t1")

        self.assertEqual(result["status"], "escalated")
        self.assertEqual(fake.calls, [])

    def test_escalate_message_uses_request_context_not_routing_keys(self):
        fake = RecordingAgent({"intent": "unused"})
        route = decision(route="escalate", domain="quote", action="escalate")
        with patch.object(agent, "decide", return_value=route):
            result = agent.orchestrate("connect me to a human about my quote", agent=fake, thread_id="t1")

        message = result["user_message"]
        self.assertIn("human specialist", message)
        self.assertIn("quote", message)
        # "escalate" is the handoff, not the user's task: it is not echoed back.
        self.assertNotIn("escalate", message)
        self.assertEqual(fake.calls, [])

    def test_escalate_message_includes_action_and_domain_when_known(self):
        fake = RecordingAgent({"intent": "unused"})
        route = decision(route="escalate", domain="finance", action="cancel")
        with patch.object(agent, "decide", return_value=route):
            result = agent.orchestrate("escalate this invoice cancellation", agent=fake, thread_id="t1")

        message = result["user_message"]
        self.assertIn("cancel", message)
        self.assertIn("invoice/finance", message)
        self.assertEqual(fake.calls, [])

    def test_dispatch_sends_a_compact_packet_with_thread_config(self):
        fake = RecordingAgent({"intent": "invoice", "amount": 42})
        route = decision(
            route="finance",
            skill_file="skills/references/08-invoice.md",
            approval_required=True,
        )
        with patch.object(agent, "decide", return_value=route):
            result = agent.orchestrate(
                "issue the invoice",
                memory_digest="DIGEST-1",
                agent=fake,
                thread_id="user:7:o2c",
            )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["route"], "finance")
        self.assertEqual(result["reply"]["intent"], "invoice")

        call = fake.calls[0]
        self.assertEqual(call["config"], {"configurable": {"thread_id": "user:7:o2c"}})
        self.assertEqual(call["state"]["memory_digest"], "DIGEST-1")
        self.assertEqual(call["state"]["route"], "finance")

        packet_text = call["state"]["messages"][0]["content"]
        packet = ast.literal_eval(packet_text)
        self.assertEqual(packet["goal"], "issue the invoice")
        self.assertEqual(packet["skill_file"], "skills/references/08-invoice.md")
        self.assertTrue(packet["approval_required"])
        # Only the packet crosses the boundary, never the chat transcript.
        self.assertNotIn("memory_digest", packet_text)

    def test_guard_rail_violation_is_returned_as_error(self):
        fake = RecordingAgent({"intent": "invoice", "amount": -5})
        with patch.object(agent, "decide", return_value=decision(route="finance")):
            result = agent.orchestrate("invoice it", agent=fake, thread_id="t1")

        self.assertEqual(result["status"], "error")
        self.assertIn("R-ORD-005: negative invoice amount", result["violations"])
        self.assertEqual(result["raw_reply"]["amount"], -5)

    def test_extract_reply_skips_non_json_messages(self):
        result = agent._extract_reply(
            {"messages": [_Msg("plain text"), _Msg('{"intent": "ship"}')]}
        )
        self.assertEqual(result, {"intent": "ship"})

    def test_extract_reply_returns_empty_when_no_json(self):
        self.assertEqual(agent._extract_reply({"messages": [_Msg("nope")]}), {})
        self.assertEqual(agent._extract_reply({}), {})


if __name__ == "__main__":
    unittest.main()
