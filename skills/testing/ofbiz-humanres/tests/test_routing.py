"""Deterministic tests for the human-resources routing policy (``decide``).

The module mirrors ``docdev/humanres_domain.md``: four routes (employment,
performance, leave, router), the eight-action approval list, the three-action
``interrupt_on`` intent and the Clause 8.1 / 8.2 closure planner.
No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("employment", "skills/05-employment/05.1-employment-create.md"),
            ("performance", "skills/06-performance/06.1-perf-review.md"),
            ("leave", "skills/07-leave/07.1-leave-request.md"),
            ("router", "skills/SKILL.md"),
        ],
    )
    def test_each_domain_routes_to_itself(self, decide, domain, skill):
        d = decide(domain=domain, action="read")
        assert d.route == domain
        assert d.skill_file == skill

    @pytest.mark.parametrize(
        "domain,action,missing",
        [
            ("employment", "read", "has_party_id"),
            ("employment", "update_employment", "has_party_id"),
            ("employment", "create_pay_history", "has_party_id"),
            ("employment", "create_salary_step", "has_pay_grade_id"),
            ("employment", "create_empl_position_fulfillment", "has_empl_position_id"),
            ("performance", "read", "has_perf_review_id"),
            ("performance", "create_perf_review_item", "has_perf_review_id"),
            ("performance", "update_training_status", "has_training_request_id"),
            ("leave", "read", "has_party_id"),
            ("leave", "update_empl_leave", "has_party_id"),
            ("leave", "approve_empl_leave", "has_party_id"),
            ("leave", "terminate_employment", "has_party_id"),
        ],
    )
    def test_missing_required_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_position_fulfillment_also_requires_a_party(self, decide):
        d = decide(
            domain="employment",
            action="create_empl_position_fulfillment",
            nouls={"has_party_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_party_id"]

    def test_leave_approval_also_requires_a_leave_type(self, decide):
        d = decide(
            domain="leave",
            action="approve_empl_leave",
            nouls={"has_leave_type_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_leave_type_id"]

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="leave",
            action="",
            domain_confidence=0.40,
            scores={"ambiguity": 0.80},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["domain", "action_verb"]

    def test_human_request_escalates(self, decide):
        d = decide(nouls={"wants_human": 0.90})
        assert d.route == "escalate"
        assert d.priority == "urgent"
        assert d.level == "super"

    def test_policy_exception_escalates(self, decide):
        d = decide(nouls={"policy_exception": 0.75})
        assert d.route == "escalate"

    def test_low_domain_confidence_falls_back_to_router(self, decide):
        d = decide(domain="employment", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(
            domain="employment",
            action="read",
            scores={"complexity": 0.80},
        )
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="leave", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "action",
        [
            "create_employment",
            "create_pay_history",
            "create_perf_review",
            "create_person_training",
            "create_empl_leave",
            "terminate_employment",
            "close_payroll_period",
            "archive_hr_record",
        ],
    )
    def test_listed_actions_require_approval(self, decide, action):
        domain = {
            "create_employment": "employment",
            "create_pay_history": "employment",
            "create_perf_review": "performance",
            "create_person_training": "performance",
            "create_empl_leave": "leave",
            "terminate_employment": "leave",
            "close_payroll_period": "employment",
            "archive_hr_record": "employment",
        }[action]
        text = " ".join(
            [
                "close payroll for 2026-11" if action == "close_payroll_period" else "",
                "archive leave for party E10000" if action == "archive_hr_record" else "",
                "party E10000" if action not in ("close_payroll_period",) else "",
            ]
        )
        d = decide(
            text=text or "synthetic request",
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_any_write_requires_approval(self, decide):
        d = decide(
            domain="leave",
            action="update_empl_leave",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="employment", action="read")
        assert not d.approval_required

    def test_pii_read_escalates_model_tier(self, decide):
        d = decide(
            domain="leave",
            action="read",
            nouls={"pii_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required


class TestClosureRouting:
    def test_close_without_period_clarifies(self, decide):
        d = decide(
            text="close payroll",
            domain="employment",
            action="close_payroll_period",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_period"]

    def test_close_with_period_routes_to_closure_skill(self, decide):
        d = decide(
            text="close payroll for 2026-11",
            domain="employment",
            action="close_payroll_period",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "employment"
        assert d.skill_file == "skills/08-closure/08.1-payroll-close.md"
        assert d.approval_required

    def test_archive_without_record_clarifies(self, decide):
        d = decide(
            text="archive the records",
            domain="employment",
            action="archive_hr_record",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert "has_party_id" in d.missing_fields
        assert "record_type" in d.missing_fields

    def test_archive_with_record_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive leave for party E10000",
            domain="leave",
            action="archive_hr_record",
            nouls={"is_write_operation": 0.95},
        )
        assert d.skill_file == "skills/08-closure/08.2-hr-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close payroll for 2026-11", ("2026-11-01", "2026-11-30")),
            ("close 2026-02", ("2026-02-01", "2026-02-28")),
            (
                "close payroll 2026-01-01 to 2026-01-31",
                ("2026-01-01", "2026-01-31"),
            ),
            ("close payroll 2026-03-01 through 2026-03-15", ("2026-03-01", "2026-03-15")),
            ("close payroll", (None, None)),
            ("", (None, None)),
        ],
    )
    def test_extract_period(self, text, expected):
        assert routing.extract_period(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("archive leave for party E10000", "E10000"),
            ("partyId=P10002", "P10002"),
            ("employee E12345", "E12345"),
            ("archive records for party PARTY-3003", "PARTY-3003"),
            ("E10001", "E10001"),
            ("archive the records", None),
            ("party records", None),
            ("", None),
        ],
    )
    def test_extract_party_id(self, text, expected):
        assert routing.extract_party_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("archive pay history", "pay_history"),
            ("archive salary history", "pay_history"),
            ("archive leave records", "empl_leave"),
            ("archive training records", "person_training"),
            ("archive employment records", "employment"),
            ("archive the records", None),
        ],
    )
    def test_extract_archive_type(self, text, expected):
        assert routing.extract_archive_type(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("yes please", True),
            ("confirm", True),
            ("approved", True),
            ("go ahead", True),
            ("okay", True),
            ("no thanks", False),
            ("", False),
        ],
    )
    def test_is_confirmation(self, text, expected):
        assert routing.is_confirmation(text) is expected


class TestClosurePlan:
    def test_close_plan_requires_period(self):
        assert routing.closure_plan("close_payroll_period", "close payroll") == {
            "needs_period": True
        }

    def test_close_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close_payroll_period", "close payroll for 2026-11")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_payroll_period"
        assert plan["args"] == {
            "period_start": "2026-11-01",
            "period_end": "2026-11-30",
        }

        confirmed = routing.closure_plan(
            "close_payroll_period", "confirm close payroll for 2026-11"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_payroll_period"

    def test_close_plan_carries_an_explicit_party(self):
        plan = routing.closure_plan(
            "close_payroll_period", "close payroll for party E10000 in 2026-11"
        )
        assert plan["args"]["party_id"] == "E10000"

    def test_archive_plan_requires_record_and_party(self):
        assert routing.closure_plan("archive_hr_record", "archive the records") == {
            "needs_record": True
        }

    def test_archive_plan_executes_with_confirmation(self):
        plan = routing.closure_plan(
            "archive_hr_record", "confirm archive leave for party E10000"
        )
        assert plan["execute"]
        assert plan["tool"] == "archive_hr_record"
        assert plan["args"] == {"record_type": "empl_leave", "party_id": "E10000"}

    def test_archive_plan_carries_a_thru_date(self):
        plan = routing.closure_plan(
            "archive_hr_record",
            "archive training for party E10000 until 2026-06-30",
        )
        assert plan["args"]["thru_date"] == "2026-06-30"

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan(
            "close_payroll_period", "close payroll for 2026-11", approved=True
        )
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_employment", "create employment") == {}
