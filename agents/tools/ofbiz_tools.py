# tools/ofbiz_tools.py
"""
@tool functions for the O2C subagents.

Every tool:
  • accepts a Pydantic-validated signature (LLM-friendly)
  • returns a JSON-serialisable dict with {"ok": True/False, ...}
  • raises ToolException on hard failures so the agent can react
"""
from __future__ import annotations

import os
from typing import Any

import httpx
from langchain_core.tools import tool, ToolException
from pydantic import BaseModel, Field
from langchain.mcp import MCPAdapter
from fastmcp import Client
from langchain_core.tools import BaseTool
import asyncio


OFBIZ_BASE_URL = os.getenv("OFBIZ_BASE_URL", "https://localhost:8443/rest")
OFBIZ_API_KEY = os.getenv("OFBIZ_API_KEY", "")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8088/mcp")
TIMEOUT = httpx.Timeout(15.0)

LANGCHAIN_CLIENT_OFBIZ_TOOLS = Any
OFBIZ_MCP_CLIENT = Any

async def _startupmcp() -> [Any , Client ]:
    print("__init__ module is called so that _startupmcp from ofbiz tools")
     # Connect via Streamable HTTP
    async with MCPAdapter(MCP_SERVER_URL) as adapter:
        # Convert MCP tools to LangChain tools  
        LANGCHAIN_CLIENT_OFBIZ_TOOLS = await adapter.list_tools()     
        # Filter for tools from the "order" namespace
        ACCOUTING_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("accounting_")]  
        CATALOG_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("catalog_")]  
        COMMON_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("common_")]  
        CONTENT_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("content_")]  
        HUMANRES_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("humernres_")]  
        INVENTORY_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("inventory_")]  
        MANUFATURING_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("manufaturing_")]  
        MARKETING_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("marketing_")]  
        ORDER_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("order_")]
        PARTY_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("party_")]   
        SHIPMENT_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("shipment_")]
        SYSTEM_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("system_")]
        WORKEFFORT_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("workeffort_")]
        LANGCHAIN_CLIENT_OFBIZ_TOOLS = {
                    "accounting" : ACCOUTING_TOOLS,
                    "catalog" : CATALOG_TOOLS,
                    "common" : COMMON_TOOLS,
                    "content" :  CONTENT_TOOLS,
                    "humanres" :  HUMANRES_TOOLS,
                    "inventory" :  INVENTORY_TOOLS,
                    "manufacturing" :  MANUFATURING_TOOLS,
                    "marketing" :  MARKETING_TOOLS,
                    "order" :  ORDER_TOOLS,
                    "party" :  PARTY_TOOLS,
                    "shipment" :  SHIPMENT_TOOLS,
                    "system" :  SYSTEM_TOOLS,
                    "workeffort" :  WORKEFFORT_TOOLS,
            }
    async with Client(MCP_SERVER_URL) as client:
        OFBIZ_MCP_CLIENT = client
        result = await client.list_tools()
        #print("result of ofbizapiserver_list_tools  = ", result)
    return LANGCHAIN_CLIENT_OFBIZ_TOOLS,OFBIZ_MCP_CLIENT

# Runs synchronously during module import
LANGCHAIN_CLIENT_OFBIZ_TOOLS, OFBIZ_MCP_CLIENT= asyncio.run(_startupmcp())

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=OFBIZ_BASE_URL,
        headers={"Authorization": f"Bearer {OFBIZ_API_KEY}"},
        timeout=TIMEOUT,
    )

async def _get(path: str, params: dict[str, Any] | None = None) -> dict:
    async with _client() as c:
        r = await c.get(path, params=params)
    if r.status_code >= 400:
        raise ToolException(f"OFBiz GET {path} failed: {r.status_code} {r.text[:200]}")
    return r.json()

async def _post(path: str, body: dict[str, Any]) -> dict:
    async with _client() as c:
        r = await c.post(path, json=body)
    if r.status_code >= 400:
        raise ToolException(f"OFBiz POST {path} failed: {r.status_code} {r.text[:200]}")
    return r.json()


