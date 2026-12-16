# tools/ofbiz_tools.py - OFBiz Other (misc / reference data) domain tools.
"""LangChain tools for the OFBiz Other domain agent.

Substitutions versus ``docdev/other_domain.md`` (see
``skills/assets/other-domain.md``):

  - OT-1  the reference services are split across four MCP mounts instead of one
          ``/mcp/common`` mount:
            ``/mcp/common``      ``performFind``, ``createDeliverable``
            ``/mcp/system``      UOM, enumeration, status item, temporal
                                 expression, note, job sandbox, entity sync
            ``/mcp/accounting``  ``createCustomTimePeriod``,
                                 ``updateCustomTimePeriod``
            ``/mcp/content``     ``createDocument``, ``createDocumentAttribute``
  - OT-2  ``createNoteData`` does not exist; the note is written with
          ``createNote`` and read back from ``NoteData``.
  - OT-3  ``createServiceConfig`` does not exist; a service configuration is a
          ``JobSandbox`` row written with ``createJobSandbox``.
  - OT-4  ``createEnumeration``, ``createCustomTimePeriod`` and
          ``createEntitySync`` do not accept their primary key. The tool writes
          the row and reads it back so the caller always gets a real ID.
  - OT-5  there is no archive / delete service for the reference tables.
          ``archive_record`` either closes a ``CustomTimePeriod``
          (``isClosed=Y``) or writes an append-only ``NoteData`` marker; it never
          deletes the row (Clause 8.1). Cross-domain tables are refused: a write
          that touches another domain's table belongs to that domain's agent.

Guard-rails R-OTH-001..005 are ``TODO-REVIEW`` because ``other.md`` is a table
catalogue only. R-OTH-IMM and R-OTH-000 are ``common``. The note / document text
is free text, so replies and the digest carry opaque IDs only.
"""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from typing import Any

from fastmcp import Client
from langchain_core.tools import ToolException, tool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:8000").rstrip("/")
MCP_TIMEOUT = float(os.getenv("MCP_TIMEOUT", "60"))

DEFAULT_UOM_TYPE = os.getenv("OTH_DEFAULT_UOM_TYPE", "OTHER_UOM")
DEFAULT_STATUS_TYPE = os.getenv("OTH_DEFAULT_STATUS_TYPE", "OTH_STATUS")
DEFAULT_PERIOD_TYPE = os.getenv("OTH_DEFAULT_PERIOD_TYPE", "FISCAL_YEAR")
DEFAULT_JOB_POOL = os.getenv("OTH_DEFAULT_JOB_POOL", "pool")
DEFAULT_JOB_STATUS = os.getenv("OTH_DEFAULT_JOB_STATUS", "SERVICE_PENDING")
ARCHIVED_ATTR = os.getenv("OTH_ARCHIVED_ATTR", "OTH_ARCHIVED")
ARCHIVED_STATUS_SUFFIX = os.getenv("OTH_ARCHIVED_STATUS_SUFFIX", "_ARCHIVED")

# Personal data and free text that must never be echoed from a row. Note and
# document text is append-only (R-OTH-005) and is not returned.
_PII_KEYS = {
    # note / document / description free text
    "note", "noteInfo", "documentText", "documentName", "description",
    "comments", "content", "deliverableName", "attrDescription", "reason",
    # party personal data (a reference row may be joined to a party)
    "userFullName", "firstName", "lastName", "middleName",
    "firstNameLocal", "lastNameLocal", "middleNameLocal", "otherLocal",
    "socialSecurityNumber", "birthDate", "passportNumber", "passportExpireDate",
    "emailAddress", "contactNumber", "address1", "address2", "city",
    "postalCode", "postalCodeExt", "stateProvinceGeoId", "countryGeoId",
    "countyGeoId", "municipalityGeoId", "houseNumber", "houseNumberExt",
    "attnName", "toName", "directions", "gender", "maritalStatusTypeId",
    "mothersMaidenName", "nickname", "personalTitle", "salutation", "suffix",
    "resumeText",
}

# Clause 8.1 - the "other" catalogue only. A cross-domain table is refused.
_ARCHIVABLE = {
    "uom": ("Uom", "uomId"),
    "uomconversiondated": ("UomConversionDated", "uomId"),
    "enumeration": ("Enumeration", "enumId"),
    "statusitem": ("StatusItem", "statusId"),
    "customtimeperiod": ("CustomTimePeriod", "customTimePeriodId"),
    "temporalexpression": ("TemporalExpression", "tempExprId"),
    "notedata": ("NoteData", "noteId"),
    "document": ("Document", "documentId"),
    "documentattribute": ("DocumentAttribute", "documentId"),
    "deliverable": ("Deliverable", "deliverableId"),
    "jobsandbox": ("JobSandbox", "jobId"),
    "entitysync": ("EntitySync", "entitySyncId"),
}

