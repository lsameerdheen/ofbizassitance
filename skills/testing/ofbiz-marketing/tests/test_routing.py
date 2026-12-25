"""Deterministic tests for the marketing routing policy (``decide``).

Mirrors ``docdev/marketing_domain.md``: three routes (campaigns, segments,
opportunities), the seven-action approval list, the four-action ``interrupt_on``
intent and the Clause 8.1 / 8.2 closure planner. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("campaigns", "skills/05-campaigns/05.1-campaign-create.md"),
            ("segments", "skills/06-segments/06.1-contact-list-segment.md"),
            ("opportunities", "skills/07-opportunities/07.1-sales-opportunity.md"),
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
            ("campaigns", "read", "has_campaign_id"),
            ("campaigns", "update_campaign", "has_campaign_id"),
            ("campaigns", "add_campaign_role", "has_campaign_id"),
            ("campaigns", "add_campaign_price", "has_campaign_id"),
            ("campaigns", "add_campaign_promo", "has_campaign_id"),
            ("segments", "add_contact_list_party", "has_contact_list_id"),
            ("segments", "sign_up_contact_list", "has_contact_list_id"),
            ("segments", "create_subscription", "has_party_id"),
            ("segments", "create_subscription_activity", "has_subscription_id"),
            ("segments", "record_subscription_comm_event", "has_subscription_id"),
            ("opportunities", "read", "has_sales_opportunity_id"),
            ("opportunities", "update_sales_opportunity_stage", "has_sales_opportunity_id"),
            ("opportunities", "create_tracking_code_order", "has_tracking_code_id"),
            ("opportunities", "record_tracking_code_visit", "has_tracking_code_id"),
        ],
    )
    def test_missing_required_id_forces_clarification(self, decide, domain, action, missing):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_add_campaign_role_also_requires_party(self, decide):
        d = decide(domain="campaigns", action="add_campaign_role", nouls={"has_party_id": 0.05})
        assert d.route == "clarify"
        assert "has_party_id" in d.missing_fields

    def test_update_stage_also_requires_stage(self, decide):
        d = decide(
            domain="opportunities",
            action="update_sales_opportunity_stage",
            nouls={"has_opportunity_stage_id": 0.05},
        )
        assert d.route == "clarify"
        assert "has_opportunity_stage_id" in d.missing_fields

    def test_tracking_order_also_requires_order_id(self, decide):
        d = decide(
            domain="opportunities",
            action="create_tracking_code_order",
            nouls={"has_order_id": 0.05},
        )
        assert d.route == "clarify"
        assert "has_order_id" in d.missing_fields

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="campaigns",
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
        d = decide(domain="campaigns", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(domain="campaigns", action="read", scores={"complexity": 0.80})
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="opportunities", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "action,domain",
        [
            ("create_campaign", "campaigns"),
            ("create_contact_list", "segments"),
            ("create_segment_group", "segments"),
            ("create_sales_opportunity", "opportunities"),
            ("create_tracking_code", "opportunities"),
            ("close_campaign", "campaigns"),
            ("archive_campaign", "campaigns"),
        ],
    )
    def test_listed_actions_require_approval(self, decide, action, domain):
        d = decide(
            text="campaign CAMP-10001",
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_any_write_requires_approval(self, decide):
        d = decide(
            domain="segments",
            action="sign_up_contact_list",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="campaigns", action="read")
        assert not d.approval_required

    def test_pii_read_escalates_model_tier(self, decide):
        d = decide(domain="segments", action="read", nouls={"pii_sensitive": 0.95})
        assert d.level == "super"
        assert not d.approval_required


class TestClosureRouting:
    def test_close_without_campaign_id_clarifies(self, decide):
        d = decide(
            text="close this campaign",
            domain="campaigns",
            action="close_campaign",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_campaign_id"]

    def test_close_with_campaign_id_routes_to_closure_skill(self, decide):
        d = decide(
            text="close campaign CAMP-10001",
            domain="campaigns",
            action="close_campaign",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "campaigns"
        assert d.skill_file == "skills/08-closure/08.1-campaign-close.md"
        assert d.approval_required

    def test_archive_without_campaign_id_clarifies(self, decide):
        d = decide(
            text="archive the campaign",
            domain="campaigns",
            action="archive_campaign",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_campaign_id"]

    def test_archive_with_campaign_id_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive campaign CAMP-10001",
            domain="campaigns",
            action="archive_campaign",
            nouls={"is_write_operation": 0.95},
        )
        assert d.skill_file == "skills/08-closure/08.2-campaign-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("close campaign 10001", "10001"),
            ("campaignId=CAMP-10001", "CAMP-10001"),
            ("MKTG-3003", "MKTG-3003"),
            ("campaign 987654", "987654"),
            ("close this campaign", None),
            ("", None),
        ],
    )
    def test_extract_campaign_id(self, text, expected):
        assert routing.extract_campaign_id(text) == expected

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
    def test_plan_requires_campaign_id(self):
        assert routing.closure_plan("close_campaign", "close it") == {
            "needs_campaign_id": True
        }

    def test_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("close_campaign", "close campaign CAMP-10001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "close_campaign"
        assert plan["args"] == {"campaign_id": "CAMP-10001"}

        confirmed = routing.closure_plan("close_campaign", "confirm close campaign CAMP-10001")
        assert confirmed["execute"]
        assert confirmed["tool"] == "close_campaign"

    def test_archive_plan_executes_with_confirmation(self):
        plan = routing.closure_plan("archive_campaign", "confirm archive campaign CAMP-10001")
        assert plan["execute"]
        assert plan["tool"] == "archive_campaign"
        assert plan["args"] == {"campaign_id": "CAMP-10001"}

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan("archive_campaign", "archive campaign CAMP-10001", approved=True)
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        # closure_plan returns needs_campaign_id for any action when no ID is present;
        # with an ID, unknown actions (not in _CLOSURE_TOOL) fall through to {}.
        assert routing.closure_plan("create_campaign", "create campaign") == {
            "needs_campaign_id": True
        }
        assert routing.closure_plan("create_campaign", "create campaign CAMP-10001") == {}