# --------------------------------------------------------------------------- #
#  Quote tools 
# --------------------------------------------------------------------------- #
class CreateQuoteArgs(BaseModel):
    party_id: str = Field(..., description="Customer party_id, e.g. 'CUST-1001'")
    currency_uom_id: str = Field("USD", description="ISO currency")
    items: list[dict] = Field(
        ...,
        description="Line items: [{product_id, quantity, quote_unit_price}]",
    )
    terms: dict | None = Field(None, description="Optional payment terms")


@tool("create_quote", args_schema=CreateQuoteArgs)
async def create_quote(
    party_id: str,
    currency_uom_id: str = "USD",
    items: list[dict] | None = None,
    terms: dict | None = None,
) -> dict:
    """Create a new sales quote (estimate) for a customer. Returns quote_id."""
    if not items:
        raise ToolException("items is required and must be non-empty (R-ORD-001)")
    for it in items:
        if it.get("quantity", 0) <= 0:
            raise ToolException("each quantity must be > 0 (R-ORD-001)")
    return await _post(
        "/quotes",
        {"party_id": party_id, "currency_uom_id": currency_uom_id,
         "items": items, "terms": terms or {}},
    )


class GetQuoteStatusArgs(BaseModel):
    quote_id: str = Field(..., description="Quote ID, e.g. 'Q-2026-0007'")


@tool("get_quote_status", args_schema=GetQuoteStatusArgs)
async def get_quote_status(quote_id: str) -> dict:
    """Fetch a quote's current status and line items."""
    return await _get(f"/quotes/{quote_id}")


class ConvertQuoteArgs(BaseModel):
    quote_id: str = Field(..., description="Quote ID to convert")


@tool("convert_quote_to_order", args_schema=ConvertQuoteArgs)
async def convert_quote_to_order(quote_id: str) -> dict:
    """
    Convert a QUOTE_FINALIZED quote to a SALES_ORDER (R-ORD-007).
    Fails if the quote is not finalized.
    """
    q = await _get(f"/quotes/{quote_id}")
    if q.get("status_id") != "QUOTE_FINALIZED":
        raise ToolException(
            f"R-ORD-007: quote {quote_id} is {q.get('status_id')}, "
            "must be QUOTE_FINALIZED"
        )
    return await _post(f"/quotes/{quote_id}/convert", {})


QUOTE_TOOLS = [create_quote, get_quote_status, convert_quote_to_order]


# --------------------------------------------------------------------------- #
# Fulfilment tools
# --------------------------------------------------------------------------- #
class GetOrderStatusArgs(BaseModel):
    order_id: str = Field(..., description="Order ID, e.g. 'SO-2026-00001'")


@tool("get_order_status", args_schema=GetOrderStatusArgs)
async def get_order_status(order_id: str) -> dict:
    """Fetch order_header status, items, and ship groups."""
    return await _get(f"/orders/{order_id}")


class GetShipmentStatusArgs(BaseModel):
    order_id: str = Field(..., description="Order ID to trace")


@tool("get_shipment_status", args_schema=GetShipmentStatusArgs)
async def get_shipment_status(order_id: str) -> dict:
    """Return shipments and ItemIssuance rows for an order (tracking, carrier)."""
    return await _get(f"/orders/{order_id}/shipments")


class AllocateInventoryArgs(BaseModel):
    order_id: str = Field(...)
    order_item_seq_id: str = Field(..., description="e.g. '00001'")
    ship_group_seq_id: str = Field(..., description="e.g. '00001'")
    inventory_item_id: str = Field(...)
    quantity: float = Field(..., gt=0)


@tool("allocate_inventory", args_schema=AllocateInventoryArgs)
async def allocate_inventory(**kwargs) -> dict:
    """
    Reserve stock for an order line (Skill 7.1).
    Requires an existing ship group (R-ORD-002).
    """
    return await _post("/inventory/reservations", kwargs)


class CreatePicklistArgs(BaseModel):
    order_ids: list[str] = Field(..., description="Orders to include in this picklist")
    facility_id: str = Field("FAC-MAIN")


