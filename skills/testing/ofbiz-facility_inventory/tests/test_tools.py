"""Deterministic tests for the facility & inventory tool layer.

The MCP client is never called: ``fastmcp`` is stubbed before the tools module
is imported, and only pure helpers / tool groups are exercised.
"""
from __future__ import annotations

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
# Guard-rail arithmetic (H-1 … H-3)
# --------------------------------------------------------------------------- #
def test_h1_quantity_after():
    assert tools.quantity_after(5, -2) == 3.0
    assert tools.quantity_after("5", "2.5") == 7.5
    assert tools.quantity_after(None, 4) == 4.0


def test_h2_variance_pct():
    assert tools.variance_pct(-2, 10) == -20.0
    assert tools.variance_pct(2, 0) == 0.0


def test_h3_location_key():
    assert tools.location_key("A", "01", "02", "03", "04") == "A01020304"
    assert tools.location_key() == "TLT"


def test_inventory_status_catalogue_and_terminal_set():
    assert "INV_STTS_AVAILABLE" in tools.INVENTORY_STATUSES
    assert "INV_STTS_SCRAPPED" in tools.INVENTORY_TERMINAL_STATUSES
    assert "INV_STTS_AVAILABLE" not in tools.INVENTORY_TERMINAL_STATUSES


def test_closure_markers_are_attributes():
    assert tools.CLOSED_ATTR == "CLOSED"
    assert tools.ARCHIVED_ATTR == "ARCHIVED"
    assert tools.AUDIT_CLOSED_ATTR == "AUDIT_CLOSED"
    assert tools.CALENDAR_ATTR_PREFIX == "FACILITY_CALENDAR_"


# --------------------------------------------------------------------------- #
# Tool groups — no write tool leaks across subagents
# --------------------------------------------------------------------------- #
def _names(group):
    return {getattr(t, "name", getattr(t, "__name__", "")) for t in group}


def test_tool_groups_cover_the_domain():
    assert _names(tools.FACILITY_TOOLS)
    assert _names(tools.STOCK_TOOLS)
    assert _names(tools.STOCKTAKE_TOOLS)
    assert _names(tools.CLOSURE_TOOLS) == {"close_facility_audit", "archive_facility"}


def test_write_tool_groups_are_disjoint():
    groups = {
        "facility": _names(tools.FACILITY_TOOLS),
        "stock": _names(tools.STOCK_TOOLS),
        "stocktake": _names(tools.STOCKTAKE_TOOLS),
        "closure": _names(tools.CLOSURE_TOOLS),
    }
    names = list(groups)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert groups[a].isdisjoint(groups[b]), (a, b)


def test_read_tools_stay_in_their_group():
    assert "get_facility" in _names(tools.FACILITY_TOOLS)
    assert "get_inventory_item" in _names(tools.STOCK_TOOLS)
    assert "get_facility" not in _names(tools.STOCK_TOOLS)
    assert "get_inventory_item" not in _names(tools.FACILITY_TOOLS)


@pytest.mark.parametrize(
    "name",
    [
        "create_facility",
        "create_facility_location",
        "create_facility_contact",
        "create_facility_calendar",
        "create_inventory_item",
        "create_inventory_item_detail",
        "create_inventory_transfer",
        "create_physical_inventory",
        "create_inventory_item_variance",
        "create_inventory_item_status",
        "create_inventory_item_temp_res",
        "close_facility_audit",
        "archive_facility",
    ],
)
def test_expected_tools_exist(name):
    groups = (
        tools.FACILITY_TOOLS
        + tools.STOCK_TOOLS
        + tools.STOCKTAKE_TOOLS
        + tools.CLOSURE_TOOLS
    )
    assert name in _names(groups)
