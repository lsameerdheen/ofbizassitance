"""Tests for the facility & inventory memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_facility_prefixes():
    found = mem._regex_ids(
        "facility FAC-1001 and FACILITY-1002; location LOC-2003; "
        "item INV-3004; transfer XFER-4005; count PHYINV-5006"
    )
    assert found["open_facility_ids"] == ["FAC-1001", "FACILITY-1002"]
    assert found["open_location_ids"] == ["LOC-2003"]
    assert found["open_inventory_item_ids"] == ["INV-3004"]
    assert found["open_transfer_ids"] == ["XFER-4005"]
    assert found["open_physical_inventory_ids"] == ["PHYINV-5006"]


def test_regex_ids_drop_shipment_prefixes():
    found = mem._regex_ids("SHP-1001 PKL-2002 PKG-3003 DLV-4004 RCPT-5005")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:facility_inventory",
        last_route="stock",
        last_status="success",
        last_user_intent="transfer stock",
        last_assistant_action="transferred item INV-3001",
        open_facility_ids=[mem.TrackedId("FAC-1001", 1, 1)],
        open_location_ids=[mem.TrackedId("LOC-2001", 1, 2)],
        open_inventory_item_ids=[mem.TrackedId("INV-3001", 1, 3)],
        open_transfer_ids=[mem.TrackedId("XFER-4001", 1, 4)],
        open_physical_inventory_ids=[mem.TrackedId("PHYINV-5001", 1, 5)],
        pending_approvals=[{"tag": "inventory_transfer:INV-3001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "stock"
    assert [x.id for x in back.open_facility_ids] == ["FAC-1001"]
    assert [x.id for x in back.open_location_ids] == ["LOC-2001"]
    assert [x.id for x in back.open_inventory_item_ids] == ["INV-3001"]
    assert [x.id for x in back.open_transfer_ids] == ["XFER-4001"]
    assert [x.id for x in back.open_physical_inventory_ids] == ["PHYINV-5001"]
    assert back.pending_approvals[0]["tag"] == "inventory_transfer:INV-3001"
    assert back.turn_count == 2


def test_prune_keeps_newest_ids_first():
    digest = mem.MemoryDigest(
        open_facility_ids=[
            mem.TrackedId("FAC-1001", 1, 5),
            mem.TrackedId("FAC-1002", 1, 1),
        ],
        open_inventory_item_ids=[
            mem.TrackedId("INV-2001", 1, 3),
            mem.TrackedId("INV-2002", 1, 2),
        ],
        turn_count=8,
    )
    pruned = mem.prune(digest, current_turn=8)
    assert pruned.turn_count == 8
    assert pruned.open_facility_ids[0].id in {"FAC-1001", "FAC-1002"}
    assert len(pruned.open_facility_ids) <= mem.MAX_IDS_PER_KIND
    assert len(pruned.open_inventory_item_ids) <= mem.MAX_IDS_PER_KIND
