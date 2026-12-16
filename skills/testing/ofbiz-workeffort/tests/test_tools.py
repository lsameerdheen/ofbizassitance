"""Tool-group, redaction and validator tests for the work-effort agent.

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

import tools.ofbiz_tools as we_tools  # noqa: E402


GROUPS = {
    "work": we_tools.WORK_TOOLS,
    "time": we_tools.TIME_TOOLS,
    "progress": we_tools.PROGRESS_TOOLS,
    "closure": we_tools.CLOSURE_TOOLS,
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


def test_closure_group_holds_exactly_the_two_closure_tools():
    assert _names(we_tools.CLOSURE_TOOLS) == {
        "close_work_effort",
        "archive_work_effort",
    }


def test_work_group_covers_efforts_assignments_and_assocs():
    names = _names(we_tools.WORK_TOOLS)
    assert {
        "create_work_effort",
        "update_work_effort",
        "assign_work_effort",
        "unassign_work_effort",
        "link_work_efforts",
        "get_work_effort",
    } <= names


def test_time_group_covers_entries_timesheets_and_approval():
    names = _names(we_tools.TIME_TOOLS)
    assert {
        "create_time_entry",
        "update_time_entry",
        "create_timesheet",
        "approve_timesheet",
        "get_timesheet",
    } <= names


def test_time_group_has_no_duplicate_create_time_entry():
    names = [getattr(t, "name", getattr(t, "__name__", "")) for t in we_tools.TIME_TOOLS]
    assert names.count("create_time_entry") == 1


def test_progress_group_covers_status_and_reporting():
    assert _names(we_tools.PROGRESS_TOOLS) == {
        "update_work_effort_status",
        "report_work_effort",
    }


def test_redact_drops_work_effort_pii():
    row = {
        "workEffortId": "WE1001",
        "currentStatusId": "WORK_EFFORT_IN_PROGRESS",
        "workEffortName": "Secret acquisition plan",
        "description": "Confidential description",
        "userFullName": "Ada Lovelace",
        "emailAddress": "ada@example.com",
        "comments": "internal note",
    }
    cleaned = we_tools._redact(row)
    assert cleaned == {
        "workEffortId": "WE1001",
        "currentStatusId": "WORK_EFFORT_IN_PROGRESS",
    }


def test_pii_keys_cover_effort_content_and_party_data():
    keys = we_tools._PII_KEYS
    for required in (
        "workEffortName",
        "description",
        "specialTerms",
        "userFullName",
        "firstName",
        "lastName",
        "socialSecurityNumber",
        "birthDate",
        "emailAddress",
        "contactNumber",
        "address1",
        "comments",
    ):
        assert required in keys


class TestValidators:
    def test_window_rejects_reversed_dates(self):
        with pytest.raises(Exception):
            we_tools._validate_window("2026-02-01", "2026-01-01")

    def test_window_rejects_equal_dates(self):
        with pytest.raises(Exception):
            we_tools._validate_window("2026-01-01", "2026-01-01")

    def test_window_accepts_ordered_dates(self):
        we_tools._validate_window("2026-01-01", "2026-02-01")

    def test_window_accepts_missing_bounds(self):
        we_tools._validate_window(None, "2026-02-01")
        we_tools._validate_window("2026-01-01", None)

    def test_terminal_status_recognition(self):
        assert we_tools._is_terminal("WORK_EFFORT_COMPLETED")
        assert we_tools._is_terminal("work_effort_cancelled")
        assert not we_tools._is_terminal("WORK_EFFORT_IN_PROGRESS")
        assert not we_tools._is_terminal(None)

    def test_approved_timesheet_recognition(self):
        assert we_tools._is_approved_timesheet({"statusId": "TS_APPROVED"})
        assert not we_tools._is_approved_timesheet({"statusId": "TS_CREATED"})
        assert not we_tools._is_approved_timesheet({})

    def test_active_keeps_open_and_future_rows(self):
        rows = [
            {"partyId": "E10000"},
            {"partyId": "E20000", "thruDate": "2999-01-01T00:00:00+00:00"},
            {"partyId": "E30000", "thruDate": "2000-01-01T00:00:00+00:00"},
        ]
        active = we_tools._active(rows)
        assert [r["partyId"] for r in active] == ["E10000", "E20000"]

    def test_clean_drops_none_values(self):
        assert we_tools._clean({"a": 1, "b": None, "c": "x"}) == {"a": 1, "c": "x"}

    def test_archive_id_is_a_stable_archive_handle(self):
        first = we_tools._archive_id("WE1001")
        assert first.startswith("WEARCH-")
        assert first == we_tools._archive_id("WE1001")


class TestCheckHours:
    def test_positive_hours_pass(self):
        assert we_tools._check_hours(8, 0) == 8.0

    def test_zero_hours_raise(self):
        with pytest.raises(Exception):
            we_tools._check_hours(0, 0)

    def test_negative_hours_raise(self):
        with pytest.raises(Exception):
            we_tools._check_hours(-1, 0)

    def test_single_entry_over_24_hours_raises(self):
        with pytest.raises(Exception):
            we_tools._check_hours(25, 0)

    def test_daily_total_over_24_hours_raises(self):
        with pytest.raises(Exception):
            we_tools._check_hours(8, 20)

    def test_non_numeric_hours_raise(self):
        with pytest.raises(Exception):
            we_tools._check_hours("eight", 0)


class TestRows:
    def test_plain_list_is_returned(self):
        rows = [{"workEffortId": "WE1001"}]
        assert we_tools._rows(rows) == rows

    def test_entity_list_is_unwrapped(self):
        result = {"_ENTITY_LIST_": [{"workEffortId": "WE1001"}]}
        assert we_tools._rows(result) == [{"workEffortId": "WE1001"}]

    def test_raw_json_is_parsed(self):
        result = {"raw": '[{"workEffortId": "WE1002"}]'}
        assert we_tools._rows(result) == [{"workEffortId": "WE1002"}]

    def test_empty_result_is_empty(self):
        assert we_tools._rows({}) == []
        assert we_tools._rows(None) == []
