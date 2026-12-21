"""Guard-rail verification for the work-effort agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-WE rules - no LLM, no MCP.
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


def test_work_effort_without_an_id_is_a_violation():
    ok, violations = routing.verify({"intent": "work_effort", "status": "success"})
    assert not ok
    assert any("work_effort: work_effort_id is required" in v for v in violations)


def test_timesheet_without_an_id_is_a_violation():
    ok, violations = routing.verify({"intent": "timesheet", "status": "success"})
    assert not ok
    assert any("timesheet: timesheet_id is required" in v for v in violations)


class TestRWe000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {"intent": "time_entry", "status": "SUCCESS", "time_entry_id": "TE1001"}
        )
        assert not ok
        assert any("R-WE-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "time_entry",
                "status": "SUCCESS",
                "time_entry_id": "TE1001",
                "hours": 8,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_read_success_does_not_need_approval(self):
        ok, violations = routing.verify(
            {"intent": "work_effort_report", "status": "SUCCESS", "work_effort_id": "WE1001"}
        )
        assert ok, violations


class TestRWe001Window:
    def test_from_date_after_thru_date_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "from_date": "2026-03-10",
                "thru_date": "2026-03-01",
            }
        )
        assert not ok
        assert any("R-WE-001" in v for v in violations)

    def test_equal_dates_are_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "from_date": "2026-03-01",
                "thru_date": "2026-03-01",
            }
        )
        assert any("R-WE-001" in v for v in violations)

    def test_explicit_invalid_window_flag_is_a_violation(self):
        ok, violations = routing.verify(
            {"intent": "work_effort", "status": "SUCCESS", "work_effort_id": "WE1001",
             "valid_window": False}
        )
        assert any("R-WE-001" in v for v in violations)

    def test_ordered_window_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "from_date": "2026-03-01",
                "thru_date": "2026-03-10",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRWe002Hours:
    def test_zero_hours_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "time_entry",
                "status": "SUCCESS",
                "time_entry_id": "TE1001",
                "hours": 0,
                "approval_required": True,
            }
        )
        assert any("R-WE-002" in v for v in violations)

    def test_more_than_24_hours_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "time_entry",
                "status": "SUCCESS",
                "time_entry_id": "TE1001",
                "hours": 25,
                "approval_required": True,
            }
        )
        assert any("R-WE-002" in v for v in violations)

    def test_daily_total_over_24_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "time_entry",
                "status": "SUCCESS",
                "time_entry_id": "TE1001",
                "hours": 8,
                "daily_total_hours": 30,
                "approval_required": True,
            }
        )
        assert any("cannot log more than 24 hours" in v for v in violations)


class TestRWe003Timesheet:
    def test_approved_timesheet_must_lock_entries(self):
        ok, violations = routing.verify(
            {
                "intent": "timesheet",
                "status": "SUCCESS",
                "timesheet_id": "TS1001",
                "timesheet_approved": True,
                "time_entries_locked": False,
                "approval_required": True,
            }
        )
        assert any("R-WE-003" in v for v in violations)

    def test_time_entry_change_under_approved_timesheet_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "time_entry",
                "status": "SUCCESS",
                "time_entry_id": "TE1001",
                "hours": 8,
                "timesheet_approved": True,
                "locked": False,
                "approval_required": True,
            }
        )
        assert any("R-WE-003" in v for v in violations)


class TestRWe004Status:
    def test_returning_to_a_terminal_status_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_status",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "status_id": "WORK_EFFORT_COMPLETED",
                "returned_to_terminal": True,
                "approval_required": True,
            }
        )
        assert any("R-WE-004" in v for v in violations)

    def test_terminal_regression_flag_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_status",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "status_id": "WORK_EFFORT_IN_PROGRESS",
                "terminal_regressed": True,
                "approval_required": True,
            }
        )
        assert any("R-WE-004" in v for v in violations)


class TestRWe005Assoc:
    def test_association_cycle_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_assoc",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "related_work_effort_id": "WE1002",
                "assoc_cycle": True,
                "approval_required": True,
            }
        )
        assert any("R-WE-005" in v for v in violations)

    def test_acyclic_association_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_assoc",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "related_work_effort_id": "WE1002",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRWeImm:
    def test_write_on_terminal_work_effort_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_status",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "status_id": "WORK_EFFORT_IN_PROGRESS",
                "is_terminal": True,
                "approval_required": True,
            }
        )
        assert any("R-WE-IMM" in v for v in violations)

    def test_reversal_on_terminal_work_effort_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_status",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "status_id": "WORK_EFFORT_IN_PROGRESS",
                "is_terminal": True,
                "is_reversal": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_read_on_terminal_work_effort_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "work_effort_report",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_terminal": True,
            }
        )
        assert ok, violations


class TestClosure:
    def test_close_without_closure_evidence_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "close_work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_closed": False,
                "approval_required": True,
            }
        )
        assert any("Clause 8.1" in v for v in violations)

    def test_close_with_evidence_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "close_work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_closed": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_archive_without_marker_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_archived": False,
                "approval_required": True,
            }
        )
        assert any("Clause 8.2" in v for v in violations)

    def test_archive_that_deletes_the_row_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_archived": True,
                "row_deleted": True,
                "approval_required": True,
            }
        )
        assert any("must not delete" in v for v in violations)

    def test_archive_with_marker_and_retention_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_work_effort",
                "status": "SUCCESS",
                "work_effort_id": "WE1001",
                "is_archived": True,
                "row_deleted": False,
                "approval_required": True,
            }
        )
        assert ok, violations
