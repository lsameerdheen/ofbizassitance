"""Deterministic tests for the party tool layer.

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
# R-PARTY-001 party-kind resolution
# --------------------------------------------------------------------------- #
def test_party_type_predicates():
    assert tools.is_person_party_type("person")
    assert tools.is_person_party_type("EMPLOYEE")
    assert not tools.is_person_party_type("PARTY_GROUP")
    assert tools.is_group_party_type("COMPANY")
    assert tools.is_group_party_type("division")
    assert not tools.is_group_party_type("PERSON")


def test_resolve_explicit_person_normalises_to_person():
    assert tools.resolve_party_type("EMPLOYEE") == "PERSON"


def test_resolve_group_subtype_is_preserved():
    assert tools.resolve_party_type("company") == "COMPANY"
    assert tools.resolve_party_type("DIVISION") == "DIVISION"


def test_resolve_infers_person_from_a_name():
    assert tools.resolve_party_type(None, first_name="Ada") == "PERSON"
    assert tools.resolve_party_type(None, last_name="Lovelace") == "PERSON"


def test_resolve_infers_group_from_a_group_name():
    assert tools.resolve_party_type(None, group_name="Acme") == "PARTY_GROUP"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"first_name": "Ada", "group_name": "Acme"},
        {},
    ],
)
def test_resolve_rejects_ambiguous_or_empty(kwargs):
    with pytest.raises(tools.ToolException):
        tools.resolve_party_type(None, **kwargs)


def test_resolve_rejects_an_unknown_type():
    with pytest.raises(tools.ToolException):
        tools.resolve_party_type("ROBOT")


# --------------------------------------------------------------------------- #
# R-PARTY-003 relationship acyclicity
# --------------------------------------------------------------------------- #
def test_self_edge_is_a_cycle():
    assert tools.would_create_cycle([], "A", "A")


def test_indirect_cycle_is_detected():
    edges = [("A", "B"), ("B", "C")]
    assert tools.would_create_cycle(edges, "C", "A")
    assert not tools.would_create_cycle(edges, "A", "C")


def test_unrelated_edge_is_not_a_cycle():
    assert not tools.would_create_cycle([("A", "B")], "C", "D")


# --------------------------------------------------------------------------- #
# Contact-mech inference and truthiness helpers
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "kwargs,expected",
    [
        ({"contact_mech_type_id": "telecom_number"}, "TELECOM_NUMBER"),
        ({"email_address": "ada@example.com"}, "EMAIL_ADDRESS"),
        ({"contact_number": "555-0100"}, "TELECOM_NUMBER"),
        ({"city": "Austin"}, "POSTAL_ADDRESS"),
        ({"address1": "1 Main St"}, "POSTAL_ADDRESS"),
        ({}, "OTHER"),
    ],
)
def test_infer_contact_mech_type(kwargs, expected):
    assert tools._infer_contact_mech_type(kwargs) == expected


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
# Status catalogue / R-PARTY-IMM
# --------------------------------------------------------------------------- #
def test_party_status_catalogue_and_terminal_set():
    assert set(tools.PARTY_STATUSES) == {
        "PARTY_ENABLED",
        "PARTY_DISABLED",
        "PARTY_ARCHIVED",
    }
    assert {"PARTY_DISABLED", "PARTY_ARCHIVED"} <= tools.PARTY_TERMINAL_STATUSES
    assert "PARTY_ENABLED" not in tools.PARTY_TERMINAL_STATUSES


def test_closure_markers_are_attributes():
    assert tools.ARCHIVED_ATTR == "ARCHIVED"
    assert tools.DISABLED_ATTR == "DISABLED"


def test_party_is_archived_from_attribute_or_status():
    assert tools._party_is_archived({tools.ARCHIVED_ATTR: "Y"}, "PARTY_ENABLED")
    assert tools._party_is_archived({}, "PARTY_ARCHIVED")
    assert not tools._party_is_archived({}, "PARTY_ENABLED")


# --------------------------------------------------------------------------- #
# Tool groups — no write tool leaks across subagents
# --------------------------------------------------------------------------- #
def _names(group):
    return {getattr(t, "name", getattr(t, "__name__", "")) for t in group}


def test_tool_groups_cover_the_domain():
    assert _names(tools.PARTY_TOOLS) == {
        "create_party",
        "create_party_role",
        "create_party_classification",
        "create_party_identification",
        "update_party",
        "get_party",
    }
    assert _names(tools.CONTACT_TOOLS) == {
        "create_contact_mech",
        "create_party_relationship",
        "get_party_contacts",
    }
    assert _names(tools.VENDOR_TOOLS) == {
        "onboard_vendor",
        "rate_supplier",
        "create_supplier_rating_type",
        "get_supplier_profile",
    }
    assert _names(tools.CLOSURE_TOOLS) == {"deactivate_party", "archive_party"}


def test_write_tool_groups_are_disjoint():
    groups = {
        "party": _names(tools.PARTY_TOOLS),
        "contact": _names(tools.CONTACT_TOOLS),
        "vendors": _names(tools.VENDOR_TOOLS),
        "closure": _names(tools.CLOSURE_TOOLS),
    }
    names = list(groups)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert groups[a].isdisjoint(groups[b]), (a, b)


def test_read_tools_stay_in_their_group():
    assert "get_party" in _names(tools.PARTY_TOOLS)
    assert "get_party_contacts" in _names(tools.CONTACT_TOOLS)
    assert "get_supplier_profile" in _names(tools.VENDOR_TOOLS)
    assert "onboard_vendor" not in _names(tools.PARTY_TOOLS)


@pytest.mark.parametrize(
    "name",
    [
        "create_party",
        "create_party_role",
        "create_party_classification",
        "create_party_identification",
        "update_party",
        "get_party",
        "create_contact_mech",
        "create_party_relationship",
        "get_party_contacts",
        "onboard_vendor",
        "rate_supplier",
        "create_supplier_rating_type",
        "get_supplier_profile",
        "deactivate_party",
        "archive_party",
    ],
)
def test_expected_tools_exist(name):
    groups = (
        tools.PARTY_TOOLS
        + tools.CONTACT_TOOLS
        + tools.VENDOR_TOOLS
        + tools.CLOSURE_TOOLS
    )
    assert name in _names(groups)
