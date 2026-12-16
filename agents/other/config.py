# config.py
"""Environment configuration for the OFBiz Other (misc / reference data) agent.

One container per OFBiz domain: this module only knows about the "everything
else" bucket - UOM, geo, enumeration, status types, custom time periods,
temporal expressions, notes, documents, deliverables and the service / job /
entity-sync configuration tables - plus read-only cross-domain lookups.
``REDIS_URL``, ``QDRANT_URL`` and ``MCP_BASE_URL`` are required at import time,
mirroring ``agents/workeffort/config.py`` and ``agents/orders/config.py``.

The generated MCP server exposes the services on several mounts (substitutions
OT-1 / OT-2 in ``skills/assets/other-domain.md``):

  - ``/mcp/common``      - ``performFind`` reads and ``createDeliverable``
  - ``/mcp/system``      - UOM, enumeration, status item, temporal expression,
                           note and entity-sync / job configuration
  - ``/mcp/accounting``  - ``createCustomTimePeriod``
  - ``/mcp/content``     - documents and document attributes

``docdev/other_domain.md`` fixes port 8100, the ``user:<id>:other`` thread key
and the ``ofbiz_other_memories`` Qdrant collection.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (other_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/other/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/other/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/other/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_other_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP mounts (OT-1: the services are split across four mounts) ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_system_url: str = os.getenv("MCP_SYSTEM_URL", f"{MCP_BASE_URL}/mcp/system")
    mcp_accounting_url: str = os.getenv(
        "MCP_ACCOUNTING_URL", f"{MCP_BASE_URL}/mcp/accounting"
    )
    mcp_content_url: str = os.getenv("MCP_CONTENT_URL", f"{MCP_BASE_URL}/mcp/content")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Other guard-rail defaults (TODO-REVIEW) ---
    # R-OTH-IMM: a record carrying this attribute / status suffix is read-only.
    archived_attr_name: str = os.getenv("OTH_ARCHIVED_ATTR", "OTH_ARCHIVED")
    archived_status_suffix: str = os.getenv("OTH_ARCHIVED_STATUS_SUFFIX", "_ARCHIVED")
    # Clause 5.2 default period type when the caller does not name one.
    default_period_type: str = os.getenv("OTH_DEFAULT_PERIOD_TYPE", "FISCAL_YEAR")
    # Clause 6.2 default job pool for a service configuration.
    default_job_pool: str = os.getenv("OTH_DEFAULT_JOB_POOL", "pool")

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8100"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "4"))


CONFIG = Config()
