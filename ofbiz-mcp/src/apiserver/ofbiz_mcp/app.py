"""The single FastMCP server instance that every tool module registers against."""

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

accounting_mcp = FastMCP(
    "ofbiz-accounting",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP accounting data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

catalog_mcp = FastMCP(
    "ofbiz-catalog",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP catalog data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

common_mcp = FastMCP(
    "ofbiz-common",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP common data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

content_mcp = FastMCP(
    "ofbiz-content",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP content data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

humanres_mcp = FastMCP(
    "ofbiz-humanres",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP humanres data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

inventory_mcp = FastMCP(
    "ofbiz-inventory",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP inventory data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

manufacturing_mcp = FastMCP(
    "ofbiz-manufacturing",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP manufacturing data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

marketing_mcp = FastMCP(
    "ofbiz-marketing",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP marketing data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

order_mcp = FastMCP(
    "ofbiz-order",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP order data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

party_mcp = FastMCP(
    "ofbiz-party",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP party data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

shipment_mcp = FastMCP(
    "ofbiz-shipment",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP shipment data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)


system_mcp = FastMCP(
    "ofbiz-system",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP system data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

workeffort_mcp = FastMCP(
    "ofbiz-workeffort",
    instructions=(
        "Each tool runs the Apache OFBiz service of the same name. "
        "Pass only the parameters you need; omitted parameters are not sent. "
        "Many services create, change or delete ERP workeffort data, so confirm with the "
        "user before calling one that does."
    ),
    # Unexpected exceptions are hidden from clients; ToolError text still reaches them.
    mask_error_details=True,
    on_duplicate="error",
)

__all__ = ["mcp", "ToolError"]
