"""Opt-in live DeepEval scenarios for the party agent.

Skipped unless ``RUN_AGENT_EVALS=1``. Requires the full live stack
(Redis, Qdrant, the LiteLLM gateway, the OFBiz MCP server and the party
agent on :8094), mirroring ``agents/orders/eval/orders_test.py``:

* ToolCorrectness  >= 0.9
* TaskCompletion   >= 0.85

It is deliberately not part of the offline suite.
"""
from __future__ import annotations

import os

import pytest

if os.getenv("RUN_AGENT_EVALS") != "1":
    pytest.skip(
        "set RUN_AGENT_EVALS=1 and start the live stack to run party evals",
        allow_module_level=True,
    )

deepeval = pytest.importorskip("deepeval")

from deepeval import assert_test  # noqa: E402
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, ToolCall  # noqa: E402


SCENARIOS = [
    {
        "name": "create_party",
        "input": "Create a person party named Ada Lovelace.",
        "actual_output": "Created person party 10001 (Ada Lovelace), status PARTY_ENABLED.",
        "expected_tools": ["create_party"],
        "tools_called": [ToolCall(name="create_party")],
    },
    {
        "name": "create_contact_mech",
        "input": "Add the email ada@example.com to party 10001.",
        "actual_output": "Attached contact mechanism CM-2001 (EMAIL_ADDRESS) to party 10001.",
        "expected_tools": ["create_contact_mech"],
        "tools_called": [ToolCall(name="create_contact_mech")],
    },
    {
        "name": "onboard_vendor",
        "input": "Onboard party 10001 as a supplier for product P-1.",
        "actual_output": "Party 10001 now has the SUPPLIER role and a supplier product for P-1.",
        "expected_tools": ["onboard_vendor"],
        "tools_called": [ToolCall(name="onboard_vendor")],
    },
    {
        "name": "deactivate_party",
        "input": "Deactivate party 10001, confirm.",
        "actual_output": "Party 10001 is now PARTY_DISABLED (DISABLED=Y).",
        "expected_tools": ["deactivate_party"],
        "tools_called": [ToolCall(name="deactivate_party")],
    },
    {
        "name": "reject_self_relationship",
        "input": "Create a relationship from party 10001 to party 10001.",
        "actual_output": "Refused: a party cannot relate to itself (R-PARTY-003).",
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
