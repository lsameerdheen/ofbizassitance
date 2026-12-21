"""Opt-in live DeepEval runner for the shipment agent.

Run manually:
  $env:RUN_AGENT_EVALS='1'; pytest agents/shipment/eval/shipment_test.py -q
Requires live stack (Redis/Qdrant/MCP/SystemOne/LLM) and agent deps.
"""
from __future__ import annotations

import os
import pytest

RUN = os.getenv("RUN_AGENT_EVALS") == "1"
pytestmark = pytest.mark.skipif(not RUN, reason="set RUN_AGENT_EVALS=1 to run live shipment evals")

if RUN:
    from deepeval import assert_test
    from deepeval.test_case import LLMTestCase


def test_shipment_routing_smoke():
    # Minimal smoke: import and route locally without live LLM stack.
    import sys, pathlib
    root = pathlib.Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root / "agents" / "shipment"))
    import systemonedecition as routing
    from unittest.mock import patch
    with patch.object(routing, "processRequest", return_value={
        "domain": {"pick": "outbound", "confidence": 0.9},
        "action_verb": {"pick": "create", "confidence": 0.9},
        "has_order_id": {"value": 1.0},
        "has_shipment_id": {"value": 0.0},
        "is_write_operation": {"value": 0.9},
        "policy_exception": {"value": 0.0},
        "wants_human": {"value": 0.0},
        "physical_sensitive": {"value": 0.0},
        "prior_failure": {"value": 0.0},
        "ambiguity": {"value": 0.1},
        "complexity": {"value": 0.2},
        "urgency": {"value": 0.1},
        "emotional_intensity": {"value": 0.0},
    }):
        d = routing.decide("Create a shipment for order 10010")
    assert d.route == "outbound"
    assert d.action == "create"
