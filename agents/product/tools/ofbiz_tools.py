# tools/ofbiz_tools.py
"""High-level product tools for the OFBiz domain subagents.

Every tool:
  - accepts a Pydantic-validated signature (LLM-friendly)
  - returns a JSON-serialisable dict
  - raises ``ToolException`` on a hard failure or an R-PROD guard-rail breach
  - talks to the OFBiz MCP server over Streamable HTTP, one mount per domain

The MCP server exposes one FastMCP app per OFBiz domain at
``<MCP_BASE_URL>/mcp/<domain>`` (see ``ofbiz-mcp/src/apiserver/server.py``).
Every product write goes to ``/mcp/catalog`` (the generated server has no
``product`` mount); read-only lookups go through ``/mcp/common`` ``performFind``
(``docdev/product_domain.md``).

The domain document (``docdev/product_domain.md``) is a table catalogue only, so
the R-PROD structural invariants are derived from OFBiz entity semantics and
are all ``TODO-REVIEW`` (see ``skills/_shared/02-guard-rails.md``).

Notable catalogue facts and substitutions (documented in
``skills/assets/product-domain.md`` and ``GENERATION_REPORT.md``):

  - The ``product`` table has **no** ``status_id`` column and the catalogue has
    no ``product_status`` table. Product lifecycle status is therefore derived
    from ``product_attribute`` markers (``PRODUCT_STATUS``, ``DISCONTINUED=Y``,
    ``ARCHIVED=Y``) plus the ``sales_discontinuation_date`` column. This mirrors
    the party closure marker pattern and is ``TODO-REVIEW``.
  - ``product_promo`` has no date columns; the from/thru window lives on
    ``product_promo_code``. R-PROD-003 is enforced on ``product_price_rule``,
    ``product_promo_code`` and any explicit promo window supplied to the tool.
  - A-2: ``createProductGlAccount`` is documented for the product domain but the
    tool and ``verify()`` reject the write with a pointer to the accounting
    agent (R-PROD-005). There is no ``ledger`` route and no cross-domain write.
  - A-3: a re-price or average-cost change larger than ``PROD_PRICE_TOLERANCE``
    of the previous value needs explicit confirmation
    (``confirm_price_change=true``).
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

# A-3 re-pricing / average-cost variance guard-rail (TODO-REVIEW).
PROD_PRICE_TOLERANCE = float(os.getenv("PROD_PRICE_TOLERANCE", "0.20"))

# --------------------------------------------------------------------------- #
# Product lifecycle statuses - TODO-REVIEW (no status catalogue in the domain
# doc and no product.status_id column; status is derived from attributes).
# --------------------------------------------------------------------------- #
PRODUCT_STATUSES = (
    "PROD_ENABLED",
    "PROD_DISCONTINUED",
    "PROD_ARCHIVED",
)

PRODUCT_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "PRODUCT_TERMINAL_STATUSES",
        "PROD_DISCONTINUED,PROD_ARCHIVED",
    ).split(",")
    if s.strip()
}

STATUS_ATTR = "PRODUCT_STATUS"
DISCONTINUED_ATTR = "DISCONTINUED"
ARCHIVED_ATTR = "ARCHIVED"

# R-PROD-002: these price types must never be negative. TODO-REVIEW.
NON_NEGATIVE_PRICE_TYPES = {"PURCHASE", "AVERAGE_COST"}

# Defaults. TODO-REVIEW: no default catalogue values are stated by the doc.
DEFAULT_CURRENCY = os.getenv("PROD_DEFAULT_CURRENCY", "USD")
DEFAULT_PRICE_PURPOSE = os.getenv("PROD_DEFAULT_PRICE_PURPOSE", "PURCHASE")
DEFAULT_STORE_GROUP = os.getenv("PROD_DEFAULT_STORE_GROUP", "_NA_")
DEFAULT_AVG_COST_TYPE = os.getenv("PROD_DEFAULT_AVG_COST_TYPE", "AVERAGE_COST")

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
    rule: str = "R-PROD-003",
) -> None:
    """R-PROD-003: from_date must be earlier than thru_date when both are set."""
    start = _to_dt(from_date)
    end = _to_dt(thru_date)
    if start is not None and end is not None and start >= end:
        raise ToolException(
            f"{rule}: from_date ({from_date}) must be earlier than "
            f"thru_date ({thru_date})"
        )


def _exceeds_tolerance(previous: Any, new: Any) -> bool:
    """A-3: true when a change is larger than PROD_PRICE_TOLERANCE."""
    prev = _num(previous, None)
    current = _num(new, None)
    if prev is None or current is None:
        return False
    if prev == 0:
        return abs(current) > 0
    return abs(current - prev) / abs(prev) >= PROD_PRICE_TOLERANCE


# --------------------------------------------------------------------------- #
# Product lifecycle helpers
# --------------------------------------------------------------------------- #
async def _require_product(product_id: str) -> dict[str, Any]:
    product = await _first("Product", {"productId": product_id})
    if not product:
        raise ToolException(f"product {product_id} was not found")
    return product


async def _product_attributes(product_id: str) -> dict[str, str]:
    rows = await _find_rows("ProductAttribute", {"productId": product_id})
    return {str(r.get("attrName")): str(r.get("attrValue")) for r in rows}


async def _current_product_status(product_id: str) -> str:
    attributes = await _product_attributes(product_id)
    if _truthy(attributes.get(ARCHIVED_ATTR)):
        return "PROD_ARCHIVED"
    if _truthy(attributes.get(DISCONTINUED_ATTR)):
        return "PROD_DISCONTINUED"
    status = str(attributes.get(STATUS_ATTR) or "").upper()
    return status if status in PRODUCT_STATUSES else "PROD_ENABLED"


def _product_is_archived(attributes: dict[str, str], status: str) -> bool:
    return _truthy(attributes.get(ARCHIVED_ATTR)) or status == "PROD_ARCHIVED"


async def _require_mutable_product(product_id: str) -> dict[str, Any]:
    """R-PROD-IMM: a discontinued / archived product is read-only except closure."""
    product = await _require_product(product_id)
    attributes = await _product_attributes(product_id)
    status = await _current_product_status(product_id)
    if _product_is_archived(attributes, status):
        raise ToolException(
            f"R-PROD-IMM: product {product_id} is archived and read-only"
        )
    if status in PRODUCT_TERMINAL_STATUSES:
        raise ToolException(
            f"R-PROD-IMM: product {product_id} is in terminal status {status} "
            "and is read-only except the closure path (Clauses 8.1 / 8.2)"
        )
    return product


async def _require_product_type(product_type_id: str) -> None:
    """R-PROD-001: the product type must exist in product_type."""
    row = await _first("ProductType", {"productTypeId": product_type_id})
    if not row:
        raise ToolException(
            f"R-PROD-001: unknown product_type {product_type_id!r}"
        )


async def _party_has_supplier_role(party_id: str) -> bool:
    rows = await _find_rows(
        "PartyRole", {"partyId": party_id, "roleTypeId": "SUPPLIER"}
    )
    return bool(rows)


async def _require_supplier_role(party_id: str) -> None:
    """R-PROD-004: a supplier product must reference a SUPPLIER party role."""
    if not await _party_has_supplier_role(party_id):
        raise ToolException(
            f"R-PROD-004: party {party_id} has no SUPPLIER role; create the "
            "role in the party domain before mapping a supplier product"
        )


async def _require_gl_account(gl_account_id: str) -> None:
    row = await _first("GlAccount", {"glAccountId": gl_account_id})
    if not row:
        raise ToolException(f"R-PROD-005: unknown gl_account {gl_account_id!r}")


async def _latest_price(
    product_id: str,
    product_price_type_id: str,
    product_price_purpose_id: str,
) -> dict[str, Any] | None:
    rows = await _find_rows(
        "ProductPrice",
        {
            "productId": product_id,
            "productPriceTypeId": product_price_type_id,
            "productPricePurposeId": product_price_purpose_id,
        },
    )
    if not rows:
        return None
    rows.sort(key=lambda r: str(r.get("fromDate") or ""))
    return rows[-1]


async def _latest_average_cost(
    product_id: str,
    organization_party_id: str,
    facility_id: str,
    product_average_cost_type_id: str,
) -> dict[str, Any] | None:
    rows = await _find_rows(
        "ProductAverageCost",
        {
            "productId": product_id,
            "organizationPartyId": organization_party_id,
            "facilityId": facility_id,
            "productAverageCostTypeId": product_average_cost_type_id,
        },
    )
    if not rows:
        return None
    rows.sort(key=lambda r: str(r.get("fromDate") or ""))
    return rows[-1]


# --------------------------------------------------------------------------- #
# Catalogue tools (Clauses 5.1 / 5.2)
# --------------------------------------------------------------------------- #
class CreateProductArgs(BaseModel):
    product_id: str | None = Field(
        None, description="Explicit product ID; OFBiz requires one if it does not generate"
    )
    product_type_id: str = Field(
        ..., description="ProductType ID (R-PROD-001), e.g. FINISHED_GOOD"
    )
    internal_name: str | None = Field(None, description="Internal product name")
    brand_name: str | None = Field(None, description="Brand name")
    product_name: str | None = Field(None, description="Customer-facing product name")
    description: str | None = Field(None, description="Short description")
    long_description: str | None = Field(None, description="Long description")
    primary_product_category_id: str | None = Field(
        None, description="Primary ProductCategory ID"
    )
    introduction_date: str | None = Field(None, description="Introduction date (ISO)")
    release_date: str | None = Field(None, description="Release date (ISO)")
    support_discontinuation_date: str | None = Field(
        None, description="Support discontinuation date (ISO)"
    )
    sales_discontinuation_date: str | None = Field(
        None, description="Sales discontinuation date (ISO)"
    )
    returnable: str | None = Field(None, description="Y/N returnable flag")
    taxable: str | None = Field(None, description="Y/N taxable flag")
    charge_shipping: str | None = Field(None, description="Y/N charge-shipping flag")
    include_in_promotions: str | None = Field(
        None, description="Y/N include-in-promotions flag"
    )
    is_virtual: str | None = Field(None, description="Y/N virtual product flag")
    is_variant: str | None = Field(None, description="Y/N variant product flag")
    quantity_uom_id: str | None = Field(None, description="Unit of measure")
    attributes: list[dict[str, Any]] | None = Field(
        None,
        description=(
            "Optional product attributes: [{attr_name, attr_value, attr_type, "
            "attr_description}]"
        ),
    )


async def _write_product_attributes(
    product_id: str,
    attributes: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    written: list[dict[str, Any]] = []
    for attr in attributes or []:
        name = attr.get("attr_name") or attr.get("attrName")
        if not name:
            continue
        try:
            raw = await _call(
                "catalog", "createProductAttribute",
                productId=product_id,
                attrName=name,
                attrValue=attr.get("attr_value") or attr.get("attrValue"),
                attrType=attr.get("attr_type") or attr.get("attrType"),
                attrDescription=(
                    attr.get("attr_description") or attr.get("attrDescription")
                ),
            )
            written.append({"attr_name": name, "raw": raw})
        except ToolException as exc:
            logger.warning("product attribute %s not written: %s", name, exc)
            written.append({"attr_name": name, "error": str(exc)})
    return written


@tool("create_product", args_schema=CreateProductArgs)
async def create_product(**kwargs) -> dict:
    """Create a product and its attributes (Clause 5.1, approval required)."""
    product_type_id = str(kwargs["product_type_id"]).strip()
    await _require_product_type(product_type_id)

    result = await _call(
        "catalog", "createProduct",
        productId=kwargs.get("product_id"),
        productTypeId=product_type_id,
        internalName=kwargs.get("internal_name"),
        brandName=kwargs.get("brand_name"),
        productName=kwargs.get("product_name"),
        description=kwargs.get("description"),
        longDescription=kwargs.get("long_description"),
        primaryProductCategoryId=kwargs.get("primary_product_category_id"),
        introductionDate=kwargs.get("introduction_date"),
        releaseDate=kwargs.get("release_date"),
        supportDiscontinuationDate=kwargs.get("support_discontinuation_date"),
        salesDiscontinuationDate=kwargs.get("sales_discontinuation_date"),
        returnable=kwargs.get("returnable"),
        taxable=kwargs.get("taxable"),
        chargeShipping=kwargs.get("charge_shipping"),
        includeInPromotions=kwargs.get("include_in_promotions"),
        isVirtual=kwargs.get("is_virtual"),
        isVariant=kwargs.get("is_variant"),
        quantityUomId=kwargs.get("quantity_uom_id"),
    )

    product_id = kwargs.get("product_id") or _id_of(result, "productId")
    if not product_id:
        raise ToolException(
            "the product was created but its productId could not be resolved; "
            "look it up before continuing"
        )

    attributes = await _write_product_attributes(product_id, kwargs.get("attributes"))

    return {
        "intent": "product",
        "product_id": product_id,
        "product_type_id": product_type_id,
        "internal_name": kwargs.get("internal_name"),
        "product_name": kwargs.get("product_name"),
        "primary_product_category_id": kwargs.get("primary_product_category_id"),
        "status_id": "PROD_ENABLED",
        "is_discontinued": False,
        "is_archived": False,
        "attributes": attributes,
        "service": "createProduct",
        "raw": result,
    }


class UpdateProductArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    product_type_id: str | None = Field(None, description="ProductType ID (R-PROD-001)")
    internal_name: str | None = Field(None, description="Internal product name")
    brand_name: str | None = Field(None, description="Brand name")
    product_name: str | None = Field(None, description="Customer-facing product name")
    description: str | None = Field(None, description="Short description")
    long_description: str | None = Field(None, description="Long description")
    primary_product_category_id: str | None = Field(
        None, description="Primary ProductCategory ID"
    )
    introduction_date: str | None = Field(None, description="Introduction date (ISO)")
    release_date: str | None = Field(None, description="Release date (ISO)")
    support_discontinuation_date: str | None = Field(
        None, description="Support discontinuation date (ISO)"
    )
    sales_discontinuation_date: str | None = Field(
        None, description="Sales discontinuation date (ISO)"
    )
    returnable: str | None = Field(None, description="Y/N returnable flag")
    taxable: str | None = Field(None, description="Y/N taxable flag")
    charge_shipping: str | None = Field(None, description="Y/N charge-shipping flag")
    include_in_promotions: str | None = Field(
        None, description="Y/N include-in-promotions flag"
    )
    quantity_uom_id: str | None = Field(None, description="Unit of measure")


@tool("update_product", args_schema=UpdateProductArgs)
async def update_product(**kwargs) -> dict:
    """Update a product record (R-PROD-001 / R-PROD-IMM)."""
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)

    product_type_id = kwargs.get("product_type_id")
    if product_type_id:
        await _require_product_type(product_type_id)

    result = await _call(
        "catalog", "updateProduct",
        productId=product_id,
        productTypeId=product_type_id,
        internalName=kwargs.get("internal_name"),
        brandName=kwargs.get("brand_name"),
        productName=kwargs.get("product_name"),
        description=kwargs.get("description"),
        longDescription=kwargs.get("long_description"),
        primaryProductCategoryId=kwargs.get("primary_product_category_id"),
        introductionDate=kwargs.get("introduction_date"),
        releaseDate=kwargs.get("release_date"),
        supportDiscontinuationDate=kwargs.get("support_discontinuation_date"),
        salesDiscontinuationDate=kwargs.get("sales_discontinuation_date"),
        returnable=kwargs.get("returnable"),
        taxable=kwargs.get("taxable"),
        chargeShipping=kwargs.get("charge_shipping"),
        includeInPromotions=kwargs.get("include_in_promotions"),
        quantityUomId=kwargs.get("quantity_uom_id"),
    )
    status = await _current_product_status(product_id)
    return {
        "intent": "product",
        "product_id": product_id,
        "product_type_id": product_type_id,
        "status_id": status,
        "is_discontinued": status == "PROD_DISCONTINUED",
        "is_archived": status == "PROD_ARCHIVED",
        "service": "updateProduct",
        "raw": result,
    }


class CreateProductAttributeArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    attr_name: str = Field(..., description="Attribute name")
    attr_value: str | None = Field(None, description="Attribute value")
    attr_type: str | None = Field(None, description="Attribute type")
    attr_description: str | None = Field(None, description="Attribute description")


@tool("create_product_attribute", args_schema=CreateProductAttributeArgs)
async def create_product_attribute(**kwargs) -> dict:
    """Add an attribute to a product (Clause 5.1)."""
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)
    result = await _call(
        "catalog", "createProductAttribute",
        productId=product_id,
        attrName=kwargs.get("attr_name"),
        attrValue=kwargs.get("attr_value"),
        attrType=kwargs.get("attr_type"),
        attrDescription=kwargs.get("attr_description"),
    )
    return {
        "intent": "product_attribute",
        "product_id": product_id,
        "attr_name": kwargs.get("attr_name"),
        "attr_value": kwargs.get("attr_value"),
        "raw": result,
    }


class CreateProductCategoryArgs(BaseModel):
    product_category_id: str = Field(..., description="ProductCategory ID")
    category_name: str | None = Field(None, description="Category name")
    product_category_type_id: str | None = Field(
        None, description="ProductCategoryType ID"
    )
    description: str | None = Field(None, description="Category description")
    long_description: str | None = Field(None, description="Long description")
    primary_parent_category_id: str | None = Field(
        None, description="Parent ProductCategory ID"
    )
    category_image_url: str | None = Field(None, description="Category image URL")


@tool("create_product_category", args_schema=CreateProductCategoryArgs)
async def create_product_category(**kwargs) -> dict:
    """Create a product category (Clause 5.2)."""
    result = await _call(
        "catalog", "createProductCategory",
        productCategoryId=kwargs.get("product_category_id"),
        categoryName=kwargs.get("category_name"),
        productCategoryTypeId=kwargs.get("product_category_type_id"),
        description=kwargs.get("description"),
        longDescription=kwargs.get("long_description"),
        primaryParentCategoryId=kwargs.get("primary_parent_category_id"),
        categoryImageUrl=kwargs.get("category_image_url"),
    )
    return {
        "intent": "product_category",
        "product_category_id": kwargs.get("product_category_id"),
        "category_name": kwargs.get("category_name"),
        "primary_parent_category_id": kwargs.get("primary_parent_category_id"),
        "service": "createProductCategory",
        "raw": result,
    }


class AddProductCategoryMemberArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    product_category_id: str = Field(..., description="ProductCategory ID")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    comments: str | None = Field(None, description="Membership comment")
    sequence_num: float | None = Field(None, description="Display sequence")


@tool("add_product_category_member", args_schema=AddProductCategoryMemberArgs)
async def add_product_category_member(**kwargs) -> dict:
    """Add a product to a product category (Clause 5.2, R-PROD-IMM)."""
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))

    category = await _first(
        "ProductCategory",
        {"productCategoryId": kwargs["product_category_id"]},
    )
    if not category:
        raise ToolException(
            f"product category {kwargs['product_category_id']} was not found"
        )

    result = await _call(
        "catalog", "addProductToCategory",
        productId=product_id,
        productCategoryId=kwargs.get("product_category_id"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        comments=kwargs.get("comments"),
        sequenceNum=kwargs.get("sequence_num"),
    )
    return {
        "intent": "product_category_member",
        "product_id": product_id,
        "product_category_id": kwargs.get("product_category_id"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "raw": result,
    }


class CreateProdCatalogArgs(BaseModel):
    prod_catalog_id: str = Field(..., description="ProdCatalog ID")
    catalog_name: str | None = Field(None, description="Catalogue name")
    use_quick_add: str | None = Field(None, description="Y/N quick-add flag")
    style_sheet: str | None = Field(None, description="Style sheet")
    header_logo: str | None = Field(None, description="Header logo URL")
    content_path_prefix: str | None = Field(None, description="Content path prefix")
    template_path_prefix: str | None = Field(None, description="Template path prefix")


@tool("create_prod_catalog", args_schema=CreateProdCatalogArgs)
async def create_prod_catalog(**kwargs) -> dict:
    """Create a product catalogue (Clause 5.2)."""
    result = await _call(
        "catalog", "createProdCatalog",
        prodCatalogId=kwargs.get("prod_catalog_id"),
        catalogName=kwargs.get("catalog_name"),
        useQuickAdd=kwargs.get("use_quick_add"),
        styleSheet=kwargs.get("style_sheet"),
        headerLogo=kwargs.get("header_logo"),
        contentPathPrefix=kwargs.get("content_path_prefix"),
        templatePathPrefix=kwargs.get("template_path_prefix"),
    )
    return {
        "intent": "prod_catalog",
        "prod_catalog_id": kwargs.get("prod_catalog_id"),
        "catalog_name": kwargs.get("catalog_name"),
        "service": "createProdCatalog",
        "raw": result,
    }


class AddProdCatalogCategoryArgs(BaseModel):
    prod_catalog_id: str = Field(..., description="ProdCatalog ID")
    product_category_id: str = Field(..., description="ProductCategory ID")
    prod_catalog_category_type_id: str | None = Field(
        None, description="ProdCatalogCategoryType ID, e.g. PCCT_BROWSE_ROOT"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    sequence_num: float | None = Field(None, description="Display sequence")


@tool("add_prod_catalog_category", args_schema=AddProdCatalogCategoryArgs)
async def add_prod_catalog_category(**kwargs) -> dict:
    """Add a category to a product catalogue (Clause 5.2)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))
    result = await _call(
        "catalog", "addProductCategoryToProdCatalog",
        prodCatalogId=kwargs.get("prod_catalog_id"),
        productCategoryId=kwargs.get("product_category_id"),
        prodCatalogCategoryTypeId=kwargs.get("prod_catalog_category_type_id"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
        sequenceNum=kwargs.get("sequence_num"),
    )
    return {
        "intent": "prod_catalog_category",
        "prod_catalog_id": kwargs.get("prod_catalog_id"),
        "product_category_id": kwargs.get("product_category_id"),
        "prod_catalog_category_type_id": kwargs.get(
            "prod_catalog_category_type_id"
        ),
        "raw": result,
    }


class GetProductArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")


@tool("get_product", args_schema=GetProductArgs)
async def get_product(product_id: str) -> dict:
    """Fetch a product with attributes, categories, prices and sourcing."""
    product = await _require_product(product_id)
    attributes = await _product_attributes(product_id)
    status = await _current_product_status(product_id)
    categories = await _find_rows("ProductCategoryMember", {"productId": product_id})
    prices = await _find_rows("ProductPrice", {"productId": product_id})
    supplier_products = await _find_rows("SupplierProduct", {"productId": product_id})
    average_costs = await _find_rows("ProductAverageCost", {"productId": product_id})
    gl_accounts = await _find_rows("ProductGlAccount", {"productId": product_id})
    return {
        "intent": "product",
        "product_id": product_id,
        "product_type_id": product.get("productTypeId"),
        "status_id": status,
        "is_discontinued": status == "PROD_DISCONTINUED",
        "is_archived": _product_is_archived(attributes, status),
        "product": product,
        "attributes": attributes,
        "categories": categories,
        "prices": prices,
        "supplier_products": supplier_products,
        "average_costs": average_costs,
        "gl_accounts": gl_accounts,
    }


# --------------------------------------------------------------------------- #
# Pricing tools (Clauses 6.1 / 6.2)
# --------------------------------------------------------------------------- #
class CreateProductPriceArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    product_price_type_id: str = Field(
        ..., description="ProductPriceType ID, e.g. LIST_PRICE or PURCHASE"
    )
    product_price_purpose_id: str | None = Field(
        None, description=f"ProductPricePurpose ID (default {DEFAULT_PRICE_PURPOSE})"
    )
    currency_uom_id: str | None = Field(
        None, description=f"Currency (default {DEFAULT_CURRENCY})"
    )
    product_store_group_id: str | None = Field(
        None, description=f"ProductStoreGroup ID (default {DEFAULT_STORE_GROUP})"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    price: float | None = Field(None, description="Price (R-PROD-002)")
    term_uom_id: str | None = Field(None, description="Term UOM, e.g. TF_1MON")
    custom_price_calc_service: str | None = Field(
        None, description="Custom price calculation service"
    )
    tax_in_price: str | None = Field(None, description="Y/N tax-in-price flag")
    tax_auth_party_id: str | None = Field(None, description="Tax authority party ID")
    tax_auth_geo_id: str | None = Field(None, description="Tax authority geo ID")
    tax_percentage: float | None = Field(None, description="Tax percentage")
    confirm_price_change: bool = Field(
        False,
        description=(
            "A-3: set true only after an explicit human confirmation when the "
            "change exceeds PROD_PRICE_TOLERANCE of the previous price"
        ),
    )


@tool("create_product_price", args_schema=CreateProductPriceArgs)
async def create_product_price(**kwargs) -> dict:
    """Create or re-price a product (Clause 6.1, approval required).

    Enforces R-PROD-002 (non-negative PURCHASE / AVERAGE_COST price),
    R-PROD-003 (from_date < thru_date) and the A-3 tolerance guard-rail.
    """
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)

    price_type = str(kwargs["product_price_type_id"]).strip().upper()
    purpose = str(
        kwargs.get("product_price_purpose_id") or DEFAULT_PRICE_PURPOSE
    ).upper()
    currency = str(kwargs.get("currency_uom_id") or DEFAULT_CURRENCY).upper()
    store_group = str(
        kwargs.get("product_store_group_id") or DEFAULT_STORE_GROUP
    )
    price = _num(kwargs.get("price"), None)

    if price_type in NON_NEGATIVE_PRICE_TYPES and price is not None and price < 0:
        raise ToolException(
            f"R-PROD-002: {price_type} price must be >= 0 (got {price})"
        )
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))

    previous = await _latest_price(product_id, price_type, purpose)
    previous_price = _num(previous.get("price"), None) if previous else None
    tolerance_exceeded = _exceeds_tolerance(previous_price, price)
    if tolerance_exceeded and not kwargs.get("confirm_price_change"):
        raise ToolException(
            "A-3: the requested price change exceeds PROD_PRICE_TOLERANCE "
            f"({PROD_PRICE_TOLERANCE:.0%}): previous {previous_price}, new "
            f"{price}. Ask the human to confirm, then retry with "
            "confirm_price_change=true."
        )

    result = await _call(
        "catalog", "createProductPrice",
        productId=product_id,
        productPriceTypeId=price_type,
        productPricePurposeId=purpose,
        currencyUomId=currency,
        productStoreGroupId=store_group,
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
        price=price,
        termUomId=kwargs.get("term_uom_id"),
        customPriceCalcService=kwargs.get("custom_price_calc_service"),
        taxInPrice=kwargs.get("tax_in_price"),
        taxAuthPartyId=kwargs.get("tax_auth_party_id"),
        taxAuthGeoId=kwargs.get("tax_auth_geo_id"),
        taxPercentage=kwargs.get("tax_percentage"),
    )
    return {
        "intent": "product_price",
        "product_id": product_id,
        "product_price_type_id": price_type,
        "product_price_purpose_id": purpose,
        "currency_uom_id": currency,
        "product_store_group_id": store_group,
        "from_date": kwargs.get("from_date") or _now_iso(),
        "thru_date": kwargs.get("thru_date"),
        "price": price,
        "previous_price": previous_price,
        "price_tolerance_exceeded": tolerance_exceeded,
        "price_change_confirmed": bool(kwargs.get("confirm_price_change")),
        "service": "createProductPrice",
        "raw": result,
    }


