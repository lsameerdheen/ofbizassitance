# tools/ofbiz_tools.py
"""High-level party tools for the OFBiz domain subagents.

Every tool:
  - accepts a Pydantic-validated signature (LLM-friendly)
  - returns a JSON-serialisable dict
  - raises ``ToolException`` on a hard failure or an R-PARTY guard-rail breach
  - talks to the OFBiz MCP server over Streamable HTTP, one mount per domain

The MCP server exposes one FastMCP app per OFBiz domain at
``<MCP_BASE_URL>/mcp/<domain>`` (see ``ofbiz-mcp/src/apiserver/server.py``).
Parties, roles, classifications, contacts and relationships live on
``/mcp/party``; supplier products and vendors live on ``/mcp/catalog``;
cross-domain reads go through ``/mcp/common`` ``performFind``.

The domain document (``docdev/party_domain.md``) is a table catalogue only, so
the R-PARTY structural invariants are derived from OFBiz entity semantics and
are all ``TODO-REVIEW`` (see ``skills/_shared/02-guard-rails.md``).

Service substitutions (documented in ``skills/assets/party-domain.md``):

  - There is no generic ``createParty`` / ``updateParty`` service. The tool
    dispatches to ``createPerson`` / ``createPartyGroup`` (and ``updatePerson``
    / ``updatePartyGroup``) based on the party type (R-PARTY-001).
  - ``addPartyRole`` is not exposed; ``createPartyRole(partyId, roleTypeId)`` is
    the real service and is used directly.
  - ``createPartyStatus`` is not exposed; ``setPartyStatus(partyId, statusDate,
    statusId)`` writes the status and its history row.
  - ``createSupplierPrefOrder`` is not exposed; supplier preference and rating
    are recorded on the ``SupplierProduct`` row
    (``supplierPrefOrderId`` / ``supplierRatingTypeId``) in the catalog module.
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
# Party statuses - TODO-REVIEW (no status catalogue in the domain doc)
# --------------------------------------------------------------------------- #
PARTY_STATUSES = (
    "PARTY_ENABLED",
    "PARTY_DISABLED",
    "PARTY_ARCHIVED",
)

PARTY_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "PARTY_TERMINAL_STATUSES",
        "PARTY_DISABLED,PARTY_ARCHIVED",
    ).split(",")
    if s.strip()
}

ARCHIVED_ATTR = "ARCHIVED"
DISABLED_ATTR = "DISABLED"

PERSON_PARTY_TYPES = {"PERSON", "CONTACT", "EMPLOYEE"}
GROUP_PARTY_TYPES = {
    "PARTY_GROUP",
    "LEGAL_ORGANIZATION",
    "ORGANIZATION",
    "COMPANY",
    "DIVISION",
    "DEPARTMENT",
    "FAMILY",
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


async def _first(entity: str, conditions: dict[str, Any]) -> dict[str, Any]:
    rows = await _find_rows(entity, conditions)
    return rows[0] if rows else {}


def _num(value: Any, default: float = 0.0) -> float:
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


# --------------------------------------------------------------------------- #
# Derived helpers (no formula is stated by the party document)
# --------------------------------------------------------------------------- #
def is_person_party_type(party_type_id: Any) -> bool:
    """True when a party type is a person-style party (R-PARTY-001)."""
    return str(party_type_id or "").strip().upper() in PERSON_PARTY_TYPES


def is_group_party_type(party_type_id: Any) -> bool:
    """True when a party type is an organisation / group (R-PARTY-001)."""
    return str(party_type_id or "").strip().upper() in GROUP_PARTY_TYPES


def resolve_party_type(
    party_type_id: Any = None,
    *,
    first_name: Any = None,
    last_name: Any = None,
    group_name: Any = None,
) -> str:
    """Return the party type to create, or raise on an ambiguous request.

    Person-style types normalise to ``PERSON``; a recognised group sub-type
    (``COMPANY``, ``DIVISION``, ...) is preserved so the created
    ``party_group`` keeps it. R-PARTY-001: a party must be exactly one of
    person or group.
    """
    if party_type_id:
        candidate = str(party_type_id).strip().upper()
        if is_person_party_type(candidate):
            return "PERSON"
        if is_group_party_type(candidate):
            return candidate
        raise ToolException(
            f"R-PARTY-001: unknown party type {party_type_id!r}; "
            "expected PERSON or PARTY_GROUP"
        )
    has_person_fields = bool(first_name or last_name)
    has_group_field = bool(group_name)
    if has_person_fields and has_group_field:
        raise ToolException(
            "R-PARTY-001: a party must be exactly one of person or group; "
            "both name and group name were supplied"
        )
    if has_person_fields:
        return "PERSON"
    if has_group_field:
        return "PARTY_GROUP"
    raise ToolException(
        "R-PARTY-001: supply either a person name or a group name"
    )


def would_create_cycle(edges: list[tuple[str, str]], src: str, dst: str) -> bool:
    """True when adding ``src -> dst`` closes a directed cycle (R-PARTY-003)."""
    if str(src) == str(dst):
        return True
    adjacency: dict[str, list[str]] = {}
    for a, b in edges:
        adjacency.setdefault(str(a), []).append(str(b))
    # Adding src->dst closes a cycle iff dst already reaches src.
    stack = [str(dst)]
    seen: set[str] = set()
    while stack:
        node = stack.pop()
        if node == str(src):
            return True
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adjacency.get(node, []))
    return False


# --------------------------------------------------------------------------- #
# Party helpers
# --------------------------------------------------------------------------- #
async def _require_party(party_id: str) -> dict[str, Any]:
    party = await _first("Party", {"partyId": party_id})
    if not party:
        raise ToolException(f"party {party_id} was not found")
    return party


async def _party_statuses(party_id: str) -> list[dict[str, Any]]:
    rows = await _find_rows("PartyStatus", {"partyId": party_id})
    rows.sort(key=lambda r: str(r.get("statusDate") or ""))
    return rows


async def _party_attributes(party_id: str) -> dict[str, str]:
    rows = await _find_rows("PartyAttribute", {"partyId": party_id})
    return {str(r.get("attrName")): str(r.get("attrValue")) for r in rows}


async def _current_party_status(party_id: str) -> str:
    statuses = await _party_statuses(party_id)
    if statuses:
        return str(statuses[-1].get("statusId") or "").upper()
    party = await _first("Party", {"partyId": party_id})
    return str(party.get("statusId") or "").upper()


def _party_is_archived(attributes: dict[str, str], status: str) -> bool:
    return _truthy(attributes.get(ARCHIVED_ATTR)) or status == "PARTY_ARCHIVED"


async def _require_mutable_party(party_id: str) -> dict[str, Any]:
    """R-PARTY-IMM: a disabled / archived party is read-only except closure."""
    party = await _require_party(party_id)
    attributes = await _party_attributes(party_id)
    status = await _current_party_status(party_id)
    if _party_is_archived(attributes, status):
        raise ToolException(
            f"R-PARTY-IMM: party {party_id} is archived and read-only"
        )
    if status in PARTY_TERMINAL_STATUSES:
        raise ToolException(
            f"R-PARTY-IMM: party {party_id} is in terminal status {status} "
            "and is read-only except reversal or archive"
        )
    return party


async def _party_roles(party_id: str) -> list[dict[str, Any]]:
    return await _find_rows("PartyRole", {"partyId": party_id})


async def _party_has_role(party_id: str, role_type_id: str) -> bool:
    rows = await _find_rows(
        "PartyRole", {"partyId": party_id, "roleTypeId": role_type_id}
    )
    return bool(rows)


async def _ensure_party_role(party_id: str, role_type_id: str) -> dict[str, Any]:
    """Create a role when missing (idempotent - R-PARTY-002)."""
    if await _party_has_role(party_id, role_type_id):
        return {"role_type_id": role_type_id, "created": False}
    result = await _call(
        "party", "createPartyRole", partyId=party_id, roleTypeId=role_type_id
    )
    return {"role_type_id": role_type_id, "created": True, "raw": result}


async def _relationship_edges() -> list[tuple[str, str]]:
    rows = await _find_rows("PartyRelationship", {})
    return [
        (str(r.get("partyIdFrom")), str(r.get("partyIdTo")))
        for r in rows
        if r.get("partyIdFrom") and r.get("partyIdTo")
    ]


async def _require_identification_type(party_identification_type_id: str) -> None:
    """R-PARTY-005: the identification type must exist in the catalogue."""
    row = await _first(
        "PartyIdentificationType",
        {"partyIdentificationTypeId": party_identification_type_id},
    )
    if not row:
        raise ToolException(
            f"R-PARTY-005: unknown party_identification_type "
            f"{party_identification_type_id!r}"
        )


async def _find_party_id(
    party_type: str,
    *,
    first_name: str | None,
    last_name: str | None,
    group_name: str | None,
) -> str | None:
    """Locate the party the create service just wrote when it does not echo it."""
    if party_type == "PERSON":
        result = await _call(
            "party", "performFindParty",
            firstName=first_name, lastName=last_name,
        )
    else:
        result = await _call(
            "party", "performFindParty", groupName=group_name,
        )
    rows = _rows(result)
    if rows:
        return str(rows[0].get("partyId") or "") or None
    return None


# --------------------------------------------------------------------------- #
# Party tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreatePartyArgs(BaseModel):
    party_type_id: str | None = Field(
        None, description="PERSON or PARTY_GROUP; inferred from the supplied name"
    )
    first_name: str | None = Field(None, description="Person first name")
    last_name: str | None = Field(None, description="Person last name")
    group_name: str | None = Field(None, description="Organisation / group name")
    party_id: str | None = Field(
        None, description="Optional explicit party ID; OFBiz generates one if omitted"
    )
    status_id: str = Field("PARTY_ENABLED", description="Initial PARTY_* status")
    preferred_currency_uom_id: str | None = Field(None, description="Preferred currency")
    description: str | None = Field(None, description="Party description")
    external_id: str | None = Field(None, description="External identifier")


@tool("create_party", args_schema=CreatePartyArgs)
async def create_party(**kwargs) -> dict:
    """Create a person or an organisation / group (approval required).

    Service substitution: there is no generic ``createParty`` service; the
    call dispatches to ``createPerson`` or ``createPartyGroup`` (R-PARTY-001).
    """
    party_type = resolve_party_type(
        kwargs.get("party_type_id"),
        first_name=kwargs.get("first_name"),
        last_name=kwargs.get("last_name"),
        group_name=kwargs.get("group_name"),
    )
    status_id = str(kwargs.get("status_id") or "PARTY_ENABLED").upper()
    if status_id not in PARTY_STATUSES:
        raise ToolException(f"R-PARTY-001: unknown party status {status_id!r}")

    if party_type == "PERSON":
        if not (kwargs.get("first_name") or kwargs.get("last_name")):
            raise ToolException("R-PARTY-001: a person party needs a name")
        result = await _call(
            "party", "createPerson",
            partyId=kwargs.get("party_id"),
            firstName=kwargs.get("first_name"),
            lastName=kwargs.get("last_name"),
            statusId=status_id,
            preferredCurrencyUomId=kwargs.get("preferred_currency_uom_id"),
            description=kwargs.get("description"),
            externalId=kwargs.get("external_id"),
        )
        display_name = " ".join(
            p for p in (kwargs.get("first_name"), kwargs.get("last_name")) if p
        )
        service = "createPerson"
    else:
        if not kwargs.get("group_name"):
            raise ToolException("R-PARTY-001: a group party needs a group name")
        result = await _call(
            "party", "createPartyGroup",
            partyId=kwargs.get("party_id"),
            groupName=kwargs.get("group_name"),
            partyTypeId=party_type,
            statusId=status_id,
            preferredCurrencyUomId=kwargs.get("preferred_currency_uom_id"),
            description=kwargs.get("description"),
            externalId=kwargs.get("external_id"),
        )
        display_name = str(kwargs.get("group_name") or "")
        service = "createPartyGroup"

    party_id = kwargs.get("party_id") or _id_of(result, "partyId")
    if not party_id:
        party_id = await _find_party_id(
            party_type,
            first_name=kwargs.get("first_name"),
            last_name=kwargs.get("last_name"),
            group_name=kwargs.get("group_name"),
        )
    if not party_id:
        raise ToolException(
            "the party was created but its partyId could not be resolved; "
            "look it up before continuing"
        )

    return {
        "intent": "party",
        "party_id": party_id,
        "party_type_id": party_type,
        "display_name": display_name,
        "first_name": kwargs.get("first_name"),
        "last_name": kwargs.get("last_name"),
        "group_name": kwargs.get("group_name"),
        "status_id": status_id,
        "is_deactivated": False,
        "is_archived": False,
        "service": service,
        "raw": result,
    }


class CreatePartyRoleArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    role_type_id: str = Field(
        ..., description="OFBiz RoleType, e.g. SUPPLIER, CUSTOMER, BILL_FROM_VENDOR"
    )


@tool("create_party_role", args_schema=CreatePartyRoleArgs)
async def create_party_role(party_id: str, role_type_id: str) -> dict:
    """Add a role to a party (R-PARTY-002). Approval required."""
    await _require_mutable_party(party_id)
    result = await _call(
        "party", "createPartyRole", partyId=party_id, roleTypeId=role_type_id
    )
    return {
        "intent": "party_role",
        "party_id": party_id,
        "role_type_id": role_type_id,
        "raw": result,
    }


class CreatePartyClassificationArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    party_classification_group_id: str = Field(
        ..., description="PartyClassificationGroup ID"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("create_party_classification", args_schema=CreatePartyClassificationArgs)
async def create_party_classification(**kwargs) -> dict:
    """Assign a party classification (Clause 5.2)."""
    party_id = kwargs["party_id"]
    await _require_mutable_party(party_id)
    result = await _call(
        "party", "createPartyClassification",
        partyId=party_id,
        partyClassificationGroupId=kwargs.get("party_classification_group_id"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "party_classification",
        "party_id": party_id,
        "party_classification_group_id": kwargs.get("party_classification_group_id"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "raw": result,
    }


class CreatePartyIdentificationArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    party_identification_type_id: str = Field(
        ..., description="PartyIdentificationType ID (R-PARTY-005)"
    )
    id_value: str = Field(..., description="Identification value")


@tool("create_party_identification", args_schema=CreatePartyIdentificationArgs)
async def create_party_identification(**kwargs) -> dict:
    """Record a party identification (R-PARTY-005)."""
    party_id = kwargs["party_id"]
    await _require_mutable_party(party_id)
    await _require_identification_type(kwargs["party_identification_type_id"])
    result = await _call(
        "party", "createPartyIdentification",
        partyId=party_id,
        partyIdentificationTypeId=kwargs.get("party_identification_type_id"),
        idValue=kwargs.get("id_value"),
    )
    return {
        "intent": "party_identification",
        "party_id": party_id,
        "party_identification_type_id": kwargs.get("party_identification_type_id"),
        "id_value": kwargs.get("id_value"),
        "raw": result,
    }


class UpdatePartyArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    party_type_id: str | None = Field(None, description="PERSON or PARTY_GROUP")
    first_name: str | None = Field(None, description="Person first name")
    last_name: str | None = Field(None, description="Person last name")
    group_name: str | None = Field(None, description="Organisation / group name")
    status_id: str | None = Field(None, description="New PARTY_* status")
    description: str | None = Field(None, description="Party description")


@tool("update_party", args_schema=UpdatePartyArgs)
async def update_party(**kwargs) -> dict:
    """Update a person or group record (R-PARTY-001 / R-PARTY-IMM)."""
    party_id = kwargs["party_id"]
    await _require_mutable_party(party_id)

    party = await _first("Party", {"partyId": party_id})
    party_type = resolve_party_type(
        kwargs.get("party_type_id") or party.get("partyTypeId"),
        first_name=kwargs.get("first_name"),
        last_name=kwargs.get("last_name"),
        group_name=kwargs.get("group_name"),
    )
    status_id = kwargs.get("status_id")
    if status_id and str(status_id).upper() not in PARTY_STATUSES:
        raise ToolException(f"R-PARTY-001: unknown party status {status_id!r}")

    if party_type == "PERSON":
        result = await _call(
            "party", "updatePerson",
            partyId=party_id,
            firstName=kwargs.get("first_name"),
            lastName=kwargs.get("last_name"),
            statusId=status_id,
            description=kwargs.get("description"),
        )
        service = "updatePerson"
    else:
        result = await _call(
            "party", "updatePartyGroup",
            partyId=party_id,
            groupName=kwargs.get("group_name"),
            statusId=status_id,
            description=kwargs.get("description"),
        )
        service = "updatePartyGroup"

    return {
        "intent": "party",
        "party_id": party_id,
        "party_type_id": party_type,
        "status_id": status_id,
        "service": service,
        "raw": result,
    }


class GetPartyArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")


@tool("get_party", args_schema=GetPartyArgs)
async def get_party(party_id: str) -> dict:
    """Fetch a party with its roles, statuses, contacts and relationships."""
    party = await _require_party(party_id)
    attributes = await _party_attributes(party_id)
    status = await _current_party_status(party_id)
    roles = await _party_roles(party_id)
    statuses = await _party_statuses(party_id)
    contacts = await _find_rows("PartyContactMech", {"partyId": party_id})
    relationships = await _find_rows("PartyRelationship", {"partyIdFrom": party_id})
    identifications = await _find_rows("PartyIdentification", {"partyId": party_id})
    person = await _first("Person", {"partyId": party_id})
    group = await _first("PartyGroup", {"partyId": party_id})
    return {
        "intent": "party",
        "party_id": party_id,
        "party_type_id": party.get("partyTypeId"),
        "status_id": status,
        "person": person or None,
        "party_group": group or None,
        "roles": roles,
        "status_history": statuses,
        "contact_mechs": contacts,
        "relationships": relationships,
        "identifications": identifications,
        "attributes": attributes,
        "is_deactivated": status == "PARTY_DISABLED",
        "is_archived": _party_is_archived(attributes, status),
        "party": party,
    }


# --------------------------------------------------------------------------- #
# Contact tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
async def _contact_mech_id_of(result: Any) -> str | None:
    for key in ("contactMechId", "contactMechIdTo"):
        value = _id_of(result, key)
        if value:
            return value
    return None


class CreateContactMechArgs(BaseModel):
    party_id: str = Field(..., description="Party the contact mechanism belongs to")
    contact_mech_type_id: str | None = Field(
        None,
        description=(
            "EMAIL_ADDRESS, TELECOM_NUMBER, POSTAL_ADDRESS or another "
            "ContactMechType; inferred from the supplied fields"
        ),
    )
    email_address: str | None = Field(None, description="Email address")
    contact_number: str | None = Field(None, description="Telephone number")
    area_code: str | None = Field(None, description="Telephone area code")
    country_code: str | None = Field(None, description="Telephone country code")
    address1: str | None = Field(None, description="Postal address line 1")
    address2: str | None = Field(None, description="Postal address line 2")
    city: str | None = Field(None, description="City (R-PARTY-004)")
    postal_code: str | None = Field(None, description="Postal code")
    state_province_geo_id: str | None = Field(None, description="State / province geo ID")
    country_geo_id: str | None = Field(None, description="Country geo ID (R-PARTY-004)")
    info_string: str | None = Field(None, description="Raw contact mechanism value")
    contact_mech_purpose_type_id: str | None = Field(
        None, description="Purpose, e.g. PRIMARY_EMAIL, PRIMARY_PHONE, SHIPPING_LOCATION"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    allow_solicitation: str | None = Field(
        None, description="Y/N marketing consent (see _shared/05-compliance.md)"
    )


def _infer_contact_mech_type(kwargs: dict[str, Any]) -> str:
    if kwargs.get("contact_mech_type_id"):
        return str(kwargs["contact_mech_type_id"]).upper()
    if kwargs.get("email_address"):
        return "EMAIL_ADDRESS"
    if kwargs.get("contact_number") or kwargs.get("area_code"):
        return "TELECOM_NUMBER"
    if kwargs.get("address1") or kwargs.get("city") or kwargs.get("postal_code"):
        return "POSTAL_ADDRESS"
    return "OTHER"


@tool("create_contact_mech", args_schema=CreateContactMechArgs)
async def create_contact_mech(**kwargs) -> dict:
    """Create and attach a contact mechanism to a party (approval required).

    Dispatches to ``createEmailAddress`` / ``createTelecomNumber`` /
    ``createPostalAddress`` / ``createContactMech`` then links it with
    ``createPartyContactMech`` (+ purpose). R-PARTY-004 applies to postal
    addresses.
    """
    party_id = kwargs["party_id"]
    await _require_mutable_party(party_id)

    mech_type = _infer_contact_mech_type(kwargs)
    if mech_type == "EMAIL_ADDRESS":
        if not kwargs.get("email_address"):
            raise ToolException("R-PARTY-004: an email contact needs an address")
        result = await _call(
            "party", "createEmailAddress",
            emailAddress=kwargs.get("email_address"),
            contactMechTypeId="EMAIL_ADDRESS",
        )
        service = "createEmailAddress"
    elif mech_type == "TELECOM_NUMBER":
        if not kwargs.get("contact_number"):
            raise ToolException("R-PARTY-004: a telecom contact needs a number")
        result = await _call(
            "party", "createTelecomNumber",
            contactNumber=kwargs.get("contact_number"),
            areaCode=kwargs.get("area_code"),
            countryCode=kwargs.get("country_code"),
        )
        service = "createTelecomNumber"
    elif mech_type == "POSTAL_ADDRESS":
        if not kwargs.get("country_geo_id") or not kwargs.get("city"):
            raise ToolException(
                "R-PARTY-004: a postal address needs country_geo_id and city"
            )
        result = await _call(
            "party", "createPostalAddress",
            address1=kwargs.get("address1"),
            address2=kwargs.get("address2"),
            city=kwargs.get("city"),
            postalCode=kwargs.get("postal_code"),
            stateProvinceGeoId=kwargs.get("state_province_geo_id"),
            countryGeoId=kwargs.get("country_geo_id"),
        )
        service = "createPostalAddress"
    else:
        result = await _call(
            "party", "createContactMech",
            contactMechTypeId=mech_type,
            infoString=kwargs.get("info_string"),
        )
        service = "createContactMech"

    contact_mech_id = _contact_mech_id_of(result)
    if not contact_mech_id:
        raise ToolException(
            f"the contact mechanism was created but its contactMechId could not "
            f"be resolved ({service})"
        )

    link = await _call(
        "party", "createPartyContactMech",
        partyId=party_id,
        contactMechId=contact_mech_id,
        contactMechTypeId=mech_type,
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        allowSolicitation=kwargs.get("allow_solicitation"),
        contactMechPurposeTypeId=kwargs.get("contact_mech_purpose_type_id"),
    )
    purpose = None
    if kwargs.get("contact_mech_purpose_type_id"):
        purpose = await _call(
            "party", "createPartyContactMechPurpose",
            partyId=party_id,
            contactMechId=contact_mech_id,
            contactMechPurposeTypeId=kwargs.get("contact_mech_purpose_type_id"),
            fromDate=kwargs.get("from_date"),
        )

    return {
        "intent": "contact_mech",
        "party_id": party_id,
        "contact_mech_id": contact_mech_id,
        "contact_mech_type_id": mech_type,
        "contact_mech_purpose_type_id": kwargs.get("contact_mech_purpose_type_id"),
        "city": kwargs.get("city"),
        "country_geo_id": kwargs.get("country_geo_id"),
        "allow_solicitation": kwargs.get("allow_solicitation"),
        "service": service,
        "raw": {"contact": result, "link": link, "purpose": purpose},
    }


class CreatePartyRelationshipArgs(BaseModel):
    party_id_from: str = Field(..., description="Source party ID")
    party_id_to: str = Field(..., description="Target party ID")
    party_relationship_type_id: str = Field(
        ..., description="PartyRelationshipType ID"
    )
    role_type_id_from: str | None = Field(None, description="Source role type")
    role_type_id_to: str | None = Field(None, description="Target role type")
    relationship_name: str | None = Field(None, description="Relationship name")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    status_id: str | None = Field(None, description="Relationship status")


@tool("create_party_relationship", args_schema=CreatePartyRelationshipArgs)
async def create_party_relationship(**kwargs) -> dict:
    """Create a party relationship (R-PARTY-003, approval required)."""
    party_id_from = kwargs["party_id_from"]
    party_id_to = kwargs["party_id_to"]
    if str(party_id_from) == str(party_id_to):
        raise ToolException("R-PARTY-003: a party cannot relate to itself")

    await _require_mutable_party(party_id_from)
    await _require_mutable_party(party_id_to)

    edges = await _relationship_edges()
    if would_create_cycle(edges, party_id_from, party_id_to):
        raise ToolException(
            f"R-PARTY-003: relationship {party_id_from} -> {party_id_to} "
            "would create a cycle"
        )

    result = await _call(
        "party", "createPartyRelationship",
        partyIdFrom=party_id_from,
        partyIdTo=party_id_to,
        partyRelationshipTypeId=kwargs.get("party_relationship_type_id"),
        roleTypeIdFrom=kwargs.get("role_type_id_from"),
        roleTypeIdTo=kwargs.get("role_type_id_to"),
        relationshipName=kwargs.get("relationship_name"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        statusId=kwargs.get("status_id"),
    )
    return {
        "intent": "party_relationship",
        "party_id_from": party_id_from,
        "party_id_to": party_id_to,
        "party_relationship_type_id": kwargs.get("party_relationship_type_id"),
        "role_type_id_from": kwargs.get("role_type_id_from"),
        "role_type_id_to": kwargs.get("role_type_id_to"),
        "raw": result,
    }


class GetPartyContactsArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")


@tool("get_party_contacts", args_schema=GetPartyContactsArgs)
async def get_party_contacts(party_id: str) -> dict:
    """Fetch a party's contact mechanisms, purposes and relationships."""
    await _require_party(party_id)
    contacts = await _find_rows("PartyContactMech", {"partyId": party_id})
    purposes = await _find_rows("PartyContactMechPurpose", {"partyId": party_id})
    relationships = await _find_rows("PartyRelationship", {"partyIdFrom": party_id})
    return {
        "intent": "party_contacts",
        "party_id": party_id,
        "contact_mechs": contacts,
        "purposes": purposes,
        "relationships": relationships,
    }


