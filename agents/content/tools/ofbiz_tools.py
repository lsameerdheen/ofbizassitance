# tools/ofbiz_tools.py
"""High-level content tools for the OFBiz domain subagents.

Every tool:
  - accepts a Pydantic-validated signature (LLM-friendly)
  - returns a JSON-serialisable dict
  - raises ``ToolException`` on a hard failure or an R-CNT guard-rail breach
  - talks to the OFBiz MCP server over Streamable HTTP

The generated MCP server (``ofbiz-mcp/src/apiserver/server.py``) exposes the
content services on one mount:

  - ``/mcp/content`` - content, data resources, content approvals, web sites,
    path aliases, surveys and survey responses
  - ``/mcp/common``  - read-only ``performFind`` lookups

The domain document (``docdev/content_domain.md``) is a table catalogue only
and the reference ``content.md`` states no business rules, so every R-CNT
structural invariant is derived from OFBiz entity semantics and is
``TODO-REVIEW`` (see ``skills/_shared/02-guard-rails.md``).

Notable catalogue facts and substitutions (documented in
``skills/assets/content-domain.md`` and ``GENERATION_REPORT.md``):

  - ``createWebPage`` and ``createWebSitePublishPoint`` are listed in the domain
    document but are **not** generated MCP tools. ``create_web_page`` writes the
    backing ``content`` + ``web_site_content`` + ``web_site_path_alias`` rows;
    ``add_publish_point`` writes a ``web_site_content`` link. The dedicated
    ``web_page`` / ``web_site_publish_point`` rows are not writable.
  - ``createSurveyResponseAnswer`` is not generated. ``create_survey_response``
    passes inline ``answers`` to ``createSurveyResponse``, which creates the
    response and its answers atomically.
  - There is no ``unpublishContent`` service. Clause 8.1 writes
    ``setContentStatus`` with ``CNT_UNPUBLISHED_STATUS``; Clause 8.2 writes
    ``CNT_ARCHIVED_STATUS``.
  - ``content`` has no ``from_date`` / ``thru_date`` columns (the domain
    document's R-CNT-001 assumes they exist). Date windows are validated when
    supplied and are stored on the association rows that do have them
    (``content_assoc``, ``web_site_content``, ``web_site_path_alias``).
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

from fastmcp import Client
from langchain_core.tools import ToolException, tool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:8000").rstrip("/")
MCP_TIMEOUT = float(os.getenv("MCP_TIMEOUT", "60"))

# --------------------------------------------------------------------------- #
# Content lifecycle statuses - TODO-REVIEW (no status catalogue in the domain
# doc; status_id is a plain FK to status_item). ``publishContent`` writes
# CTNT_PUBLISHED, so both the doc's names and the service's marker are kept.
# --------------------------------------------------------------------------- #
CONTENT_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "CNT_TERMINAL_STATUSES",
        "CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED",
    ).split(",")
    if s.strip()
}

APPROVED_STATUS = os.getenv("CNT_APPROVED_STATUS", "CONTENT_APPROVED")
UNPUBLISHED_STATUS = os.getenv("CNT_UNPUBLISHED_STATUS", "CONTENT_UNPUBLISHED")
ARCHIVED_STATUS = os.getenv("CNT_ARCHIVED_STATUS", "CONTENT_ARCHIVED")

# Defaults. TODO-REVIEW: no default catalogue values are stated by the doc.
DEFAULT_CONTENT_STATUS = os.getenv("CNT_DEFAULT_CONTENT_STATUS", "CONTENT_DRAFT")
DEFAULT_CONTENT_TYPE = os.getenv("CNT_DEFAULT_CONTENT_TYPE", "DOCUMENT")
DEFAULT_DATA_RESOURCE_TYPE = os.getenv(
    "CNT_DEFAULT_DATA_RESOURCE_TYPE", "ELECTRONIC_TEXT"
)
DEFAULT_WEB_SITE_CONTENT_TYPE = os.getenv(
    "CNT_DEFAULT_WEB_SITE_CONTENT_TYPE", "PUBLISH_POINT"
)
DEFAULT_PUBLISH_POINT_TYPE = os.getenv("CNT_PUBLISH_POINT_TYPE", "PUBLISH_POINT")
DEFAULT_SURVEY_QUESTION_TYPE = os.getenv(
    "CNT_DEFAULT_SURVEY_QUESTION_TYPE", "OPTION"
)
DEFAULT_SURVEY_QUESTION_CATEGORY = os.getenv(
    "CNT_DEFAULT_SURVEY_QUESTION_CATEGORY", "GENERAL"
)
DEFAULT_CURRENCY = os.getenv("CNT_DEFAULT_CURRENCY", "USD")

# --------------------------------------------------------------------------- #
# MCP plumbing
# --------------------------------------------------------------------------- #
def _clean(args: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in args.items() if v is not None}


def _decode(result: Any) -> Any:
    """Turn a FastMCP CallToolResult into plain JSON data."""
    if result is None:
        return {}
    if not getattr(result, "content", None):
        return {}
    parts: list[str] = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    raw = "\n".join(parts) if parts else ""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}
    if isinstance(data, dict):
        message = str(data.get("responseMessage", "")).lower()
        if message in ("error", "fail", "failure"):
            raise ToolException(
                f"OFBiz service error: {data.get('errorMessage') or data}"
            )
    return data


async def _call(domain: str, tool_name: str, **args: Any) -> Any:
    """Invoke a single OFBiz service exposed by ``<base>/mcp/<domain>``."""
    url = f"{MCP_BASE_URL}/mcp/{domain}"
    try:
        async with Client(url) as client:
            result = await client.call_tool(tool_name, _clean(args))
    except ToolException:
        raise
    except Exception as exc:  # transport / protocol failure
        raise ToolException(f"OFBiz MCP {domain}.{tool_name} failed: {exc}") from exc
    return _decode(result)


def _rows(result: Any) -> list[dict[str, Any]]:
    """Best-effort extraction of a row list from an OFBiz service response."""
    if isinstance(result, list):
        return [r for r in result if isinstance(r, dict)]
    if isinstance(result, dict):
        for key in ("data", "rows", "result", "list", "_ENTITY_LIST_", "records"):
            value = result.get(key)
            if isinstance(value, list):
                return [r for r in value if isinstance(r, dict)]
            if isinstance(value, dict):
                nested = _rows(value)
                if nested:
                    return nested
        if "raw" in result:
            try:
                return _rows(json.loads(result["raw"]))
            except (json.JSONDecodeError, TypeError):
                return []
    return []


async def _find_rows(entity: str, conditions: dict[str, Any]) -> list[dict[str, Any]]:
    input_fields = [
        {"fieldName": k, "fieldValue": v, "operator": "equals"}
        for k, v in conditions.items() if v is not None
    ]
    result = await _call(
        "common",
        "performFind",
        entityName=entity,
        inputFields=input_fields,
        noConditionFind="N",
    )
    return _rows(result)


async def _first(entity: str, conditions: dict[str, Any]) -> dict[str, Any]:
    rows = await _find_rows(entity, conditions)
    return rows[0] if rows else {}


def _num(value: Any, default: float | None = 0.0) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _id_of(result: Any, key: str) -> str | None:
    if isinstance(result, dict):
        data = result.get("data")
        if isinstance(data, dict) and data.get(key):
            return str(data[key])
        if result.get(key):
            return str(result[key])
    return None


def _truthy(value: Any) -> bool:
    return str(value or "").strip().upper() in ("Y", "YES", "TRUE", "1")


def _to_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _validate_window(
    from_date: Any,
    thru_date: Any,
    rule: str = "R-CNT-001",
) -> None:
    """R-CNT-001: from_date must be earlier than thru_date when both are set."""
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    if start is not None and end is not None and start >= end:
        raise ToolException(
            f"{rule}: from_date ({from_date}) must be earlier than "
            f"thru_date ({thru_date})"
        )


async def _created_id(
    result: Any,
    key: str,
    entity: str,
    conditions: dict[str, Any],
) -> str | None:
    """Resolve the id of a freshly created row, falling back to performFind."""
    value = _id_of(result, key)
    if value:
        return value
    row = await _first(entity, conditions)
    return str(row.get(key)) if row.get(key) else None


# --------------------------------------------------------------------------- #
# Lookup / guard-rail helpers
# --------------------------------------------------------------------------- #
async def _require_content(content_id: str) -> dict[str, Any]:
    row = await _first("Content", {"contentId": content_id})
    if not row:
        raise ToolException(f"content {content_id} was not found")
    return row


def _content_status(content: dict[str, Any]) -> str:
    status = str(content.get("statusId") or "").upper()
    return status or DEFAULT_CONTENT_STATUS


def _content_is_terminal(content: dict[str, Any]) -> bool:
    return _content_status(content) in CONTENT_TERMINAL_STATUSES


def _content_is_archived(content: dict[str, Any]) -> bool:
    return _content_status(content) == ARCHIVED_STATUS.upper()


def _content_is_published(content: dict[str, Any]) -> bool:
    return _content_status(content) in (CONTENT_TERMINAL_STATUSES - {ARCHIVED_STATUS.upper()})


async def _require_mutable_content(content_id: str) -> dict[str, Any]:
    """R-CNT-IMM: terminal content is read-only except the reversal path."""
    content = await _require_content(content_id)
    if _content_is_archived(content):
        raise ToolException(
            f"R-CNT-IMM: content {content_id} is archived and read-only except "
            "the Clause 8.1 / 8.2 reversal path"
        )
    if _content_is_terminal(content):
        raise ToolException(
            f"R-CNT-IMM: content {content_id} is in terminal status "
            f"{_content_status(content)} and is read-only except the Clause 8.1 "
            "/ 8.2 reversal path"
        )
    return content


async def _require_approval_record(content_id: str) -> dict[str, Any]:
    """R-CNT-002: content must have a content_approval row before publishing."""
    row = await _first("ContentApproval", {"contentId": content_id})
    if not row:
        raise ToolException(
            f"R-CNT-002: content {content_id} has no content_approval record; "
            "run approve_content before publish_content"
        )
    return row


async def _require_web_site(web_site_id: str) -> dict[str, Any]:
    row = await _first("WebSite", {"webSiteId": web_site_id})
    if not row:
        raise ToolException(f"web site {web_site_id} was not found")
    return row


async def _alias_conflict(
    web_site_id: str,
    path_alias: str,
    exclude_from_date: str | None = None,
) -> dict[str, Any] | None:
    """R-CNT-003: a path alias is unique per web site."""
    if not path_alias:
        return None
    rows = await _find_rows(
        "WebSitePathAlias",
        {"webSiteId": web_site_id, "pathAlias": path_alias},
    )
    for row in rows:
        if exclude_from_date and str(row.get("fromDate")) == str(exclude_from_date):
            continue
        return row
    return None


async def _require_survey(survey_id: str) -> dict[str, Any]:
    row = await _first("Survey", {"surveyId": survey_id})
    if not row:
        raise ToolException(f"survey {survey_id} was not found")
    return row


async def _require_question(survey_question_id: str) -> dict[str, Any]:
    row = await _first("SurveyQuestion", {"surveyQuestionId": survey_question_id})
    if not row:
        raise ToolException(f"survey question {survey_question_id} was not found")
    return row


async def _require_option(
    survey_question_id: str,
    survey_option_seq_id: str,
) -> dict[str, Any]:
    """R-CNT-004: the option must exist in survey_question_option."""
    row = await _first(
        "SurveyQuestionOption",
        {
            "surveyQuestionId": survey_question_id,
            "surveyOptionSeqId": survey_option_seq_id,
        },
    )
    if not row:
        raise ToolException(
            f"R-CNT-004: survey_question_option "
            f"{survey_question_id}/{survey_option_seq_id} was not found"
        )
    return row


async def _require_response(survey_response_id: str) -> dict[str, Any]:
    """R-CNT-005: an answer must reference an existing survey_response."""
    row = await _first("SurveyResponse", {"surveyResponseId": survey_response_id})
    if not row:
        raise ToolException(
            f"R-CNT-005: survey response {survey_response_id} was not found"
        )
    return row


def _validate_answers(answers: Any) -> list[dict[str, Any]]:
    """Normalise the inline answer list handed to createSurveyResponse."""
    if answers is None:
        return []
    if isinstance(answers, str):
        try:
            answers = json.loads(answers)
        except json.JSONDecodeError as exc:
            raise ToolException(f"answers must be JSON: {exc}") from exc
    if not isinstance(answers, list):
        raise ToolException("answers must be a list of answer objects")
    normalised: list[dict[str, Any]] = []
    for answer in answers:
        if not isinstance(answer, dict):
            raise ToolException("each answer must be an object")
        if not answer.get("surveyQuestionId") and answer.get("survey_question_id"):
            answer["surveyQuestionId"] = answer["survey_question_id"]
        if not answer.get("surveyQuestionId"):
            raise ToolException("each answer needs surveyQuestionId")
        if not answer.get("surveyOptionSeqId") and answer.get("survey_option_seq_id"):
            answer["surveyOptionSeqId"] = answer["survey_option_seq_id"]
        normalised.append(answer)
    return normalised


# --------------------------------------------------------------------------- #
# Clause 5.1 / 5.2 - authoring
# --------------------------------------------------------------------------- #
class CreateContentArgs(BaseModel):
    content_id: str | None = Field(None, description="Content ID (auto if omitted)")
    content_name: str = Field(..., description="Content name")
    content_type_id: str | None = Field(None, description="Content type, e.g. DOCUMENT")
    description: str | None = Field(None, description="Description")
    status_id: str | None = Field(None, description="Content status")
    data_resource_id: str | None = Field(None, description="Backing DataResource ID")
    locale_string: str | None = Field(None, description="Locale, e.g. en_US")
    mime_type_id: str | None = Field(None, description="MIME type")
    character_set_id: str | None = Field(None, description="Character set")
    created_by_user_login: str | None = Field(None, description="Author login")
    from_date: str | None = Field(
        None, description="Valid-from date (ISO); stored on associations (R-CNT-001)"
    )
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("create_content", args_schema=CreateContentArgs)
async def create_content(**kwargs) -> dict:
    """Create content (Clause 5.1, approval required)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-CNT-001")
    status = str(kwargs.get("status_id") or DEFAULT_CONTENT_STATUS).upper()

    result = await _call(
        "content",
        "createContent",
        contentId=kwargs.get("content_id"),
        contentName=kwargs.get("content_name"),
        contentTypeId=kwargs.get("content_type_id") or DEFAULT_CONTENT_TYPE,
        description=kwargs.get("description"),
        statusId=status,
        dataResourceId=kwargs.get("data_resource_id"),
        localeString=kwargs.get("locale_string"),
        mimeTypeId=kwargs.get("mime_type_id"),
        characterSetId=kwargs.get("character_set_id"),
        createdByUserLogin=kwargs.get("created_by_user_login"),
    )

    content_id = await _created_id(
        result, "contentId", "Content", {"contentName": kwargs.get("content_name")}
    )
    if not content_id:
        raise ToolException(
            "content was created but its contentId could not be resolved; look it "
            "up before continuing"
        )

    return {
        "intent": "content",
        "content_id": content_id,
        "content_name": kwargs.get("content_name"),
        "content_type_id": kwargs.get("content_type_id") or DEFAULT_CONTENT_TYPE,
        "status_id": status,
        "is_terminal": status in CONTENT_TERMINAL_STATUSES,
        "is_published": status in CONTENT_TERMINAL_STATUSES - {ARCHIVED_STATUS.upper()},
        "is_archived": status == ARCHIVED_STATUS.upper(),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createContent",
        "service_note": (
            "content has no from_date/thru_date columns; the window is validated "
            "and carried on the association rows"
        ),
        "raw": result,
    }


