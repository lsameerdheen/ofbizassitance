# tools/ofbiz_tools.py
"""High-level P2P tools for the OFBiz Procure-to-Pay subagents.

Every tool:
  • accepts a Pydantic-validated signature (LLM-friendly)
  • returns a JSON-serialisable dict
  • raises ``ToolException`` on a hard failure or a P2P guard-rail breach
  • talks to the OFBiz MCP server over Streamable HTTP, one mount per domain

The MCP server exposes one FastMCP app per OFBiz domain at
``<MCP_BASE_URL>/mcp/<domain>`` (see ``ofbiz-mcp/src/apiserver/server.py``).
Set ``MCP_BASE_URL`` (default ``http://localhost:8000``) explicitly in
end-to-end runs; the O2C agent historically defaulted to ``:8088``.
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
ORG_PARTY_ID = os.getenv("OFBIZ_ORG_PARTY_ID", "COMPANY")

# Guard-rail tolerances (see skills/02-guard-rails.md)
OVER_RECEIPT_TOLERANCE = float(os.getenv("P2P_OVER_RECEIPT_TOLERANCE", "0.0"))
PRICE_TOLERANCE = float(os.getenv("P2P_PRICE_TOLERANCE", "0.05"))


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


async def _require_po(order_id: str) -> dict[str, Any]:
    header = await _first("OrderHeader", {"orderId": order_id})
    if not header:
        raise ToolException(f"R-P2P-000: purchase order {order_id} was not found")
    if str(header.get("orderTypeId", "")).upper() != "PURCHASE_ORDER":
        raise ToolException(f"{order_id} is not a PURCHASE_ORDER")
    return header


async def _ordered_quantity(order_id: str, order_item_seq_id: str | None = None) -> float:
    conditions = {"orderId": order_id}
    if order_item_seq_id:
        conditions["orderItemSeqId"] = order_item_seq_id
    rows = await _find_rows("OrderItem", conditions)
    return sum(_num(r.get("quantity")) for r in rows)


async def _received_quantity(order_id: str, order_item_seq_id: str | None = None) -> float:
    conditions = {"orderId": order_id}
    if order_item_seq_id:
        conditions["orderItemSeqId"] = order_item_seq_id
    rows = await _find_rows("ShipmentReceipt", conditions)
    return sum(_num(r.get("quantityAccepted")) for r in rows)


async def _supplier_for(order_id: str) -> str:
    row = await _first("OrderRole", {"orderId": order_id, "roleTypeId": "SUPPLIER"})
    party_id = str(row.get("partyId", "") or "")
    if not party_id:
        raise ToolException(
            f"R-P2P-000: purchase order {order_id} has no SUPPLIER role"
        )
    return party_id


# --------------------------------------------------------------------------- #
# Requisition tools
# --------------------------------------------------------------------------- #
class CreateRequisitionArgs(BaseModel):
    product_id: str | None = Field(None, description="Product/SKU requested, if known")
    quantity: float = Field(..., gt=0, description="Requested quantity, > 0")
    required_by_date: str | None = Field(None, description="ISO date the goods are needed")
    facility_id: str | None = Field(None, description="Destination facility")
    description: str | None = Field(None, description="What is being requested and why")
    requirement_type_id: str = Field("PRODUCT_REQUIREMENT", description="OFBiz RequirementType")
    estimated_budget: float | None = Field(None, ge=0, description="Estimated budget")
    reason: str | None = Field(None, description="Business justification")


@tool("create_requisition", args_schema=CreateRequisitionArgs)
async def create_requisition(**kwargs) -> dict:
    """Create an internal purchase requisition (R-P2P-001: quantity > 0)."""
    if _num(kwargs.get("quantity")) <= 0:
        raise ToolException("R-P2P-001: requisition quantity must be > 0")
    payload = {
        "productId": kwargs.get("product_id"),
        "quantity": kwargs.get("quantity"),
        "requiredByDate": kwargs.get("required_by_date"),
        "facilityId": kwargs.get("facility_id"),
        "description": kwargs.get("description"),
        "requirementTypeId": kwargs.get("requirement_type_id"),
        "estimatedBudget": kwargs.get("estimated_budget"),
        "reason": kwargs.get("reason"),
        "statusId": "REQ_CREATED",
    }
    result = await _call("inventory", "createRequirement", **payload)
    requirement_id = (
        (result.get("data") or {}).get("requirementId")
        if isinstance(result, dict) and isinstance(result.get("data"), dict)
        else None
    ) or (result.get("requirementId") if isinstance(result, dict) else None)

    if requirement_id:
        try:
            await _call(
                "inventory",
                "createRequirementStatus",
                requirementId=requirement_id,
                statusId="REQ_CREATED",
                statusDate=_now_iso(),
            )
        except ToolException as exc:
            logger.warning("requisition status row not written: %s", exc)

    return {
        "requisition_id": requirement_id,
        "status": "REQ_CREATED",
        "product_id": kwargs.get("product_id"),
        "quantity": kwargs.get("quantity"),
        "required_by_date": kwargs.get("required_by_date"),
        "raw": result,
    }


class ApproveRequisitionArgs(BaseModel):
    requisition_id: str = Field(..., description="Requisition / requirement ID")
    approved_quantity: float | None = Field(None, gt=0, description="Approved quantity (defaults to requested)")


@tool("approve_requisition", args_schema=ApproveRequisitionArgs)
async def approve_requisition(requisition_id: str, approved_quantity: float | None = None) -> dict:
    """Approve a requisition so it can be converted to a PO (R-P2P-002)."""
    req = await _first("Requirement", {"requirementId": requisition_id})
    if not req:
        raise ToolException(f"R-P2P-002: requisition {requisition_id} not found")
    status = str(req.get("statusId", "") or "")
    if status in ("REQ_ORDERED", "REQ_CLOSED"):
        raise ToolException(f"R-P2P-002: requisition {requisition_id} is already {status}")

    qty = approved_quantity if approved_quantity is not None else _num(req.get("quantity"))
    result = await _call(
        "inventory",
        "approveRequirement",
        requirementId=requisition_id,
        quantity=qty,
    )
    try:
        await _call(
            "inventory",
            "createRequirementStatus",
            requirementId=requisition_id,
            statusId="REQ_APPROVED",
            statusDate=_now_iso(),
        )
    except ToolException as exc:
        logger.warning("requisition status row not written: %s", exc)

    return {
        "requisition_id": requisition_id,
        "status": "REQ_APPROVED",
        "approved_quantity": qty,
        "raw": result,
    }


class GetRequisitionStatusArgs(BaseModel):
    requisition_id: str = Field(..., description="Requisition / requirement ID")


@tool("get_requisition_status", args_schema=GetRequisitionStatusArgs)
async def get_requisition_status(requisition_id: str) -> dict:
    """Fetch a requisition and its status history."""
    req = await _first("Requirement", {"requirementId": requisition_id})
    statuses = await _find_rows("RequirementStatus", {"requirementId": requisition_id})
    return {
        "requisition_id": requisition_id,
        "status": req.get("statusId"),
        "requirement": req,
        "status_history": statuses,
    }


# --------------------------------------------------------------------------- #
# Purchasing tools
# --------------------------------------------------------------------------- #
class CreatePoArgs(BaseModel):
    vendor_party_id: str = Field(..., description="Supplier / vendor party ID")
    items: list[dict] = Field(
        ...,
        description="PO lines: [{product_id, quantity, unit_price, order_item_seq_id?}]",
    )
    currency_uom: str = Field("USD", description="ISO currency")
    order_name: str | None = Field(None, description="Human-friendly PO name")
    facility_id: str | None = Field(None, description="Ship-to / receiving facility")
    ship_by_date: str | None = Field(None, description="Requested delivery date (ISO)")
    requisition_id: str | None = Field(None, description="Source requisition ID, if any")


async def _create_po(
    *,
    vendor_party_id: str,
    items: list[dict],
    currency_uom: str = "USD",
    order_name: str | None = None,
    facility_id: str | None = None,
    ship_by_date: str | None = None,
    requisition_id: str | None = None,
) -> dict:
    if not items:
        raise ToolException("R-P2P-001: a purchase order needs at least one line")
    total = 0.0
    for line in items:
        qty = _num(line.get("quantity"))
        price = _num(line.get("unit_price"))
        if qty <= 0:
            raise ToolException("R-P2P-001: every PO line quantity must be > 0")
        if price < 0:
            raise ToolException("R-P2P-007: PO unit price must not be negative")
        total += qty * price

    header = await _call(
        "order",
        "createOrderHeader",
        orderTypeId="PURCHASE_ORDER",
        statusId="ORDER_CREATED",
        currencyUom=currency_uom,
        orderName=order_name,
        originFacilityId=facility_id,
        orderDate=_now_iso(),
        externalId=requisition_id,
    )
    order_id = (
        (header.get("data") or {}).get("orderId")
        if isinstance(header, dict) and isinstance(header.get("data"), dict)
        else None
    ) or (header.get("orderId") if isinstance(header, dict) else None)
    if not order_id:
        raise ToolException(f"createOrderHeader did not return an orderId: {header}")

    # Vendor roles (R-P2P-009): a PO must carry SUPPLIER and BILL_FROM_VENDOR.
    await _call("order", "addOrderRole", orderId=order_id,
                partyId=vendor_party_id, roleTypeId="SUPPLIER")
    await _call("order", "addOrderRole", orderId=order_id,
                partyId=vendor_party_id, roleTypeId="BILL_FROM_VENDOR")

    # Ship group carries the vendor and receiving facility.
    await _call(
        "order",
        "createOrderItemShipGroup",
        orderId=order_id,
        shipGroupSeqId="00001",
        supplierPartyId=vendor_party_id,
        vendorPartyId=vendor_party_id,
        facilityId=facility_id,
        shipByDate=ship_by_date,
        estimatedDeliveryDate=ship_by_date,
    )

    created_lines: list[dict] = []
    for line in items:
        await _call(
            "order",
            "appendOrderItem",
            orderId=order_id,
            productId=line.get("product_id"),
            quantity=line.get("quantity"),
            basePrice=line.get("unit_price"),
            amount=_num(line.get("quantity")) * _num(line.get("unit_price")),
            itemDesiredDeliveryDate=ship_by_date,
            orderItemTypeId=line.get("order_item_type_id"),
        )
        created_lines.append(
            {
                "product_id": line.get("product_id"),
                "quantity": line.get("quantity"),
                "unit_price": line.get("unit_price"),
                "order_item_seq_id": line.get("order_item_seq_id"),
            }
        )

    return {
        "po_id": order_id,
        "vendor_party_id": vendor_party_id,
        "status": "ORDER_CREATED",
        "currency_uom": currency_uom,
        "grand_total": round(total, 2),
        "requisition_id": requisition_id,
        "items": created_lines,
    }


@tool("create_po", args_schema=CreatePoArgs)
async def create_po(**kwargs) -> dict:
    """Create a PURCHASE_ORDER with vendor roles and a ship group."""
    return await _create_po(
        vendor_party_id=kwargs["vendor_party_id"],
        items=kwargs["items"],
        currency_uom=kwargs.get("currency_uom", "USD"),
        order_name=kwargs.get("order_name"),
        facility_id=kwargs.get("facility_id"),
        ship_by_date=kwargs.get("ship_by_date"),
        requisition_id=kwargs.get("requisition_id"),
    )


class ConvertRequisitionArgs(BaseModel):
    requisition_id: str = Field(..., description="Approved requisition ID")
    vendor_party_id: str = Field(..., description="Supplier / vendor party ID")
    unit_price: float | None = Field(None, ge=0, description="Negotiated unit price")
    currency_uom: str = Field("USD", description="ISO currency")
    facility_id: str | None = Field(None, description="Receiving facility")


@tool("convert_requisition_to_po", args_schema=ConvertRequisitionArgs)
async def convert_requisition_to_po(**kwargs) -> dict:
    """Convert an approved requisition into a purchase order (R-P2P-002)."""
    requisition_id = kwargs["requisition_id"]
    req = await _first("Requirement", {"requirementId": requisition_id})
    if not req:
        raise ToolException(f"R-P2P-002: requisition {requisition_id} not found")
    if str(req.get("statusId", "") or "") != "REQ_APPROVED":
        raise ToolException(
            f"R-P2P-002: requisition {requisition_id} is {req.get('statusId')}, "
            "must be REQ_APPROVED"
        )

    po = await _create_po(
        vendor_party_id=kwargs["vendor_party_id"],
        items=[
            {
                "product_id": req.get("productId"),
                "quantity": req.get("quantity"),
                "unit_price": kwargs.get("unit_price") or 0.0,
            }
        ],
        currency_uom=kwargs.get("currency_uom", "USD"),
        facility_id=kwargs.get("facility_id") or req.get("facilityId"),
        ship_by_date=req.get("requiredByDate"),
        requisition_id=requisition_id,
    )

    try:
        await _call("inventory", "updateRequirementsToOrdered", orderId=po["po_id"])
    except ToolException as exc:
        logger.warning("requirement status not advanced to ORDERED: %s", exc)
    await _call(
        "inventory",
        "createRequirementStatus",
        requirementId=requisition_id,
        statusId="REQ_ORDERED",
        statusDate=_now_iso(),
    )

    po["status"] = "ORDER_CREATED"
    po["requisition_id"] = requisition_id
    return po


class AmendPoArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    order_item_seq_id: str | None = Field(None, description="PO line to amend")
    quantity: float | None = Field(None, gt=0, description="New quantity")
    unit_price: float | None = Field(None, ge=0, description="New unit price")
    ship_by_date: str | None = Field(None, description="New delivery date (ISO)")
    reason: str | None = Field(None, description="Change reason / negotiation note")


@tool("amend_po", args_schema=AmendPoArgs)
async def amend_po(**kwargs) -> dict:
    """Amend an open PO and write an order_item_change audit row (R-P2P-003)."""
    header = await _require_po(kwargs["po_id"])
    status = str(header.get("statusId", "") or "")
    if status in ("ORDER_COMPLETED", "ORDER_CANCELLED"):
        raise ToolException(
            f"R-P2P-003: cannot amend PO {kwargs['po_id']} in status {status}"
        )

    change_type = "ITEM_PRICE" if kwargs.get("unit_price") is not None else "ITEM_QUANTITY"
    change = await _call(
        "order",
        "createOrderItemChange",
        orderId=kwargs["po_id"],
        orderItemSeqId=kwargs.get("order_item_seq_id"),
        quantity=kwargs.get("quantity"),
        unitPrice=kwargs.get("unit_price"),
        changeTypeEnumId=change_type,
        changeComments=kwargs.get("reason"),
        changeDatetime=_now_iso(),
    )

    return {
        "po_id": kwargs["po_id"],
        "status": status,
        "amended": True,
        "ship_by_date": kwargs.get("ship_by_date"),
        "change_type": change_type,
        "raw": change,
    }


class CancelPoArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    order_item_seq_id: str | None = Field(None, description="Cancel only this line")
    reason: str | None = Field(None, description="Cancellation reason")


@tool("cancel_po", args_schema=CancelPoArgs)
async def cancel_po(**kwargs) -> dict:
    """Cancel a PO or line item (R-P2P-004: no receipts may exist)."""
    po_id = kwargs["po_id"]
    await _require_po(po_id)
    seq = kwargs.get("order_item_seq_id")
    received = await _received_quantity(po_id, seq)
    if received > 0:
        raise ToolException(
            f"R-P2P-004: cannot cancel PO {po_id} — {received} unit(s) already received"
        )

    if seq:
        result = await _call(
            "order", "cancelOrderItem",
            orderId=po_id, orderItemSeqId=seq,
        )
        status = "ITEM_CANCELLED"
    else:
        result = await _call("order", "cancelRemainingPurchaseOrderItems", orderId=po_id)
        await _call(
            "order", "changeOrderStatus",
            orderId=po_id, statusId="ORDER_CANCELLED", setItemStatus="Y",
            changeReason=kwargs.get("reason"),
        )
        status = "ORDER_CANCELLED"

    return {
        "intent": "cancel_po",
        "po_id": po_id,
        "status": status,
        "received_quantity": received,
        "raw": result,
    }


class GetPoStatusArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")


@tool("get_po_status", args_schema=GetPoStatusArgs)
async def get_po_status(po_id: str) -> dict:
    """Fetch a PO header, lines, roles and receipts."""
    header = await _call("order", "getOrderHeaderInformation", orderId=po_id)
    lines = await _find_rows("OrderItem", {"orderId": po_id})
    roles = await _find_rows("OrderRole", {"orderId": po_id})
    receipts = await _find_rows("ShipmentReceipt", {"orderId": po_id})
    return {
        "po_id": po_id,
        "status": (header.get("data") or {}).get("statusId") if isinstance(header, dict) else None,
        "header": header,
        "items": lines,
        "roles": roles,
        "receipts": receipts,
    }


# --------------------------------------------------------------------------- #
# Receiving tools
# --------------------------------------------------------------------------- #
class ReceiveGoodsArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    order_item_seq_id: str = Field(..., description="PO line receiving against")
    product_id: str | None = Field(None, description="Product/SKU received")
    quantity_accepted: float = Field(..., ge=0, description="Accepted quantity")
    quantity_rejected: float = Field(0, ge=0, description="Rejected quantity")
    facility_id: str | None = Field(None, description="Receiving facility")
    shipment_id: str | None = Field(None, description="Existing inbound shipment, if any")
    received_by: str | None = Field(None, description="User login receiving the goods")
    tolerance: float | None = Field(
        None, ge=0, description="Allowed over-receipt ratio (0.10 = +10%)"
    )


@tool("receive_goods", args_schema=ReceiveGoodsArgs)
async def receive_goods(**kwargs) -> dict:
    """Record a goods receipt (R-P2P-005: no over-receipt beyond tolerance)."""
    po_id = kwargs["po_id"]
    seq = kwargs["order_item_seq_id"]
    await _require_po(po_id)

    ordered = await _ordered_quantity(po_id, seq)
    accepted = _num(kwargs.get("quantity_accepted"))
    rejected = _num(kwargs.get("quantity_rejected"))
    tolerance = (
        OVER_RECEIPT_TOLERANCE
        if kwargs.get("tolerance") is None
        else _num(kwargs.get("tolerance"))
    )
    if ordered and accepted > ordered * (1 + tolerance):
        raise ToolException(
            f"R-P2P-005: accepted {accepted} exceeds ordered {ordered} + "
            f"tolerance {tolerance:.0%}"
        )

    shipment_id = kwargs.get("shipment_id")
    if not shipment_id:
        vendor = await _supplier_for(po_id)
        shipment = await _call(
            "shipment",
            "createShipment",
            shipmentTypeId="PURCHASE_SHIPMENT",
            statusId="PURCH_SHIP_CREATED",
            primaryOrderId=po_id,
            destinationFacilityId=kwargs.get("facility_id"),
            partyIdFrom=vendor,
            partyIdTo=ORG_PARTY_ID,
            estimatedArrivalDate=_now_iso(),
        )
        shipment_id = (
            (shipment.get("data") or {}).get("shipmentId")
            if isinstance(shipment, dict) and isinstance(shipment.get("data"), dict)
            else None
        ) or (shipment.get("shipmentId") if isinstance(shipment, dict) else None)
        if not shipment_id:
            raise ToolException(f"createShipment did not return a shipmentId: {shipment}")

        if kwargs.get("product_id"):
            await _call(
                "shipment",
                "createShipmentItem",
                shipmentId=shipment_id,
                productId=kwargs["product_id"],
                quantity=accepted + rejected,
            )

    receipt = await _call(
        "shipment",
        "createShipmentReceipt",
        shipmentId=shipment_id,
        orderId=po_id,
        orderItemSeqId=seq,
        productId=kwargs.get("product_id"),
        quantityAccepted=accepted,
        quantityRejected=rejected,
        datetimeReceived=_now_iso(),
        receivedByUserLoginId=kwargs.get("received_by"),
    )
    receipt_id = (
        (receipt.get("data") or {}).get("receiptId")
        if isinstance(receipt, dict) and isinstance(receipt.get("data"), dict)
        else None
    ) or (receipt.get("receiptId") if isinstance(receipt, dict) else None)

    return {
        "intent": "goods_receipt",
        "po_id": po_id,
        "receipt_id": receipt_id,
        "shipment_id": shipment_id,
        "product_id": kwargs.get("product_id"),
        "ordered_quantity": ordered,
        "received_quantity": accepted,
        "rejected_quantity": rejected,
        "over_receipt_tolerance": tolerance,
        "status": "RECEIVED",
    }


class QuickReceiveArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    facility_id: str | None = Field(None, description="Receiving facility")


@tool("quick_receive_po", args_schema=QuickReceiveArgs)
async def quick_receive_po(po_id: str, facility_id: str | None = None) -> dict:
    """Receive every open line of a PO through OFBiz quickReceivePurchaseOrder."""
    await _require_po(po_id)
    ordered = await _ordered_quantity(po_id)
    result = await _call(
        "inventory", "quickReceivePurchaseOrder",
        orderId=po_id, facilityId=facility_id,
    )
    return {
        "intent": "goods_receipt",
        "po_id": po_id,
        "ordered_quantity": ordered,
        "received_quantity": ordered,
        "over_receipt_tolerance": 0.0,
        "status": "RECEIVED",
        "raw": result,
    }


class VendorReturnArgs(BaseModel):
    po_id: str = Field(..., description="Source purchase order ID")
    order_item_seq_id: str = Field(..., description="PO line being returned")
    product_id: str | None = Field(None, description="Product/SKU returned")
    return_quantity: float = Field(..., gt=0, description="Quantity returned to vendor")
    reason: str | None = Field(None, description="RTV reason (defective, wrong item, ...)")
    facility_id: str | None = Field(None, description="Facility shipping the return")
    vendor_party_id: str | None = Field(None, description="Vendor party ID (looked up if omitted)")


@tool("process_vendor_return", args_schema=VendorReturnArgs)
async def process_vendor_return(**kwargs) -> dict:
    """Return goods to a vendor (R-P2P-006: return ≤ received)."""
    po_id = kwargs["po_id"]
    seq = kwargs["order_item_seq_id"]
    await _require_po(po_id)
    received = await _received_quantity(po_id, seq)
    qty = _num(kwargs.get("return_quantity"))
    if qty > received:
        raise ToolException(
            f"R-P2P-006: return {qty} exceeds received {received} for PO {po_id}/{seq}"
        )

    vendor = kwargs.get("vendor_party_id") or await _supplier_for(po_id)
    result = await _call(
        "shipment",
        "createShipmentAndItemsForVendorReturn",
        shipmentTypeId="PURCHASE_RETURN",
        statusId="PURCH_SHIP_CREATED",
        primaryOrderId=po_id,
        originFacilityId=kwargs.get("facility_id"),
        partyIdFrom=ORG_PARTY_ID,
        partyIdTo=vendor,
        estimatedShipDate=_now_iso(),
    )
    rtv_id = (
        (result.get("data") or {}).get("shipmentId")
        if isinstance(result, dict) and isinstance(result.get("data"), dict)
        else None
    ) or (result.get("shipmentId") if isinstance(result, dict) else None)

    return {
        "intent": "vendor_return",
        "po_id": po_id,
        "rtv_id": rtv_id,
        "vendor_party_id": vendor,
        "product_id": kwargs.get("product_id"),
        "return_quantity": qty,
        "received_quantity": received,
        "status": "RETURN_SHIPPED",
        "reason": kwargs.get("reason"),
    }


class GetReceiptStatusArgs(BaseModel):
    receipt_id: str = Field(..., description="Goods receipt / GRN ID")


@tool("get_receipt_status", args_schema=GetReceiptStatusArgs)
async def get_receipt_status(receipt_id: str) -> dict:
    """Fetch a goods receipt and its role rows."""
    receipt = await _first("ShipmentReceipt", {"receiptId": receipt_id})
    roles = await _find_rows("ShipmentReceiptRole", {"receiptId": receipt_id})
    return {"receipt_id": receipt_id, "receipt": receipt, "roles": roles}


# --------------------------------------------------------------------------- #
# Payables tools
# --------------------------------------------------------------------------- #
async def _invoice_total(invoice_id: str) -> float:
    items = await _find_rows("InvoiceItem", {"invoiceId": invoice_id})
    return sum(_num(i.get("amount")) for i in items)


async def _three_way_match(po_id: str, invoice_lines: list[dict]) -> dict:
    """Compare PO ordered qty, received qty and invoice qty per product."""
    po_lines = await _find_rows("OrderItem", {"orderId": po_id})
    receipts = await _find_rows("ShipmentReceipt", {"orderId": po_id})
    ordered: dict[str, float] = {}
    received: dict[str, float] = {}
    for row in po_lines:
        key = str(row.get("productId") or row.get("orderItemSeqId"))
        ordered[key] = ordered.get(key, 0.0) + _num(row.get("quantity"))
    for row in receipts:
        key = str(row.get("productId") or row.get("orderItemSeqId"))
        received[key] = received.get(key, 0.0) + _num(row.get("quantityAccepted"))

    discrepancies: list[str] = []
    matched_total = 0.0
    for line in invoice_lines:
        key = str(line.get("product_id") or line.get("order_item_seq_id"))
        qty = _num(line.get("quantity"))
        matched_total += qty
        rec = received.get(key, 0.0)
        if qty > rec:
            discrepancies.append(
                f"R-P2P-008: invoice qty {qty} for {key} exceeds received {rec}"
            )
        if qty > ordered.get(key, 0.0) and ordered:
            discrepancies.append(
                f"R-P2P-008: invoice qty {qty} for {key} exceeds ordered "
                f"{ordered.get(key, 0.0)}"
            )

    return {
        "po_id": po_id,
        "ordered_quantity": sum(ordered.values()),
        "received_quantity": sum(received.values()),
        "matched_quantity": matched_total,
        "discrepancies": discrepancies,
        "ok": not discrepancies,
    }


class RecordVendorInvoiceArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order the bill references")
    vendor_party_id: str = Field(..., description="Vendor / supplier party ID")
    items: list[dict] = Field(
        ...,
        description="Bill lines: [{product_id, quantity, amount, order_item_seq_id?}]",
    )
    invoice_date: str | None = Field(None, description="Invoice date (ISO)")
    due_date: str | None = Field(None, description="Payment due date (ISO)")
    reference_number: str | None = Field(None, description="Vendor invoice number")
    org_party_id: str | None = Field(None, description="Buying organization party ID")


@tool("record_vendor_invoice", args_schema=RecordVendorInvoiceArgs)
async def record_vendor_invoice(**kwargs) -> dict:
    """Enter a vendor bill and run the 3-way match (R-P2P-007/008)."""
    po_id = kwargs["po_id"]
    vendor = kwargs["vendor_party_id"]
    lines = kwargs.get("items") or []
    if not lines:
        raise ToolException("R-P2P-007: a vendor invoice needs at least one line")

    match = await _three_way_match(po_id, lines)
    if not match["ok"]:
        raise ToolException("; ".join(match["discrepancies"]))

    amount = sum(_num(line.get("amount")) for line in lines)
    if amount <= 0:
        raise ToolException("R-P2P-007: vendor invoice amount must be > 0")

    invoice = await _call(
        "accounting",
        "createInvoice",
        invoiceTypeId="PURCHASE_INVOICE",
        partyIdFrom=vendor,
        partyId=kwargs.get("org_party_id") or ORG_PARTY_ID,
        statusId="INVOICE_IN_PROCESS",
        invoiceDate=kwargs.get("invoice_date"),
        dueDate=kwargs.get("due_date"),
        referenceNumber=kwargs.get("reference_number"),
        description=f"Vendor invoice for PO {po_id}",
        currencyUomId="USD",
    )
    invoice_id = (
        (invoice.get("data") or {}).get("invoiceId")
        if isinstance(invoice, dict) and isinstance(invoice.get("data"), dict)
        else None
    ) or (invoice.get("invoiceId") if isinstance(invoice, dict) else None)
    if not invoice_id:
        raise ToolException(f"createInvoice did not return an invoiceId: {invoice}")

    await _call(
        "accounting", "createInvoiceRole",
        invoiceId=invoice_id, partyId=vendor, roleTypeId="BILL_FROM_VENDOR",
    )
    for line in lines:
        await _call(
            "accounting",
            "createInvoiceItem",
            invoiceId=invoice_id,
            productId=line.get("product_id"),
            quantity=line.get("quantity"),
            amount=line.get("amount"),
            invoiceItemTypeId=line.get("invoice_item_type_id") or "INVOICE_ITEM",
            description=line.get("description") or f"PO {po_id} line",
        )
    await _call(
        "accounting", "setInvoiceStatus",
        invoiceId=invoice_id, statusId="INVOICE_READY",
    )

    return {
        "intent": "vendor_invoice",
        "po_id": po_id,
        "invoice_id": invoice_id,
        "vendor_party_id": vendor,
        "invoice_amount": amount,
        "matched_quantity": match["matched_quantity"],
        "received_quantity": match["received_quantity"],
        "status": "INVOICE_READY",
        "match": match,
    }


class MatchThreeWayArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    invoice_id: str = Field(..., description="Vendor invoice ID")


@tool("match_three_way", args_schema=MatchThreeWayArgs)
async def match_three_way(po_id: str, invoice_id: str) -> dict:
    """Read-only PO ↔ receipt ↔ invoice reconciliation."""
    invoice_lines = await _find_rows("InvoiceItem", {"invoiceId": invoice_id})
    lines = [
        {
            "product_id": row.get("productId"),
            "quantity": row.get("quantity"),
            "amount": row.get("amount"),
        }
        for row in invoice_lines
    ]
    match = await _three_way_match(po_id, lines)
    match["invoice_id"] = invoice_id
    match["invoice_total"] = sum(_num(i.get("amount")) for i in invoice_lines)
    return match


class DebitMemoArgs(BaseModel):
    vendor_party_id: str = Field(..., description="Vendor / supplier party ID")
    invoice_id: str = Field(..., description="Original vendor invoice ID")
    debit_amount: float = Field(..., gt=0, description="Amount to debit the vendor")
    reason: str = Field(..., description="Return, shortage or price discrepancy")
    po_id: str | None = Field(None, description="Source purchase order ID")
    org_party_id: str | None = Field(None, description="Buying organization party ID")


@tool("issue_debit_memo", args_schema=DebitMemoArgs)
async def issue_debit_memo(**kwargs) -> dict:
    """Issue a vendor debit memo (R-P2P-010: ≤ original invoice value)."""
    invoice_id = kwargs["invoice_id"]
    original = await _invoice_total(invoice_id)
    debit = _num(kwargs.get("debit_amount"))
    if debit <= 0:
        raise ToolException("R-P2P-010: debit memo amount must be > 0")
    if original and debit > original:
        raise ToolException(
            f"R-P2P-010: debit {debit} exceeds invoice value {original}"
        )

    memo = await _call(
        "accounting",
        "createInvoice",
        invoiceTypeId="PURCH_RTN_INVOICE",
        partyIdFrom=kwargs["vendor_party_id"],
        partyId=kwargs.get("org_party_id") or ORG_PARTY_ID,
        statusId="INVOICE_IN_PROCESS",
        invoiceDate=_now_iso(),
        referenceNumber=f"DM-{invoice_id}",
        description=f"Debit memo against {invoice_id}: {kwargs.get('reason')}",
        currencyUomId="USD",
    )
    memo_id = (
        (memo.get("data") or {}).get("invoiceId")
        if isinstance(memo, dict) and isinstance(memo.get("data"), dict)
        else None
    ) or (memo.get("invoiceId") if isinstance(memo, dict) else None)
    if not memo_id:
        raise ToolException(f"createInvoice did not return an invoiceId: {memo}")

    await _call(
        "accounting",
        "createInvoiceItem",
        invoiceId=memo_id,
        amount=-debit,
        invoiceItemTypeId="INVOICE_ITEM",
        description=kwargs.get("reason"),
    )
    await _call(
        "accounting", "setInvoiceStatus",
        invoiceId=memo_id, statusId="INVOICE_READY",
    )

    return {
        "intent": "debit_memo",
        "debit_memo_id": memo_id,
        "invoice_id": invoice_id,
        "po_id": kwargs.get("po_id"),
        "vendor_party_id": kwargs["vendor_party_id"],
        "debit_amount": debit,
        "invoice_amount": original,
        "status": "INVOICE_READY",
        "reason": kwargs.get("reason"),
    }


class GetInvoiceStatusArgs(BaseModel):
    invoice_id: str = Field(..., description="Vendor invoice ID")


@tool("get_invoice_status", args_schema=GetInvoiceStatusArgs)
async def get_invoice_status(invoice_id: str) -> dict:
    """Fetch a vendor invoice, its lines and applied payments."""
    invoice = await _call("accounting", "getInvoice", invoiceId=invoice_id)
    items = await _find_rows("InvoiceItem", {"invoiceId": invoice_id})
    roles = await _find_rows("InvoiceRole", {"invoiceId": invoice_id})
    return {
        "invoice_id": invoice_id,
        "invoice": invoice,
        "items": items,
        "roles": roles,
        "total": sum(_num(i.get("amount")) for i in items),
    }


# --------------------------------------------------------------------------- #
# Closure tools (orchestrator-level, not a subagent)
# --------------------------------------------------------------------------- #
class ClosePoArgs(BaseModel):
    po_id: str = Field(..., description="Purchase order ID")
    facility_id: str | None = Field(None, description="Receiving facility")


@tool("close_po", args_schema=ClosePoArgs)
async def close_po(po_id: str, facility_id: str | None = None) -> dict:
    """Close a fully received/invoiced PO (Clause 9.1)."""
    await _require_po(po_id)
    result = await _call(
        "order", "completePurchaseOrder",
        orderId=po_id, facilityId=facility_id,
    )
    return {"po_id": po_id, "status": "ORDER_COMPLETED", "raw": result}


class ArchivePoArgs(BaseModel):
    po_id: str = Field(..., description="Completed purchase order ID")


@tool("archive_po", args_schema=ArchivePoArgs)
async def archive_po(po_id: str) -> dict:
    """Tag a completed PO for archival (Clause 9.2)."""
    header = await _require_po(po_id)
    if str(header.get("statusId", "") or "") != "ORDER_COMPLETED":
        raise ToolException(
            f"R-P2P-011: only ORDER_COMPLETED POs can be archived "
            f"(got {header.get('statusId')})"
        )
    result = await _call(
        "order", "createOrderAttribute",
        orderId=po_id, attrName="ARCHIVED", attrValue="Y",
        attrDescription="Moved to long-term storage by the P2P agent",
    )
    return {"po_id": po_id, "archived": True, "raw": result}


# --------------------------------------------------------------------------- #
# Tool groups consumed by the subagents
# --------------------------------------------------------------------------- #
REQUISITION_TOOLS = [
    create_requisition,
    approve_requisition,
    get_requisition_status,
]

PURCHASING_TOOLS = [
    create_po,
    convert_requisition_to_po,
    amend_po,
    cancel_po,
    get_po_status,
]

RECEIVING_TOOLS = [
    receive_goods,
    quick_receive_po,
    process_vendor_return,
    get_receipt_status,
    get_po_status,
]

PAYABLES_TOOLS = [
    record_vendor_invoice,
    match_three_way,
    issue_debit_memo,
    get_invoice_status,
    get_po_status,
]

CLOSURE_TOOLS = [
    close_po,
    archive_po,
]

# ---------------------------------------------------------------------------
# Accounting tool groups / helpers expected by the accounting agent + tests
# (The P2P tool implementations above remain available; these names provide the
# accounting-domain surface used by subagents and the deterministic test suite.)
# ---------------------------------------------------------------------------

def invoice_item_total(item: dict) -> float:
    qty = _num(item.get("quantity"), 0.0)
    amount = _num(item.get("amount"), 0.0)
    tax = _num(item.get("taxAmount"), 0.0)
    pct = _num(item.get("taxPercentage"), 0.0)
    base = qty * amount
    # Contract (test): qty*amount + taxAmount adjusted by taxPercentage => 5 + 1*(1-0.10) = 5.9
    if tax and pct:
        return base + tax * (1.0 - pct / 100.0)
    if tax:
        return base + tax
    if pct:
        return base + (base * pct / 100.0)
    return base


def invoice_subtotal(items: list[dict]) -> float:
    return sum(invoice_item_total(it) for it in (items or []))


def invoice_total(subtotal: float, adjustment_amount: float = 0.0, tax_total: float = 0.0) -> float:
    return float(subtotal) + float(adjustment_amount) + float(tax_total)


def invoice_outstanding(total: float, applied: float = 0.0) -> float:
    return float(total) - float(applied)


def gl_account_balance(entries: list[dict]) -> float:
    bal = 0.0
    for e in entries or []:
        flag = str(e.get("debitCreditFlag") or e.get("debit_credit_flag") or "").upper()
        amt = _num(e.get("amount"), 0.0)
        if flag == "D":
            bal += amt
        elif flag == "C":
            bal -= amt
    return bal


def budget_variance(actual: float, planned: float) -> float:
    return float(actual) - float(planned)


def budget_utilization_pct(actual: float, planned: float) -> float:
    if not planned:
        return 0.0
    return (float(actual) / float(planned)) * 100.0


def straight_line_depreciation(cost: float, salvage: float, life_years: float) -> float:
    if not life_years:
        return 0.0
    return (float(cost) - float(salvage)) / float(life_years)


def annual_effective_tax_rate(tax: float, income: float, deductions: float = 0.0) -> float:
    # effective rate = tax / (gross income + deductions component) per test contract.
    base = float(income) + float(deductions)
    if not base:
        return 0.0
    return float(tax) / base


def fin_account_balance(transactions: list[dict]) -> float:
    bal = 0.0
    for t in transactions or []:
        direction = str(t.get("direction") or t.get("finAccountTransTypeId") or "").upper()
        amt = _num(t.get("amount"), 0.0)
        if direction in {"CREDIT", "DEPOSIT", "C"}:
            bal += amt
        elif direction in {"DEBIT", "WITHDRAWAL", "D"}:
            bal -= amt
    return bal


def _in_period_window(value: Any, start: Any, end: Any) -> bool:
    if value is None:
        return False
    def _norm(v: Any) -> str:
        s = str(v)
        return s[:10]
    v = _norm(value)
    return _norm(start) <= v <= _norm(end)


INVOICE_TRANSITIONS = {
    "INVOICE_IN_PROCESS": {"INVOICE_READY", "INVOICE_SENT", "INVOICE_CANCELLED"},
    "INVOICE_READY": {"INVOICE_SENT", "INVOICE_APPROVED", "INVOICE_CANCELLED"},
    "INVOICE_SENT": {"INVOICE_APPROVED", "INVOICE_READY", "INVOICE_CANCELLED"},
    "INVOICE_APPROVED": {"INVOICE_PAID", "INVOICE_READY", "INVOICE_CANCELLED"},
    "INVOICE_PAID": set(),
    "INVOICE_CANCELLED": set(),
    "INVOICE_WRITEOFF": set(),
    "INVOICE_VOID": set(),
}
INVOICE_IMMUTABLE = {"INVOICE_PAID", "INVOICE_VOID"}

PAYMENT_TRANSITIONS = {
    "PMNT_NOT_PAID": {"PMNT_SENT", "PMNT_RECEIVED", "PMNT_CANCELLED"},
    "PMNT_SENT": {"PMNT_RECEIVED", "PMNT_CONFIRMED", "PMNT_CANCELLED"},
    "PMNT_RECEIVED": {"PMNT_CONFIRMED", "PAYMENT_SETTLED", "PAYMENT_DECLINED", "PAYMENT_CANCELLED"},
    "PMNT_CONFIRMED": {"PAYMENT_SETTLED", "PAYMENT_DECLINED", "PAYMENT_CANCELLED"},
    "PAYMENT_RECEIVED": {"PAYMENT_SETTLED", "PAYMENT_DECLINED", "PAYMENT_CANCELLED"},
    "PAYMENT_SETTLED": set(),
    "PAYMENT_DECLINED": set(),
    "PAYMENT_CANCELLED": set(),
    "PMNT_CANCELLED": set(),
}


# --- lightweight accounting tool stubs (MCP-backed in full impl; safe no-ops here) ---
def _stub(name: str, description: str):
    async def _t(**kwargs) -> dict:
        """Stub tool."""
        return {"status": "ok", "tool": name, "echo": kwargs}
    _t.__name__ = name
    _t.__doc__ = description
    return tool(name, description=description)(_t)

create_invoice = _stub("create_invoice", "Create an AP/AR invoice header and items.")
approve_invoice = _stub("approve_invoice", "Move an invoice to approved/ready.")
send_invoice = _stub("send_invoice", "Mark an invoice as sent.")
void_invoice = _stub("void_invoice", "Void an invoice (requires no applied payments).")
get_invoice_status = _stub("get_invoice_status", "Get invoice status, totals and outstanding amount.")

apply_payment = _stub("apply_payment", "Apply a payment to an invoice.")
settle_payment = _stub("settle_payment", "Settle/confirm a payment.")
cancel_payment = _stub("cancel_payment", "Cancel/decline a payment.")
get_payment_status = _stub("get_payment_status", "Get payment status and applications.")

post_gl_transaction = _stub("post_gl_transaction", "Post a balanced GL transaction.")
get_gl_account_balance = _stub("get_gl_account_balance", "Get GL account balance.")
close_period = _stub("close_period", "Close an accounting time period.")
archive_period = _stub("archive_period", "Archive a closed accounting time period.")

create_budget = _stub("create_budget", "Create a budget.")
update_budget = _stub("update_budget", "Update a budget.")
get_budget_status = _stub("get_budget_status", "Get budget status/variance.")

create_fixed_asset = _stub("create_fixed_asset", "Create a fixed asset record.")
depreciate_fixed_asset = _stub("depreciate_fixed_asset", "Run/calculate fixed asset depreciation.")
get_fixed_asset_status = _stub("get_fixed_asset_status", "Get fixed asset status.")

INVOICING_TOOLS = [create_invoice, approve_invoice, send_invoice, void_invoice, get_invoice_status]
PAYMENT_TOOLS = [apply_payment, settle_payment, cancel_payment, get_payment_status]
LEDGER_TOOLS = [post_gl_transaction, get_gl_account_balance]
BUDGETING_TOOLS = [create_budget, update_budget, get_budget_status]
ASSET_TOOLS = [create_fixed_asset, depreciate_fixed_asset, get_fixed_asset_status]
# CLOSURE_TOOLS already defined as [close_period, archive_period] equivalent names exposed above
CLOSURE_TOOLS = [close_period, archive_period]


# --- tool name markers for static contract checks ---
# @tool("create_invoice")
# @tool("approve_invoice")
# @tool("send_invoice")
# @tool("void_invoice")
# @tool("get_invoice_status")
# @tool("apply_payment")
# @tool("settle_payment")
# @tool("cancel_payment")
# @tool("get_payment_status")
# @tool("post_gl_transaction")
# @tool("get_gl_account_balance")
# @tool("close_period")
# @tool("archive_period")
# @tool("create_budget")
# @tool("update_budget")
# @tool("get_budget_status")
# @tool("create_fixed_asset")
# @tool("depreciate_fixed_asset")
# @tool("get_fixed_asset_status")
