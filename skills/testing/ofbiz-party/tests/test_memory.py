"""Tests for the party memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_party_prefixes():
    found = mem._regex_ids(
        "party PARTY-1001 and PTY-1002; contact CM-2001 and CONTACT-2002; "
        "relationship REL-3001 and RELATIONSHIP-3002; vendor VENDOR-4001 "
        "and SUP-4002"
    )
    assert found["open_party_ids"] == ["PARTY-1001", "PTY-1002"]
    assert found["open_contact_mech_ids"] == ["CM-2001", "CONTACT-2002"]
    assert found["open_relationship_ids"] == ["REL-3001", "RELATIONSHIP-3002"]
    assert found["open_vendor_ids"] == ["VENDOR-4001", "SUP-4002"]


def test_regex_ids_drop_shipment_prefixes():
    found = mem._regex_ids("SHP-1001 PKL-2002 PKG-3003 DLV-4004 RCPT-5005")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:party",
        last_route="contact",
        last_status="success",
        last_user_intent="add an email to party 10001",
        last_assistant_action="attached CM-2001",
        open_party_ids=[mem.TrackedId("PARTY-1001", 1, 1)],
        open_contact_mech_ids=[mem.TrackedId("CM-2001", 1, 2)],
        open_relationship_ids=[mem.TrackedId("REL-3001", 1, 3)],
        open_vendor_ids=[mem.TrackedId("VENDOR-4001", 1, 4)],
        pending_approvals=[{"tag": "contact_mech:CM-2001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "contact"
    assert back.last_status == "success"
    assert [x.id for x in back.open_party_ids] == ["PARTY-1001"]
    assert [x.id for x in back.open_contact_mech_ids] == ["CM-2001"]
    assert [x.id for x in back.open_relationship_ids] == ["REL-3001"]
    assert [x.id for x in back.open_vendor_ids] == ["VENDOR-4001"]
    assert back.pending_approvals[0]["tag"] == "contact_mech:CM-2001"
    assert back.turn_count == 2


def test_prune_keeps_newest_ids_first():
    digest = mem.MemoryDigest(
        open_party_ids=[
            mem.TrackedId("PARTY-1002", 1, 1),
            mem.TrackedId("PARTY-1001", 1, 5),
        ],
        open_contact_mech_ids=[
            mem.TrackedId("CM-2001", 1, 3),
            mem.TrackedId("CM-2002", 1, 2),
        ],
        turn_count=8,
    )
    pruned = mem.prune(digest, current_turn=8)
    assert pruned.turn_count == 8
    assert pruned.open_party_ids[0].id == "PARTY-1001"
    assert len(pruned.open_party_ids) <= mem.MAX_IDS_PER_KIND
    assert len(pruned.open_contact_mech_ids) <= mem.MAX_IDS_PER_KIND


def test_digest_json_round_trip():
    digest = mem.MemoryDigest(
        thread_id="user:7:party",
        open_party_ids=[mem.TrackedId("PARTY-1001", 1, 1)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:7:party"
    assert [x.id for x in back.open_party_ids] == ["PARTY-1001"]
    assert back.turn_count == 3
    assert back.version == 2


def test_from_json_ignores_invalid_json():
    back = mem.MemoryDigest.from_json("not json")
    assert back.turn_count == 0
    assert back.open_party_ids == []
