"""Guard-rail verification for the security agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-SEC rules — no LLM, no MCP.
"""
from __future__ import annotations

import support

support.bootstrap_path()

import systemonedecition as routing  # noqa: E402


def test_missing_intent_is_a_violation():
    ok, violations = routing.verify({"status": "success"})
    assert not ok
    assert "missing intent" in violations


def test_non_object_reply_is_a_violation():
    ok, violations = routing.verify(["not", "a", "dict"])
    assert not ok
    assert violations == ["reply is not an object"]


def test_user_login_without_an_id_is_a_violation():
    ok, violations = routing.verify({"intent": "user_login", "status": "success"})
    assert not ok
    assert any("user_login: user_login_id is required" in v for v in violations)


class TestRSec000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {"intent": "user_login", "status": "success", "user_login_id": "UL1001"}
        )
        assert not ok
        assert any("R-SEC-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_security_group_success_still_needs_the_approval_marker(self):
        ok, violations = routing.verify(
            {"intent": "security_group", "status": "success", "group_id": "SGADMIN"}
        )
        assert not ok
        assert any("R-SEC-000" in v for v in violations)


class TestRSecCred:
    def test_credential_field_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "approval_required": True,
                "current_password": "hunter2",
            }
        )
        assert not ok
        assert any("R-SEC-CRED" in v for v in violations)

    def test_nested_credential_field_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "approval_required": True,
                "events": [{"passwordHint": "pet name"}],
            }
        )
        assert not ok
        assert any("R-SEC-CRED" in v for v in violations)


class TestRSec001UniqueLogin:
    def test_duplicate_login_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "user_login_unique": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-001" in v for v in violations)


class TestRSec002SecurityGroup:
    def test_enabled_without_a_group_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "enabled": True,
                "has_security_group": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-002" in v for v in violations)

    def test_disabled_without_a_group_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "enabled": "N",
                "has_security_group": False,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRSec003Catalogue:
    def test_uncatalogued_permission_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "security_group_permission",
                "status": "success",
                "group_id": "SGADMIN",
                "permission_id": "OFBTOOLS_VIEW",
                "permission_exists": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-003" in v for v in violations)

    def test_catalogued_permission_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "security_group_permission",
                "status": "success",
                "group_id": "SGADMIN",
                "permission_id": "OFBTOOLS_VIEW",
                "permission_exists": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRSec004Deactivation:
    def test_deactivation_must_disable_the_login(self):
        ok, violations = routing.verify(
            {
                "intent": "deactivate_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-004" in v for v in violations)

    def test_deactivation_must_not_delete_the_row(self):
        ok, violations = routing.verify(
            {
                "intent": "deactivate_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": True,
                "row_deleted": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-004" in v for v in violations)

    def test_clean_deactivation_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "deactivate_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": True,
                "row_deleted": False,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRSec005AppendOnlyAudit:
    def test_mutated_history_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_read",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "history_mutated": True,
            }
        )
        assert not ok
        assert any("R-SEC-005" in v for v in violations)

    def test_deleted_rows_are_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_archive",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "deleted_rows": 5,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-005" in v for v in violations)

    def test_read_only_snapshot_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_archive",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "history_mutated": False,
                "deleted_rows": 0,
                "is_archived": True,
                "read_only": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRSec006Segregation:
    def test_permission_change_and_audit_read_in_one_turn_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_read",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "actions_this_turn": [
                    "assign_user_security_group",
                    "audit_user_login_history",
                ],
            }
        )
        assert not ok
        assert any("R-SEC-006" in v for v in violations)

    def test_single_action_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_read",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "actions_this_turn": ["audit_user_login_history"],
            }
        )
        assert ok, violations


class TestRSecImm:
    def test_write_on_a_disabled_login_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-SEC-IMM" in v for v in violations)

    def test_approved_reversal_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "user_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": True,
                "is_reversal": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_read_only_intent_is_not_blocked_by_imm(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_read",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "is_disabled": True,
            }
        )
        assert ok, violations


class TestClosureEvidence:
    def test_deactivate_must_report_disabled(self):
        ok, violations = routing.verify(
            {
                "intent": "deactivate_login",
                "status": "success",
                "user_login_id": "UL1001",
                "is_disabled": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 7.1" in v for v in violations)

    def test_archive_must_report_snapshot_and_read_only(self):
        ok, violations = routing.verify(
            {
                "intent": "audit_archive",
                "status": "success",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-31",
                "is_archived": False,
                "read_only": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 7.2" in v for v in violations)