# --------------------------------------------------------------------------- #
# Vendor tools (Clauses 7.1 / 7.2)
# --------------------------------------------------------------------------- #
class OnboardVendorArgs(BaseModel):
    party_id: str = Field(..., description="Supplier party ID")
    product_id: str | None = Field(None, description="Product the supplier can provide")
    supplier_product_name: str | None = Field(None, description="Supplier product name")
    supplier_product_id: str | None = Field(None, description="Supplier product number")
    currency_uom_id: str | None = Field(None, description="Currency for the price")
    minimum_order_quantity: float | None = Field(None, ge=0, description="MOQ")
    order_qty_increments: float | None = Field(None, ge=0, description="Order increments")
    last_price: float | None = Field(None, ge=0, description="Last supplier price")
    standard_lead_time_days: float | None = Field(None, ge=0, description="Lead time (days)")
    supplier_rating_type_id: str | None = Field(None, description="Initial rating")
    supplier_pref_order_id: str | None = Field(None, description="Preference order")
    can_drop_ship: str | None = Field(None, description="Y/N drop-ship flag")
    manifest_company_name: str | None = Field(None, description="Vendor portal company name")
    comments: str | None = Field(None, description="Onboarding evidence")


@tool("onboard_vendor", args_schema=OnboardVendorArgs)
async def onboard_vendor(**kwargs) -> dict:
    """Onboard a party as a supplier (Clause 7.1, approval required).

    Ensures the ``SUPPLIER`` role (R-PARTY-002), optionally creates the vendor
    manifest (``createVendor``) and links the supplier product
    (``createSupplierProduct``). SoD: supplier rating updates SHOULD use a
    different login (Clause 7.2).
    """
    party_id = kwargs["party_id"]
    await _require_mutable_party(party_id)

    role = await _ensure_party_role(party_id, "SUPPLIER")

    vendor = None
    if kwargs.get("manifest_company_name"):
        vendor = await _call(
            "catalog", "createVendor",
            partyId=party_id,
            manifestCompanyName=kwargs.get("manifest_company_name"),
        )

    supplier_product = None
    if kwargs.get("product_id"):
        supplier_product = await _call(
            "catalog", "createSupplierProduct",
            partyId=party_id,
            productId=kwargs.get("product_id"),
            supplierProductName=kwargs.get("supplier_product_name"),
            supplierProductId=kwargs.get("supplier_product_id"),
            currencyUomId=kwargs.get("currency_uom_id"),
            minimumOrderQuantity=kwargs.get("minimum_order_quantity"),
            orderQtyIncrements=kwargs.get("order_qty_increments"),
            lastPrice=kwargs.get("last_price"),
            standardLeadTimeDays=kwargs.get("standard_lead_time_days"),
            supplierRatingTypeId=kwargs.get("supplier_rating_type_id"),
            supplierPrefOrderId=kwargs.get("supplier_pref_order_id"),
            canDropShip=kwargs.get("can_drop_ship"),
            availableFromDate=_now_iso(),
            comments=kwargs.get("comments"),
        )

    return {
        "intent": "vendor",
        "party_id": party_id,
        "role_type_id": "SUPPLIER",
        "product_id": kwargs.get("product_id"),
        "supplier_rating_type_id": kwargs.get("supplier_rating_type_id"),
        "supplier_pref_order_id": kwargs.get("supplier_pref_order_id"),
        "has_supplier_role": True,
        "role": role,
        "vendor": vendor,
        "supplier_product": supplier_product,
        "service_substitution": (
            "createPartyRole + createVendor + createSupplierProduct "
            "(no createSupplierPrefOrder)"
        ),
    }


