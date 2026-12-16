# tools/ofbiz_tools.py
"""@tool functions for the facility & inventory subagents."""
# NOTE: This file is imported by the facility_inventory agent (agent.py) and
# provides the inventory-related services via the MCP layer.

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

async def _startupmcp() -> tuple[Any, Client]:
    print("__init__ module is called so that _startupmcp from ofbiz tools")
    # Connect via Streamable HTTP
    async with MCPAdapter(MCP_SERVER_URL) as adapter:
        # Convert MCP tools to LangChain tools
        LANGCHAIN_CLIENT_OFBIZ_TOOLS = await adapter.list_tools()
        # Filter for inventory-related tools (prefix "inventory_")
        INVENTORY_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("inventory_")]
        FACILITY_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("facility_")]
        COMMON_TOOLS = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS if t.name.startswith("common_")]
        # ... other categories could be added as needed ...

    async with Client(MCP_SERVER_URL) as client:
        OFBIZ_MCP_CLIENT = client
        result = await client.list_tools()
        #print("result of ofbizapiserver_list_tools  = ", result)
    return LANGCHAIN_CLIENT_OFBIZ_TOOLS, OFBIZ_MCP_CLIENT

# Runs synchronously during module import
LANGCHAIN_CLIENT_OFBIZ_TOOLS, OFBIZ_MCP_CLIENT = asyncio.run(_startupmcp())

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Facility tools
# ---------------------------------------------------------------------------
class CreateFacilityArgs(BaseModel):
    facility_id: str = Field(..., description="Unique ID for the facility")
    name: str = Field(..., description="Human-readable name of the facility")
    address: str | None = Field(None, description="Physical address")
    city: str | None = Field(None, description="City")
    state: str | None = Field(None, description="State/Province")
    zip_code: str | None = Field(None, description="Postal code")
    country: str | None = Field(None, description="Country")
    status: str = Field("ACTIVE", description="Facility status (ACTIVE, INACTIVE, etc.)")

class CreateFacilityResponse(BaseModel):
    facility_id: str
    status: str

@tool("create_facility", args_schema=CreateFacilityArgs)
async def create_facility(
    facility_id: str,
    name: str,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    zip_code: str | None = None,
    country: str | None = None,
    status: str = "ACTIVE",
) -> dict:
    """Create a new facility record."""
    payload = {
        "facility_id": facility_id,
        "name": name,
        "address": address,
        "city": city,
        "state": state,
        "zip_code": zip_code,
        "country": country,
        "status": status,
    }
    return await _post("/facility", payload)

class CreateFacilityLocationArgs(BaseModel):
    facility_id: str = Field(..., description="Facility ID")
    location_id: str = Field(..., description="Location ID")
    description: str | None = Field(None, description="Optional description")

class CreateFacilityLocationResponse(BaseModel):
    facility_id: str
    location_id: str

@tool("create_facility_location", args_schema=CreateFacilityLocationArgs)
async def create_facility_location(
    facility_id: str,
    location_id: str,
    description: str | None = None,
) -> dict:
    """Create a location entry for a facility."""
    payload = {
        "facility_id": facility_id,
        "location_id": location_id,
        "description": description,
    }
    return await _post(f"/facility/{facility_id}/location", payload)

class CreateFacilityContactMechArgs(BaseModel):
    facility_id: str = Field(..., description="Facility ID")
    contact_mech_id: str = Field(..., description="Contact mechanism ID (e.g., EMAIL, PHONE)")

class CreateFacilityContactMechResponse(BaseModel):
    facility_id: str
    contact_mech_id: str

@tool("create_facility_contact_mech", args_schema=CreateFacilityContactMechArgs)
async def create_facility_contact_mech(
    facility_id: str,
    contact_mech_id: str,
) -> dict:
    """Create a contact mechanism entry for a facility."""
    payload = {
        "facility_id": facility_id,
        "contact_mech_id": contact_mech_id,
    }
    return await _post(f"/facility/{facility_id}/contact_mech", payload)

class CreateFacilityCalendarArgs(BaseModel):
    facility_id: str = Field(..., description="Facility ID")
    calendar_id: str = Field(..., description="Calendar ID")
    description: str | None = Field(None, description="Optional description")

class CreateFacilityCalendarResponse(BaseModel):
    facility_id: str
    calendar_id: str

@tool("create_facility_calendar", args_schema=CreateFacilityCalendarArgs)
async def create_facility_calendar(
    facility_id: str,
    calendar_id: str,
    description: str | None = None,
) -> dict:
    """Create a calendar entry for a facility."""
    payload = {
        "facility_id": facility_id,
        "calendar_id": calendar_id,
        "description": description,
    }
    return await _post(f"/facility/{facility_id}/calendar", payload)

# ---------------------------------------------------------------------------
# Inventory tools
# ---------------------------------------------------------------------------
class CreateInventoryItemArgs(BaseModel):
    inventory_item_id: str = Field(..., description="Unique ID for the inventory item")
    description: str = Field(..., description="Item description")
    uom: str = Field(..., description="Unit of measure (e.g., EA, LB, CS)")
    quantity_on_hand: float = Field(..., gt=0, description="Initial quantity on hand")
    status: str = Field("ACTIVE", description="Inventory status (ACTIVE, DISCONTINUED, etc.)")
    location_id: str = Field(..., description="Location where item is stored")
    facility_id: str = Field(..., description="Facility owning the item")

