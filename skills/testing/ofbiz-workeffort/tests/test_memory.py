"""Tests for the work-effort memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_work_effort_prefixes():
    found = mem._regex_ids(
        "work effort WE1001 and WT-1002; party E10000 and PARTY-1001; "
        "timesheet TS1001 and TIMESHEET-1002; time entry TE1001 and TIMEENTRY-1002; "
        "status WORK_EFFORT_COMPLETED"
    )
    assert found["open_work_effort_ids"] == ["WE1001", "WT-1002"]
    assert found["open_party_ids"] == ["E10000", "PARTY-1001"]
    assert found["open_timesheet_ids"] == ["TS1001", "TIMESHEET-1002"]
    assert found["open_time_entry_ids"] == ["TE1001", "TIMEENTRY-1002"]
    assert found["open_status_ids"] == ["WORK_EFFORT_COMPLETED"]


def test_regex_ids_drop_foreign_prefixes():
    found = mem._regex_ids("SHP-1001 ACC-2002 INV-3003 DLV-4004 SECGRP-500")
    assert all(not ids for ids in found.values())


def test_regex_ids_deduplicate():
    found = mem._regex_ids("WE1001 WE1001 WE-1001")
    assert found["open_work_effort_ids"] == ["WE1001", "WE-1001"]


def test_scrub_credentials_redacts_secrets():
    scrubbed = mem._scrub_credentials("login with password: hunter2 and token=abc123")
    assert "hunter2" not in scrubbed
    assert "abc123" not in scrubbed
    assert "<redacted>" in scrubbed


def test_digest_json_round_trip():
    digest = mem.MemoryDigest(
        thread_id="user:E10000:workeffort",
        last_route="work",
        last_status="success",
        turn_count=3,
        open_work_effort_ids=[mem.TrackedId("WE1001", 1, 3)],
    )
    raw = digest.to_json()
    assert "WE1001" in raw
    restored = mem.MemoryDigest.from_json(raw)
    assert restored.thread_id == "user:E10000:workeffort"
    assert restored.last_route == "work"
    assert restored.turn_count == 3
    assert restored.open_work_effort_ids[0].id == "WE1001"


def test_digest_from_json_tolerates_garbage():
    restored = mem.MemoryDigest.from_json("{not json")
    assert restored.turn_count == 0
    assert restored.open_work_effort_ids == []


def test_prune_drops_stale_ids_and_caps_newest_first():
    digest = mem.MemoryDigest(
        turn_count=10,
        open_work_effort_ids=[
            mem.TrackedId("WE1", 1, 1),
            mem.TrackedId("WE2", 2, 2),
            mem.TrackedId("WE3", 3, 8),
            mem.TrackedId("WE4", 4, 9),
            mem.TrackedId("WE5", 5, 10),
        ],
        pending_approvals=[{"tag": "approve_timesheet", "turn": 10}],
        open_questions=[{"q": "which work effort?", "turn": 10}],
    )
    pruned = mem.prune(digest, current_turn=10)
    assert [x.id for x in pruned.open_work_effort_ids] == ["WE5", "WE4", "WE3"]
    assert pruned.pending_approvals[0]["tag"] == "approve_timesheet"
    assert pruned.open_questions[0]["q"] == "which work effort?"


def test_prune_truncates_free_text():
    digest = mem.MemoryDigest(
        last_user_intent="x" * 200,
        last_assistant_action="y" * 200,
    )
    pruned = mem.prune(digest, current_turn=1)
    assert len(pruned.last_user_intent) == 80
    assert len(pruned.last_assistant_action) == 80


def test_memory_projection_round_trips_ids():
    digest = mem.MemoryDigest(
        thread_id="user:E10000:workeffort",
        last_route="time",
        last_status="success",
        last_user_intent="log 8 hours",
        last_assistant_action="created time entry",
        turn_count=4,
        open_work_effort_ids=[mem.TrackedId("WE1001", 2, 4)],
        open_party_ids=[mem.TrackedId("E10000", 1, 4)],
        open_timesheet_ids=[mem.TrackedId("TS1001", 3, 4)],
        open_time_entry_ids=[mem.TrackedId("TE1001", 4, 4)],
        open_status_ids=[mem.TrackedId("WORK_EFFORT_IN_PROGRESS", 1, 4)],
    )
    md = mem._render_memory_md(digest, "user:E10000:workeffort")
    assert "digest_sha=" in md
    assert "OFBiz Work Effort" in md

    body = md.split("-->", 1)[-1].lstrip()
    restored = mem._digest_from_md(body)
    assert restored is not None
    assert restored.last_route == "time"
    assert restored.open_work_effort_ids[0].id == "WE1001"
    assert restored.open_party_ids[0].id == "E10000"
    assert restored.open_timesheet_ids[0].id == "TS1001"
    assert restored.open_time_entry_ids[0].id == "TE1001"
    assert restored.open_status_ids[0].id == "WORK_EFFORT_IN_PROGRESS"
    assert restored.turn_count == 4


def test_digest_json_carries_no_pii_fields():
    digest = mem.MemoryDigest(
        thread_id="user:E10000:workeffort",
        last_route="work",
        turn_count=1,
    )
    raw = digest.to_json()
    for forbidden in (
        "workEffortName",
        "description",
        "userFullName",
        "firstName",
        "emailAddress",
        "contactNumber",
    ):
        assert forbidden not in raw

    allowed = {
        "thread_id",
        "last_route",
        "last_status",
        "last_user_intent",
        "last_assistant_action",
        "open_work_effort_ids",
        "open_party_ids",
        "open_timesheet_ids",
        "open_time_entry_ids",
        "open_status_ids",
        "pending_approvals",
        "open_questions",
        "turn_count",
        "version",
    }
    assert set(mem.MemoryDigest.__dataclass_fields__) == allowed


def test_digest_prompt_forbids_pii():
    assert "Never copy work-effort names" in mem.DIGEST_PROMPT
    assert "IDs only" in mem.DIGEST_PROMPT
