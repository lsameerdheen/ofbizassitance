"""Tests for the marketing memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_marketing_prefixes():
    found = mem._regex_ids(
        "campaign CAMP-1001 and CAMPAIGN-1002; contact list CL-2001 and CONTACTLIST-2002; "
        "segment SEG-3001 and SEGMENT-3002; opportunity OPP-4001 and OPPORTUNITY-4002; "
        "tracking TRK-5001 and TRACKING-5002"
    )
    assert found["open_campaign_ids"] == ["CAMP-1001", "CAMPAIGN-1002"]
    assert found["open_contact_list_ids"] == ["CL-2001", "CONTACTLIST-2002"]
    assert found["open_segment_group_ids"] == ["SEG-3001", "SEGMENT-3002"]
    assert found["open_opportunity_ids"] == ["OPP-4001", "OPPORTUNITY-4002"]
    assert found["open_tracking_code_ids"] == ["TRK-5001", "TRACKING-5002"]


def test_regex_ids_drop_content_prefixes():
    found = mem._regex_ids("CNT-1001 DR-2002 WS-3003 SRV-4004 SR-5005")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:marketing",
        last_route="campaigns",
        last_status="success",
        last_user_intent="create campaign CAMP-1001",
        last_assistant_action="created campaign",
        open_campaign_ids=[mem.TrackedId("CAMP-1001", 1, 1)],
        open_contact_list_ids=[mem.TrackedId("CL-2001", 1, 2)],
        open_segment_group_ids=[mem.TrackedId("SEG-3001", 1, 3)],
        open_opportunity_ids=[mem.TrackedId("OPP-4001", 1, 4)],
        open_tracking_code_ids=[mem.TrackedId("TRK-5001", 1, 5)],
        pending_approvals=[{"tag": "campaign:CAMP-1001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "campaigns"
    assert back.last_status == "success"
    assert [x.id for x in back.open_campaign_ids] == ["CAMP-1001"]
    assert [x.id for x in back.open_contact_list_ids] == ["CL-2001"]
    assert [x.id for x in back.open_segment_group_ids] == ["SEG-3001"]
    assert [x.id for x in back.open_opportunity_ids] == ["OPP-4001"]
    assert [x.id for x in back.open_tracking_code_ids] == ["TRK-5001"]
    assert back.pending_approvals[0]["tag"] == "campaign:CAMP-1001"
    assert back.turn_count == 2


def test_projections_are_scoped_to_the_thread():
    a = mem.MemoryDigest(thread_id="user:1:marketing", turn_count=1)
    b = mem.MemoryDigest(thread_id="user:2:marketing", turn_count=1)
    assert mem.memory_path_for(a.thread_id) != mem.memory_path_for(b.thread_id)
    # ':' and '-' are preserved by the sanitizer; slashes/question marks are not.
    assert mem.memory_path_for("user:1:marketing").name == "user:1:marketing.md"
    assert mem.memory_path_for("user/1?marketing").name == "user_1_marketing.md"


def test_digest_round_trips_through_json():
    digest = mem.MemoryDigest(
        thread_id="user:42:marketing",
        last_route="segments",
        open_segment_group_ids=[mem.TrackedId("SEG-3001", 3, 3)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:42:marketing"
    assert back.last_route == "segments"
    assert [x.id for x in back.open_segment_group_ids] == ["SEG-3001"]
    assert back.turn_count == 3
    assert back.version == 2


def test_prune_keeps_newest_ids_first_and_caps_them():
    digest = mem.MemoryDigest(
        open_campaign_ids=[
            mem.TrackedId("CAMP-10001", 1, 1),
            mem.TrackedId("CAMP-10002", 1, 2),
            mem.TrackedId("CAMP-10003", 1, 3),
            mem.TrackedId("CAMP-10004", 1, 4),
            mem.TrackedId("CAMP-10005", 1, 5),
        ],
        pending_approvals=[{"tag": f"campaign:CAMP-1000{i}", "turn": i} for i in range(1, 5)],
        turn_count=10,
        version=1,
    )
    pruned = mem.prune(digest, current_turn=10)
    ids = [x.id for x in pruned.open_campaign_ids]
    assert ids == ["CAMP-10005", "CAMP-10004", "CAMP-10003"]
    assert len(pruned.pending_approvals) == mem.MAX_APPROVALS
    assert pruned.pending_approvals[0]["tag"] == "campaign:CAMP-10004"


def test_digest_has_no_pii_fields():
    fields = set(mem.MemoryDigest.__dataclass_fields__)
    for forbidden in ("name", "email", "phone", "address", "salary", "ssn", "amount"):
        assert forbidden not in fields


def test_digest_prompt_forbids_pii_and_invention():
    assert "Never invent IDs" in mem.DIGEST_PROMPT
    assert "JSON only" in mem.DIGEST_PROMPT


def test_id_buckets_cover_every_marketing_entity():
    assert set(mem.ID_FIELDS) == {
        "open_campaign_ids",
        "open_contact_list_ids",
        "open_segment_group_ids",
        "open_opportunity_ids",
        "open_tracking_code_ids",
    }
