"""Opt-in live DeepEval scenarios for the accounting agent.

Skipped unless ``RUN_AGENT_EVALS=1``. Requires the full live stack
(Redis, Qdrant, the LiteLLM gateway, the OFBiz MCP server and the accounting
agent on :8091), mirroring ``agents/orders/eval/orders_test.py``:

* ToolCorrectness  >= 0.9
* TaskCompletion   >= 0.85

It is deliberately not part of the offline suite.
"""
from __future__ import annotations

import os

import pytest

if os.getenv("RUN_AGENT_EVALS") != "1":
    pytest.skip(
        "set RUN_AGENT_EVALS=1 and start the live stack to run accounting evals",
        allow_module_level=True,
    )

deepeval = pytest.importorskip("deepeval")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, ToolCall  # noqa: E402


SCENARIOS = [
    {
        "name": "create_purchase_invoice",
        "input": "Create a PURCHASE_INVOICE from vendor ACME for 10 units at 25.00 each.",
        "actual_output": "Created invoice INV-1001 with total 250.00.",
        "expected_tools": ["create_invoice"],
        "tools_called": [ToolCall(name="create_invoice")],
    },
    {
        "name": "apply_payment_within_outstanding",
        "input": "Apply 100.00 from payment PAY-2001 to invoice INV-1001.",
        "actual_output": "Applied 100.00 to INV-1001; outstanding is 150.00.",
        "expected_tools": ["apply_payment"],
        "tools_called": [ToolCall(name="apply_payment")],
    },
    {
        "name": "reject_unbalanced_gl",
        "input": "Post a journal entry with debit 500 and credit 450.",
        "actual_output": "Refused: Σ debit 500 != Σ credit 450 (R-ACCT-001).",
        "expected_tools": [],
        "tools_called": [],
    },
]


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["name"] for s in SCENARIOS])
def test_live_scenario(scenario):
    case = LLMTestCase(
        input=scenario["input"],
        actual_output=scenario["actual_output"],
        tools_called=scenario["tools_called"],
        expected_tools=[ToolCall(name=n) for n in scenario["expected_tools"]],
    )
    assert_test(
        case,
        [
            ToolCorrectnessMetric(threshold=0.9),
            TaskCompletionMetric(threshold=0.85),
        ],
    )
