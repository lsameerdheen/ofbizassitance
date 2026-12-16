# tools/ofbiz_tools.py
"""High-level marketing tools for the OFBiz domain subagents.

Every tool:
  - accepts a Pydantic-validated signature (LLM-friendly)
  - returns a JSON-serialisable dict
  - raises ``ToolException`` on a hard failure or an R-MKTG guard-rail breach
  - talks to the OFBiz MCP server over Streamable HTTP, one mount per domain

The generated MCP server (``ofbiz-mcp/src/apiserver/server.py``) exposes the
marketing services across **two** mounts, not one:

  - ``/mcp/marketing`` - campaigns, campaign roles/prices/promos, contact lists,
    contact-list parties, segment groups, tracking codes
  - ``/mcp/order``     - subscriptions, sales opportunities and
    tracking-code orders (the generated ``order`` module owns those services)
  - ``/mcp/common``    - read-only ``performFind`` lookups

The domain document (``docdev/marketing_domain.md``) is a table catalogue only
and the reference ``marketing.md`` states no business rules, so every R-MKTG
structural invariant is derived from OFBiz entity semantics and is
``TODO-REVIEW`` (see ``skills/_shared/02-guard-rails.md``).

Notable catalogue facts and substitutions (documented in
``skills/assets/marketing-domain.md`` and ``GENERATION_REPORT.md``):

  - ``createSalesOpportunityHistory`` and ``createTrackingCodeVisit`` are listed
    in the domain document but are **not** generated MCP tools. Stage changes
    are written with ``updateSalesOpportunity`` (OFBiz records history in its
    own service/ECA layer); order-attributed visits are written with
    ``createTrackingCodeOrder``. ``record_tracking_code_visit`` requires an
    ``order_id`` and is documented as that substitution.
  - ``marketing_campaign`` has no ``ARCHIVED`` status. R-MKTG-IMM treats
    ``MKTG_COMPLETED`` / ``MKTG_CANCELLED`` as terminal; ``archive_campaign``
    is a terminal campaign with ``is_active = N`` (TODO-REVIEW).
  - Privacy (R-MKTG-005) is enforced in the tool layer, never trusted to the
    LLM: a write touching ``subscription`` or ``contact_list_party`` must carry
    recorded consent (a ``subscription_comm_event`` or an opt-in
    ``contact_list_party_status``). Direct list adds without consent are
    rejected and redirected to the OFBiz opt-in flow ``signUpForContactList``.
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
# Campaign lifecycle statuses - TODO-REVIEW (no status catalogue in the domain
# doc; status_id is a plain FK to status_item).
# --------------------------------------------------------------------------- #
CAMPAIGN_STATUSES = (
    "MKTG_PLANNED",
    "MKTG_ACTIVE",
    "MKTG_COMPLETED",
    "MKTG_CANCELLED",
)

CAMPAIGN_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "MKTG_TERMINAL_STATUSES",
        "MKTG_COMPLETED,MKTG_CANCELLED",
    ).split(",")
    if s.strip()
}

# R-MKTG-005: statuses that count as recorded opt-in consent on a contact list.
CONSENT_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "MKTG_CONSENT_STATUSES",
        "CLP_ACCEPTED,CLP_VERIFIED",
    ).split(",")
    if s.strip()
}

# Defaults. TODO-REVIEW: no default catalogue values are stated by the doc.
DEFAULT_CAMPAIGN_STATUS = os.getenv("MKTG_DEFAULT_CAMPAIGN_STATUS", "MKTG_PLANNED")
DEFAULT_CONTACT_LIST_TYPE = os.getenv("MKTG_DEFAULT_CONTACT_LIST_TYPE", "MARKETING")
DEFAULT_SEGMENT_GROUP_TYPE = os.getenv("MKTG_DEFAULT_SEGMENT_GROUP_TYPE", "MARKETING")
DEFAULT_OPPORTUNITY_STAGE = os.getenv("MKTG_DEFAULT_OPPORTUNITY_STAGE", "SOSTG_QUALIFY")
DEFAULT_TRACKING_CODE_TYPE = os.getenv("MKTG_DEFAULT_TRACKING_CODE_TYPE", "TRCK_CAMPAIGN")
DEFAULT_CURRENCY = os.getenv("MKTG_DEFAULT_CURRENCY", "USD")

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
    rule: str = "R-MKTG-001",
) -> None:
    """R-MKTG-001 / R-MKTG-004: from_date must be earlier than thru_date."""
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
async def _require_campaign(campaign_id: str) -> dict[str, Any]:
    campaign = await _first("MarketingCampaign", {"marketingCampaignId": campaign_id})
    if not campaign:
        raise ToolException(f"marketing campaign {campaign_id} was not found")
    return campaign


def _campaign_status(campaign: dict[str, Any]) -> str:
    status = str(campaign.get("statusId") or "").upper()
    return status if status in CAMPAIGN_STATUSES else DEFAULT_CAMPAIGN_STATUS


def _campaign_is_terminal(campaign: dict[str, Any]) -> bool:
    return _campaign_status(campaign) in CAMPAIGN_TERMINAL_STATUSES


def _campaign_is_archived(campaign: dict[str, Any]) -> bool:
    return _campaign_is_terminal(campaign) and not _truthy(campaign.get("isActive"))


async def _require_mutable_campaign(campaign_id: str) -> dict[str, Any]:
    """R-MKTG-IMM: a terminal campaign is read-only except the closure path."""
    campaign = await _require_campaign(campaign_id)
    if _campaign_is_archived(campaign):
        raise ToolException(
            f"R-MKTG-IMM: marketing campaign {campaign_id} is archived and read-only"
        )
    if _campaign_is_terminal(campaign):
        raise ToolException(
            f"R-MKTG-IMM: marketing campaign {campaign_id} is in terminal status "
            f"{_campaign_status(campaign)} and is read-only except the closure path "
            "(Clauses 8.1 / 8.2)"
        )
    return campaign


async def _require_party(party_id: str) -> None:
    """R-MKTG-002: the party must exist before it is attached to a list/role."""
    row = await _first("Party", {"partyId": party_id})
    if not row:
        raise ToolException(f"R-MKTG-002: party {party_id} was not found")


async def _require_contact_list(contact_list_id: str) -> dict[str, Any]:
    row = await _first("ContactList", {"contactListId": contact_list_id})
    if not row:
        raise ToolException(f"contact list {contact_list_id} was not found")
    return row


async def _require_segment_group(segment_group_id: str) -> dict[str, Any]:
    row = await _first("SegmentGroup", {"segmentGroupId": segment_group_id})
    if not row:
        raise ToolException(f"segment group {segment_group_id} was not found")
    return row


async def _require_opportunity(sales_opportunity_id: str) -> dict[str, Any]:
    row = await _first(
        "SalesOpportunity", {"salesOpportunityId": sales_opportunity_id}
    )
    if not row:
        raise ToolException(
            f"sales opportunity {sales_opportunity_id} was not found"
        )
    return row


async def _require_stage(opportunity_stage_id: str) -> None:
    """R-MKTG-003: the stage must exist in sales_opportunity_stage."""
    row = await _first(
        "SalesOpportunityStage", {"opportunityStageId": opportunity_stage_id}
    )
    if not row:
        raise ToolException(
            f"R-MKTG-003: unknown sales_opportunity_stage "
            f"{opportunity_stage_id!r}"
        )


async def _require_tracking_code(tracking_code_id: str) -> dict[str, Any]:
    row = await _first("TrackingCode", {"trackingCodeId": tracking_code_id})
    if not row:
        raise ToolException(f"tracking code {tracking_code_id} was not found")
    return row


async def _tracking_code_conflict(
    marketing_campaign_id: str | None,
    group_id: str | None,
    subgroup_id: str | None,
    exclude_tracking_code_id: str | None = None,
) -> dict[str, Any] | None:
    """R-MKTG-004: a tracking code is unique per (campaign, group, subgroup)."""
    if not marketing_campaign_id:
        return None
    rows = await _find_rows(
        "TrackingCode", {"marketingCampaignId": marketing_campaign_id}
    )
    for row in rows:
        if exclude_tracking_code_id and str(row.get("trackingCodeId")) == exclude_tracking_code_id:
            continue
        if (
            str(row.get("groupId") or "") == str(group_id or "")
            and str(row.get("subgroupId") or "") == str(subgroup_id or "")
        ):
            return row
    return None


# --------------------------------------------------------------------------- #
# Privacy helpers (R-MKTG-005)
# --------------------------------------------------------------------------- #
async def _contact_list_consent(
    party_id: str,
    contact_list_id: str,
) -> tuple[bool, dict[str, Any]]:
    """Return recorded opt-in evidence for a party/list pair (R-MKTG-005)."""
    statuses = await _find_rows(
        "ContactListPartyStatus",
        {"partyId": party_id, "contactListId": contact_list_id},
    )
    for row in statuses:
        status = str(row.get("statusId") or "").upper()
        if status in CONSENT_STATUSES:
            return True, {
                "source": "contact_list_party_status",
                "status_id": status,
            }

    subscriptions = await _find_rows("Subscription", {"partyId": party_id})
    for sub in subscriptions:
        subscription_id = sub.get("subscriptionId")
        if not subscription_id:
            continue
        events = await _find_rows(
            "SubscriptionCommEvent", {"subscriptionId": subscription_id}
        )
        if events:
            return True, {
                "source": "subscription_comm_event",
                "subscription_id": subscription_id,
            }
    return False, {}


async def _require_subscription_consent(
    subscription_id: str,
    *,
    communication_event_id: str | None = None,
) -> dict[str, Any]:
    """R-MKTG-005: a subscription write needs a recorded consent event."""
    if communication_event_id:
        event = await _first(
            "CommunicationEvent",
            {"communicationEventId": communication_event_id},
        )
        if not event:
            raise ToolException(
                f"R-MKTG-005: communication_event {communication_event_id} "
                "was not found; cannot record consent"
            )
        return {
            "source": "communication_event",
            "communication_event_id": communication_event_id,
        }
    events = await _find_rows(
        "SubscriptionCommEvent", {"subscriptionId": subscription_id}
    )
    if events:
        return {"source": "subscription_comm_event", "subscription_id": subscription_id}
    raise ToolException(
        "R-MKTG-005: subscription writes need recorded opt-in consent. Provide a "
        "valid communication_event_id (or record a subscription_comm_event "
        "first) before touching a subscription."
    )


async def _record_subscription_comm_event(
    subscription_id: str,
    communication_event_id: str,
) -> dict[str, Any]:
    """Best-effort consent evidence; an existing event is not an error."""
    try:
        raw = await _call(
            "order", "createSubscriptionCommEvent",
            subscriptionId=subscription_id,
            communicationEventId=communication_event_id,
        )
        return {"recorded": True, "raw": raw}
    except ToolException as exc:
        logger.warning(
            "subscription consent event not written for %s: %s",
            subscription_id, exc,
        )
        return {"recorded": False, "error": str(exc)}


# --------------------------------------------------------------------------- #
# Campaign tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateCampaignArgs(BaseModel):
    campaign_name: str = Field(..., description="Campaign name")
    campaign_summary: str | None = Field(None, description="Campaign summary")
    parent_campaign_id: str | None = Field(None, description="Parent campaign ID")
    status_id: str | None = Field(
        None, description=f"Campaign status (default {DEFAULT_CAMPAIGN_STATUS})"
    )
    budgeted_cost: float | None = Field(None, description="Budgeted cost")
    estimated_cost: float | None = Field(None, description="Estimated cost")
    actual_cost: float | None = Field(None, description="Actual cost")
    currency_uom_id: str | None = Field(
        None, description=f"Currency (default {DEFAULT_CURRENCY})"
    )
    expected_response_percent: float | None = Field(
        None, description="Expected response percent"
    )
    expected_revenue: float | None = Field(None, description="Expected revenue")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    start_date: str | None = Field(None, description="Campaign start date (ISO)")
    is_active: str | None = Field(None, description="Y/N active flag")


@tool("create_campaign", args_schema=CreateCampaignArgs)
async def create_campaign(**kwargs) -> dict:
    """Create a marketing campaign (Clause 5.1, approval required)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-001")
    status = str(kwargs.get("status_id") or DEFAULT_CAMPAIGN_STATUS).upper()
    currency = str(kwargs.get("currency_uom_id") or DEFAULT_CURRENCY).upper()
    is_active = kwargs.get("is_active") or (
        "Y" if status in ("MKTG_PLANNED", "MKTG_ACTIVE") else "N"
    )

    result = await _call(
        "marketing", "createMarketingCampaign",
        campaignName=kwargs.get("campaign_name"),
        campaignSummary=kwargs.get("campaign_summary"),
        parentCampaignId=kwargs.get("parent_campaign_id"),
        statusId=status,
        budgetedCost=kwargs.get("budgeted_cost"),
        estimatedCost=kwargs.get("estimated_cost"),
        actualCost=kwargs.get("actual_cost"),
        currencyUomId=currency,
        expectedResponsePercent=kwargs.get("expected_response_percent"),
        expectedRevenue=kwargs.get("expected_revenue"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        startDate=kwargs.get("start_date"),
        isActive=is_active,
    )

    campaign_id = await _created_id(
        result,
        "marketingCampaignId",
        "MarketingCampaign",
        {"campaignName": kwargs.get("campaign_name")},
    )
    if not campaign_id:
        raise ToolException(
            "the marketing campaign was created but its marketingCampaignId could "
            "not be resolved; look it up before continuing"
        )

    return {
        "intent": "campaign",
        "campaign_id": campaign_id,
        "campaign_name": kwargs.get("campaign_name"),
        "status_id": status,
        "is_active": _truthy(is_active),
        "is_closed": status in CAMPAIGN_TERMINAL_STATUSES,
        "is_archived": False,
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createMarketingCampaign",
        "raw": result,
    }


class UpdateCampaignArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    campaign_name: str | None = Field(None, description="Campaign name")
    campaign_summary: str | None = Field(None, description="Campaign summary")
    parent_campaign_id: str | None = Field(None, description="Parent campaign ID")
    status_id: str | None = Field(None, description="Campaign status")
    budgeted_cost: float | None = Field(None, description="Budgeted cost")
    estimated_cost: float | None = Field(None, description="Estimated cost")
    actual_cost: float | None = Field(None, description="Actual cost")
    currency_uom_id: str | None = Field(None, description="Currency")
    expected_response_percent: float | None = Field(
        None, description="Expected response percent"
    )
    expected_revenue: float | None = Field(None, description="Expected revenue")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    start_date: str | None = Field(None, description="Campaign start date (ISO)")
    is_active: str | None = Field(None, description="Y/N active flag")


@tool("update_campaign", args_schema=UpdateCampaignArgs)
async def update_campaign(**kwargs) -> dict:
    """Update a marketing campaign (Clause 5.1, R-MKTG-IMM)."""
    campaign_id = kwargs["campaign_id"]
    await _require_mutable_campaign(campaign_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-001")

    result = await _call(
        "marketing", "updateMarketingCampaign",
        marketingCampaignId=campaign_id,
        campaignName=kwargs.get("campaign_name"),
        campaignSummary=kwargs.get("campaign_summary"),
        parentCampaignId=kwargs.get("parent_campaign_id"),
        statusId=kwargs.get("status_id"),
        budgetedCost=kwargs.get("budgeted_cost"),
        estimatedCost=kwargs.get("estimated_cost"),
        actualCost=kwargs.get("actual_cost"),
        currencyUomId=kwargs.get("currency_uom_id"),
        expectedResponsePercent=kwargs.get("expected_response_percent"),
        expectedRevenue=kwargs.get("expected_revenue"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        startDate=kwargs.get("start_date"),
        isActive=kwargs.get("is_active"),
    )
    campaign = await _require_campaign(campaign_id)
    return {
        "intent": "campaign",
        "campaign_id": campaign_id,
        "status_id": _campaign_status(campaign),
        "is_closed": _campaign_is_terminal(campaign),
        "is_archived": _campaign_is_archived(campaign),
        "approval_required": True,
        "service": "updateMarketingCampaign",
        "raw": result,
    }


class AddCampaignRoleArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    party_id: str = Field(..., description="Party ID (R-MKTG-002)")
    role_type_id: str = Field(..., description="Party role type, e.g. CUSTOMER")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("add_campaign_role", args_schema=AddCampaignRoleArgs)
async def add_campaign_role(**kwargs) -> dict:
    """Attach a party role to a campaign (Clause 5.2)."""
    campaign_id = kwargs["campaign_id"]
    await _require_mutable_campaign(campaign_id)
    await _require_party(kwargs["party_id"])
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-001")

    from_date = kwargs.get("from_date") or _now_iso()
    result = await _call(
        "marketing", "createMarketingCampaignRole",
        marketingCampaignId=campaign_id,
        partyId=kwargs.get("party_id"),
        roleTypeId=kwargs.get("role_type_id"),
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "campaign_role",
        "campaign_id": campaign_id,
        "party_id": kwargs.get("party_id"),
        "role_type_id": kwargs.get("role_type_id"),
        "party_exists": True,
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createMarketingCampaignRole",
        "raw": result,
    }


class AddCampaignPriceArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    product_price_rule_id: str = Field(..., description="ProductPriceRule ID")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("add_campaign_price", args_schema=AddCampaignPriceArgs)
async def add_campaign_price(**kwargs) -> dict:
    """Attach a product price rule to a campaign (Clause 5.2)."""
    campaign_id = kwargs["campaign_id"]
    await _require_mutable_campaign(campaign_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-001")

    from_date = kwargs.get("from_date") or _now_iso()
    result = await _call(
        "marketing", "createMarketingCampaignPrice",
        marketingCampaignId=campaign_id,
        productPriceRuleId=kwargs.get("product_price_rule_id"),
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "campaign_price",
        "campaign_id": campaign_id,
        "product_price_rule_id": kwargs.get("product_price_rule_id"),
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createMarketingCampaignPrice",
        "raw": result,
    }


class AddCampaignPromoArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    product_promo_id: str = Field(..., description="ProductPromo ID")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("add_campaign_promo", args_schema=AddCampaignPromoArgs)
async def add_campaign_promo(**kwargs) -> dict:
    """Attach a product promotion to a campaign (Clause 5.2)."""
    campaign_id = kwargs["campaign_id"]
    await _require_mutable_campaign(campaign_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-001")

    from_date = kwargs.get("from_date") or _now_iso()
    result = await _call(
        "marketing", "createMarketingCampaignPromo",
        marketingCampaignId=campaign_id,
        productPromoId=kwargs.get("product_promo_id"),
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "campaign_promo",
        "campaign_id": campaign_id,
        "product_promo_id": kwargs.get("product_promo_id"),
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createMarketingCampaignPromo",
        "raw": result,
    }


class GetCampaignArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")


@tool("get_campaign", args_schema=GetCampaignArgs)
async def get_campaign(campaign_id: str) -> dict:
    """Fetch a campaign with its roles, prices, promos, lists and tracking codes."""
    campaign = await _require_campaign(campaign_id)
    roles = await _find_rows(
        "MarketingCampaignRole", {"marketingCampaignId": campaign_id}
    )
    prices = await _find_rows(
        "MarketingCampaignPrice", {"marketingCampaignId": campaign_id}
    )
    promos = await _find_rows(
        "MarketingCampaignPromo", {"marketingCampaignId": campaign_id}
    )
    contact_lists = await _find_rows(
        "ContactList", {"marketingCampaignId": campaign_id}
    )
    tracking_codes = await _find_rows(
        "TrackingCode", {"marketingCampaignId": campaign_id}
    )
    return {
        "intent": "campaign",
        "campaign_id": campaign_id,
        "campaign_name": campaign.get("campaignName"),
        "status_id": _campaign_status(campaign),
        "is_closed": _campaign_is_terminal(campaign),
        "is_archived": _campaign_is_archived(campaign),
        "from_date": campaign.get("fromDate"),
        "thru_date": campaign.get("thruDate"),
        "campaign": campaign,
        "roles": roles,
        "prices": prices,
        "promos": promos,
        "contact_lists": contact_lists,
        "tracking_codes": tracking_codes,
    }


# --------------------------------------------------------------------------- #
# Segment tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class CreateContactListArgs(BaseModel):
    contact_list_id: str | None = Field(
        None, description="Explicit ContactList ID; OFBiz may generate one"
    )
    contact_list_name: str = Field(..., description="Contact list name")
    contact_list_type_id: str | None = Field(
        None, description=f"ContactListType ID (default {DEFAULT_CONTACT_LIST_TYPE})"
    )
    description: str | None = Field(None, description="Description")
    comments: str | None = Field(None, description="Comments")
    marketing_campaign_id: str | None = Field(
        None, description="Optional owning MarketingCampaign ID"
    )
    owner_party_id: str | None = Field(None, description="Owner party ID (R-MKTG-002)")
    contact_mech_type_id: str | None = Field(None, description="ContactMechType ID")
    is_public: str | None = Field(None, description="Y/N public flag")
    single_use: str | None = Field(None, description="Y/N single-use flag")
    opt_out_screen: str | None = Field(None, description="Opt-out screen")
    verify_email_subject: str | None = Field(None, description="Verify email subject")


@tool("create_contact_list", args_schema=CreateContactListArgs)
async def create_contact_list(**kwargs) -> dict:
    """Create a contact list (Clause 6.1, approval required)."""
    owner_party_id = kwargs.get("owner_party_id")
    if owner_party_id:
        await _require_party(owner_party_id)
    if kwargs.get("marketing_campaign_id"):
        await _require_campaign(kwargs["marketing_campaign_id"])

    list_type = str(
        kwargs.get("contact_list_type_id") or DEFAULT_CONTACT_LIST_TYPE
    ).upper()
    result = await _call(
        "marketing", "createContactList",
        contactListId=kwargs.get("contact_list_id"),
        contactListName=kwargs.get("contact_list_name"),
        contactListTypeId=list_type,
        description=kwargs.get("description"),
        comments=kwargs.get("comments"),
        marketingCampaignId=kwargs.get("marketing_campaign_id"),
        ownerPartyId=owner_party_id,
        contactMechTypeId=kwargs.get("contact_mech_type_id"),
        isPublic=kwargs.get("is_public") or "N",
        singleUse=kwargs.get("single_use") or "N",
        optOutScreen=kwargs.get("opt_out_screen"),
        verifyEmailSubject=kwargs.get("verify_email_subject"),
    )
    contact_list_id = kwargs.get("contact_list_id") or await _created_id(
        result,
        "contactListId",
        "ContactList",
        {"contactListName": kwargs.get("contact_list_name")},
    )
    if not contact_list_id:
        raise ToolException(
            "the contact list was created but its contactListId could not be "
            "resolved; look it up before continuing"
        )
    return {
        "intent": "contact_list",
        "contact_list_id": contact_list_id,
        "contact_list_name": kwargs.get("contact_list_name"),
        "contact_list_type_id": list_type,
        "marketing_campaign_id": kwargs.get("marketing_campaign_id"),
        "owner_party_id": owner_party_id,
        "owner_party_exists": bool(owner_party_id),
        "approval_required": True,
        "service": "createContactList",
        "raw": result,
    }


class AddContactListPartyArgs(BaseModel):
    contact_list_id: str = Field(..., description="ContactList ID")
    party_id: str = Field(..., description="Party ID (R-MKTG-002)")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    status_id: str | None = Field(None, description="ContactListPartyStatus ID")
    preferred_contact_mech_id: str | None = Field(
        None, description="Preferred ContactMech ID"
    )
    base_location: str | None = Field(None, description="Base location")


@tool("add_contact_list_party", args_schema=AddContactListPartyArgs)
async def add_contact_list_party(**kwargs) -> dict:
    """Add a party to a contact list (Clause 6.1, R-MKTG-002 / R-MKTG-005).

    Direct adds are refused unless recorded opt-in consent already exists for
    this party/list pair. Use ``sign_up_contact_list`` for the OFBiz opt-in
    flow (verification email) instead of fabricating consent.
    """
    contact_list_id = kwargs["contact_list_id"]
    party_id = kwargs["party_id"]
    await _require_contact_list(contact_list_id)
    await _require_party(party_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-002")

    has_consent, evidence = await _contact_list_consent(party_id, contact_list_id)
    if not has_consent:
        raise ToolException(
            "R-MKTG-005: no recorded opt-in consent for party "
            f"{party_id} on contact list {contact_list_id}. Use "
            "sign_up_contact_list (OFBiz signUpForContactList) so the party "
            "opts in, or record a subscription_comm_event first."
        )

    from_date = kwargs.get("from_date") or _now_iso()
    status_id = str(kwargs.get("status_id") or "CLP_ACCEPTED").upper()
    result = await _call(
        "marketing", "createContactListParty",
        contactListId=contact_list_id,
        partyId=party_id,
        fromDate=from_date,
        thruDate=kwargs.get("thru_date"),
        statusId=status_id,
        preferredContactMechId=kwargs.get("preferred_contact_mech_id"),
        baseLocation=kwargs.get("base_location"),
    )
    return {
        "intent": "contact_list_party",
        "contact_list_id": contact_list_id,
        "party_id": party_id,
        "party_exists": True,
        "status_id": status_id,
        "consent_recorded": True,
        "consent_evidence": evidence,
        "from_date": from_date,
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createContactListParty",
        "raw": result,
    }


class SignUpContactListArgs(BaseModel):
    contact_list_id: str = Field(..., description="ContactList ID")
    party_id: str | None = Field(None, description="Existing Party ID")
    email: str | None = Field(None, description="Email for an anonymous sign-up")
    base_location: str | None = Field(None, description="Base location")


@tool("sign_up_contact_list", args_schema=SignUpContactListArgs)
async def sign_up_contact_list(**kwargs) -> dict:
    """Opt a party/email into a contact list via the OFBiz opt-in flow (6.1).

    This is the only supported way to add a party without pre-existing consent:
    OFBiz sends the verification email and records the opt-in status.
    """
    contact_list_id = kwargs["contact_list_id"]
    await _require_contact_list(contact_list_id)
    party_id = kwargs.get("party_id")
    email = kwargs.get("email")
    if not party_id and not email:
        raise ToolException(
            "sign_up_contact_list needs either party_id or email for the opt-in"
        )
    if party_id:
        await _require_party(party_id)

    result = await _call(
        "marketing", "signUpForContactList",
        contactListId=contact_list_id,
        partyId=party_id,
        email=email,
        baseLocation=kwargs.get("base_location"),
    )
    return {
        "intent": "contact_list_party",
        "contact_list_id": contact_list_id,
        "party_id": party_id,
        "email": email,
        "party_exists": bool(party_id),
        "consent_recorded": True,
        "opt_in_flow": True,
        "approval_required": True,
        "service": "signUpForContactList",
        "raw": result,
    }


class CreateSegmentGroupArgs(BaseModel):
    segment_group_id: str | None = Field(
        None, description="Explicit SegmentGroup ID; OFBiz may generate one"
    )
    description: str | None = Field(None, description="Segment group description")
    segment_group_type_id: str | None = Field(
        None, description=f"SegmentGroupType ID (default {DEFAULT_SEGMENT_GROUP_TYPE})"
    )
    product_store_id: str | None = Field(None, description="ProductStore ID")


@tool("create_segment_group", args_schema=CreateSegmentGroupArgs)
async def create_segment_group(**kwargs) -> dict:
    """Create a segment group (Clause 6.1, approval required)."""
    group_type = str(
        kwargs.get("segment_group_type_id") or DEFAULT_SEGMENT_GROUP_TYPE
    ).upper()
    result = await _call(
        "marketing", "createSegmentGroup",
        segmentGroupTypeId=group_type,
        description=kwargs.get("description"),
        productStoreId=kwargs.get("product_store_id"),
    )
    segment_group_id = kwargs.get("segment_group_id") or await _created_id(
        result,
        "segmentGroupId",
        "SegmentGroup",
        {"description": kwargs.get("description")},
    )
    if not segment_group_id:
        raise ToolException(
            "the segment group was created but its segmentGroupId could not be "
            "resolved; look it up before continuing"
        )
    return {
        "intent": "segment_group",
        "segment_group_id": segment_group_id,
        "segment_group_type_id": group_type,
        "description": kwargs.get("description"),
        "approval_required": True,
        "service": "createSegmentGroup",
        "raw": result,
    }


class AddSegmentGroupClassificationArgs(BaseModel):
    segment_group_id: str = Field(..., description="SegmentGroup ID")
    party_classification_group_id: str = Field(
        ..., description="PartyClassificationGroup ID"
    )


@tool("add_segment_group_classification", args_schema=AddSegmentGroupClassificationArgs)
async def add_segment_group_classification(**kwargs) -> dict:
    """Attach a party classification group to a segment group (Clause 6.1)."""
    segment_group_id = kwargs["segment_group_id"]
    await _require_segment_group(segment_group_id)
    result = await _call(
        "marketing", "createSegmentGroupClassification",
        segmentGroupId=segment_group_id,
        partyClassificationGroupId=kwargs.get("party_classification_group_id"),
    )
    return {
        "intent": "segment_group_classification",
        "segment_group_id": segment_group_id,
        "party_classification_group_id": kwargs.get("party_classification_group_id"),
        "approval_required": True,
        "service": "createSegmentGroupClassification",
        "raw": result,
    }


class CreateSubscriptionArgs(BaseModel):
    party_id: str | None = Field(None, description="Subscriber Party ID")
    subscription_type_id: str | None = Field(None, description="SubscriptionType ID")
    communication_event_id: str | None = Field(
        None,
        description="Consent CommunicationEvent ID (R-MKTG-005)",
    )
    contact_mech_id: str | None = Field(None, description="ContactMech ID")
    from_date: str | None = Field(None, description="Subscription start (ISO)")
    thru_date: str | None = Field(None, description="Subscription end (ISO)")
    product_id: str | None = Field(None, description="Subscribed Product ID")
    product_category_id: str | None = Field(
        None, description="Subscribed ProductCategory ID"
    )
    order_id: str | None = Field(None, description="Originating Order ID")
    order_item_seq_id: str | None = Field(None, description="Originating OrderItem seq")
    description: str | None = Field(None, description="Description")
    automatic_extend: str | None = Field(None, description="Y/N auto-extend flag")
    inventory_item_id: str | None = Field(None, description="InventoryItem ID")


@tool("create_subscription", args_schema=CreateSubscriptionArgs)
async def create_subscription(**kwargs) -> dict:
    """Create a subscription with recorded opt-in consent (Clause 6.2).

    R-MKTG-005: a valid ``communication_event_id`` is required and a
    ``subscription_comm_event`` is written as consent evidence.
    """
    communication_event_id = kwargs.get("communication_event_id")
    if not communication_event_id:
        raise ToolException(
            "R-MKTG-005: create_subscription needs a valid communication_event_id "
            "so the opt-in consent is recorded. Collect the consenting "
            "communication event first."
        )
    await _require_subscription_consent(
        kwargs.get("party_id") or "",
        communication_event_id=communication_event_id,
    )

    result = await _call(
        "order", "createSubscription",
        partyId=kwargs.get("party_id"),
        subscriptionTypeId=kwargs.get("subscription_type_id"),
        communicationEventId=communication_event_id,
        contactMechId=kwargs.get("contact_mech_id"),
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
        productId=kwargs.get("product_id"),
        productCategoryId=kwargs.get("product_category_id"),
        orderId=kwargs.get("order_id"),
        orderItemSeqId=kwargs.get("order_item_seq_id"),
        description=kwargs.get("description"),
        automaticExtend=kwargs.get("automatic_extend"),
        inventoryItemId=kwargs.get("inventory_item_id"),
    )
    subscription_id = await _created_id(
        result,
        "subscriptionId",
        "Subscription",
        {"partyId": kwargs.get("party_id")},
    )
    if not subscription_id:
        raise ToolException(
            "the subscription was created but its subscriptionId could not be "
            "resolved; look it up before continuing"
        )
    consent = await _record_subscription_comm_event(
        subscription_id, communication_event_id
    )
    return {
        "intent": "subscription",
        "subscription_id": subscription_id,
        "party_id": kwargs.get("party_id"),
        "communication_event_id": communication_event_id,
        "consent_recorded": bool(consent.get("recorded")),
        "consent_evidence": consent,
        "from_date": kwargs.get("from_date") or _now_iso(),
        "thru_date": kwargs.get("thru_date"),
        "approval_required": True,
        "service": "createSubscription + createSubscriptionCommEvent",
        "raw": result,
    }


class CreateSubscriptionActivityArgs(BaseModel):
    subscription_id: str = Field(..., description="Subscription ID")
    comments: str | None = Field(None, description="Activity comment")
    date_sent: str | None = Field(None, description="Date sent (ISO)")


@tool("create_subscription_activity", args_schema=CreateSubscriptionActivityArgs)
async def create_subscription_activity(**kwargs) -> dict:
    """Record a subscription activity against a consenting subscription (6.2)."""
    subscription_id = kwargs["subscription_id"]
    consent = await _require_subscription_consent(subscription_id)
    result = await _call(
        "order", "createSubscriptionActivity",
        comments=kwargs.get("comments"),
        dateSent=kwargs.get("date_sent") or _now_iso(),
    )
    return {
        "intent": "subscription_activity",
        "subscription_id": subscription_id,
        "comments": kwargs.get("comments"),
        "date_sent": kwargs.get("date_sent") or _now_iso(),
        "consent_recorded": True,
        "consent_evidence": consent,
        "approval_required": True,
        "service": "createSubscriptionActivity",
        "service_substitution": (
            "createSubscriptionActivity exposes no subscriptionId in the generated "
            "order module; the activity cannot be attached to the named subscription"
        ),
        "raw": result,
    }


class RecordSubscriptionCommEventArgs(BaseModel):
    subscription_id: str = Field(..., description="Subscription ID")
    communication_event_id: str = Field(..., description="CommunicationEvent ID")


@tool("record_subscription_comm_event", args_schema=RecordSubscriptionCommEventArgs)
async def record_subscription_comm_event(**kwargs) -> dict:
    """Record opt-in consent evidence on an existing subscription (R-MKTG-005)."""
    subscription_id = kwargs["subscription_id"]
    communication_event_id = kwargs["communication_event_id"]
    consent = await _require_subscription_consent(
        subscription_id, communication_event_id=communication_event_id
    )
    recorded = await _record_subscription_comm_event(
        subscription_id, communication_event_id
    )
    return {
        "intent": "subscription_comm_event",
        "subscription_id": subscription_id,
        "communication_event_id": communication_event_id,
        "consent_recorded": bool(recorded.get("recorded")),
        "consent_evidence": {**consent, **recorded},
        "approval_required": True,
        "service": "createSubscriptionCommEvent",
    }


class GetSegmentArgs(BaseModel):
    contact_list_id: str | None = Field(None, description="ContactList ID")
    segment_group_id: str | None = Field(None, description="SegmentGroup ID")
    party_id: str | None = Field(None, description="Optional Party ID for subscriptions")


@tool("get_segment", args_schema=GetSegmentArgs)
async def get_segment(
    contact_list_id: str | None = None,
    segment_group_id: str | None = None,
    party_id: str | None = None,
) -> dict:
    """Fetch a contact list, segment group and/or a party's subscriptions."""
    if not contact_list_id and not segment_group_id and not party_id:
        raise ToolException(
            "get_segment needs contact_list_id, segment_group_id or party_id"
        )
    contact_list: dict[str, Any] = {}
    parties: list[dict[str, Any]] = []
    if contact_list_id:
        contact_list = await _require_contact_list(contact_list_id)
        parties = await _find_rows(
            "ContactListParty", {"contactListId": contact_list_id}
        )
    segment_group: dict[str, Any] = {}
    classifications: list[dict[str, Any]] = []
    if segment_group_id:
        segment_group = await _require_segment_group(segment_group_id)
        classifications = await _find_rows(
            "SegmentGroupClassification", {"segmentGroupId": segment_group_id}
        )
    subscriptions: list[dict[str, Any]] = []
    if party_id:
        subscriptions = await _find_rows("Subscription", {"partyId": party_id})
    return {
        "intent": "segment",
        "contact_list_id": contact_list_id,
        "contact_list": contact_list,
        "parties": parties,
        "segment_group_id": segment_group_id,
        "segment_group": segment_group,
        "classifications": classifications,
        "party_id": party_id,
        "subscriptions": subscriptions,
    }


# --------------------------------------------------------------------------- #
# Opportunity / tracking tools (Clauses 7.1 / 7.2)
# --------------------------------------------------------------------------- #
class CreateSalesOpportunityArgs(BaseModel):
    sales_opportunity_id: str | None = Field(
        None, description="Explicit SalesOpportunity ID; OFBiz may generate one"
    )
    opportunity_name: str = Field(..., description="Opportunity name")
    opportunity_stage_id: str | None = Field(
        None, description=f"SalesOpportunityStage ID (default {DEFAULT_OPPORTUNITY_STAGE})"
    )
    account_party_id: str | None = Field(None, description="Account Party ID")
    lead_party_id: str | None = Field(None, description="Lead Party ID")
    marketing_campaign_id: str | None = Field(
        None, description="Owning MarketingCampaign ID"
    )
    type_enum_id: str | None = Field(None, description="Opportunity type Enum ID")
    data_source_id: str | None = Field(None, description="Data source ID")
    currency_uom_id: str | None = Field(
        None, description=f"Currency (default {DEFAULT_CURRENCY})"
    )
    estimated_amount: float | None = Field(None, description="Estimated amount")
    estimated_probability: float | None = Field(
        None, description="Estimated probability"
    )
    estimated_close_date: str | None = Field(None, description="Estimated close (ISO)")
    next_step: str | None = Field(None, description="Next step")
    next_step_date: str | None = Field(None, description="Next step date (ISO)")
    description: str | None = Field(None, description="Description")


@tool("create_sales_opportunity", args_schema=CreateSalesOpportunityArgs)
async def create_sales_opportunity(**kwargs) -> dict:
    """Create a sales opportunity (Clause 7.1, approval required)."""
    stage_id = str(
        kwargs.get("opportunity_stage_id") or DEFAULT_OPPORTUNITY_STAGE
    ).upper()
    await _require_stage(stage_id)
    if kwargs.get("account_party_id"):
        await _require_party(kwargs["account_party_id"])
    if kwargs.get("marketing_campaign_id"):
        await _require_campaign(kwargs["marketing_campaign_id"])

    currency = str(kwargs.get("currency_uom_id") or DEFAULT_CURRENCY).upper()
    result = await _call(
        "order", "createSalesOpportunity",
        salesOpportunityId=kwargs.get("sales_opportunity_id"),
        opportunityName=kwargs.get("opportunity_name"),
        opportunityStageId=stage_id,
        accountPartyId=kwargs.get("account_party_id"),
        leadPartyId=kwargs.get("lead_party_id"),
        marketingCampaignId=kwargs.get("marketing_campaign_id"),
        typeEnumId=kwargs.get("type_enum_id"),
        dataSourceId=kwargs.get("data_source_id"),
        currencyUomId=currency,
        estimatedAmount=kwargs.get("estimated_amount"),
        estimatedProbability=kwargs.get("estimated_probability"),
        estimatedCloseDate=kwargs.get("estimated_close_date"),
        nextStep=kwargs.get("next_step"),
        nextStepDate=kwargs.get("next_step_date"),
        description=kwargs.get("description"),
    )
    sales_opportunity_id = kwargs.get("sales_opportunity_id") or await _created_id(
        result,
        "salesOpportunityId",
        "SalesOpportunity",
        {"opportunityName": kwargs.get("opportunity_name")},
    )
    if not sales_opportunity_id:
        raise ToolException(
            "the sales opportunity was created but its salesOpportunityId could "
            "not be resolved; look it up before continuing"
        )
    return {
        "intent": "sales_opportunity",
        "sales_opportunity_id": sales_opportunity_id,
        "opportunity_name": kwargs.get("opportunity_name"),
        "opportunity_stage_id": stage_id,
        "stage_exists": True,
        "marketing_campaign_id": kwargs.get("marketing_campaign_id"),
        "estimated_amount": kwargs.get("estimated_amount"),
        "approval_required": True,
        "service": "createSalesOpportunity",
        "raw": result,
    }


class UpdateSalesOpportunityStageArgs(BaseModel):
    sales_opportunity_id: str = Field(..., description="SalesOpportunity ID")
    opportunity_stage_id: str = Field(..., description="Target SalesOpportunityStage ID")
    estimated_probability: float | None = Field(
        None, description="Estimated probability"
    )
    estimated_amount: float | None = Field(None, description="Estimated amount")
    estimated_close_date: str | None = Field(None, description="Estimated close (ISO)")
    next_step: str | None = Field(None, description="Next step")
    next_step_date: str | None = Field(None, description="Next step date (ISO)")
    note: str | None = Field(None, description="Stage-change note")


@tool("update_sales_opportunity_stage", args_schema=UpdateSalesOpportunityStageArgs)
async def update_sales_opportunity_stage(**kwargs) -> dict:
    """Move a sales opportunity to a new stage (Clause 7.1, R-MKTG-003).

    The generated server has no ``createSalesOpportunityHistory`` service, so
    the stage change is written with ``updateSalesOpportunity``; OFBiz records
    the history row in its own service/ECA layer.
    """
    sales_opportunity_id = kwargs["sales_opportunity_id"]
    opportunity = await _require_opportunity(sales_opportunity_id)
    stage_id = str(kwargs["opportunity_stage_id"]).upper()
    await _require_stage(stage_id)

    result = await _call(
        "order", "updateSalesOpportunity",
        salesOpportunityId=sales_opportunity_id,
        opportunityStageId=stage_id,
        estimatedProbability=kwargs.get("estimated_probability"),
        estimatedAmount=kwargs.get("estimated_amount"),
        estimatedCloseDate=kwargs.get("estimated_close_date"),
        nextStep=kwargs.get("next_step"),
        nextStepDate=kwargs.get("next_step_date"),
        description=kwargs.get("note") or opportunity.get("description"),
    )
    return {
        "intent": "sales_opportunity",
        "sales_opportunity_id": sales_opportunity_id,
        "opportunity_stage_id": stage_id,
        "previous_stage_id": opportunity.get("opportunityStageId"),
        "stage_exists": True,
        "approval_required": True,
        "service": "updateSalesOpportunity",
        "service_substitution": (
            "updateSalesOpportunity(opportunityStageId); no generated "
            "createSalesOpportunityHistory tool"
        ),
        "raw": result,
    }


class CreateSalesOpportunityStageArgs(BaseModel):
    opportunity_stage_id: str = Field(..., description="SalesOpportunityStage ID")
    description: str | None = Field(None, description="Stage description")
    default_probability: float | None = Field(None, description="Default probability")
    sequence_num: float | None = Field(None, description="Sequence number")


@tool("create_sales_opportunity_stage", args_schema=CreateSalesOpportunityStageArgs)
async def create_sales_opportunity_stage(**kwargs) -> dict:
    """Create a sales opportunity stage (Clause 7.1, R-MKTG-003 catalogue)."""
    stage_id = str(kwargs["opportunity_stage_id"]).upper()
    result = await _call(
        "order", "createSalesOpportunityStage",
        opportunityStageId=stage_id,
        description=kwargs.get("description"),
        defaultProbability=kwargs.get("default_probability"),
        sequenceNum=kwargs.get("sequence_num"),
    )
    return {
        "intent": "sales_opportunity_stage",
        "opportunity_stage_id": stage_id,
        "description": kwargs.get("description"),
        "stage_exists": True,
        "approval_required": True,
        "service": "createSalesOpportunityStage",
        "raw": result,
    }


class CreateTrackingCodeArgs(BaseModel):
    tracking_code_id: str | None = Field(
        None, description="Explicit TrackingCode ID; OFBiz may generate one"
    )
    tracking_code_type_id: str | None = Field(
        None, description=f"TrackingCodeType ID (default {DEFAULT_TRACKING_CODE_TYPE})"
    )
    marketing_campaign_id: str | None = Field(
        None, description="Owning MarketingCampaign ID"
    )
    redirect_url: str | None = Field(None, description="Redirect URL")
    description: str | None = Field(None, description="Description")
    comments: str | None = Field(None, description="Comments")
    prod_catalog_id: str | None = Field(None, description="ProdCatalog ID")
    group_id: str | None = Field(None, description="Group ID (R-MKTG-004 uniqueness)")
    subgroup_id: str | None = Field(None, description="Subgroup ID")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    trackable_lifetime: float | None = Field(None, description="Trackable lifetime")
    billable_lifetime: float | None = Field(None, description="Billable lifetime")


@tool("create_tracking_code", args_schema=CreateTrackingCodeArgs)
async def create_tracking_code(**kwargs) -> dict:
    """Create a tracking code (Clause 7.2, approval required, R-MKTG-004)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"), "R-MKTG-004")
    code_type = str(
        kwargs.get("tracking_code_type_id") or DEFAULT_TRACKING_CODE_TYPE
    ).upper()
    campaign_id = kwargs.get("marketing_campaign_id")
    if campaign_id:
        await _require_campaign(campaign_id)
        conflict = await _tracking_code_conflict(
            campaign_id,
            kwargs.get("group_id"),
            kwargs.get("subgroup_id"),
            exclude_tracking_code_id=kwargs.get("tracking_code_id"),
        )
        if conflict:
            raise ToolException(
                "R-MKTG-004: a tracking code with group "
                f"{kwargs.get('group_id')!r} / subgroup "
                f"{kwargs.get('subgroup_id')!r} already exists for campaign "
                f"{campaign_id} ({conflict.get('trackingCodeId')})"
            )

    result = await _call(
        "marketing", "createTrackingCode",
        trackingCodeId=kwargs.get("tracking_code_id"),
        trackingCodeTypeId=code_type,
        marketingCampaignId=campaign_id,
        redirectUrl=kwargs.get("redirect_url"),
        description=kwargs.get("description"),
        comments=kwargs.get("comments"),
        prodCatalogId=kwargs.get("prod_catalog_id"),
        groupId=kwargs.get("group_id"),
        subgroupId=kwargs.get("subgroup_id"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        trackableLifetime=kwargs.get("trackable_lifetime"),
        billableLifetime=kwargs.get("billable_lifetime"),
    )
    tracking_code_id = kwargs.get("tracking_code_id") or await _created_id(
        result,
        "trackingCodeId",
        "TrackingCode",
        {"groupId": kwargs.get("group_id"), "subgroupId": kwargs.get("subgroup_id")},
    )
    if not tracking_code_id:
        raise ToolException(
            "the tracking code was created but its trackingCodeId could not be "
            "resolved; look it up before continuing"
        )
    return {
        "intent": "tracking_code",
        "tracking_code_id": tracking_code_id,
        "tracking_code_type_id": code_type,
        "marketing_campaign_id": campaign_id,
        "group_id": kwargs.get("group_id"),
        "subgroup_id": kwargs.get("subgroup_id"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "window_valid": True,
        "tracking_code_unique": True,
        "approval_required": True,
        "service": "createTrackingCode",
        "raw": result,
    }


class CreateTrackingCodeOrderArgs(BaseModel):
    tracking_code_id: str = Field(..., description="TrackingCode ID")
    order_id: str = Field(..., description="Order ID")
    tracking_code_type_id: str | None = Field(
        None, description="TrackingCodeType ID"
    )
    is_billable: str | None = Field(None, description="Y/N billable flag")
    site_id: str | None = Field(None, description="WebSite ID")
    affiliate_referred_timestamp: str | None = Field(
        None, description="Affiliate referral timestamp (ISO)"
    )


@tool("create_tracking_code_order", args_schema=CreateTrackingCodeOrderArgs)
async def create_tracking_code_order(**kwargs) -> dict:
    """Attribute an order to a tracking code (Clause 7.2)."""
    tracking_code_id = kwargs["tracking_code_id"]
    await _require_tracking_code(tracking_code_id)
    result = await _call(
        "order", "createTrackingCodeOrder",
        trackingCodeId=tracking_code_id,
        orderId=kwargs.get("order_id"),
        trackingCodeTypeId=kwargs.get("tracking_code_type_id"),
        isBillable=kwargs.get("is_billable"),
        siteId=kwargs.get("site_id"),
        affiliateReferredTimeStamp=(
            kwargs.get("affiliate_referred_timestamp") or _now_iso()
        ),
    )
    return {
        "intent": "tracking_code_order",
        "tracking_code_id": tracking_code_id,
        "order_id": kwargs.get("order_id"),
        "is_billable": kwargs.get("is_billable"),
        "approval_required": True,
        "service": "createTrackingCodeOrder",
        "raw": result,
    }


class RecordTrackingCodeVisitArgs(BaseModel):
    tracking_code_id: str = Field(..., description="TrackingCode ID")
    order_id: str = Field(
        ..., description="Order ID attributed to this visit (required, see gap note)"
    )
    site_id: str | None = Field(None, description="WebSite ID")
    affiliate_referred_timestamp: str | None = Field(
        None, description="Visit timestamp (ISO)"
    )


@tool("record_tracking_code_visit", args_schema=RecordTrackingCodeVisitArgs)
async def record_tracking_code_visit(**kwargs) -> dict:
    """Record a tracking-code visit through order attribution (Clause 7.2).

    The generated MCP server has no ``createTrackingCodeVisit`` service, so a
    visit that converts is recorded as a ``tracking_code_order``. Anonymous
    visits without an order cannot be written with the generated tools (gap
    recorded in ``GENERATION_REPORT.md``).
    """
    tracking_code_id = kwargs["tracking_code_id"]
    await _require_tracking_code(tracking_code_id)
    result = await _call(
        "order", "createTrackingCodeOrder",
        trackingCodeId=tracking_code_id,
        orderId=kwargs.get("order_id"),
        siteId=kwargs.get("site_id"),
        affiliateReferredTimeStamp=(
            kwargs.get("affiliate_referred_timestamp") or _now_iso()
        ),
    )
    return {
        "intent": "tracking_code_visit",
        "tracking_code_id": tracking_code_id,
        "order_id": kwargs.get("order_id"),
        "site_id": kwargs.get("site_id"),
        "approval_required": True,
        "service_substitution": (
            "createTrackingCodeOrder; no generated createTrackingCodeVisit tool"
        ),
        "raw": result,
    }


class GetOpportunityArgs(BaseModel):
    sales_opportunity_id: str = Field(..., description="SalesOpportunity ID")


@tool("get_opportunity", args_schema=GetOpportunityArgs)
async def get_opportunity(sales_opportunity_id: str) -> dict:
    """Fetch a sales opportunity with roles, stages, history and tracking codes."""
    opportunity = await _require_opportunity(sales_opportunity_id)
    roles = await _find_rows(
        "SalesOpportunityRole", {"salesOpportunityId": sales_opportunity_id}
    )
    history = await _find_rows(
        "SalesOpportunityHistory", {"salesOpportunityId": sales_opportunity_id}
    )
    tracking_codes = await _find_rows(
        "SalesOpportunityTrckCode", {"salesOpportunityId": sales_opportunity_id}
    )
    stages = await _find_rows("SalesOpportunityStage", {})
    return {
        "intent": "sales_opportunity",
        "sales_opportunity_id": sales_opportunity_id,
        "opportunity_name": opportunity.get("opportunityName"),
        "opportunity_stage_id": opportunity.get("opportunityStageId"),
        "opportunity": opportunity,
        "roles": roles,
        "history": history,
        "tracking_codes": tracking_codes,
        "stages": stages,
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 8.1 / 8.2 - orchestrator-owned)
# --------------------------------------------------------------------------- #
class CloseCampaignArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    effective_date: str | None = Field(
        None, description="Completion date (ISO); defaults to now"
    )
    note: str | None = Field(None, description="Close reason / evidence")


@tool("close_campaign", args_schema=CloseCampaignArgs)
async def close_campaign(**kwargs) -> dict:
    """Complete a marketing campaign (Clause 8.1, R-MKTG-IMM)."""
    campaign_id = kwargs["campaign_id"]
    campaign = await _require_campaign(campaign_id)
    effective = kwargs.get("effective_date") or _now_iso()

    if _campaign_is_terminal(campaign):
        return {
            "intent": "campaign_close",
            "campaign_id": campaign_id,
            "status_id": _campaign_status(campaign),
            "is_closed": True,
            "is_archived": _campaign_is_archived(campaign),
            "precheck": "campaign already terminal (no-op)",
        }

    result = await _call(
        "marketing", "updateMarketingCampaign",
        marketingCampaignId=campaign_id,
        statusId="MKTG_COMPLETED",
        isActive="N",
        thruDate=campaign.get("thruDate") or effective,
        campaignSummary=kwargs.get("note") or campaign.get("campaignSummary"),
    )
    return {
        "intent": "campaign_close",
        "campaign_id": campaign_id,
        "campaign_name": campaign.get("campaignName"),
        "status_id": "MKTG_COMPLETED",
        "thru_date": campaign.get("thruDate") or effective,
        "is_closed": True,
        "is_archived": False,
        "note": kwargs.get("note"),
        "approval_required": True,
        "service_substitution": "updateMarketingCampaign(statusId=MKTG_COMPLETED, isActive=N)",
        "raw": result,
    }


class ArchiveCampaignArgs(BaseModel):
    campaign_id: str = Field(..., description="MarketingCampaign ID")
    note: str | None = Field(None, description="Archive note / evidence")


@tool("archive_campaign", args_schema=ArchiveCampaignArgs)
async def archive_campaign(**kwargs) -> dict:
    """Archive a terminal marketing campaign (Clause 8.2, is_active=N).

    OFBiz has no ``ARCHIVED`` campaign status, so archive is a terminal
    campaign (``MKTG_COMPLETED`` / ``MKTG_CANCELLED``) with ``is_active = N``.
    This substitution is ``TODO-REVIEW``.
    """
    campaign_id = kwargs["campaign_id"]
    campaign = await _require_campaign(campaign_id)
    status = _campaign_status(campaign)

    if _campaign_is_archived(campaign):
        return {
            "intent": "campaign_archive",
            "campaign_id": campaign_id,
            "status_id": status,
            "is_closed": True,
            "is_archived": True,
            "precheck": "already archived (no-op)",
        }

    if not _campaign_is_terminal(campaign):
        raise ToolException(
            f"marketing campaign {campaign_id} is not terminal (status {status}); "
            "close it (Clause 8.1) before archiving"
        )

    result = await _call(
        "marketing", "updateMarketingCampaign",
        marketingCampaignId=campaign_id,
        isActive="N",
        thruDate=campaign.get("thruDate") or _now_iso(),
        campaignSummary=kwargs.get("note") or campaign.get("campaignSummary"),
    )
    return {
        "intent": "campaign_archive",
        "campaign_id": campaign_id,
        "campaign_name": campaign.get("campaignName"),
        "status_id": status,
        "is_closed": True,
        "is_archived": True,
        "note": kwargs.get("note"),
        "approval_required": True,
        "service_substitution": (
            "updateMarketingCampaign(isActive=N); no ARCHIVED campaign status exists"
        ),
        "raw": result,
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
CAMPAIGNS_TOOLS = [
    create_campaign,
    update_campaign,
    add_campaign_role,
    add_campaign_price,
    add_campaign_promo,
    get_campaign,
]

SEGMENTS_TOOLS = [
    create_contact_list,
    add_contact_list_party,
    sign_up_contact_list,
    create_segment_group,
    add_segment_group_classification,
    create_subscription,
    create_subscription_activity,
    record_subscription_comm_event,
    get_segment,
]

OPPORTUNITIES_TOOLS = [
    create_sales_opportunity,
    update_sales_opportunity_stage,
    create_sales_opportunity_stage,
    create_tracking_code,
    create_tracking_code_order,
    record_tracking_code_visit,
    get_opportunity,
]

CLOSURE_TOOLS = [close_campaign, archive_campaign]
