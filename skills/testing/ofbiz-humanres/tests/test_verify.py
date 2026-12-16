"""Guard-rail verification for the human-resources agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-HR rules — no LLM, no MCP.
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


def test_employment_without_party_id_is_a_violation():
    ok, violations = routing.verify({"intent": "employment", "status": "success"})
    assert not ok
    assert any("employment: party_id is required" in v for v in violations)


class TestRHr000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "pay_history",
                "status": "success",
                "party_id": "E10000",
                "amount": 1000,
                "pay_grade_id": "PG-100",
            }
        )
        assert not ok
        assert any("R-HR-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "pay_history",
                "status": "success",
                "party_id": "E10000",
                "amount": 1000,
                "pay_grade_id": "PG-100",
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_employment_success_still_needs_the_approval_marker(self):
        # ``employment`` is a mutating intent: even a successful reply must
        # advertise approval_required=true (R-HR-000 is deliberately strict).
        ok, violations = routing.verify(
            {"intent": "employment", "status": "success", "party_id": "E10000"}
        )
        assert not ok
        assert any("R-HR-000" in v for v in violations)


class TestRHr001Window:
    def test_window_must_be_ordered(self):
        ok, violations = routing.verify(
            {
                "intent": "employment",
                "status": "success",
                "party_id": "E10000",
                "from_date": "2026-02-01",
                "thru_date": "2026-01-01",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-001" in v for v in violations)

    def test_one_sided_window_is_allowed(self):
        ok, violations = routing.verify(
            {
                "intent": "employment",
                "status": "success",
                "party_id": "E10000",
                "from_date": "2026-02-01",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRHr002Pay:
    def test_non_positive_amount_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "pay_history",
                "status": "success",
                "party_id": "E10000",
                "amount": 0,
                "pay_grade_id": "PG-100",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-002: pay amount" in v for v in violations)

    def test_missing_pay_grade_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "salary_step",
                "status": "success",
                "pay_grade_id": None,
                "amount": 500,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-002: a pay_grade reference is required" in v for v in violations)


class TestRHr003Leave:
    def test_requested_hours_above_balance_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "empl_leave",
                "status": "success",
                "leave_id": "LV-100",
                "requested_hours": 40,
                "available_hours": 8,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-003" in v for v in violations)

    def test_unverified_balance_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "empl_leave",
                "status": "success",
                "leave_id": "LV-100",
                "leave_balance_ok": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-003" in v for v in violations)

    def test_hours_within_balance_pass(self):
        ok, violations = routing.verify(
            {
                "intent": "empl_leave",
                "status": "success",
                "leave_id": "LV-100",
                "requested_hours": 8,
                "available_hours": 40,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRHr004PerfReview:
    def test_item_type_and_rating_are_required(self):
        ok, violations = routing.verify(
            {"intent": "perf_review_item", "status": "success", "perf_review_id": "PR-1"}
        )
        assert not ok
        assert any("R-HR-004: perf_review_item_type_id is required" in v for v in violations)
        assert any("R-HR-004: perf_rating_type_id is required" in v for v in violations)

    def test_catalogue_miss_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "perf_review_item",
                "status": "success",
                "perf_review_id": "PR-1",
                "perf_review_item_type_id": "COMMUNICATION",
                "perf_rating_type_id": "EXCEEDS",
                "item_type_exists": False,
                "rating_exists": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("perf_review_item_type" in v for v in violations)
        assert any("perf_rating_type" in v for v in violations)

    def test_catalogued_item_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "perf_review_item",
                "status": "success",
                "perf_review_id": "PR-1",
                "perf_review_item_type_id": "COMMUNICATION",
                "perf_rating_type_id": "EXCEEDS",
                "item_type_exists": True,
                "rating_exists": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRHr005Termination:
    def test_type_and_reason_are_required(self):
        ok, violations = routing.verify(
            {"intent": "termination", "status": "success", "party_id": "E10000"}
        )
        assert not ok
        assert any("R-HR-005: termination_type_id is required" in v for v in violations)
        assert any("R-HR-005: termination_reason_id is required" in v for v in violations)

    def test_catalogue_miss_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "termination",
                "status": "success",
                "party_id": "E10000",
                "termination_type_id": "VOLUNTARY",
                "termination_reason_id": "RESIGNATION",
                "termination_type_exists": False,
                "termination_reason_exists": False,
                "is_terminated": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("termination_type" in v for v in violations)
        assert any("termination_reason" in v for v in violations)

    def test_missing_termination_marker_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "termination",
                "status": "success",
                "party_id": "E10000",
                "termination_type_id": "VOLUNTARY",
                "termination_reason_id": "RESIGNATION",
                "termination_type_exists": True,
                "termination_reason_exists": True,
                "is_terminated": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("termination did not set a termination marker" in v for v in violations)

    def test_full_termination_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "termination",
                "status": "success",
                "party_id": "E10000",
                "termination_type_id": "VOLUNTARY",
                "termination_reason_id": "RESIGNATION",
                "termination_type_exists": True,
                "termination_reason_exists": True,
                "is_terminated": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRHrImm:
    def test_write_on_terminated_employment_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "pay_history",
                "status": "success",
                "party_id": "E10000",
                "amount": 1000,
                "pay_grade_id": "PG-100",
                "is_terminated": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-HR-IMM" in v for v in violations)

    def test_approved_reversal_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "pay_history",
                "status": "success",
                "party_id": "E10000",
                "amount": 1000,
                "pay_grade_id": "PG-100",
                "is_terminated": True,
                "is_reversal": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_termination_intent_is_not_blocked_by_imm(self):
        ok, violations = routing.verify(
            {
                "intent": "termination",
                "status": "success",
                "party_id": "E10000",
                "termination_type_id": "VOLUNTARY",
                "termination_reason_id": "RESIGNATION",
                "termination_type_exists": True,
                "termination_reason_exists": True,
                "is_terminated": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestClosureEvidence:
    def test_payroll_close_must_report_closed(self):
        ok, violations = routing.verify(
            {
                "intent": "payroll_close",
                "status": "success",
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
                "is_closed": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_payroll_close_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "payroll_close",
                "status": "success",
                "period_start": "2026-11-01",
                "period_end": "2026-11-30",
                "is_closed": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_archive_must_report_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "hr_archive",
                "status": "success",
                "party_id": "E10000",
                "is_archived": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)