class RateSupplierArgs(BaseModel):
    party_id: str = Field(..., description="Supplier party ID")
    product_id: str = Field(..., description="Product ID of the supplier product")
    supplier_rating_type_id: str = Field(..., description="SupplierRatingType ID")
    supplier_pref_order_id: str | None = Field(None, description="Preference order")
    comments: str | None = Field(None, description="Rating evidence")


@tool("rate_supplier", args_schema=RateSupplierArgs)
async def rate_supplier(**kwargs) -> dict:
    """Rate a supplier and set its preference on the supplier product (7.2).

    Service substitution: there is no ``createSupplierRating`` /
    ``createSupplierPrefOrder`` service; both are columns on the
    ``SupplierProduct`` row and are updated with ``updateSupplierProduct``.
    """
    party_id = kwargs["party_id"]
    product_id = kwargs["product_id"]
    await _require_party(party_id)

    row = await _first(
        "SupplierProduct", {"partyId": party_id, "productId": product_id}
    )
    if not row:
        raise ToolException(
            f"no supplier product for party {party_id} / product {product_id}; "
            "onboard the vendor first (Clause 7.1)"
        )

    result = await _call(
        "catalog", "updateSupplierProduct",
        partyId=party_id,
        productId=product_id,
        availableFromDate=row.get("availableFromDate"),
        minimumOrderQuantity=row.get("minimumOrderQuantity"),
        currencyUomId=row.get("currencyUomId"),
        supplierRatingTypeId=kwargs.get("supplier_rating_type_id"),
        supplierPrefOrderId=kwargs.get("supplier_pref_order_id"),
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "supplier_rating",
        "party_id": party_id,
        "product_id": product_id,
        "supplier_rating_type_id": kwargs.get("supplier_rating_type_id"),
        "supplier_pref_order_id": kwargs.get("supplier_pref_order_id"),
        "service_substitution": "updateSupplierProduct(supplierRatingTypeId)",
        "raw": result,
    }


