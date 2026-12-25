"""Shared fixtures for the OFBiz marketing agent test skill.

The unit tests import only the deterministic modules (``systemonedecition``,
``memorycompress``) and read the skills tree / agent source. They never import
``agent.py``, ``server.py``, ``config.py`` or the live MCP tool layer, so no
Redis, Qdrant, MCP server or LLM is required.
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MARKETING_DIR = REPO_ROOT / "agents" / "marketing"
SKILLS_DIR = MARKETING_DIR / "skills"

_DEFAULT_SCORES = {
    "ambiguity": 0.10,
    "complexity": 0.20,
    "urgency": 0.20,
    "emotional_intensity": 0.20,
}

_DEFAULT_NOULS = {
    "is_write_operation": 0.05,
    "pii_sensitive": 0.05,
    "policy_exception": 0.05,
    "prior_failure": 0.05,
    "wants_human": 0.05,
    "has_campaign_id": 0.95,
    "has_party_id": 0.95,
    "has_contact_list_id": 0.95,
    "has_segment_group_id": 0.95,
    "has_subscription_id": 0.95,
    "has_sales_opportunity_id": 0.95,
    "has_opportunity_stage_id": 0.95,
    "has_tracking_code_id": 0.95,
    "has_order_id": 0.95,
}


def bootstrap_path() -> None:
    if str(MARKETING_DIR) not in sys.path:
        sys.path.insert(0, str(MARKETING_DIR))


def stub_fastmcp() -> None:
    """Install a minimal fastmcp stub so importing tool modules is harmless."""
    if "fastmcp" in sys.modules:
        return
    fastmcp = types.ModuleType("fastmcp")

    class _ToolError(Exception):
        pass

    fastmcp.ToolError = _ToolError
    sys.modules["fastmcp"] = fastmcp

    client_mod = types.ModuleType("fastmcp.client")

    class _DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def call_tool(self, *args, **kwargs):
            return {}

    client_mod.Client = _DummyClient
    client_mod.StreamableHttpTransport = _DummyClient
    sys.modules["fastmcp.client"] = client_mod


def make_jev_response(
    *,
    domain: str = "campaigns",
    action: str = "read",
    domain_confidence: float = 0.95,
    scores: dict | None = None,
    nouls: dict | None = None,
) -> dict:
    """Build a synthetic Jev answer map matching ``systemonedecition``."""
    score_map = {**_DEFAULT_SCORES, **(scores or {})}
    noul_map = {**_DEFAULT_NOULS, **(nouls or {})}
    answers: dict = {
        "domain": {"choice": domain, "confidence": domain_confidence},
        "action_verb": {"choice": action, "confidence": 0.9},
    }
    for name, value in noul_map.items():
        answers[name] = {"noul": value}
    for name, value in score_map.items():
        answers[name] = {"score": value}
    return {"answers": answers}
