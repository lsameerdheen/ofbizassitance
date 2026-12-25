"""Deterministic tests for the content routing policy (``decide``).

Mirrors ``docdev/content_domain.md``: three routes (authoring, web, survey),
the nine-action approval list, the four-action ``interrupt_on`` intent and the
Clause 8.1 / 8.2 closure planner. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("authoring", "skills/05-authoring/05.1-content-create.md"),
            ("web", "skills/06-web/06.1-web-site-page.md"),
            ("survey", "skills/07-survey/07.1-survey-define.md"),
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
            ("authoring", "read", "has_content_id"),
            ("authoring", "associate_content", "has_content_id"),
            ("authoring", "approve_content", "has_content_id"),
            ("authoring", "publish_content", "has_content_id"),
            ("web", "read", "has_web_site_id"),
            ("web", "create_web_page", "has_web_site_id"),
            ("web", "add_publish_point", "has_content_id"),
            ("web", "add_path_alias", "has_web_site_id"),
            ("survey", "read", "has_survey_id"),
            ("survey", "add_survey_question", "has_survey_id"),
            ("survey", "add_survey_question_option", "has_survey_question_id"),
            ("survey", "create_survey_response", "has_survey_id"),
        ],
    )
    def test_missing_required_id_forces_clarification(self, decide, domain, action, missing):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_add_publish_point_also_requires_web_site(self, decide):
        d = decide(
            domain="web",
            action="add_publish_point",
            nouls={"has_web_site_id": 0.05},
        )
        assert d.route == "clarify"
        assert "has_web_site_id" in d.missing_fields

    def test_add_path_alias_also_requires_path_alias(self, decide):
        d = decide(
            domain="web",
            action="add_path_alias",
            nouls={"has_path_alias": 0.05},
        )
        assert d.route == "clarify"
        assert "has_path_alias" in d.missing_fields

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="authoring",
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
        d = decide(domain="authoring", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(domain="authoring", action="read", scores={"complexity": 0.80})
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="survey", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "action,domain",
        [
            ("create_content", "authoring"),
            ("create_data_resource", "authoring"),
            ("approve_content", "authoring"),
            ("publish_content", "authoring"),
            ("create_web_site", "web"),
            ("create_web_page", "web"),
            ("create_survey", "survey"),
            ("unpublish_content", "authoring"),
            ("archive_content", "authoring"),
        ],
    )
    def test_listed_actions_require_approval(self, decide, action, domain):
        d = decide(
            text="content CNT-10001",
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_any_write_requires_approval(self, decide):
        d = decide(
            domain="web",
            action="add_path_alias",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="authoring", action="read")
        assert not d.approval_required

    def test_pii_read_escalates_model_tier(self, decide):
        d = decide(domain="survey", action="read", nouls={"pii_sensitive": 0.95})
        assert d.level == "super"
        assert not d.approval_required


class TestClosureRouting:
    def test_unpublish_without_content_id_clarifies(self, decide):
        d = decide(
            text="unpublish this content",
            domain="authoring",
            action="unpublish_content",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_content_id"]

    def test_unpublish_with_content_id_routes_to_closure_skill(self, decide):
        d = decide(
            text="unpublish content CNT-10001",
            domain="authoring",
            action="unpublish_content",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "authoring"
        assert d.skill_file == "skills/08-closure/08.1-content-unpublish.md"
        assert d.approval_required

    def test_archive_without_content_id_clarifies(self, decide):
        d = decide(
            text="archive the record",
            domain="authoring",
            action="archive_content",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_content_id"]

    def test_archive_with_content_id_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive content CNT-10001",
            domain="authoring",
            action="archive_content",
            nouls={"is_write_operation": 0.95},
        )
        assert d.skill_file == "skills/08-closure/08.2-content-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("unpublish content 10001", "10001"),
            ("contentId=CNT-10001", "CNT-10001"),
            ("CTNT-3003", "CTNT-3003"),
            ("content 987654", "987654"),
            ("unpublish this content", None),
            ("", None),
        ],
    )
    def test_extract_content_id(self, text, expected):
        assert routing.extract_content_id(text) == expected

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
    def test_plan_requires_content_id(self):
        assert routing.closure_plan("unpublish_content", "unpublish it") == {
            "needs_content_id": True
        }

    def test_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan("unpublish_content", "unpublish content CNT-10001")
        assert plan["needs_confirmation"]
        assert plan["tool"] == "unpublish_content"
        assert plan["args"] == {"content_id": "CNT-10001"}

        confirmed = routing.closure_plan(
            "unpublish_content", "confirm unpublish content CNT-10001"
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "unpublish_content"

    def test_archive_plan_executes_with_confirmation(self):
        plan = routing.closure_plan("archive_content", "confirm archive content CNT-10001")
        assert plan["execute"]
        assert plan["tool"] == "archive_content"
        assert plan["args"] == {"content_id": "CNT-10001"}

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan("archive_content", "archive content CNT-10001", approved=True)
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        # closure_plan returns needs_content_id for any action when no ID is present;
        # with an ID, unknown actions (not in _CLOSURE_TOOL) fall through to {}.
        assert routing.closure_plan("create_content", "create content") == {
            "needs_content_id": True
        }
        assert routing.closure_plan("create_content", "create content CNT-10001") == {}