class CreateSupplierRatingTypeArgs(BaseModel):
    supplier_rating_type_id: str = Field(..., description="Rating type ID")
    description: str | None = Field(None, description="Rating type description")


@tool("create_supplier_rating_type", args_schema=CreateSupplierRatingTypeArgs)
async def create_supplier_rating_type(**kwargs) -> dict:
    """Create a supplier rating type (Clause 7.2)."""
    result = await _call(
        "party", "createSupplierRatingType",
        supplierRatingTypeId=kwargs.get("supplier_rating_type_id"),
        description=kwargs.get("description"),
    )
    return {
        "intent": "supplier_rating_type",
        "supplier_rating_type_id": kwargs.get("supplier_rating_type_id"),
        "description": kwargs.get("description"),
        "raw": result,
    }


class GetSupplierProfileArgs(BaseModel):
    party_id: str = Field(..., description="Supplier party ID")


@tool("get_supplier_profile", args_schema=GetSupplierProfileArgs)
async def get_supplier_profile(party_id: str) -> dict:
    """Read a supplier's roles and supplier products."""
    await _require_party(party_id)
    roles = await _party_roles(party_id)
    supplier_products = await _find_rows("SupplierProduct", {"partyId": party_id})
    return {
        "intent": "supplier_profile",
        "party_id": party_id,
        "roles": roles,
        "supplier_products": supplier_products,
        "has_supplier_role": any(
            str(r.get("roleTypeId")) == "SUPPLIER" for r in roles
        ),
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 8.1 / 8.2 - orchestrator-owned)
# --------------------------------------------------------------------------- #
class DeactivatePartyArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    status_id: str = Field("PARTY_DISABLED", description="Disabled status (8.1)")
    note: str | None = Field(None, description="Deactivation reason / evidence")


