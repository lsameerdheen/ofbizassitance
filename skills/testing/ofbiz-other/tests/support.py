"""Shared fixtures for the OFBiz other-domain agent test skill.

The unit tests import the deterministic policy module directly
(``systemonedecition``) and ``memorycompress``. They never import ``agent.py``,
``server.py`` or the live MCP client, so no Redis, Qdrant, MCP server or LLM is
required.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OTHER_DIR = REPO_ROOT / "agents" / "other"
SKILLS_DIR = OTHER_DIR / "skills"

_DEFAULT_SCORES = {
    "ambiguity": 0.10,
    "complexity": 0.20,
    "urgency": 0.20,
    "emotional_intensity": 0.20,
}

_DEFAULT_NOULS = {
    "is_write_operation": 0.05,
    "policy_exception": 0.05,
    "prior_failure": 0.05,
    "wants_human": 0.05,
    "has_reference_id": 0.95,
    "has_uom_id": 0.95,
    "has_enum_type_id": 0.95,
    "has_status_id": 0.95,
    "has_period_type_id": 0.95,
    "has_temp_expr_id": 0.95,
    "has_document_id": 0.95,
    "has_deliverable_id": 0.95,
    "has_job_id": 0.95,
    "has_entity_sync_id": 0.95,
    "has_entity_name": 0.95,
    "has_record_id": 0.95,
}


def bootstrap_path() -> None:
    if str(OTHER_DIR) not in sys.path:
        sys.path.insert(0, str(OTHER_DIR))


def make_jev_response(
    *,
    domain: str = "reference",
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
