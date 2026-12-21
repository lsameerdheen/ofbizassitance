"""Pytest-visible DeepEval smoke for shipment (no live stack required)."""
from __future__ import annotations

from unittest.mock import patch
import os
import sys
import pathlib
import importlib


def test_shipment_decide_smoke():
    # Adjust PYTHONPATH to include the agent directory
    agent_root = pathlib.Path(__file__).resolve().parents[1]  # agents/shipment
    sys.path.insert(0, str(agent_root))

    # Required env for config import
    os.environ.setdefault("REDIS_URL", "redis://127.0.0.1:6379/0")
    os.environ.setdefault("QDRANT_URL", "http://127.0.0.1:6333")
    os.environ.setdefault("MCP_BASE_URL", "http://127.0.0.1:8088")
    os.environ.setdefault("MCP_SERVER_URL", "http://127.0.0.1:8088/mcp")

    import systemonedecition as routing
    importlib.reload(routing)

    jev_response = {
        "answers": {
            "domain": {"choice": "packing", "confidence": 0.9},
            "action_verb": {"choice": "close", "confidence": 0.9},
            "has_shipment_id": {"noul": 0.0},
            "is_write_operation": {"noul": 0.9},
            "policy_exception": {"noul": 0.0},
            "wants_human": {"noul": 0.0},
            "physical_sensitive": {"noul": 0.0},
            "prior_failure": {"noul": 0.0},
            "ambiguity": {"score": 0.1},
            "complexity": {"score": 0.2},
            "urgency": {"score": 0.1},
            "emotional_intensity": {"score": 0.0},
        }
    }
    with patch.object(routing, "processRequest", return_value=jev_response):
        d = routing.decide("Close the shipment.")
    assert d.route == "clarify"
    assert d.missing_fields == ["has_shipment_id"]
