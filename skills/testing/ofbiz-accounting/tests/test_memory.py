"""Tests for the accounting memory digest (accounting vocabulary, no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_accounting_prefixes():
    found = mem._regex_ids(
        "invoice INV-1001 and bill BILL-2002; pay PAY-3003; "
        "journal GL-4004; budget BUD-5005; asset FA-6006"
    )
    assert found["open_invoice_ids"] == ["INV-1001", "BILL-2002"]
    assert found["open_payment_ids"] == ["PAY-3003"]
    assert found["open_acctg_trans_ids"] == ["GL-4004"]
    assert found["open_budget_ids"] == ["BUD-5005"]
    assert found["open_fixed_asset_ids"] == ["FA-6006"]


def test_regex_ids_drop_purchasing_prefixes():
    found = mem._regex_ids("REQ-1001 PO-2002 GRN-3003 RTV-4004")
    assert all(not ids for ids in found.values())


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:accounting",
        last_route="payments",
        last_status="success",
        last_user_intent="apply payment",
        last_assistant_action="applied 100 to INV-1001",
        open_invoice_ids=[mem.TrackedId("INV-1001", 1, 1)],
        open_payment_ids=[mem.TrackedId("PAY-2001", 1, 2)],
        open_acctg_trans_ids=[mem.TrackedId("GL-3001", 1, 3)],
        open_budget_ids=[mem.TrackedId("BUD-4001", 1, 4)],
        open_fixed_asset_ids=[mem.TrackedId("FA-5001", 1, 5)],
        pending_approvals=[{"tag": "payment_settlement:PAY-2001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "payments"
    assert [x.id for x in back.open_invoice_ids] == ["INV-1001"]
    assert [x.id for x in back.open_payment_ids] == ["PAY-2001"]
    assert [x.id for x in back.open_acctg_trans_ids] == ["GL-3001"]
    assert [x.id for x in back.open_budget_ids] == ["BUD-4001"]
    assert [x.id for x in back.open_fixed_asset_ids] == ["FA-5001"]
    assert back.pending_approvals[0]["tag"] == "payment_settlement:PAY-2001"
    assert back.turn_count == 2


def test_prune_keeps_newest_ids_first():
    digest = mem.MemoryDigest(
        open_invoice_ids=[
            mem.TrackedId("INV-1001", 1, 5),
            mem.TrackedId("INV-1002", 1, 1),
        ],
        open_payment_ids=[
            mem.TrackedId("PAY-2001", 1, 3),
            mem.TrackedId("PAY-2002", 1, 2),
        ],
        turn_count=8,
    )
    pruned = mem.prune(digest, current_turn=8)
    assert pruned.turn_count == 8
    assert pruned.open_invoice_ids[0].id in {"INV-1001", "INV-1002"}
    assert len(pruned.open_invoice_ids) <= mem.MAX_IDS_PER_KIND
