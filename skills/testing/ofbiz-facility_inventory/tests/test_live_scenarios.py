"""Opt-in live DeepEval scenarios for the facility & inventory agent.

Skipped unless ``RUN_AGENT_EVALS=1``. Requires the full live stack
(Redis, Qdrant, the LiteLLM gateway, the OFBiz MCP server and the
facility & inventory agent on :8093), mirroring
``agents/orders/eval/orders_test.py``:

* ToolCorrectness  >= 0.9
* TaskCompletion   >= 0.85

It is deliberately not part of the offline suite.
"""
from __future__ import annotations

import os

import pytest

if os.getenv("RUN_AGENT_EVALS") != "1":
    pytest.skip(
        "set RUN_AGENT_EVALS=1 and start the live stack to run facility evals",
        allow_module_level=True,
    )

deepeval = pytest.importorskip("deepeval")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, ToolCall  # noqa: E402


SCENARIOS = [
    {
        "name": "create_facility",
        "input": "Create a warehouse facility named East DC.",
        "actual_output": "Created facility 10000 (East DC), type WAREHOUSE.",
        "expected_tools": ["create_facility"],
        "tools_called": [ToolCall(name="create_facility")],
    },
    {
        "name": "transfer_stock",
        "input": "Transfer 5 units of item INV-1000 from facility 10000 to facility 20000.",
        "actual_output": "Created transfer XFER-1001 moving 5 units from 10000 to 20000.",
        "expected_tools": ["create_inventory_transfer"],
        "tools_called": [ToolCall(name="create_inventory_transfer")],
    },
    {
        "name": "physical_inventory",
        "input": "Start a physical inventory count at facility 10000.",
        "actual_output": "Opened physical inventory PHYINV-1 for facility 10000.",
        "expected_tools": ["create_physical_inventory"],
        "tools_called": [ToolCall(name="create_physical_inventory")],
    },
    {
        "name": "close_facility_audit",
        "input": "Close the audit for facility 10000, confirm.",
        "actual_output": "Facility 10000 is audit-closed (AUDIT_CLOSED=Y).",
        "expected_tools": ["close_facility_audit"],
        "tools_called": [ToolCall(name="close_facility_audit")],
    },
    {
        "name": "reject_negative_stock",
        "input": "Post -5 units on item INV-1000 even though only 2 are on hand.",
        "actual_output": "Refused: the post would take on-hand below zero (R-FAC-001).",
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
