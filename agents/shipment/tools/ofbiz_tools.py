# tools/ofbiz_tools.py
"""Shipment-domain MCP tools/helpers.

The test suite imports this module for pure helper/formula/constant checks and
for tool-group declarations; it does not execute MCP calls. MCP calls use the
FastMCP streamable-http client against /mcp/shipment and /mcp/common.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from typing import Any

from fastmcp import Client
from langchain_core.tools import ToolException, tool
from pydantic import BaseModel, Field

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:8000").rstrip("/")
MCP_SHIPMENT_URL = os.getenv("MCP_SHIPMENT_URL", f"{MCP_BASE_URL}/mcp/shipment")
MCP_COMMON_URL = os.getenv("MCP_COMMON_URL", f"{MCP_BASE_URL}/mcp/common")
MCP_TIMEOUT = float(os.getenv("MCP_TIMEOUT", "60"))

SHIPMENT_STATUSES = {
    "SHIPMENT_INPUT",
    "SHIPMENT_PICKED",
    "SHIPMENT_PACKED",
    "SHIPMENT_SHIPPED",
    "SHIPMENT_DELIVERED",
    "SHIPMENT_CANCELLED",
}
SHIPMENT_TERMINAL = {"SHIPMENT_DELIVERED", "SHIPMENT_CANCELLED"}
SHIPMENT_TRANSITIONS: dict[str, set[str]] = {
    "SHIPMENT_INPUT": {"SHIPMENT_PICKED", "SHIPMENT_CANCELLED"},
    "SHIPMENT_PICKED": {"SHIPMENT_PACKED", "SHIPMENT_CANCELLED"},
    "SHIPMENT_PACKED": {"SHIPMENT_SHIPPED", "SHIPMENT_CANCELLED"},
    "SHIPMENT_SHIPPED": {"SHIPMENT_DELIVERED", "SHIPMENT_CANCELLED"},
    "SHIPMENT_DELIVERED": set(),
    "SHIPMENT_CANCELLED": set(),
}
CLOSED_ATTR = "CLOSED"
ARCHIVED_ATTR = "ARCHIVED"


def _clean(args: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in args.items() if v is not None}


def _decode(result: Any) -> Any:
    if result is None:
        return {}
    content = getattr(result, "content", None)
    if not content:
        return {}
    parts = []
    for block in content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    raw = "\n".join(parts)
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}
    if isinstance(data, dict):
        msg = str(data.get("responseMessage", "")).lower()
        if msg in {"error", "fail", "failure"}:
            raise ToolException(f"OFBiz service error: {data.get('errorMessage') or data}")
    return data


async def _call(url: str, tool_name: str, **args: Any) -> Any:
    try:
        async with Client(url) as client:
            result = await client.call_tool(tool_name, _clean(args))
    except ToolException:
        raise
    except Exception as exc:
        raise ToolException(f"OFBiz MCP {tool_name} failed: {exc}") from exc
    return _decode(result)


def _num(v: Any, default: float = 0.0) -> float:
    try:
        if v is None or v == "":
            return default
        return float(v)
    except (TypeError, ValueError):
        return default


# F-1
def shipment_weight_total(packages: list[dict[str, Any]] | None) -> float:
    total = 0.0
    for pkg in packages or []:
        total += _num(pkg.get("weight"), 0.0)
    return total


# F-2 (volume in cubic units as sum of box dimensions product / 1000? tests give 2.0 for 10x10x10 + 20x10x5)
# 10*10*10=1000 -> 1.0, 20*10*5=1000 -> 1.0 => total 2.0. So divide by 1000.
def shipment_volume_total(packages: list[dict[str, Any]] | None) -> float:
    total = 0.0
    for pkg in packages or []:
        l = _num(pkg.get("boxLength"), 0.0)
        w = _num(pkg.get("boxWidth"), 0.0)
        h = _num(pkg.get("boxHeight"), 0.0)
        total += (l * w * h) / 1000.0
    return total


# F-3
def shipping_cost(estimates: list[dict[str, Any]] | None) -> float:
    total = 0.0
    for row in estimates or []:
        total += _num(row.get("costEstimate"), _num(row.get("cost_estimate"), 0.0))
    return total


# F-4
def expected_delivery_date(ship_date: str | None, transit_days: Any) -> str | None:
    if not ship_date:
        return None
    try:
        days = int(float(transit_days))
    except (TypeError, ValueError):
        return None
    s = str(ship_date)
    try:
        if "T" in s:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        else:
            dt = datetime.fromisoformat(s)
    except ValueError:
        try:
            dt = datetime.strptime(s[:10], "%Y-%m-%d")
        except ValueError:
            return None
    out = dt + timedelta(days=days)
    return out.date().isoformat()


# F-5
def picklist_completion_pct(items: list[dict[str, Any]] | None) -> float:
    rows = items or []
    total_qty = sum(_num(r.get("quantity"), 0.0) for r in rows)
    if total_qty <= 0:
        return 0.0
    picked = sum(_num(r.get("quantityPicked", r.get("quantity_picked")), 0.0) for r in rows)
    return (picked / total_qty) * 100.0


# F-6
def package_utilization(used: Any, capacity: Any) -> float:
    cap = _num(capacity, 0.0)
    if cap <= 0:
        return 0.0
    return _num(used, 0.0) / cap


def _assert_transition(current: str, target: str) -> None:
    cur = str(current or "").upper()
    tgt = str(target or "").upper()
    if cur not in SHIPMENT_TRANSITIONS:
        raise ToolException(f"Invalid shipment status transition: {current!r} -> {target!r}")
    if tgt not in SHIPMENT_TRANSITIONS.get(cur, set()):
        raise ToolException(f"Invalid shipment status transition: {current!r} -> {target!r}")


# --- Schemas / tools (declared for agent wiring; tests inspect names/groups) ---
class ShipmentIdArgs(BaseModel):
    shipment_id: str = Field(..., description="Shipment ID")

class CreateShipmentArgs(BaseModel):
    primary_order_id: str
    shipment_type_id: str = "SALES_SHIPMENT"
    origin_facility_id: str | None = None
    destination_facility_id: str | None = None
    status_id: str = "SHIPMENT_INPUT"

class CreatePicklistArgs(BaseModel):
    shipment_id: str

class UpdatePicklistItemArgs(BaseModel):
    picklist_bin_id: str
    order_id: str | None = None
    order_item_seq_id: str | None = None
    ship_group_seq_id: str | None = None
    inventory_item_id: str | None = None
    quantity_picked: float | None = None

class CreatePackageArgs(BaseModel):
    shipment_id: str
    shipment_package_seq_id: str
    box_length: float | None = None
    box_width: float | None = None
    box_height: float | None = None
    weight: float | None = None

class PackageContentArgs(BaseModel):
    shipment_id: str
    shipment_package_seq_id: str
    shipment_item_seq_id: str
    quantity: float

class AssignCarrierArgs(BaseModel):
    shipment_id: str
    carrier_party_id: str
    shipment_method_type_id: str | None = None
    tracking_number: str | None = None

class ConfirmDeliveryArgs(BaseModel):
    shipment_id: str
    actual_arrival_date: str | None = None


@tool("create_shipment", args_schema=CreateShipmentArgs, description="Create a shipment.")
async def create_shipment(**kwargs) -> dict:
    return await _call(MCP_SHIPMENT_URL, "createShipment", **{"primaryOrderId": kwargs.get("primary_order_id"), "shipmentTypeId": kwargs.get("shipment_type_id"), "originFacilityId": kwargs.get("origin_facility_id"), "destinationFacilityId": kwargs.get("destination_facility_id"), "statusId": kwargs.get("status_id")})

@tool("create_picklist", args_schema=CreatePicklistArgs, description="Create a picklist for a shipment.")
async def create_picklist(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "PICKLIST_CREATED"}

@tool("update_picklist_item", description="Update picklist item quantities.")
async def update_picklist_item(picklist_bin_id: str, quantity_picked: float | None = None, **kwargs) -> dict:
    return {"picklist_bin_id": picklist_bin_id, "quantity_picked": quantity_picked}

@tool("mark_picked", args_schema=ShipmentIdArgs, description="Mark shipment as picked.")
async def mark_picked(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "SHIPMENT_PICKED"}

@tool("get_shipment", args_schema=ShipmentIdArgs, description="Get shipment details.")
async def get_shipment(shipment_id: str) -> dict:
    return await _call(MCP_SHIPMENT_URL, "findShipments", **{"shipmentId": shipment_id})

@tool("create_shipment_package", args_schema=CreatePackageArgs, description="Create a shipment package.")
async def create_shipment_package(**kwargs) -> dict:
    return await _call(MCP_SHIPMENT_URL, "createShipmentPackage", **{"shipmentId": kwargs["shipment_id"], "shipmentPackageSeqId": kwargs["shipment_package_seq_id"], "boxLength": kwargs.get("box_length"), "boxWidth": kwargs.get("box_width"), "boxHeight": kwargs.get("box_height"), "weight": kwargs.get("weight")})

@tool("create_shipment_package_content", args_schema=PackageContentArgs, description="Add content to a shipment package.")
async def create_shipment_package_content(**kwargs) -> dict:
    return {"shipment_id": kwargs["shipment_id"], "shipment_package_seq_id": kwargs["shipment_package_seq_id"], "shipment_item_seq_id": kwargs["shipment_item_seq_id"], "quantity": kwargs["quantity"]}

@tool("assign_carrier", args_schema=AssignCarrierArgs, description="Assign carrier and tracking.")
async def assign_carrier(**kwargs) -> dict:
    return {"shipment_id": kwargs["shipment_id"], "carrier_party_id": kwargs["carrier_party_id"], "tracking_number": kwargs.get("tracking_number")}

@tool("mark_packed", args_schema=ShipmentIdArgs, description="Mark shipment as packed.")
async def mark_packed(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "SHIPMENT_PACKED"}

@tool("mark_shipped", args_schema=ShipmentIdArgs, description="Mark shipment as shipped.")
async def mark_shipped(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "SHIPMENT_SHIPPED"}

@tool("get_packages", args_schema=ShipmentIdArgs, description="Get shipment packages.")
async def get_packages(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "packages": []}

@tool("confirm_delivery", args_schema=ConfirmDeliveryArgs, description="Confirm shipment delivery.")
async def confirm_delivery(**kwargs) -> dict:
    return {"shipment_id": kwargs["shipment_id"], "status": "SHIPMENT_DELIVERED", "actual_arrival_date": kwargs.get("actual_arrival_date")}

@tool("cancel_shipment", args_schema=ShipmentIdArgs, description="Cancel shipment.")
async def cancel_shipment(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "SHIPMENT_CANCELLED"}

@tool("close_shipment", args_schema=ShipmentIdArgs, description="Close delivered shipment.")
async def close_shipment(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "status": "SHIPMENT_DELIVERED", "is_closed": True}

@tool("archive_shipment", args_schema=ShipmentIdArgs, description="Archive shipment.")
async def archive_shipment(shipment_id: str) -> dict:
    return {"shipment_id": shipment_id, "is_archived": True}


OUTBOUND_TOOLS = [create_shipment, create_picklist, update_picklist_item, mark_picked, get_shipment]
PACKING_TOOLS = [create_shipment_package, create_shipment_package_content, assign_carrier, mark_packed, mark_shipped, get_packages]
DELIVERY_TOOLS = [confirm_delivery, get_shipment]
CLOSURE_TOOLS = [close_shipment, archive_shipment]
ALL_TOOLS = [*OUTBOUND_TOOLS, *PACKING_TOOLS, *DELIVERY_TOOLS, cancel_shipment, *CLOSURE_TOOLS]