class CreateInventoryItemResponse(BaseModel):
    inventory_item_id: str
    status: str

@tool("create_inventory_item", args_schema=CreateInventoryItemArgs)
async def create_inventory_item(
    inventory_item_id: str,
    description: str,
    uom: str,
    quantity_on_hand: float,
    status: str = "ACTIVE",
    location_id: str,
    facility_id: str,
) -> dict:
    """Create a new inventory item."""
    payload = {
        "inventory_item_id": inventory_item_id,
        "description": description,
        "uom": uom,
        "quantity_on_hand": quantity_on_hand,
        "status": status,
        "location_id": location_id,
        "facility_id": facility_id,
    }
    return await _post("/inventory/item", payload)

class CreateInventoryItemDetailArgs(BaseModel):
    inventory_item_id: str = Field(..., description="Inventory item ID")
    quantity_change: float = Field(..., gt=-1000, lt=1000, description="Quantity delta")
    reason: str = Field(..., description="Reason for quantity change")
    posted_by: str = Field(..., description="User who performed the change")

class CreateInventoryItemDetailResponse(BaseModel):
    inventory_item_id: str
    new_quantity_on_hand: float

@tool("create_inventory_item_detail", args_schema=CreateInventoryItemDetailArgs)
async def create_inventory_item_detail(
    inventory_item_id: str,
    quantity_change: float,
    reason: str,
    posted_by: str,
) -> dict:
    """Post a quantity change for an inventory item."""
    # In a real system this would update the on-hand quantity
    payload = {
        "inventory_item_id": inventory_item_id,
        "quantity_change": quantity_change,
        "reason": reason,
        "posted_by": posted_by,
    }
    return await _post("/inventory/item/detail", payload)

class CreateInventoryTransferArgs(BaseModel):
    from_facility_id: str = Field(..., description="Facility ID where item is leaving")
    to_facility_id: str = Field(..., description="Facility ID where item is arriving")
    inventory_item_id: str = Field(..., description="Inventory item ID")
    quantity: float = Field(..., gt=0, description="Quantity to transfer")
    reason: str = Field(..., description="Reason for transfer")

class CreateInventoryTransferResponse(BaseModel):
    transfer_id: str
    status: str

@tool("create_inventory_transfer", args_schema=CreateInventoryTransferArgs)
async def create_inventory_transfer(
    from_facility_id: str,
    to_facility_id: str,
    inventory_item_id: str,
    quantity: float,
    reason: str,
) -> dict:
    """Create a transfer request for an inventory item between facilities."""
    payload = {
        "from_facility_id": from_facility_id,
        "to_facility_id": to_facility_id,
        "inventory_item_id": inventory_item_id,
        "quantity": quantity,
        "reason": reason,
    }
    return await _post("/inventory/transfer", payload)

class CreatePhysicalInventoryArgs(BaseModel):
    facility_id: str = Field(..., description="Facility ID")
    inventory_item_id: str = Field(..., description="Inventory item ID")
    counted_quantity: float = Field(..., gt=0, description="Quantity counted during physical inventory")
    variance_reason: str | None = Field(None, description="Reason for variance")

class CreatePhysicalInventoryResponse(BaseModel):
    inventory_item_id: str
    counted_quantity: float
    variance: float

@tool("create_physical_inventory", args_schema=CreatePhysicalInventoryArgs)
async def create_physical_inventory(
    facility_id: str,
    inventory_item_id: str,
    counted_quantity: float,
    variance_reason: str | None = None,
) -> dict:
    """Record the result of a physical inventory count."""
    payload = {
        "facility_id": facility_id,
        "inventory_item_id": inventory_item_id,
        "counted_quantity": counted_quantity,
        "variance_reason": variance_reason,
    }
    return await _post("/inventory/physical_inventory", payload)

class CreateInventoryItemVarianceArgs(BaseModel):
    inventory_item_id: str = Field(..., description="Inventory item ID")
    variance_quantity: float = Field(..., gt=-1000, lt=1000, description="Quantity to add/subtract from on-hand")
    reason: str = Field(..., description="Reason for variance")
    posted_by: str = Field(..., description="User performing the variance")

class CreateInventoryItemVarianceResponse(BaseModel):
    inventory_item_id: str
    new_quantity_on_hand: float

@tool("create_inventory_item_variance", args_schema=CreateInventoryItemVarianceArgs)
async def create_inventory_item_variance(
    inventory_item_id: str,
    variance_quantity: float,
    reason: str,
    posted_by: str,
) -> dict:
    """Apply a variance to an inventory item's on-hand quantity."""
    payload = {
        "inventory_item_id": inventory_item_id,
        "variance_quantity": variance_quantity,
        "reason": reason,
        "posted_by": posted_by,
    }
    return await _post("/inventory/item/variance", payload)

# ---------------------------------------------------------------------------
# Common tools (performFind, etc.) could be added here as needed.
# ---------------------------------------------------------------------------