_REFERENCE_ENTITIES = {
    "uom": ("Uom", "uomId"),
    "uom_conversion": ("UomConversionDated", "uomId"),
    "enumeration": ("Enumeration", "enumTypeId"),
    "status_item": ("StatusItem", "statusId"),
    "custom_time_period": ("CustomTimePeriod", "customTimePeriodId"),
    "temporal_expression": ("TemporalExpression", "tempExprId"),
}

_ENTITY_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,60}$")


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


async def _find_all(entity: str, view_size: int = 25) -> list[dict[str, Any]]:
    result = await _call(
        "common",
        "performFind",
        entityName=entity,
        inputFields=[],
        noConditionFind="Y",
        viewSize=view_size,
    )
    return _rows(result)


async def _first(entity: str, conditions: dict[str, Any]) -> dict[str, Any]:
    rows = await _find_rows(entity, conditions)
    return rows[0] if rows else {}


def _to_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _truthy(value: Any) -> bool:
    return str(value or "").strip().upper() in ("Y", "YES", "TRUE", "1")


def _redact(row: dict[str, Any]) -> dict[str, Any]:
    """Drop personal-data and free-text fields from a row before returning it."""
    return {k: v for k, v in row.items() if k not in _PII_KEYS}


def _validate_window(from_date: Any, thru_date: Any, rule: str = "R-OTH-003") -> None:
    """``from_date`` must be earlier than ``thru_date`` when both are set."""
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    if start is not None and end is not None and start >= end:
        raise ToolException(
            f"{rule}: from_date ({from_date}) must be earlier than "
            f"thru_date ({thru_date})"
        )


def _canonical_entity(entity_name: str) -> tuple[str, str]:
    """Return ``(canonical_entity, primary_key)`` for an archived table."""
    key = str(entity_name or "").strip().replace("_", "")
    entry = _ARCHIVABLE.get(key.lower())
    if entry is None:
        allowed = ", ".join(sorted(name for name, _ in _ARCHIVABLE.values()))
        raise ToolException(
            "Clause 8.1: this agent only archives its own reference tables "
            f"({allowed}); a row owned by another domain is that domain's write"
        )
    return entry


def _marker_name(entity: str, record_id: str) -> str:
    return f"OTH_ARCHIVED::{entity}::{record_id}"


def _archive_id(entity: str, record_id: str) -> str:
    seed = f"{entity}|{record_id}|{ARCHIVED_ATTR}".encode("utf-8")
    import hashlib

    return "OTHARCH-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + (
        hashlib.sha256(seed).hexdigest()[:8]
    )


async def _marker_row(entity: str, record_id: str) -> dict[str, Any]:
    return await _first("NoteData", {"noteName": _marker_name(entity, record_id)})


async def _ensure_mutable(entity: str, record_id: str) -> None:
    """R-OTH-IMM: an archived record is read-only except via an explicit reversal."""
    canonical, _ = _canonical_entity(entity)
    if canonical == "CustomTimePeriod":
        row = await _first("CustomTimePeriod", {"customTimePeriodId": record_id})
        if _truthy(row.get("isClosed")):
            raise ToolException(
                "R-OTH-IMM: this custom time period is closed/archived and "
                "read-only; a change requires an explicit reversal"
            )
        return
    if await _marker_row(canonical, record_id):
        raise ToolException(
            f"R-OTH-IMM: {canonical} {record_id!r} is archived and read-only; "
            "a change requires an explicit reversal"
        )


async def _temporal_expression_dates(
    date1: Any, date2: Any, string1: Any,
) -> int:
    """R-OTH-004: a temporal expression must resolve to at least one date."""
    if date1 and date2:
        _validate_window(date1, date2, "R-OTH-004 (temporal expression window)")
    resolved = sum(1 for value in (date1, date2) if value)
    if not resolved and not str(string1 or "").strip():
        raise ToolException(
            "R-OTH-004: a temporal expression must resolve to at least one date "
            "(set date1/date2 or a date expression string)"
        )
    return resolved or 1


# --------------------------------------------------------------------------- #
# Reference tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateUomArgs(BaseModel):
    uom_id: str = Field(..., description="New uomId (primary key)")
    uom_type_id: str | None = Field(
        None, description=f"Existing uomTypeId (default {DEFAULT_UOM_TYPE})"
    )
    abbreviation: str | None = Field(None, description="Short label, e.g. KG")
    description: str | None = Field(None, description="Description")
    numeric_code: int | None = Field(None, description="Numeric ISO code")


