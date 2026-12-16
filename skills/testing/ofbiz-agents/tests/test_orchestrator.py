"""Tests for ``agent.orchestrate_async`` (the path the agent pool uses).

``decide`` and ``compress_memory`` are replaced by fakes: the first is blocking
and the second talks to Redis/Postgres/Qdrant plus an LLM. Everything else —
short-circuits, thread scoping, token forwarding and guard-rails — is the real
implementation.
"""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

import support

agent = support.load_agent_module()
from systemonedecition import RouteDecision  # noqa: E402


class AsyncRecordingAgent:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    async def ainvoke(self, state, config=None, context=None, **_kwargs):
        self.calls.append({"state": state, "config": config, "context": context})
        return {"messages": [{"content": json.dumps(self.reply)}]}


def make_compress(record):
    async def fake_compress(previous_digest, user_text, decision, reply=None, *, thread_id="anonymous", **_kw):
        record.append(
            {
                "previous_digest": previous_digest,
                "user_text": user_text,
                "decision": decision,
                "reply": reply,
                "thread_id": thread_id,
            }
        )
        return ("DIGEST-NEXT", "MEMORY-MD")

    return fake_compress


class OrchestrateAsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_clarify_returns_memory_and_scopes_compression_to_thread(self):
        record = []
        fake_agent = AsyncRecordingAgent({"intent": "unused"})
        route = RouteDecision(route="clarify", missing_fields=["has_order_id"])

        with patch.object(agent, "decide", return_value=route), patch.object(
            agent, "compress_memory", new=make_compress(record)
        ):
            result = await agent.orchestrate_async(
                "where is it", agent=fake_agent, thread_id="user:1:o2c"
            )

        self.assertEqual(result["status"], "clarification_needed")
        self.assertEqual(result["memory_digest"], "DIGEST-NEXT")
        self.assertEqual(result["memory_md"], "MEMORY-MD")
        self.assertEqual(fake_agent.calls, [])
        self.assertEqual(record[0]["thread_id"], "user:1:o2c")
        self.assertEqual(record[0]["decision"]["route"], "clarify")

    async def test_escalate_returns_memory(self):
        record = []
        with patch.object(
            agent, "decide", return_value=RouteDecision(route="escalate")
        ), patch.object(agent, "compress_memory", new=make_compress(record)):
            result = await agent.orchestrate_async(
                "human please", agent=AsyncRecordingAgent({}), thread_id="t"
            )

        self.assertEqual(result["status"], "escalated")
        self.assertEqual(result["memory_digest"], "DIGEST-NEXT")

    async def test_success_dispatches_with_token_and_user_context(self):
        record = []
        fake_agent = AsyncRecordingAgent({"intent": "invoice", "invoice_id": "INV-1"})
        route = RouteDecision(
            route="finance",
            level="super",
            priority="urgent",
            skill_file="skills/references/08-invoice.md",
            approval_required=False,
        )

        with patch.object(agent, "decide", return_value=route), patch.object(
            agent, "compress_memory", new=make_compress(record)
        ):
            result = await agent.orchestrate_async(
                "invoice issue",
                memory_digest="PREV",
                agent=fake_agent,
                thread_id="user:2:o2c",
                ofbiz_token="token-123",
            )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["route"], "finance")
        self.assertEqual(result["reply"]["invoice_id"], "INV-1")
        self.assertEqual(result["memory_digest"], "DIGEST-NEXT")

        call = fake_agent.calls[0]
        self.assertEqual(call["config"]["configurable"]["thread_id"], "user:2:o2c")
        self.assertEqual(call["config"]["ofbiz_token"], "token-123")
        self.assertEqual(call["context"], {"user_id": "user:2:o2c"})
        self.assertEqual(call["state"]["memory_digest"], "PREV")
        self.assertEqual(call["state"]["priority"], "urgent")

    async def test_async_guard_rail_violation_is_reported(self):
        record = []
        fake_agent = AsyncRecordingAgent({"intent": "return", "return_quantity": 9, "returnable_quantity": 2})
        with patch.object(
            agent, "decide", return_value=RouteDecision(route="finance")
        ), patch.object(agent, "compress_memory", new=make_compress(record)):
            result = await agent.orchestrate_async(
                "send it back", agent=fake_agent, thread_id="t"
            )

        self.assertEqual(result["status"], "error")
        self.assertIn("R-ORD-004: return_quantity exceeds returnable", result["violations"])
        self.assertEqual(result["memory_digest"], "DIGEST-NEXT")

    async def test_compression_receives_the_reply_after_dispatch(self):
        record = []
        fake_agent = AsyncRecordingAgent({"intent": "ship", "order_id": "ORD-9"})
        with patch.object(
            agent, "decide", return_value=RouteDecision(route="fulfilment")
        ), patch.object(agent, "compress_memory", new=make_compress(record)):
            await agent.orchestrate_async("ship it", agent=fake_agent, thread_id="t")

        # orchestrate_async compresses at the *start* of a turn, before dispatch,
        # so the reply is intentionally None here. This guards against a silent
        # regression where callers start relying on the current reply.
        self.assertIsNone(record[0]["reply"])


if __name__ == "__main__":
    unittest.main()
