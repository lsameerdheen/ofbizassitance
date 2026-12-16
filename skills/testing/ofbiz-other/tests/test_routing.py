"""Deterministic tests for the other-domain routing policy (``decide``).

The module mirrors ``docdev/other_domain.md``: four routes (reference,
documents, lookup, router), the seven-action approval list, the three-action
``interrupt_on`` intent and the Clause 8.1 archive planner. No network, no LLM.
"""
from __future__ import annotations

import pytest

import systemonedecition as routing


class TestRoutingPolicy:
    @pytest.mark.parametrize(
        "domain,skill",
        [
            ("reference", "skills/05-reference/05.1-reference-lookup.md"),
            ("documents", "skills/06-documents/06.1-note-document.md"),
            ("lookup", "skills/07-lookup/07.1-perform-find.md"),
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
            ("reference", "read", "has_reference_id"),
            ("reference", "create_uom", "has_uom_id"),
            ("reference", "create_uom_conversion", "has_uom_id"),
            ("reference", "create_enumeration", "has_enum_type_id"),
            ("reference", "create_status_item", "has_status_id"),
            ("reference", "create_custom_time_period", "has_period_type_id"),
            ("reference", "create_temporal_expression", "has_temp_expr_id"),
            ("documents", "read", "has_document_id"),
            ("documents", "create_document", "has_document_id"),
            ("documents", "create_document_attribute", "has_document_id"),
            ("documents", "create_deliverable", "has_deliverable_id"),
            ("documents", "create_service_config", "has_job_id"),
            ("documents", "create_entity_sync_config", "has_entity_sync_id"),
            ("lookup", "read", "has_entity_name"),
            ("lookup", "perform_find", "has_entity_name"),
        ],
    )
    def test_missing_required_id_forces_clarification(
        self, decide, domain, action, missing
    ):
        d = decide(domain=domain, action=action, nouls={missing: 0.05})
        assert d.route == "clarify"
        assert missing in d.missing_fields

    def test_high_ambiguity_asks_for_domain_and_action(self, decide):
        d = decide(
            domain="reference",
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
        d = decide(domain="reference", action="read", domain_confidence=0.40)
        assert d.route == "router"
        assert d.skill_file == "skills/SKILL.md"

    def test_complexity_raises_the_model_tier(self, decide):
        d = decide(
            domain="reference",
            action="read",
            scores={"complexity": 0.80},
        )
        assert d.level == "super"

    def test_urgency_raises_priority(self, decide):
        d = decide(domain="lookup", action="read", scores={"urgency": 0.90})
        assert d.priority == "urgent"

    @pytest.mark.parametrize(
        "domain,action,text",
        [
            ("documents", "create_note_data", "add a note to party E10000"),
            ("documents", "create_document", "create document DOC-1001"),
            (
                "reference",
                "create_custom_time_period",
                "create period type FISCAL_YEAR from 2026-01-01 to 2026-12-31",
            ),
            (
                "reference",
                "create_temporal_expression",
                "create temporal expression TE-1001",
            ),
            ("reference", "create_uom", "create uom UOM_KG"),
            (
                "reference",
                "create_enumeration",
                "create enumeration enum type ORDER_TYPE",
            ),
            (
                "reference",
                "archive_record",
                "archive the Enumeration record ENUM-1001",
            ),
        ],
    )
    def test_listed_actions_require_approval(self, decide, domain, action, text):
        d = decide(
            text=text,
            domain=domain,
            action=action,
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_any_write_requires_approval(self, decide):
        d = decide(
            domain="reference",
            action="create_status_item",
            nouls={"is_write_operation": 0.95},
        )
        assert d.approval_required

    def test_plain_read_does_not_require_approval(self, decide):
        d = decide(domain="reference", action="read")
        assert not d.approval_required

    def test_lookup_read_does_not_require_approval(self, decide):
        d = decide(domain="lookup", action="perform_find")
        assert not d.approval_required


class TestClosureRouting:
    def test_archive_without_target_clarifies(self, decide):
        d = decide(
            text="archive the record",
            domain="reference",
            action="archive_record",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_entity_name", "has_record_id"]

    def test_archive_without_record_id_clarifies(self, decide):
        d = decide(
            text="archive the Enumeration record",
            domain="reference",
            action="archive_record",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "clarify"
        assert d.missing_fields == ["has_record_id"]

    def test_archive_with_target_routes_to_closure_skill(self, decide):
        d = decide(
            text="archive the Enumeration record ENUM-1001",
            domain="reference",
            action="archive_record",
            nouls={"is_write_operation": 0.95},
        )
        assert d.route == "reference"
        assert d.skill_file == "skills/08-closure/08.1-archive.md"
        assert d.approval_required


class TestExtractors:
    @pytest.mark.parametrize(
        "text,expected",
        [
            ("report for 2026-11", ("2026-11-01", "2026-11-30")),
            ("report 2026-02", ("2026-02-01", "2026-02-28")),
            (
                "report 2026-01-01 to 2026-01-31",
                ("2026-01-01", "2026-01-31"),
            ),
            ("report 2026-03-01 through 2026-03-15", ("2026-03-01", "2026-03-15")),
            ("report on the reference data", (None, None)),
            ("", (None, None)),
        ],
    )
    def test_extract_period(self, text, expected):
        assert routing.extract_period(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("entity: Party", "Party"),
            ("table: Uom", "Uom"),
            ("archive the Enumeration record", "Enumeration"),
            ("search the rows", None),
            ("", None),
        ],
    )
    def test_extract_entity_name(self, text, expected):
        assert routing.extract_entity_name(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("record id ENUM-1001", "ENUM-1001"),
            ("archive the Enumeration record ENUM-1001", "ENUM-1001"),
            ("UOM-1001", "UOM-1001"),
            ("archive the record", None),
            ("", None),
        ],
    )
    def test_extract_record_id(self, text, expected):
        assert routing.extract_record_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("uom id UOM_KG", "UOM_KG"),
            ("UOM-1001", "UOM-1001"),
            ("create the uom", None),
            ("", None),
        ],
    )
    def test_extract_uom_id(self, text, expected):
        assert routing.extract_uom_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("enum type ORDER_TYPE", "ORDER_TYPE"),
            ("enumTypeId=ORDER_STATUS", "ORDER_STATUS"),
            ("create the enumeration", None),
            ("", None),
        ],
    )
    def test_extract_enum_type_id(self, text, expected):
        assert routing.extract_enum_type_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("status id ORDER_APPROVED", "ORDER_APPROVED"),
            ("status: OTH_ARCHIVED", "OTH_ARCHIVED"),
            ("create the status", None),
            ("", None),
        ],
    )
    def test_extract_status_id(self, text, expected):
        assert routing.extract_status_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("period type FISCAL_YEAR", "FISCAL_YEAR"),
            ("periodTypeId=FISCAL_MONTH", "FISCAL_MONTH"),
            ("create the period", None),
            ("", None),
        ],
    )
    def test_extract_period_type_id(self, text, expected):
        assert routing.extract_period_type_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("temporal expression TE-1001", "TE-1001"),
            ("tempExprId=DAILY", "DAILY"),
            ("create the temporal expression", None),
            ("", None),
        ],
    )
    def test_extract_temporal_expression_id(self, text, expected):
        assert routing.extract_temporal_expression_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("deliverable DLV-1001", "DLV-1001"),
            ("deliverableId=DELIVERABLE-1002", "DELIVERABLE-1002"),
            ("create the deliverable", None),
            ("", None),
        ],
    )
    def test_extract_deliverable_id(self, text, expected):
        assert routing.extract_deliverable_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("service config JOB-1001", "JOB-1001"),
            ("job id JOB1002", "JOB1002"),
            ("create the job", None),
            ("", None),
        ],
    )
    def test_extract_job_id(self, text, expected):
        assert routing.extract_job_id(text) == expected

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("entity sync ESYNC-1001", "ESYNC-1001"),
            ("entitySyncId=SYNC-1002", "SYNC-1002"),
            ("create the entity sync", None),
            ("", None),
        ],
    )
    def test_extract_entity_sync_id(self, text, expected):
        assert routing.extract_entity_sync_id(text) == expected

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
    def test_archive_plan_requires_a_target(self):
        assert routing.closure_plan("archive_record", "archive the record") == {
            "needs_target": True,
            "missing": ["entity_name", "record_id"],
        }

    def test_archive_plan_requires_a_record_id(self):
        assert routing.closure_plan(
            "archive_record", "archive the Enumeration record"
        ) == {"needs_target": True, "missing": ["record_id"]}

    def test_archive_plan_requires_confirmation_then_executes(self):
        plan = routing.closure_plan(
            "archive_record", "archive the Enumeration record ENUM-1001"
        )
        assert plan["needs_confirmation"]
        assert plan["tool"] == "archive_record"
        assert plan["args"] == {
            "entity_name": "Enumeration",
            "record_id": "ENUM-1001",
        }

        confirmed = routing.closure_plan(
            "archive_record",
            "confirm archive the Enumeration record ENUM-1001",
        )
        assert confirmed["execute"]
        assert confirmed["tool"] == "archive_record"

    def test_explicitly_approved_flag_overrides_text(self):
        plan = routing.closure_plan(
            "archive_record",
            "archive the Enumeration record ENUM-1001",
            approved=True,
        )
        assert plan["execute"]

    def test_closure_plan_ignores_unknown_actions(self):
        assert routing.closure_plan("create_uom", "create a uom") == {}
