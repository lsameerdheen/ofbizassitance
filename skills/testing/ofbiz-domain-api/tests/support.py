"""Offline support for loading real domain FastAPI apps with fake workflows."""
from __future__ import annotations

import asyncio
import base64
import importlib.util
import os
import sys
import types
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from pydantic import BaseModel

REPO_ROOT = Path(__file__).resolve().parents[4]
AGENTS_DIR = REPO_ROOT / "agents"

DOMAINS: dict[str, dict[str, str]] = {
    "accounting": {
        "prompt": "Apply payment PAY-2001 to invoice INV-1001",
        "operation": "payment application",
        "port": "8091",
    },
    "content": {
        "prompt": "Create a new web page for web site WEBSTORE",
        "operation": "web page",
        "port": "8098",
    },
    "facility_inventory": {
        "prompt": "Create a new warehouse facility WH-TEST",
        "operation": "facility",
        "port": "8093",
    },
    "humanres": {
        "prompt": "Create a new leave request for employee E10000",
        "operation": "leave request",
        "port": "8097",
    },
    "marketing": {
        "prompt": "Create a new marketing campaign CAMP-1001",
        "operation": "marketing campaign",
        "port": "8096",
    },
    "orders": {
        "prompt": "Check status of sales order SO-10045",
        "operation": "sales order",
        "port": "8089",
    },
    "other": {
        "prompt": "Create a new unit of measure UOM-TEST",
        "operation": "unit of measure",
        "port": "8100",
    },
    "party": {
        "prompt": "Create a new person party P10001",
        "operation": "party",
        "port": "8094",
    },
    "product": {
        "prompt": "Create a new product SKU-9988",
        "operation": "product",
        "port": "8095",
    },
    "purchaseorder": {
        "prompt": "Create a purchase order PO-1001 for vendor VEND-1001",
        "operation": "purchase order",
        "port": "8090",
    },
    "security": {
        "prompt": "Create a new user login for party P10001",
        "operation": "user login",
        "port": "8099",
    },
    "shipment": {
        "prompt": "Create a new shipment for order SO-10045",
        "operation": "shipment",
        "port": "8092",
    },
    "workeffort": {
        "prompt": "Create a new work effort WE1001",
        "operation": "work effort",
        "port": "8101",
    },
}

BASIC_ADMIN_OFBIZ = "Basic " + base64.b64encode(b"admin:ofbiz").decode("ascii")


def bootstrap_env() -> None:
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
    os.environ.setdefault("QDRANT_URL", "http://localhost:6333")
    os.environ.setdefault("PORT", "0")


def state_to_dict(state: Any) -> dict[str, Any]:
    if isinstance(state, BaseModel):
        return state.model_dump()
    if hasattr(state, "dict") and callable(state.dict):
        return dict(state.dict())
    return dict(state)


class FakeWorkflow:
    """Records workflow invocations and returns stable API-shaped responses."""

    def __init__(self, domain: str, *, auth_ok: bool = True) -> None:
        self.domain = domain
        self.auth_ok = auth_ok
        self.calls: list[dict[str, Any]] = []

    async def ainvoke(self, state: Any) -> dict[str, Any]:
        values = state_to_dict(state)
        self.calls.append(values)
        action = str(values.get("action_type", "")).upper()

        if action == "AUTHENTICATE":
            if not self.auth_ok:
                return {
                    "response": {
                        "authendicated": "False",
                        "reason": "Authentication failed.",
                        "user_message": "Authentication failed.",
                    }
                }
            return {
                "response": {
                    "statusCode": 200,
                    "statusDescription": "OK",
                    "authendicated": "True",
                    "accesstoken": "access-token",
                    "refreshtoken": "refresh-token",
                    "user_message": "Authentication is successful.",
                    "reason": "Authentication is successful.",
                }
            }

        if action == "REFRESHTOKEN":
            return {
                "response": {
                    "authendicated": "True",
                    "accesstoken": "refreshed-access-token",
                    "refreshtoken": "refreshed-refresh-token",
                    "user_message": "Token refreshed.",
                    "message": "Token refreshed.",
                }
            }

        if action == "ASSISTANT":
            operation = DOMAINS[self.domain]["operation"]
            text = f"{self.domain} operation completed: {operation}"
            return {
                "response": {
                    "user_message": text,
                    "reply": text,
                    "message": text,
                    "text": text,
                    "domain": self.domain,
                    "statusCode": 200,
                },
                "reply": {"text": text, "reply": text},
            }

        return {"response": {"user_message": f"unsupported action: {action}"}}


@contextmanager
def load_server(domain: str, *, auth_ok: bool = True) -> Iterator[tuple[Any, FakeWorkflow]]:
    """Import a domain ``server.py`` with a stub workflow and no live services."""
    bootstrap_env()
    if domain not in DOMAINS:
        raise KeyError(f"unknown domain: {domain}")

    domain_dir = AGENTS_DIR / domain
    server_path = domain_dir / "server.py"

    fake_workflow = FakeWorkflow(domain, auth_ok=auth_ok)
    agentworkflow_stub = types.ModuleType("agentworkflow")
    agentworkflow_stub.OfbizState = dict
    agentworkflow_stub.app = fake_workflow

    async def _startup() -> dict[str, bool]:
        return {"ok": True}

    agentworkflow_stub._startup = _startup

    module_name = f"ofbiz_offline_api_server_{domain}"
    spec = importlib.util.spec_from_file_location(module_name, server_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {server_path}")
    module = importlib.util.module_from_spec(spec)

    saved_agentworkflow = sys.modules.get("agentworkflow")
    saved_module = sys.modules.get(module_name)
    sys.modules["agentworkflow"] = agentworkflow_stub
    sys.modules[module_name] = module
    sys.path.insert(0, str(domain_dir))

    try:
        spec.loader.exec_module(module)
        yield module, fake_workflow
    finally:
        sys.path.remove(str(domain_dir))
        sys.modules.pop(module_name, None)
        if saved_module is not None:
            sys.modules[module_name] = saved_module
        if saved_agentworkflow is None:
            sys.modules.pop("agentworkflow", None)
        else:
            sys.modules["agentworkflow"] = saved_agentworkflow


async def _noop() -> None:
    return None


# Keep asyncio imported for environments where pytest replaces the event loop policy.
_NOOP = _noop
