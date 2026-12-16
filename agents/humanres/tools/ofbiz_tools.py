# tools/ofbiz_tools.py
"""High-level human-resources tools for the OFBiz domain subagents.

Every tool:
  - accepts a Pydantic-validated signature (LLM-friendly)
  - returns a JSON-serialisable dict
  - raises ``ToolException`` on a hard failure or an R-HR guard-rail breach
  - talks to the OFBiz MCP server over Streamable HTTP

The generated MCP server (``ofbiz-mcp/src/apiserver/server.py``) exposes the
humanres services on one write mount plus the shared read mount:

  - ``/mcp/humanres`` - employment, positions, pay, performance, training,
    leave and termination catalogues
  - ``/mcp/common``   - read-only ``performFind`` lookups

The domain document (``docdev/humanres_domain.md``) is a table catalogue only
and the reference ``humanres.md`` states no business rules, so every R-HR
structural invariant is derived from OFBiz entity semantics and is
``TODO-REVIEW`` (see ``skills/_shared/02-guard-rails.md``).

Service substitutions (approved at the humanres approval gate; documented in
``skills/assets/humanres-domain.md`` and ``GENERATION_REPORT.md``):

  - H-1 ``createSalaryStepNew`` -> ``createSalaryStep`` (writes salary_step_new)
  - H-2 ``createPersonTraining`` -> ``assignTraining`` (or ``applyTraining`` for
    a request); both write ``person_training``
  - H-3 ``terminate_employment`` -> ``updateEmployment(terminationTypeId,
    terminationReasonId, thruDate)``; there is no termination record table
  - H-4 ``close_payroll_period`` -> ``expirePayHistory`` on every open
    ``pay_history`` row in the period; there is no payroll-period table
  - H-5 ``archive_hr_record`` -> set ``thru_date`` through the record's own
    service; employment must use termination (H-3)
  - H-6 R-HR-004 "score in range" -> there is no score column: the rating must
    exist in ``perf_rating_type`` and the item type in ``perf_review_item_type``
  - H-7 R-HR-003 leave balance -> ``empl_leave`` has no hours column: balance
    comes from ``getPartyLeaveHoursForDate``; compare only when hours are given
  - H-8 R-HR-IMM "employment in TERMINATED" -> there is no status column:
    terminated means ``thru_date`` is set or ``termination_type_id`` is set
  - H-9 ``createTerminationType`` is kept alongside ``createTerminationReason``
    because R-HR-005 requires a type and the doc lists only the reason service
  - H-10 leave approval -> ``updateEmplLeaveStatus`` (kept alongside
    ``updateEmplLeave``)

PII: ``person`` / ``party`` PII and salary data are sensitive. These tools never
log or echo full PII: read replies return opaque party / employment IDs and
non-identifying HR columns only (see ``_redact`` and ``_PII_KEYS``).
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

# Defaults. TODO-REVIEW: no default catalogue values are stated by the doc.
DEFAULT_ROLE_TYPE_FROM = os.getenv("HR_DEFAULT_ROLE_TYPE_FROM", "INTERNAL_ORGANIZATIO")
DEFAULT_ROLE_TYPE_TO = os.getenv("HR_DEFAULT_ROLE_TYPE_TO", "EMPLOYEE")
DEFAULT_PERIOD_TYPE = os.getenv("HR_DEFAULT_PERIOD_TYPE", "MONTHLY")
DEFAULT_CURRENCY = os.getenv("HR_DEFAULT_CURRENCY", "USD")
DEFAULT_LEAVE_STATUS = os.getenv("HR_DEFAULT_LEAVE_STATUS", "LEAVE_REQUESTED")
LEAVE_APPROVED_STATUS = os.getenv("HR_LEAVE_APPROVED_STATUS", "LEAVE_APPROVED")
LEAVE_REJECTED_STATUS = os.getenv("HR_LEAVE_REJECTED_STATUS", "LEAVE_REJECTED")
DEFAULT_TRAINING_APPROVAL_STATUS = os.getenv(
    "HR_DEFAULT_TRAINING_APPROVAL_STATUS", "TRAINING_REQUESTED"
)
ARCHIVE_SCOPE = {
    s.strip().lower()
    for s in os.getenv(
        "HR_ARCHIVE_SCOPE", "pay_history,empl_leave,person_training,employment"
    ).split(",")
    if s.strip()
}

# Fields that must never be echoed in a read reply or a log line.
_PII_KEYS = {
    "firstName", "lastName", "middleName", "firstNameLocal", "lastNameLocal",
    "middleNameLocal", "otherLocal", "socialSecurityNumber", "birthDate",
    "passportNumber", "passportExpireDate", "emailAddress", "contactNumber",
    "address1", "address2", "city", "postalCode", "postalCodeExt",
    "stateProvinceGeoId", "countryGeoId", "countyGeoId", "municipalityGeoId",
    "houseNumber", "houseNumberExt", "attnName", "toName", "directions",
    "gender", "maritalStatusTypeId", "mothersMaidenName", "nickname",
    "personalTitle", "salutation", "suffix", "comments", "resumeText",
    "accountNumber", "routingNumber", "bankName",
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
    """Read every row of an entity (used by the payroll-close window scan)."""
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


def _latest(rows: list[dict[str, Any]], key: str = "fromDate") -> dict[str, Any]:
    """Return the row with the greatest ISO-ish ``key`` (lexical sort works)."""
    if not rows:
        return {}
    return sorted(rows, key=lambda r: str(r.get(key) or ""))[-1]


def _num(value: Any, default: float | None = 0.0) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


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


def _redact(row: dict[str, Any]) -> dict[str, Any]:
    """Drop PII fields from a row before it is returned or logged."""
    return {k: v for k, v in row.items() if k not in _PII_KEYS}


def _validate_window(
    from_date: Any,
    thru_date: Any,
    rule: str = "R-HR-001",
) -> None:
    """R-HR-001: from_date must be earlier than thru_date when both are set."""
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
async def _require_party(party_id: str) -> None:
    row = await _first("Party", {"partyId": party_id})
    if not row:
        raise ToolException(f"party {party_id} was not found")


async def _find_employments(party_id: str) -> list[dict[str, Any]]:
    return await _find_rows("Employment", {"partyIdTo": party_id})


def _employment_is_terminated(row: dict[str, Any]) -> bool:
    """R-HR-IMM / H-8: employment has no status column.

    A terminated employment is one with a ``thru_date`` or a
    ``termination_type_id`` set.
    """
    return bool(row.get("thruDate")) or bool(row.get("terminationTypeId"))


async def _require_employment(
    party_id: str,
    from_date: str | None = None,
) -> dict[str, Any]:
    rows = await _find_employments(party_id)
    if from_date:
        rows = [
            r for r in rows
            if str(r.get("fromDate") or "")[:10] == str(from_date)[:10]
        ]
    row = _latest(rows)
    if not row:
        raise ToolException(
            f"employment for party {party_id}"
            + (f" from {from_date}" if from_date else "")
            + " was not found"
        )
    return row


async def _require_mutable_employment(
    party_id: str,
    from_date: str | None = None,
) -> dict[str, Any]:
    """R-HR-IMM: a terminated employment is read-only except via reversal."""
    row = await _require_employment(party_id, from_date)
    if _employment_is_terminated(row):
        raise ToolException(
            f"R-HR-IMM: employment for party {party_id} is terminated "
            "(thru_date / termination_type_id set) and is read-only except via "
            "an approved reversal"
        )
    return row


async def _require_pay_grade(pay_grade_id: str) -> dict[str, Any]:
    row = await _first("PayGrade", {"payGradeId": pay_grade_id})
    if not row:
        raise ToolException(f"pay grade {pay_grade_id} was not found")
    return row


async def _require_rating_type(perf_rating_type_id: str) -> None:
    """R-HR-004: the rating must exist in perf_rating_type (H-6)."""
    row = await _first("PerfRatingType", {"perfRatingTypeId": perf_rating_type_id})
    if not row:
        raise ToolException(
            f"R-HR-004: unknown perf_rating_type {perf_rating_type_id!r}"
        )


async def _require_item_type(perf_review_item_type_id: str) -> None:
    """R-HR-004: the item type must exist in perf_review_item_type (H-6)."""
    row = await _first(
        "PerfReviewItemType", {"perfReviewItemTypeId": perf_review_item_type_id}
    )
    if not row:
        raise ToolException(
            f"R-HR-004: unknown perf_review_item_type "
            f"{perf_review_item_type_id!r}"
        )


async def _require_perf_review(perf_review_id: str) -> dict[str, Any]:
    row = await _first("PerfReview", {"perfReviewId": perf_review_id})
    if not row:
        raise ToolException(f"performance review {perf_review_id} was not found")
    return row


async def _require_leave_type(leave_type_id: str) -> None:
    row = await _first("EmplLeaveType", {"leaveTypeId": leave_type_id})
    if not row:
        raise ToolException(f"leave type {leave_type_id} was not found")


async def _require_empl_leave(
    party_id: str,
    leave_type_id: str,
    from_date: str,
) -> dict[str, Any]:
    row = await _first(
        "EmplLeave",
        {"partyId": party_id, "leaveTypeId": leave_type_id, "fromDate": from_date},
    )
    if not row:
        raise ToolException(
            f"leave request {party_id}/{leave_type_id}/{from_date} was not found"
        )
    return row


async def _require_termination_type(termination_type_id: str) -> None:
    """R-HR-005: termination type must exist in termination_type."""
    row = await _first(
        "TerminationType", {"terminationTypeId": termination_type_id}
    )
    if not row:
        raise ToolException(
            f"R-HR-005: unknown termination_type {termination_type_id!r}"
        )


async def _require_termination_reason(termination_reason_id: str) -> None:
    """R-HR-005: termination reason must exist in termination_reason."""
    row = await _first(
        "TerminationReason", {"terminationReasonId": termination_reason_id}
    )
    if not row:
        raise ToolException(
            f"R-HR-005: unknown termination_reason {termination_reason_id!r}"
        )


async def _leave_balance(
    party_id: str,
    leave_type_id: str,
    from_date: str,
) -> float | None:
    """R-HR-003 / H-7: remaining hours for a leave type via the OFBiz service."""
    result = await _call(
        "humanres",
        "getPartyLeaveHoursForDate",
        partyId=party_id,
        leaveTypeId=leave_type_id,
        fromDate=from_date,
    )
    for candidate in (
        result.get("hours") if isinstance(result, dict) else None,
        result.get("leaveHours") if isinstance(result, dict) else None,
        result.get("amount") if isinstance(result, dict) else None,
        result.get("data", {}).get("hours")
        if isinstance(result, dict) and isinstance(result.get("data"), dict)
        else None,
    ):
        value = _num(candidate, None)
        if value is not None:
            return value
    rows = _rows(result)
    if rows:
        row = rows[0]
        for key in ("hours", "leaveHours", "amount", "availableHours"):
            value = _num(row.get(key), None)
            if value is not None:
                return value
    return None


# --------------------------------------------------------------------------- #
# Employment tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateEmploymentArgs(BaseModel):
    party_id_to: str = Field(..., description="Employee party ID (partyIdTo)")
    from_date: str = Field(..., description="Employment start date (ISO)")
    party_id_from: str | None = Field(
        None, description=f"Employer party ID (default {DEFAULT_ROLE_TYPE_FROM})"
    )
    role_type_id_from: str | None = Field(
        None, description=f"Employer role type (default {DEFAULT_ROLE_TYPE_FROM})"
    )
    role_type_id_to: str | None = Field(
        None, description=f"Employee role type (default {DEFAULT_ROLE_TYPE_TO})"
    )
    thru_date: str | None = Field(None, description="Employment end date (ISO)")
    pay_grade_id: str | None = Field(None, description="Pay grade (R-HR-002)")
    period_type_id: str | None = Field(
        None, description=f"Pay period type (default {DEFAULT_PERIOD_TYPE})"
    )
    salary_step_seq_id: str | None = Field(None, description="Salary step sequence ID")
    amount: float | None = Field(None, description="Initial pay amount (R-HR-002)")
    comments: str | None = Field(None, description="Comment")


@tool("create_employment", args_schema=CreateEmploymentArgs)
async def create_employment(**kwargs) -> dict:
    """Create an employment relationship (Clause 5.1, approval required)."""
    party_id = kwargs["party_id_to"]
    from_date = kwargs["from_date"]
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date, "R-HR-001")
    await _require_party(party_id)

    amount = kwargs.get("amount")
    if amount is not None:
        if _num(amount, 0.0) <= 0:
            raise ToolException("R-HR-002: pay amount must be greater than zero")
        if not kwargs.get("pay_grade_id"):
            raise ToolException(
                "R-HR-002: an initial pay amount requires a pay_grade reference"
            )
        await _require_pay_grade(kwargs["pay_grade_id"])

    result = await _call(
        "humanres", "createEmployment",
        partyIdTo=party_id,
        partyIdFrom=kwargs.get("party_id_from") or DEFAULT_ROLE_TYPE_FROM,
        roleTypeIdFrom=kwargs.get("role_type_id_from") or DEFAULT_ROLE_TYPE_FROM,
        roleTypeIdTo=kwargs.get("role_type_id_to") or DEFAULT_ROLE_TYPE_TO,
        fromDate=from_date,
        thruDate=thru_date,
        payGradeId=kwargs.get("pay_grade_id"),
        periodTypeId=kwargs.get("period_type_id")
        or (DEFAULT_PERIOD_TYPE if amount is not None else None),
        salaryStepSeqId=kwargs.get("salary_step_seq_id"),
        amount=amount,
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "employment",
        "party_id": party_id,
        "employment_id": f"{party_id}@{from_date}",
        "from_date": from_date,
        "thru_date": thru_date,
        "pay_grade_id": kwargs.get("pay_grade_id"),
        "amount": amount,
        "is_terminated": False,
        "approval_required": True,
        "service": "createEmployment",
        "raw": result,
    }


class UpdateEmploymentArgs(BaseModel):
    party_id_to: str = Field(..., description="Employee party ID (partyIdTo)")
    from_date: str = Field(..., description="Employment start date (key)")
    party_id_from: str | None = Field(None, description="Employer party ID")
    role_type_id_from: str | None = Field(None, description="Employer role type")
    role_type_id_to: str | None = Field(None, description="Employee role type")
    comments: str | None = Field(None, description="Comment")


@tool("update_employment", args_schema=UpdateEmploymentArgs)
async def update_employment(**kwargs) -> dict:
    """Update an employment relationship (Clause 5.1, R-HR-IMM).

    Setting an end date / termination is a Clause 7.2 action: use
    ``terminate_employment`` so R-HR-005 is enforced.
    """
    party_id = kwargs["party_id_to"]
    from_date = kwargs["from_date"]
    row = await _require_mutable_employment(party_id, from_date)

    result = await _call(
        "humanres", "updateEmployment",
        partyIdTo=party_id,
        partyIdFrom=kwargs.get("party_id_from") or row.get("partyIdFrom"),
        roleTypeIdFrom=kwargs.get("role_type_id_from") or row.get("roleTypeIdFrom"),
        roleTypeIdTo=kwargs.get("role_type_id_to") or row.get("roleTypeIdTo"),
        fromDate=from_date,
    )
    return {
        "intent": "employment",
        "party_id": party_id,
        "employment_id": f"{party_id}@{from_date}",
        "from_date": from_date,
        "is_terminated": False,
        "approval_required": True,
        "service": "updateEmployment",
        "raw": result,
    }


class CreateEmplPositionArgs(BaseModel):
    empl_position_id: str | None = Field(
        None, description="Position ID; OFBiz may generate one"
    )
    empl_position_type_id: str | None = Field(None, description="Position type")
    status_id: str | None = Field(None, description="Position status")
    party_id: str | None = Field(None, description="Party associated with the position")
    budget_id: str | None = Field(None, description="Budget ID")
    budget_item_seq_id: str | None = Field(None, description="Budget item sequence")
    exempt_flag: str | None = Field(None, description="Y/N exempt flag")
    fulltime_flag: str | None = Field(None, description="Y/N full-time flag")
    salary_flag: str | None = Field(None, description="Y/N salary flag")
    temporary_flag: str | None = Field(None, description="Y/N temporary flag")
    actual_from_date: str | None = Field(None, description="Actual start date (ISO)")
    actual_thru_date: str | None = Field(None, description="Actual end date (ISO)")
    estimated_from_date: str | None = Field(None, description="Estimated start date (ISO)")
    estimated_thru_date: str | None = Field(None, description="Estimated end date (ISO)")


@tool("create_empl_position", args_schema=CreateEmplPositionArgs)
async def create_empl_position(**kwargs) -> dict:
    """Create an employee position (Clause 5.1)."""
    _validate_window(
        kwargs.get("actual_from_date"), kwargs.get("actual_thru_date"), "R-HR-001"
    )
    _validate_window(
        kwargs.get("estimated_from_date"),
        kwargs.get("estimated_thru_date"),
        "R-HR-001",
    )
    result = await _call(
        "humanres", "createEmplPosition",
        emplPositionId=kwargs.get("empl_position_id"),
        emplPositionTypeId=kwargs.get("empl_position_type_id"),
        statusId=kwargs.get("status_id"),
        partyId=kwargs.get("party_id"),
        budgetId=kwargs.get("budget_id"),
        budgetItemSeqId=kwargs.get("budget_item_seq_id"),
        exemptFlag=kwargs.get("exempt_flag"),
        fulltimeFlag=kwargs.get("fulltime_flag"),
        salaryFlag=kwargs.get("salary_flag"),
        temporaryFlag=kwargs.get("temporary_flag"),
        actualFromDate=kwargs.get("actual_from_date"),
        actualThruDate=kwargs.get("actual_thru_date"),
        estimatedFromDate=kwargs.get("estimated_from_date"),
        estimatedThruDate=kwargs.get("estimated_thru_date"),
    )
    empl_position_id = kwargs.get("empl_position_id") or await _created_id(
        result,
        "emplPositionId",
        "EmplPosition",
        {"emplPositionTypeId": kwargs.get("empl_position_type_id")},
    )
    if not empl_position_id:
        raise ToolException(
            "the position was created but its emplPositionId could not be resolved"
        )
    return {
        "intent": "empl_position",
        "empl_position_id": empl_position_id,
        "empl_position_type_id": kwargs.get("empl_position_type_id"),
        "approval_required": True,
        "service": "createEmplPosition",
        "raw": result,
    }


class CreateEmplPositionFulfillmentArgs(BaseModel):
    empl_position_id: str = Field(..., description="Position ID")
    party_id: str = Field(..., description="Employee party ID")
    from_date: str = Field(..., description="Fulfillment start date (ISO)")
    thru_date: str | None = Field(None, description="Fulfillment end date (ISO)")
    comments: str | None = Field(None, description="Comment")


@tool("create_empl_position_fulfillment", args_schema=CreateEmplPositionFulfillmentArgs)
async def create_empl_position_fulfillment(**kwargs) -> dict:
    """Fill a position with an employee (Clause 5.1)."""
    _validate_window(kwargs["from_date"], kwargs.get("thru_date"), "R-HR-001")
    await _require_party(kwargs["party_id"])
    result = await _call(
        "humanres", "createEmplPositionFulfillment",
        emplPositionId=kwargs["empl_position_id"],
        partyId=kwargs["party_id"],
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date"),
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "empl_position_fulfillment",
        "empl_position_id": kwargs["empl_position_id"],
        "party_id": kwargs["party_id"],
        "from_date": kwargs["from_date"],
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createEmplPositionFulfillment",
        "raw": result,
    }


class CreatePayGradeArgs(BaseModel):
    pay_grade_id: str = Field(..., description="PayGrade ID")
    pay_grade_name: str | None = Field(None, description="Pay grade name")
    comments: str | None = Field(None, description="Comment")


@tool("create_pay_grade", args_schema=CreatePayGradeArgs)
async def create_pay_grade(**kwargs) -> dict:
    """Create a pay grade (Clause 5.2)."""
    result = await _call(
        "humanres", "createPayGrade",
        payGradeId=kwargs["pay_grade_id"],
        payGradeName=kwargs.get("pay_grade_name"),
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "pay_grade",
        "pay_grade_id": kwargs["pay_grade_id"],
        "pay_grade_name": kwargs.get("pay_grade_name"),
        "approval_required": True,
        "service": "createPayGrade",
        "raw": result,
    }


class CreateSalaryStepArgs(BaseModel):
    pay_grade_id: str = Field(..., description="PayGrade ID (R-HR-002)")
    salary_step_seq_id: str = Field(..., description="Salary step sequence ID")
    from_date: str = Field(..., description="Valid-from date (ISO)")
    amount: float = Field(..., description="Step amount (R-HR-002, > 0)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    created_by_user_login: str | None = Field(None, description="Created by user login")
    last_modified_by_user_login: str | None = Field(
        None, description="Last modified by user login"
    )
    date_modified: str | None = Field(None, description="Date modified (ISO)")


@tool("create_salary_step", args_schema=CreateSalaryStepArgs)
async def create_salary_step(**kwargs) -> dict:
    """Create a salary step (Clause 5.2, H-1 substitution)."""
    _validate_window(kwargs["from_date"], kwargs.get("thru_date"), "R-HR-001")
    if _num(kwargs.get("amount"), 0.0) <= 0:
        raise ToolException("R-HR-002: salary step amount must be greater than zero")
    await _require_pay_grade(kwargs["pay_grade_id"])
    result = await _call(
        "humanres", "createSalaryStep",
        payGradeId=kwargs["pay_grade_id"],
        salaryStepSeqId=kwargs["salary_step_seq_id"],
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date"),
        amount=kwargs["amount"],
        createdByUserLogin=kwargs.get("created_by_user_login"),
        lastModifiedByUserLogin=kwargs.get("last_modified_by_user_login"),
        dateModified=kwargs.get("date_modified"),
    )
    return {
        "intent": "salary_step",
        "pay_grade_id": kwargs["pay_grade_id"],
        "salary_step_seq_id": kwargs["salary_step_seq_id"],
        "amount": kwargs["amount"],
        "from_date": kwargs["from_date"],
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createSalaryStep",
        "service_substitution": "H-1: createSalaryStepNew -> createSalaryStep",
        "raw": result,
    }


class CreatePayHistoryArgs(BaseModel):
    party_id_to: str = Field(..., description="Employee party ID (partyIdTo)")
    empl_from_date: str = Field(..., description="Employment start date (key)")
    from_date: str = Field(..., description="Pay record valid-from date (ISO)")
    amount: float = Field(..., description="Pay amount (R-HR-002, > 0)")
    pay_grade_id: str = Field(..., description="PayGrade ID (R-HR-002)")
    party_id_from: str | None = Field(None, description="Employer party ID")
    role_type_id_from: str | None = Field(None, description="Employer role type")
    role_type_id_to: str | None = Field(None, description="Employee role type")
    period_type_id: str | None = Field(
        None, description=f"Pay period type (default {DEFAULT_PERIOD_TYPE})"
    )
    salary_step_seq_id: str | None = Field(None, description="Salary step sequence ID")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    comments: str | None = Field(None, description="Comment")


@tool("create_pay_history", args_schema=CreatePayHistoryArgs)
async def create_pay_history(**kwargs) -> dict:
    """Add a pay-history record (Clause 5.2, approval + interrupt)."""
    party_id = kwargs["party_id_to"]
    _validate_window(kwargs["from_date"], kwargs.get("thru_date"), "R-HR-001")
    if _num(kwargs.get("amount"), 0.0) <= 0:
        raise ToolException("R-HR-002: pay amount must be greater than zero")
    if not kwargs.get("pay_grade_id"):
        raise ToolException(
            "R-HR-002: a pay_history record requires a pay_grade reference"
        )
    await _require_pay_grade(kwargs["pay_grade_id"])
    row = await _require_employment(party_id, kwargs["empl_from_date"])
    if _employment_is_terminated(row):
        raise ToolException(
            f"R-HR-IMM: employment for party {party_id} is terminated and read-only"
        )

    result = await _call(
        "humanres", "createPayHistory",
        partyIdTo=party_id,
        partyIdFrom=kwargs.get("party_id_from") or row.get("partyIdFrom"),
        roleTypeIdFrom=kwargs.get("role_type_id_from")
        or row.get("roleTypeIdFrom") or DEFAULT_ROLE_TYPE_FROM,
        roleTypeIdTo=kwargs.get("role_type_id_to")
        or row.get("roleTypeIdTo") or DEFAULT_ROLE_TYPE_TO,
        emplFromDate=kwargs["empl_from_date"],
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date"),
        payGradeId=kwargs["pay_grade_id"],
        periodTypeId=kwargs.get("period_type_id") or DEFAULT_PERIOD_TYPE,
        salaryStepSeqId=kwargs.get("salary_step_seq_id"),
        amount=kwargs["amount"],
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "pay_history",
        "party_id": party_id,
        "from_date": kwargs["from_date"],
        "empl_from_date": kwargs["empl_from_date"],
        "thru_date": kwargs.get("thru_date"),
        "pay_grade_id": kwargs["pay_grade_id"],
        "amount": kwargs["amount"],
        "is_terminated": False,
        "approval_required": True,
        "service": "createPayHistory",
        "raw": result,
    }


class GetEmploymentArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")


@tool("get_employment", args_schema=GetEmploymentArgs)
async def get_employment(**kwargs) -> dict:
    """Fetch employment, current data and pay history for a party (PII-safe)."""
    party_id = kwargs["party_id"]
    current = await _call(
        "humanres", "getCurrentPartyEmploymentData", partyId=party_id
    )
    employments = await _find_employments(party_id)
    pay_rows = await _find_rows("PayHistory", {"partyIdTo": party_id})
    latest = _latest(employments)
    return {
        "intent": "employment",
        "party_id": party_id,
        "is_terminated": _employment_is_terminated(latest) if latest else False,
        "employment": [_redact(r) for r in employments],
        "pay_history": [_redact(r) for r in pay_rows],
        "current": _redact(current.get("data", current))
        if isinstance(current, dict) else {},
    }


class GetPayHistoryArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    from_date: str | None = Field(None, description="Filter by pay record from-date")


@tool("get_pay_history", args_schema=GetPayHistoryArgs)
async def get_pay_history(**kwargs) -> dict:
    """Fetch pay-history rows for a party (PII-safe)."""
    conditions: dict[str, Any] = {"partyIdTo": kwargs["party_id"]}
    if kwargs.get("from_date"):
        conditions["fromDate"] = kwargs["from_date"]
    rows = await _find_rows("PayHistory", conditions)
    return {
        "intent": "pay_history",
        "party_id": kwargs["party_id"],
        "pay_history": [_redact(r) for r in rows],
    }


# --------------------------------------------------------------------------- #
# Performance & training tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class CreatePerfReviewArgs(BaseModel):
    perf_review_id: str = Field(..., description="PerfReview ID")
    employee_party_id: str = Field(..., description="Employee party ID")
    manager_party_id: str = Field(..., description="Manager party ID")
    from_date: str = Field(..., description="Review period start (ISO)")
    thru_date: str | None = Field(None, description="Review period end (ISO)")
    employee_role_type_id: str | None = Field(
        None, description=f"Employee role type (default {DEFAULT_ROLE_TYPE_TO})"
    )
    manager_role_type_id: str | None = Field(None, description="Manager role type")
    empl_position_id: str | None = Field(None, description="Position ID")
    payment_id: str | None = Field(None, description="Payment ID")
    comments: str | None = Field(None, description="Comment")


@tool("create_perf_review", args_schema=CreatePerfReviewArgs)
async def create_perf_review(**kwargs) -> dict:
    """Create a performance review (Clause 6.1, approval required)."""
    _validate_window(kwargs["from_date"], kwargs.get("thru_date"), "R-HR-001")
    await _require_party(kwargs["employee_party_id"])
    await _require_party(kwargs["manager_party_id"])
    sod_same_party = kwargs["employee_party_id"] == kwargs["manager_party_id"]

    result = await _call(
        "humanres", "createPerfReview",
        perfReviewId=kwargs["perf_review_id"],
        employeePartyId=kwargs["employee_party_id"],
        employeeRoleTypeId=kwargs.get("employee_role_type_id")
        or DEFAULT_ROLE_TYPE_TO,
        managerPartyId=kwargs["manager_party_id"],
        managerRoleTypeId=kwargs.get("manager_role_type_id") or "MANAGER",
        emplPositionId=kwargs.get("empl_position_id"),
        paymentId=kwargs.get("payment_id"),
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date"),
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "perf_review",
        "perf_review_id": kwargs["perf_review_id"],
        "employee_party_id": kwargs["employee_party_id"],
        "manager_party_id": kwargs["manager_party_id"],
        "from_date": kwargs["from_date"],
        "thru_date": kwargs.get("thru_date"),
        # Segregation of duties is a SHOULD in 05-compliance; surface it.
        "sod_review_required": sod_same_party,
        "approval_required": True,
        "service": "createPerfReview",
        "raw": result,
    }


class CreatePerfReviewItemArgs(BaseModel):
    perf_review_id: str = Field(..., description="PerfReview ID")
    employee_party_id: str = Field(..., description="Employee party ID")
    perf_review_item_type_id: str = Field(
        ..., description="PerfReviewItemType ID (R-HR-004)"
    )
    perf_rating_type_id: str = Field(
        ..., description="PerfRatingType ID (R-HR-004)"
    )
    employee_role_type_id: str | None = Field(None, description="Employee role type")
    comments: str | None = Field(None, description="Comment")


@tool("create_perf_review_item", args_schema=CreatePerfReviewItemArgs)
async def create_perf_review_item(**kwargs) -> dict:
    """Add a performance-review item (Clause 6.1, R-HR-004)."""
    await _require_perf_review(kwargs["perf_review_id"])
    await _require_item_type(kwargs["perf_review_item_type_id"])
    await _require_rating_type(kwargs["perf_rating_type_id"])
    result = await _call(
        "humanres", "createPerfReviewItem",
        perfReviewId=kwargs["perf_review_id"],
        employeePartyId=kwargs["employee_party_id"],
        employeeRoleTypeId=kwargs.get("employee_role_type_id")
        or DEFAULT_ROLE_TYPE_TO,
        perfReviewItemTypeId=kwargs["perf_review_item_type_id"],
        perfRatingTypeId=kwargs["perf_rating_type_id"],
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "perf_review_item",
        "perf_review_id": kwargs["perf_review_id"],
        "employee_party_id": kwargs["employee_party_id"],
        "perf_review_item_type_id": kwargs["perf_review_item_type_id"],
        "perf_rating_type_id": kwargs["perf_rating_type_id"],
        "item_type_exists": True,
        "rating_exists": True,
        "approval_required": True,
        "service": "createPerfReviewItem",
        "raw": result,
    }


class CreatePerfRatingTypeArgs(BaseModel):
    perf_rating_type_id: str = Field(..., description="PerfRatingType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")
    has_table: str | None = Field(None, description="Y/N has-table flag")


@tool("create_perf_rating_type", args_schema=CreatePerfRatingTypeArgs)
async def create_perf_rating_type(**kwargs) -> dict:
    """Create a performance rating catalogue entry (R-HR-004)."""
    result = await _call(
        "humanres", "createPerfRatingType",
        perfRatingTypeId=kwargs["perf_rating_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
        hasTable=kwargs.get("has_table"),
    )
    return {
        "intent": "perf_rating_type",
        "perf_rating_type_id": kwargs["perf_rating_type_id"],
        "approval_required": True,
        "service": "createPerfRatingType",
        "raw": result,
    }


class CreatePerfReviewItemTypeArgs(BaseModel):
    perf_review_item_type_id: str = Field(..., description="PerfReviewItemType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")
    has_table: str | None = Field(None, description="Y/N has-table flag")


@tool("create_perf_review_item_type", args_schema=CreatePerfReviewItemTypeArgs)
async def create_perf_review_item_type(**kwargs) -> dict:
    """Create a performance item-type catalogue entry (R-HR-004)."""
    result = await _call(
        "humanres", "createPerfReviewItemType",
        perfReviewItemTypeId=kwargs["perf_review_item_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
        hasTable=kwargs.get("has_table"),
    )
    return {
        "intent": "perf_review_item_type",
        "perf_review_item_type_id": kwargs["perf_review_item_type_id"],
        "approval_required": True,
        "service": "createPerfReviewItemType",
        "raw": result,
    }


class _TrainingArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    training_class_type_id: str | None = Field(None, description="Training class type")
    work_effort_id: str | None = Field(None, description="WorkEffort ID")
    training_request_id: str | None = Field(None, description="TrainingRequest ID")
    from_date: str | None = Field(None, description="Start date (ISO)")
    thru_date: str | None = Field(None, description="End date (ISO)")
    approval_status: str | None = Field(
        None,
        description=f"Approval status (default {DEFAULT_TRAINING_APPROVAL_STATUS})",
    )
    approver_id: str | None = Field(None, description="Approver party ID")
    reason: str | None = Field(None, description="Reason")


class AssignTrainingArgs(_TrainingArgs):
    pass


@tool("create_person_training", args_schema=AssignTrainingArgs)
async def create_person_training(**kwargs) -> dict:
    """Assign training to a person (Clause 6.2, H-2 substitution)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-HR-001")
    await _require_party(kwargs["party_id"])
    from_date = kwargs.get("from_date") or _today_iso()
    status = kwargs.get("approval_status") or DEFAULT_TRAINING_APPROVAL_STATUS
    result = await _call(
        "humanres", "assignTraining",
        partyId=kwargs["party_id"],
        trainingClassTypeId=kwargs.get("training_class_type_id"),
        workEffortId=kwargs.get("work_effort_id"),
        trainingRequestId=kwargs.get("training_request_id"),
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
        approvalStatus=status,
        approverId=kwargs.get("approver_id"),
        reason=kwargs.get("reason"),
    )
    training_request_id = kwargs.get("training_request_id") or await _created_id(
        result,
        "trainingRequestId",
        "PersonTraining",
        {
            "partyId": kwargs["party_id"],
            "trainingClassTypeId": kwargs.get("training_class_type_id"),
            "fromDate": from_date,
        },
    )
    return {
        "intent": "person_training",
        "party_id": kwargs["party_id"],
        "training_request_id": training_request_id,
        "training_class_type_id": kwargs.get("training_class_type_id"),
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_status": status,
        "approval_required": True,
        "service": "assignTraining",
        "service_substitution": "H-2: createPersonTraining -> assignTraining",
        "raw": result,
    }


