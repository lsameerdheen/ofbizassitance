# config.py
"""Environment configuration for the OFBiz Security domain agent.

One container per OFBiz domain: this module only knows about user logins,
security groups, permissions, user-login-to-group assignments and the
append-only login audit trail. ``REDIS_URL``, ``QDRANT_URL`` and ``MCP_BASE_URL``
are required at import time, mirroring ``agents/humanres/config.py`` and
``agents/orders/config.py``.

``docdev/security_domain.md`` assumes a ``/mcp/security`` mount. No such mount
exists in ``ofbiz-mcp/src/apiserver/server.py``; the security services are
generated into the ``party`` module (logins, groups, group-permission grants,
user-login-to-group rows) and the ``system`` module (the ``security_permission``
catalogue). ``system.py`` decorates all of its tools with ``@shipment_mcp``, so
those three tools are actually served from ``/mcp/shipment`` - see substitution
S-7 in ``skills/assets/security-domain.md``.

  - ``/mcp/party``    - user logins, security groups, grants, assignments
  - ``/mcp/shipment`` - ``createSecurityPermission`` / ``updateSecurityPermission``
  - ``/mcp/common``   - read-only ``performFind`` lookups (audit trail, checks)

``docdev/security_domain.md`` fixes port 8099, the ``user:<id>:security`` thread
key and the ``ofbiz_security_memories`` Qdrant collection.
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (security_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/security/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/security/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/security/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_security_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: party writes, shipment permission catalogue, common reads ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_party_url: str = os.getenv("MCP_PARTY_URL", f"{MCP_BASE_URL}/mcp/party")
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    # S-7: ``system.py`` registers its tools on ``shipment_mcp``. Keep the mount
    # name configurable so this can be flipped to ``system`` once the generator
    # stops mis-decorating that module.
    permission_domain: str = os.getenv("SECURITY_PERMISSION_DOMAIN", "shipment")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Security guard-rail defaults (TODO-REVIEW) ---
    # R-SEC-004: deactivation flips ``enabled`` to ``N``; the row is never
    # deleted. The column is a character(1) flag, so these are the literals.
    login_enabled_flag: str = os.getenv("SEC_ENABLED_FLAG", "Y")
    login_disabled_flag: str = os.getenv("SEC_DISABLED_FLAG", "N")
    # R-SEC-002: a login needs at least one active security group before it can
    # be enabled. ``create_user_login`` therefore starts from ``enabled='N'``.
    require_group_before_enable: bool = os.getenv(
        "SEC_REQUIRE_GROUP_BEFORE_ENABLE", "1"
    ).strip().lower() not in ("0", "false", "no")
    # Clause 7.2: archive_audit_log is a read-only export of this many days when
    # the caller does not state a window. user_login_history stays append-only.
    audit_default_window_days: int = int(os.getenv("SEC_AUDIT_WINDOW_DAYS", "90"))
    # R-SEC-006 (segregation of duties): a turn may not both change permissions
    # and read the audit trail.
    enforce_sod: bool = os.getenv("SEC_ENFORCE_SOD", "1").strip().lower() not in (
        "0",
        "false",
        "no",
    )

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8099"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "4"))


CONFIG = Config()