@tool("create_picklist", args_schema=CreatePicklistArgs)
async def create_picklist(order_ids: list[str], facility_id: str = "FAC-MAIN") -> dict:
    """Generate a picklist PDF for one or more orders (Skill 7.2)."""
    return await _post("/facility/picklists", {"order_ids": order_ids,
                                              "facility_id": facility_id})


class PicklistIdArgs(BaseModel):
    picklist_id: str = Field(...)


@tool("confirm_picking", args_schema=PicklistIdArgs)
async def confirm_picking(picklist_id: str) -> dict:
    """Mark a picklist as picked (Skill 7.3)."""
    return await _post(f"/facility/picklists/{picklist_id}/confirm", {})


class CreatePackslipArgs(BaseModel):
    shipment_id: str = Field(...)
    package_weight_kg: float | None = Field(None, ge=0)


@tool("create_packslip", args_schema=CreatePackslipArgs)
async def create_packslip(shipment_id: str, package_weight_kg: float | None = None) -> dict:
    """Generate a pack slip and shipping label (Skill 7.4)."""
    return await _post(f"/shipments/{shipment_id}/packslip",
                       {"package_weight_kg": package_weight_kg})


class ShipOrderArgs(BaseModel):
    order_id: str = Field(...)
    shipment_id: str = Field(...)
    carrier: str = Field("UPS", description="UPS | FedEx | DHL | USPS")


@tool("ship_order", args_schema=ShipOrderArgs)
async def ship_order(order_id: str, shipment_id: str, carrier: str = "UPS") -> dict:
    """
    Confirm shipment with the carrier, create ItemIssuance rows,
    reduce inventory, and advance order status (Skill 7.5).
    """
    return await _post(f"/orders/{order_id}/ship",
                       {"shipment_id": shipment_id, "carrier": carrier})


FULFILMENT_TOOLS = [
    get_order_status, get_shipment_status,
    allocate_inventory, create_picklist, confirm_picking,
    create_packslip, ship_order,
]


# --------------------------------------------------------------------------- #
# Finance tools
# --------------------------------------------------------------------------- #
class GetInvoiceArgs(BaseModel):
    invoice_id: str = Field(...)


@tool("get_invoice_status", args_schema=GetInvoiceArgs)
async def get_invoice_status(invoice_id: str) -> dict:
    """Fetch invoice + applied payments + outstanding balance (F-3)."""
    return await _get(f"/invoices/{invoice_id}")


class GenerateInvoiceArgs(BaseModel):
    order_id: str = Field(...)


@tool("generate_invoice", args_schema=GenerateInvoiceArgs)
async def generate_invoice(order_id: str) -> dict:
    """Generate a SALES_INVOICE for shipped order lines (Skill 8.1)."""
    return await _post(f"/orders/{order_id}/invoices", {})


class ProcessReturnArgs(BaseModel):
    order_id: str = Field(...)
    order_item_seq_id: str = Field(...)
    return_quantity: float = Field(..., gt=0)
    return_reason_id: str = Field("DEFECTIVE")
    return_type_id: str = Field("REFUND", description="REFUND | STORE_CREDIT | REPLACEMENT")


@tool("process_return", args_schema=ProcessReturnArgs)
async def process_return(**kwargs) -> dict:
    """Create an RMA (Skill 8.2). Enforces R-ORD-004 via server-side check."""
    return await _post("/returns", kwargs)


class IssueCreditMemoArgs(BaseModel):
    return_id: str = Field(...)


@tool("issue_credit_memo", args_schema=IssueCreditMemoArgs)
async def issue_credit_memo(return_id: str) -> dict:
    """Issue a credit memo / refund for a received return (Skill 8.3)."""
    return await _post(f"/returns/{return_id}/credit", {})

# Connect via Streamable HTTP
    async with MCPAdapter("http://localhost:8000/mcp") as adapter:
        # Convert MCP tools to LangChain tools
        tools = await adapter.list_tools()
        

FINANCE_TOOLS = [
    get_invoice_status, generate_invoice,
    process_return, issue_credit_memo,
]