class ApplyTrainingArgs(_TrainingArgs):
    party_id: str = Field(..., description="Employee party ID")


@tool("apply_training", args_schema=ApplyTrainingArgs)
async def apply_training(**kwargs) -> dict:
    """Create a training request for a person (Clause 6.2, H-2 substitution)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-HR-001")
    await _require_party(kwargs["party_id"])
    from_date = kwargs.get("from_date") or _today_iso()
    status = kwargs.get("approval_status") or DEFAULT_TRAINING_APPROVAL_STATUS
    result = await _call(
        "humanres", "applyTraining",
        partyId=kwargs["party_id"],
        trainingClassTypeId=kwargs.get("training_class_type_id"),
        workEffortId=kwargs.get("work_effort_id"),
        trainingRequestId=kwargs.get("training_request_id"),
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
        approvalStatus=status,
        approverId=kwargs.get("approver_id"),
        reason=kwargs.get("reason"),
    )
    training_request_id = kwargs.get("training_request_id") or await _created_id(
        result,
        "trainingRequestId",
        "PersonTraining",
        {
            "partyId": kwargs["party_id"],
            "trainingClassTypeId": kwargs.get("training_class_type_id"),
            "fromDate": from_date,
        },
    )
    return {
        "intent": "person_training",
        "party_id": kwargs["party_id"],
        "training_request_id": training_request_id,
        "training_class_type_id": kwargs.get("training_class_type_id"),
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_status": status,
        "approval_required": True,
        "service": "applyTraining",
        "service_substitution": "H-2: createPersonTraining -> applyTraining",
        "raw": result,
    }


class UpdateTrainingStatusArgs(BaseModel):
    training_request_id: str = Field(..., description="TrainingRequest ID")
    approval_status: str = Field(..., description="New approval status")
    party_id: str | None = Field(None, description="Employee party ID")
    approver_id: str | None = Field(None, description="Approver party ID")
    training_class_type_id: str | None = Field(None, description="Training class type")
    work_effort_id: str | None = Field(None, description="WorkEffort ID")
    from_date: str | None = Field(None, description="Start date (ISO)")
    thru_date: str | None = Field(None, description="End date (ISO)")
    reason: str | None = Field(None, description="Reason")


@tool("update_training_status", args_schema=UpdateTrainingStatusArgs)
async def update_training_status(**kwargs) -> dict:
    """Approve / reject a training request (Clause 6.2)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-HR-001")
    row = await _first(
        "PersonTraining", {"trainingRequestId": kwargs["training_request_id"]}
    )
    if not row:
        raise ToolException(
            f"training request {kwargs['training_request_id']} was not found"
        )
    result = await _call(
        "humanres", "updateTrainingStatus",
        trainingRequestId=kwargs["training_request_id"],
        approvalStatus=kwargs["approval_status"],
        partyId=kwargs.get("party_id") or row.get("partyId"),
        approverId=kwargs.get("approver_id"),
        trainingClassTypeId=kwargs.get("training_class_type_id")
        or row.get("trainingClassTypeId"),
        workEffortId=kwargs.get("work_effort_id") or row.get("workEffortId"),
        fromDate=kwargs.get("from_date") or row.get("fromDate"),
        thruDate=kwargs.get("thru_date") or row.get("thruDate"),
        reason=kwargs.get("reason"),
    )
    return {
        "intent": "training_status",
        "training_request_id": kwargs["training_request_id"],
        "party_id": kwargs.get("party_id") or row.get("partyId"),
        "approval_status": kwargs["approval_status"],
        "approval_required": True,
        "service": "updateTrainingStatus",
        "raw": result,
    }


