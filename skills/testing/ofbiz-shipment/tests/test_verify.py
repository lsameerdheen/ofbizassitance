"""Guard-rail verification for the shipment agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-SHP rules — no LLM, no MCP.
"""
from __future__ import annotations

import pytest

import support

support.bootstrap_path()

import systemonedecition as routing  # noqa: E402


def test_missing_intent_is_a_violation():
    ok, violations = routing.verify({"status": "SHIPMENT_DELIVERED"})
    assert not ok
    assert "missing intent" in violations


def test_unknown_status_is_a_violation():
    ok, violations = routing.verify(
        {"intent": "shipment_status", "status": "SHIPMENT_LOST"}
    )
    assert not ok
    assert any("unknown shipment status" in v for v in violations)


def test_clean_delivered_reply_passes():
    ok, violations = routing.verify(
        {
            "intent": "shipment_delivery",
            "shipment_id": "SHP-1001",
            "status": "SHIPMENT_DELIVERED",
            "delivery_id": "DLV-2001",
            "actual_arrival_date": "2026-12-11",
            "financial_settlement": False,
        }
    )
    assert ok
    assert violations == []


class TestGuardRails:
    def test_r_shp_001_partial_flag_is_mandatory(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment",
                "status": "SHIPMENT_INPUT",
                "items": [{"product_id": "SKU-1", "quantity": 5}],
            }
        )
        assert not ok
        assert any("R-SHP-001" in v for v in violations)

    def test_r_shp_001_partial_flag_present(self):
        ok, _ = routing.verify(
            {
                "intent": "shipment",
                "status": "SHIPMENT_INPUT",
                "items": [{"product_id": "SKU-1", "quantity": 5}],
                "partial_shipment": False,
            }
        )
        assert ok

    def test_r_shp_002_shipped_without_tracking_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_status",
                "status": "SHIPMENT_SHIPPED",
                "tracking_numbers": {},
            }
        )
        assert not ok
        assert any("R-SHP-002" in v for v in violations)

    def test_r_shp_002_shipped_with_tracking_passes(self):
        ok, _ = routing.verify(
            {
                "intent": "shipment_status",
                "status": "SHIPMENT_SHIPPED",
                "tracking_numbers": {"PKG-1": "1Z999"},
            }
        )
        assert ok

    def test_f4_shipped_reply_needs_expected_delivery_date(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_status",
                "status": "SHIPMENT_SHIPPED",
                "tracking_numbers": {"PKG-1": "1Z999"},
                "ship_date": "2026-12-11",
            }
        )
        assert not ok
        assert any("F-4" in v for v in violations)

    def test_r_shp_003_over_pick_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "picklist_item",
                "quantity": 5,
                "quantity_picked": 6,
            }
        )
        assert not ok
        assert any("R-SHP-003" in v for v in violations)

    def test_f5_completion_pct_must_be_in_range(self):
        ok, violations = routing.verify(
            {
                "intent": "picklist",
                "quantity": 5,
                "quantity_picked": 5,
                "picklist_completion_pct": 140,
            }
        )
        assert not ok
        assert any("F-5" in v for v in violations)

    def test_r_shp_004_package_content_needs_ids(self):
        ok, violations = routing.verify(
            {"intent": "shipment_package_content", "packed_quantity": 1}
        )
        assert not ok
        assert any("R-SHP-004" in v for v in violations)

    def test_r_shp_004_packed_cannot_exceed_item_quantity(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_package_content",
                "shipment_id": "SHP-1001",
                "shipment_package_seq_id": "1",
                "packed_quantity": 3,
                "item_quantity": 2,
            }
        )
        assert not ok
        assert any("exceeds item quantity" in v for v in violations)

    def test_r_shp_005_receipt_must_reconcile(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_receipt",
                "reconciliation": {"reconciled": False},
            }
        )
        assert not ok
        assert any("R-SHP-005" in v for v in violations)

    def test_delivery_never_settles_financially(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_delivery",
                "status": "SHIPMENT_DELIVERED",
                "financial_settlement": True,
            }
        )
        assert not ok
        assert any("financial settlement" in v for v in violations)

    def test_close_requires_delivered_and_closed_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_close",
                "status": "SHIPMENT_INPUT",
                "is_closed": False,
            }
        )
        assert not ok
        assert any("Clause 9.1" in v for v in violations)

    def test_archive_requires_archived_marker(self):
        ok, violations = routing.verify(
            {"intent": "shipment_archive", "is_archived": False}
        )
        assert not ok
        assert any("Clause 9.2" in v for v in violations)

    def test_clean_close_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "shipment_close",
                "status": "SHIPMENT_DELIVERED",
                "is_closed": True,
            }
        )
        assert ok, violations