@tool("deactivate_party", args_schema=DeactivatePartyArgs)
async def deactivate_party(**kwargs) -> dict:
    """Deactivate a party so it cannot be used on new documents (Clause 8.1).

    Service substitution: ``createPartyStatus`` is not exposed; the status and
    its history row are written with ``setPartyStatus``.
    """
    party_id = kwargs["party_id"]
    party = await _require_party(party_id)
    attributes = await _party_attributes(party_id)
    status = await _current_party_status(party_id)
    target = str(kwargs.get("status_id") or "PARTY_DISABLED").upper()
    if target not in PARTY_STATUSES:
        raise ToolException(f"R-PARTY-001: unknown party status {target!r}")

    if _party_is_archived(attributes, status):
        return {
            "intent": "party_deactivate",
            "party_id": party_id,
            "status_id": status,
            "is_deactivated": True,
            "is_archived": True,
            "precheck": "party already archived (no-op)",
        }
    if status == "PARTY_DISABLED":
        return {
            "intent": "party_deactivate",
            "party_id": party_id,
            "status_id": status,
            "is_deactivated": True,
            "is_archived": False,
            "precheck": "already disabled (no-op)",
        }

    await _call(
        "party", "setPartyStatus",
        partyId=party_id,
        statusDate=_now_iso(),
        statusId=target,
    )
    try:
        await _call(
            "party", "createPartyAttribute",
            partyId=party_id,
            attrName=DISABLED_ATTR,
            attrValue="Y",
            attrDescription=kwargs.get("note") or "party deactivated",
        )
    except ToolException as exc:  # attribute is evidence, not a blocker
        logger.warning("deactivation attribute not written for %s: %s", party_id, exc)

    return {
        "intent": "party_deactivate",
        "party_id": party_id,
        "display_name": party.get("description"),
        "status_id": target,
        "is_deactivated": True,
        "is_archived": False,
        "note": kwargs.get("note"),
        "service_substitution": "setPartyStatus(PARTY_DISABLED)",
    }


