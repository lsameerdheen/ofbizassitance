"""Guard-rail verification for the other-domain agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-OTH rules - no LLM, no MCP.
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


def test_uom_without_an_id_is_a_violation():
    ok, violations = routing.verify({"intent": "uom", "status": "success"})
    assert not ok
    assert any("uom: uom_id is required" in v for v in violations)


def test_archive_without_a_record_id_is_a_violation():
    ok, violations = routing.verify(
        {"intent": "archive_record", "status": "success", "entity_name": "Enumeration"}
    )
    assert not ok
    assert any("record_id is required" in v for v in violations)


class TestROth000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {"intent": "uom", "status": "SUCCESS", "uom_id": "UOM_KG"}
        )
        assert not ok
        assert any("R-OTH-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "uom",
                "status": "SUCCESS",
                "uom_id": "UOM_KG",
                "uom_type_id": "WEIGHT",
                "uom_type_valid": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_read_success_does_not_need_approval(self):
        ok, violations = routing.verify(
            {
                "intent": "reference_lookup",
                "status": "SUCCESS",
                "reference_type": "uom",
                "mutated": False,
            }
        )
        assert ok, violations


class TestROth001UomType:
    def test_invalid_uom_type_flag_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "uom",
                "status": "SUCCESS",
                "uom_id": "UOM_KG",
                "uom_type_valid": False,
                "approval_required": True,
            }
        )
        assert any("R-OTH-001" in v for v in violations)

    def test_invalid_uom_type_key_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "uom",
                "status": "SUCCESS",
                "uom_id": "UOM_KG",
                "invalid_uom_type": True,
                "approval_required": True,
            }
        )
        assert any("R-OTH-001" in v for v in violations)


class TestROth002EnumType:
    def test_invalid_enum_type_flag_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "enumeration",
                "status": "SUCCESS",
                "enum_type_id": "ORDER_TYPE",
                "enum_type_valid": False,
                "approval_required": True,
            }
        )
        assert any("R-OTH-002" in v for v in violations)

    def test_valid_enum_type_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "enumeration",
                "status": "SUCCESS",
                "enum_type_id": "ORDER_TYPE",
                "enum_type_valid": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestROth003Window:
    def test_from_date_after_thru_date_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "custom_time_period",
                "status": "SUCCESS",
                "custom_time_period_id": "PERIOD_FY2026",
                "from_date": "2026-12-31",
                "thru_date": "2026-01-01",
                "approval_required": True,
            }
        )
        assert any("R-OTH-003" in v for v in violations)

    def test_equal_dates_are_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "custom_time_period",
                "status": "SUCCESS",
                "custom_time_period_id": "PERIOD_FY2026",
                "from_date": "2026-01-01",
                "thru_date": "2026-01-01",
                "approval_required": True,
            }
        )
        assert any("R-OTH-003" in v for v in violations)

    def test_explicit_invalid_window_flag_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "custom_time_period",
                "status": "SUCCESS",
                "custom_time_period_id": "PERIOD_FY2026",
                "valid_window": False,
                "approval_required": True,
            }
        )
        assert any("R-OTH-003" in v for v in violations)

    def test_ordered_window_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "custom_time_period",
                "status": "SUCCESS",
                "custom_time_period_id": "PERIOD_FY2026",
                "from_date": "2026-01-01",
                "thru_date": "2026-12-31",
                "valid_window": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestROth004Temporal:
    def test_unresolved_expression_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "temporal_expression",
                "status": "SUCCESS",
                "temp_expr_id": "TE-1001",
                "resolves_to_date": False,
                "approval_required": True,
            }
        )
        assert any("R-OTH-004" in v for v in violations)

    def test_zero_dates_resolved_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "temporal_expression",
                "status": "SUCCESS",
                "temp_expr_id": "TE-1001",
                "dates_resolved": 0,
                "approval_required": True,
            }
        )
        assert any("R-OTH-004" in v for v in violations)

    def test_resolved_expression_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "temporal_expression",
                "status": "SUCCESS",
                "temp_expr_id": "TE-1001",
                "dates_resolved": 2,
                "resolves_to_date": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestROth005Notes:
    def test_note_update_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "note_data",
                "status": "SUCCESS",
                "note_id": "NOTE-1001",
                "note_updated": True,
                "approval_required": True,
            }
        )
        assert any("R-OTH-005" in v for v in violations)

    def test_note_delete_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "note_data",
                "status": "SUCCESS",
                "note_id": "NOTE-1001",
                "note_deleted": True,
                "approval_required": True,
            }
        )
        assert any("R-OTH-005" in v for v in violations)

    def test_append_only_note_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "note_data",
                "status": "SUCCESS",
                "note_id": "NOTE-1001",
                "note_updated": False,
                "note_deleted": False,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestReadOnlyLookup:
    def test_mutating_lookup_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "perform_find",
                "status": "SUCCESS",
                "entity_name": "Party",
                "mutated": True,
            }
        )
        assert any("must not mutate" in v for v in violations)

    def test_read_only_lookup_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "perform_find",
                "status": "SUCCESS",
                "entity_name": "Party",
                "mutated": False,
            }
        )
        assert ok, violations


class TestROthImm:
    def test_write_on_archived_record_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "document",
                "status": "SUCCESS",
                "document_id": "DOC-1001",
                "is_archived": True,
                "approval_required": True,
            }
        )
        assert any("R-OTH-IMM" in v for v in violations)

    def test_reversal_on_archived_record_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "document",
                "status": "SUCCESS",
                "document_id": "DOC-1001",
                "is_archived": True,
                "is_reversal": True,
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_read_on_archived_record_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "reference_lookup",
                "status": "SUCCESS",
                "reference_type": "uom",
                "is_archived": True,
                "mutated": False,
            }
        )
        assert ok, violations


class TestClosure:
    def test_archive_without_archive_evidence_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_record",
                "status": "SUCCESS",
                "entity_name": "Enumeration",
                "record_id": "ENUM-1001",
                "is_archived": False,
                "approval_required": True,
            }
        )
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_that_deletes_the_row_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_record",
                "status": "SUCCESS",
                "entity_name": "Enumeration",
                "record_id": "ENUM-1001",
                "is_archived": True,
                "row_deleted": True,
                "approval_required": True,
            }
        )
        assert any("must not delete" in v for v in violations)

    def test_archive_with_marker_and_retention_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "archive_record",
                "status": "SUCCESS",
                "entity_name": "Enumeration",
                "record_id": "ENUM-1001",
                "is_archived": True,
                "row_deleted": False,
                "approval_required": True,
            }
        )
        assert ok, violations
