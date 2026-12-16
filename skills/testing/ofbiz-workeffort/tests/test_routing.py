"""Deterministic tests for the work-effort routing policy (``decide``).

The module mirrors ``docdev/workeffort_domain.md``: four routes (work, time,
progress, router), the seven-action approval list, the three-action
``interrupt_on`` intent and the Clause 8.1 / 8.2 closure planner. No network, no
LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("work", "skills/05-work/05.1-work-effort-create.md"),
            ("time", "skills/06-time/06.1-time-entry.md"),
            ("progress", "skills/07-progress/07.1-work-effort-status.md"),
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
            ("work", "read", "has_work_effort_id"),
            ("work", "update_work_effort", "has_work_effort_id"),
            ("work", "assign_work_effort", "has_work_effort_id"),
            ("work", "assign_work_effort", "has_party_id"),
            ("work", "unassign_work_effort", "has_party_id"),
            ("work", "link_work_efforts", "has_related_work_effort_id"),
            ("time", "read", "has_timesheet_id"),
            ("time", "create_time_entry", "has_work_effort_id"),
            ("time", "create_time_entry", "has_party_id"),
            ("time", "update_time_entry", "has_timesheet_id"),
            ("time", "approve_timesheet", "has_timesheet_id"),
            ("progress", "read", "has_work_effort_id"),
            ("progress", "update_work_effort_status", "has_work_effort_id"),
            ("progress", "report_work_effort", "has_work_effort_id"),
        ],
    )
    def test_missing_required_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_assignment_needs_both_work_effort_and_party(self, decide):
        d = decide(
            domain="work",
            action="assign_work_effort",
            nouls={"has_work_effort_id": 0.05, "has_party_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_work_effort_id", "has_party_id"]

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="work",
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
        d = decide(domain="work", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(
            domain="work",
            action="read",
            scores={"complexity": 0.80},
        )
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="progress", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("work", "create_work_effort", "create work effort WE1001"),
            ("work", "assign_work_effort", "assign party E10000 to WE1001"),
            ("time", "create_time_entry", "log 8 hours against work effort WE1001"),
            ("time", "approve_timesheet", "approve timesheet TS1001"),
            (
                "progress",
                "update_work_effort_status",
                "move work effort WE1001 to WORK_EFFORT_IN_PROGRESS",
            ),
            ("work", "close_work_effort", "close work effort WE1001"),
            ("work", "archive_work_effort", "archive work effort WE1001"),
        ],
    )
    def test_listed_actions_require_approval(self, decide, domain, action, text):
        d = decide(
            text=text,
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_any_write_requires_approval(self, decide):
        d = decide(
            domain="work",
            action="update_work_effort",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="work", action="read")
        assert not d.approval_required


class TestClosureRouting:
    def test_close_without_work_effort_clarifies(self, decide):
        d = decide(
            text="close the work effort",
            domain="work",
            action="close_work_effort",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_work_effort_id"]

    def test_close_with_work_effort_routes_to_closure_skill(self, decide):
        d = decide(
            text="close work effort WE1001",
            domain="work",
            action="close_work_effort",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "work"
        assert d.skill_file == "skills/08-closure/08.1-work-effort-close.md"
        assert d.approval_required

    def test_archive_without_work_effort_clarifies(self, decide):
        d = decide(
            text="archive the work effort",
            domain="work",
            action="archive_work_effort",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_work_effort_id"]

    def test_archive_with_work_effort_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive work effort WE1001",
            domain="work",
            action="archive_work_effort",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "work"
        assert d.skill_file == "skills/08-closure/08.2-work-effort-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("report for 2026-11", ("2026-11-01", "2026-11-30")),
            ("report 2026-02", ("2026-02-01", "2026-02-28")),
            (
                "report 2026-01-01 to 2026-01-31",
                ("2026-01-01", "2026-01-31"),
            ),
            ("report 2026-03-01 through 2026-03-15", ("2026-03-01", "2026-03-15")),
            ("report on the work effort", (None, None)),
            ("", (None, None)),
        ],
    )
    def test_extract_period(self, text, expected):
        assert routing.extract_period(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close work effort WE1001", "WE1001"),
            ("workEffortId=WE-1001", "WE-1001"),
            ("task: TASK-1002", "TASK-1002"),
            ("PROJ-1001", "PROJ-1001"),
            ("close the work effort", None),
            ("", None),
        ],
    )
    def test_extract_work_effort_id(self, text, expected):
        assert routing.extract_work_effort_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("assign to party E10000", "E10000"),
            ("partyId=P10000", "P10000"),
            ("PARTY-1001", "PARTY-1001"),
            ("assign the party", None),
            ("", None),
        ],
    )
    def test_extract_party_id(self, text, expected):
        assert routing.extract_party_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("approve timesheet TS1001", "TS1001"),
            ("timesheetId=TS-1001", "TS-1001"),
            ("TIMESHEET-1002", "TIMESHEET-1002"),
            ("approve the timesheet", None),
            ("", None),
        ],
    )
    def test_extract_timesheet_id(self, text, expected):
        assert routing.extract_timesheet_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("move it to WORK_EFFORT_IN_PROGRESS", "WORK_EFFORT_IN_PROGRESS"),
            ("status WORK_EFFORT_COMPLETED", "WORK_EFFORT_COMPLETED"),
            ("move the status", None),
            ("", None),
        ],
    )
    def test_extract_status_id(self, text, expected):
        assert routing.extract_status_id(text) == expected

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
    def test_close_plan_requires_a_work_effort(self):
        assert routing.closure_plan("close_work_effort", "close the work effort") == {
            "needs_work_effort": True
        }

    def test_close_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close_work_effort", "close work effort WE1001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_work_effort"
        assert plan["args"] == {"work_effort_id": "WE1001"}

        confirmed = routing.closure_plan(
            "close_work_effort", "confirm close work effort WE1001"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_work_effort"

    def test_archive_plan_requires_a_work_effort(self):
        assert routing.closure_plan("archive_work_effort", "archive the effort") == {
            "needs_work_effort": True
        }

    def test_archive_plan_executes_with_confirmation(self):
        plan = routing.closure_plan(
            "archive_work_effort", "confirm archive work effort WE1001"
        )
        assert plan["execute"]
        assert plan["tool"] == "archive_work_effort"
        assert plan["args"] == {"work_effort_id": "WE1001"}

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan(
            "close_work_effort", "close work effort WE1001", approved=True
        )
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_work_effort", "create a work effort") == {}