@tool("create_uom", args_schema=CreateUomArgs)
async def create_uom(**kwargs) -> dict:
    """Create a unit of measure (Clause 5.1).

    R-OTH-001: ``uom_type_id`` must reference an existing ``uom_type``.
    R-OTH-000: the write requires approval.
    """
    uom_id = str(kwargs["uom_id"]).strip()
    if not uom_id:
        raise ToolException("uom_id is required")
    uom_type_id = str(kwargs.get("uom_type_id") or DEFAULT_UOM_TYPE).strip()

    if not await _first("UomType", {"uomTypeId": uom_type_id}):
        raise ToolException(
            f"R-OTH-001: uom_type_id {uom_type_id!r} does not reference an "
            "existing uom_type"
        )
    if await _first("Uom", {"uomId": uom_id}):
        raise ToolException(f"uom {uom_id!r} already exists")

    await _call(
        "system",
        "createUom",
        uomId=uom_id,
        uomTypeId=uom_type_id,
        abbreviation=kwargs.get("abbreviation"),
        description=kwargs.get("description"),
        numericCode=kwargs.get("numeric_code"),
    )
    return {
        "intent": "uom",
        "status": "SUCCESS",
        "uom_id": uom_id,
        "uom_type_id": uom_type_id,
        "uom_type_valid": True,
        "approval_required": True,
        "next_step": "Reference the new UOM with create_uom_conversion if needed.",
    }


class CreateUomConversionArgs(BaseModel):
    uom_id: str = Field(..., description="Source uomId")
    uom_id_to: str = Field(..., description="Target uomId")
    conversion_factor: float = Field(..., description="Multiplier (must be > 0)")
    from_date: str | None = Field(None, description="Effective start (ISO)")
    thru_date: str | None = Field(None, description="Effective end (ISO)")
    purpose_enum_id: str | None = Field(None, description="Purpose enumeration")
    decimal_scale: int | None = Field(None, description="Decimal scale")
    rounding_mode: str | None = Field(None, description="Rounding mode")


@tool("create_uom_conversion", args_schema=CreateUomConversionArgs)
async def create_uom_conversion(**kwargs) -> dict:
    """Create a dated UOM conversion (Clause 5.1)."""
    uom_id = str(kwargs["uom_id"]).strip()
    uom_id_to = str(kwargs["uom_id_to"]).strip()
    try:
        factor = float(kwargs["conversion_factor"])
    except (TypeError, ValueError):
        raise ToolException("conversion_factor must be a number")
    if factor <= 0:
        raise ToolException("conversion_factor must be greater than 0")

    from_date = kwargs.get("from_date") or _now_iso()
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-OTH-003 (UOM conversion window)")

    if not await _first("Uom", {"uomId": uom_id}):
        raise ToolException(f"unknown uom {uom_id!r}")
    if not await _first("Uom", {"uomId": uom_id_to}):
        raise ToolException(f"unknown uom {uom_id_to!r}")

    await _call(
        "system",
        "createUomConversionDated",
        uomId=uom_id,
        uomIdTo=uom_id_to,
        conversionFactor=factor,
        fromDate=from_date,
        thruDate=thru_date,
        purposeEnumId=kwargs.get("purpose_enum_id"),
        decimalScale=kwargs.get("decimal_scale"),
        roundingMode=kwargs.get("rounding_mode"),
    )
    return {
        "intent": "uom_conversion",
        "status": "SUCCESS",
        "uom_id": uom_id,
        "uom_id_to": uom_id_to,
        "conversion_factor": factor,
        "from_date": from_date,
        "thru_date": thru_date,
        "valid_window": True,
        "approval_required": True,
    }


class CreateEnumerationArgs(BaseModel):
    enum_type_id: str = Field(..., description="Existing enumTypeId")
    enum_code: str = Field(..., description="Code inside the enumeration type")
    description: str | None = Field(None, description="Description")
    sequence_id: str | None = Field(None, description="Sort sequence")


@tool("create_enumeration", args_schema=CreateEnumerationArgs)
async def create_enumeration(**kwargs) -> dict:
    """Create an enumeration value (Clause 5.1).

    R-OTH-002: ``enum_type_id`` must reference an existing ``enumeration_type``.
    """
    enum_type_id = str(kwargs["enum_type_id"]).strip()
    enum_code = str(kwargs["enum_code"]).strip()
    if not enum_code:
        raise ToolException("enum_code is required")

    if not await _first("EnumerationType", {"enumTypeId": enum_type_id}):
        raise ToolException(
            f"R-OTH-002: enum_type_id {enum_type_id!r} does not reference an "
            "existing enumeration_type"
        )
    if await _first("Enumeration", {"enumTypeId": enum_type_id, "enumCode": enum_code}):
        raise ToolException(
            f"enumeration {enum_type_id!r}/{enum_code!r} already exists"
        )

    await _call(
        "system",
        "createEnumeration",
        enumTypeId=enum_type_id,
        enumCode=enum_code,
        description=kwargs.get("description"),
        sequenceId=kwargs.get("sequence_id"),
    )
    created = await _first(
        "Enumeration", {"enumTypeId": enum_type_id, "enumCode": enum_code}
    )
    enum_id = created.get("enumId")
    if not enum_id:
        raise ToolException(
            "enumeration was created but could not be read back; retry the "
            "lookup with get_reference_data before referencing it"
        )
    return {
        "intent": "enumeration",
        "status": "SUCCESS",
        "enum_id": enum_id,
        "enum_type_id": enum_type_id,
        "enum_type_valid": True,
        "approval_required": True,
    }


