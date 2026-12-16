"""Deterministic tests for the security routing policy (``decide``).

The module mirrors ``docdev/security_domain.md``: three routes (identity,
access, router), the six-action approval list, the three-action ``interrupt_on``
intent and the Clause 7.1 / 7.2 closure planner. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("identity", "skills/05-identity/05.1-user-login-create.md"),
            ("access", "skills/06-access/06.1-user-security-group.md"),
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
            ("identity", "read", "has_user_login_id"),
            ("identity", "update_user_login", "has_user_login_id"),
            ("identity", "update_security_group", "has_group_id"),
            ("identity", "create_security_group_permission", "has_group_id"),
            ("identity", "create_security_group_permission", "has_permission_id"),
            ("access", "read", "has_user_login_id"),
            ("access", "assign_user_security_group", "has_user_login_id"),
            ("access", "assign_user_security_group", "has_group_id"),
            ("access", "remove_user_security_group", "has_group_id"),
            ("access", "audit_user_login_history", "has_audit_window"),
        ],
    )
    def test_missing_required_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_group_grant_needs_both_group_and_permission(self, decide):
        d = decide(
            domain="identity",
            action="create_security_group_permission",
            nouls={"has_group_id": 0.05, "has_permission_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_group_id", "has_permission_id"]

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="identity",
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
        d = decide(domain="identity", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(
            domain="identity",
            action="read",
            scores={"complexity": 0.80},
        )
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="access", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("identity", "create_user_login", "create user login UL1001"),
            ("identity", "create_security_group", "create security group SGADMIN"),
            (
                "identity",
                "create_security_group_permission",
                "grant permission OFBTOOLS_VIEW to group SGADMIN",
            ),
            (
                "access",
                "assign_user_security_group",
                "assign login UL1001 to security group SGADMIN",
            ),
            ("identity", "deactivate_login", "deactivate login UL1001"),
            ("access", "archive_audit_log", "archive audit log for 2026-11"),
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
            domain="access",
            action="update_user_security_group",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="identity", action="read")
        assert not d.approval_required

    def test_credential_read_escalates_model_tier(self, decide):
        d = decide(
            domain="access",
            action="read",
            nouls={"credential_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required


class TestClosureRouting:
    def test_deactivate_without_login_clarifies(self, decide):
        d = decide(
            text="deactivate the login",
            domain="identity",
            action="deactivate_login",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_user_login_id"]

    def test_deactivate_with_login_routes_to_closure_skill(self, decide):
        d = decide(
            text="deactivate login UL1001",
            domain="identity",
            action="deactivate_login",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "identity"
        assert d.skill_file == "skills/07-closure/07.1-login-deactivate.md"
        assert d.approval_required

    def test_archive_without_window_clarifies(self, decide):
        d = decide(
            text="archive the audit log",
            domain="access",
            action="archive_audit_log",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_audit_window"]

    def test_archive_with_window_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive audit log for 2026-11",
            domain="access",
            action="archive_audit_log",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "access"
        assert d.skill_file == "skills/07-closure/07.2-audit-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("archive audit for 2026-11", ("2026-11-01", "2026-11-30")),
            ("audit 2026-02", ("2026-02-01", "2026-02-28")),
            (
                "audit 2026-01-01 to 2026-01-31",
                ("2026-01-01", "2026-01-31"),
            ),
            ("audit 2026-03-01 through 2026-03-15", ("2026-03-01", "2026-03-15")),
            ("archive the audit log", (None, None)),
            ("", (None, None)),
        ],
    )
    def test_extract_period(self, text, expected):
        assert routing.extract_period(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("deactivate login UL1001", "UL1001"),
            ("userLoginId=john.doe", "john.doe"),
            ("login: alice", "alice"),
            ("disable account bob.smith", "bob.smith"),
            ("LOGIN-1001", "LOGIN-1001"),
            ("deactivate the login", None),
            ("", None),
        ],
    )
    def test_extract_user_login_id(self, text, expected):
        assert routing.extract_user_login_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("assign to security group SGADMIN", "SGADMIN"),
            ("groupId=SECGRP-10", "SECGRP-10"),
            ("SECGRP-100", "SECGRP-100"),
            ("assign the group", None),
            ("", None),
        ],
    )
    def test_extract_group_id(self, text, expected):
        assert routing.extract_group_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("permission PARTYMGR.VIEW", "PARTYMGR.VIEW"),
            ("security permission PERM-100", "PERM-100"),
            ("PERM_CREATE", "PERM_CREATE"),
            ("OFBTOOLS_VIEW", "OFBTOOLS_VIEW"),
            ("grant the permission", None),
            ("", None),
        ],
    )
    def test_extract_permission_id(self, text, expected):
        assert routing.extract_permission_id(text) == expected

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
    def test_deactivate_plan_requires_a_login(self):
        assert routing.closure_plan("deactivate_login", "deactivate the login") == {
            "needs_login": True
        }

    def test_deactivate_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("deactivate_login", "deactivate login UL1001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "deactivate_login"
        assert plan["args"] == {"user_login_id": "UL1001"}

        confirmed = routing.closure_plan(
            "deactivate_login", "confirm deactivate login UL1001"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "deactivate_login"

    def test_archive_plan_requires_a_window(self):
        assert routing.closure_plan("archive_audit_log", "archive the log") == {
            "needs_window": True
        }

    def test_archive_plan_executes_with_confirmation(self):
        plan = routing.closure_plan(
            "archive_audit_log", "confirm archive audit log for 2026-11"
        )
        assert plan["execute"]
        assert plan["tool"] == "archive_audit_log"
        assert plan["args"] == {
            "from_date": "2026-11-01",
            "thru_date": "2026-11-30",
        }

    def test_archive_plan_carries_an_explicit_login(self):
        plan = routing.closure_plan("archive_audit_log", "archive login UL1001")
        assert plan["needs_confirmation"]
        assert plan["args"] == {"user_login_id": "UL1001"}

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan(
            "archive_audit_log", "archive audit log for 2026-11", approved=True
        )
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_user_login", "create a login") == {}
