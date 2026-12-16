"""Tests for the human-resources memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_hr_prefixes():
    found = mem._regex_ids(
        "party E10000 and PARTY-1001; employment EMP-2001 and EMPLOYEE-2002; "
        "pay grade PG-3001 and GRADE-3002; review PR-4001 and REVIEW-4002; "
        "training TRN-5001 and TRAINING-5002; leave LV-6001 and LEAVE-6002"
    )
    assert found["open_party_ids"] == ["E10000", "PARTY-1001"]
    assert found["open_employment_ids"] == ["EMP-2001", "EMPLOYEE-2002"]
    assert found["open_pay_grade_ids"] == ["PG-3001", "GRADE-3002"]
    assert found["open_perf_review_ids"] == ["PR-4001", "REVIEW-4002"]
    assert found["open_training_request_ids"] == ["TRN-5001", "TRAINING-5002"]
    assert found["open_leave_ids"] == ["LV-6001", "LEAVE-6002"]


def test_regex_ids_drop_shipment_prefixes():
    found = mem._regex_ids("SHP-1001 PKL-2002 PKG-3003 DLV-4004")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:humanres",
        last_route="employment",
        last_status="success",
        last_user_intent="create employment for party E10000",
        last_assistant_action="created EMP-2001",
        open_party_ids=[mem.TrackedId("E10000", 1, 1)],
        open_employment_ids=[mem.TrackedId("EMP-2001", 1, 2)],
        open_pay_grade_ids=[mem.TrackedId("PG-3001", 1, 3)],
        open_perf_review_ids=[mem.TrackedId("PR-4001", 1, 4)],
        open_training_request_ids=[mem.TrackedId("TRN-5001", 1, 5)],
        open_leave_ids=[mem.TrackedId("LV-6001", 1, 6)],
        pending_approvals=[{"tag": "employment:EMP-2001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "employment"
    assert back.last_status == "success"
    assert [x.id for x in back.open_party_ids] == ["E10000"]
    assert [x.id for x in back.open_employment_ids] == ["EMP-2001"]
    assert [x.id for x in back.open_pay_grade_ids] == ["PG-3001"]
    assert [x.id for x in back.open_perf_review_ids] == ["PR-4001"]
    assert [x.id for x in back.open_training_request_ids] == ["TRN-5001"]
    assert [x.id for x in back.open_leave_ids] == ["LV-6001"]
    assert back.pending_approvals[0]["tag"] == "employment:EMP-2001"
    assert back.turn_count == 2


def test_projections_are_scoped_to_the_thread():
    a = mem.MemoryDigest(thread_id="user:1:humanres", turn_count=1)
    b = mem.MemoryDigest(thread_id="user:2:humanres", turn_count=1)
    assert mem.memory_path_for(a.thread_id) != mem.memory_path_for(b.thread_id)
    assert mem.memory_path_for("user:1:humanres").name == "user:1:humanres.md"
    assert mem.memory_path_for("user/1?humanres").name == "user_1_humanres.md"


def test_digest_round_trips_through_json():
    digest = mem.MemoryDigest(
        thread_id="user:42:humanres",
        last_route="leave",
        open_leave_ids=[mem.TrackedId("LV-6001", 3, 3)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:42:humanres"
    assert back.last_route == "leave"
    assert [x.id for x in back.open_leave_ids] == ["LV-6001"]
    assert back.turn_count == 3
    assert back.version == 2


def test_prune_keeps_newest_ids_first_and_caps_them():
    digest = mem.MemoryDigest(
        open_party_ids=[
            mem.TrackedId("E10001", 1, 1),   # stale
            mem.TrackedId("E10002", 1, 2),   # stale
            mem.TrackedId("E10003", 1, 3),
            mem.TrackedId("E10004", 1, 4),
            mem.TrackedId("E10005", 1, 5),
        ],
        pending_approvals=[
            {"tag": f"employment:E1000{i}", "turn": i} for i in range(1, 5)
        ],
        turn_count=10,
        version=1,
    )
    pruned = mem.prune(digest, current_turn=10)
    ids = [x.id for x in pruned.open_party_ids]
    assert ids == ["E10005", "E10004", "E10003"]
    assert len(pruned.pending_approvals) == mem.MAX_APPROVALS
    assert pruned.pending_approvals[0]["tag"] == "employment:E10004"


def test_digest_has_no_pii_fields():
    fields = set(mem.MemoryDigest.__dataclass_fields__)
    for forbidden in ("name", "email", "phone", "address", "salary", "ssn", "amount"):
        assert forbidden not in fields


def test_digest_prompt_forbids_pii():
    assert "Never copy names, salaries, contact details" in mem.DIGEST_PROMPT
    assert "Never invent IDs" in mem.DIGEST_PROMPT


def test_id_buckets_cover_every_hr_entity():
    assert set(mem.ID_FIELDS) == {
        "open_party_ids",
        "open_employment_ids",
        "open_pay_grade_ids",
        "open_perf_review_ids",
        "open_training_request_ids",
        "open_leave_ids",
    }