class CreateStatusItemArgs(BaseModel):
    status_id: str = Field(..., description="New statusId (primary key)")
    status_type_id: str | None = Field(
        None, description=f"Existing statusTypeId (default {DEFAULT_STATUS_TYPE})"
    )
    status_code: str | None = Field(None, description="Status code")
    description: str | None = Field(None, description="Description")
    sequence_id: str | None = Field(None, description="Sort sequence")


@tool("create_status_item", args_schema=CreateStatusItemArgs)
async def create_status_item(**kwargs) -> dict:
    """Create a status item (Clause 5.1)."""
    status_id = str(kwargs["status_id"]).strip()
    if not status_id:
        raise ToolException("status_id is required")
    status_type_id = str(kwargs.get("status_type_id") or DEFAULT_STATUS_TYPE).strip()

    if await _first("StatusItem", {"statusId": status_id}):
        raise ToolException(f"status item {status_id!r} already exists")

    await _call(
        "system",
        "createStatusItem",
        statusId=status_id,
        statusTypeId=status_type_id,
        statusCode=kwargs.get("status_code") or status_id,
        description=kwargs.get("description"),
        sequenceId=kwargs.get("sequence_id"),
    )
    return {
        "intent": "status_item",
        "status": "SUCCESS",
        "status_id": status_id,
        "status_type_id": status_type_id,
        "approval_required": True,
    }


class CreateCustomTimePeriodArgs(BaseModel):
    period_type_id: str | None = Field(
        None, description=f"Existing periodTypeId (default {DEFAULT_PERIOD_TYPE})"
    )
    period_name: str = Field(..., description="Human-readable period name")
    period_num: int | None = Field(None, description="Period number")
    from_date: str | None = Field(None, description="Period start (ISO)")
    thru_date: str | None = Field(None, description="Period end (ISO)")
    organization_party_id: str | None = Field(None, description="Organization party")
    parent_period_id: str | None = Field(None, description="Parent period")


@tool("create_custom_time_period", args_schema=CreateCustomTimePeriodArgs)
async def create_custom_time_period(**kwargs) -> dict:
    """Create a custom time period (Clause 5.2).

    R-OTH-003: ``from_date`` must be earlier than ``thru_date`` when both are set.
    """
    period_name = str(kwargs["period_name"]).strip()
    if not period_name:
        raise ToolException("period_name is required")
    period_type_id = str(kwargs.get("period_type_id") or DEFAULT_PERIOD_TYPE).strip()
    from_date = kwargs.get("from_date")
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-OTH-003 (custom time period)")

    if not await _first("PeriodType", {"periodTypeId": period_type_id}):
        raise ToolException(f"unknown period_type {period_type_id!r}")

    await _call(
        "accounting",
        "createCustomTimePeriod",
        periodTypeId=period_type_id,
        periodName=period_name,
        periodNum=kwargs.get("period_num"),
        fromDate=from_date,
        thruDate=thru_date,
        organizationPartyId=kwargs.get("organization_party_id"),
        parentPeriodId=kwargs.get("parent_period_id"),
    )
    created = await _first(
        "CustomTimePeriod",
        {"periodTypeId": period_type_id, "periodName": period_name},
    )
    period_id = created.get("customTimePeriodId")
    if not period_id:
        raise ToolException(
            "custom time period was created but could not be read back; retry "
            "the lookup with get_reference_data before referencing it"
        )
    return {
        "intent": "custom_time_period",
        "status": "SUCCESS",
        "custom_time_period_id": period_id,
        "period_type_id": period_type_id,
        "period_name": period_name,
        "from_date": from_date,
        "thru_date": thru_date,
        "valid_window": True,
        "approval_required": True,
    }


class CreateTemporalExpressionArgs(BaseModel):
    temp_expr_id: str = Field(..., description="New tempExprId (primary key)")
    temp_expr_type_id: str = Field(..., description="Existing tempExprTypeId")
    date1: str | None = Field(None, description="First date (ISO)")
    date2: str | None = Field(None, description="Second date (ISO)")
    string1: str | None = Field(None, description="Date expression string")
    string2: str | None = Field(None, description="Second expression string")
    integer1: int | None = Field(None, description="First integer")
    integer2: int | None = Field(None, description="Second integer")
    description: str | None = Field(None, description="Description")


