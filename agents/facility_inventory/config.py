# config.py
"""Environment configuration for the OFBiz Facility Inventory domain agent.

One container per OFBiz domain: this module only knows about facilities,
inventory items, transfers, physical inventory and variances. ``REDIS_URL``,
``QDRANT_URL`` and ``MCP_BASE_URL`` are required at import time, mirroring
``agents/orders/config.py`` and ``agents/purchaseorder/config.py``.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (facility_inventory_domain.md §"Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/facility_inventory/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/facility_inventory/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/facility_inventory/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv(
        "QDRANT_COLLECTION", "ofbiz_facility_inventory_memories"
    )
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: the inventory mount, plus common performFind lookups ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_inventory_url: str = os.getenv(
        "MCP_INVENTORY_URL", f"{MCP_BASE_URL}/mcp/inventory"
    )
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8093"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "1"))


CONFIG = Config()
