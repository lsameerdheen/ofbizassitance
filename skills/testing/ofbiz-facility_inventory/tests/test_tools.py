"""Deterministic tests for the facility & inventory tool layer.

The MCP client is never called: ``fastmcp`` and ``langchain.mcp`` are stubbed
before the tools module is imported. The real module still runs its import-time
startup coroutine, but both async context managers are no-ops here, so there is
no Redis, Qdrant, MCP, LLM, or OFBiz dependency.
"""
from __future__ import annotations

import sys
import types

import pytest

import support


class _AsyncNoop:  # pragma: no cover - test infrastructure only
    """Async context manager with an empty ``list_tools`` result."""

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def list_tools(self):
        return []


_fastmcp = types.ModuleType("fastmcp")
_fastmcp.Client = _AsyncNoop
sys.modules["fastmcp"] = _fastmcp

_langchain_mcp = types.ModuleType("langchain.mcp")
_langchain_mcp.MCPAdapter = _AsyncNoop
sys.modules["langchain.mcp"] = _langchain_mcp

support.bootstrap_path()

import tools.ofbiz_tools as tools  # noqa: E402

EXPECTED_TOOLS = {
    "create_facility",
    "create_facility_location",
    "create_facility_contact_mech",
    "create_facility_calendar",
    "create_inventory_item",
    "create_inventory_item_detail",
    "create_inventory_transfer",
    "create_physical_inventory",
    "create_inventory_item_variance",
}


def _exported_tool_names() -> set[str]:
    names: set[str] = set()
    for name in EXPECTED_TOOLS:
        candidate = getattr(tools, name, None)
        tool_name = getattr(candidate, "name", None)
        if tool_name:
            names.add(str(tool_name))
    return names


def test_import_time_mcp_startup_is_offline():
    assert tools.LANGCHAIN_CLIENT_OFBIZ_TOOLS == []
    assert isinstance(tools.OFBIZ_MCP_CLIENT, _AsyncNoop)


def test_expected_tools_are_exported_as_langchain_tools():
    names = _exported_tool_names()
    assert names == EXPECTED_TOOLS
    for name in EXPECTED_TOOLS:
        candidate = getattr(tools, name)
        assert isinstance(candidate, tools.BaseTool)
        assert candidate.args_schema is not None


def test_write_tools_have_typed_argument_models():
    arg_models = [
        tools.CreateFacilityArgs,
        tools.CreateFacilityLocationArgs,
        tools.CreateFacilityContactMechArgs,
        tools.CreateFacilityCalendarArgs,
        tools.CreateInventoryItemArgs,
        tools.CreateInventoryItemDetailArgs,
        tools.CreateInventoryTransferArgs,
        tools.CreatePhysicalInventoryArgs,
        tools.CreateInventoryItemVarianceArgs,
    ]
    for model in arg_models:
        assert model.model_fields


def test_mcp_url_is_configurable():
    assert tools.MCP_SERVER_URL
    assert isinstance(tools.TIMEOUT, object)


@pytest.mark.parametrize("name", sorted(EXPECTED_TOOLS))
def test_each_tool_has_a_description(name):
    candidate = getattr(tools, name)
    assert candidate.description