class CreateProductPriceRuleArgs(BaseModel):
    product_price_rule_id: str = Field(..., description="ProductPriceRule ID")
    rule_name: str | None = Field(None, description="Rule name")
    description: str | None = Field(None, description="Rule description")
    is_sale: str | None = Field(None, description="Y/N sale flag")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("create_product_price_rule", args_schema=CreateProductPriceRuleArgs)
async def create_product_price_rule(**kwargs) -> dict:
    """Create a product price rule (Clause 6.1, R-PROD-003)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))
    result = await _call(
        "catalog", "createProductPriceRule",
        ruleName=kwargs.get("rule_name"),
        description=kwargs.get("description"),
        isSale=kwargs.get("is_sale"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
    )
    price_rule_id = kwargs.get("product_price_rule_id") or _id_of(
        result, "productPriceRuleId"
    )
    return {
        "intent": "product_price_rule",
        "product_price_rule_id": price_rule_id,
        "rule_name": kwargs.get("rule_name"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "service": "createProductPriceRule",
        "raw": result,
    }


class CreateProductPromoArgs(BaseModel):
    product_promo_id: str = Field(..., description="ProductPromo ID")
    promo_name: str | None = Field(None, description="Promotion name")
    promo_text: str | None = Field(None, description="Promotion text")
    user_entered: str | None = Field(None, description="Y/N user-entered flag")
    show_to_customer: str | None = Field(None, description="Y/N show-to-customer flag")
    require_code: str | None = Field(None, description="Y/N require-code flag")
    use_limit_per_order: float | None = Field(None, description="Limit per order")
    use_limit_per_customer: float | None = Field(None, description="Limit per customer")
    use_limit_per_promotion: float | None = Field(
        None, description="Limit per promotion"
    )
    billback_factor: float | None = Field(None, description="Bill-back factor")
    override_org_party_id: str | None = Field(None, description="Override org party ID")
    from_date: str | None = Field(
        None, description="Optional promotion window start (R-PROD-003)"
    )
    thru_date: str | None = Field(
        None, description="Optional promotion window end (R-PROD-003)"
    )


@tool("create_product_promo", args_schema=CreateProductPromoArgs)
async def create_product_promo(**kwargs) -> dict:
    """Create a product promotion (Clause 6.2, approval required).

    R-PROD-003 is checked on any explicit window. The catalogue's
    ``product_promo`` has no date columns; the stored window lives on
    ``product_promo_code`` (recorded substitution).
    """
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))
    result = await _call(
        "catalog", "createProductPromo",
        promoName=kwargs.get("promo_name"),
        promoText=kwargs.get("promo_text"),
        userEntered=kwargs.get("user_entered"),
        showToCustomer=kwargs.get("show_to_customer"),
        requireCode=kwargs.get("require_code"),
        useLimitPerOrder=kwargs.get("use_limit_per_order"),
        useLimitPerCustomer=kwargs.get("use_limit_per_customer"),
        useLimitPerPromotion=kwargs.get("use_limit_per_promotion"),
        billbackFactor=kwargs.get("billback_factor"),
        overrideOrgPartyId=kwargs.get("override_org_party_id"),
    )
    product_promo_id = kwargs.get("product_promo_id") or _id_of(
        result, "productPromoId"
    )
    return {
        "intent": "product_promo",
        "product_promo_id": product_promo_id,
        "promo_name": kwargs.get("promo_name"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "service": "createProductPromo",
        "service_substitution": (
            "product_promo has no date columns; the window is stored on "
            "product_promo_code"
        ),
        "raw": result,
    }


class CreateProductPromoCodeArgs(BaseModel):
    product_promo_code_id: str = Field(..., description="ProductPromoCode ID")
    product_promo_id: str = Field(..., description="ProductPromo ID")
    promo_code: str | None = Field(None, description="Customer-facing promo code")
    promo_text: str | None = Field(None, description="Promo code text")
    user_entered: str | None = Field(None, description="Y/N user-entered flag")
    require_email_or_party: str | None = Field(
        None, description="Y/N require email or party"
    )
    use_limit_per_code: float | None = Field(None, description="Limit per code")
    use_limit_per_customer: float | None = Field(None, description="Limit per customer")
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")


@tool("create_product_promo_code", args_schema=CreateProductPromoCodeArgs)
async def create_product_promo_code(**kwargs) -> dict:
    """Create a promotion code (Clause 6.2, R-PROD-003)."""
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))
    promo = await _first(
        "ProductPromo", {"productPromoId": kwargs["product_promo_id"]}
    )
    if not promo:
        raise ToolException(
            f"product promotion {kwargs['product_promo_id']} was not found"
        )
    result = await _call(
        "catalog", "createProductPromoCode",
        productPromoCodeId=kwargs.get("product_promo_code_id"),
        productPromoId=kwargs.get("product_promo_id"),
        userEntered=kwargs.get("user_entered"),
        requireEmailOrParty=kwargs.get("require_email_or_party"),
        useLimitPerCode=kwargs.get("use_limit_per_code"),
        useLimitPerCustomer=kwargs.get("use_limit_per_customer"),
        fromDate=kwargs.get("from_date"),
        thruDate=kwargs.get("thru_date"),
    )
    return {
        "intent": "product_promo_code",
        "product_promo_code_id": kwargs.get("product_promo_code_id"),
        "product_promo_id": kwargs.get("product_promo_id"),
        "promo_code": kwargs.get("promo_code"),
        "from_date": kwargs.get("from_date"),
        "thru_date": kwargs.get("thru_date"),
        "service": "createProductPromoCode",
        "service_substitution": (
            "productPromoCodeId is the redeemable code; the catalog service has "
            "no promoCode/promoText parameters"
        ),
        "raw": result,
    }


class GetProductPriceArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")


@tool("get_product_price", args_schema=GetProductPriceArgs)
async def get_product_price(product_id: str) -> dict:
    """Fetch a product's prices, price rules and promotions."""
    await _require_product(product_id)
    prices = await _find_rows("ProductPrice", {"productId": product_id})
    price_rules = await _find_rows("ProductPriceRule", {})
    promos = await _find_rows("ProductPromo", {})
    promo_codes = await _find_rows("ProductPromoCode", {})
    return {
        "intent": "product_price",
        "product_id": product_id,
        "prices": prices,
        "price_rules": price_rules,
        "promotions": promos,
        "promo_codes": promo_codes,
    }


