"""Opt-in live DeepEval evaluation for the OFBiz accounting orchestrator.

This file is deliberately not part of the offline suites under
``skills/testing/``. It drives the real orchestrator and therefore needs:

  * Redis + Qdrant reachable
  * local LLM/System One endpoints configured (as used by the agent)
  * a reachable OFBiz MCP server (``MCP_SERVER_URL`` / ``MCP_BASE_URL``)

Run it explicitly:

    $env:RUN_AGENT_EVALS = "1"
    py -3 agents/accounting/eval/accounting_test.py

Thresholds: ToolCorrectnessMetric stays at 0.9, TaskCompletionMetric uses 0.85.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ACCT_DIR = Path(__file__).resolve().parents[1]
if str(ACCT_DIR) not in sys.path:
    sys.path.insert(0, str(ACCT_DIR))

TOOL_CORRECTNESS_THRESHOLD = 0.9
TASK_COMPLETION_THRESHOLD = 0.85


@dataclass(frozen=True)
class Case:
    name: str
    query: str
    expected_tools: list[str] = field(default_factory=list)


CASES: list[Case] = [
    Case(
        name="invoice_status_lookup_routes_to_invoicing",
        query="What is the status of invoice INV-1001?",
        expected_tools=["get_invoice_status"],
    ),
    Case(
        name="payment_status_lookup_routes_to_payments",
        query="Check payment status for payment PMT-1001.",
        expected_tools=["get_payment_status"],
    ),
    Case(
        name="gl_account_balance_routes_to_ledger",
        query="What is the balance for GL account 100000?",
        expected_tools=["get_gl_account_balance"],
    ),
]


def _enabled() -> bool:
    return os.getenv("RUN_AGENT_EVALS") == "1"


def _tool_names(reply: Any) -> list[str]:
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
        print("Set RUN_AGENT_EVALS=1 to run this live evaluation.")
        return 0

    try:
        from deepeval import evaluate
        from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric
        from deepeval.test_case import LLMTestCase, ToolCall
    except Exception as exc:
        print(f"DeepEval is not available: {exc}")
        return 2

    rows = asyncio.run(_collect())
    test_cases = []
    metrics = [TaskCompletionMetric(threshold=TASK_COMPLETION_THRESHOLD)]
    has_tools = any(tools for _, _, tools in rows)
    if has_tools:
        metrics.append(ToolCorrectnessMetric(threshold=TOOL_CORRECTNESS_THRESHOLD))
    else:
        print("warning: no tool names reported by replies; skipping ToolCorrectnessMetric")

    for case, actual_output, tools in rows:
        kwargs: dict[str, Any] = {
            "input": case.query,
            "actual_output": actual_output,
        }
        if has_tools:
            kwargs["tools_called"] = [ToolCall(name=name) for name in tools]
            kwargs["expected_tools"] = [ToolCall(name=name) for name in case.expected_tools]
        test_cases.append(LLMTestCase(**kwargs))
        print(f"\n== {case.name} ==")
        print(actual_output[:800])

    evaluate(test_cases=test_cases, metrics=metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
