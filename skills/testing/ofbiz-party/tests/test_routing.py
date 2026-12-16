"""Deterministic tests for the party routing policy (``decide``).

The module mirrors ``docdev/party_domain.md``: four routes (party, contact,
vendors, router), the explicit seven-tool approval list and the three-tool
``interrupt_on`` set. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    def test_party_read_routes_to_create_skill(self, decide):
        d = decide(domain="party", action="read")
        assert d.route == "party"
        assert d.skill_file == "skills/05-party/05.1-party-create.md"

    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("party", "skills/05-party/05.1-party-create.md"),
            ("contact", "skills/06-contact/06.1-contact-mech.md"),
            ("vendors", "skills/07-vendors/07.1-vendor-onboard.md"),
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
            ("party", "read", "has_party_id"),
            ("party", "update", "has_party_id"),
            ("party", "create_party_role", "has_party_id"),
            ("party", "create_party_classification", "has_party_id"),
            ("party", "create_party_identification", "has_party_id"),
            ("contact", "read", "has_party_id"),
            ("contact", "create_contact_mech", "has_party_id"),
            ("contact", "create_party_relationship", "has_party_id"),
            ("vendors", "read", "has_party_id"),
            ("vendors", "onboard_vendor", "has_party_id"),
            ("vendors", "rate_supplier", "has_party_id"),
        ],
    )
    def test_missing_party_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert d.missing_fields == [missing]

    def test_role_action_also_requires_a_role_type(self, decide):
        d = decide(
            domain="party",
            action="create_party_role",
            nouls={"has_role_type_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_role_type_id"]

    def test_contact_action_also_requires_a_mech_type(self, decide):
        d = decide(
            domain="contact",
            action="create_contact_mech",
            nouls={"has_contact_mech_type_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_contact_mech_type_id"]

    def test_relationship_also_requires_a_target_party(self, decide):
        d = decide(
            domain="contact",
            action="create_party_relationship",
            nouls={"has_target_party_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_target_party_id"]

    def test_supplier_rating_also_requires_a_product(self, decide):
        d = decide(
            domain="vendors",
            action="rate_supplier",
            nouls={"has_product_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_product_id"]

    @pytest.mark.parametrize("action", ["deactivate_party", "archive_party"])
    def test_closure_requires_a_party_id(self, decide, action):
        d = decide(text=f"{action} the party", domain="party", action=action)
        assert d.route == "clarify"
        assert d.missing_fields == ["has_party_id"]

    @pytest.mark.parametrize(
        "action,text,skill",
        [
            (
                "deactivate_party",
                "deactivate party 10001",
                "skills/08-closure/08.1-party-deactivate.md",
            ),
            (
                "archive_party",
                "archive PTY-2002, confirm",
                "skills/08-closure/08.2-party-archive.md",
            ),
        ],
    )
    def test_closure_with_party_id_routes_to_closure_skill(
        self, decide, action, text, skill
    ):
        d = decide(
            text=text,
            domain="party",
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "party"
        assert d.skill_file == skill
        assert d.approval_required

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("deactivate party 10001", "10001"),
            ("partyId=10002", "10002"),
            ("archive PARTY-3003", "PARTY-3003"),
            ("PTY-4004 was disabled", "PTY-4004"),
            ("party 12345", "12345"),
            ("Close the party.", None),
            ("archive the records", None),
            ("deactivate party records", None),
            ("deactivate the party", None),
        ],
    )
    def test_extract_party_id(self, text, expected):
        assert routing.extract_party_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("yes please", True),
            ("confirm", True),
            ("go ahead", True),
            ("okay", True),
            ("do it now", True),
            ("no thanks", False),
            ("", False),
        ],
    )
    def test_is_confirmation(self, text, expected):
        assert routing.is_confirmation(text) is expected

    def test_closure_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("deactivate_party", "deactivate party 10001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "deactivate_party"
        assert plan["args"] == {"party_id": "10001"}

        confirmed = routing.closure_plan(
            "deactivate_party", "yes, confirm party 10001"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "deactivate_party"

    def test_archive_plan_uses_archive_tool(self):
        plan = routing.closure_plan("archive_party", "confirm archive PTY-2002")
        assert plan["execute"]
        assert plan["tool"] == "archive_party"

    def test_closure_plan_without_id_asks_for_one(self):
        assert routing.closure_plan("deactivate_party", "deactivate the party") == {
            "needs_party_id": True
        }

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_party", "create party Acme") == {}

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="contact",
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

    def test_policy_exception_escalates(self, decide):
        d = decide(nouls={"policy_exception": 0.75})
        assert d.route == "escalate"

    def test_low_domain_confidence_falls_back_to_router(self, decide):
        d = decide(domain="party", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("party", "create_party", "create a person party Ada Lovelace"),
            ("party", "create_party_role", "add SUPPLIER role to party 10001"),
            ("contact", "create_contact_mech", "add an email to party 10001"),
            ("contact", "create_party_relationship", "relate party 10001 to 10002"),
            ("vendors", "onboard_vendor", "onboard party 10001 as a supplier"),
            ("party", "deactivate_party", "deactivate party 10001, confirm"),
            ("party", "archive_party", "archive party 10001, confirm"),
        ],
    )
    def test_guarded_actions_require_approval(self, decide, domain, action, text):
        d = decide(
            text=text,
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_pii_write_requires_approval(self, decide):
        d = decide(
            domain="contact",
            action="create_contact_mech",
            nouls={"is_write_operation": 0.95, "pii_sensitive": 0.95},
        )
        assert d.approval_required

    def test_retry_write_requires_approval(self, decide):
        d = decide(
            domain="party",
            action="update",
            nouls={"is_write_operation": 0.95, "prior_failure": 0.90},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="party", action="read", nouls={"has_party_id": 0.95})
        assert not d.approval_required

    def test_pii_read_escalates_model_tier(self, decide):
        d = decide(
            domain="contact",
            action="read",
            nouls={"pii_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required

    def test_update_outside_the_approval_list_is_not_gated(self, decide):
        d = decide(
            domain="party",
            action="update",
            nouls={"is_write_operation": 0.95},
        )
        assert not d.approval_required
