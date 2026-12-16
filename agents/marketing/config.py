# config.py
"""Environment configuration for the OFBiz Marketing domain agent.

One container per OFBiz domain: this module only knows about marketing
campaigns, contact lists, segments, subscriptions, sales opportunities and
tracking codes. ``REDIS_URL``, ``QDRANT_URL`` and ``MCP_BASE_URL`` are required
at import time, mirroring ``agents/orders/config.py``,
``agents/party/config.py`` and ``agents/product/config.py``.

The generated MCP server exposes the marketing services on two mounts:

  - ``/mcp/marketing`` - campaigns, contact lists, segment groups, tracking codes
  - ``/mcp/order``     - subscriptions, sales opportunities, tracking-code orders

Read-only lookups go through ``/mcp/common`` ``performFind``
(``ofbiz-mcp/src/apiserver/server.py``; ``docdev/marketing_domain.md``).
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (marketing_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/marketing/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/marketing/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/marketing/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_marketing_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: marketing writes, order-domain writes, common reads ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_marketing_url: str = os.getenv("MCP_MARKETING_URL", f"{MCP_BASE_URL}/mcp/marketing")
    mcp_order_url: str = os.getenv("MCP_ORDER_URL", f"{MCP_BASE_URL}/mcp/order")
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Marketing guard-rail defaults (TODO-REVIEW) ---
    campaign_terminal_statuses: str = os.getenv(
        "MKTG_TERMINAL_STATUSES", "MKTG_COMPLETED,MKTG_CANCELLED"
    )
    default_contact_list_type: str = os.getenv("MKTG_DEFAULT_CONTACT_LIST_TYPE", "MARKETING")
    default_segment_group_type: str = os.getenv("MKTG_DEFAULT_SEGMENT_GROUP_TYPE", "MARKETING")
    default_opportunity_stage: str = os.getenv("MKTG_DEFAULT_OPPORTUNITY_STAGE", "SOSTG_QUALIFY")
    default_tracking_code_type: str = os.getenv("MKTG_DEFAULT_TRACKING_CODE_TYPE", "TRCK_CAMPAIGN")

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8096"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "1"))


CONFIG = Config()
