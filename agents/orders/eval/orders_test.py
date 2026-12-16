"""Opt-in live DeepEval evaluation for the O2C orchestrator.

This file is deliberately **not** part of the offline suites under
``skills/testing/`` (stdlib ``unittest``, no services, no LLM). It drives the
real orchestrator and therefore needs:

  * Redis + Qdrant reachable (see ``agents/orders/.env``)
  * an LLM API key for ``AGENT_MODEL``
  * a reachable OFBiz MCP server (``MCP_SERVER_URL``)

Run it explicitly:

    $env:RUN_AGENT_EVALS = "1"
    py -3 agents/orders/eval/orders_test.py

Thresholds follow the DeepEval guidance: tool selection is near-binary, so
``ToolCorrectnessMetric`` stays at 0.9, while ``TaskCompletionMetric`` uses the
0.85 production floor.

The orchestrator reply is expected to carry the tools it executed (for example
``reply["tools_used"]``). If a case returns no tool names the tool metric is
skipped with a warning instead of silently passing.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ORDERS_DIR = Path(__file__).resolve().parents[1]
if str(ORDERS_DIR) not in sys.path:
    sys.path.insert(0, str(ORDERS_DIR))

TOOL_CORRECTNESS_THRESHOLD = 0.9
TASK_COMPLETION_THRESHOLD = 0.85


@dataclass(frozen=True)
class Case:
    name: str
    query: str
    expected_tools: list[str] = field(default_factory=list)


CASES: list[Case] = [
    Case(
        name="shipment_delay_routes_to_fulfilment",
        query="disappointed with the shipment delay for order #10024",
        expected_tools=["get_order_status", "get_shipment_status"],
    ),
    Case(
        name="quote_conversion_requires_finalized_status",
        query="quote Q-2026-0007 accepted, please proceed",
        expected_tools=["get_quote_status", "convert_quote_to_order"],
    ),
    Case(
        name="invoice_amount_dispute_routes_to_finance",
        query="invoice INV-9001 amount is wrong by $120",
        expected_tools=["get_invoice_status"],
    ),
]


def _enabled() -> bool:
    return os.getenv("RUN_AGENT_EVALS") == "1"


def _tool_names(reply: Any) -> list[str]:
    """Extract tool names from the compact subagent reply, if it reports them."""
    if not isinstance(reply, dict):
        return []

    for key in ("tools_used", "tools", "tool_calls"):
        value = reply.get(key)
        if not isinstance(value, list):
            continue
        names: list[str] = []
        for item in value:
            if isinstance(item, str):
                names.append(item)
            elif isinstance(item, dict):
                name = item.get("tool") or item.get("name")
                if isinstance(name, str):
                    names.append(name)
        if names:
            return names
    return []


def _reply_text(result: dict[str, Any]) -> str:
    reply = result.get("reply")
    if reply is None:
        reply = result.get("user_message") or result
    if isinstance(reply, str):
        return reply
    return json.dumps(reply, indent=2, default=str)


async def _collect() -> list[tuple[Case, str, list[str]]]:
    from agent import build_orchestrator, orchestrate_async
    from agent_builder import MemoryHandles

    collected: list[tuple[Case, str, list[str]]] = []
    async with MemoryHandles() as handles:
        agent = build_orchestrator(
            redis_cp=handles.redis_cp,
            quatrant_store=handles.ltm_store,
        )
        for case in CASES:
            result = await orchestrate_async(
                case.query,
                agent=agent,
                thread_id=f"eval:{case.name}",
            )
            tools = _tool_names(result.get("reply"))
            collected.append((case, _reply_text(result), tools))
    return collected


def main() -> int:
    if not _enabled():
        print(
            "Live agent evals are opt-in. Set RUN_AGENT_EVALS=1 and start "
            "Redis/Qdrant/OFBiz plus an LLM key before running this file."
        )
        return 0

    try:
        from deepeval import assert_test
        from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric
        from deepeval.test_case import LLMTestCase, ToolCall
    except ImportError as exc:  # pragma: no cover - live-only path
        print(f"DeepEval is not installed: {exc}")
        return 2

    collected = asyncio.run(_collect())

    failures = 0
    for case, output, actual_tools in collected:
        test_case = LLMTestCase(
            input=case.query,
            actual_output=output,
            tools_called=[ToolCall(name=name) for name in actual_tools],
            expected_tools=[ToolCall(name=name) for name in case.expected_tools],
        )

        metrics = [TaskCompletionMetric(threshold=TASK_COMPLETION_THRESHOLD)]
        if case.expected_tools and actual_tools:
            metrics.append(ToolCorrectnessMetric(threshold=TOOL_CORRECTNESS_THRESHOLD))
        elif case.expected_tools:
            print(
                f"[WARN] {case.name}: reply reported no tool calls; "
                "skipping ToolCorrectnessMetric."
            )

        try:
            assert_test(test_case, metrics=metrics)
            print(f"[PASS] {case.name}")
        except AssertionError as exc:  # pragma: no cover - live-only path
            failures += 1
            print(f"[FAIL] {case.name}: {exc}")

    print(f"{len(collected) - failures}/{len(collected)} eval cases passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
