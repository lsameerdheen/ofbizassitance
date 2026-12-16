"""Guard-rail verification for the product agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-PROD rules — no LLM, no MCP.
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


def test_product_intent_without_id_is_a_violation():
    ok, violations = routing.verify({"intent": "product", "internal_name": "Widget"})
    assert not ok
    assert any("product: product_id is required" in v for v in violations)


class TestProductIdRequirement:
    def test_price_needs_a_product(self):
        ok, violations = routing.verify(
            {"intent": "product_price", "product_price_type_id": "PURCHASE"}
        )
        assert not ok
        assert any("product_price: product_id is required" in v for v in violations)

    def test_promo_code_needs_a_product(self):
        ok, violations = routing.verify(
            {"intent": "product_promo_code", "promo_code": "SPRING10"}
        )
        assert not ok
        assert any("product_promo_code: product_id is required" in v for v in violations)

    def test_supplier_product_needs_a_product(self):
        ok, violations = routing.verify(
            {"intent": "supplier_product", "party_id": "20001"}
        )
        assert not ok
        assert any("supplier_product: product_id is required" in v for v in violations)

    def test_average_cost_needs_a_product(self):
        ok, violations = routing.verify(
            {"intent": "product_average_cost", "average_cost": 12.5}
        )
        assert not ok
        assert any("product_average_cost: product_id is required" in v for v in violations)

    def test_discontinue_needs_a_product(self):
        ok, violations = routing.verify({"intent": "product_discontinue"})
        assert not ok
        assert any("product_discontinue: product_id is required" in v for v in violations)


class TestGuardRails:
    def test_clean_product_reply_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "product",
                "product_id": "10001",
                "product_type_id": "FINISHED_GOOD",
                "internal_name": "Widget",
                "status_id": "PROD_ENABLED",
                "is_archived": False,
            }
        )
        assert ok, violations

    def test_r_prod_001_product_without_type_is_rejected(self):
        ok, violations = routing.verify(
            {"intent": "product", "product_id": "10001", "status": "success"}
        )
        assert not ok
        assert any("R-PROD-001" in v for v in violations)

    def test_r_prod_002_negative_purchase_price_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "PURCHASE",
                "price": -1,
            }
        )
        assert not ok
        assert any("R-PROD-002" in v for v in violations)

    def test_r_prod_002_negative_average_cost_price_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "AVERAGE_COST",
                "price": -0.01,
            }
        )
        assert not ok
        assert any("R-PROD-002" in v for v in violations)

    def test_r_prod_002_list_price_may_be_negative(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "LIST_PRICE",
                "price": -1,
            }
        )
        assert ok, violations

    def test_r_prod_003_price_rule_window_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price_rule",
                "product_id": "10001",
                "from_date": "2026-02-01",
                "thru_date": "2026-01-01",
            }
        )
        assert not ok
        assert any("R-PROD-003" in v for v in violations)

    def test_r_prod_003_promo_window_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_promo",
                "product_id": "10001",
                "from_date": "2026-02-01T00:00:00",
                "thru_date": "2026-01-01T00:00:00",
            }
        )
        assert not ok
        assert any("R-PROD-003" in v for v in violations)

    def test_r_prod_004_supplier_product_without_role_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "supplier_product",
                "product_id": "10001",
                "party_id": "20001",
                "has_supplier_role": False,
            }
        )
        assert not ok
        assert any("R-PROD-004" in v for v in violations)

    def test_r_prod_004_supplier_product_with_role_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "supplier_product",
                "product_id": "10001",
                "party_id": "20001",
                "has_supplier_role": True,
            }
        )
        assert ok, violations

    def test_r_prod_005_gl_mapping_is_always_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_gl_account",
                "product_id": "10001",
                "gl_account_id": "4000",
            }
        )
        assert not ok
        assert any("R-PROD-005" in v for v in violations)

    def test_a3_unconfirmed_price_change_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "PURCHASE",
                "price": 50,
                "price_tolerance_exceeded": True,
                "price_change_confirmed": False,
            }
        )
        assert not ok
        assert any("A-3" in v for v in violations)

    def test_a3_confirmed_price_change_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "PURCHASE",
                "price": 50,
                "price_tolerance_exceeded": True,
                "price_change_confirmed": True,
            }
        )
        assert ok, violations

    def test_a3_unconfirmed_average_cost_change_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_average_cost",
                "product_id": "10001",
                "average_cost": 50,
                "price_tolerance_exceeded": True,
            }
        )
        assert not ok
        assert any("A-3" in v for v in violations)

    def test_r_prod_imm_write_against_archived_product_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product_price",
                "product_id": "10001",
                "product_price_type_id": "PURCHASE",
                "price": 10,
                "is_archived": True,
                "status": "success",
            }
        )
        assert not ok
        assert any("R-PROD-IMM" in v for v in violations)

    def test_r_prod_imm_terminal_status_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "product",
                "product_id": "10001",
                "product_type_id": "FINISHED_GOOD",
                "status": "success",
                "status_id": "PROD_ARCHIVED",
            }
        )
        assert not ok
        assert any("R-PROD-IMM" in v for v in violations)

    def test_discontinue_requires_a_discontinued_marker(self):
        ok, violations = routing.verify(
            {"intent": "product_discontinue", "product_id": "10001",
             "is_discontinued": False}
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_requires_an_archive_marker(self):
        ok, violations = routing.verify(
            {"intent": "product_archive", "product_id": "10001",
             "is_archived": False}
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)

    def test_clean_discontinue_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "product_discontinue",
                "product_id": "10001",
                "status_id": "PROD_DISCONTINUED",
                "is_discontinued": True,
                "is_archived": False,
            }
        )
        assert ok, violations

    def test_clean_archive_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "product_archive",
                "product_id": "10001",
                "status_id": "PROD_ARCHIVED",
                "is_discontinued": True,
                "is_archived": True,
            }
        )
        assert ok, violations
