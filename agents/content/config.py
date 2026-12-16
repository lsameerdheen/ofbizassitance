# config.py
"""Environment configuration for the OFBiz Content domain agent.

One container per OFBiz domain: this module only knows about content,
data resources, content approvals, web sites / pages / publish points / path
aliases, and surveys / survey questions / survey responses. ``REDIS_URL``,
``QDRANT_URL`` and ``MCP_BASE_URL`` are required at import time, mirroring
``agents/orders/config.py``, ``agents/party/config.py`` and
``agents/product/config.py``.

The generated MCP server exposes the content services on one mount:

  - ``/mcp/content`` - content, data resources, approvals, web sites, surveys

Read-only lookups go through ``/mcp/common`` ``performFind``
(``ofbiz-mcp/src/apiserver/server.py``; ``docdev/content_domain.md``).
"""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Required at import (content_domain.md "Ports and environment").
REDIS_URL = os.environ.get("REDIS_URL")
QDRANT_URL = os.environ.get("QDRANT_URL")
MCP_BASE_URL = os.environ.get("MCP_BASE_URL")

if not REDIS_URL:
    raise KeyError("REDIS_URL is required at import (see agents/content/.env.example)")
if not QDRANT_URL:
    raise KeyError("QDRANT_URL is required at import (see agents/content/.env.example)")
if not MCP_BASE_URL:
    raise KeyError("MCP_BASE_URL is required at import (see agents/content/.env.example)")


@dataclass(frozen=True)
class Config:
    # --- short-term store (Redis checkpointer) ---
    redis_url: str = REDIS_URL or ""

    # --- long-term store (Qdrant) ---
    qdrant_url: str = QDRANT_URL or ""
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_content_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "./memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "./skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- OFBiz MCP: content writes, common reads ---
    mcp_base_url: str = MCP_BASE_URL or ""
    mcp_content_url: str = os.getenv("MCP_CONTENT_URL", f"{MCP_BASE_URL}/mcp/content")
    mcp_common_url: str = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
    mcp_timeout: float = float(os.getenv("MCP_TIMEOUT", "60"))

    # --- Content guard-rail defaults (TODO-REVIEW) ---
    # R-CNT-IMM terminal statuses. ``publishContent`` writes CTNT_PUBLISHED;
    # the domain document names CONTENT_PUBLISHED / CONTENT_ARCHIVED, so both
    # spellings are recognised until a domain expert confirms the catalogue.
    content_terminal_statuses: str = os.getenv(
        "CNT_TERMINAL_STATUSES",
        "CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED",
    )
    # R-CNT-002 status written by approve_content.
    approved_status: str = os.getenv("CNT_APPROVED_STATUS", "CONTENT_APPROVED")
    # Clause 8.1 status written by unpublish_content.
    unpublished_status: str = os.getenv("CNT_UNPUBLISHED_STATUS", "CONTENT_UNPUBLISHED")
    # Clause 8.2 status written by archive_content.
    archived_status: str = os.getenv("CNT_ARCHIVED_STATUS", "CONTENT_ARCHIVED")
    # Default catalogue values (TODO-REVIEW).
    default_content_status: str = os.getenv("CNT_DEFAULT_CONTENT_STATUS", "CONTENT_DRAFT")
    default_content_type: str = os.getenv("CNT_DEFAULT_CONTENT_TYPE", "DOCUMENT")
    default_data_resource_type: str = os.getenv("CNT_DEFAULT_DATA_RESOURCE_TYPE", "ELECTRONIC_TEXT")
    default_web_site_content_type: str = os.getenv("CNT_DEFAULT_WEB_SITE_CONTENT_TYPE", "PUBLISH_POINT")
    default_publish_point_type: str = os.getenv("CNT_PUBLISH_POINT_TYPE", "PUBLISH_POINT")
    default_survey_question_type: str = os.getenv("CNT_DEFAULT_SURVEY_QUESTION_TYPE", "OPTION")
    default_survey_question_category: str = os.getenv(
        "CNT_DEFAULT_SURVEY_QUESTION_CATEGORY", "GENERAL"
    )
    default_currency: str = os.getenv("CNT_DEFAULT_CURRENCY", "USD")

    # --- HTTP server ---
    port: int = int(os.getenv("PORT", "8098"))
    agent_pool_size: int = int(os.getenv("AGENT_POOL_SIZE", "1"))


CONFIG = Config()
