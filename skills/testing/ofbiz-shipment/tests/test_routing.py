"""Deterministic tests for the shipment routing policy (``decide``)."""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    def test_outbound_create_routes_to_create_skill(self, decide):
        d = decide(domain="outbound", action="create")
        assert d.route == "outbound"
        assert d.skill_file == "skills/05-outbound/05.1-shipment-create.md"

    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("outbound", "skills/05-outbound/05.1-shipment-create.md"),
            ("packing", "skills/06-packing/06.1-package-create.md"),
            ("delivery", "skills/07-delivery/07.1-delivery-confirm.md"),
        ],
    )
    def test_each_domain_routes_to_itself(self, decide, domain, skill):
        d = decide(domain=domain, action="read")
        assert d.route == domain
        assert d.skill_file == skill

    def test_missing_order_id_forces_clarification(self, decide):
        d = decide(domain="outbound", action="create", nouls={"has_order_id": 0.05})
        assert d.route == "clarify"
        assert d.missing_fields == ["has_order_id"]

    @pytest.mark.parametrize(
        "domain,action",
        [
            ("outbound", "pick"),
            ("packing", "pack"),
            ("packing", "ship"),
            ("delivery", "deliver"),
            ("delivery", "estimate"),
        ],
    )
    def test_shipment_scoped_actions_require_a_shipment_id(self, decide, domain, action):
        d = decide(
            domain=domain,
            action=action,
            nouls={"has_shipment_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_shipment_id"]

    @pytest.mark.parametrize("action", ["close", "archive"])
    def test_closure_requires_a_shipment_id(self, decide, action):
        d = decide(domain="packing", action=action)
        assert d.route == "clarify"
        assert d.missing_fields == ["has_shipment_id"]

    @pytest.mark.parametrize(
        "action,skill",
        [
            ("close", "skills/09-closure/09.1-shipment-close.md"),
            ("archive", "skills/09-closure/09.2-shipment-archive.md"),
        ],
    )
    def test_closure_with_shipment_id_routes_to_closure_skill(
        self, decide, action, skill
    ):
        d = decide(
            text=f"{action} shipment 10000, confirm",
            domain="packing",
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "packing"
        assert d.skill_file == skill
        assert d.approval_required

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close shipment 10000", "10000"),
            ("shipmentId=SHP-10001", "SHP-10001"),
            ("archive SHP-2002", "SHP-2002"),
            ("SHIP-3003 was delivered", "SHIP-3003"),
            ("Close the shipment.", None),
            ("close the shipment", None),
            ("ship the order", None),
        ],
    )
    def test_extract_shipment_id(self, text, expected):
        assert routing.extract_shipment_id(text) == expected

    def test_closure_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close", "close shipment 10000")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_shipment"
        assert plan["args"] == {"shipment_id": "10000"}

        confirmed = routing.closure_plan("close", "yes, confirm shipment 10000")
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_shipment"

    def test_archive_plan_uses_archive_tool(self):
        plan = routing.closure_plan("archive", "confirm archive SHP-2002")
        assert plan["execute"]
        assert plan["tool"] == "archive_shipment"

    def test_closure_plan_without_id_asks_for_one(self):
        assert routing.closure_plan("close", "close the shipment") == {
            "needs_shipment_id": True
        }

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="packing",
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
        d = decide(domain="packing", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    @pytest.mark.parametrize(
        "domain,action",
        [
            ("outbound", "create"),
            ("outbound", "pick"),
            ("packing", "pack"),
            ("packing", "ship"),
            ("delivery", "deliver"),
            ("packing", "close"),
            ("packing", "archive"),
        ],
    )
    def test_guarded_actions_require_approval(self, decide, domain, action):
        d = decide(
            text=f"{action} shipment 10000",
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_physical_write_requires_approval(self, decide):
        d = decide(
            domain="outbound",
            action="update",
            nouls={"is_write_operation": 0.95, "physical_sensitive": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="outbound", action="read")
        assert not d.approval_required

    def test_physical_read_escalates_model_tier(self, decide):
        d = decide(
            domain="delivery",
            action="read",
            nouls={"physical_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required
