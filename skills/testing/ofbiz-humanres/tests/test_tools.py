"""Tool-group and redaction tests for the human-resources agent.

The live tool layer talks to the MCP server. These tests stub ``fastmcp`` (when
it is not installed) and only inspect module-level state: the per-subagent tool
groups, the PII redaction helpers and the pure validators. No network.
"""
from __future__ import annotations

import importlib.util
import sys
import types

import pytest

import support

support.bootstrap_path()


def _install_fastmcp_stub() -> None:
    if importlib.util.find_spec("fastmcp") is not None:
        return
    module = types.ModuleType("fastmcp")

    class Client:  # pragma: no cover - import-time placeholder
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

    module.Client = Client
    sys.modules["fastmcp"] = module


_install_fastmcp_stub()
pytest.importorskip("langchain_core.tools")
pytest.importorskip("pydantic")

import tools.ofbiz_tools as hr_tools  # noqa: E402


GROUPS = {
    "employment": hr_tools.EMPLOYMENT_TOOLS,
    "performance": hr_tools.PERFORMANCE_TOOLS,
    "leave": hr_tools.LEAVE_TOOLS,
    "closure": hr_tools.CLOSURE_TOOLS,
}


def _names(group):
    return {getattr(tool, "name", getattr(tool, "__name__", "")) for tool in group}


def test_every_group_is_non_empty():
    for group, tools in GROUPS.items():
        assert tools, f"{group} tool group is empty"


def test_groups_do_not_overlap():
    seen: dict[str, str] = {}
    for group, tools in GROUPS.items():
        for name in _names(tools):
            assert name not in seen, f"{name} appears in {seen.get(name)} and {group}"
            seen[name] = group


def test_closure_group_holds_exactly_the_two_terminal_tools():
    assert _names(hr_tools.CLOSURE_TOOLS) == {
        "close_payroll_period",
        "archive_hr_record",
    }


def test_employment_group_covers_employment_and_pay():
    names = _names(hr_tools.EMPLOYMENT_TOOLS)
    assert {
        "create_employment",
        "update_employment",
        "create_empl_position",
        "create_empl_position_fulfillment",
        "create_pay_grade",
        "create_salary_step",
        "create_pay_history",
    } <= names


def test_performance_group_covers_reviews_and_training():
    names = _names(hr_tools.PERFORMANCE_TOOLS)
    assert {
        "create_perf_review",
        "create_perf_review_item",
        "create_person_training",
        "update_training_status",
    } <= names


def test_leave_group_covers_leave_and_termination():
    names = _names(hr_tools.LEAVE_TOOLS)
    assert {
        "create_empl_leave",
        "update_empl_leave",
        "update_empl_leave_status",
        "terminate_employment",
        "create_termination_type",
        "create_termination_reason",
    } <= names


def test_redact_drops_every_pii_key():
    row = {
        "partyId": "E10000",
        "firstName": "Ada",
        "lastName": "Lovelace",
        "socialSecurityNumber": "000-00-0000",
        "emailAddress": "ada@example.com",
        "accountNumber": "12345678",
        "statusId": "EMPL_ACTIVE",
    }
    cleaned = hr_tools._redact(row)
    assert cleaned == {"partyId": "E10000", "statusId": "EMPL_ACTIVE"}


def test_pii_keys_cover_identity_contact_and_bank_data():
    keys = hr_tools._PII_KEYS
    for required in (
        "firstName",
        "lastName",
        "socialSecurityNumber",
        "birthDate",
        "emailAddress",
        "contactNumber",
        "address1",
        "accountNumber",
        "routingNumber",
    ):
        assert required in keys


class TestValidators:
    def test_window_rejects_reversed_dates(self):
        with pytest.raises(Exception):
            hr_tools._validate_window("2026-02-01", "2026-01-01")

    def test_window_accepts_ordered_dates(self):
        hr_tools._validate_window("2026-01-01", "2026-02-01")

    def test_window_accepts_missing_bounds(self):
        hr_tools._validate_window(None, "2026-02-01")
        hr_tools._validate_window("2026-01-01", None)