# --------------------------------------------------------------------------- #
# Sourcing tools (Clauses 7.1 / 7.2)
# --------------------------------------------------------------------------- #
class CreateSupplierProductArgs(BaseModel):
    party_id: str = Field(..., description="Supplier party ID (needs SUPPLIER role)")
    product_id: str = Field(..., description="Product ID")
    supplier_product_id: str | None = Field(None, description="Supplier's product number")
    supplier_product_name: str | None = Field(None, description="Supplier product name")
    currency_uom_id: str | None = Field(
        None, description=f"Currency (default {DEFAULT_CURRENCY})"
    )
    minimum_order_quantity: float | None = Field(
        None, ge=0, description="Minimum order quantity"
    )
    order_qty_increments: float | None = Field(None, ge=0, description="Order increments")
    last_price: float | None = Field(None, ge=0, description="Last supplier price")
    shipping_price: float | None = Field(None, ge=0, description="Shipping price")
    standard_lead_time_days: float | None = Field(None, ge=0, description="Lead time (days)")
    supplier_pref_order_id: str | None = Field(None, description="Supplier preference order")
    supplier_rating_type_id: str | None = Field(None, description="Supplier rating type")
    can_drop_ship: str | None = Field(None, description="Y/N drop-ship flag")
    available_from_date: str | None = Field(None, description="Valid-from date (ISO)")
    available_thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    comments: str | None = Field(None, description="Mapping evidence")


