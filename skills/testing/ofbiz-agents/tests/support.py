"""Shared fixtures for the OFBiz agents test skill.

Importing the orchestrator normally opens an MCP connection at import time
(``tools/ofbiz_tools.py`` runs ``asyncio.run(_startupmcp())``). Unit tests install
a stub module first so the agent graph can be imported with no services running.
"""
from __future__ import annotations

import os
import sys
import types
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
ORDERS_DIR = REPO_ROOT / "agents" / "orders"

_TOOL_NAMES = [
    "get_order_status", "get_quote_status", "get_invoice_status",
    "generate_invoice", "process_return", "ship_order", "create_quote",
    "convert_quote_to_order", "allocate_inventory", "create_picklist",
    "confirm_picking", "create_packslip", "issue_credit_memo",
]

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
    "has_order_id": 0.95,
    "has_quote_id": 0.95,
    "has_invoice_id": 0.95,
    "has_return_id": 0.95,
    "has_line_item": 0.50,
}


def bootstrap_path() -> None:
    if str(ORDERS_DIR) not in sys.path:
        sys.path.insert(0, str(ORDERS_DIR))


def bootstrap_env() -> None:
    # config.py indexes these directly at import time.
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
    os.environ.setdefault("QDRANT_URL", "http://localhost:6333")
    os.environ.setdefault("OFBIZ_BASE_URL", "https://ofbiz.test/rest")


def install_tools_stub() -> None:
    """Pre-register a fake ``tools.ofbiz_tools`` so imports never hit MCP."""
    if "tools.ofbiz_tools" in sys.modules:
        return

    stub = types.ModuleType("tools.ofbiz_tools")
    for name in _TOOL_NAMES:
        setattr(stub, name, types.SimpleNamespace(name=name))
    stub.QUOTE_TOOLS = []
    stub.FULFILMENT_TOOLS = []
    stub.FINANCE_TOOLS = []
    stub.LANGCHAIN_CLIENT_OFBIZ_TOOLS = {
        namespace: []
        for namespace in ("accounting", "inventory", "shipment", "order", "party")
    }
    stub.OFBIZ_MCP_CLIENT = object()

    async def _startupmcp():
        return None

    stub._startupmcp = _startupmcp

    package = types.ModuleType("tools")
    package.__path__ = []
    sys.modules.setdefault("tools", package)
    sys.modules["tools.ofbiz_tools"] = stub


def load_agent_module():
    bootstrap_env()
    bootstrap_path()
    install_tools_stub()
    import agent  # noqa: PLC0415 - imported after path/stub setup

    return agent


def make_jev_response(
    *,
    domain: str = "fulfilment",
    action: str = "read",
    domain_confidence: float = 0.95,
    action_confidence: float = 0.90,
    scores: dict[str, float] | None = None,
    nouls: dict[str, float] | None = None,
) -> dict:
    """Build the dict ``systemoneconnect.processRequest`` normally returns."""
    answers: dict[str, dict] = {
        "domain": {"choice": domain, "confidence": domain_confidence, "probabilities": {}},
        "action_verb": {"choice": action, "confidence": action_confidence},
    }
    for key, value in {**_DEFAULT_SCORES, **(scores or {})}.items():
        answers[key] = {"score": value}
    for key, value in {**_DEFAULT_NOULS, **(nouls or {})}.items():
        answers[key] = {"noul": value}
    return {"answers": answers}