class ArchivePartyArgs(BaseModel):
    party_id: str = Field(..., description="Party ID")
    note: str | None = Field(None, description="Archive note / evidence")


@tool("archive_party", args_schema=ArchivePartyArgs)
async def archive_party(**kwargs) -> dict:
    """Archive a deactivated party (Clause 8.2, attribute marker)."""
    party_id = kwargs["party_id"]
    party = await _require_party(party_id)
    attributes = await _party_attributes(party_id)
    status = await _current_party_status(party_id)

    if _party_is_archived(attributes, status):
        return {
            "intent": "party_archive",
            "party_id": party_id,
            "status_id": "PARTY_ARCHIVED",
            "is_deactivated": True,
            "is_archived": True,
            "precheck": "already archived (no-op)",
        }

    deactivated = status == "PARTY_DISABLED" or _truthy(attributes.get(DISABLED_ATTR))
    if not deactivated:
        raise ToolException(
            f"party {party_id} is not disabled; deactivate it (Clause 8.1) "
            "before archiving"
        )

    await _call(
        "party", "setPartyStatus",
        partyId=party_id,
        statusDate=_now_iso(),
        statusId="PARTY_ARCHIVED",
    )
    try:
        await _call(
            "party", "createPartyAttribute",
            partyId=party_id,
            attrName=ARCHIVED_ATTR,
            attrValue="Y",
            attrDescription=kwargs.get("note") or "party archived",
        )
    except ToolException as exc:
        logger.warning("archive attribute not written for %s: %s", party_id, exc)

    return {
        "intent": "party_archive",
        "party_id": party_id,
        "display_name": party.get("description"),
        "status_id": "PARTY_ARCHIVED",
        "is_deactivated": True,
        "is_archived": True,
        "note": kwargs.get("note"),
        "service_substitution": "setPartyStatus(PARTY_ARCHIVED)+party_attribute ARCHIVED=Y",
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
PARTY_TOOLS = [
    create_party,
    create_party_role,
    create_party_classification,
    create_party_identification,
    update_party,
    get_party,
]

CONTACT_TOOLS = [
    create_contact_mech,
    create_party_relationship,
    get_party_contacts,
]

VENDOR_TOOLS = [
    onboard_vendor,
    rate_supplier,
    create_supplier_rating_type,
    get_supplier_profile,
]

CLOSURE_TOOLS = [deactivate_party, archive_party]
