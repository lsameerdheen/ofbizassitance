"""Deterministic tests for the product tool layer.

The MCP client is never called: ``fastmcp`` is stubbed before the tools module
is imported, and only pure helpers / tool groups are exercised.
"""
from __future__ import annotations

import asyncio
import sys
import types

import pytest

import support

# The tools module imports ``fastmcp.Client`` at module import; the offline
# suite has no MCP stack, so install a do-nothing stub first.
if "fastmcp" not in sys.modules:
    _fastmcp = types.ModuleType("fastmcp")

    class _Client:  # pragma: no cover - never instantiated here
        def __init__(self, *args, **kwargs):
            pass

    _fastmcp.Client = _Client
    sys.modules["fastmcp"] = _fastmcp

support.bootstrap_path()

import tools.ofbiz_tools as tools  # noqa: E402


# --------------------------------------------------------------------------- #
# R-PROD-003 date-window guard-rail
# --------------------------------------------------------------------------- #
def test_window_is_accepted_when_open_ended():
    tools._validate_window(None, "2026-01-01")
    tools._validate_window("2026-01-01", None)
    tools._validate_window(None, None)


def test_window_is_accepted_when_ordered():
    tools._validate_window("2026-01-01", "2026-02-01")


@pytest.mark.parametrize(
    "from_date,thru_date",
    [
        ("2026-02-01", "2026-01-01"),
        ("2026-01-01", "2026-01-01"),
        ("2026-01-01T10:00:00", "2026-01-01T09:00:00"),
    ],
)
def test_window_is_rejected_when_out_of_order(from_date, thru_date):
    with pytest.raises(tools.ToolException, match="R-PROD-003"):
        tools._validate_window(from_date, thru_date)


# --------------------------------------------------------------------------- #
# A-3 price tolerance guard-rail
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "previous,new,expected",
    [
        (10.0, 10.5, False),
        (10.0, 12.0, True),
        (100.0, 79.0, True),
        (0, 0, False),
        (0, 1, True),
        (None, 10, False),
        (10, None, False),
        ("not-a-number", 10, False),
    ],
)
def test_exceeds_tolerance(previous, new, expected):
    assert tools._exceeds_tolerance(previous, new) is expected


# --------------------------------------------------------------------------- #
# Small coercion helpers
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("value", ["Y", "yes", "true", "1", True])
def test_truthy_true(value):
    assert tools._truthy(value)


@pytest.mark.parametrize("value", ["N", "", None, "0", False])
def test_truthy_false(value):
    assert not tools._truthy(value)


def test_num_coerces_and_defaults():
    assert tools._num("2.5") == 2.5
    assert tools._num(None, 4) == 4.0
    assert tools._num("not-a-number", 7) == 7.0


# --------------------------------------------------------------------------- #
# Status catalogue / R-PROD-IMM
# --------------------------------------------------------------------------- #
def test_product_status_catalogue_and_terminal_set():
    assert set(tools.PRODUCT_STATUSES) == {
        "PROD_ENABLED",
        "PROD_DISCONTINUED",
        "PROD_ARCHIVED",
    }
    assert {"PROD_DISCONTINUED", "PROD_ARCHIVED"} <= tools.PRODUCT_TERMINAL_STATUSES
    assert "PROD_ENABLED" not in tools.PRODUCT_TERMINAL_STATUSES


def test_closure_markers_are_attributes():
    assert tools.STATUS_ATTR == "PRODUCT_STATUS"
    assert tools.DISCONTINUED_ATTR == "DISCONTINUED"
    assert tools.ARCHIVED_ATTR == "ARCHIVED"


def test_product_is_archived_from_attribute_or_status():
    assert tools._product_is_archived({tools.ARCHIVED_ATTR: "Y"}, "PROD_ENABLED")
    assert tools._product_is_archived({}, "PROD_ARCHIVED")
    assert not tools._product_is_archived({}, "PROD_ENABLED")


def test_non_negative_price_types_cover_purchase_and_average_cost():
    assert tools.NON_NEGATIVE_PRICE_TYPES == {"PURCHASE", "AVERAGE_COST"}


# --------------------------------------------------------------------------- #
# A-2 - the GL mapping write is rejected with no MCP call
# --------------------------------------------------------------------------- #
def test_gl_account_tool_rejects_the_cross_domain_write():
    entrypoint = getattr(tools.create_product_gl_account, "coroutine", None)
    if entrypoint is None:  # pragma: no cover - depends on LangChain version
        entrypoint = tools.create_product_gl_account.func
    with pytest.raises(tools.ToolException, match="R-PROD-005"):
        asyncio.run(
            entrypoint(
                product_id="10001",
                organization_party_id="COMPANY",
                gl_account_type_id="SALES",
                gl_account_id="4000",
            )
        )


# --------------------------------------------------------------------------- #
# Tool groups - no write tool leaks across subagents
# --------------------------------------------------------------------------- #
def _names(group):
    return {getattr(t, "name", getattr(t, "__name__", "")) for t in group}


def test_tool_groups_cover_the_domain():
    assert _names(tools.CATALOGUE_TOOLS) == {
        "create_product",
        "update_product",
        "create_product_attribute",
        "create_product_category",
        "add_product_category_member",
        "create_prod_catalog",
        "add_prod_catalog_category",
        "get_product",
    }
    assert _names(tools.PRICING_TOOLS) == {
        "create_product_price",
        "create_product_price_rule",
        "create_product_promo",
        "create_product_promo_code",
        "get_product_price",
    }
    assert _names(tools.SOURCING_TOOLS) == {
        "create_supplier_product",
        "create_vendor_product",
        "update_product_average_cost",
        "create_product_gl_account",
        "get_product_sourcing",
    }
    assert _names(tools.CLOSURE_TOOLS) == {"discontinue_product", "archive_product"}


def test_write_tool_groups_are_disjoint():
    groups = {
        "catalogue": _names(tools.CATALOGUE_TOOLS),
        "pricing": _names(tools.PRICING_TOOLS),
        "sourcing": _names(tools.SOURCING_TOOLS),
        "closure": _names(tools.CLOSURE_TOOLS),
    }
    names = list(groups)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert groups[a].isdisjoint(groups[b]), (a, b)


def test_read_tools_stay_in_their_group():
    assert "get_product" in _names(tools.CATALOGUE_TOOLS)
    assert "get_product_price" in _names(tools.PRICING_TOOLS)
    assert "get_product_sourcing" in _names(tools.SOURCING_TOOLS)
    assert "create_product_price" not in _names(tools.CATALOGUE_TOOLS)


@pytest.mark.parametrize(
    "name",
    [
        "create_product",
        "update_product",
        "create_product_attribute",
        "create_product_category",
        "add_product_category_member",
        "create_prod_catalog",
        "add_prod_catalog_category",
        "get_product",
        "create_product_price",
        "create_product_price_rule",
        "create_product_promo",
        "create_product_promo_code",
        "get_product_price",
        "create_supplier_product",
        "create_vendor_product",
        "update_product_average_cost",
        "create_product_gl_account",
        "get_product_sourcing",
        "discontinue_product",
        "archive_product",
    ],
)
def test_expected_tools_exist(name):
    groups = (
        tools.CATALOGUE_TOOLS
        + tools.PRICING_TOOLS
        + tools.SOURCING_TOOLS
        + tools.CLOSURE_TOOLS
    )
    assert name in _names(groups)
