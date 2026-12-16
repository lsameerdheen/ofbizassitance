"""Deterministic tests for the facility & inventory routing policy (``decide``)."""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    def test_facility_read_routes_to_create_skill(self, decide):
        d = decide(domain="facility", action="read")
        assert d.route == "facility"
        assert d.skill_file == "skills/05-facility/05.1-facility-create.md"

    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("facility", "skills/05-facility/05.1-facility-create.md"),
            ("stock", "skills/06-stock/06.1-inventory-item-create.md"),
            ("stocktake", "skills/07-stocktake/07.1-physical-inventory.md"),
        ],
    )
    def test_each_domain_routes_to_itself(self, decide, domain, skill):
        d = decide(domain=domain, action="read")
        assert d.route == domain
        assert d.skill_file == skill

    @pytest.mark.parametrize(
        "domain,action,missing",
        [
            ("facility", "read", "has_facility_id"),
            ("facility", "update", "has_facility_id"),
            ("facility", "create_location", "has_facility_id"),
            ("facility", "contact", "has_facility_id"),
            ("stock", "read", "has_inventory_item_id"),
            ("stock", "update", "has_inventory_item_id"),
            ("stock", "transfer", "has_inventory_item_id"),
            ("stocktake", "physical", "has_facility_id"),
            ("stocktake", "variance", "has_inventory_item_id"),
            ("stocktake", "status", "has_inventory_item_id"),
        ],
    )
    def test_missing_id_forces_clarification(self, decide, domain, action, missing):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert d.missing_fields == [missing]

    def test_transfer_also_requires_target_facility(self, decide):
        d = decide(
            domain="stock",
            action="transfer",
            nouls={"has_target_facility": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_target_facility"]

    def test_variance_also_requires_physical_inventory(self, decide):
        d = decide(
            domain="stocktake",
            action="variance",
            nouls={"has_physical_inventory_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_physical_inventory_id"]

    @pytest.mark.parametrize("action", ["close", "archive"])
    def test_closure_requires_a_facility_id(self, decide, action):
        d = decide(text=f"{action} the facility", domain="facility", action=action)
        assert d.route == "clarify"
        assert d.missing_fields == ["has_facility_id"]

    @pytest.mark.parametrize(
        "action,skill",
        [
            ("close", "skills/08-closure/08.1-facility-audit-close.md"),
            ("archive", "skills/08-closure/08.2-facility-archive.md"),
        ],
    )
    def test_closure_with_facility_id_routes_to_closure_skill(
        self, decide, action, skill
    ):
        d = decide(
            text=f"{action} facility 10000, confirm",
            domain="facility",
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "facility"
        assert d.skill_file == skill
        assert d.approval_required

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close facility 10000", "10000"),
            ("facilityId=10001", "10001"),
            ("archive FAC-2002", "FAC-2002"),
            ("FACILITY-3003 was archived", "FACILITY-3003"),
            ("Close the facility.", None),
            ("close the facility", None),
            ("archive the records", None),
        ],
    )
    def test_extract_facility_id(self, text, expected):
        assert routing.extract_facility_id(text) == expected

    def test_closure_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close", "close facility 10000")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_facility_audit"
        assert plan["args"] == {"facility_id": "10000"}

        confirmed = routing.closure_plan("close", "yes, confirm facility 10000")
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_facility_audit"

    def test_archive_plan_uses_archive_tool(self):
        plan = routing.closure_plan("archive", "confirm archive FAC-2002")
        assert plan["execute"]
        assert plan["tool"] == "archive_facility"

    def test_closure_plan_without_id_asks_for_one(self):
        assert routing.closure_plan("close", "close the facility") == {
            "needs_facility_id": True
        }

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="stock",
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
        d = decide(domain="stock", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("facility", "create_facility", "create facility East DC"),
            ("stock", "create_item", "record inventory item for product P-1"),
            ("stock", "transfer", "transfer item INV-1000 to facility 20000"),
            ("stocktake", "physical", "start physical inventory for facility 10000"),
            ("stocktake", "variance", "post variance for item INV-1000"),
            ("facility", "close", "close facility 10000"),
            ("facility", "archive", "archive facility 10000"),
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

    def test_physical_write_requires_approval(self, decide):
        d = decide(
            domain="facility",
            action="update",
            nouls={"is_write_operation": 0.95, "physical_sensitive": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="facility", action="read")
        assert not d.approval_required

    def test_physical_read_escalates_model_tier(self, decide):
        d = decide(
            domain="stocktake",
            action="read",
            nouls={"physical_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required
