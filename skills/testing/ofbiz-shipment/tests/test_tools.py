"""Deterministic tests for the shipment tool layer (formulas + guard wiring).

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

from langchain_core.tools import ToolException  # noqa: E402

import tools.ofbiz_tools as tools  # noqa: E402


# --------------------------------------------------------------------------- #
# Formulas F-1 … F-6
# --------------------------------------------------------------------------- #
def test_f1_shipment_weight_total():
    packages = [{"weight": 10}, {"weight": "2.5"}, {}]
    assert tools.shipment_weight_total(packages) == 12.5


def test_f2_shipment_volume_total():
    packages = [
        {"boxLength": 10, "boxWidth": 10, "boxHeight": 10},
        {"boxLength": 20, "boxWidth": 10, "boxHeight": 5},
    ]
    assert tools.shipment_volume_total(packages) == 2.0


def test_f3_shipping_cost():
    estimates = [{"costEstimate": 12.5}, {"cost_estimate": "7.5"}]
    assert tools.shipping_cost(estimates) == 20.0


def test_f4_expected_delivery_date():
    assert tools.expected_delivery_date("2026-12-11", 3) == "2026-12-14"
    assert tools.expected_delivery_date("2026-12-11T08:00:00", "2") == "2026-12-13"
    assert tools.expected_delivery_date(None, 3) is None
    assert tools.expected_delivery_date("not-a-date", 3) is None


def test_f5_picklist_completion_pct():
    items = [
        {"quantity": 2, "quantityPicked": 1},
        {"quantity": 2, "quantityPicked": 1},
    ]
    assert tools.picklist_completion_pct(items) == 50.0
    assert tools.picklist_completion_pct([]) == 0.0


def test_f6_package_utilization():
    assert tools.package_utilization(5.0, 10.0) == 0.5
    assert tools.package_utilization(5.0, 0.0) == 0.0


# --------------------------------------------------------------------------- #
# State machine
# --------------------------------------------------------------------------- #
def test_shipment_status_list():
    assert set(tools.SHIPMENT_STATUSES) == {
        "SHIPMENT_INPUT",
        "SHIPMENT_PICKED",
        "SHIPMENT_PACKED",
        "SHIPMENT_SHIPPED",
        "SHIPMENT_DELIVERED",
        "SHIPMENT_CANCELLED",
    }
    assert tools.SHIPMENT_TERMINAL == {
        "SHIPMENT_DELIVERED",
        "SHIPMENT_CANCELLED",
    }


def test_terminal_states_have_no_transitions():
    assert tools.SHIPMENT_TRANSITIONS["SHIPMENT_DELIVERED"] == set()
    assert tools.SHIPMENT_TRANSITIONS["SHIPMENT_CANCELLED"] == set()


def test_allowed_transition_passes():
    tools._assert_transition("SHIPMENT_INPUT", "SHIPMENT_PICKED")
    tools._assert_transition("SHIPMENT_SHIPPED", "SHIPMENT_DELIVERED")


@pytest.mark.parametrize(
    "current,target",
    [
        ("SHIPMENT_DELIVERED", "SHIPMENT_SHIPPED"),
        ("SHIPMENT_INPUT", "SHIPMENT_PACKED"),
        ("SHIPMENT_CANCELLED", "SHIPMENT_INPUT"),
        ("", "SHIPMENT_PICKED"),
    ],
)
def test_illegal_transition_is_rejected(current, target):
    with pytest.raises(ToolException):
        tools._assert_transition(current, target)


def test_closure_markers_are_attributes():
    assert tools.CLOSED_ATTR == "CLOSED"
    assert tools.ARCHIVED_ATTR == "ARCHIVED"


# --------------------------------------------------------------------------- #
# Tool groups — no write tool leaks across subagents
# --------------------------------------------------------------------------- #
def _names(group):
    return {getattr(t, "name", getattr(t, "__name__", "")) for t in group}


def test_tool_groups_cover_the_domain():
    assert _names(tools.OUTBOUND_TOOLS)
    assert _names(tools.PACKING_TOOLS)
    assert _names(tools.DELIVERY_TOOLS)
    assert _names(tools.CLOSURE_TOOLS) == {"close_shipment", "archive_shipment"}


def test_write_tool_groups_are_disjoint():
    groups = {
        "outbound": _names(tools.OUTBOUND_TOOLS) - {"get_shipment"},
        "packing": _names(tools.PACKING_TOOLS),
        "delivery": _names(tools.DELIVERY_TOOLS) - {"get_shipment"},
        "closure": _names(tools.CLOSURE_TOOLS),
    }
    names = list(groups)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert groups[a].isdisjoint(groups[b]), (a, b)


def test_get_shipment_is_the_only_shared_read_tool():
    assert "get_shipment" in _names(tools.OUTBOUND_TOOLS)
    assert "get_shipment" in _names(tools.DELIVERY_TOOLS)
    assert "get_shipment" not in _names(tools.PACKING_TOOLS)
    assert "get_shipment" not in _names(tools.CLOSURE_TOOLS)
