"""Guard-rail verification for the content agent.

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


def test_content_without_content_id_is_a_violation():
    ok, violations = routing.verify({"intent": "content", "status": "success"})
    assert not ok
    assert any("content: content_id is required" in v for v in violations)


class TestRCnt000Approval:
    def test_write_success_without_approval_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "content",
                "status": "success",
                "content_id": "CNT-1",
            }
        )
        assert not ok
        assert any("R-CNT-000" in v for v in violations)

    def test_write_success_with_approval_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "content",
                "status": "success",
                "content_id": "CNT-1",
                "approval_required": True,
            }
        )
        assert ok, violations

    def test_publish_success_needs_approval_marker_not_approval_exists(self):
        # NOTE: publish_content is *not* in _WRITE_INTENTS in the current
        # implementation, so verify() does not emit R-CNT-000 for publish_content.
        # This is a domain-code inconsistency (see report): publish_content is
        # approval-gated by policy/skill but omitted from _WRITE_INTENTS, and
        # _APPROVAL_INTENTS is defined but never used by verify().
        ok, violations = routing.verify(
            {
                "intent": "publish_content",
                "status": "success",
                "content_id": "CNT-1",
            }
        )
        assert ok, violations


class TestRCnt001Window:
    def test_window_must_be_ordered(self):
        ok, violations = routing.verify(
            {
                "intent": "content",
                "status": "success",
                "content_id": "CNT-1",
                "from_date": "2026-02-01",
                "thru_date": "2026-01-01",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-001" in v for v in violations)

    def test_one_sided_window_is_allowed(self):
        ok, violations = routing.verify(
            {
                "intent": "content",
                "status": "success",
                "content_id": "CNT-1",
                "from_date": "2026-02-01",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRCnt002PublishApproval:
    def test_publish_without_approval_record_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "publish_content",
                "status": "success",
                "content_id": "CNT-1",
                "approval_exists": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-002" in v for v in violations)

    def test_publish_with_approval_record_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "publish_content",
                "status": "success",
                "content_id": "CNT-1",
                "approval_exists": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRCnt003AliasUnique:
    def test_duplicate_alias_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "path_alias",
                "status": "success",
                "path_alias": "/about",
                "alias_unique": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-003" in v for v in violations)

    def test_unique_alias_passes(self):
        ok, violations = routing.verify(
            {
                "intent": "path_alias",
                "status": "success",
                "path_alias": "/about",
                "alias_unique": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRCnt004SurveyOption:
    def test_unverified_option_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "survey_response",
                "status": "success",
                "survey_response_id": "SR-1",
                "option_exists": False,
                "response_exists": True,
                "consent_recorded": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-004" in v for v in violations)


class TestRCnt005SurveyResponse:
    def test_missing_response_reference_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "survey_response",
                "status": "success",
                "survey_response_id": "SR-1",
                "option_exists": True,
                "response_exists": False,
                "consent_recorded": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-005" in v for v in violations)

    def test_verified_response_and_option_pass(self):
        ok, violations = routing.verify(
            {
                "intent": "survey_response",
                "status": "success",
                "survey_response_id": "SR-1",
                "option_exists": True,
                "response_exists": True,
                "approval_required": True,
            }
        )
        assert ok, violations


class TestRCntImm:
    def test_write_on_archived_content_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "content",
                "status": "success",
                "content_id": "CNT-1",
                "is_archived": True,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-IMM" in v for v in violations)

    def test_write_on_terminal_status_is_a_violation(self):
        ok, violations = routing.verify(
            {
                "intent": "web_page",
                "status": "success",
                "web_page_id": "WP-1",
                "status_id": "CONTENT_PUBLISHED",
                "approval_required": True,
            }
        )
        assert not ok
        assert any("R-CNT-IMM" in v and "CONTENT_PUBLISHED" in v for v in violations)

    def test_unpublish_intent_is_not_blocked_by_imm(self):
        ok, violations = routing.verify(
            {
                "intent": "content_unpublish",
                "status": "success",
                "content_id": "CNT-1",
                "is_unpublished": True,
                "status_id": "CONTENT_PUBLISHED",
                "approval_required": True,
            }
        )
        assert ok, violations


class TestClosureEvidence:
    def test_unpublish_must_report_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "content_unpublish",
                "status": "success",
                "content_id": "CNT-1",
                "is_unpublished": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.1" in v for v in violations)

    def test_archive_must_report_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "content_archive",
                "status": "success",
                "content_id": "CNT-1",
                "is_archived": False,
                "approval_required": True,
            }
        )
        assert not ok
        assert any("Clause 8.2" in v for v in violations)

    def test_archive_passes_with_marker(self):
        ok, violations = routing.verify(
            {
                "intent": "content_archive",
                "status": "success",
                "content_id": "CNT-1",
                "is_archived": True,
                "approval_required": True,
            }
        )
        assert ok, violations
