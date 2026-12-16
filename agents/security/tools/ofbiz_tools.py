# tools/ofbiz_tools.py - OFBiz Security domain tools.
"""LangChain tools for the OFBiz Security agent.

Substitutions versus ``docdev/security_domain.md`` (see
``skills/assets/security-domain.md``):

  - S-1  no ``/mcp/security`` mount exists. Logins, security groups,
         group-permission grants and user-login-to-group rows are written through
         ``/mcp/party``; reads go through ``/mcp/common`` (``performFind``).
  - S-2  ``createUserLoginHistory`` / ``createUserLoginSession`` do not exist.
         OFBiz writes the audit trail itself, so Clause 6.2 is read-only.
  - S-3  ``updateUserLogin`` / ``removeUserLogin`` do not exist. Deactivation is
         ``updateUserLoginSecurity(enabled='N', ...)``; the row is never deleted
         (R-SEC-004).
  - S-4  ``createSecurityGroupPermission`` -> ``addSecurityPermissionToSecurityGroup``.
  - S-5  ``removeSecurityGroupPermission`` -> ``expireSecurityPermissionToSecurityGroup``.
  - S-6  ``createUserLoginSecurityGroup`` -> ``addUserLoginToSecurityGroup``.
  - S-7  ``system.py`` decorates its tools with ``@shipment_mcp``, so the
         ``security_permission`` catalogue is served from ``/mcp/shipment``.
         ``SECURITY_PERMISSION_DOMAIN`` overrides the mount.
  - S-8  there is no archive/delete service and R-SEC-005 makes
         ``user_login_history`` append-only, so ``archive_audit_log`` returns a
         read-only snapshot manifest and never mutates a row.

Guard-rails R-SEC-001..006 are ``TODO-REVIEW``; R-SEC-IMM and R-SEC-000 are
``common``. Credentials (passwords, hints, session data) are never returned,
logged or written into the memory digest.
"""

from __future__ import annotations

import hashlib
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

# S-7: security_permission lives on the shipment mount because system.py is
# decorated with @shipment_mcp. Flip to ``system`` once the generator is fixed.
PERMISSION_DOMAIN = os.getenv("SECURITY_PERMISSION_DOMAIN", "shipment")

# R-SEC-004: enabled is a character(1) flag, not a boolean column.
ENABLED_FLAG = os.getenv("SEC_ENABLED_FLAG", "Y")
DISABLED_FLAG = os.getenv("SEC_DISABLED_FLAG", "N")

# Clause 7.2 default audit window when the caller names a login only.
AUDIT_WINDOW_DAYS = int(os.getenv("SEC_AUDIT_WINDOW_DAYS", "90"))

# Rows are capped so one audit read cannot stream an unbounded history.
MAX_AUDIT_ROWS = int(os.getenv("SEC_MAX_AUDIT_ROWS", "500"))

