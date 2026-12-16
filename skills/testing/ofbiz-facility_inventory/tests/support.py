"""Shared fixtures for the OFBiz facility & inventory agent test skill.

The unit tests import the deterministic policy module directly
(``systemonedecition``). They never import ``agent.py``, ``server.py`` or the
live tool layer, so no Redis, Qdrant, MCP server or LLM is required.

The DeepEval scenario suites in ``test_scenarios.py`` reuse the same fixtures;
they evaluate ``decide()`` / ``verify()`` with deterministic custom metrics and
therefore need no judge model either.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
FACILITY_DIR = REPO_ROOT / "agents" / "facility_inventory"
SKILLS_DIR = FACILITY_DIR / "skills"

_DEFAULT_SCORES = {
    "ambiguity": 0.10,
    "complexity": 0.20,
    "urgency": 0.20,
    "emotional_intensity": 0.20,
}

_DEFAULT_NOULS = {
    "is_write_operation": 0.05,
    "physical_sensitive": 0.05,
    "policy_exception": 0.05,
    "prior_failure": 0.05,
    "wants_human": 0.05,
    "has_facility_id": 0.95,
    "has_target_facility": 0.95,
    "has_inventory_item_id": 0.95,
    "has_product_id": 0.95,
    "has_physical_inventory_id": 0.95,
    "has_quantity": 0.95,
}


def bootstrap_path() -> None:
    if str(FACILITY_DIR) not in sys.path:
        sys.path.insert(0, str(FACILITY_DIR))


def make_jev_response(
    *,
    domain: str = "facility",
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
