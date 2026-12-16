# config.py
"""Environment configuration for the OFBiz Human Resources domain agent.

One container per OFBiz domain: this module only knows about employment,
positions, pay grades / pay history, performance reviews, training, leave and
termination. ``REDIS_URL``, ``QDRANT_URL`` and ``MCP_BASE_URL`` are required at
import time, mirroring ``agents/marketing/config.py`` and
``agents/orders/config.py``.

The generated MCP server exposes the humanres services on two mounts:

  - ``/mcp/humanres`` - employment, positions, pay, performance, training,
    leave and termination catalogues
  - ``/mcp/common``   - read-only ``performFind`` lookups

``docdev/humanres_domain.md`` fixes port 8097, the ``user:<id>:humanres``
thread key, the ``ofbiz_humanres_memories`` Qdrant collection and the
``/mcp/humanres`` write mount.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (humanres_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/humanres/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/humanres/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/humanres/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_humanres_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: humanres writes, common reads ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_humanres_url: str = os.getenv("MCP_HUMANRES_URL", f"{MCP_BASE_URL}/mcp/humanres")
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Human Resources guard-rail defaults (TODO-REVIEW) ---
    # The employment table has NO status column: an employment is terminated
    # when thru_date or termination_type_id is set (R-HR-IMM, TODO-REVIEW).
    default_role_type_from: str = os.getenv(
        "HR_DEFAULT_ROLE_TYPE_FROM", "INTERNAL_ORGANIZATIO"
    )
    default_role_type_to: str = os.getenv("HR_DEFAULT_ROLE_TYPE_TO", "EMPLOYEE")
    default_period_type: str = os.getenv("HR_DEFAULT_PERIOD_TYPE", "MONTHLY")
    default_currency: str = os.getenv("HR_DEFAULT_CURRENCY", "USD")
    default_leave_status: str = os.getenv("HR_DEFAULT_LEAVE_STATUS", "LEAVE_REQUESTED")
    leave_approved_status: str = os.getenv(
        "HR_LEAVE_APPROVED_STATUS", "LEAVE_APPROVED"
    )
    leave_rejected_status: str = os.getenv(
        "HR_LEAVE_REJECTED_STATUS", "LEAVE_REJECTED"
    )
    default_training_approval_status: str = os.getenv(
        "HR_DEFAULT_TRAINING_APPROVAL_STATUS", "TRAINING_REQUESTED"
    )
    # Comma-separated record types archive_hr_record understands (Clause 8.2).
    archive_scope: str = os.getenv(
        "HR_ARCHIVE_SCOPE", "pay_history,empl_leave,person_training,employment"
    )

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8097"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "1"))


CONFIG = Config()
