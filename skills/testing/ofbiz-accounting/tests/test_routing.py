"""Deterministic tests for the accounting routing policy (``decide``)."""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    def test_invoicing_routes_to_invoice_skill(self, decide):
        d = decide(domain="invoicing", action="create")
        assert d.route == "invoicing"
        assert d.skill_file == "skills/05-invoicing/05.1-invoice-create.md"

    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("invoicing", "skills/05-invoicing/05.1-invoice-create.md"),
            ("payments", "skills/06-payments/06.1-payment-apply.md"),
            ("ledger", "skills/07-ledger/07.1-gl-post.md"),
            ("budgeting", "skills/08-budgeting/08.1-budget-create.md"),
            ("assets", "skills/09-assets/09.1-fixed-asset.md"),
        ],
    )
    def test_each_domain_routes_to_itself(self, decide, domain, skill):
        d = decide(domain=domain, action="read")
        assert d.route == domain
        assert d.skill_file == skill

    def test_missing_invoice_id_forces_clarification(self, decide):
        d = decide(domain="invoicing", action="read", nouls={"has_invoice_id": 0.05})
        assert d.route == "clarify"
        assert d.missing_fields == ["has_invoice_id"]

    def test_payment_application_requires_both_ids(self, decide):
        d = decide(
            domain="payments",
            action="apply",
            nouls={"has_invoice_id": 0.05, "has_payment_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_payment_id", "has_invoice_id"]

    def test_payment_application_with_both_ids_routes(self, decide):
        d = decide(domain="payments", action="apply")
        assert d.route == "payments"

    @pytest.mark.parametrize("action", ["close", "archive"])
    def test_period_closure_requires_a_period_id(self, decide, action):
        d = decide(domain="ledger", action=action)
        assert d.route == "clarify"
        assert d.missing_fields == ["has_period_id"]

    @pytest.mark.parametrize(
        "action,skill",
        [
            ("close", "skills/10-closure/10.1-period-close.md"),
            ("archive", "skills/10-closure/10.2-period-archive.md"),
        ],
    )
    def test_period_closure_with_period_id_routes_to_closure_skill(
        self, decide, action, skill
    ):
        d = decide(
            text=f"{action} accounting period 202603, confirm",
            domain="ledger",
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "ledger"
        assert d.skill_file == skill
        assert d.approval_required

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close period 202603", "202603"),
            ("archive customTimePeriodId=2026-03", "2026-03"),
            ("close 2026Q1", "2026Q1"),
            ("Close the March accounting period.", None),
            ("close the period", None),
        ],
    )
    def test_extract_period_id(self, text, expected):
        assert routing.extract_period_id(text) == expected

    def test_closure_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close", "close period 202603")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_period"
        assert plan["args"] == {"custom_time_period_id": "202603"}

        confirmed = routing.closure_plan("close", "yes, confirm period 202603")
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_period"

    def test_archive_plan_uses_archive_tool(self):
        plan = routing.closure_plan("archive", "confirm archive 2026-03")
        assert plan["execute"]
        assert plan["tool"] == "archive_period"

    def test_fixed_asset_creation_does_not_require_a_party(self, decide):
        d = decide(domain="assets", action="create", nouls={"has_party_id": 0.05})
        assert d.route == "assets"

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="budgeting",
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
        d = decide(domain="assets", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    @pytest.mark.parametrize("action", ["apply", "settle", "void", "post"])
    def test_guarded_actions_require_approval(self, decide, action):
        d = decide(
            domain="ledger", action=action, nouls={"is_write_operation": 0.95}
        )
        assert d.approval_required

    @pytest.mark.parametrize("action", ["close", "archive"])
    def test_period_actions_require_approval(self, decide, action):
        d = decide(
            text=f"{action} accounting period 202603",
            domain="ledger", action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_amount_sensitive_write_requires_approval(self, decide):
        d = decide(
            domain="invoicing",
            action="create",
            nouls={"is_write_operation": 0.95, "amount_sensitive": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="invoicing", action="read")
        assert not d.approval_required

    def test_amount_sensitive_read_escalates_model_tier(self, decide):
        d = decide(
            domain="ledger",
            action="read",
            nouls={"amount_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required
