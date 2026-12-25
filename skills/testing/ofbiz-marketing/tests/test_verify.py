"""Guard-rail verification for the marketing agent.

Exercises ``systemonedecition.verify()`` directly. The verifier is deterministic
and cheap - no LLM, no MCP.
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


def test_campaign_without_campaign_id_is_a_violation():
    ok, violations = routing.verify({"intent": "campaign", "status": "success"})
    assert not ok
    assert any("campaign: campaign_id is required" in v for v in violations)


class TestRMktg000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign",
                "status": "success",
                "campaign_id": "CAMP-1",
            }
        )
        assert not ok
        assert any("R-MKTG-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign",
                "status": "success",
                "campaign_id": "CAMP-1",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRMktg001CampaignWindow:
    def test_window_must_be_ordered(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign",
                "status": "success",
                "campaign_id": "CAMP-1",
                "from_date": "2026-02-01",
                "thru_date": "2026-01-01",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-001" in v for v in violations)

    def test_one_sided_window_is_allowed(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign",
                "status": "success",
                "campaign_id": "CAMP-1",
                "from_date": "2026-02-01",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRMktg002ContactListParty:
    def test_party_must_exist(self):
        ok, violations = routing.verify(
            {
                "intent": "contact_list_party",
                "status": "success",
                "contact_list_id": "CL-1",
                "party_exists": False,
                "consent_recorded": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-002" in v for v in violations)

    def test_party_exists_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "contact_list_party",
                "status": "success",
                "contact_list_id": "CL-1",
                "party_exists": True,
                "consent_recorded": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRMktg003Stage:
    def test_unknown_stage_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "sales_opportunity",
                "status": "success",
                "sales_opportunity_id": "OPP-1",
                "stage_exists": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-003" in v for v in violations)

    def test_known_stage_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "sales_opportunity",
                "status": "success",
                "sales_opportunity_id": "OPP-1",
                "stage_exists": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRMktg004TrackingCode:
    def test_window_must_be_ordered(self):
        ok, violations = routing.verify(
            {
                "intent": "tracking_code",
                "status": "success",
                "tracking_code_id": "TRK-1",
                "from_date": "2026-02-01",
                "thru_date": "2026-01-01",
                "tracking_code_unique": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-004: tracking_code from_date" in v for v in violations)

    def test_non_unique_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "tracking_code",
                "status": "success",
                "tracking_code_id": "TRK-1",
                "tracking_code_unique": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-004: tracking_code is not unique" in v for v in violations)


class TestRMktg005Consent:
    def test_subscription_write_without_consent_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "subscription",
                "status": "success",
                "subscription_id": "SUB-1",
                "consent_recorded": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-005" in v for v in violations)

    def test_subscription_write_with_consent_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "subscription",
                "status": "success",
                "subscription_id": "SUB-1",
                "consent_recorded": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRMktgImm:
    def test_write_on_archived_campaign_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_role",
                "status": "success",
                "campaign_id": "CAMP-1",
                "is_archived": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-IMM" in v for v in violations)

    def test_write_on_terminal_campaign_status_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_role",
                "status": "success",
                "campaign_id": "CAMP-1",
                "status_id": "MKTG_COMPLETED",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-MKTG-IMM" in v and "MKTG_COMPLETED" in v for v in violations)

    def test_campaign_close_intent_is_not_blocked_by_imm(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_close",
                "status": "success",
                "campaign_id": "CAMP-1",
                "is_closed": True,
                "status_id": "MKTG_COMPLETED",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestClosureEvidence:
    def test_close_must_report_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_close",
                "status": "success",
                "campaign_id": "CAMP-1",
                "is_closed": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_must_report_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_archive",
                "status": "success",
                "campaign_id": "CAMP-1",
                "is_archived": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)

    def test_archive_passes_with_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "campaign_archive",
                "status": "success",
                "campaign_id": "CAMP-1",
                "is_archived": True,
                "approval_required": True,
            }
        )
        assert ok, violations
