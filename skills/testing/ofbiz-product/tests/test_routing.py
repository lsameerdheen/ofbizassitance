"""Deterministic tests for the product routing policy (``decide``).

The module mirrors ``docdev/product_domain.md``: four routes (catalogue, pricing,
sourcing, router), the explicit seven-tool approval list and the five-tool
``interrupt_on`` set. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    def test_catalogue_read_routes_to_create_skill(self, decide):
        d = decide(domain="catalogue", action="read")
        assert d.route == "catalogue"
        assert d.skill_file == "skills/05-catalogue/05.1-product-create.md"

    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("catalogue", "skills/05-catalogue/05.1-product-create.md"),
            ("pricing", "skills/06-pricing/06.1-product-price.md"),
            ("sourcing", "skills/07-sourcing/07.1-supplier-product.md"),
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
            ("catalogue", "read", "has_product_id"),
            ("catalogue", "update", "has_product_id"),
            ("catalogue", "update_product", "has_product_id"),
            ("pricing", "read", "has_product_id"),
            ("pricing", "create_product_price", "has_product_id"),
            ("sourcing", "read", "has_product_id"),
            ("sourcing", "create_supplier_product", "has_product_id"),
            ("sourcing", "create_vendor_product", "has_product_id"),
            ("sourcing", "update_product_average_cost", "has_product_id"),
            ("sourcing", "create_product_gl_account", "has_product_id"),
        ],
    )
    def test_missing_product_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert d.missing_fields == [missing]

    def test_category_member_also_requires_a_category(self, decide):
        d = decide(
            domain="catalogue",
            action="add_product_category_member",
            nouls={"has_product_category_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_product_category_id"]

    def test_price_action_also_requires_a_price_type(self, decide):
        d = decide(
            domain="pricing",
            action="create_product_price",
            nouls={"has_product_price_type_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_product_price_type_id"]

    def test_promo_code_action_requires_a_promotion(self, decide):
        d = decide(
            domain="pricing",
            action="create_product_promo_code",
            nouls={"has_product_promo_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_product_promo_id"]

    def test_supplier_mapping_also_requires_a_party(self, decide):
        d = decide(
            domain="sourcing",
            action="create_supplier_product",
            nouls={"has_party_id": 0.05},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_party_id"]

    @pytest.mark.parametrize("action", ["discontinue_product", "archive_product"])
    def test_closure_requires_a_product_id(self, decide, action):
        d = decide(
            text=f"{action.replace('_', ' ')} the product",
            domain="catalogue",
            action=action,
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_product_id"]

    @pytest.mark.parametrize(
        "action,text,skill",
        [
            (
                "discontinue_product",
                "discontinue product 10001",
                "skills/08-closure/08.1-product-discontinue.md",
            ),
            (
                "archive_product",
                "archive PROD-2002, confirm",
                "skills/08-closure/08.2-product-archive.md",
            ),
        ],
    )
    def test_closure_with_product_id_routes_to_closure_skill(
        self, decide, action, text, skill
    ):
        d = decide(
            text=text,
            domain="catalogue",
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "catalogue"
        assert d.skill_file == skill
        assert d.approval_required

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("discontinue product 10001", "10001"),
            ("productId=10002", "10002"),
            ("archive product PROD-3003", "PROD-3003"),
            ("PRODUCT-4004 was archived", "PRODUCT-4004"),
            ("product 12345", "12345"),
            ("Close the product.", None),
            ("archive the records", None),
            ("discontinue product records", None),
            ("discontinue the product", None),
        ],
    )
    def test_extract_product_id(self, text, expected):
        assert routing.extract_product_id(text) == expected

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
        plan = routing.closure_plan("discontinue_product", "discontinue product 10001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "discontinue_product"
        assert plan["args"] == {"product_id": "10001"}

        confirmed = routing.closure_plan(
            "discontinue_product", "yes, confirm product 10001"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "discontinue_product"

    def test_archive_plan_uses_archive_tool(self):
        plan = routing.closure_plan("archive_product", "confirm archive PROD-2002")
        assert plan["execute"]
        assert plan["tool"] == "archive_product"

    def test_closure_plan_without_id_asks_for_one(self):
        assert routing.closure_plan(
            "discontinue_product", "discontinue the product"
        ) == {"needs_product_id": True}

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_product", "create product Widget") == {}

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="pricing",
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
        d = decide(domain="catalogue", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("catalogue", "create_product", "create a FINISHED_GOOD product Widget"),
            ("pricing", "create_product_price", "price product 10001 at 19.99"),
            ("pricing", "create_product_promo", "create a promotion for product 10001"),
            ("sourcing", "create_supplier_product", "map supplier 20001 to product 10001"),
            (
                "sourcing",
                "update_product_average_cost",
                "set the average cost of product 10001 to 12.50",
            ),
            ("catalogue", "discontinue_product", "discontinue product 10001, confirm"),
            ("catalogue", "archive_product", "archive product 10001, confirm"),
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
            domain="pricing",
            action="create_product_promo_code",
            nouls={"is_write_operation": 0.95, "pii_sensitive": 0.95},
        )
        assert d.approval_required

    def test_retry_write_requires_approval(self, decide):
        d = decide(
            domain="catalogue",
            action="update",
            nouls={"is_write_operation": 0.95, "prior_failure": 0.90},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="catalogue", action="read", nouls={"has_product_id": 0.95})
        assert not d.approval_required

    def test_pii_read_escalates_model_tier(self, decide):
        d = decide(
            domain="pricing",
            action="read",
            nouls={"pii_sensitive": 0.95},
        )
        assert d.level == "super"
        assert not d.approval_required

    def test_update_outside_the_approval_list_is_not_gated(self, decide):
        d = decide(
            domain="catalogue",
            action="update",
            nouls={"is_write_operation": 0.95},
        )
        assert not d.approval_required