class CreateDataResourceArgs(BaseModel):
    data_resource_id: str | None = Field(None, description="DataResource ID")
    data_resource_name: str = Field(..., description="Data resource name")
    data_resource_type_id: str | None = Field(
        None, description="DataResourceType, e.g. ELECTRONIC_TEXT"
    )
    mime_type_id: str | None = Field(None, description="MIME type")
    locale_string: str | None = Field(None, description="Locale")
    character_set_id: str | None = Field(None, description="Character set")
    status_id: str | None = Field(None, description="Status")
    is_public: str | None = Field(None, description="Y/N public flag")
    data_category_id: str | None = Field(None, description="Data category")
    object_info: str | None = Field(None, description="External object info")
    survey_id: str | None = Field(None, description="Survey ID when applicable")
    survey_response_id: str | None = Field(None, description="Survey response ID")


@tool("create_data_resource", args_schema=CreateDataResourceArgs)
async def create_data_resource(**kwargs) -> dict:
    """Create a data resource backing content (Clause 5.1, approval required)."""
    result = await _call(
        "content",
        "createDataResource",
        dataResourceId=kwargs.get("data_resource_id"),
        dataResourceName=kwargs.get("data_resource_name"),
        dataResourceTypeId=(
            kwargs.get("data_resource_type_id") or DEFAULT_DATA_RESOURCE_TYPE
        ),
        mimeTypeId=kwargs.get("mime_type_id"),
        localeString=kwargs.get("locale_string"),
        characterSetId=kwargs.get("character_set_id"),
        statusId=kwargs.get("status_id"),
        isPublic=kwargs.get("is_public"),
        dataCategoryId=kwargs.get("data_category_id"),
        objectInfo=kwargs.get("object_info"),
        surveyId=kwargs.get("survey_id"),
        surveyResponseId=kwargs.get("survey_response_id"),
    )

    data_resource_id = await _created_id(
        result,
        "dataResourceId",
        "DataResource",
        {"dataResourceName": kwargs.get("data_resource_name")},
    )
    if not data_resource_id:
        raise ToolException(
            "data resource was created but its dataResourceId could not be "
            "resolved; look it up before continuing"
        )

    return {
        "intent": "data_resource",
        "data_resource_id": data_resource_id,
        "data_resource_type_id": (
            kwargs.get("data_resource_type_id") or DEFAULT_DATA_RESOURCE_TYPE
        ),
        "is_public": _truthy(kwargs.get("is_public")),
        "approval_required": True,
        "service": "createDataResource",
        "raw": result,
    }


