# tools/ofbiz_tools.py - OFBiz Work Effort domain tools.
"""LangChain tools for the OFBiz Work Effort agent.

Substitutions versus ``docdev/workeffort_domain.md`` (see
``skills/assets/workeffort-domain.md``):

  - WE-1  the work-effort services are served from ``/mcp/workeffort``; reads go
          through ``/mcp/common`` (``performFind``).
  - WE-2  the Time row lists ``createTimeEntry`` twice. Only one tool is emitted
          (``create_time_entry``); the duplicate is dropped.
  - WE-3  there is no archive / delete work-effort service. ``archive_work_effort``
          writes a ``work_effort_attribute`` marker (``WE_ARCHIVED=Y``) and never
          deletes the row (Clause 8.2).
  - WE-4  ``updateWorkEffortStatus`` does not exist. A status transition is
          ``createWorkEffortStatus`` followed by ``updateWorkEffort``
          (``currentStatusId`` / ``lastStatusUpdate``).
  - WE-5  ``work_effort`` has **no** ``from_date`` / ``thru_date`` columns. R-WE-001
          therefore applies to ``estimated_start_date`` < ``estimated_completion_date``,
          ``actual_start_date`` < ``actual_completion_date`` and the date windows on
          ``work_effort_assoc`` / ``work_effort_party_assignment``.
  - WE-6  ``createWorkEffort`` accepts an explicit ``workEffortId``; this tool
          requires one so the caller never gets an unknown identifier back.

Guard-rails R-WE-001..005 are ``TODO-REVIEW`` because
``docdev/workeffort_domain.md`` attaches no domain rule file. R-WE-IMM and
R-WE-000 are ``common``. The digest carries opaque IDs only - never work-effort
names, descriptions, comments, party names or contact details.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import date, datetime, timezone
from typing import Any

from fastmcp import Client
from langchain_core.tools import ToolException, tool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:8000").rstrip("/")
MCP_TIMEOUT = float(os.getenv("MCP_TIMEOUT", "60"))

# R-WE-IMM / R-WE-004: terminal work-effort statuses.
TERMINAL_STATUSES = {
    s.strip()
    for s in os.getenv(
        "WE_TERMINAL_STATUSES", "WORK_EFFORT_COMPLETED,WORK_EFFORT_CANCELLED"
    ).split(",")
    if s.strip()
}
DEFAULT_WORK_EFFORT_TYPE = os.getenv("WE_DEFAULT_TYPE", "TASK")
DEFAULT_WORK_EFFORT_STATUS = os.getenv("WE_DEFAULT_STATUS", "WORK_EFFORT_CREATED")
DEFAULT_ASSIGNEE_ROLE = os.getenv("WE_DEFAULT_ASSIGNEE_ROLE", "ASSIGNEE")
DEFAULT_ASSIGNMENT_STATUS = os.getenv("WE_DEFAULT_ASSIGNMENT_STATUS", "PRTYASGN_ASSIGNED")
DEFAULT_ASSOC_TYPE = os.getenv("WE_DEFAULT_ASSOC_TYPE", "WORK_EFFORT_DEPENDENCY")
DEFAULT_TIMESHEET_STATUS = os.getenv("WE_TIMESHEET_CREATED_STATUS", "TS_CREATED")
APPROVED_TIMESHEET_STATUS = os.getenv("WE_TIMESHEET_APPROVED_STATUS", "TS_APPROVED")
ARCHIVED_ATTR = os.getenv("WE_ARCHIVED_ATTR", "WE_ARCHIVED")
MAX_HOURS_PER_DAY = float(os.getenv("WE_MAX_HOURS_PER_DAY", "24"))

# Personal data and work-effort content that must never be echoed from a row.
_PII_KEYS = {
    # work-effort content (PII-bearing per the knowledge base)
    "workEffortName", "description", "specialTerms", "locationDesc",
    # party personal data
    "userFullName", "firstName", "lastName", "middleName",
    "firstNameLocal", "lastNameLocal", "middleNameLocal", "otherLocal",
    "socialSecurityNumber", "birthDate", "passportNumber", "passportExpireDate",
    "emailAddress", "contactNumber", "address1", "address2", "city",
    "postalCode", "postalCodeExt", "stateProvinceGeoId", "countryGeoId",
    "countyGeoId", "municipalityGeoId", "houseNumber", "houseNumberExt",
    "attnName", "toName", "directions", "gender", "maritalStatusTypeId",
    "mothersMaidenName", "nickname", "personalTitle", "salutation", "suffix",
    "comments", "resumeText",
}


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


async def _find_all(entity: str) -> list[dict[str, Any]]:
    result = await _call(
        "common",
        "performFind",
        entityName=entity,
        inputFields=[],
        noConditionFind="Y",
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
    """Drop personal-data fields from a joined row before returning it."""
    return {k: v for k, v in row.items() if k not in _PII_KEYS}


def _validate_window(
    from_date: Any,
    thru_date: Any,
    rule: str = "R-WE-001",
) -> None:
    """``from_date`` must be earlier than ``thru_date`` when both are set."""
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    if start is not None and end is not None and start >= end:
        raise ToolException(
            f"{rule}: from_date ({from_date}) must be earlier than "
            f"thru_date ({thru_date})"
        )


def _iso_day(value: Any) -> str | None:
    when = _to_dt(value)
    return when.date().isoformat() if when else None


async def _require_work_effort(work_effort_id: str) -> dict[str, Any]:
    row = await _first("WorkEffort", {"workEffortId": work_effort_id})
    if not row:
        raise ToolException(f"unknown work_effort {work_effort_id!r}")
    return row


async def _require_party(party_id: str) -> dict[str, Any]:
    row = await _first("Party", {"partyId": party_id})
    if not row:
        raise ToolException(f"unknown party {party_id!r}")
    return row


async def _require_timesheet(timesheet_id: str) -> dict[str, Any]:
    row = await _first("Timesheet", {"timesheetId": timesheet_id})
    if not row:
        raise ToolException(f"unknown timesheet {timesheet_id!r}")
    return row


def _status_of(row: dict[str, Any]) -> str:
    return str(row.get("currentStatusId") or "").strip()


def _is_terminal(status: Any) -> bool:
    return str(status or "").strip().upper() in {s.upper() for s in TERMINAL_STATUSES}


def _is_approved_timesheet(row: dict[str, Any]) -> bool:
    return str(row.get("statusId") or "").strip() == APPROVED_TIMESHEET_STATUS


def _active(rows: list[dict[str, Any]], now: str | None = None) -> list[dict[str, Any]]:
    now = now or _now_iso()
    active = []
    for row in rows:
        thru = str(row.get("thruDate") or "").strip()
        if not thru or thru > now:
            active.append(row)
    return active


async def _work_effort_assignments(work_effort_id: str) -> list[dict[str, Any]]:
    return await _find_rows("WorkEffortPartyAssignment", {"workEffortId": work_effort_id})


async def _work_effort_statuses(work_effort_id: str) -> list[dict[str, Any]]:
    rows = await _find_rows("WorkEffortStatus", {"workEffortId": work_effort_id})
    rows.sort(key=lambda r: str(r.get("statusDatetime") or ""), reverse=True)
    return rows


def _assignment_summary(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "party_id": row.get("partyId"),
        "role_type_id": row.get("roleTypeId"),
        "from_date": row.get("fromDate"),
        "thru_date": row.get("thruDate"),
        "status_id": row.get("statusId"),
    }


async def _daily_hours(
    party_id: str,
    day_iso: str,
    exclude_time_entry_id: str | None = None,
) -> float:
    """Sum the hours a party already logged on ``day_iso`` (R-WE-002)."""
    rows = await _find_rows("TimeEntry", {"partyId": party_id})
    total = 0.0
    for row in rows:
        if exclude_time_entry_id and str(row.get("timeEntryId")) == exclude_time_entry_id:
            continue
        if _iso_day(row.get("fromDate")) != day_iso:
            continue
        try:
            total += float(row.get("hours") or 0)
        except (TypeError, ValueError):
            continue
    return total


def _check_hours(hours: Any, daily_total: float) -> float:
    """R-WE-002: 0 < hours and the per-day total <= 24."""
    try:
        value = float(hours)
    except (TypeError, ValueError):
        raise ToolException("R-WE-002: hours must be a number")
    if value <= 0:
        raise ToolException("R-WE-002: a time entry must log more than 0 hours")
    if value > MAX_HOURS_PER_DAY:
        raise ToolException(
            f"R-WE-002: a single time entry cannot exceed {MAX_HOURS_PER_DAY:g} hours"
        )
    if daily_total + value > MAX_HOURS_PER_DAY:
        raise ToolException(
            f"R-WE-002: this would log {daily_total + value:g} hours in one day "
            f"for the party (max {MAX_HOURS_PER_DAY:g})"
        )
    return value


async def _assoc_would_cycle(
    from_id: str,
    to_id: str,
    assoc_type_id: str,
) -> bool:
    """R-WE-005: adding from->to must not close a cycle in the assoc graph."""
    if from_id == to_id:
        return True
    rows = await _find_rows(
        "WorkEffortAssoc", {"workEffortAssocTypeId": assoc_type_id}
    )
    adjacency: dict[str, set[str]] = {}
    for row in rows:
        src = str(row.get("workEffortIdFrom") or "")
        dst = str(row.get("workEffortIdTo") or "")
        if src and dst:
            adjacency.setdefault(src, set()).add(dst)

    # A cycle exists when ``from_id`` is already reachable from ``to_id``.
    stack = [to_id]
    seen: set[str] = set()
    while stack:
        node = stack.pop()
        if node == from_id:
            return True
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adjacency.get(node, ()))
    return False


async def _archived(work_effort_id: str) -> bool:
    row = await _first(
        "WorkEffortAttribute",
        {"workEffortId": work_effort_id, "attrName": ARCHIVED_ATTR},
    )
    return _truthy(row.get("attrValue"))


async def _read_time_entry(time_entry_id: str) -> dict[str, Any]:
    row = await _first("TimeEntry", {"timeEntryId": time_entry_id})
    if not row:
        raise ToolException(f"unknown time_entry {time_entry_id!r}")
    return row


async def _latest_time_entry(
    work_effort_id: str,
    party_id: str,
    day_iso: str | None = None,
) -> dict[str, Any]:
    rows = await _find_rows(
        "TimeEntry", {"workEffortId": work_effort_id, "partyId": party_id}
    )
    if day_iso:
        rows = [r for r in rows if _iso_day(r.get("fromDate")) == day_iso]
    rows.sort(key=lambda r: str(r.get("createdStamp") or r.get("fromDate") or ""), reverse=True)
    return rows[0] if rows else {}


async def _latest_timesheet(party_id: str, from_date: str | None) -> dict[str, Any]:
    rows = await _find_rows("Timesheet", {"partyId": party_id})
    if from_date:
        exact = [r for r in rows if str(r.get("fromDate") or "").startswith(from_date)]
        if exact:
            rows = exact
    rows.sort(key=lambda r: str(r.get("createdStamp") or r.get("fromDate") or ""), reverse=True)
    return rows[0] if rows else {}


# --------------------------------------------------------------------------- #
# Work tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="New workEffortId (primary key)")
    work_effort_name: str = Field(..., description="Human-readable task / project name")
    work_effort_type_id: str | None = Field(
        None, description=f"Work-effort type (default {DEFAULT_WORK_EFFORT_TYPE})"
    )
    work_effort_purpose_type_id: str | None = Field(None, description="Purpose type")
    work_effort_parent_id: str | None = Field(None, description="Parent work effort")
    description: str | None = Field(None, description="Description")
    estimated_start_date: str | None = Field(None, description="Planned start (ISO)")
    estimated_completion_date: str | None = Field(None, description="Planned end (ISO)")
    priority: int | None = Field(None, description="Priority")
    percent_complete: int | None = Field(None, description="Percent complete 0-100")
    scope_enum_id: str | None = Field(None, description="Scope enumeration")
    quantity_to_produce: float | None = Field(None, description="Planned quantity")


@tool("create_work_effort", args_schema=CreateWorkEffortArgs)
async def create_work_effort(**kwargs) -> dict:
    """Create a work effort / task / project (Clause 5.1).

    R-WE-001 validates the planning window; R-WE-000 requires approval.
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    work_effort_name = str(kwargs["work_effort_name"]).strip()
    if not work_effort_id:
        raise ToolException("work_effort_id is required")
    if not work_effort_name:
        raise ToolException("work_effort_name is required")

    if await _first("WorkEffort", {"workEffortId": work_effort_id}):
        raise ToolException(f"work_effort {work_effort_id!r} already exists")

    parent_id = kwargs.get("work_effort_parent_id")
    if parent_id:
        await _require_work_effort(parent_id)

    _validate_window(
        kwargs.get("estimated_start_date"),
        kwargs.get("estimated_completion_date"),
        "R-WE-001 (estimated window)",
    )

    work_effort_type_id = kwargs.get("work_effort_type_id") or DEFAULT_WORK_EFFORT_TYPE
    await _call(
        "workeffort",
        "createWorkEffort",
        workEffortId=work_effort_id,
        workEffortName=work_effort_name,
        workEffortTypeId=work_effort_type_id,
        workEffortPurposeTypeId=kwargs.get("work_effort_purpose_type_id"),
        workEffortParentId=parent_id,
        description=kwargs.get("description"),
        estimatedStartDate=kwargs.get("estimated_start_date"),
        estimatedCompletionDate=kwargs.get("estimated_completion_date"),
        priority=kwargs.get("priority"),
        percentComplete=kwargs.get("percent_complete"),
        scopeEnumId=kwargs.get("scope_enum_id"),
        quantityToProduce=kwargs.get("quantity_to_produce"),
        currentStatusId=DEFAULT_WORK_EFFORT_STATUS,
    )

    return {
        "intent": "work_effort",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "work_effort_name": work_effort_name,
        "work_effort_type_id": work_effort_type_id,
        "work_effort_parent_id": parent_id,
        "current_status_id": DEFAULT_WORK_EFFORT_STATUS,
        "is_terminal": False,
        "approval_required": True,
        "next_step": "Assign an owner with assign_work_effort (Clause 5.2).",
    }


class UpdateWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId to update")
    work_effort_name: str | None = Field(None, description="New name")
    work_effort_parent_id: str | None = Field(None, description="New parent")
    description: str | None = Field(None, description="New description")
    estimated_start_date: str | None = Field(None, description="Planned start (ISO)")
    estimated_completion_date: str | None = Field(None, description="Planned end (ISO)")
    actual_start_date: str | None = Field(None, description="Actual start (ISO)")
    actual_completion_date: str | None = Field(None, description="Actual end (ISO)")
    priority: int | None = Field(None, description="Priority")
    percent_complete: int | None = Field(None, description="Percent complete 0-100")
    is_reversal: bool | None = Field(
        None, description="Explicit reversal flag for a terminal work effort (R-WE-IMM)"
    )


@tool("update_work_effort", args_schema=UpdateWorkEffortArgs)
async def update_work_effort(**kwargs) -> dict:
    """Update a work effort's planning fields (Clause 5.1).

    R-WE-IMM: a completed / cancelled work effort is read-only except a reversal.
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    row = await _require_work_effort(work_effort_id)
    if _is_terminal(_status_of(row)) and not kwargs.get("is_reversal"):
        raise ToolException(
            "R-WE-IMM: this work effort is completed/cancelled and read-only; "
            "a change requires an explicit is_reversal=true after approval"
        )

    _validate_window(
        kwargs.get("estimated_start_date"),
        kwargs.get("estimated_completion_date"),
        "R-WE-001 (estimated window)",
    )
    _validate_window(
        kwargs.get("actual_start_date"),
        kwargs.get("actual_completion_date"),
        "R-WE-001 (actual window)",
    )

    parent_id = kwargs.get("work_effort_parent_id")
    if parent_id:
        await _require_work_effort(parent_id)

    await _call(
        "workeffort",
        "updateWorkEffort",
        workEffortId=work_effort_id,
        workEffortName=kwargs.get("work_effort_name"),
        workEffortParentId=parent_id,
        description=kwargs.get("description"),
        estimatedStartDate=kwargs.get("estimated_start_date"),
        estimatedCompletionDate=kwargs.get("estimated_completion_date"),
        actualStartDate=kwargs.get("actual_start_date"),
        actualCompletionDate=kwargs.get("actual_completion_date"),
        priority=kwargs.get("priority"),
        percentComplete=kwargs.get("percent_complete"),
    )
    return {
        "intent": "work_effort",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "current_status_id": _status_of(row),
        "is_terminal": False,
        "approval_required": True,
    }


class AssignWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId")
    party_id: str = Field(..., description="Party / person to assign")
    role_type_id: str | None = Field(
        None, description=f"Role type (default {DEFAULT_ASSIGNEE_ROLE})"
    )
    from_date: str | None = Field(None, description="Assignment start (ISO)")
    thru_date: str | None = Field(None, description="Assignment end (ISO)")
    status_id: str | None = Field(
        None, description=f"Assignment status (default {DEFAULT_ASSIGNMENT_STATUS})"
    )
    is_reversal: bool | None = Field(None, description="Explicit reversal flag (R-WE-IMM)")


@tool("assign_work_effort", args_schema=AssignWorkEffortArgs)
async def assign_work_effort(**kwargs) -> dict:
    """Assign and schedule a party on a work effort (Clause 5.2)."""
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    party_id = str(kwargs["party_id"]).strip()
    role_type_id = kwargs.get("role_type_id") or DEFAULT_ASSIGNEE_ROLE
    from_date = kwargs.get("from_date") or _now_iso()
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-WE-001 (assignment window)")

    row = await _require_work_effort(work_effort_id)
    await _require_party(party_id)
    if _is_terminal(_status_of(row)) and not kwargs.get("is_reversal"):
        raise ToolException(
            "R-WE-IMM: this work effort is completed/cancelled and read-only; "
            "assignment changes require an explicit is_reversal=true after approval"
        )

    existing = [
        a for a in _active(await _work_effort_assignments(work_effort_id))
        if str(a.get("partyId")) == party_id
        and str(a.get("roleTypeId") or "") == role_type_id
    ]
    if existing:
        await _call(
            "workeffort",
            "updateWorkEffortPartyAssignment",
            workEffortId=work_effort_id,
            partyId=party_id,
            roleTypeId=role_type_id,
            fromDate=existing[0].get("fromDate") or from_date,
            thruDate=thru_date,
            statusId=kwargs.get("status_id") or existing[0].get("statusId"),
            statusDateTime=_now_iso(),
        )
    else:
        await _call(
            "workeffort",
            "createWorkEffortPartyAssignment",
            workEffortId=work_effort_id,
            partyId=party_id,
            roleTypeId=role_type_id,
            fromDate=from_date,
            thruDate=thru_date,
            statusId=kwargs.get("status_id") or DEFAULT_ASSIGNMENT_STATUS,
            statusDateTime=_now_iso(),
        )

    return {
        "intent": "work_effort_assignment",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "party_id": party_id,
        "role_type_id": role_type_id,
        "from_date": from_date,
        "thru_date": thru_date,
        "already_assigned": bool(existing),
        "approval_required": True,
    }


class UnassignWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId")
    party_id: str = Field(..., description="Party to unassign")
    role_type_id: str | None = Field(None, description="Role type filter")
    thru_date: str | None = Field(None, description="Revocation date (ISO)")


@tool("unassign_work_effort", args_schema=UnassignWorkEffortArgs)
async def unassign_work_effort(**kwargs) -> dict:
    """Expire a work-effort party assignment (Clause 5.2).

    The assignment row is closed with ``expireWorkEffortPartyAssignment``; it is
    never deleted.
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    party_id = str(kwargs["party_id"]).strip()
    await _require_work_effort(work_effort_id)

    active = _active(await _work_effort_assignments(work_effort_id))
    matching = [
        a for a in active
        if str(a.get("partyId")) == party_id
        and (
            not kwargs.get("role_type_id")
            or str(a.get("roleTypeId") or "") == kwargs.get("role_type_id")
        )
    ]
    if not matching:
        raise ToolException(
            f"{party_id!r} is not actively assigned to {work_effort_id!r}"
        )

    role_type_id = str(matching[0].get("roleTypeId") or DEFAULT_ASSIGNEE_ROLE)
    await _call(
        "workeffort",
        "expireWorkEffortPartyAssignment",
        workEffortId=work_effort_id,
        partyId=party_id,
        roleTypeId=role_type_id,
        fromDate=matching[0].get("fromDate") or _now_iso(),
        thruDate=kwargs.get("thru_date") or _now_iso(),
    )
    return {
        "intent": "work_effort_assignment",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "party_id": party_id,
        "role_type_id": role_type_id,
        "thru_date": kwargs.get("thru_date") or _now_iso(),
        "active_assignments_remaining": len(active) - 1,
        "approval_required": True,
    }


