"""Tests for the product memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_product_prefixes():
    found = mem._regex_ids(
        "product PROD-1001 and PRODUCT-1002; price PRICE-2001 and PRC-2002; "
        "promo PROMO-3001 and PROM-3002; supplier SUP-4001 and VENDOR-4002"
    )
    assert found["open_product_ids"] == ["PROD-1001", "PRODUCT-1002"]
    assert found["open_price_ids"] == ["PRICE-2001", "PRC-2002"]
    assert found["open_promo_ids"] == ["PROMO-3001", "PROM-3002"]
    assert found["open_supplier_ids"] == ["SUP-4001", "VENDOR-4002"]


def test_regex_ids_drop_shipment_prefixes():
    found = mem._regex_ids("SHP-1001 PKL-2002 PKG-3003 DLV-4004 RCPT-5005")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:product",
        last_route="pricing",
        last_status="success",
        last_user_intent="price product 10001 at 19.99",
        last_assistant_action="created price row",
        open_product_ids=[mem.TrackedId("PROD-1001", 1, 1)],
        open_price_ids=[mem.TrackedId("PRICE-2001", 1, 2)],
        open_promo_ids=[mem.TrackedId("PROMO-3001", 1, 3)],
        open_supplier_ids=[mem.TrackedId("SUP-4001", 1, 4)],
        pending_approvals=[{"tag": "product_price:PRICE-2001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "pricing"
    assert back.last_status == "success"
    assert [x.id for x in back.open_product_ids] == ["PROD-1001"]
    assert [x.id for x in back.open_price_ids] == ["PRICE-2001"]
    assert [x.id for x in back.open_promo_ids] == ["PROMO-3001"]
    assert [x.id for x in back.open_supplier_ids] == ["SUP-4001"]
    assert back.pending_approvals[0]["tag"] == "product_price:PRICE-2001"
    assert back.turn_count == 2


def test_prune_keeps_newest_ids_first():
    digest = mem.MemoryDigest(
        open_product_ids=[
            mem.TrackedId("PROD-1002", 1, 1),
            mem.TrackedId("PROD-1001", 1, 5),
        ],
        open_price_ids=[
            mem.TrackedId("PRICE-2001", 1, 3),
            mem.TrackedId("PRICE-2002", 1, 2),
        ],
        turn_count=8,
    )
    pruned = mem.prune(digest, current_turn=8)
    assert pruned.turn_count == 8
    assert pruned.open_product_ids[0].id == "PROD-1001"
    assert len(pruned.open_product_ids) <= mem.MAX_IDS_PER_KIND
    assert len(pruned.open_price_ids) <= mem.MAX_IDS_PER_KIND


def test_digest_json_round_trip():
    digest = mem.MemoryDigest(
        thread_id="user:7:product",
        open_product_ids=[mem.TrackedId("PROD-1001", 1, 1)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:7:product"
    assert [x.id for x in back.open_product_ids] == ["PROD-1001"]
    assert back.turn_count == 3
    assert back.version == 2


def test_from_json_ignores_invalid_json():
    back = mem.MemoryDigest.from_json("not json")
    assert back.turn_count == 0
    assert back.open_product_ids == []