class AssociateContentArgs(BaseModel):
    content_id: str = Field(..., description="Parent content ID")
    content_id_to: str = Field(..., description="Child content ID")
    content_assoc_type_id: str | None = Field(None, description="Association type")
    content_assoc_predicate_id: str | None = Field(None, description="Predicate")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    sequence_num: int | None = Field(None, description="Sequence number")


@tool("associate_content", args_schema=AssociateContentArgs)
async def associate_content(**kwargs) -> dict:
    """Associate two content records (Clause 5.1, R-CNT-IMM)."""
    content_id = kwargs["content_id"]
    await _require_mutable_content(content_id)
    await _require_content(kwargs["content_id_to"])
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-CNT-001")

    result = await _call(
        "content",
        "createContentAssoc",
        contentId=content_id,
        contentIdTo=kwargs["content_id_to"],
        contentAssocTypeId=kwargs.get("content_assoc_type_id"),
        contentAssocPredicateId=kwargs.get("content_assoc_predicate_id"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        sequenceNum=kwargs.get("sequence_num"),
    )
    return {
        "intent": "content_assoc",
        "content_id": content_id,
        "content_id_to": kwargs["content_id_to"],
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createContentAssoc",
        "raw": result,
    }


class ApproveContentArgs(BaseModel):
    content_id: str = Field(..., description="Content ID")
    party_id: str | None = Field(None, description="Approver party ID")
    role_type_id: str | None = Field(None, description="Approver role type")
    approval_status_id: str | None = Field(
        None, description="Approval status; defaults to CNT_APPROVED_STATUS"
    )
    comments: str | None = Field(None, description="Approval comments")
    approval_date: str | None = Field(None, description="Approval date (ISO)")
    content_revision_seq_id: str | None = Field(None, description="Revision sequence")
    sequence_num: int | None = Field(None, description="Sequence number")


@tool("approve_content", args_schema=ApproveContentArgs)
async def approve_content(**kwargs) -> dict:
    """Record a content_approval row (Clause 5.2, R-CNT-002)."""
    content_id = kwargs["content_id"]
    await _require_mutable_content(content_id)
    approval_status = str(
        kwargs.get("approval_status_id") or APPROVED_STATUS
    ).upper()

    result = await _call(
        "content",
        "createContentApproval",
        contentId=content_id,
        partyId=kwargs.get("party_id"),
        roleTypeId=kwargs.get("role_type_id"),
        approvalStatusId=approval_status,
        comments=kwargs.get("comments"),
        approvalDate=kwargs.get("approval_date") or _now_iso(),
        contentRevisionSeqId=kwargs.get("content_revision_seq_id"),
        sequenceNum=kwargs.get("sequence_num"),
    )

    content_approval_id = await _created_id(
        result,
        "contentApprovalId",
        "ContentApproval",
        {"contentId": content_id, "approvalStatusId": approval_status},
    )
    return {
        "intent": "content_approval",
        "content_approval_id": content_approval_id,
        "content_id": content_id,
        "approval_status_id": approval_status,
        "party_id": kwargs.get("party_id"),
        "approval_required": True,
        "service": "createContentApproval",
        "sod_note": (
            "segregation of duties: authoring and approval SHOULD use different "
            "logins (mirrors content_approval)"
        ),
        "raw": result,
    }


class PublishContentArgs(BaseModel):
    content_id: str = Field(..., description="Content ID")


@tool("publish_content", args_schema=PublishContentArgs)
async def publish_content(**kwargs) -> dict:
    """Publish approved content (R-CNT-002, R-CNT-IMM, interrupt on)."""
    content_id = kwargs["content_id"]
    content = await _require_content(content_id)
    if _content_is_archived(content):
        raise ToolException(
            f"R-CNT-IMM: content {content_id} is archived and cannot be published "
            "without the Clause 8.1 reversal path"
        )
    if _content_is_published(content):
        return {
            "intent": "publish_content",
            "content_id": content_id,
            "status_id": _content_status(content),
            "is_published": True,
            "is_terminal": True,
            "approval_required": True,
            "service": "publishContent",
            "idempotent": True,
        }

    approval = await _require_approval_record(content_id)

    result = await _call("content", "publishContent", content=content_id)
    updated = await _require_content(content_id)
    return {
        "intent": "publish_content",
        "content_id": content_id,
        "content_approval_id": approval.get("contentApprovalId"),
        "approval_exists": True,
        "status_id": _content_status(updated),
        "is_published": _content_is_published(updated),
        "is_terminal": _content_is_terminal(updated),
        "is_archived": _content_is_archived(updated),
        "approval_required": True,
        "service": "publishContent",
        "raw": result,
    }


class GetContentArgs(BaseModel):
    content_id: str = Field(..., description="Content ID")
    caretaker_party_id: str | None = Field(
        None, description="Optional party to confirm read access"
    )


@tool("get_content", args_schema=GetContentArgs)
async def get_content(**kwargs) -> dict:
    """Read a content record with its approval and data resource."""
    content_id = kwargs["content_id"]
    content = await _require_content(content_id)
    approval = await _first("ContentApproval", {"contentId": content_id})
    data_resource = {}
    if content.get("dataResourceId"):
        data_resource = await _first(
            "DataResource", {"dataResourceId": content.get("dataResourceId")}
        )
    return {
        "intent": "read",
        "content_id": content_id,
        "content_name": content.get("contentName"),
        "content_type_id": content.get("contentTypeId"),
        "status_id": _content_status(content),
        "is_terminal": _content_is_terminal(content),
        "is_published": _content_is_published(content),
        "is_archived": _content_is_archived(content),
        "data_resource_id": content.get("dataResourceId"),
        "content_approval_id": approval.get("contentApprovalId"),
        "approval_status_id": approval.get("approvalStatusId"),
        "approval_exists": bool(approval),
        "data_resource": data_resource,
        "content": content,
    }


# --------------------------------------------------------------------------- #
# Clause 6.1 / 6.2 - web
# --------------------------------------------------------------------------- #
class CreateWebSiteArgs(BaseModel):
    web_site_id: str = Field(..., description="WebSite ID")
    site_name: str = Field(..., description="Site name")
    http_host: str | None = Field(None, description="HTTP host")
    http_port: int | None = Field(None, description="HTTP port")
    https_host: str | None = Field(None, description="HTTPS host")
    https_port: int | None = Field(None, description="HTTPS port")
    enable_https: str | None = Field(None, description="Y/N HTTPS flag")
    standard_content_prefix: str | None = Field(None, description="Content prefix")
    secure_content_prefix: str | None = Field(None, description="Secure prefix")
    webapp_path: str | None = Field(None, description="Webapp path")
    product_store_id: str | None = Field(None, description="Product store")
    is_default: str | None = Field(None, description="Y/N default site flag")
    visual_theme_set_id: str | None = Field(None, description="Theme set ID")


@tool("create_web_site", args_schema=CreateWebSiteArgs)
async def create_web_site(**kwargs) -> dict:
    """Create a web site (Clause 6.1, interrupt on)."""
    result = await _call(
        "content",
        "createWebSite",
        webSiteId=kwargs["web_site_id"],
        siteName=kwargs["site_name"],
        httpHost=kwargs.get("http_host"),
        httpPort=kwargs.get("http_port"),
        httpsHost=kwargs.get("https_host"),
        httpsPort=kwargs.get("https_port"),
        enableHttps=kwargs.get("enable_https"),
        standardContentPrefix=kwargs.get("standard_content_prefix"),
        secureContentPrefix=kwargs.get("secure_content_prefix"),
        webappPath=kwargs.get("webapp_path"),
        productStoreId=kwargs.get("product_store_id"),
        isDefault=kwargs.get("is_default"),
        visualThemeSetId=kwargs.get("visual_theme_set_id"),
    )
    site = await _require_web_site(kwargs["web_site_id"])
    return {
        "intent": "web_site",
        "web_site_id": kwargs["web_site_id"],
        "web_site_name": site.get("siteName") or kwargs["site_name"],
        "http_host": site.get("httpHost"),
        "is_default": _truthy(site.get("isDefault")),
        "approval_required": True,
        "service": "createWebSite",
        "raw": result,
    }


class CreateWebPageArgs(BaseModel):
    web_site_id: str = Field(..., description="WebSite ID")
    page_name: str | None = Field(None, description="Page name")
    content_id: str | None = Field(
        None, description="Existing content ID; created from page_name if omitted"
    )
    content_name: str | None = Field(None, description="Content name when creating")
    content_type_id: str | None = Field(None, description="Content type for a new page")
    path_alias: str | None = Field(None, description="Path alias (R-CNT-003)")
    alias_to: str | None = Field(None, description="Alias target")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("create_web_page", args_schema=CreateWebPageArgs)
async def create_web_page(**kwargs) -> dict:
    """Create a web page via content + web_site_content + path alias (Clause 6.1).

    The generated server has no ``createWebPage`` tool, so this writes the
    underlying rows that a ``web_page`` record would point at.
    """
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-CNT-001")
    web_site_id = kwargs["web_site_id"]
    await _require_web_site(web_site_id)

    content_id = kwargs.get("content_id")
    content_created = False
    if content_id:
        await _require_mutable_content(content_id)
    else:
        name = kwargs.get("page_name") or kwargs.get("content_name")
        if not name:
            raise ToolException(
                "create_web_page needs content_id, or page_name/content_name to "
                "create the backing content"
            )
        raw_content = await _call(
            "content",
            "createContent",
            contentName=name,
            contentTypeId=kwargs.get("content_type_id") or DEFAULT_CONTENT_TYPE,
            statusId=DEFAULT_CONTENT_STATUS,
        )
        content_id = await _created_id(
            raw_content, "contentId", "Content", {"contentName": name}
        )
        if not content_id:
            raise ToolException(
                "backing content was created but its contentId could not be resolved"
            )
        content_created = True

    alias = kwargs.get("path_alias")
    alias_unique = True
    if alias:
        conflict = await _alias_conflict(web_site_id, alias)
        if conflict:
            raise ToolException(
                f"R-CNT-003: path alias {alias!r} already exists for web site "
                f"{web_site_id}"
            )

    raw_link = await _call(
        "content",
        "createWebSiteContent",
        webSiteId=web_site_id,
        contentId=content_id,
        webSiteContentTypeId=DEFAULT_WEB_SITE_CONTENT_TYPE,
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
    )
    raw_alias = None
    if alias:
        raw_alias = await _call(
            "content",
            "createWebSitePathAlias",
            webSiteId=web_site_id,
            pathAlias=alias,
            aliasTo=kwargs.get("alias_to"),
            contentId=content_id,
            fromDate=kwargs.get("from_date") or _now_iso(),
            thruDate=kwargs.get("thru_date"),
        )

    return {
        "intent": "web_page",
        "web_page_id": content_id,
        "web_page_name": kwargs.get("page_name"),
        "content_id": content_id,
        "content_created": content_created,
        "web_site_id": web_site_id,
        "path_alias": alias,
        "alias_unique": alias_unique,
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createContent+createWebSiteContent+createWebSitePathAlias",
        "service_substitution": (
            "createWebPage is not generated; a web_page row is represented by its "
            "content + web_site_content + web_site_path_alias rows"
        ),
        "raw": {"content": raw_content if not kwargs.get("content_id") else None,
                "web_site_content": raw_link, "path_alias": raw_alias},
    }


class AddPublishPointArgs(BaseModel):
    content_id: str = Field(..., description="Publish-point content ID")
    web_site_id: str = Field(..., description="WebSite ID")
    web_site_content_type_id: str | None = Field(
        None, description="web_site_content type; defaults to CNT_PUBLISH_POINT_TYPE"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("add_publish_point", args_schema=AddPublishPointArgs)
async def add_publish_point(**kwargs) -> dict:
    """Link a publish-point content row to a web site (Clause 6.2).

    The generated server has no ``createWebSitePublishPoint`` tool, so the
    linkage is written as a ``web_site_content`` row.
    """
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-CNT-001")
    content_id = kwargs["content_id"]
    web_site_id = kwargs["web_site_id"]
    await _require_mutable_content(content_id)
    await _require_web_site(web_site_id)

    content_type = (
        kwargs.get("web_site_content_type_id") or DEFAULT_PUBLISH_POINT_TYPE
    ).upper()
    result = await _call(
        "content",
        "createWebSiteContent",
        webSiteId=web_site_id,
        contentId=content_id,
        webSiteContentTypeId=content_type,
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "publish_point",
        "publish_point_id": content_id,
        "content_id": content_id,
        "web_site_id": web_site_id,
        "web_site_content_type_id": content_type,
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createWebSiteContent",
        "service_substitution": (
            "createWebSitePublishPoint is not generated; the publish point is a "
            "web_site_content link, so template columns are not writable"
        ),
        "raw": result,
    }


class AddPathAliasArgs(BaseModel):
    web_site_id: str = Field(..., description="WebSite ID")
    path_alias: str = Field(..., description="Path alias (R-CNT-003)")
    alias_to: str | None = Field(None, description="Alias target")
    content_id: str | None = Field(None, description="Target content ID")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("add_path_alias", args_schema=AddPathAliasArgs)
async def add_path_alias(**kwargs) -> dict:
    """Add a unique path alias to a web site (Clause 6.2, R-CNT-003)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-CNT-001")
    web_site_id = kwargs["web_site_id"]
    path_alias = kwargs["path_alias"]
    await _require_web_site(web_site_id)
    if kwargs.get("content_id"):
        await _require_mutable_content(kwargs["content_id"])

    conflict = await _alias_conflict(web_site_id, path_alias)
    if conflict:
        raise ToolException(
            f"R-CNT-003: path alias {path_alias!r} already exists for web site "
            f"{web_site_id}"
        )

    result = await _call(
        "content",
        "createWebSitePathAlias",
        webSiteId=web_site_id,
        pathAlias=path_alias,
        aliasTo=kwargs.get("alias_to"),
        contentId=kwargs.get("content_id"),
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "path_alias",
        "web_site_id": web_site_id,
        "path_alias": path_alias,
        "content_id": kwargs.get("content_id"),
        "alias_unique": True,
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createWebSitePathAlias",
        "raw": result,
    }


class GetWebSiteArgs(BaseModel):
    web_site_id: str = Field(..., description="WebSite ID")
    path_alias: str | None = Field(None, description="Optional path alias")


@tool("get_web_site", args_schema=GetWebSiteArgs)
async def get_web_site(**kwargs) -> dict:
    """Read a web site with its content links and path aliases."""
    web_site_id = kwargs["web_site_id"]
    site = await _require_web_site(web_site_id)
    aliases = await _find_rows("WebSitePathAlias", {"webSiteId": web_site_id})
    contents = await _find_rows("WebSiteContent", {"webSiteId": web_site_id})
    if kwargs.get("path_alias"):
        aliases = [
            a for a in aliases
            if str(a.get("pathAlias")) == str(kwargs["path_alias"])
        ]
    return {
        "intent": "read",
        "web_site_id": web_site_id,
        "web_site_name": site.get("siteName"),
        "http_host": site.get("httpHost"),
        "path_aliases": aliases,
        "web_site_contents": contents,
        "web_site": site,
    }


# --------------------------------------------------------------------------- #
# Clause 7.1 / 7.2 - survey
# --------------------------------------------------------------------------- #
class CreateSurveyArgs(BaseModel):
    survey_name: str = Field(..., description="Survey name")
    description: str | None = Field(None, description="Description")
    comments: str | None = Field(None, description="Comments")
    is_anonymous: str | None = Field(None, description="Y/N anonymous flag")
    allow_multiple: str | None = Field(None, description="Y/N multiple responses")
    allow_update: str | None = Field(None, description="Y/N update responses")
    submit_caption: str | None = Field(None, description="Submit caption")
    response_service: str | None = Field(None, description="Response service")


@tool("create_survey", args_schema=CreateSurveyArgs)
async def create_survey(**kwargs) -> dict:
    """Create a survey (Clause 7.1, approval required)."""
    result = await _call(
        "content",
        "createSurvey",
        surveyName=kwargs["survey_name"],
        description=kwargs.get("description"),
        comments=kwargs.get("comments"),
        isAnonymous=kwargs.get("is_anonymous"),
        allowMultiple=kwargs.get("allow_multiple"),
        allowUpdate=kwargs.get("allow_update"),
        submitCaption=kwargs.get("submit_caption"),
        responseService=kwargs.get("response_service"),
    )
    survey_id = await _created_id(
        result, "surveyId", "Survey", {"surveyName": kwargs["survey_name"]}
    )
    if not survey_id:
        raise ToolException(
            "survey was created but its surveyId could not be resolved; look it up "
            "before continuing"
        )
    return {
        "intent": "survey",
        "survey_id": survey_id,
        "survey_name": kwargs["survey_name"],
        "is_anonymous": _truthy(kwargs.get("is_anonymous")),
        "allow_multiple": _truthy(kwargs.get("allow_multiple")),
        "approval_required": True,
        "service": "createSurvey",
        "raw": result,
    }


class AddSurveyQuestionArgs(BaseModel):
    survey_id: str = Field(..., description="Survey ID")
    question: str = Field(..., description="Question text")
    description: str | None = Field(None, description="Description")
    survey_question_type_id: str | None = Field(
        None, description="Question type; defaults to CNT_DEFAULT_SURVEY_QUESTION_TYPE"
    )
    survey_question_category_id: str | None = Field(
        None, description="Question category"
    )
    hint: str | None = Field(None, description="Hint")
    format_string: str | None = Field(None, description="Format string")
    enum_type_id: str | None = Field(None, description="Enum type")
    geo_id: str | None = Field(None, description="Geo ID")


@tool("add_survey_question", args_schema=AddSurveyQuestionArgs)
async def add_survey_question(**kwargs) -> dict:
    """Add a question to a survey (Clause 7.1)."""
    survey_id = kwargs["survey_id"]
    await _require_survey(survey_id)
    result = await _call(
        "content",
        "createSurveyQuestion",
        surveyId=survey_id,
        question=kwargs["question"],
        description=kwargs.get("description"),
        surveyQuestionTypeId=(
            kwargs.get("survey_question_type_id") or DEFAULT_SURVEY_QUESTION_TYPE
        ),
        surveyQuestionCategoryId=(
            kwargs.get("survey_question_category_id")
            or DEFAULT_SURVEY_QUESTION_CATEGORY
        ),
        hint=kwargs.get("hint"),
        formatString=kwargs.get("format_string"),
        enumTypeId=kwargs.get("enum_type_id"),
        geoId=kwargs.get("geo_id"),
    )
    question_id = await _created_id(
        result, "surveyQuestionId", "SurveyQuestion", {"question": kwargs["question"]}
    )
    if not question_id:
        raise ToolException(
            "survey question was created but its surveyQuestionId could not be "
            "resolved; look it up before continuing"
        )
    return {
        "intent": "survey_question",
        "survey_id": survey_id,
        "survey_question_id": question_id,
        "question": kwargs["question"],
        "survey_question_type_id": (
            kwargs.get("survey_question_type_id") or DEFAULT_SURVEY_QUESTION_TYPE
        ),
        "approval_required": True,
        "service": "createSurveyQuestion",
        "raw": result,
    }


class AddSurveyQuestionOptionArgs(BaseModel):
    survey_question_id: str = Field(..., description="Survey question ID")
    description: str | None = Field(None, description="Option text")
    sequence_num: int | None = Field(None, description="Sequence number")
    amount_base: float | None = Field(None, description="Amount base")
    amount_base_uom_id: str | None = Field(None, description="Amount UOM")
    weight_factor: float | None = Field(None, description="Weight factor")
    duration: int | None = Field(None, description="Duration")
    duration_uom_id: str | None = Field(None, description="Duration UOM")


@tool("add_survey_question_option", args_schema=AddSurveyQuestionOptionArgs)
async def add_survey_question_option(**kwargs) -> dict:
    """Add an option to a survey question (Clause 7.1, R-CNT-004)."""
    question_id = kwargs["survey_question_id"]
    await _require_question(question_id)
    result = await _call(
        "content",
        "createSurveyQuestionOption",
        surveyQuestionId=question_id,
        description=kwargs.get("description"),
        sequenceNum=kwargs.get("sequence_num"),
        amountBase=kwargs.get("amount_base"),
        amountBaseUomId=kwargs.get("amount_base_uom_id"),
        weightFactor=kwargs.get("weight_factor"),
        duration=kwargs.get("duration"),
        durationUomId=kwargs.get("duration_uom_id"),
    )
    option = await _first(
        "SurveyQuestionOption",
        {"surveyQuestionId": question_id},
    )
    option_seq = option.get("surveyOptionSeqId")
    if not option_seq:
        raise ToolException(
            "survey question option was created but its surveyOptionSeqId could "
            "not be resolved; look it up before continuing"
        )
    return {
        "intent": "survey_question_option",
        "survey_question_id": question_id,
        "survey_question_option_id": option_seq,
        "survey_option_seq_id": option_seq,
        "option_exists": True,
        "description": kwargs.get("description"),
        "approval_required": True,
        "service": "createSurveyQuestionOption",
        "raw": result,
    }


class CreateSurveyResponseArgs(BaseModel):
    survey_id: str = Field(..., description="Survey ID")
    party_id: str | None = Field(None, description="Responding party")
    response_date: str | None = Field(None, description="Response date (ISO)")
    general_feedback: str | None = Field(None, description="General feedback")
    status_id: str | None = Field(None, description="Response status")
    answers: list[dict[str, Any]] | str | None = Field(
        None, description="Inline answers (surveyQuestionId + response fields)"
    )
    reference_id: str | None = Field(None, description="Reference ID")
    order_id: str | None = Field(None, description="Related order")
    order_item_seq_id: str | None = Field(None, description="Related order item")
    product_store_survey_id: str | None = Field(None, description="Store survey")
    data_resource_id: str | None = Field(None, description="Attached data resource")


@tool("create_survey_response", args_schema=CreateSurveyResponseArgs)
async def create_survey_response(**kwargs) -> dict:
    """Record a survey response with inline answers (Clause 7.2, R-CNT-005)."""
    survey_id = kwargs["survey_id"]
    await _require_survey(survey_id)
    answers = _validate_answers(kwargs.get("answers"))

    for answer in answers:
        question_id = answer.get("surveyQuestionId")
        if question_id:
            await _require_question(str(question_id))
        option_seq = answer.get("surveyOptionSeqId")
        if option_seq and question_id:
            await _require_option(str(question_id), str(option_seq))

    result = await _call(
        "content",
        "createSurveyResponse",
        surveyId=survey_id,
        partyId=kwargs.get("party_id"),
        responseDate=kwargs.get("response_date") or _now_iso(),
        generalFeedback=kwargs.get("general_feedback"),
        statusId=kwargs.get("status_id"),
        answers=answers or None,
        referenceId=kwargs.get("reference_id"),
        orderId=kwargs.get("order_id"),
        orderItemSeqId=kwargs.get("order_item_seq_id"),
        productStoreSurveyId=kwargs.get("product_store_survey_id"),
        dataResourceId=kwargs.get("data_resource_id"),
    )
    response_id = await _created_id(
        result,
        "surveyResponseId",
        "SurveyResponse",
        {"surveyId": survey_id, "partyId": kwargs.get("party_id")},
    )
    if not response_id:
        raise ToolException(
            "survey response was created but its surveyResponseId could not be "
            "resolved; look it up before continuing"
        )
    return {
        "intent": "survey_response",
        "survey_id": survey_id,
        "survey_response_id": response_id,
        "party_id": kwargs.get("party_id"),
        "answer_count": len(answers),
        "response_exists": True,
        "approval_required": True,
        "service": "createSurveyResponse",
        "service_substitution": (
            "createSurveyResponseAnswer is not generated; answers are written "
            "inline by createSurveyResponse"
        ),
        "raw": result,
    }


class GetSurveyArgs(BaseModel):
    survey_id: str = Field(..., description="Survey ID")
    survey_response_id: str | None = Field(None, description="Optional response ID")


@tool("get_survey", args_schema=GetSurveyArgs)
async def get_survey(**kwargs) -> dict:
    """Read a survey with its questions and (optionally) one response."""
    survey_id = kwargs["survey_id"]
    survey = await _require_survey(survey_id)
    questions = await _find_rows("SurveyQuestion", {"surveyId": survey_id})
    response: dict[str, Any] = {}
    if kwargs.get("survey_response_id"):
        response = await _require_response(kwargs["survey_response_id"])
    return {
        "intent": "read",
        "survey_id": survey_id,
        "survey_name": survey.get("surveyName"),
        "questions": questions,
        "survey": survey,
        "survey_response": response,
    }


# --------------------------------------------------------------------------- #
# Clause 8.1 / 8.2 - closure (orchestrator-owned)
# --------------------------------------------------------------------------- #
class UnpublishContentArgs(BaseModel):
    content_id: str = Field(..., description="Content ID")
    status_id: str | None = Field(
        None, description="Unpublish status; defaults to CNT_UNPUBLISHED_STATUS"
    )


@tool("unpublish_content", args_schema=UnpublishContentArgs)
async def unpublish_content(**kwargs) -> dict:
    """Unpublish content (Clause 8.1, interrupt on)."""
    content_id = kwargs["content_id"]
    content = await _require_content(content_id)
    if _content_is_archived(content):
        raise ToolException(
            f"R-CNT-IMM: content {content_id} is archived and cannot be "
            "unpublished; archival is terminal"
        )
    status = str(kwargs.get("status_id") or UNPUBLISHED_STATUS).upper()
    if _content_status(content) == status:
        return {
            "intent": "content_unpublish",
            "content_id": content_id,
            "status_id": status,
            "is_published": False,
            "is_unpublished": True,
            "is_terminal": status in CONTENT_TERMINAL_STATUSES,
            "approval_required": True,
            "service": "setContentStatus",
            "idempotent": True,
        }
    result = await _call(
        "content", "setContentStatus", contentId=content_id, statusId=status
    )
    updated = await _require_content(content_id)
    return {
        "intent": "content_unpublish",
        "content_id": content_id,
        "status_id": _content_status(updated),
        "is_published": _content_is_published(updated),
        "is_unpublished": True,
        "is_terminal": _content_is_terminal(updated),
        "approval_required": True,
        "service": "setContentStatus",
        "service_substitution": (
            "no unpublishContent service exists; Clause 8.1 writes setContentStatus "
            "with CNT_UNPUBLISHED_STATUS"
        ),
        "raw": result,
    }


class ArchiveContentArgs(BaseModel):
    content_id: str = Field(..., description="Content ID")
    status_id: str | None = Field(
        None, description="Archive status; defaults to CNT_ARCHIVED_STATUS"
    )


@tool("archive_content", args_schema=ArchiveContentArgs)
async def archive_content(**kwargs) -> dict:
    """Archive content (Clause 8.2, interrupt on)."""
    content_id = kwargs["content_id"]
    content = await _require_content(content_id)
    status = str(kwargs.get("status_id") or ARCHIVED_STATUS).upper()
    if _content_status(content) == status:
        return {
            "intent": "content_archive",
            "content_id": content_id,
            "status_id": status,
            "is_archived": True,
            "is_terminal": status in CONTENT_TERMINAL_STATUSES,
            "approval_required": True,
            "service": "setContentStatus",
            "idempotent": True,
        }
    result = await _call(
        "content", "setContentStatus", contentId=content_id, statusId=status
    )
    updated = await _require_content(content_id)
    return {
        "intent": "content_archive",
        "content_id": content_id,
        "status_id": _content_status(updated),
        "is_archived": _content_is_archived(updated),
        "is_terminal": _content_is_terminal(updated),
        "approval_required": True,
        "service": "setContentStatus",
        "service_substitution": (
            "no archiveContent service exists; Clause 8.2 writes setContentStatus "
            "with CNT_ARCHIVED_STATUS"
        ),
        "raw": result,
    }


# --------------------------------------------------------------------------- #
# Per-subagent tool groups (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
AUTHORING_TOOLS = [
    create_content,
    create_data_resource,
    associate_content,
    approve_content,
    publish_content,
    get_content,
]

WEB_TOOLS = [
    create_web_site,
    create_web_page,
    add_publish_point,
    add_path_alias,
    get_web_site,
]

SURVEY_TOOLS = [
    create_survey,
    add_survey_question,
    add_survey_question_option,
    create_survey_response,
    get_survey,
]

CLOSURE_TOOLS = [unpublish_content, archive_content]