@tool("create_supplier_product", args_schema=CreateSupplierProductArgs)
async def create_supplier_product(**kwargs) -> dict:
    """Link a supplier to a product (Clause 7.1, approval required).

    R-PROD-004: the party must already carry the SUPPLIER role.
    """
    party_id = kwargs["party_id"]
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)
    await _require_supplier_role(party_id)
    _validate_window(kwargs.get("available_from_date"), kwargs.get("available_thru_date"))

    currency = str(kwargs.get("currency_uom_id") or DEFAULT_CURRENCY).upper()
    result = await _call(
        "catalog", "createSupplierProduct",
        partyId=party_id,
        productId=product_id,
        supplierProductId=kwargs.get("supplier_product_id"),
        supplierProductName=kwargs.get("supplier_product_name"),
        currencyUomId=currency,
        minimumOrderQuantity=kwargs.get("minimum_order_quantity") or 0,
        orderQtyIncrements=kwargs.get("order_qty_increments"),
        lastPrice=kwargs.get("last_price"),
        shippingPrice=kwargs.get("shipping_price"),
        standardLeadTimeDays=kwargs.get("standard_lead_time_days"),
        supplierPrefOrderId=kwargs.get("supplier_pref_order_id"),
        supplierRatingTypeId=kwargs.get("supplier_rating_type_id"),
        canDropShip=kwargs.get("can_drop_ship"),
        availableFromDate=kwargs.get("available_from_date") or _now_iso(),
        availableThruDate=kwargs.get("available_thru_date"),
        comments=kwargs.get("comments"),
    )
    return {
        "intent": "supplier_product",
        "party_id": party_id,
        "product_id": product_id,
        "currency_uom_id": currency,
        "supplier_product_id": kwargs.get("supplier_product_id"),
        "supplier_rating_type_id": kwargs.get("supplier_rating_type_id"),
        "supplier_pref_order_id": kwargs.get("supplier_pref_order_id"),
        "has_supplier_role": True,
        "service": "createSupplierProduct",
        "raw": result,
    }


class CreateVendorProductArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    vendor_party_id: str = Field(..., description="Vendor party ID (needs SUPPLIER role)")
    product_store_group_id: str = Field(..., description="ProductStoreGroup ID")


@tool("create_vendor_product", args_schema=CreateVendorProductArgs)
async def create_vendor_product(**kwargs) -> dict:
    """Link a vendor to a product (Clause 7.1, R-PROD-004)."""
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)
    await _require_supplier_role(kwargs["vendor_party_id"])
    result = await _call(
        "catalog", "createVendorProduct",
        productId=product_id,
        vendorPartyId=kwargs.get("vendor_party_id"),
        productStoreGroupId=kwargs.get("product_store_group_id"),
    )
    return {
        "intent": "vendor_product",
        "product_id": product_id,
        "vendor_party_id": kwargs.get("vendor_party_id"),
        "product_store_group_id": kwargs.get("product_store_group_id"),
        "has_supplier_role": True,
        "service": "createVendorProduct",
        "raw": result,
    }


class UpdateProductAverageCostArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    organization_party_id: str = Field(..., description="Organisation party ID")
    facility_id: str = Field(..., description="Facility ID")
    product_average_cost_type_id: str | None = Field(
        None, description=f"AverageCostType ID (default {DEFAULT_AVG_COST_TYPE})"
    )
    from_date: str | None = Field(None, description="Valid-from date (ISO)")
    thru_date: str | None = Field(None, description="Valid-thru date (ISO)")
    average_cost: float = Field(..., description="Average cost")
    confirm_price_change: bool = Field(
        False,
        description=(
            "A-3: set true only after an explicit human confirmation when the "
            "change exceeds PROD_PRICE_TOLERANCE of the previous average cost"
        ),
    )


