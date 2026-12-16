"""Guard-rail verification for the facility & inventory agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-FAC rules — no LLM, no MCP.
"""
from __future__ import annotations

import support

support.bootstrap_path()

import systemonedecition as routing  # noqa: E402


def test_missing_intent_is_a_violation():
    ok, violations = routing.verify({"status": "success"})
    assert not ok
    assert "missing intent" in violations


def test_facility_intent_without_id_is_a_violation():
    ok, violations = routing.verify({"intent": "facility", "facility_name": "East DC"})
    assert not ok
    assert any("facility_id is required" in v for v in violations)


def test_inventory_item_intent_without_id_is_a_violation():
    ok, violations = routing.verify({"intent": "inventory_item", "product_id": "P-1"})
    assert not ok
    assert any("inventory_item_id is required" in v for v in violations)


def test_physical_inventory_intent_without_id_is_a_violation():
    ok, violations = routing.verify({"intent": "physical_inventory", "facility_id": "10000"})
    assert not ok
    assert any("physical_inventory_id is required" in v for v in violations)


class TestGuardRails:
    def test_clean_facility_reply_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "facility",
                "facility_id": "10000",
                "facility_name": "East DC",
                "is_closed": False,
                "is_archived": False,
            }
        )
        assert ok, violations

    def test_r_fac_001_negative_on_hand_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item",
                "inventory_item_id": "INV-1001",
                "quantity_on_hand_total": -5,
            }
        )
        assert not ok
        assert any("R-FAC-001" in v for v in violations)

    def test_r_fac_001_negative_after_detail_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_detail",
                "inventory_item_id": "INV-1001",
                "quantity_on_hand_before": 2,
                "quantity_on_hand_diff": -5,
                "quantity_on_hand_after": -3,
            }
        )
        assert not ok
        assert any("R-FAC-001" in v for v in violations)

    def test_r_fac_002_same_facility_transfer_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_transfer",
                "inventory_item_id": "INV-1001",
                "from_facility_id": "10000",
                "to_facility_id": "10000",
            }
        )
        assert not ok
        assert any("R-FAC-002" in v for v in violations)

    def test_r_fac_002_distinct_facilities_pass(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_transfer",
                "inventory_item_id": "INV-1001",
                "from_facility_id": "10000",
                "to_facility_id": "20000",
            }
        )
        assert ok, violations

    def test_r_fac_003_non_reconciling_diff_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_detail",
                "inventory_item_id": "INV-1001",
                "quantity_on_hand_before": 5,
                "quantity_on_hand_diff": 2,
                "quantity_on_hand_after": 9,
            }
        )
        assert not ok
        assert any("R-FAC-003" in v for v in violations)

    def test_r_fac_003_reconciling_diff_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_detail",
                "inventory_item_id": "INV-1001",
                "quantity_on_hand_before": 5,
                "quantity_on_hand_diff": 2,
                "quantity_on_hand_after": 7,
            }
        )
        assert ok, violations

    def test_r_fac_004_unknown_status_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_status",
                "inventory_item_id": "INV-1001",
                "status_id": "INV_STTS_LOST",
            }
        )
        assert not ok
        assert any("R-FAC-004" in v for v in violations)

    def test_r_fac_004_terminal_status_is_read_only(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_status",
                "inventory_item_id": "INV-1001",
                "previous_status": "INV_STTS_SCRAPPED",
                "status_id": "INV_STTS_AVAILABLE",
            }
        )
        assert not ok
        assert any("R-FAC-004" in v for v in violations)

    def test_r_fac_004_legal_status_change_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_status",
                "inventory_item_id": "INV-1001",
                "previous_status": "INV_STTS_AVAILABLE",
                "status_id": "INV_STTS_ON_HOLD",
            }
        )
        assert ok, violations

    def test_r_fac_005_variance_requires_physical_inventory(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_variance",
                "inventory_item_id": "INV-1001",
                "quantity_on_hand_var": -1,
            }
        )
        assert not ok
        assert any("R-FAC-005" in v for v in violations)

    def test_r_fac_005_variance_with_physical_inventory_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "inventory_item_variance",
                "inventory_item_id": "INV-1001",
                "physical_inventory_id": "PHYINV-1",
                "quantity_on_hand_var": -1,
            }
        )
        assert ok, violations

    def test_close_requires_audit_marker(self):
        ok, violations = routing.verify(
            {"intent": "facility_close", "facility_id": "10000", "is_closed": False}
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_requires_archive_marker(self):
        ok, violations = routing.verify(
            {"intent": "facility_archive", "facility_id": "10000", "is_archived": False}
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)

    def test_clean_close_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "facility_close",
                "facility_id": "10000",
                "physical_inventory_id": "PHYINV-1",
                "is_closed": True,
                "is_archived": False,
            }
        )
        assert ok, violations
