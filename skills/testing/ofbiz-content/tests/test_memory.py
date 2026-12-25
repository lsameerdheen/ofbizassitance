"""Tests for the content memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_content_prefixes():
    found = mem._regex_ids(
        "content CNT-1001 and CTNT-1002; data resource DR-2001 and DATARESOURCE-2002; "
        "web site WS-3001 and WEBSITE-3002; survey SRV-4001 and SURVEY-4002; "
        "response SR-5001 and SURVEYRESP-5002"
    )
    assert found["open_content_ids"] == ["CNT-1001", "CTNT-1002"]
    assert found["open_data_resource_ids"] == ["DR-2001", "DATARESOURCE-2002"]
    assert found["open_web_site_ids"] == ["WS-3001", "WEBSITE-3002"]
    assert found["open_survey_ids"] == ["SRV-4001", "SURVEY-4002"]
    assert found["open_survey_response_ids"] == ["SR-5001", "SURVEYRESP-5002"]


def test_regex_ids_drop_marketing_prefixes():
    found = mem._regex_ids("CAMP-1001 CL-2002 SEG-3003 OPP-4004 TRK-5005")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:content",
        last_route="authoring",
        last_status="success",
        last_user_intent="create content CNT-1001",
        last_assistant_action="created content",
        open_content_ids=[mem.TrackedId("CNT-1001", 1, 1)],
        open_data_resource_ids=[mem.TrackedId("DR-2001", 1, 2)],
        open_web_site_ids=[mem.TrackedId("WS-3001", 1, 3)],
        open_survey_ids=[mem.TrackedId("SRV-4001", 1, 4)],
        open_survey_response_ids=[mem.TrackedId("SR-5001", 1, 5)],
        pending_approvals=[{"tag": "content:CNT-1001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "authoring"
    assert back.last_status == "success"
    assert [x.id for x in back.open_content_ids] == ["CNT-1001"]
    assert [x.id for x in back.open_data_resource_ids] == ["DR-2001"]
    assert [x.id for x in back.open_web_site_ids] == ["WS-3001"]
    assert [x.id for x in back.open_survey_ids] == ["SRV-4001"]
    assert [x.id for x in back.open_survey_response_ids] == ["SR-5001"]
    assert back.pending_approvals[0]["tag"] == "content:CNT-1001"
    assert back.turn_count == 2


def test_projections_are_scoped_to_the_thread():
    a = mem.MemoryDigest(thread_id="user:1:content", turn_count=1)
    b = mem.MemoryDigest(thread_id="user:2:content", turn_count=1)
    assert mem.memory_path_for(a.thread_id) != mem.memory_path_for(b.thread_id)
    # ':' and '-' are preserved by the sanitizer; slashes/question marks are not.
    assert mem.memory_path_for("user:1:content").name == "user:1:content.md"
    assert mem.memory_path_for("user/1?content").name == "user_1_content.md"


def test_digest_round_trips_through_json():
    digest = mem.MemoryDigest(
        thread_id="user:42:content",
        last_route="survey",
        open_survey_ids=[mem.TrackedId("SRV-4001", 3, 3)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:42:content"
    assert back.last_route == "survey"
    assert [x.id for x in back.open_survey_ids] == ["SRV-4001"]
    assert back.turn_count == 3
    assert back.version == 2


def test_prune_keeps_newest_ids_first_and_caps_them():
    digest = mem.MemoryDigest(
        open_content_ids=[
            mem.TrackedId("CNT-10001", 1, 1),
            mem.TrackedId("CNT-10002", 1, 2),
            mem.TrackedId("CNT-10003", 1, 3),
            mem.TrackedId("CNT-10004", 1, 4),
            mem.TrackedId("CNT-10005", 1, 5),
        ],
        pending_approvals=[{"tag": f"content:CNT-1000{i}", "turn": i} for i in range(1, 5)],
        turn_count=10,
        version=1,
    )
    pruned = mem.prune(digest, current_turn=10)
    ids = [x.id for x in pruned.open_content_ids]
    assert ids == ["CNT-10005", "CNT-10004", "CNT-10003"]
    assert len(pruned.pending_approvals) == mem.MAX_APPROVALS
    assert pruned.pending_approvals[0]["tag"] == "content:CNT-10004"


def test_digest_has_no_pii_fields():
    fields = set(mem.MemoryDigest.__dataclass_fields__)
    for forbidden in ("name", "email", "phone", "address", "salary", "ssn", "amount", "party_id"):
        assert forbidden not in fields


def test_digest_prompt_forbids_pii_and_invention():
    assert "Never invent IDs" in mem.DIGEST_PROMPT
    # content prompt is minimal but must not request PII; it constrains to IDs/route/status
    assert "JSON only" in mem.DIGEST_PROMPT


def test_id_buckets_cover_every_content_entity():
    assert set(mem.ID_FIELDS) == {
        "open_content_ids",
        "open_data_resource_ids",
        "open_web_site_ids",
        "open_survey_ids",
        "open_survey_response_ids",
    }
