"""Tool-group, redaction and validator tests for the security agent.

The live tool layer talks to the MCP server. These tests stub ``fastmcp`` (when
it is not installed) and only inspect module-level state: the per-subagent tool
groups, the credential/PII redaction helpers and the pure validators. No
network.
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

import tools.ofbiz_tools as sec_tools  # noqa: E402


GROUPS = {
    "identity": sec_tools.IDENTITY_TOOLS,
    "access": sec_tools.ACCESS_TOOLS,
    "closure": sec_tools.CLOSURE_TOOLS,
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
    assert _names(sec_tools.CLOSURE_TOOLS) == {
        "deactivate_login",
        "archive_audit_log",
    }


def test_identity_group_covers_logins_groups_and_permissions():
    names = _names(sec_tools.IDENTITY_TOOLS)
    assert {
        "create_user_login",
        "update_user_login",
        "create_security_group",
        "update_security_group",
        "create_security_permission",
        "create_security_group_permission",
        "get_user_login",
        "get_security_group",
    } <= names


def test_access_group_covers_membership_and_audit():
    names = _names(sec_tools.ACCESS_TOOLS)
    assert {
        "assign_user_security_group",
        "update_user_security_group",
        "remove_user_security_group",
        "list_user_security_groups",
        "audit_user_login_history",
    } <= names


def test_redact_drops_pii_and_credentials():
    row = {
        "userLoginId": "UL1001",
        "enabled": "Y",
        "userFullName": "Ada Lovelace",
        "emailAddress": "ada@example.com",
        "currentPassword": "hunter2",
        "passwordHint": "pet name",
        "externalAuthId": "ldap-ada",
    }
    cleaned = sec_tools._redact(row)
    assert cleaned == {"userLoginId": "UL1001", "enabled": "Y"}


def test_pii_keys_cover_identity_and_contact_data():
    keys = sec_tools._PII_KEYS
    for required in (
        "userFullName",
        "firstName",
        "lastName",
        "socialSecurityNumber",
        "birthDate",
        "emailAddress",
        "contactNumber",
        "address1",
        "passportNumber",
    ):
        assert required in keys


def test_credential_keys_cover_password_session_and_directory_data():
    keys = sec_tools._CREDENTIAL_KEYS
    for required in (
        "currentPassword",
        "currentPasswordVerify",
        "passwordHint",
        "passwordUsed",
        "sessionData",
        "externalAuthId",
        "userLdapDn",
    ):
        assert required in keys


class TestAssertNoCredentials:
    def test_credentials_raise(self):
        with pytest.raises(Exception):
            sec_tools.assert_no_credentials(
                {"user_login_id": "UL1001", "currentPassword": "hunter2"}
            )

    def test_nested_credentials_raise(self):
        with pytest.raises(Exception):
            sec_tools.assert_no_credentials(
                {"events": [{"password_used": "hunter2"}]}
            )

    def test_clean_payload_passes(self):
        sec_tools.assert_no_credentials(
            {"user_login_id": "UL1001", "enabled": "Y", "group_ids": []}
        )


class TestValidators:
    def test_window_rejects_reversed_dates(self):
        with pytest.raises(Exception):
            sec_tools._validate_window("2026-02-01", "2026-01-01")

    def test_window_accepts_ordered_dates(self):
        sec_tools._validate_window("2026-01-01", "2026-02-01")

    def test_window_accepts_missing_bounds(self):
        sec_tools._validate_window(None, "2026-02-01")
        sec_tools._validate_window("2026-01-01", None)

    def test_flag_normalises_booleans(self):
        assert sec_tools._flag(True) == "Y"
        assert sec_tools._flag("yes") == "Y"
        assert sec_tools._flag(False) == "N"
        assert sec_tools._flag(None) == "N"

    def test_active_keeps_open_and_future_rows(self):
        rows = [
            {"groupId": "SGOPEN"},
            {"groupId": "SGFUTURE", "thruDate": "2999-01-01T00:00:00+00:00"},
            {"groupId": "SGEXPIRED", "thruDate": "2000-01-01T00:00:00+00:00"},
        ]
        active = sec_tools._active(rows)
        assert [r["groupId"] for r in active] == ["SGOPEN", "SGFUTURE"]

    def test_audit_id_is_a_stable_audit_handle(self):
        assert sec_tools._audit_id("2026-01-01", "2026-01-31", 3).startswith("AUDIT-")
        assert sec_tools._audit_id(
            "2026-01-01", "2026-01-31", 3
        ) == sec_tools._audit_id("2026-01-01", "2026-01-31", 3)
