"""Shared fixtures for the OFBiz P2P agents test skill.

These tests never import ``agent.py``/``tools`` (which build Deep Agents and
talk to MCP). They exercise the deterministic policy (``decide``), the reply
verifier (``verify``) and the skills tree.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
P2P_DIR = REPO_ROOT / "agents" / "purchaseorder"
SKILLS_DIR = P2P_DIR / "skills"

_DEFAULT_SCORES = {
    "ambiguity": 0.10,
    "complexity": 0.20,
    "urgency": 0.20,
    "emotional_intensity": 0.20,
}

_DEFAULT_NOULS = {
    "is_write_operation": 0.05,
    "amount_sensitive": 0.05,
    "policy_exception": 0.05,
    "prior_failure": 0.05,
    "wants_human": 0.05,
    "has_requisition_id": 0.95,
    "has_po_id": 0.95,
    "has_receipt_id": 0.95,
    "has_invoice_id": 0.95,
    "has_vendor_id": 0.95,
    "has_line_item": 0.50,
}


def bootstrap_path() -> None:
    if str(P2P_DIR) not in sys.path:
        sys.path.insert(0, str(P2P_DIR))


def make_jev_response(
    *,
    domain: str = "purchasing",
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
