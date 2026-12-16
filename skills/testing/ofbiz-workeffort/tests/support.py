"""Shared fixtures for the OFBiz work-effort agent test skill.

The unit tests import the deterministic policy module directly
(``systemonedecition``) and ``memorycompress``. They never import ``agent.py``,
``server.py`` or the live MCP client, so no Redis, Qdrant, MCP server or LLM is
required.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
WORKEFFORT_DIR = REPO_ROOT / "agents" / "workeffort"
SKILLS_DIR = WORKEFFORT_DIR / "skills"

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
    "has_work_effort_id": 0.95,
    "has_related_work_effort_id": 0.95,
    "has_party_id": 0.95,
    "has_timesheet_id": 0.95,
    "has_date_window": 0.95,
}


def bootstrap_path() -> None:
    if str(WORKEFFORT_DIR) not in sys.path:
        sys.path.insert(0, str(WORKEFFORT_DIR))


def make_jev_response(
    *,
    domain: str = "work",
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