# Personal data that must never be echoed in a read reply or a log line.
_PII_KEYS = {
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

# Credential material that must never be echoed, logged or persisted.
_CREDENTIAL_KEYS = {
    "currentPassword", "currentPasswordVerify", "passwordHint", "passwordUsed",
    "sessionData", "password", "password_hash", "passwordHash",
    "current_password", "current_password_verify", "password_hint",
    "password_used", "session_data",
    "userLdapDn", "externalAuthId",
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
    """Invoke a single OFBiz service exposed by ``<base>/mcp/<domain>``.

    Never log ``args``: they may carry a password.
    """
    url = f"{MCP_BASE_URL}/mcp/{domain}"
    try:
        async with Client(url) as client:
            result = await client.call_tool(tool_name, _clean(args))
    except ToolException:
        raise
    except Exception as exc:  # transport / protocol failure - no args in the text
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
    """Read every row of an entity (used by the audit window scan)."""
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


def _flag(value: Any) -> str:
    """Normalise a Python/JSON boolean into the OFBiz character(1) flag."""
    return ENABLED_FLAG if _truthy(value) else DISABLED_FLAG


def _redact(row: dict[str, Any]) -> dict[str, Any]:
    """Drop PII and credential fields from a row before it is returned."""
    return {
        k: v for k, v in row.items()
        if k not in _PII_KEYS and k not in _CREDENTIAL_KEYS
    }


def assert_no_credentials(payload: Any) -> None:
    """Raise when a payload would echo credential material (R-SEC-CRED)."""
    def _walk(value: Any, path: str) -> str | None:
        if isinstance(value, dict):
            for key, item in value.items():
                here = f"{path}.{key}" if path else str(key)
                if str(key) in _CREDENTIAL_KEYS and item not in (None, "", []):
                    return here
                found = _walk(item, here)
                if found:
                    return found
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                found = _walk(item, f"{path}[{index}]")
                if found:
                    return found
        return None

    leak = _walk(payload, "")
    if leak:
        raise ToolException(
            f"R-SEC-CRED: refusing to return credential material at {leak}"
        )


def _validate_window(
    from_date: Any,
    thru_date: Any,
    rule: str = "R-SEC-WINDOW",
) -> None:
    """``from_date`` must be earlier than ``thru_date`` when both are set."""
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    if start is not None and end is not None and start >= end:
        raise ToolException(
            f"{rule}: from_date ({from_date}) must be earlier than "
            f"thru_date ({thru_date})"
        )


# --------------------------------------------------------------------------- #
# Preconditions / catalogue checks
# --------------------------------------------------------------------------- #
async def _require_user_login(user_login_id: str) -> dict[str, Any]:
    row = await _first("UserLogin", {"userLoginId": user_login_id})
    if not row:
        raise ToolException(f"unknown user_login {user_login_id!r}")
    return row


async def _require_group(group_id: str) -> dict[str, Any]:
    row = await _first("SecurityGroup", {"groupId": group_id})
    if not row:
        raise ToolException(f"unknown security_group {group_id!r}")
    return row


async def _require_party(party_id: str) -> dict[str, Any]:
    row = await _first("Party", {"partyId": party_id})
    if not row:
        raise ToolException(f"unknown party {party_id!r}")
    return row


async def _require_permission(permission_id: str) -> dict[str, Any]:
    """R-SEC-003: the grant must reference an existing security_permission."""
    row = await _first("SecurityPermission", {"permissionId": permission_id})
    if not row:
        raise ToolException(
            f"R-SEC-003: unknown security_permission {permission_id!r} - create it "
            "first with create_security_permission"
        )
    return row


def _active(rows: list[dict[str, Any]], now: str | None = None) -> list[dict[str, Any]]:
    now = now or _now_iso()
    active = []
    for row in rows:
        thru = str(row.get("thruDate") or "").strip()
        if not thru or thru > now:
            active.append(row)
    return active


async def _active_groups(user_login_id: str) -> list[dict[str, Any]]:
    rows = await _find_rows(
        "UserLoginSecurityGroup", {"userLoginId": user_login_id}
    )
    return _active(rows)


async def _has_active_group(user_login_id: str) -> bool:
    return bool(await _active_groups(user_login_id))


async def _group_ids_from(value: Any) -> list[str]:
    """Accept a list or a comma-separated string of group IDs."""
    if value in (None, "", []):
        return []
    if isinstance(value, (list, tuple, set)):
        items = [str(v).strip() for v in value]
    else:
        items = [part.strip() for part in str(value).split(",")]
    return [item for item in items if item]


# --------------------------------------------------------------------------- #
# Identity tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateUserLoginArgs(BaseModel):
    user_login_id: str = Field(..., description="New userLoginId (R-SEC-001 unique)")
    party_id: str | None = Field(None, description="Person / party behind the login")
    password: str | None = Field(
        None, description="Initial password (never echoed or stored in memory)"
    )
    password_hint: str | None = Field(None, description="Password hint")
    group_ids: list[str] | None = Field(
        None, description="Security groups to grant before enabling (R-SEC-002)"
    )
    enabled: bool | None = Field(
        None, description="Enable now; requires at least one security group"
    )
    require_password_change: bool | None = Field(
        None, description="Force a password change at next login"
    )


@tool("create_user_login", args_schema=CreateUserLoginArgs)
async def create_user_login(**kwargs) -> dict:
    """Create a user login (Clause 5.1). R-SEC-001 / R-SEC-002 / R-SEC-000."""
    user_login_id = str(kwargs["user_login_id"]).strip()
    if not user_login_id:
        raise ToolException("user_login_id is required")

    # R-SEC-001 - user_login_id is the primary key.
    if await _first("UserLogin", {"userLoginId": user_login_id}):
        raise ToolException(
            f"R-SEC-001: user_login_id {user_login_id!r} already exists"
        )

    party_id = kwargs.get("party_id")
    if party_id:
        await _require_party(party_id)

    group_ids = await _group_ids_from(kwargs.get("group_ids"))
    for group_id in group_ids:
        await _require_group(group_id)

    want_enabled = _truthy(kwargs.get("enabled"))
    # R-SEC-002 - start disabled unless a group is granted in this call.
    if want_enabled and not group_ids:
        raise ToolException(
            "R-SEC-002: a user_login cannot be enabled without at least one "
            "security group - pass group_ids or create it disabled"
        )

    # S-3: createUserLogin still exists; it takes the password fields.
    await _call(
        "party",
        "createUserLogin",
        userLoginId=user_login_id,
        partyId=party_id,
        currentPassword=kwargs.get("password"),
        currentPasswordVerify=kwargs.get("password"),
        passwordHint=kwargs.get("password_hint"),
        enabled=DISABLED_FLAG,
        requirePasswordChange=_flag(kwargs.get("require_password_change"))
        if kwargs.get("require_password_change") is not None
        else None,
    )

    for group_id in group_ids:
        await _call(
            "party",
            "addUserLoginToSecurityGroup",
            userLoginId=user_login_id,
            groupId=group_id,
            fromDate=_now_iso(),
        )

    if want_enabled:
        await _call(
            "party",
            "updateUserLoginSecurity",
            userLoginId=user_login_id,
            enabled=ENABLED_FLAG,
        )

    reply = {
        "intent": "user_login",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "party_id": party_id,
        "enabled": ENABLED_FLAG if want_enabled else DISABLED_FLAG,
        "user_login_unique": True,
        "has_security_group": bool(group_ids),
        "group_ids": group_ids,
        "approval_required": True,
        "next_step": (
            "Assign a security group with assign_user_security_group before "
            "enabling this login (R-SEC-002)."
            if not group_ids
            else "Login created and enabled."
        ),
    }
    assert_no_credentials(reply)
    return reply


class UpdateUserLoginArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId to update")
    enabled: bool | None = Field(None, description="Enable or disable the login")
    require_password_change: bool | None = Field(None, description="Force a password change")
    is_reversal: bool | None = Field(
        None, description="Explicit reversal flag (R-SEC-IMM) for re-enabling"
    )
    disabled_by: str | None = Field(None, description="Who disabled the login")


@tool("update_user_login", args_schema=UpdateUserLoginArgs)
async def update_user_login(**kwargs) -> dict:
    """Update a login's security settings (Clause 5.1).

    S-3: there is no ``updateUserLogin`` service and no password-change service.
    Only the ``user_login`` security columns are writable here.
    """
    user_login_id = str(kwargs["user_login_id"]).strip()
    row = await _require_user_login(user_login_id)
    currently_enabled = _truthy(row.get("enabled"))
    want_enabled = kwargs.get("enabled")

    if want_enabled is not None:
        if _truthy(want_enabled):
            # R-SEC-IMM: a disabled login is read-only except via reversal.
            if not currently_enabled and not kwargs.get("is_reversal"):
                raise ToolException(
                    "R-SEC-IMM: this login is disabled; re-enabling requires an "
                    "explicit is_reversal=true after an approved reversal"
                )
            # R-SEC-002: never enable without a group.
            if not await _has_active_group(user_login_id):
                raise ToolException(
                    "R-SEC-002: the login has no security group; assign one with "
                    "assign_user_security_group before enabling it"
                )

    await _call(
        "party",
        "updateUserLoginSecurity",
        userLoginId=user_login_id,
        enabled=_flag(want_enabled) if want_enabled is not None else None,
        requirePasswordChange=_flag(kwargs.get("require_password_change"))
        if kwargs.get("require_password_change") is not None
        else None,
        disabledBy=kwargs.get("disabled_by"),
        disabledDateTime=_now_iso()
        if want_enabled is not None and not _truthy(want_enabled)
        else None,
    )

    reply = {
        "intent": "user_login_security",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "enabled": _flag(want_enabled) if want_enabled is not None else row.get("enabled"),
        "user_login_unique": True,
        "has_security_group": await _has_active_group(user_login_id),
        "approval_required": True,
    }
    assert_no_credentials(reply)
    return reply


class CreateSecurityGroupArgs(BaseModel):
    group_id: str = Field(..., description="New security group ID")
    group_name: str | None = Field(None, description="Human-readable group name")
    description: str | None = Field(None, description="Group description")


@tool("create_security_group", args_schema=CreateSecurityGroupArgs)
async def create_security_group(**kwargs) -> dict:
    """Create a security group (Clause 5.2, approval required)."""
    group_id = str(kwargs["group_id"]).strip()
    if await _first("SecurityGroup", {"groupId": group_id}):
        raise ToolException(f"security_group {group_id!r} already exists")
    await _call(
        "party",
        "createSecurityGroup",
        groupId=group_id,
        groupName=kwargs.get("group_name"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "security_group",
        "status": "SUCCESS",
        "group_id": group_id,
        "group_name": kwargs.get("group_name"),
        "approval_required": True,
    }


class UpdateSecurityGroupArgs(BaseModel):
    group_id: str = Field(..., description="Security group ID")
    group_name: str | None = Field(None, description="New group name")
    description: str | None = Field(None, description="New description")


@tool("update_security_group", args_schema=UpdateSecurityGroupArgs)
async def update_security_group(**kwargs) -> dict:
    """Rename or re-describe a security group (Clause 5.2)."""
    group_id = str(kwargs["group_id"]).strip()
    await _require_group(group_id)
    await _call(
        "party",
        "updateSecurityGroup",
        groupId=group_id,
        groupName=kwargs.get("group_name"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "security_group",
        "status": "SUCCESS",
        "group_id": group_id,
        "group_name": kwargs.get("group_name"),
        "approval_required": True,
    }


class CreateSecurityPermissionArgs(BaseModel):
    permission_id: str = Field(..., description="New security permission ID")
    description: str | None = Field(None, description="Permission description")


@tool("create_security_permission", args_schema=CreateSecurityPermissionArgs)
async def create_security_permission(**kwargs) -> dict:
    """Create a catalogue-level security permission (Clause 5.2).

    S-7: served from ``SECURITY_PERMISSION_DOMAIN`` (default ``shipment``).
    """
    permission_id = str(kwargs["permission_id"]).strip()
    if await _first("SecurityPermission", {"permissionId": permission_id}):
        raise ToolException(f"security_permission {permission_id!r} already exists")
    await _call(
        PERMISSION_DOMAIN,
        "createSecurityPermission",
        permissionId=permission_id,
        description=kwargs.get("description"),
    )
    return {
        "intent": "security_permission",
        "status": "SUCCESS",
        "permission_id": permission_id,
        "permission_exists": True,
        "approval_required": True,
    }


class CreateSecurityGroupPermissionArgs(BaseModel):
    group_id: str = Field(..., description="Security group ID")
    permission_id: str = Field(..., description="Existing security permission ID")
    from_date: str | None = Field(None, description="Grant start date (ISO)")
    thru_date: str | None = Field(None, description="Grant end date (ISO)")


@tool("create_security_group_permission", args_schema=CreateSecurityGroupPermissionArgs)
async def create_security_group_permission(**kwargs) -> dict:
    """Grant a permission to a security group (Clause 5.2).

    S-4: ``addSecurityPermissionToSecurityGroup``. R-SEC-003 validates the
    catalogue first, R-SEC-000 requires approval.
    """
    group_id = str(kwargs["group_id"]).strip()
    permission_id = str(kwargs["permission_id"]).strip()
    from_date = kwargs.get("from_date")
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date)

    await _require_group(group_id)
    await _require_permission(permission_id)

    await _call(
        "party",
        "addSecurityPermissionToSecurityGroup",
        groupId=group_id,
        permissionId=permission_id,
        fromDate=from_date or _now_iso(),
        thruDate=thru_date,
    )
    return {
        "intent": "security_group_permission",
        "status": "SUCCESS",
        "group_id": group_id,
        "permission_id": permission_id,
        "permission_exists": True,
        "approval_required": True,
    }


class GetUserLoginArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId")


@tool("get_user_login", args_schema=GetUserLoginArgs)
async def get_user_login(**kwargs) -> dict:
    """Read one login and its active groups, with credentials redacted."""
    user_login_id = str(kwargs["user_login_id"]).strip()
    row = await _require_user_login(user_login_id)
    groups = await _active_groups(user_login_id)

    reply = {
        "intent": "user_login",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "party_id": row.get("partyId"),
        "enabled": row.get("enabled"),
        "disabled_date_time": row.get("disabledDateTime"),
        "require_password_change": row.get("requirePasswordChange"),
        "has_security_group": bool(groups),
        "group_ids": [g.get("groupId") for g in groups],
        "user_login_unique": True,
        "approval_required": False,
    }
    assert_no_credentials(reply)
    return reply


class GetSecurityGroupArgs(BaseModel):
    group_id: str = Field(..., description="Security group ID")


@tool("get_security_group", args_schema=GetSecurityGroupArgs)
async def get_security_group(**kwargs) -> dict:
    """Read one security group with its active permissions."""
    group_id = str(kwargs["group_id"]).strip()
    row = await _require_group(group_id)
    grants = _active(
        await _find_rows("SecurityGroupPermission", {"groupId": group_id})
    )
    return {
        "intent": "security_group",
        "status": "SUCCESS",
        "group_id": group_id,
        "group_name": row.get("groupName"),
        "description": row.get("description"),
        "permission_ids": [g.get("permissionId") for g in grants],
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Access tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class AssignUserSecurityGroupArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId")
    group_id: str = Field(..., description="Security group ID")
    from_date: str | None = Field(None, description="Assignment start date (ISO)")
    thru_date: str | None = Field(None, description="Assignment end date (ISO)")


@tool("assign_user_security_group", args_schema=AssignUserSecurityGroupArgs)
async def assign_user_security_group(**kwargs) -> dict:
    """Add a user login to a security group (Clause 6.1).

    S-6: ``addUserLoginToSecurityGroup``. R-SEC-000 requires approval.
    """
    user_login_id = str(kwargs["user_login_id"]).strip()
    group_id = str(kwargs["group_id"]).strip()
    from_date = kwargs.get("from_date")
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date)

    await _require_user_login(user_login_id)
    await _require_group(group_id)

    already = [
        g for g in await _active_groups(user_login_id)
        if str(g.get("groupId")) == group_id
    ]
    if not already:
        await _call(
            "party",
            "addUserLoginToSecurityGroup",
            userLoginId=user_login_id,
            groupId=group_id,
            fromDate=from_date or _now_iso(),
            thruDate=thru_date,
        )

    return {
        "intent": "user_login_security_group",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "group_id": group_id,
        "already_assigned": bool(already),
        "approval_required": True,
    }


class UpdateUserSecurityGroupArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId")
    group_id: str = Field(..., description="Security group ID")
    from_date: str = Field(..., description="Existing assignment start date (ISO)")
    thru_date: str | None = Field(None, description="New assignment end date (ISO)")


@tool("update_user_security_group", args_schema=UpdateUserSecurityGroupArgs)
async def update_user_security_group(**kwargs) -> dict:
    """Change the dates on an existing user-to-group assignment (Clause 6.1)."""
    user_login_id = str(kwargs["user_login_id"]).strip()
    group_id = str(kwargs["group_id"]).strip()
    from_date = kwargs["from_date"]
    thru_date = kwargs.get("thru_date")
    _validate_window(from_date, thru_date)

    await _require_user_login(user_login_id)
    await _require_group(group_id)
    await _call(
        "party",
        "updateUserLoginToSecurityGroup",
        userLoginId=user_login_id,
        groupId=group_id,
        fromDate=from_date,
        thruDate=thru_date,
    )
    return {
        "intent": "user_login_security_group",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "group_id": group_id,
        "from_date": from_date,
        "thru_date": thru_date,
        "approval_required": True,
    }


class RemoveUserSecurityGroupArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId")
    group_id: str = Field(..., description="Security group ID")
    from_date: str | None = Field(None, description="Assignment start date (ISO)")
    thru_date: str | None = Field(None, description="Revocation date (ISO)")


@tool("remove_user_security_group", args_schema=RemoveUserSecurityGroupArgs)
async def remove_user_security_group(**kwargs) -> dict:
    """Revoke a user's security group (Clause 6.1).

    S-5/S-6: ``expireUserLoginSecurityGroup`` closes the assignment row; nothing
    is deleted. Refuses to remove the last active group of an enabled login
    (R-SEC-002).
    """
    user_login_id = str(kwargs["user_login_id"]).strip()
    group_id = str(kwargs["group_id"]).strip()

    login = await _require_user_login(user_login_id)
    await _require_group(group_id)

    active = await _active_groups(user_login_id)
    matching = [g for g in active if str(g.get("groupId")) == group_id]
    if not matching:
        raise ToolException(
            f"{user_login_id!r} is not actively assigned to {group_id!r}"
        )
    if len(active) <= 1 and _truthy(login.get("enabled")):
        raise ToolException(
            "R-SEC-002: removing the last security group would leave an enabled "
            "login without a group - assign another group first"
        )

    from_date = kwargs.get("from_date") or matching[0].get("fromDate") or _now_iso()
    await _call(
        "party",
        "expireUserLoginSecurityGroup",
        userLoginId=user_login_id,
        groupId=group_id,
        fromDate=from_date,
    )
    return {
        "intent": "user_login_security_group",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "group_id": group_id,
        "thru_date": kwargs.get("thru_date") or _today_iso(),
        "active_groups_remaining": len(active) - 1,
        "approval_required": True,
    }


class ListUserSecurityGroupsArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId")


@tool("list_user_security_groups", args_schema=ListUserSecurityGroupsArgs)
async def list_user_security_groups(**kwargs) -> dict:
    """List the active security groups of a login (Clause 6.1)."""
    user_login_id = str(kwargs["user_login_id"]).strip()
    await _require_user_login(user_login_id)
    groups = await _active_groups(user_login_id)
    return {
        "intent": "user_login_security_group",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "group_ids": [g.get("groupId") for g in groups],
        "from_dates": [g.get("fromDate") for g in groups],
        "has_security_group": bool(groups),
        "approval_required": False,
    }


class AuditUserLoginHistoryArgs(BaseModel):
    from_date: str = Field(..., description="Window start (ISO date)")
    thru_date: str = Field(..., description="Window end (ISO date)")
    user_login_id: str | None = Field(None, description="Restrict to one login")
    successful_only: bool | None = Field(None, description="Only successful logins")
    limit: int | None = Field(None, description=f"Max rows (default {MAX_AUDIT_ROWS})")


@tool("audit_user_login_history", args_schema=AuditUserLoginHistoryArgs)
async def audit_user_login_history(**kwargs) -> dict:
    """Read the append-only login audit trail (Clause 6.2).

    S-2: ``user_login_history`` is written by OFBiz itself; this tool is
    read-only. R-SEC-005 forbids any update or delete.
    """
    from_date = kwargs["from_date"]
    thru_date = kwargs["thru_date"]
    _validate_window(from_date, thru_date, "R-SEC-AUDIT")

    rows = await _find_rows(
        "UserLoginHistory",
        {
            "userLoginId": kwargs.get("user_login_id"),
            "successfulLogin": _flag(kwargs.get("successful_only"))
            if kwargs.get("successful_only") is not None
            else None,
        },
    )

    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    in_window = []
    for row in rows:
        when = _to_dt(row.get("fromDate"))
        if when is None:
            continue
        if start is not None and when < start:
            continue
        if end is not None and when > end:
            continue
        in_window.append(row)
    in_window.sort(key=lambda r: str(r.get("fromDate") or ""), reverse=True)

    limit = int(kwargs.get("limit") or MAX_AUDIT_ROWS)
    kept = in_window[:limit]
    return {
        "intent": "audit_read",
        "status": "SUCCESS",
        "from_date": from_date,
        "thru_date": thru_date,
        "user_login_id": kwargs.get("user_login_id"),
        "row_count": len(in_window),
        "returned_rows": len(kept),
        "truncated": len(in_window) > len(kept),
        "events": [
            {
                **_redact(row),
                "userLoginId": row.get("userLoginId"),
                "fromDate": row.get("fromDate"),
                "successfulLogin": row.get("successfulLogin"),
            }
            for row in kept
        ],
        "history_mutated": False,
        "history_deleted": False,
        "approval_required": False,
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 7.1 / 7.2) - orchestrator-owned
# --------------------------------------------------------------------------- #
class DeactivateLoginArgs(BaseModel):
    user_login_id: str = Field(..., description="userLoginId to deactivate")
    reason: str | None = Field(None, description="Free-text reason for the audit note")
    disabled_by: str | None = Field(None, description="Operator / party disabling the login")


@tool("deactivate_login", args_schema=DeactivateLoginArgs)
async def deactivate_login(**kwargs) -> dict:
    """Deactivate a login (Clause 7.1).

    S-3: ``updateUserLoginSecurity(enabled='N', ...)``. R-SEC-004 forbids
    deleting the row; a disabled login is read-only (R-SEC-IMM).
    """
    user_login_id = str(kwargs["user_login_id"]).strip()
    row = await _require_user_login(user_login_id)
    already = not _truthy(row.get("enabled"))

    if not already:
        await _call(
            "party",
            "updateUserLoginSecurity",
            userLoginId=user_login_id,
            enabled=DISABLED_FLAG,
            disabledDateTime=_now_iso(),
            disabledBy=kwargs.get("disabled_by") or "security-agent",
        )

    return {
        "intent": "deactivate_login",
        "status": "SUCCESS",
        "user_login_id": user_login_id,
        "enabled": DISABLED_FLAG,
        "is_disabled": True,
        "already_disabled": already,
        "row_deleted": False,
        "reason": kwargs.get("reason"),
        "approval_required": True,
    }


class ArchiveAuditLogArgs(BaseModel):
    from_date: str = Field(..., description="Window start (ISO date)")
    thru_date: str = Field(..., description="Window end (ISO date)")
    user_login_id: str | None = Field(None, description="Restrict to one login")


def _audit_id(from_date: str, thru_date: str, row_count: int) -> str:
    seed = f"{from_date}|{thru_date}|{row_count}".encode("utf-8")
    return "AUDIT-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + (
        hashlib.sha256(seed).hexdigest()[:8]
    )


@tool("archive_audit_log", args_schema=ArchiveAuditLogArgs)
async def archive_audit_log(**kwargs) -> dict:
    """Produce a read-only audit snapshot manifest (Clause 7.2).

    S-8: there is no archive service and R-SEC-005 makes ``user_login_history``
    append-only, so this tool only reads. It never deletes or rewrites a row.
    """
    from_date = kwargs["from_date"]
    thru_date = kwargs["thru_date"]
    _validate_window(from_date, thru_date, "R-SEC-AUDIT")

    rows = await _find_rows(
        "UserLoginHistory", {"userLoginId": kwargs.get("user_login_id")}
    )
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    in_window = []
    for row in rows:
        when = _to_dt(row.get("fromDate"))
        if when is None:
            continue
        if start is not None and when < start:
            continue
        if end is not None and when > end:
            continue
        in_window.append(row)

    logins = sorted({str(r.get("userLoginId")) for r in in_window if r.get("userLoginId")})
    successes = sum(1 for r in in_window if _truthy(r.get("successfulLogin")))
    return {
        "intent": "audit_archive",
        "status": "SUCCESS",
        "from_date": from_date,
        "thru_date": thru_date,
        "audit_id": _audit_id(from_date, thru_date, len(in_window)),
        "row_count": len(in_window),
        "distinct_user_logins": logins,
        "successful_logins": successes,
        "failed_logins": len(in_window) - successes,
        "is_archived": True,
        "read_only": True,
        "deleted_rows": 0,
        "history_mutated": False,
        "approval_required": True,
        "next_step": (
            "The audit log is append-only (R-SEC-005); this snapshot is a manifest "
            "only and nothing was deleted."
        ),
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
IDENTITY_TOOLS = [
    create_user_login,
    update_user_login,
    create_security_group,
    update_security_group,
    create_security_permission,
    create_security_group_permission,
    get_user_login,
    get_security_group,
]

ACCESS_TOOLS = [
    assign_user_security_group,
    update_user_security_group,
    remove_user_security_group,
    list_user_security_groups,
    audit_user_login_history,
]

CLOSURE_TOOLS = [deactivate_login, archive_audit_log]
