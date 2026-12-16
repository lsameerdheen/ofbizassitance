# config.py
"""Environment configuration for the OFBiz Work Effort domain agent.

One container per OFBiz domain: this module only knows about work efforts
(tasks / projects), party assignments, work-effort associations, time entries
and timesheets. ``REDIS_URL``, ``QDRANT_URL`` and ``MCP_BASE_URL`` are required
at import time, mirroring ``agents/humanres/config.py`` and
``agents/orders/config.py``.

The generated MCP server exposes the work-effort services on one mount:

  - ``/mcp/workeffort`` - work efforts, assignments, assocs, status history,
                          time entries, timesheets
  - ``/mcp/common``     - read-only ``performFind`` lookups and existence checks

``docdev/workeffort_domain.md`` fixes port 8101, the
``user:<id>:workeffort`` thread key and the ``ofbiz_workeffort_memories``
Qdrant collection.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (workeffort_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/workeffort/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/workeffort/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/workeffort/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_workeffort_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: workeffort writes, common reads ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_workeffort_url: str = os.getenv(
        "MCP_WORKEFFORT_URL", f"{MCP_BASE_URL}/mcp/workeffort"
    )
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Work-effort guard-rail defaults (TODO-REVIEW) ---
    # R-WE-IMM / R-WE-004: these two statuses are terminal for a work effort.
    terminal_statuses: str = os.getenv(
        "WE_TERMINAL_STATUSES", "WORK_EFFORT_COMPLETED,WORK_EFFORT_CANCELLED"
    )
    # Clause 5.1 default type when the caller does not name one.
    default_work_effort_type: str = os.getenv("WE_DEFAULT_TYPE", "TASK")
    # R-WE-003: a timesheet in this status locks its time entries.
    timesheet_approved_status: str = os.getenv("WE_TIMESHEET_APPROVED_STATUS", "TS_APPROVED")
    timesheet_created_status: str = os.getenv("WE_TIMESHEET_CREATED_STATUS", "TS_CREATED")
    # Clause 6.2 default role type for an approver assignment.
    default_assignee_role: str = os.getenv("WE_DEFAULT_ASSIGNEE_ROLE", "ASSIGNEE")

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8101"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "4"))


CONFIG = Config()