class CreateTrainingTypesArgs(BaseModel):
    training_class_type_id: str = Field(..., description="TrainingClassType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")


@tool("create_training_types", args_schema=CreateTrainingTypesArgs)
async def create_training_types(**kwargs) -> dict:
    """Create a training class type (Clause 6.2)."""
    result = await _call(
        "humanres", "createTrainingTypes",
        trainingClassTypeId=kwargs["training_class_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
    )
    return {
        "intent": "training_type",
        "training_class_type_id": kwargs["training_class_type_id"],
        "approval_required": True,
        "service": "createTrainingTypes",
        "raw": result,
    }


class GetPerformanceArgs(BaseModel):
    perf_review_id: str = Field(..., description="PerfReview ID")


@tool("get_performance", args_schema=GetPerformanceArgs)
async def get_performance(**kwargs) -> dict:
    """Fetch a performance review with its items (PII-safe)."""
    review = await _require_perf_review(kwargs["perf_review_id"])
    items = await _find_rows(
        "PerfReviewItem", {"perfReviewId": kwargs["perf_review_id"]}
    )
    return {
        "intent": "perf_review",
        "perf_review_id": kwargs["perf_review_id"],
        "review": _redact(review),
        "items": [_redact(r) for r in items],
    }


class GetTrainingArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    training_request_id: str | None = Field(None, description="TrainingRequest ID")


@tool("get_training", args_schema=GetTrainingArgs)
async def get_training(**kwargs) -> dict:
    """Fetch training records for a party (PII-safe)."""
    conditions: dict[str, Any] = {"partyId": kwargs["party_id"]}
    if kwargs.get("training_request_id"):
        conditions["trainingRequestId"] = kwargs["training_request_id"]
    rows = await _find_rows("PersonTraining", conditions)
    return {
        "intent": "person_training",
        "party_id": kwargs["party_id"],
        "training": [_redact(r) for r in rows],
    }


# --------------------------------------------------------------------------- #
# Leave & termination tools (Clauses 7.1 / 7.2)
# --------------------------------------------------------------------------- #
class CreateEmplLeaveArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    leave_type_id: str = Field(..., description="LeaveType ID")
    from_date: str = Field(..., description="Leave start date (ISO)")
    thru_date: str | None = Field(None, description="Leave end date (ISO)")
    requested_hours: float | None = Field(
        None, description="Requested hours for the balance check (R-HR-003)"
    )
    empl_leave_reason_type_id: str | None = Field(
        None, description="Leave reason type"
    )
    approver_party_id: str | None = Field(None, description="Approver party ID")
    leave_status: str | None = Field(
        None, description=f"Leave status (default {DEFAULT_LEAVE_STATUS})"
    )
    description: str | None = Field(None, description="Description")


@tool("create_empl_leave", args_schema=CreateEmplLeaveArgs)
async def create_empl_leave(**kwargs) -> dict:
    """Create a leave request (Clause 7.1, R-HR-003, approval required)."""
    party_id = kwargs["party_id"]
    leave_type_id = kwargs["leave_type_id"]
    from_date = kwargs["from_date"]
    _validate_window(from_date, kwargs.get("thru_date"), "R-HR-001")
    await _require_party(party_id)
    await _require_leave_type(leave_type_id)

    requested = _num(kwargs.get("requested_hours"), None)
    available: float | None = None
    balance_ok: bool | None = None
    if requested is not None:
        if requested <= 0:
            raise ToolException("R-HR-003: requested leave hours must be positive")
        available = await _leave_balance(party_id, leave_type_id, from_date)
        if available is not None:
            balance_ok = requested <= available
            if not balance_ok:
                raise ToolException(
                    f"R-HR-003: requested {requested} hours exceeds the remaining "
                    f"{available} hours for leave type {leave_type_id}"
                )

    result = await _call(
        "humanres", "createEmplLeave",
        partyId=party_id,
        leaveTypeId=leave_type_id,
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
        emplLeaveReasonTypeId=kwargs.get("empl_leave_reason_type_id"),
        approverPartyId=kwargs.get("approver_party_id"),
        leaveStatus=kwargs.get("leave_status") or DEFAULT_LEAVE_STATUS,
        description=kwargs.get("description"),
    )
    return {
        "intent": "empl_leave",
        "party_id": party_id,
        "leave_id": f"{party_id}:{leave_type_id}:{from_date}",
        "leave_type_id": leave_type_id,
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "requested_hours": requested,
        "available_hours": available,
        "leave_balance_ok": balance_ok,
        "leave_status": kwargs.get("leave_status") or DEFAULT_LEAVE_STATUS,
        "approval_required": True,
        "service": "createEmplLeave",
        "raw": result,
    }


class UpdateEmplLeaveArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    leave_type_id: str = Field(..., description="LeaveType ID")
    from_date: str = Field(..., description="Leave start date (key)")
    thru_date: str | None = Field(None, description="Leave end date (ISO)")
    empl_leave_reason_type_id: str | None = Field(None, description="Leave reason type")
    approver_party_id: str | None = Field(None, description="Approver party ID")
    leave_status: str | None = Field(None, description="Leave status")
    description: str | None = Field(None, description="Description")


@tool("update_empl_leave", args_schema=UpdateEmplLeaveArgs)
async def update_empl_leave(**kwargs) -> dict:
    """Update a leave request (Clause 7.1)."""
    _validate_window(kwargs["from_date"], kwargs.get("thru_date"), "R-HR-001")
    row = await _require_empl_leave(
        kwargs["party_id"], kwargs["leave_type_id"], kwargs["from_date"]
    )
    result = await _call(
        "humanres", "updateEmplLeave",
        partyId=kwargs["party_id"],
        leaveTypeId=kwargs["leave_type_id"],
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date"),
        emplLeaveReasonTypeId=kwargs.get("empl_leave_reason_type_id"),
        approverPartyId=kwargs.get("approver_party_id"),
        leaveStatus=kwargs.get("leave_status") or row.get("leaveStatus"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "empl_leave",
        "party_id": kwargs["party_id"],
        "leave_id": f"{kwargs['party_id']}:{kwargs['leave_type_id']}:{kwargs['from_date']}",
        "leave_type_id": kwargs["leave_type_id"],
        "from_date": kwargs["from_date"],
        "thru_date": kwargs.get("thru_date") or row.get("thruDate"),
        "leave_status": kwargs.get("leave_status") or row.get("leaveStatus"),
        "approval_required": True,
        "service": "updateEmplLeave",
        "raw": result,
    }


class UpdateEmplLeaveStatusArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    leave_type_id: str = Field(..., description="LeaveType ID")
    from_date: str = Field(..., description="Leave start date (key)")
    leave_status: str = Field(..., description="New leave status")
    approver_party_id: str | None = Field(None, description="Approver party ID")
    empl_leave_reason_type_id: str | None = Field(None, description="Leave reason type")
    thru_date: str | None = Field(None, description="Leave end date (ISO)")
    description: str | None = Field(None, description="Description")


@tool("update_empl_leave_status", args_schema=UpdateEmplLeaveStatusArgs)
async def update_empl_leave_status(**kwargs) -> dict:
    """Change a leave status via the dedicated service (H-10)."""
    row = await _require_empl_leave(
        kwargs["party_id"], kwargs["leave_type_id"], kwargs["from_date"]
    )
    result = await _call(
        "humanres", "updateEmplLeaveStatus",
        partyId=kwargs["party_id"],
        leaveTypeId=kwargs["leave_type_id"],
        fromDate=kwargs["from_date"],
        thruDate=kwargs.get("thru_date") or row.get("thruDate"),
        leaveStatus=kwargs["leave_status"],
        approverPartyId=kwargs.get("approver_party_id"),
        emplLeaveReasonTypeId=kwargs.get("empl_leave_reason_type_id")
        or row.get("emplLeaveReasonTypeId"),
        description=kwargs.get("description") or row.get("description"),
    )
    return {
        "intent": "leave_status",
        "party_id": kwargs["party_id"],
        "leave_id": f"{kwargs['party_id']}:{kwargs['leave_type_id']}:{kwargs['from_date']}",
        "leave_type_id": kwargs["leave_type_id"],
        "from_date": kwargs["from_date"],
        "leave_status": kwargs["leave_status"],
        "approval_required": True,
        "service": "updateEmplLeaveStatus",
        "service_substitution": "H-10: leave approval -> updateEmplLeaveStatus",
        "raw": result,
    }


class ApproveEmplLeaveArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    leave_type_id: str = Field(..., description="LeaveType ID")
    from_date: str = Field(..., description="Leave start date (key)")
    approver_party_id: str = Field(..., description="Approver party ID")


@tool("approve_empl_leave", args_schema=ApproveEmplLeaveArgs)
async def approve_empl_leave(**kwargs) -> dict:
    """Approve a leave request (Clause 7.1, H-10)."""
    return await update_empl_leave_status(
        party_id=kwargs["party_id"],
        leave_type_id=kwargs["leave_type_id"],
        from_date=kwargs["from_date"],
        leave_status=LEAVE_APPROVED_STATUS,
        approver_party_id=kwargs["approver_party_id"],
    )


class RejectEmplLeaveArgs(ApproveEmplLeaveArgs):
    pass


@tool("reject_empl_leave", args_schema=RejectEmplLeaveArgs)
async def reject_empl_leave(**kwargs) -> dict:
    """Reject a leave request (Clause 7.1, H-10)."""
    return await update_empl_leave_status(
        party_id=kwargs["party_id"],
        leave_type_id=kwargs["leave_type_id"],
        from_date=kwargs["from_date"],
        leave_status=LEAVE_REJECTED_STATUS,
        approver_party_id=kwargs["approver_party_id"],
    )


class CreateEmplLeaveTypeArgs(BaseModel):
    leave_type_id: str = Field(..., description="LeaveType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")
    has_table: str | None = Field(None, description="Y/N has-table flag")


@tool("create_empl_leave_type", args_schema=CreateEmplLeaveTypeArgs)
async def create_empl_leave_type(**kwargs) -> dict:
    """Create a leave-type catalogue entry (Clause 7.1)."""
    result = await _call(
        "humanres", "createEmplLeaveType",
        leaveTypeId=kwargs["leave_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
        hasTable=kwargs.get("has_table"),
    )
    return {
        "intent": "empl_leave_type",
        "leave_type_id": kwargs["leave_type_id"],
        "approval_required": True,
        "service": "createEmplLeaveType",
        "raw": result,
    }


class CreateEmplLeaveReasonTypeArgs(BaseModel):
    empl_leave_reason_type_id: str = Field(..., description="EmplLeaveReasonType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")
    has_table: str | None = Field(None, description="Y/N has-table flag")


@tool("create_empl_leave_reason_type", args_schema=CreateEmplLeaveReasonTypeArgs)
async def create_empl_leave_reason_type(**kwargs) -> dict:
    """Create a leave-reason catalogue entry (Clause 7.1)."""
    result = await _call(
        "humanres", "createEmplLeaveReasonType",
        emplLeaveReasonTypeId=kwargs["empl_leave_reason_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
        hasTable=kwargs.get("has_table"),
    )
    return {
        "intent": "empl_leave_reason_type",
        "empl_leave_reason_type_id": kwargs["empl_leave_reason_type_id"],
        "approval_required": True,
        "service": "createEmplLeaveReasonType",
        "raw": result,
    }


class CreateTerminationReasonArgs(BaseModel):
    termination_reason_id: str = Field(..., description="TerminationReason ID")
    description: str | None = Field(None, description="Description")


@tool("create_termination_reason", args_schema=CreateTerminationReasonArgs)
async def create_termination_reason(**kwargs) -> dict:
    """Create a termination reason catalogue entry (Clause 7.2, R-HR-005)."""
    result = await _call(
        "humanres", "createTerminationReason",
        terminationReasonId=kwargs["termination_reason_id"],
        description=kwargs.get("description"),
    )
    return {
        "intent": "termination_reason",
        "termination_reason_id": kwargs["termination_reason_id"],
        "approval_required": True,
        "service": "createTerminationReason",
        "raw": result,
    }


class CreateTerminationTypeArgs(BaseModel):
    termination_type_id: str = Field(..., description="TerminationType ID")
    description: str | None = Field(None, description="Description")
    parent_type_id: str | None = Field(None, description="Parent type ID")
    has_table: str | None = Field(None, description="Y/N has-table flag")


@tool("create_termination_type", args_schema=CreateTerminationTypeArgs)
async def create_termination_type(**kwargs) -> dict:
    """Create a termination type catalogue entry (Clause 7.2, H-9)."""
    result = await _call(
        "humanres", "createTerminationType",
        terminationTypeId=kwargs["termination_type_id"],
        description=kwargs.get("description"),
        parentTypeId=kwargs.get("parent_type_id"),
        hasTable=kwargs.get("has_table"),
    )
    return {
        "intent": "termination_type",
        "termination_type_id": kwargs["termination_type_id"],
        "approval_required": True,
        "service": "createTerminationType",
        "service_substitution": "H-9: termination type catalogue service added",
        "raw": result,
    }


class TerminateEmploymentArgs(BaseModel):
    party_id_to: str = Field(..., description="Employee party ID (partyIdTo)")
    from_date: str = Field(..., description="Employment start date (key)")
    termination_type_id: str = Field(..., description="TerminationType ID (R-HR-005)")
    termination_reason_id: str = Field(
        ..., description="TerminationReason ID (R-HR-005)"
    )
    thru_date: str = Field(..., description="Termination effective date (ISO)")
    party_id_from: str | None = Field(None, description="Employer party ID")
    role_type_id_from: str | None = Field(None, description="Employer role type")
    role_type_id_to: str | None = Field(None, description="Employee role type")


@tool("terminate_employment", args_schema=TerminateEmploymentArgs)
async def terminate_employment(**kwargs) -> dict:
    """Terminate an employment (Clause 7.2, H-3, R-HR-005, approval+interrupt)."""
    party_id = kwargs["party_id_to"]
    from_date = kwargs["from_date"]
    thru_date = kwargs["thru_date"]
    _validate_window(from_date, thru_date, "R-HR-001")
    await _require_party(party_id)
    row = await _require_employment(party_id, from_date)
    if _employment_is_terminated(row):
        raise ToolException(
            f"R-HR-IMM: employment for party {party_id} is already terminated"
        )
    await _require_termination_type(kwargs["termination_type_id"])
    await _require_termination_reason(kwargs["termination_reason_id"])

    result = await _call(
        "humanres", "updateEmployment",
        partyIdTo=party_id,
        partyIdFrom=kwargs.get("party_id_from") or row.get("partyIdFrom"),
        roleTypeIdFrom=kwargs.get("role_type_id_from") or row.get("roleTypeIdFrom"),
        roleTypeIdTo=kwargs.get("role_type_id_to") or row.get("roleTypeIdTo"),
        fromDate=from_date,
        thruDate=thru_date,
        terminationTypeId=kwargs["termination_type_id"],
        terminationReasonId=kwargs["termination_reason_id"],
    )
    return {
        "intent": "termination",
        "party_id": party_id,
        "employment_id": f"{party_id}@{from_date}",
        "termination_type_id": kwargs["termination_type_id"],
        "termination_reason_id": kwargs["termination_reason_id"],
        "from_date": from_date,
        "thru_date": thru_date,
        "termination_type_exists": True,
        "termination_reason_exists": True,
        "is_terminated": True,
        "approval_required": True,
        "service": "updateEmployment",
        "service_substitution": (
            "H-3: termination -> updateEmployment(terminationTypeId, "
            "terminationReasonId, thruDate)"
        ),
        "raw": result,
    }


class GetLeaveArgs(BaseModel):
    party_id: str = Field(..., description="Employee party ID")
    leave_type_id: str | None = Field(None, description="Filter by leave type")
    as_of_date: str | None = Field(None, description="Balance as-of date (ISO)")


@tool("get_leave", args_schema=GetLeaveArgs)
async def get_leave(**kwargs) -> dict:
    """Fetch leave records and (optionally) the remaining balance (PII-safe)."""
    conditions: dict[str, Any] = {"partyId": kwargs["party_id"]}
    if kwargs.get("leave_type_id"):
        conditions["leaveTypeId"] = kwargs["leave_type_id"]
    rows = await _find_rows("EmplLeave", conditions)
    available = None
    if kwargs.get("leave_type_id"):
        available = await _leave_balance(
            kwargs["party_id"],
            kwargs["leave_type_id"],
            kwargs.get("as_of_date") or _today_iso(),
        )
    return {
        "intent": "empl_leave",
        "party_id": kwargs["party_id"],
        "leave_type_id": kwargs.get("leave_type_id"),
        "available_hours": available,
        "leave": [_redact(r) for r in rows],
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 8.1 / 8.2 - orchestrator-owned)
# --------------------------------------------------------------------------- #
class ClosePayrollPeriodArgs(BaseModel):
    period_start: str = Field(..., description="Payroll period start (ISO)")
    period_end: str = Field(..., description="Payroll period end (ISO)")
    party_id: str | None = Field(None, description="Limit to one employee party")
    note: str | None = Field(None, description="Close reason / evidence")


@tool("close_payroll_period", args_schema=ClosePayrollPeriodArgs)
async def close_payroll_period(**kwargs) -> dict:
    """Close a payroll period by expiring open pay_history rows (Clause 8.1, H-4).

    There is no payroll-period table: the period is a date window over
    ``pay_history``. Every open row whose ``from_date`` falls inside the window
    is expired with ``expirePayHistory``; totals are aggregated per employee.
    """
    period_start = kwargs["period_start"]
    period_end = kwargs["period_end"]
    _validate_window(period_start, period_end, "Clause 8.1")
    start = _to_dt(period_start)
    end = _to_dt(period_end)
    if start is None or end is None:
        raise ToolException(
            "Clause 8.1: period_start and period_end must be ISO dates"
        )

    if kwargs.get("party_id"):
        rows = await _find_rows("PayHistory", {"partyIdTo": kwargs["party_id"]})
    else:
        rows = await _find_all("PayHistory")

    totals: dict[str, float] = {}
    closed = 0
    skipped = 0
    for row in rows:
        row_from = _to_dt(row.get("fromDate"))
        if row_from is None or row_from < start or row_from > end:
            continue
        if row.get("thruDate"):
            skipped += 1
            continue
        party = str(row.get("partyIdTo") or "")
        amount = _num(row.get("amount"), 0.0) or 0.0
        totals[party] = round(totals.get(party, 0.0) + amount, 2)
        await _call(
            "humanres", "expirePayHistory",
            partyIdTo=row.get("partyIdTo"),
            partyIdFrom=row.get("partyIdFrom"),
            roleTypeIdFrom=row.get("roleTypeIdFrom"),
            roleTypeIdTo=row.get("roleTypeIdTo"),
            emplFromDate=row.get("emplFromDate"),
            fromDate=row.get("fromDate"),
        )
        closed += 1

    return {
        "intent": "payroll_close",
        "period_start": period_start,
        "period_end": period_end,
        "party_id": kwargs.get("party_id"),
        "rows_closed": closed,
        "rows_already_closed": skipped,
        "totals_by_party": totals,
        "total_amount": round(sum(totals.values()), 2),
        "currency_uom_id": DEFAULT_CURRENCY,
        "note": kwargs.get("note"),
        "is_closed": True,
        "approval_required": True,
        "service": "expirePayHistory",
        "service_substitution": (
            "H-4: payroll-period close -> expirePayHistory over a date window"
        ),
    }


class ArchiveHrRecordArgs(BaseModel):
    record_type: str = Field(
        ...,
        description=(
            "One of pay_history, empl_leave, person_training, employment "
            "(HR_ARCHIVE_SCOPE)"
        ),
    )
    party_id: str = Field(..., description="Employee party ID")
    from_date: str | None = Field(
        None, description="Optional record key (pay-history / leave from-date)"
    )
    thru_date: str | None = Field(
        None, description="Archive effective date (ISO); defaults to now"
    )
    note: str | None = Field(None, description="Archive note / evidence")


@tool("archive_hr_record", args_schema=ArchiveHrRecordArgs)
async def archive_hr_record(**kwargs) -> dict:
    """Archive HR records by setting thru_date (Clause 8.2, H-5).

    Nothing is deleted. Employment must go through ``terminate_employment`` so
    R-HR-005 / R-HR-IMM keep applying; this tool refuses employment archive.
    """
    record_type = str(kwargs["record_type"]).strip().lower()
    party_id = kwargs["party_id"]
    thru_date = kwargs.get("thru_date") or _now_iso()

    if record_type not in ARCHIVE_SCOPE:
        raise ToolException(
            f"Clause 8.2: unsupported record_type {record_type!r}; "
            f"expected one of {sorted(ARCHIVE_SCOPE)}"
        )
    await _require_party(party_id)

    archived = 0
    if record_type == "employment":
        raise ToolException(
            "Clause 8.2 / H-5: employment records are archived by termination, "
            "not by archive_hr_record. Use terminate_employment with a "
            "termination_type_id and termination_reason_id."
        )

    if record_type == "pay_history":
        conditions: dict[str, Any] = {"partyIdTo": party_id}
        if kwargs.get("from_date"):
            conditions["fromDate"] = kwargs["from_date"]
        rows = await _find_rows("PayHistory", conditions)
        for row in rows:
            if row.get("thruDate"):
                continue
            await _call(
                "humanres", "expirePayHistory",
                partyIdTo=row.get("partyIdTo"),
                partyIdFrom=row.get("partyIdFrom"),
                roleTypeIdFrom=row.get("roleTypeIdFrom"),
                roleTypeIdTo=row.get("roleTypeIdTo"),
                emplFromDate=row.get("emplFromDate"),
                fromDate=row.get("fromDate"),
            )
            archived += 1

    elif record_type == "empl_leave":
        conditions = {"partyId": party_id}
        if kwargs.get("from_date"):
            conditions["fromDate"] = kwargs["from_date"]
        rows = await _find_rows("EmplLeave", conditions)
        for row in rows:
            if row.get("thruDate"):
                continue
            await _call(
                "humanres", "updateEmplLeave",
                partyId=row.get("partyId"),
                leaveTypeId=row.get("leaveTypeId"),
                fromDate=row.get("fromDate"),
                thruDate=thru_date,
                emplLeaveReasonTypeId=row.get("emplLeaveReasonTypeId"),
                approverPartyId=row.get("approverPartyId"),
                leaveStatus=row.get("leaveStatus"),
                description=row.get("description"),
            )
            archived += 1

    elif record_type == "person_training":
        conditions = {"partyId": party_id}
        if kwargs.get("from_date"):
            conditions["fromDate"] = kwargs["from_date"]
        rows = await _find_rows("PersonTraining", conditions)
        for row in rows:
            if row.get("thruDate"):
                continue
            await _call(
                "humanres", "updateTrainingStatus",
                trainingRequestId=row.get("trainingRequestId"),
                approvalStatus=row.get("approvalStatus"),
                partyId=row.get("partyId"),
                approverId=row.get("approverId"),
                trainingClassTypeId=row.get("trainingClassTypeId"),
                workEffortId=row.get("workEffortId"),
                fromDate=row.get("fromDate"),
                thruDate=thru_date,
                reason=kwargs.get("note") or row.get("reason"),
            )
            archived += 1

    return {
        "intent": "hr_archive",
        "record_type": record_type,
        "party_id": party_id,
        "thru_date": thru_date,
        "archived_rows": archived,
        "note": kwargs.get("note"),
        "is_archived": True,
        "approval_required": True,
        "service": "record-own-service (thru_date)",
        "service_substitution": (
            "H-5: archive -> set thru_date via expirePayHistory / "
            "updateEmplLeave / updateTrainingStatus; nothing is deleted"
        ),
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
EMPLOYMENT_TOOLS = [
    create_employment,
    update_employment,
    create_empl_position,
    create_empl_position_fulfillment,
    create_pay_grade,
    create_salary_step,
    create_pay_history,
    get_employment,
    get_pay_history,
]

PERFORMANCE_TOOLS = [
    create_perf_review,
    create_perf_review_item,
    create_perf_rating_type,
    create_perf_review_item_type,
    create_person_training,
    apply_training,
    update_training_status,
    create_training_types,
    get_performance,
    get_training,
]

LEAVE_TOOLS = [
    create_empl_leave,
    update_empl_leave,
    update_empl_leave_status,
    approve_empl_leave,
    reject_empl_leave,
    create_empl_leave_type,
    create_empl_leave_reason_type,
    create_termination_reason,
    create_termination_type,
    terminate_employment,
    get_leave,
]

CLOSURE_TOOLS = [close_payroll_period, archive_hr_record]