@tool("update_product_average_cost", args_schema=UpdateProductAverageCostArgs)
async def update_product_average_cost(**kwargs) -> dict:
    """Record a product average cost (Clause 7.2, approval required).

    R-PROD-003 applies to the validity window; A-3 guards a large change.
    """
    product_id = kwargs["product_id"]
    await _require_mutable_product(product_id)
    _validate_window(kwargs.get("from_date"), kwargs.get("thru_date"))

    cost_type = str(
        kwargs.get("product_average_cost_type_id") or DEFAULT_AVG_COST_TYPE
    ).upper()
    organization = kwargs["organization_party_id"]
    facility = kwargs["facility_id"]
    average_cost = _num(kwargs.get("average_cost"), None)

    previous = await _latest_average_cost(
        product_id, organization, facility, cost_type
    )
    previous_cost = _num(previous.get("averageCost"), None) if previous else None
    tolerance_exceeded = _exceeds_tolerance(previous_cost, average_cost)
    if tolerance_exceeded and not kwargs.get("confirm_price_change"):
        raise ToolException(
            "A-3: the requested average-cost change exceeds "
            f"PROD_PRICE_TOLERANCE ({PROD_PRICE_TOLERANCE:.0%}): previous "
            f"{previous_cost}, new {average_cost}. Ask the human to confirm, "
            "then retry with confirm_price_change=true."
        )

    result = await _call(
        "catalog", "createProductAverageCost",
        productId=product_id,
        organizationPartyId=organization,
        facilityId=facility,
        productAverageCostTypeId=cost_type,
        fromDate=kwargs.get("from_date") or _now_iso(),
        thruDate=kwargs.get("thru_date"),
        averageCost=average_cost,
    )
    return {
        "intent": "product_average_cost",
        "product_id": product_id,
        "organization_party_id": organization,
        "facility_id": facility,
        "product_average_cost_type_id": cost_type,
        "from_date": kwargs.get("from_date") or _now_iso(),
        "thru_date": kwargs.get("thru_date"),
        "average_cost": average_cost,
        "previous_average_cost": previous_cost,
        "price_tolerance_exceeded": tolerance_exceeded,
        "price_change_confirmed": bool(kwargs.get("confirm_price_change")),
        "service": "createProductAverageCost",
        "service_substitution": (
            "the documented service is createProductAverageCost; a new "
            "from_date creates a history row"
        ),
        "raw": result,
    }


class CreateProductGlAccountArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    organization_party_id: str = Field(..., description="Organisation party ID")
    gl_account_type_id: str = Field(..., description="GlAccountType ID")
    gl_account_id: str = Field(..., description="GlAccount ID (owned by accounting)")


@tool("create_product_gl_account", args_schema=CreateProductGlAccountArgs)
async def create_product_gl_account(**kwargs) -> dict:
    """Rejected: product GL mapping is owned by the accounting agent (R-PROD-005).

    A-2: the service is documented for the product domain (it is actually
    exposed on ``/mcp/accounting``) but this agent performs no cross-domain
    write. Route the request to the accounting agent (or the ``ledger``
    subagent of that agent).
    """
    raise ToolException(
        "R-PROD-005: product GL account mapping is a cross-domain write owned "
        "by the accounting agent (R-ACCT-001). This product agent will not "
        f"write product {kwargs.get('product_id')} -> GL "
        f"{kwargs.get('gl_account_id')}; ask the accounting agent instead."
    )


class GetProductSourcingArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")


@tool("get_product_sourcing", args_schema=GetProductSourcingArgs)
async def get_product_sourcing(product_id: str) -> dict:
    """Fetch a product's suppliers, vendor products, average costs and GL accounts."""
    await _require_product(product_id)
    supplier_products = await _find_rows("SupplierProduct", {"productId": product_id})
    vendor_products = await _find_rows("VendorProduct", {"productId": product_id})
    average_costs = await _find_rows("ProductAverageCost", {"productId": product_id})
    gl_accounts = await _find_rows("ProductGlAccount", {"productId": product_id})
    return {
        "intent": "product_sourcing",
        "product_id": product_id,
        "supplier_products": supplier_products,
        "vendor_products": vendor_products,
        "average_costs": average_costs,
        "gl_accounts": gl_accounts,
    }


