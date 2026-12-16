"""Tests for the security memory digest (no network)."""
from __future__ import annotations

import support

support.bootstrap_path()

import memorycompress as mem  # noqa: E402


def test_regex_ids_recognise_security_prefixes():
    found = mem._regex_ids(
        "login UL1001 and LOGIN-1002; party E10000 and PARTY-1001; "
        "group SECGRP-100 and SG-100; permission PERM_CREATE and OFBTOOLS_VIEW; "
        "snapshot AUDIT-100 and AUD-200"
    )
    assert found["open_user_login_ids"] == ["UL1001", "LOGIN-1002"]
    assert found["open_party_ids"] == ["E10000", "PARTY-1001"]
    assert found["open_security_group_ids"] == ["SECGRP-100", "SG-100"]
    assert found["open_permission_ids"] == ["PERM_CREATE", "OFBTOOLS_VIEW"]
    assert found["open_audit_ids"] == ["AUDIT-100", "AUD-200"]


def test_regex_ids_drop_shipment_prefixes():
    found = mem._regex_ids("SHP-1001 PKL-2002 PKG-3003 DLV-4004")
    assert all(not ids for ids in found.values())


def test_scrub_credentials_redacts_secrets():
    scrubbed = mem._scrub_credentials("password: hunter2 and token=abc123")
    assert "hunter2" not in scrubbed
    assert "abc123" not in scrubbed
    assert "<redacted>" in scrubbed


def test_digest_round_trips_through_markdown():
    digest = mem.MemoryDigest(
        thread_id="user:42:security",
        last_route="identity",
        last_status="success",
        last_user_intent="create user login UL1001",
        last_assistant_action="created UL1001",
        open_user_login_ids=[mem.TrackedId("UL1001", 1, 1)],
        open_party_ids=[mem.TrackedId("E10000", 1, 2)],
        open_security_group_ids=[mem.TrackedId("SGADMIN", 1, 3)],
        open_permission_ids=[mem.TrackedId("OFBTOOLS_VIEW", 1, 4)],
        open_audit_ids=[mem.TrackedId("AUDIT-100", 1, 5)],
        pending_approvals=[{"tag": "user_login:UL1001", "turn": 2}],
        turn_count=2,
        version=1,
    )
    md = mem._render_memory_md(digest, digest.thread_id)
    back = mem._digest_from_md(md.split("-->", 1)[-1].lstrip())

    assert back is not None
    assert back.last_route == "identity"
    assert back.last_status == "success"
    assert [x.id for x in back.open_user_login_ids] == ["UL1001"]
    assert [x.id for x in back.open_party_ids] == ["E10000"]
    assert [x.id for x in back.open_security_group_ids] == ["SGADMIN"]
    assert [x.id for x in back.open_permission_ids] == ["OFBTOOLS_VIEW"]
    assert [x.id for x in back.open_audit_ids] == ["AUDIT-100"]
    assert back.pending_approvals[0]["tag"] == "user_login:UL1001"
    assert back.turn_count == 2


def test_projections_are_scoped_to_the_thread():
    a = mem.MemoryDigest(thread_id="user:1:security", turn_count=1)
    b = mem.MemoryDigest(thread_id="user:2:security", turn_count=1)
    assert mem.memory_path_for(a.thread_id) != mem.memory_path_for(b.thread_id)
    assert mem.memory_path_for("user:1:security").name == "user:1:security.md"
    assert mem.memory_path_for("user/1?security").name == "user_1_security.md"


def test_digest_round_trips_through_json():
    digest = mem.MemoryDigest(
        thread_id="user:42:security",
        last_route="access",
        open_audit_ids=[mem.TrackedId("AUDIT-100", 3, 3)],
        turn_count=3,
        version=2,
    )
    back = mem.MemoryDigest.from_json(digest.to_json())
    assert back.thread_id == "user:42:security"
    assert back.last_route == "access"
    assert [x.id for x in back.open_audit_ids] == ["AUDIT-100"]
    assert back.turn_count == 3
    assert back.version == 2


def test_prune_keeps_newest_ids_first_and_caps_them():
    digest = mem.MemoryDigest(
        open_user_login_ids=[
            mem.TrackedId("UL10001", 1, 1),   # stale
            mem.TrackedId("UL10002", 1, 2),   # stale
            mem.TrackedId("UL10003", 1, 3),
            mem.TrackedId("UL10004", 1, 4),
            mem.TrackedId("UL10005", 1, 5),
        ],
        pending_approvals=[
            {"tag": f"user_login:UL1000{i}", "turn": i} for i in range(1, 5)
        ],
        turn_count=10,
        version=1,
    )
    pruned = mem.prune(digest, current_turn=10)
    ids = [x.id for x in pruned.open_user_login_ids]
    assert ids == ["UL10005", "UL10004", "UL10003"]
    assert len(pruned.pending_approvals) == mem.MAX_APPROVALS
    assert pruned.pending_approvals[0]["tag"] == "user_login:UL10004"


def test_digest_has_no_credential_or_pii_fields():
    fields = set(mem.MemoryDigest.__dataclass_fields__)
    for forbidden in (
        "name",
        "email",
        "phone",
        "address",
        "password",
        "credential",
        "session",
        "ssn",
    ):
        assert forbidden not in fields


def test_digest_prompt_forbids_credentials():
    assert "Never copy passwords, password hints, session data" in mem.DIGEST_PROMPT
    assert "Never invent IDs" in mem.DIGEST_PROMPT


def test_id_buckets_cover_every_security_entity():
    assert set(mem.ID_FIELDS) == {
        "open_user_login_ids",
        "open_party_ids",
        "open_security_group_ids",
        "open_permission_ids",
        "open_audit_ids",
    }
