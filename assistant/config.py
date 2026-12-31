"""
OFBiz Assistant configuration.
Reuses existing OFBiz project config/env values; no invented endpoints.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


def _env(*names: str, default: str = "") -> str:
    for name in names:
        v = os.environ.get(name, "")
        if v is None:
            continue
        v = str(v).strip()
        if v:
            return v
    return default


@dataclass(frozen=True)
class AssistantConfig:
    # Server
    host: str = _env("ASSISTANT_HOST", default="0.0.0.0")
    port: int = int(_env("ASSISTANT_PORT", "PORT", default="8087"))

    # OFBiz (same vars as rest of project)
    ofbiz_mode: str = _env("OFBIZ_MODE", default="local").lower()
    ofbiz_base_url: str = _env("OFBIZ_BASE_URL", default="https://localhost:8443").rstrip("/")
    ofbiz_token_path: str = _env(
        "OFBIZ_TOKEN_PATH",
        default="/rest/auth/api/token" if _env("OFBIZ_MODE", default="local").lower() == "remote" else "/rest/auth/token",
    )
    ofbiz_execute_path: str = _env(
        "OFBIZ_EXECUTE_PATH",
        default="/rest/api/execute" if _env("OFBIZ_MODE", default="local").lower() == "remote" else "/rest/services/executeAnyOfbizService",
    )
    ofbiz_username: str = _env("OFBIZ_USER", "OFBIZ_USERNAME", default="admin")
    ofbiz_password: str = _env("OFBIZ_PASSWORD", default="ofbiz")
    ofbiz_token: str = _env("OFBIZ_TOKEN")
    ofbiz_timeout: float = float(_env("OFBIZ_TIMEOUT", default="60"))
    ofbiz_verify_ssl: bool = _env("OFBIZ_VERIFY_SSL", default="false").lower() not in ("false", "0", "no")

    # MCP (optional, for knowledge/tools)
    mcp_server_url: str = _env("MCP_SERVER_URL", default="http://localhost:8000/mcp/order")
    knowledge_mcp_url: str = _env("KNOWLEDGE_MCP_URL", default="http://localhost:8099/mcp")

    # System One / Jev decision model
    systemone_api_url: str = _env("SYSTEMONE_API_URL", default="http://localhost:9931/v1/systemone")
    systemone_api_key: str = _env("SYSTEMONE_API_KEY", default="your-api-key-here")
    systemone_model: str = _env("SYSTEMONE_MODEL", default="laya")
    systemone_timeout: int = int(_env("SYSTEMONE_TIMEOUT", default="120"))

    # Human handoff
    handoff_email_to: str = _env("HANDOFF_EMAIL_TO", default="support@ofbiz.local")
    handoff_email_from: str = _env("HANDOFF_EMAIL_FROM", default="assistant@ofbiz.local")
    handoff_outbox: str = _env("HANDOFF_OUTBOX", default="./assistant/outbox")

    # Eval / LLM judge
    agent_model: str = _env("AGENT_MODEL", default="anthropic:claude-sonnet-5")

    # Domain agent routing (assistant routes to these services)
    agent_orders_url: str = _env("AGENT_ORDERS_URL", default="http://orders:8089")
    agent_purchaseorder_url: str = _env("AGENT_PURCHASEORDER_URL", default="http://purchaseorder:8090")
    agent_accounting_url: str = _env("AGENT_ACCOUNTING_URL", default="http://accounting:8091")
    agent_shipment_url: str = _env("AGENT_SHIPMENT_URL", default="http://shipment:8092")
    agent_facility_inventory_url: str = _env("AGENT_FACILITY_INVENTORY_URL", default="http://facility_inventory:8093")
    agent_party_url: str = _env("AGENT_PARTY_URL", default="http://party:8094")
    agent_product_url: str = _env("AGENT_PRODUCT_URL", default="http://product:8095")
    agent_marketing_url: str = _env("AGENT_MARKETING_URL", default="http://marketing:8096")
    agent_humanres_url: str = _env("AGENT_HUMANRES_URL", default="http://humanres:8097")
    agent_content_url: str = _env("AGENT_CONTENT_URL", default="http://content:8098")
    agent_security_url: str = _env("AGENT_SECURITY_URL", default="http://security:8099")
    agent_other_url: str = _env("AGENT_OTHER_URL", default="http://other:8100")
    agent_workeffort_url: str = _env("AGENT_WORKEFFORT_URL", default="http://workeffort:8101")


CONFIG = AssistantConfig()
