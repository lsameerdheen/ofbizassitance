# config.py
"""Environment configuration for the OFBiz Procure-to-Pay (P2P) agent.

One container per OFBiz domain: this module only knows about purchasing,
receiving and vendor-payable settings. ``REDIS_URL`` and ``QDRANT_URL`` are
required at import time, mirroring ``agents/orders/config.py``.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

    # --- long-term store (Qdrant) ---
    qdrant_url: str = os.environ.get("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_p2p_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "/app/memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "/app/skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP mounts (one FastMCP app per OFBiz domain) ---
    mcp_order_url: str = os.getenv("MCP_ORDER_URL", "http://localhost:8000/mcp/order")
    mcp_inventory_url: str = os.getenv("MCP_INVENTORY_URL", "http://localhost:8000/mcp/inventory")
    mcp_accounting_url: str = os.getenv("MCP_ACCOUNTING_URL", "http://localhost:8000/mcp/accounting")
    mcp_shipment_url: str = os.getenv("MCP_SHIPMENT_URL", "http://localhost:8000/mcp/shipment")
    mcp_party_url: str = os.getenv("MCP_PARTY_URL", "http://localhost:8000/mcp/party")
    mcp_catalog_url: str = os.getenv("MCP_CATALOG_URL", "http://localhost:8000/mcp/catalog")
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", "http://localhost:8000/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8090"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "1"))


CONFIG = Config()
