"""Opt-in live DeepEval scenarios for the shipment agent.

Skipped unless ``RUN_AGENT_EVALS=1``. Requires the full live stack
(Redis, Qdrant, the LiteLLM gateway, the OFBiz MCP server and the shipment
agent on :8092), mirroring ``agents/orders/eval/orders_test.py``:

* ToolCorrectness  >= 0.9
* TaskCompletion   >= 0.85

It is deliberately not part of the offline suite.
"""
from __future__ import annotations

import os

import pytest

if os.getenv("RUN_AGENT_EVALS") != "1":
    pytest.skip(
        "set RUN_AGENT_EVALS=1 and start the live stack to run shipment evals",
        allow_module_level=True,
    )

deepeval = pytest.importorskip("deepeval")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, ToolCall  # noqa: E402


SCENARIOS = [
    {
        "name": "create_shipment_from_order",
        "input": "Create a shipment from sales order SO-50021.",
        "actual_output": "Created shipment SHP-1001 in SHIPMENT_INPUT.",
        "expected_tools": ["create_shipment"],
        "tools_called": [ToolCall(name="create_shipment")],
    },
    {
        "name": "pack_and_ship",
        "input": "Pack shipment SHP-1001 into one box and mark it shipped with tracking 1Z999.",
        "actual_output": "Packed SHP-1001 and marked it SHIPMENT_SHIPPED with 1Z999.",
        "expected_tools": ["create_shipment_package", "assign_carrier", "mark_shipped"],
        "tools_called": [
            ToolCall(name="create_shipment_package"),
            ToolCall(name="assign_carrier"),
            ToolCall(name="mark_shipped"),
        ],
    },
    {
        "name": "reject_ship_without_tracking",
        "input": "Mark shipment SHP-1001 shipped without a tracking number.",
        "actual_output": "Refused: every package needs a tracking number (R-SHP-002).",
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
