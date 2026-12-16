"""Opt-in live DeepEval scenarios for the product agent.

Skipped unless ``RUN_AGENT_EVALS=1``. Requires the full live stack
(Redis, Qdrant, the LiteLLM gateway, the OFBiz MCP server and the product
agent on :8095), mirroring ``agents/orders/eval/orders_test.py``:

* ToolCorrectness  >= 0.9
* TaskCompletion   >= 0.85

It is deliberately not part of the offline suite.
"""
from __future__ import annotations

import os

import pytest

if os.getenv("RUN_AGENT_EVALS") != "1":
    pytest.skip(
        "set RUN_AGENT_EVALS=1 and start the live stack to run product evals",
        allow_module_level=True,
    )

deepeval = pytest.importorskip("deepeval")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, ToolCall  # noqa: E402


SCENARIOS = [
    {
        "name": "create_product",
        "input": "Create a FINISHED_GOOD product named Widget.",
        "actual_output": "Created product 10001 (Widget), status PROD_ENABLED.",
        "expected_tools": ["create_product"],
        "tools_called": [ToolCall(name="create_product")],
    },
    {
        "name": "create_product_price",
        "input": "Create a PURCHASE price of 19.99 for product 10001, confirm.",
        "actual_output": "Created PURCHASE price 19.99 for product 10001 from 2026-01-01.",
        "expected_tools": ["create_product_price"],
        "tools_called": [ToolCall(name="create_product_price")],
    },
    {
        "name": "create_supplier_product",
        "input": "Map supplier 20001 to product 10001.",
        "actual_output": "Mapped supplier 20001 to product 10001 (SUPPLIER role verified).",
        "expected_tools": ["create_supplier_product"],
        "tools_called": [ToolCall(name="create_supplier_product")],
    },
    {
        "name": "discontinue_product",
        "input": "Discontinue product 10001, confirm.",
        "actual_output": "Product 10001 is now PROD_DISCONTINUED (DISCONTINUED=Y).",
        "expected_tools": ["discontinue_product"],
        "tools_called": [ToolCall(name="discontinue_product")],
    },
    {
        "name": "reject_gl_mapping",
        "input": "Map product 10001 to GL account 4000.",
        "actual_output": (
            "Refused: product GL mapping is owned by the accounting agent "
            "(R-PROD-005)."
        ),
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
