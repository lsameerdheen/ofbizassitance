"""Offline tests for the three-tier memory digest.

No Redis, Postgres, Qdrant or LLM: tier writes and the projection file are
patched, and ``compress_memory`` is driven by a fake model.
"""
from __future__ import annotations

import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import support

support.bootstrap_env()
support.bootstrap_path()

import memorycompress as mem  # noqa: E402


class FakeModel:
    def __init__(self, content="{}", fail=False):
        self.content = content
        self.fail = fail
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        if self.fail:
            raise RuntimeError("model offline")
        return SimpleNamespace(content=self.content)


class RegexIdTests(unittest.TestCase):
    def test_extracts_and_deduplicates_every_id_family(self):
        ids = mem._regex_ids(
            "ORD-1001, SO-2002, QTE-3003, QUO-3004, INV-4004, INVOICE-4005, "
            "RMA-5005, RET-5006 and ORD-1001 again"
        )
        self.assertEqual(ids["open_order_ids"], ["ORD-1001", "SO-2002"])
        self.assertEqual(ids["open_quote_ids"], ["QTE-3003", "QUO-3004"])
        self.assertEqual(ids["open_invoice_ids"], ["INV-4004", "INVOICE-4005"])
        self.assertEqual(ids["open_return_ids"], ["RMA-5005", "RET-5006"])

    def test_ignores_short_or_unprefixed_numbers(self):
        ids = mem._regex_ids("order 12, ticket 999999, invoice ABC-1")
        self.assertEqual(ids["open_order_ids"], [])
        self.assertEqual(ids["open_invoice_ids"], [])


class DigestSchemaTests(unittest.TestCase):
    def test_round_trips_through_json(self):
        digest = mem.MemoryDigest(
            thread_id="t1",
            last_route="finance",
            open_order_ids=[mem.TrackedId("ORD-1", 1, 2)],
            turn_count=2,
            version=3,
        )
        restored = mem.MemoryDigest.from_json(digest.to_json())
        self.assertEqual(restored.thread_id, "t1")
        self.assertEqual(restored.last_route, "finance")
        self.assertEqual(restored.open_order_ids, [mem.TrackedId("ORD-1", 1, 2)])
        self.assertEqual(restored.turn_count, 2)
        self.assertEqual(restored.version, 3)

    def test_invalid_json_returns_an_empty_digest(self):
        self.assertEqual(mem.MemoryDigest.from_json("{not json"), mem.MemoryDigest())

    def test_prune_drops_stale_ids_and_caps_newest_first(self):
        digest = mem.MemoryDigest(
            open_order_ids=[
                mem.TrackedId("OLD", 1, 1),
                mem.TrackedId("A", 1, 9),
                mem.TrackedId("B", 1, 8),
                mem.TrackedId("C", 1, 7),
                mem.TrackedId("D", 1, 6),
            ]
        )
        pruned = mem.prune(digest, current_turn=10)
        self.assertEqual([x.id for x in pruned.open_order_ids], ["A", "B", "C"])


class CompressMemoryTests(unittest.IsolatedAsyncioTestCase):
    async def _compress(self, **kwargs):
        with patch.object(mem, "_pg_enqueue"), patch.object(
            mem, "_write_memory_md"
        ), patch.object(mem, "_load_memory_md", return_value=(None, False)):
            return await mem.compress_memory(**kwargs)

    async def test_first_turn_returns_digest_and_markdown(self):
        digest_json, markdown = await self._compress(
            previous_digest="",
            user_text="Order ORD-1001 is late",
            decision={"route": "fulfilment", "missing_fields": []},
            thread_id="thread-1",
            model=FakeModel('{"last_route": "fulfilment"}'),
        )
        digest = json.loads(digest_json)

        self.assertEqual(digest["thread_id"], "thread-1")
        self.assertEqual(digest["turn_count"], 1)
        self.assertEqual(digest["last_route"], "fulfilment")
        self.assertEqual(digest["open_order_ids"][0]["id"], "ORD-1001")
        self.assertIn("ORD-1001", markdown)

    async def test_second_turn_increments_from_previous_digest(self):
        first, _ = await self._compress(
            previous_digest="",
            user_text="Order ORD-1001 is late",
            decision={"route": "fulfilment"},
            thread_id="thread-2",
            model=FakeModel(),
        )
        second, markdown = await self._compress(
            previous_digest=first,
            user_text="Any update on ORD-1001?",
            decision={"route": "fulfilment"},
            thread_id="thread-2",
            model=FakeModel(),
        )
        digest = json.loads(second)

        self.assertEqual(digest["turn_count"], 2)
        self.assertEqual(digest["open_order_ids"][0]["id"], "ORD-1001")
        self.assertEqual(digest["open_order_ids"][0]["touched"], 2)
        self.assertIn("thread-2", markdown)

    async def test_llm_failure_falls_back_to_the_deterministic_seed(self):
        digest_json, _ = await self._compress(
            previous_digest="",
            user_text="Invoice INV-7788 is wrong",
            decision={"route": "finance"},
            thread_id="thread-3",
            model=FakeModel(fail=True),
        )
        digest = json.loads(digest_json)

        self.assertEqual(digest["open_invoice_ids"][0]["id"], "INV-7788")
        self.assertEqual(digest["turn_count"], 1)


if __name__ == "__main__":
    unittest.main()