@tool("create_temporal_expression", args_schema=CreateTemporalExpressionArgs)
async def create_temporal_expression(**kwargs) -> dict:
    """Create a temporal expression (Clause 5.2).

    R-OTH-004: the expression must resolve to at least one date.
    """
    temp_expr_id = str(kwargs["temp_expr_id"]).strip()
    temp_expr_type_id = str(kwargs["temp_expr_type_id"]).strip()
    if not temp_expr_id:
        raise ToolException("temp_expr_id is required")
    if not temp_expr_type_id:
        raise ToolException("temp_expr_type_id is required")
    if await _first("TemporalExpression", {"tempExprId": temp_expr_id}):
        raise ToolException(f"temporal expression {temp_expr_id!r} already exists")

    dates_resolved = await _temporal_expression_dates(
        kwargs.get("date1"), kwargs.get("date2"), kwargs.get("string1")
    )

    await _call(
        "system",
        "createTemporalExpression",
        tempExprId=temp_expr_id,
        tempExprTypeId=temp_expr_type_id,
        date1=kwargs.get("date1"),
        date2=kwargs.get("date2"),
        string1=kwargs.get("string1"),
        string2=kwargs.get("string2"),
        integer1=kwargs.get("integer1"),
        integer2=kwargs.get("integer2"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "temporal_expression",
        "status": "SUCCESS",
        "temp_expr_id": temp_expr_id,
        "temp_expr_type_id": temp_expr_type_id,
        "dates_resolved": dates_resolved,
        "resolves_to_date": True,
        "approval_required": True,
    }


class GetReferenceDataArgs(BaseModel):
    reference_type: str = Field(
        ...,
        description=(
            "One of: uom, uom_conversion, enumeration, status_item, "
            "custom_time_period, temporal_expression"
        ),
    )
    reference_id: str | None = Field(None, description="Primary key to read")
    reference_id_2: str | None = Field(None, description="Second key (conversion target)")


@tool("get_reference_data", args_schema=GetReferenceDataArgs)
async def get_reference_data(**kwargs) -> dict:
    """Read reference data (Clause 5.1). Read-only; no approval required."""
    reference_type = str(kwargs["reference_type"]).strip().lower()
    entry = _REFERENCE_ENTITIES.get(reference_type)
    if entry is None:
        raise ToolException(
            "reference_type must be one of: " + ", ".join(sorted(_REFERENCE_ENTITIES))
        )
    entity, key = entry
    reference_id = kwargs.get("reference_id")
    if reference_id:
        rows = await _find_rows(entity, {key: reference_id})
    else:
        rows = await _find_all(entity)
    return {
        "intent": "reference_lookup",
        "status": "SUCCESS",
        "reference_type": reference_type,
        "reference_id": reference_id,
        "entity_name": entity,
        "count": len(rows),
        "rows": [_redact(r) for r in rows[:25]],
        "mutated": False,
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Document / config tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class CreateNoteArgs(BaseModel):
    note: str = Field(..., description="Note body (append-only, R-OTH-005)")
    note_name: str = Field(..., description="Note name / subject")
    party_id: str | None = Field(None, description="Party the note belongs to")


@tool("create_note", args_schema=CreateNoteArgs)
async def create_note(**kwargs) -> dict:
    """Append a note (Clause 6.1).

    R-OTH-005: ``note_data`` is append-only. There is no update or delete tool.
    """
    note = str(kwargs["note"]).strip()
    note_name = str(kwargs["note_name"]).strip()
    if not note:
        raise ToolException("note is required")
    if not note_name:
        raise ToolException("note_name is required")

    await _call(
        "system",
        "createNote",
        note=note,
        noteName=note_name,
        partyId=kwargs.get("party_id"),
    )
    rows = await _find_rows("NoteData", {"noteName": note_name})
    rows.sort(key=lambda r: str(r.get("noteDateTime") or ""), reverse=True)
    note_id = rows[0].get("noteId") if rows else None
    if not note_id:
        raise ToolException(
            "note was created but could not be read back; retry the lookup "
            "with perform_find on NoteData"
        )
    return {
        "intent": "note_data",
        "status": "SUCCESS",
        "note_id": note_id,
        "note_name": note_name,
        "party_id": kwargs.get("party_id"),
        "note_updated": False,
        "note_deleted": False,
        "approval_required": True,
        "next_step": (
            "note_data is append-only (R-OTH-005); add a new note instead of "
            "editing this one."
        ),
    }


class CreateDocumentArgs(BaseModel):
    document_id: str = Field(..., description="New documentId (primary key)")
    document_type_id: str | None = Field(None, description="Document type")
    document_location: str | None = Field(None, description="Storage location")
    comments: str | None = Field(None, description="Free-text comments")
    document_text: str | None = Field(None, description="Inline document text")
    date_created: str | None = Field(None, description="Creation timestamp (ISO)")


@tool("create_document", args_schema=CreateDocumentArgs)
async def create_document(**kwargs) -> dict:
    """Create a document (Clause 6.1)."""
    document_id = str(kwargs["document_id"]).strip()
    if not document_id:
        raise ToolException("document_id is required")
    if await _first("Document", {"documentId": document_id}):
        raise ToolException(f"document {document_id!r} already exists")

    await _call(
        "content",
        "createDocument",
        documentId=document_id,
        documentTypeId=kwargs.get("document_type_id"),
        documentLocation=kwargs.get("document_location"),
        comments=kwargs.get("comments"),
        documentText=kwargs.get("document_text"),
        dateCreated=kwargs.get("date_created") or _now_iso(),
    )
    return {
        "intent": "document",
        "status": "SUCCESS",
        "document_id": document_id,
        "document_type_id": kwargs.get("document_type_id"),
        "approval_required": True,
        "next_step": "Add metadata with create_document_attribute.",
    }


class CreateDocumentAttributeArgs(BaseModel):
    document_id: str = Field(..., description="Existing documentId")
    attr_name: str = Field(..., description="Attribute name")
    attr_value: str | None = Field(None, description="Attribute value")
    attr_description: str | None = Field(None, description="Attribute description")


@tool("create_document_attribute", args_schema=CreateDocumentAttributeArgs)
async def create_document_attribute(**kwargs) -> dict:
    """Add an attribute to a document (Clause 6.1)."""
    document_id = str(kwargs["document_id"]).strip()
    attr_name = str(kwargs["attr_name"]).strip()
    if not attr_name:
        raise ToolException("attr_name is required")
    if not await _first("Document", {"documentId": document_id}):
        raise ToolException(f"unknown document {document_id!r}")
    await _ensure_mutable("Document", document_id)

    await _call(
        "content",
        "createDocumentAttribute",
        documentId=document_id,
        attrName=attr_name,
        attrValue=kwargs.get("attr_value"),
        attrDescription=kwargs.get("attr_description"),
    )
    return {
        "intent": "document_attribute",
        "status": "SUCCESS",
        "document_id": document_id,
        "attr_name": attr_name,
        "approval_required": True,
    }


class CreateDeliverableArgs(BaseModel):
    deliverable_id: str = Field(..., description="New deliverableId (primary key)")
    deliverable_name: str = Field(..., description="Deliverable name")
    deliverable_type_id: str | None = Field(None, description="Deliverable type")
    description: str | None = Field(None, description="Description")


@tool("create_deliverable", args_schema=CreateDeliverableArgs)
async def create_deliverable(**kwargs) -> dict:
    """Create a deliverable (Clause 6.1)."""
    deliverable_id = str(kwargs["deliverable_id"]).strip()
    deliverable_name = str(kwargs["deliverable_name"]).strip()
    if not deliverable_id:
        raise ToolException("deliverable_id is required")
    if not deliverable_name:
        raise ToolException("deliverable_name is required")
    if await _first("Deliverable", {"deliverableId": deliverable_id}):
        raise ToolException(f"deliverable {deliverable_id!r} already exists")

    await _call(
        "common",
        "createDeliverable",
        deliverableId=deliverable_id,
        deliverableName=deliverable_name,
        deliverableTypeId=kwargs.get("deliverable_type_id"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "deliverable",
        "status": "SUCCESS",
        "deliverable_id": deliverable_id,
        "deliverable_type_id": kwargs.get("deliverable_type_id"),
        "approval_required": True,
    }


class CreateServiceConfigArgs(BaseModel):
    job_id: str = Field(..., description="New jobId (service configuration key)")
    service_name: str = Field(..., description="OFBiz service the job runs")
    job_name: str | None = Field(None, description="Human-readable job name")
    pool_id: str | None = Field(None, description=f"Job pool (default {DEFAULT_JOB_POOL})")
    run_time: str | None = Field(None, description="First run time (ISO)")
    recurrence_info_id: str | None = Field(None, description="Recurrence info")
    temp_expr_id: str | None = Field(None, description="Temporal expression for recurrence")
    auth_user_login_id: str | None = Field(None, description="Run-as user login")
    runtime_data_id: str | None = Field(None, description="Runtime data handle")


@tool("create_service_config", args_schema=CreateServiceConfigArgs)
async def create_service_config(**kwargs) -> dict:
    """Create a service / job configuration (Clause 6.2).

    OT-3: the configuration is a ``JobSandbox`` row (``createJobSandbox``).
    Requires human confirmation (``interrupt_on`` in ``agent.py``).
    """
    job_id = str(kwargs["job_id"]).strip()
    service_name = str(kwargs["service_name"]).strip()
    if not job_id:
        raise ToolException("job_id is required")
    if not service_name:
        raise ToolException("service_name is required")
    if await _first("JobSandbox", {"jobId": job_id}):
        raise ToolException(f"job {job_id!r} already exists")

    pool_id = str(kwargs.get("pool_id") or DEFAULT_JOB_POOL).strip()
    await _call(
        "system",
        "createJobSandbox",
        jobId=job_id,
        jobName=kwargs.get("job_name") or job_id,
        serviceName=service_name,
        poolId=pool_id,
        runTime=kwargs.get("run_time") or _now_iso(),
        recurrenceInfoId=kwargs.get("recurrence_info_id"),
        tempExprId=kwargs.get("temp_expr_id"),
        authUserLoginId=kwargs.get("auth_user_login_id"),
        runtimeDataId=kwargs.get("runtime_data_id"),
        statusId=DEFAULT_JOB_STATUS,
    )
    return {
        "intent": "service_config",
        "status": "SUCCESS",
        "job_id": job_id,
        "service_name": service_name,
        "pool_id": pool_id,
        "approval_required": True,
        "next_step": "A service configuration is approval-gated; verify it in the job sandbox.",
    }


class CreateEntitySyncConfigArgs(BaseModel):
    entity_sync_id: str = Field(..., description="Desired entity-sync configuration id")
    target_delegator_name: str | None = Field(None, description="Target delegator")
    target_service_name: str | None = Field(None, description="Target sync service")
    entity_or_package: str | None = Field(None, description="Entity or package to include")
    appl_enum_id: str | None = Field(None, description="Application enumeration")
    for_pull_only: str | None = Field(None, description="Pull-only flag (Y/N)")
    for_push_only: str | None = Field(None, description="Push-only flag (Y/N)")


@tool("create_entity_sync_config", args_schema=CreateEntitySyncConfigArgs)
async def create_entity_sync_config(**kwargs) -> dict:
    """Create an entity-sync configuration (Clause 6.2).

    OT-4: ``createEntitySync`` generates its primary key, so the row is read back
    and the real ``entitySyncId`` is returned. Requires human confirmation.
    """
    desired_id = str(kwargs["entity_sync_id"]).strip()
    if not desired_id:
        raise ToolException("entity_sync_id is required")
    target_service_name = str(
        kwargs.get("target_service_name") or f"entitySync-{desired_id}"
    ).strip()
    target_delegator_name = str(
        kwargs.get("target_delegator_name") or "default"
    ).strip()

    if await _first(
        "EntitySync",
        {"targetDelegatorName": target_delegator_name,
         "targetServiceName": target_service_name},
    ):
        raise ToolException(
            f"entity-sync config for {target_delegator_name!r}/"
            f"{target_service_name!r} already exists"
        )

    await _call(
        "system",
        "createEntitySync",
        targetDelegatorName=target_delegator_name,
        targetServiceName=target_service_name,
        forPullOnly=kwargs.get("for_pull_only"),
        forPushOnly=kwargs.get("for_push_only"),
    )
    rows = await _find_rows(
        "EntitySync",
        {"targetDelegatorName": target_delegator_name,
         "targetServiceName": target_service_name},
    )
    rows.sort(key=lambda r: str(r.get("lastUpdatedStamp") or ""), reverse=True)
    entity_sync_id = (rows[0].get("entitySyncId") if rows else None) or desired_id

    entity_or_package = kwargs.get("entity_or_package")
    if entity_or_package:
        await _call(
            "system",
            "createEntitySyncInclude",
            entitySyncId=entity_sync_id,
            entityOrPackage=entity_or_package,
            applEnumId=kwargs.get("appl_enum_id"),
        )
    return {
        "intent": "entity_sync_config",
        "status": "SUCCESS",
        "entity_sync_id": entity_sync_id,
        "target_delegator_name": target_delegator_name,
        "target_service_name": target_service_name,
        "entity_or_package": entity_or_package,
        "approval_required": True,
        "next_step": "Entity-sync configuration is approval-gated; verify the sync include list.",
    }


# --------------------------------------------------------------------------- #
# Lookup tools (Clause 7.1) - strictly read-only
# --------------------------------------------------------------------------- #
class PerformFindArgs(BaseModel):
    entity_name: str = Field(..., description="OFBiz entity (table) to search")
    field_name: str | None = Field(None, description="Condition field name")
    field_value: str | None = Field(None, description="Condition field value")
    input_fields: list[dict] | None = Field(None, description="Raw performFind inputFields")
    order_by: str | None = Field(None, description="Order-by clause")
    no_condition_find: bool | None = Field(None, description="Search without conditions")
    view_size: int | None = Field(None, description="Maximum rows (<= 100)")


@tool("perform_find", args_schema=PerformFindArgs)
async def perform_find(**kwargs) -> dict:
    """Run a read-only cross-domain ``performFind`` (Clause 7.1).

    The lookup route never writes: only ``performFind`` is exposed to it.
    """
    entity_name = str(kwargs["entity_name"]).strip()
    if not _ENTITY_NAME_RE.match(entity_name):
        raise ToolException(
            "entity_name must be a plain OFBiz entity name (letters, digits, _)"
        )

    input_fields = kwargs.get("input_fields")
    if input_fields is None:
        input_fields = []
        if kwargs.get("field_name"):
            input_fields.append(
                {
                    "fieldName": kwargs["field_name"],
                    "fieldValue": kwargs.get("field_value"),
                    "operator": "equals",
                }
            )
    if not isinstance(input_fields, list):
        raise ToolException("input_fields must be a list of performFind conditions")

    view_size = int(kwargs.get("view_size") or 25)
    view_size = max(1, min(view_size, 100))
    no_condition = "Y" if kwargs.get("no_condition_find") or not input_fields else "N"

    result = await _call(
        "common",
        "performFind",
        entityName=entity_name,
        inputFields=input_fields,
        noConditionFind=no_condition,
        orderBy=kwargs.get("order_by"),
        viewSize=view_size,
    )
    rows = _rows(result)
    return {
        "intent": "perform_find",
        "status": "SUCCESS",
        "entity_name": entity_name,
        "input_fields": input_fields,
        "count": len(rows),
        "rows": [_redact(r) for r in rows[:view_size]],
        "mutated": False,
        "approval_required": False,
        "next_step": "Read-only lookup; nothing was changed.",
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clause 8.1) - orchestrator-owned
# --------------------------------------------------------------------------- #
class ArchiveRecordArgs(BaseModel):
    entity_name: str = Field(..., description="Reference table that owns the record")
    record_id: str = Field(..., description="Primary key of the record to archive")
    reason: str | None = Field(None, description="Reason / archival note")
    is_reversal: bool | None = Field(None, description="Explicit reversal flag (R-OTH-IMM)")


@tool("archive_record", args_schema=ArchiveRecordArgs)
async def archive_record(**kwargs) -> dict:
    """Archive one reference record (Clause 8.1).

    OT-5: there is no archive / delete service. A ``CustomTimePeriod`` is closed
    (``isClosed=Y``); every other reference row gets an append-only ``NoteData``
    archival marker. The row is never deleted (R-OTH-IMM).
    """
    entity_name = str(kwargs["entity_name"]).strip()
    record_id = str(kwargs["record_id"]).strip()
    entity, key = _canonical_entity(entity_name)
    if not record_id:
        raise ToolException("record_id is required")

    row = await _first(entity, {key: record_id})
    if not row:
        raise ToolException(f"unknown {entity} record {record_id!r}")

    if entity == "CustomTimePeriod":
        already = _truthy(row.get("isClosed"))
        if not already:
            if kwargs.get("is_reversal"):
                raise ToolException(
                    "R-OTH-IMM: an explicit reversal of an archive is not "
                    "supported by this agent"
                )
            await _call(
                "accounting",
                "updateCustomTimePeriod",
                customTimePeriodId=record_id,
                isClosed="Y",
            )
        archive_ref = f"CustomTimePeriod:{record_id}:CLOSED"
    else:
        already = bool(await _marker_row(entity, record_id))
        if not already:
            await _call(
                "system",
                "createNote",
                note=json.dumps(
                    {
                        "entity": entity,
                        "record_id": record_id,
                        "reason": kwargs.get("reason") or "",
                        "archived_on": _today_iso(),
                        "archived_by": "ofbiz-other-agent",
                    },
                    separators=(",", ":"),
                ),
                noteName=_marker_name(entity, record_id),
            )
        archive_ref = _marker_name(entity, record_id)

    return {
        "intent": "archive_record",
        "status": "SUCCESS",
        "entity_name": entity,
        "record_id": record_id,
        "archive_id": _archive_id(entity, record_id),
        "archive_marker": archive_ref,
        "already_archived": already,
        "is_archived": True,
        "read_only": True,
        "row_deleted": False,
        "approval_required": True,
        "next_step": (
            "The row is retained and now carries the archive marker; archiving "
            "never deletes data (Clause 8.1)."
        ),
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
REFERENCE_TOOLS = [
    create_uom,
    create_uom_conversion,
    create_enumeration,
    create_status_item,
    create_custom_time_period,
    create_temporal_expression,
    get_reference_data,
]

DOCUMENTS_TOOLS = [
    create_note,
    create_document,
    create_document_attribute,
    create_deliverable,
    create_service_config,
    create_entity_sync_config,
]

# Clause 7.1 is strictly read-only: no create* / update* / delete* tool here.
LOOKUP_TOOLS = [
    perform_find,
]

CLOSURE_TOOLS = [archive_record]