class LinkWorkEffortsArgs(BaseModel):
    work_effort_id: str = Field(..., description="Source workEffortId")
    related_work_effort_id: str = Field(..., description="Target workEffortId")
    work_effort_assoc_type_id: str | None = Field(
        None, description=f"Association type (default {DEFAULT_ASSOC_TYPE})"
    )
    from_date: str | None = Field(None, description="Association start (ISO)")
    thru_date: str | None = Field(None, description="Association end (ISO)")
    sequence_num: int | None = Field(None, description="Sequence within the association")


@tool("link_work_efforts", args_schema=LinkWorkEffortsArgs)
async def link_work_efforts(**kwargs) -> dict:
    """Create a ``work_effort_assoc`` between two work efforts (Clause 5.2)."""
    from_id = str(kwargs["work_effort_id"]).strip()
    to_id = str(kwargs["related_work_effort_id"]).strip()
    assoc_type_id = kwargs.get("work_effort_assoc_type_id") or DEFAULT_ASSOC_TYPE
    from_date = kwargs.get("from_date") or _now_iso()
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-WE-001 (association window)")

    if from_id == to_id:
        raise ToolException("R-WE-005: a work effort cannot be associated with itself")
    await _require_work_effort(from_id)
    await _require_work_effort(to_id)

    if await _assoc_would_cycle(from_id, to_id, assoc_type_id):
        raise ToolException(
            "R-WE-005: this association would create a cycle in the work-effort graph"
        )

    await _call(
        "workeffort",
        "createWorkEffortAssoc",
        workEffortIdFrom=from_id,
        workEffortIdTo=to_id,
        workEffortAssocTypeId=assoc_type_id,
        fromDate=from_date,
        thruDate=thru_date,
        sequenceNum=kwargs.get("sequence_num"),
    )
    return {
        "intent": "work_effort_assoc",
        "status": "SUCCESS",
        "work_effort_id": from_id,
        "related_work_effort_id": to_id,
        "work_effort_assoc_type_id": assoc_type_id,
        "from_date": from_date,
        "thru_date": thru_date,
        "assoc_cycle": False,
        "approval_required": True,
    }


class GetWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId")


@tool("get_work_effort", args_schema=GetWorkEffortArgs)
async def get_work_effort(**kwargs) -> dict:
    """Read one work effort with its assignments and latest statuses."""
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    row = await _require_work_effort(work_effort_id)
    assignments = _active(await _work_effort_assignments(work_effort_id))
    statuses = await _work_effort_statuses(work_effort_id)

    return {
        "intent": "work_effort",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "work_effort_name": row.get("workEffortName"),
        "work_effort_type_id": row.get("workEffortTypeId"),
        "current_status_id": _status_of(row),
        "percent_complete": row.get("percentComplete"),
        "estimated_start_date": row.get("estimatedStartDate"),
        "estimated_completion_date": row.get("estimatedCompletionDate"),
        "is_terminal": _is_terminal(_status_of(row)),
        "assignments": [_assignment_summary(a) for a in assignments],
        "status_history": [
            {"status_id": s.get("statusId"), "status_datetime": s.get("statusDatetime")}
            for s in statuses
        ],
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Time tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class CreateTimeEntryArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId the time is logged against")
    party_id: str = Field(..., description="Party logging the time")
    from_date: str = Field(..., description="Entry date (ISO)")
    hours: float = Field(..., description="Hours logged (0 < hours <= 24, R-WE-002)")
    timesheet_id: str | None = Field(None, description="Timesheet to attach the entry to")
    rate_type_id: str | None = Field(None, description="Rate type")
    comments: str | None = Field(None, description="Comment")
    plan_hours: float | None = Field(None, description="Planned hours")


@tool("create_time_entry", args_schema=CreateTimeEntryArgs)
async def create_time_entry(**kwargs) -> dict:
    """Log time against a work effort (Clause 6.1).

    R-WE-002 enforces 0 < hours <= 24 per day per party; R-WE-003 refuses a new
    entry on an approved timesheet.
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    party_id = str(kwargs["party_id"]).strip()
    from_date = str(kwargs["from_date"]).strip()
    day_iso = _iso_day(from_date)
    if not day_iso:
        raise ToolException("from_date must be an ISO date")

    await _require_work_effort(work_effort_id)
    await _require_party(party_id)

    timesheet_id = kwargs.get("timesheet_id")
    if timesheet_id:
        sheet = await _require_timesheet(str(timesheet_id))
        if _is_approved_timesheet(sheet):
            raise ToolException(
                "R-WE-003: this timesheet is approved and locked; a new time "
                "entry cannot be added"
            )

    daily_total = await _daily_hours(party_id, day_iso)
    hours = _check_hours(kwargs.get("hours"), daily_total)

    await _call(
        "workeffort",
        "createTimeEntry",
        workEffortId=work_effort_id,
        partyId=party_id,
        fromDate=from_date,
        hours=hours,
        timesheetId=timesheet_id,
        rateTypeId=kwargs.get("rate_type_id"),
        comments=kwargs.get("comments"),
        planHours=kwargs.get("plan_hours"),
    )

    created = await _latest_time_entry(work_effort_id, party_id, day_iso)
    if not created.get("timeEntryId"):
        raise ToolException(
            "time entry was created but could not be read back; retry the lookup "
            "with get_work_effort before logging more time"
        )

    return {
        "intent": "time_entry",
        "status": "SUCCESS",
        "time_entry_id": created.get("timeEntryId"),
        "work_effort_id": work_effort_id,
        "party_id": party_id,
        "from_date": from_date,
        "hours": hours,
        "daily_total_hours": daily_total + hours,
        "timesheet_id": timesheet_id,
        "timesheet_approved": False,
        "locked": False,
        "approval_required": True,
    }


class UpdateTimeEntryArgs(BaseModel):
    time_entry_id: str = Field(..., description="timeEntryId to update")
    hours: float | None = Field(None, description="New hours (R-WE-002)")
    from_date: str | None = Field(None, description="New entry date (ISO)")
    comments: str | None = Field(None, description="New comment")
    plan_hours: float | None = Field(None, description="New planned hours")


@tool("update_time_entry", args_schema=UpdateTimeEntryArgs)
async def update_time_entry(**kwargs) -> dict:
    """Change an existing time entry (Clause 6.1)."""
    time_entry_id = str(kwargs["time_entry_id"]).strip()
    row = await _read_time_entry(time_entry_id)

    timesheet_id = row.get("timesheetId")
    if timesheet_id:
        sheet = await _require_timesheet(str(timesheet_id))
        if _is_approved_timesheet(sheet):
            raise ToolException(
                "R-WE-003: the timesheet for this entry is approved and locked"
            )

    party_id = str(row.get("partyId") or "")
    work_effort_id = str(row.get("workEffortId") or "")
    from_date = kwargs.get("from_date") or row.get("fromDate")
    day_iso = _iso_day(from_date)
    if not day_iso:
        raise ToolException("from_date must be an ISO date")

    hours = kwargs.get("hours")
    daily_total = await _daily_hours(party_id, day_iso, exclude_time_entry_id=time_entry_id)
    if hours is not None:
        hours = _check_hours(hours, daily_total)
    else:
        try:
            hours = float(row.get("hours") or 0)
        except (TypeError, ValueError):
            hours = 0.0

    await _call(
        "workeffort",
        "updateTimeEntry",
        timeEntryId=time_entry_id,
        workEffortId=work_effort_id,
        partyId=party_id,
        fromDate=from_date,
        hours=kwargs.get("hours"),
        comments=kwargs.get("comments"),
        planHours=kwargs.get("plan_hours"),
    )

    return {
        "intent": "time_entry",
        "status": "SUCCESS",
        "time_entry_id": time_entry_id,
        "work_effort_id": work_effort_id,
        "party_id": party_id,
        "from_date": from_date,
        "hours": hours,
        "daily_total_hours": daily_total + float(hours or 0),
        "timesheet_id": timesheet_id,
        "timesheet_approved": False,
        "locked": False,
        "approval_required": True,
    }


class CreateTimesheetArgs(BaseModel):
    party_id: str = Field(..., description="Party the timesheet belongs to")
    from_date: str | None = Field(None, description="Period start (ISO)")
    thru_date: str | None = Field(None, description="Period end (ISO)")
    client_party_id: str | None = Field(None, description="Client party")
    status_id: str | None = Field(
        None, description=f"Initial status (default {DEFAULT_TIMESHEET_STATUS})"
    )
    comments: str | None = Field(None, description="Comment")


@tool("create_timesheet", args_schema=CreateTimesheetArgs)
async def create_timesheet(**kwargs) -> dict:
    """Create a timesheet for a party (Clause 6.1)."""
    party_id = str(kwargs["party_id"]).strip()
    from_date = kwargs.get("from_date")
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-WE-001 (timesheet window)")
    await _require_party(party_id)

    status_id = kwargs.get("status_id") or DEFAULT_TIMESHEET_STATUS
    client_party_id = kwargs.get("client_party_id")
    if client_party_id:
        await _require_party(str(client_party_id))

    await _call(
        "workeffort",
        "createTimesheet",
        partyId=party_id,
        fromDate=from_date,
        thruDate=thru_date,
        statusId=status_id,
        clientPartyId=client_party_id,
        comments=kwargs.get("comments"),
    )

    created = await _latest_timesheet(party_id, from_date)
    if not created.get("timesheetId"):
        raise ToolException(
            "timesheet was created but could not be read back; retry with "
            "get_timesheet before adding time entries"
        )

    return {
        "intent": "timesheet",
        "status": "SUCCESS",
        "timesheet_id": created.get("timesheetId"),
        "party_id": party_id,
        "status_id": status_id,
        "from_date": from_date,
        "thru_date": thru_date,
        "timesheet_approved": False,
        "time_entries_locked": False,
        "approval_required": True,
    }


class ApproveTimesheetArgs(BaseModel):
    timesheet_id: str = Field(..., description="timesheetId to approve")
    approved_by_user_login_id: str | None = Field(
        None, description="User login approving the timesheet"
    )


@tool("approve_timesheet", args_schema=ApproveTimesheetArgs)
async def approve_timesheet(**kwargs) -> dict:
    """Approve a timesheet and lock its entries (Clause 6.2).

    R-WE-003: once approved, the timesheet and its ``time_entry`` rows are
    locked. SoD: approval SHOULD use a different login from the one that logged
    the time.
    """
    timesheet_id = str(kwargs["timesheet_id"]).strip()
    row = await _require_timesheet(timesheet_id)
    already = _is_approved_timesheet(row)

    if not already:
        await _call(
            "workeffort",
            "updateTimesheet",
            timesheetId=timesheet_id,
            statusId=APPROVED_TIMESHEET_STATUS,
            approvedByUserLoginId=kwargs.get("approved_by_user_login_id") or "workeffort-agent",
        )

    entries = await _find_rows("TimeEntry", {"timesheetId": timesheet_id})
    total = 0.0
    for entry in entries:
        try:
            total += float(entry.get("hours") or 0)
        except (TypeError, ValueError):
            continue

    return {
        "intent": "timesheet",
        "status": "SUCCESS",
        "timesheet_id": timesheet_id,
        "party_id": row.get("partyId"),
        "status_id": APPROVED_TIMESHEET_STATUS,
        "already_approved": already,
        "timesheet_approved": True,
        "time_entries_locked": True,
        "locked": True,
        "time_entry_count": len(entries),
        "total_hours": total,
        "approval_required": True,
        "next_step": "Approved timesheets are locked (R-WE-003); reopen only via an approved reversal.",
    }


class GetTimesheetArgs(BaseModel):
    timesheet_id: str = Field(..., description="timesheetId")


@tool("get_timesheet", args_schema=GetTimesheetArgs)
async def get_timesheet(**kwargs) -> dict:
    """Read one timesheet with its time entries (Clause 6.1)."""
    timesheet_id = str(kwargs["timesheet_id"]).strip()
    row = await _require_timesheet(timesheet_id)
    entries = await _find_rows("TimeEntry", {"timesheetId": timesheet_id})
    total = 0.0
    for entry in entries:
        try:
            total += float(entry.get("hours") or 0)
        except (TypeError, ValueError):
            continue
    approved = _is_approved_timesheet(row)
    return {
        "intent": "timesheet",
        "status": "SUCCESS",
        "timesheet_id": timesheet_id,
        "party_id": row.get("partyId"),
        "status_id": row.get("statusId"),
        "from_date": row.get("fromDate"),
        "thru_date": row.get("thruDate"),
        "time_entry_ids": [e.get("timeEntryId") for e in entries],
        "time_entry_count": len(entries),
        "total_hours": total,
        "timesheet_approved": approved,
        "time_entries_locked": approved,
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Progress tools (Clauses 7.1 / 7.2)
# --------------------------------------------------------------------------- #
class UpdateWorkEffortStatusArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId")
    status_id: str = Field(..., description="New status (e.g. WORK_EFFORT_IN_PROGRESS)")
    reason: str | None = Field(None, description="Reason for the transition")
    set_by_user_login: str | None = Field(None, description="User login setting the status")
    is_reversal: bool | None = Field(
        None, description="Explicit reversal flag for a terminal work effort (R-WE-IMM)"
    )


@tool("update_work_effort_status", args_schema=UpdateWorkEffortStatusArgs)
async def update_work_effort_status(**kwargs) -> dict:
    """Move a work effort through its statuses (Clause 7.1).

    R-WE-004: a work effort may not return to a terminal status. R-WE-IMM: a
    terminal work effort is read-only except an approved reversal.
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    status_id = str(kwargs["status_id"]).strip()
    if not status_id:
        raise ToolException("status_id is required")

    row = await _require_work_effort(work_effort_id)
    previous = _status_of(row)
    if previous == status_id:
        return {
            "intent": "work_effort_status",
            "status": "SUCCESS",
            "work_effort_id": work_effort_id,
            "status_id": status_id,
            "previous_status_id": previous,
            "already_in_status": True,
            "is_terminal": _is_terminal(status_id),
            "returned_to_terminal": False,
            "approval_required": True,
        }

    history = await _work_effort_statuses(work_effort_id)
    ever_terminal = any(_is_terminal(h.get("statusId")) for h in history) or _is_terminal(previous)

    if _is_terminal(previous):
        if not kwargs.get("is_reversal"):
            raise ToolException(
                "R-WE-IMM: this work effort is completed/cancelled and read-only; "
                "reopening it requires an explicit is_reversal=true after approval"
            )
    if _is_terminal(status_id) and ever_terminal:
        raise ToolException(
            "R-WE-004: a work effort cannot return to a terminal status"
        )
    if _is_terminal(status_id) and previous == status_id:
        raise ToolException("R-WE-004: already in that terminal status")

    await _call(
        "workeffort",
        "createWorkEffortStatus",
        workEffortId=work_effort_id,
        statusId=status_id,
        statusDatetime=_now_iso(),
        reason=kwargs.get("reason"),
        setByUserLogin=kwargs.get("set_by_user_login"),
    )
    await _call(
        "workeffort",
        "updateWorkEffort",
        workEffortId=work_effort_id,
        currentStatusId=status_id,
        lastStatusUpdate=_now_iso(),
    )
    return {
        "intent": "work_effort_status",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "status_id": status_id,
        "previous_status_id": previous,
        "already_in_status": False,
        "is_terminal": _is_terminal(status_id),
        "returned_to_terminal": False,
        "approval_required": True,
    }


class ReportWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId")
    from_date: str | None = Field(None, description="Report window start (ISO)")
    thru_date: str | None = Field(None, description="Report window end (ISO)")


@tool("report_work_effort", args_schema=ReportWorkEffortArgs)
async def report_work_effort(**kwargs) -> dict:
    """Report on a work effort, its assignments, statuses and time (Clause 7.2)."""
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    from_date = kwargs.get("from_date")
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-WE-001 (report window)")

    row = await _require_work_effort(work_effort_id)
    assignments = _active(await _work_effort_assignments(work_effort_id))
    statuses = await _work_effort_statuses(work_effort_id)
    entries = await _find_rows("TimeEntry", {"workEffortId": work_effort_id})

    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    in_window = []
    total_hours = 0.0
    for entry in entries:
        when = _to_dt(entry.get("fromDate"))
        if when is None:
            continue
        if start is not None and when < start:
            continue
        if end is not None and when > end:
            continue
        in_window.append(entry)
        try:
            total_hours += float(entry.get("hours") or 0)
        except (TypeError, ValueError):
            continue

    return {
        "intent": "work_effort_report",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "work_effort_name": row.get("workEffortName"),
        "current_status_id": _status_of(row),
        "percent_complete": row.get("percentComplete"),
        "is_terminal": _is_terminal(_status_of(row)),
        "from_date": from_date,
        "thru_date": thru_date,
        "entry_count": len(in_window),
        "total_hours": total_hours,
        "assignments": [_assignment_summary(a) for a in assignments],
        "status_history": [
            {
                "status_id": s.get("statusId"),
                "status_datetime": s.get("statusDatetime"),
                "reason": s.get("reason"),
            }
            for s in statuses
        ],
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 8.1 / 8.2) - orchestrator-owned
# --------------------------------------------------------------------------- #
class CloseWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId to close")
    completion_date: str | None = Field(None, description="Actual completion date (ISO)")
    reason: str | None = Field(None, description="Reason / closing note")
    set_by_user_login: str | None = Field(None, description="User login closing the effort")


@tool("close_work_effort", args_schema=CloseWorkEffortArgs)
async def close_work_effort(**kwargs) -> dict:
    """Close / complete a work effort (Clause 8.1).

    Sets ``current_status_id=WORK_EFFORT_COMPLETED`` via ``createWorkEffortStatus``
    + ``updateWorkEffort``. The row is never deleted (R-WE-IMM).
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    row = await _require_work_effort(work_effort_id)
    current = _status_of(row)

    if current == "WORK_EFFORT_COMPLETED":
        return {
            "intent": "close_work_effort",
            "status": "SUCCESS",
            "work_effort_id": work_effort_id,
            "status_id": current,
            "already_closed": True,
            "is_closed": True,
            "row_deleted": False,
            "approval_required": True,
        }
    if current == "WORK_EFFORT_CANCELLED":
        raise ToolException(
            "R-WE-IMM: this work effort is cancelled; a cancelled work effort "
            "cannot be closed"
        )

    completion = kwargs.get("completion_date") or _now_iso()
    await _call(
        "workeffort",
        "createWorkEffortStatus",
        workEffortId=work_effort_id,
        statusId="WORK_EFFORT_COMPLETED",
        statusDatetime=_now_iso(),
        reason=kwargs.get("reason"),
        setByUserLogin=kwargs.get("set_by_user_login"),
    )
    await _call(
        "workeffort",
        "updateWorkEffort",
        workEffortId=work_effort_id,
        currentStatusId="WORK_EFFORT_COMPLETED",
        lastStatusUpdate=_now_iso(),
        actualCompletionDate=completion,
        percentComplete=100,
    )
    return {
        "intent": "close_work_effort",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "status_id": "WORK_EFFORT_COMPLETED",
        "already_closed": False,
        "is_closed": True,
        "completion_date": completion,
        "row_deleted": False,
        "approval_required": True,
        "next_step": "A completed work effort is read-only (R-WE-IMM); archive it with archive_work_effort (Clause 8.2).",
    }


class ArchiveWorkEffortArgs(BaseModel):
    work_effort_id: str = Field(..., description="workEffortId to archive")
    reason: str | None = Field(None, description="Reason / archival note")


def _archive_id(work_effort_id: str) -> str:
    seed = f"{work_effort_id}|{_today_iso()}".encode("utf-8")
    return "WEARCH-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + (
        hashlib.sha256(seed).hexdigest()[:8]
    )


@tool("archive_work_effort", args_schema=ArchiveWorkEffortArgs)
async def archive_work_effort(**kwargs) -> dict:
    """Archive a work effort (Clause 8.2).

    WE-3: there is no archive / delete service. This writes a
    ``work_effort_attribute`` marker (``WE_ARCHIVED=Y``) and never deletes the
    row. Archiving requires a terminal work effort (R-WE-IMM, TODO-REVIEW).
    """
    work_effort_id = str(kwargs["work_effort_id"]).strip()
    row = await _require_work_effort(work_effort_id)
    current = _status_of(row)

    already = await _archived(work_effort_id)
    if not _is_terminal(current):
        raise ToolException(
            "R-WE-IMM: archive requires a completed or cancelled work effort; "
            "close it first with close_work_effort (Clause 8.1)"
        )
    if not already:
        await _call(
            "workeffort",
            "createWorkEffortAttribute",
            workEffortId=work_effort_id,
            attrName=ARCHIVED_ATTR,
            attrValue="Y",
            attrDescription=kwargs.get("reason") or "Archived by the workeffort agent",
        )

    return {
        "intent": "archive_work_effort",
        "status": "SUCCESS",
        "work_effort_id": work_effort_id,
        "archive_id": _archive_id(work_effort_id),
        "already_archived": already,
        "is_archived": True,
        "read_only": True,
        "row_deleted": False,
        "approval_required": True,
        "next_step": (
            "The work_effort row is retained and now carries the archive marker; "
            "archiving never deletes data (Clause 8.2)."
        ),
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
WORK_TOOLS = [
    create_work_effort,
    update_work_effort,
    assign_work_effort,
    unassign_work_effort,
    link_work_efforts,
    get_work_effort,
]

TIME_TOOLS = [
    create_time_entry,
    update_time_entry,
    create_timesheet,
    approve_timesheet,
    get_timesheet,
]

PROGRESS_TOOLS = [
    update_work_effort_status,
    report_work_effort,
]

CLOSURE_TOOLS = [close_work_effort, archive_work_effort]
