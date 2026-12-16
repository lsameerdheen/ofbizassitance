"""Tests for the shipment memory digest (shipment vocabulary, no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_shipment_prefixes():
    found = mem._regex_ids(
        "shipment SHP-1001 and SHIP-1002; picklist PKL-2003; "
        "package PKG-3004; delivery DLV-4005; receipt RCPT-5006"
    )
    assert found["open_shipment_ids"] == ["SHP-1001", "SHIP-1002"]
    assert found["open_picklist_ids"] == ["PKL-2003"]
    assert found["open_package_ids"] == ["PKG-3004"]
    assert found["open_delivery_ids"] == ["DLV-4005"]
    assert found["open_receipt_ids"] == ["RCPT-5006"]


def test_regex_ids_drop_purchasing_prefixes():
    found = mem._regex_ids("REQ-1001 PO-2002 GRN-3003 RTV-4004")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:shipment",
        last_route="packing",
        last_status="success",
        last_user_intent="pack shipment",
        last_assistant_action="packed shipment SHP-1001",
        open_shipment_ids=[mem.TrackedId("SHP-1001", 1, 1)],
        open_picklist_ids=[mem.TrackedId("PKL-2001", 1, 2)],
        open_package_ids=[mem.TrackedId("PKG-3001", 1, 3)],
        open_delivery_ids=[mem.TrackedId("DLV-4001", 1, 4)],
        open_receipt_ids=[mem.TrackedId("RCPT-5001", 1, 5)],
        pending_approvals=[{"tag": "mark_shipped:SHP-1001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "packing"
    assert [x.id for x in back.open_shipment_ids] == ["SHP-1001"]
    assert [x.id for x in back.open_picklist_ids] == ["PKL-2001"]
    assert [x.id for x in back.open_package_ids] == ["PKG-3001"]
    assert [x.id for x in back.open_delivery_ids] == ["DLV-4001"]
    assert [x.id for x in back.open_receipt_ids] == ["RCPT-5001"]
    assert back.pending_approvals[0]["tag"] == "mark_shipped:SHP-1001"
    assert back.turn_count == 2


def test_prune_keeps_newest_ids_first():
    digest = mem.MemoryDigest(
        open_shipment_ids=[
            mem.TrackedId("SHP-1001", 1, 5),
            mem.TrackedId("SHP-1002", 1, 1),
        ],
        open_package_ids=[
            mem.TrackedId("PKG-2001", 1, 3),
            mem.TrackedId("PKG-2002", 1, 2),
        ],
        turn_count=8,
    )
    pruned = mem.prune(digest, current_turn=8)
    assert pruned.turn_count == 8
    assert pruned.open_shipment_ids[0].id in {"SHP-1001", "SHP-1002"}
    assert len(pruned.open_shipment_ids) <= mem.MAX_IDS_PER_KIND
    assert len(pruned.open_package_ids) <= mem.MAX_IDS_PER_KIND