# --------------------------------------------------------------------------- #
# Closure tools (Clauses 8.1 / 8.2 - orchestrator-owned)
# --------------------------------------------------------------------------- #
class DiscontinueProductArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    effective_date: str | None = Field(
        None, description="Sales discontinuation date (ISO); defaults to now"
    )
    note: str | None = Field(None, description="Discontinuation reason / evidence")


@tool("discontinue_product", args_schema=DiscontinueProductArgs)
async def discontinue_product(**kwargs) -> dict:
    """Discontinue a product so it cannot be sold (Clause 8.1).

    The catalogue has no ``product.status_id``; the status is written as
    ``product_attribute`` markers (``PRODUCT_STATUS=PROD_DISCONTINUED``,
    ``DISCONTINUED=Y``) and the ``sales_discontinuation_date`` column.
    """
    product_id = kwargs["product_id"]
    product = await _require_product(product_id)
    attributes = await _product_attributes(product_id)
    status = await _current_product_status(product_id)
    effective = kwargs.get("effective_date") or _now_iso()

    if _product_is_archived(attributes, status):
        return {
            "intent": "product_discontinue",
            "product_id": product_id,
            "status_id": "PROD_ARCHIVED",
            "is_discontinued": True,
            "is_archived": True,
            "precheck": "product already archived (no-op)",
        }
    if status == "PROD_DISCONTINUED":
        return {
            "intent": "product_discontinue",
            "product_id": product_id,
            "status_id": "PROD_DISCONTINUED",
            "is_discontinued": True,
            "is_archived": False,
            "precheck": "already discontinued (no-op)",
        }

    await _call(
        "catalog", "updateProduct",
        productId=product_id,
        salesDiscontinuationDate=effective,
        supportDiscontinuationDate=effective,
        comments=kwargs.get("note") or product.get("comments"),
    )
    for name, value in (
        (STATUS_ATTR, "PROD_DISCONTINUED"),
        (DISCONTINUED_ATTR, "Y"),
    ):
        try:
            await _call(
                "catalog", "createProductAttribute",
                productId=product_id,
                attrName=name,
                attrValue=value,
                attrDescription=kwargs.get("note") or "product discontinued",
            )
        except ToolException as exc:  # attribute is evidence, not a blocker
            logger.warning("discontinue marker %s not written for %s: %s",
                           name, product_id, exc)

    return {
        "intent": "product_discontinue",
        "product_id": product_id,
        "display_name": product.get("internalName") or product.get("productName"),
        "status_id": "PROD_DISCONTINUED",
        "sales_discontinuation_date": effective,
        "is_discontinued": True,
        "is_archived": False,
        "note": kwargs.get("note"),
        "service_substitution": (
            "updateProduct(salesDiscontinuationDate) + product_attribute "
            "PRODUCT_STATUS=PROD_DISCONTINUED, DISCONTINUED=Y"
        ),
    }


class ArchiveProductArgs(BaseModel):
    product_id: str = Field(..., description="Product ID")
    note: str | None = Field(None, description="Archive note / evidence")


@tool("archive_product", args_schema=ArchiveProductArgs)
async def archive_product(**kwargs) -> dict:
    """Archive a discontinued product (Clause 8.2, attribute marker)."""
    product_id = kwargs["product_id"]
    product = await _require_product(product_id)
    attributes = await _product_attributes(product_id)
    status = await _current_product_status(product_id)

    if _product_is_archived(attributes, status):
        return {
            "intent": "product_archive",
            "product_id": product_id,
            "status_id": "PROD_ARCHIVED",
            "is_discontinued": True,
            "is_archived": True,
            "precheck": "already archived (no-op)",
        }

    discontinued = status == "PROD_DISCONTINUED" or _truthy(
        attributes.get(DISCONTINUED_ATTR)
    )
    if not discontinued:
        raise ToolException(
            f"product {product_id} is not discontinued; discontinue it "
            "(Clause 8.1) before archiving"
        )

    for name, value in (
        (STATUS_ATTR, "PROD_ARCHIVED"),
        (ARCHIVED_ATTR, "Y"),
    ):
        try:
            await _call(
                "catalog", "createProductAttribute",
                productId=product_id,
                attrName=name,
                attrValue=value,
                attrDescription=kwargs.get("note") or "product archived",
            )
        except ToolException as exc:
            logger.warning("archive marker %s not written for %s: %s",
                           name, product_id, exc)

    return {
        "intent": "product_archive",
        "product_id": product_id,
        "display_name": product.get("internalName") or product.get("productName"),
        "status_id": "PROD_ARCHIVED",
        "is_discontinued": True,
        "is_archived": True,
        "note": kwargs.get("note"),
        "service_substitution": (
            "product_attribute PRODUCT_STATUS=PROD_ARCHIVED, ARCHIVED=Y"
        ),
    }


# --------------------------------------------------------------------------- #
# Tool groups - one narrow list per subagent (no cross-subagent leakage)
# --------------------------------------------------------------------------- #
CATALOGUE_TOOLS = [
    create_product,
    update_product,
    create_product_attribute,
    create_product_category,
    add_product_category_member,
    create_prod_catalog,
    add_prod_catalog_category,
    get_product,
]

PRICING_TOOLS = [
    create_product_price,
    create_product_price_rule,
    create_product_promo,
    create_product_promo_code,
    get_product_price,
]

SOURCING_TOOLS = [
    create_supplier_product,
    create_vendor_product,
    update_product_average_cost,
    create_product_gl_account,
    get_product_sourcing,
]

CLOSURE_TOOLS = [discontinue_product, archive_product]
