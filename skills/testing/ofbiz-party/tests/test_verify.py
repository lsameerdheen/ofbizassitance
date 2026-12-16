"""Guard-rail verification for the party agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is a cheap,
deterministic check of the reply shape and the R-PARTY rules — no LLM, no MCP.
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


def test_party_intent_without_id_is_a_violation():
    ok, violations = routing.verify({"intent": "party", "first_name": "Ada"})
    assert not ok
    assert any("party: party_id is required" in v for v in violations)


class TestPartyIdRequirement:
    def test_relationship_needs_both_party_ids(self):
        ok, violations = routing.verify({"intent": "party_relationship"})
        assert not ok
        assert any("R-PARTY-003" in v for v in violations)

    def test_relationship_rejects_self_edge(self):
        ok, violations = routing.verify(
            {
                "intent": "party_relationship",
                "party_id_from": "10001",
                "party_id_to": "10001",
            }
        )
        assert not ok
        assert any("R-PARTY-003" in v for v in violations)

    def test_relationship_with_two_parties_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "party_relationship",
                "party_id_from": "10001",
                "party_id_to": "10002",
                "party_relationship_type_id": "PARENT_CHILD",
            }
        )
        assert ok, violations

    def test_supplier_rating_needs_a_product(self):
        ok, violations = routing.verify(
            {"intent": "supplier_rating", "party_id": "10001"}
        )
        assert not ok
        assert any("product_id is required" in v for v in violations)

    def test_supplier_rating_type_needs_its_id(self):
        ok, violations = routing.verify({"intent": "supplier_rating_type"})
        assert not ok
        assert any("supplier_rating_type_id is required" in v for v in violations)

    def test_contact_mech_needs_its_id(self):
        ok, violations = routing.verify(
            {"intent": "contact_mech", "party_id": "10001"}
        )
        assert not ok
        assert any("contact_mech_id is required" in v for v in violations)


class TestGuardRails:
    def test_clean_person_reply_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "party",
                "party_id": "10001",
                "party_type_id": "PERSON",
                "first_name": "Ada",
                "last_name": "Lovelace",
                "status_id": "PARTY_ENABLED",
                "is_archived": False,
            }
        )
        assert ok, violations

    def test_r_party_001_unknown_type_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "party",
                "party_id": "10001",
                "party_type_id": "ROBOT",
            }
        )
        assert not ok
        assert any("R-PARTY-001" in v for v in violations)

    def test_r_party_001_person_and_group_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "party",
                "party_id": "10001",
                "party_type_id": "PERSON",
                "first_name": "Ada",
                "group_name": "Acme",
            }
        )
        assert not ok
        assert any("R-PARTY-001" in v for v in violations)

    def test_r_party_002_vendor_without_supplier_role_is_rejected(self):
        ok, violations = routing.verify(
            {"intent": "vendor", "party_id": "10001", "has_supplier_role": False}
        )
        assert not ok
        assert any("R-PARTY-002" in v for v in violations)

    def test_r_party_002_vendor_with_supplier_role_passes(self):
        ok, violations = routing.verify(
            {"intent": "vendor", "party_id": "10001", "has_supplier_role": True}
        )
        assert ok, violations

    def test_r_party_004_postal_address_needs_country_and_city(self):
        ok, violations = routing.verify(
            {
                "intent": "contact_mech",
                "party_id": "10001",
                "contact_mech_id": "CM-1",
                "contact_mech_type_id": "POSTAL_ADDRESS",
            }
        )
        assert not ok
        assert any("R-PARTY-004" in v for v in violations)

    def test_r_party_004_complete_postal_address_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "contact_mech",
                "party_id": "10001",
                "contact_mech_id": "CM-1",
                "contact_mech_type_id": "POSTAL_ADDRESS",
                "country_geo_id": "USA",
                "city": "Austin",
            }
        )
        assert ok, violations

    def test_r_party_005_identification_needs_a_catalogue_type(self):
        ok, violations = routing.verify(
            {"intent": "party_identification", "party_id": "10001"}
        )
        assert not ok
        assert any("R-PARTY-005" in v for v in violations)

    def test_r_party_005_catalogued_identification_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "party_identification",
                "party_id": "10001",
                "party_identification_type_id": "TAX_ID",
            }
        )
        assert ok, violations

    def test_r_party_imm_write_against_archived_party_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "party_role",
                "party_id": "10001",
                "is_archived": True,
                "status": "success",
            }
        )
        assert not ok
        assert any("R-PARTY-IMM" in v for v in violations)

    def test_r_party_imm_terminal_status_is_rejected(self):
        ok, violations = routing.verify(
            {
                "intent": "party",
                "party_id": "10001",
                "party_type_id": "PERSON",
                "first_name": "Ada",
                "status": "success",
                "status_id": "PARTY_ARCHIVED",
            }
        )
        assert not ok
        assert any("R-PARTY-IMM" in v for v in violations)

    def test_deactivate_requires_disabled_status(self):
        ok, violations = routing.verify(
            {"intent": "party_deactivate", "party_id": "10001", "is_deactivated": False}
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_requires_archive_marker(self):
        ok, violations = routing.verify(
            {"intent": "party_archive", "party_id": "10001", "is_archived": False}
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)

    def test_clean_deactivate_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "party_deactivate",
                "party_id": "10001",
                "status_id": "PARTY_DISABLED",
                "is_deactivated": True,
            }
        )
        assert ok, violations

    def test_clean_archive_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "party_archive",
                "party_id": "10001",
                "status_id": "PARTY_ARCHIVED",
                "is_archived": True,
            }
        )
        assert ok, violations
