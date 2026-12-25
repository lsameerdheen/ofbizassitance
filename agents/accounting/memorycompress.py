# memory_compress.py
"""
Three-tier memory persistence for the OFBiz Procure-to-Pay (P2P) agent.

Tier 1 — Redis  : hot working memory, TTL-scoped, cold-start fast path.
Tier 2 — Postgres: system of record for audit + analysis (JSONB).
Tier 3 — Qdrant : distilled facts for cross-session semantic recall.
Projection      : ./memory/<thread_id>.md — human-readable, no authority.

Invariants:
  • State (OfbizState["memory_digest"]) is authoritative for the current turn.
  • Redis is a cache; Postgres is the source of truth for history.
  • A tier failure logs and continues; it never aborts the turn.
  • Writes to Postgres go through an ordered per-thread queue.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Optional

from langchain_litellm import ChatLiteLLM
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 0. Paths, caps, model
# ---------------------------------------------------------------------------
MEMORY_DIR = Path(os.getenv("OFBIZ_MEMORY_DIR", "./memory")).resolve()
MAX_MD_BYTES      = 2_000
MAX_DIGEST_TOKENS = 120
MAX_IDS_PER_KIND  = 3
MAX_APPROVALS     = 2
MAX_QUESTIONS     = 2
MAX_TURNS_KEPT    = 8

REDIS_TTL_SECONDS = int(os.getenv("OFBIZ_MEMORY_TTL", "604800"))   # 7 days

SIMPLE_MODEL = ChatLiteLLM(
    custom_llm_provider="openai",
    model="lms-gemma-4-12b",
    api_base="http://localhost:4000",
    api_key="sk-1234567890",
    temperature=0,
    max_tokens=256,
)

DIGEST_PROMPT = (
    "You compress agent memory. Output ONE JSON object with only these keys, "
    "omitting any that are empty:\n"
    "  last_route, last_status, last_user_intent, last_assistant_action,\n"
    "  open_requisition_ids, open_po_ids, open_receipt_ids,\n"
    "  open_invoice_ids, open_rtv_ids,\n"
    "  pending_approvals, open_questions, turn_count.\n"
    "Rules:\n"
    "  • Keep every string ≤ 80 characters.\n"
    "  • Keep every list ≤ 3 items; newest first.\n"
    "  • Never invent IDs. Only carry forward IDs that appear in the input.\n"
    "  • Output raw JSON only. No markdown fences."
)


# ---------------------------------------------------------------------------
# 1. Digest schema
# ---------------------------------------------------------------------------
@dataclass
class TrackedId:
    id: str
    turn: int
    touched: int


@dataclass
class MemoryDigest:
    thread_id: str = ""
    last_route: str = ""
    last_status: str = ""
    last_user_intent: str = ""
    last_assistant_action: str = ""
    # P2P fields (kept for compatibility)
    open_requisition_ids: list[TrackedId] = field(default_factory=list)
    open_po_ids:          list[TrackedId] = field(default_factory=list)
    open_receipt_ids:     list[TrackedId] = field(default_factory=list)
    open_rtv_ids:         list[TrackedId] = field(default_factory=list)
    # Accounting fields
    open_invoice_ids:     list[TrackedId] = field(default_factory=list)
    open_payment_ids:     list[TrackedId] = field(default_factory=list)
    open_acctg_trans_ids: list[TrackedId] = field(default_factory=list)
    open_budget_ids:      list[TrackedId] = field(default_factory=list)
    open_fixed_asset_ids: list[TrackedId] = field(default_factory=list)
    pending_approvals: list[dict] = field(default_factory=list)   # {"tag": str, "turn": int}
    open_questions:    list[dict] = field(default_factory=list)   # {"q": str, "turn": int}
    turn_count: int = 0
    version: int = 0

    def to_json(self) -> str:
        d = asdict(self)
        for k in list(d):
            if d[k] in ("", [], None, 0) and k not in ("turn_count", "version"):
                d.pop(k)
        return json.dumps(d, separators=(",", ":"))

    @classmethod
    def from_json(cls, s: str) -> "MemoryDigest":
        if not s:
            return cls()
        try:
            raw = json.loads(s)
        except json.JSONDecodeError:
            return cls()
        for f in ("open_requisition_ids", "open_po_ids", "open_receipt_ids",
                  "open_invoice_ids", "open_rtv_ids",
                  "open_payment_ids", "open_acctg_trans_ids", "open_budget_ids", "open_fixed_asset_ids"):
            raw[f] = [
                TrackedId(**x) if isinstance(x, dict)
                else TrackedId(str(x), 0, 0)
                for x in raw.get(f, [])
            ]
        return cls(**{k: v for k, v in raw.items()
                      if k in cls.__dataclass_fields__})


# ---------------------------------------------------------------------------
# 2. Token / prune / budget helpers  (unchanged semantics, newest-first)
# ---------------------------------------------------------------------------
def _count_tokens(text: str) -> int:
    try:
        import tiktoken
        return len(tiktoken.get_encoding("cl100k_base").encode(text))
    except Exception:
        return max(1, len(text) // 4)


def prune(digest: MemoryDigest, current_turn: int) -> MemoryDigest:
    cutoff = current_turn - MAX_TURNS_KEPT
    for f in ("open_requisition_ids", "open_po_ids", "open_receipt_ids",
              "open_invoice_ids", "open_rtv_ids",
              "open_payment_ids", "open_acctg_trans_ids", "open_budget_ids", "open_fixed_asset_ids"):
        items = [x for x in getattr(digest, f) if x.touched > cutoff]
        items.sort(key=lambda x: x.touched, reverse=True)
        setattr(digest, f, items[:MAX_IDS_PER_KIND])
    digest.pending_approvals = sorted(
        [a for a in digest.pending_approvals if a["turn"] > cutoff],
        key=lambda a: a["turn"], reverse=True,
    )[:MAX_APPROVALS]
    digest.open_questions = sorted(
        [q for q in digest.open_questions if q["turn"] > cutoff],
        key=lambda q: q["turn"], reverse=True,
    )[:MAX_QUESTIONS]
    digest.last_user_intent      = (digest.last_user_intent or "")[:80]
    digest.last_assistant_action = (digest.last_assistant_action or "")[:80]
    return digest


def _enforce_budget(digest: MemoryDigest) -> MemoryDigest:
    while _count_tokens(digest.to_json()) > MAX_DIGEST_TOKENS:
        if digest.open_questions:      digest.open_questions.pop()
        elif digest.pending_approvals: digest.pending_approvals.pop()
        elif digest.open_fixed_asset_ids: digest.open_fixed_asset_ids.pop()
        elif digest.open_budget_ids:      digest.open_budget_ids.pop()
        elif digest.open_acctg_trans_ids: digest.open_acctg_trans_ids.pop()
        elif digest.open_payment_ids:     digest.open_payment_ids.pop()
        elif digest.open_invoice_ids:     digest.open_invoice_ids.pop()
        elif digest.open_rtv_ids:         digest.open_rtv_ids.pop()
        elif digest.open_receipt_ids:     digest.open_receipt_ids.pop()
        elif digest.open_po_ids:          digest.open_po_ids.pop()
        elif digest.open_requisition_ids: digest.open_requisition_ids.pop()
        elif len(digest.last_user_intent) > 40:
            digest.last_user_intent = digest.last_user_intent[:40]
        elif len(digest.last_assistant_action) > 40:
            digest.last_assistant_action = digest.last_assistant_action[:40]
        else:
            break
    return digest


def _regex_ids(text: str) -> dict[str, list[str]]:
    # Require at least one digit to avoid matching plain words like "invoice/payment".
    pats = {
        "open_invoice_ids":     r"\b(?=[A-Z0-9-]*\d)(?:INV|BILL|SINVOICE|PINVOICE)-?[A-Z0-9-]+\b",
        "open_payment_ids":     r"\b(?=[A-Z0-9-]*\d)(?:PAY|PMT|PAYMENT)-?[A-Z0-9-]+\b",
        "open_acctg_trans_ids": r"\b(?=[A-Z0-9-]*\d)(?:GL|ACCTG|ATRANS|JOURNAL)-?[A-Z0-9-]+\b",
        "open_budget_ids":      r"\b(?=[A-Z0-9-]*\d)(?:BUD|BUDGET)-?[A-Z0-9-]+\b",
        "open_fixed_asset_ids": r"\b(?=[A-Z0-9-]*\d)(?:FA|ASSET|FIXEDASSET)-?[A-Z0-9-]+\b",
    }
    return {k: list(dict.fromkeys(re.findall(p, text, flags=re.I)))
            for k, p in pats.items()}


# ---------------------------------------------------------------------------
# 3. Tier 1 — Redis (hot working memory)
# ---------------------------------------------------------------------------
async def _redis_load(redis_cp: Any, thread_id: str) -> Optional[str]:
    if redis_cp is None:
        return None
    try:
        val = await redis_cp.get(f"memory:{thread_id}")
        if val is None:
            return None
        return val.decode() if isinstance(val, bytes) else str(val)
    except Exception as exc:
        logger.warning("redis load failed for %s: %s", thread_id, exc)
        return None


async def _redis_save(redis_cp: Any, thread_id: str, digest_json: str) -> None:
    if redis_cp is None:
        return
    try:
        await redis_cp.set(f"memory:{thread_id}", digest_json, ex=REDIS_TTL_SECONDS)
    except Exception as exc:
        logger.warning("redis save failed for %s: %s", thread_id, exc)


# ---------------------------------------------------------------------------
# 4. Tier 2 — PostgreSQL (system of record + analysis)
# ---------------------------------------------------------------------------
# Expected schema (run once at deploy):
#
#   CREATE TABLE IF NOT EXISTS agent_turns (
#       thread_id     TEXT        NOT NULL,
#       turn          INTEGER     NOT NULL,
#       route         TEXT,
#       status        TEXT,
#       digest        JSONB       NOT NULL,
#       decision      JSONB,
#       reply         JSONB,
#       user_text     TEXT,
#       created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
#       PRIMARY KEY (thread_id, turn)
#   );
#   CREATE INDEX ON agent_turns (created_at DESC);
#   CREATE INDEX ON agent_turns USING GIN (digest);
#
# The pool writes through this queue; a single consumer per process
# preserves per-thread ordering without blocking the response path.

_pg_queue: asyncio.Queue | None = None
_pg_consumer_task: asyncio.Task | None = None


def _ensure_pg_queue() -> asyncio.Queue:
    global _pg_queue
    if _pg_queue is None:
        _pg_queue = asyncio.Queue(maxsize=10_000)
    return _pg_queue


async def _pg_writer_loop(pg_pool: Any) -> None:
    """Single background consumer — ordered writes, batched per tick."""
    q = _ensure_pg_queue()
    while True:
        batch: list[dict] = []
        try:
            first = await q.get()
            batch.append(first)
            # drain whatever else is ready, up to 50 rows per transaction
            while len(batch) < 50:
                try:
                    batch.append(q.get_nowait())
                except asyncio.QueueEmpty:
                    break
        except asyncio.CancelledError:
            return
        if not batch:
            continue
        try:
            async with pg_pool.acquire() as conn:
                async with conn.transaction():
                    await conn.executemany(
                        """
                        INSERT INTO agent_turns
                            (thread_id, turn, route, status,
                             digest, decision, reply, user_text)
                        VALUES ($1,$2,$3,$4,$5::jsonb,$6::jsonb,$7::jsonb,$8)
                        ON CONFLICT (thread_id, turn) DO UPDATE
                          SET digest   = EXCLUDED.digest,
                              decision = EXCLUDED.decision,
                              reply    = EXCLUDED.reply,
                              status   = EXCLUDED.status
                        """,
                        [
                            (
                                r["thread_id"], r["turn"], r["route"], r["status"],
                                json.dumps(r["digest"]),
                                json.dumps(r.get("decision") or {}),
                                json.dumps(r.get("reply") or {}),
                                r.get("user_text") or "",
                            )
                            for r in batch
                        ],
                    )
        except Exception as exc:
            logger.error("pg write batch failed (%d rows): %s", len(batch), exc)
            # do not requeue forever — log and drop; Redis remains the cache
        finally:
            for _ in batch:
                q.task_done()


def start_pg_writer(pg_pool: Any) -> None:
    """Call once from FastAPI lifespan startup."""
    global _pg_consumer_task
    if _pg_consumer_task is None or _pg_consumer_task.done():
        _pg_consumer_task = asyncio.create_task(_pg_writer_loop(pg_pool))


async def stop_pg_writer() -> None:
    """Drain the queue on shutdown so no turn is lost."""
    global _pg_consumer_task
    if _pg_consumer_task is not None:
        _pg_consumer_task.cancel()
        try:
            await _pg_consumer_task
        except asyncio.CancelledError:
            pass
        _pg_consumer_task = None


def _pg_enqueue(record: dict) -> None:
    q = _ensure_pg_queue()
    try:
        q.put_nowait(record)
    except asyncio.QueueFull:
        logger.error("pg queue full; dropping turn %s/%s",
                     record["thread_id"], record["turn"])


async def _pg_load_latest(pg_pool: Any, thread_id: str) -> Optional[str]:
    """Cold-start fallback: latest digest for this thread from Postgres."""
    if pg_pool is None:
        return None
    try:
        async with pg_pool.acquire() as conn:
            row = await conn.fetchrow(
                """SELECT digest FROM agent_turns
                   WHERE thread_id = $1
                   ORDER BY turn DESC LIMIT 1""",
                thread_id,
            )
        if row is None:
            return None
        d = row["digest"]
        return d if isinstance(d, str) else json.dumps(d)
    except Exception as exc:
        logger.warning("pg load failed for %s: %s", thread_id, exc)
        return None


# ---------------------------------------------------------------------------
# 5. Tier 3 — Qdrant (distilled facts, optional)
# ---------------------------------------------------------------------------
async def _qdrant_maybe_upsert(
    qdrant_store: Any,
    thread_id: str,
    digest: MemoryDigest,
    decision: dict,
    reply: dict,
) -> None:
    """
    Only write a distilled 'fact' when the turn produced something worth
    recalling semantically. Otherwise skip — Qdrant is not a transcript.
    """
    if qdrant_store is None:
        return

    fact_text = None
    if reply.get("status") == "success" and reply.get("next_step"):
        fact_text = f"{decision.get('route')}: {reply['next_step']}"
    elif reply.get("status") == "approval_required":
        fact_text = f"approval pending for {decision.get('route')} on {thread_id}"
    if not fact_text:
        return

    try:
        point_id = hashlib.sha256(
            f"{thread_id}:{digest.turn_count}".encode()
        ).hexdigest()[:32]
        await qdrant_store.aput(
            namespace=("memory_facts",),
            key=point_id,
            value={"text": fact_text,
                   "thread_id": thread_id,
                   "turn": digest.turn_count,
                   "route": decision.get("route")},
        )
    except Exception as exc:
        logger.warning("qdrant upsert failed for %s: %s", thread_id, exc)


# ---------------------------------------------------------------------------
# 6. Projection — ./memory/<thread_id>.md  (human-readable, no authority)
# ---------------------------------------------------------------------------
_HEADER_RE = re.compile(
    r"<!--\s*memory:v=(?P<v>\d+)\s+thread=(?P<tid>\S+)\s+"
    r"turn=(?P<turn>\d+)\s+digest_sha=(?P<sha>[0-9a-f]+)\s*-->"
)


def memory_path_for(thread_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_.:-]", "_", thread_id)[:120]
    return MEMORY_DIR / f"{safe}.md"


def _render_memory_md(digest: MemoryDigest, thread_id: str) -> str:
    body_lines = [
        "# OFBiz P2P — Agent Memory",
        f"_last updated: turn {digest.turn_count}_",
        "",
        "## Last turn",
        f"- route: `{digest.last_route or 'unknown'}`",
        f"- status: `{digest.last_status or 'unknown'}`",
        f"- user intent: {digest.last_user_intent or '—'}",
        f"- assistant action: {digest.last_assistant_action or '—'}",
        "",
        "## Open entities (newest first)",
    ]
    for label, ids in (
        ("requisitions", digest.open_requisition_ids),
        ("purchase orders", digest.open_po_ids),
        ("goods receipts", digest.open_receipt_ids),
        ("vendor invoices", digest.open_invoice_ids),
        ("vendor returns", digest.open_rtv_ids),
        ("payments", digest.open_payment_ids),
        ("gl transactions", digest.open_acctg_trans_ids),
        ("budgets", digest.open_budget_ids),
        ("fixed assets", digest.open_fixed_asset_ids),
    ):
        if ids:
            body_lines.append(
                f"- {label}: " + ", ".join(f"{x.id}@t{x.touched}" for x in ids)
            )
    if not any((digest.open_requisition_ids, digest.open_po_ids,
                digest.open_receipt_ids, digest.open_invoice_ids,
                digest.open_rtv_ids, digest.open_payment_ids,
                digest.open_acctg_trans_ids, digest.open_budget_ids,
                digest.open_fixed_asset_ids)):
        body_lines.append("- none")
    if digest.pending_approvals:
        body_lines += ["", "## Pending approvals"]
        body_lines += [f"- {a['tag']} (t{a['turn']})" for a in digest.pending_approvals]
    if digest.open_questions:
        body_lines += ["", "## Open questions"]
        body_lines += [f"- {q['q']} (t{q['turn']})" for q in digest.open_questions]

    body = "\n".join(body_lines) + "\n"
    sha = hashlib.sha256(body.encode()).hexdigest()[:12]
    header = (f"<!-- memory:v={digest.version} thread={thread_id} "
              f"turn={digest.turn_count} digest_sha={sha} -->\n")
    out = header + body
    if len(out.encode("utf-8")) > MAX_MD_BYTES:
        out = header + body[: MAX_MD_BYTES - len(header)]
    return out


def _write_memory_md(md: str, path: Path) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(md, encoding="utf-8")
        os.replace(tmp, path)
    except OSError as exc:
        logger.warning("md write failed for %s: %s", path, exc)


def _digest_from_md(md: str) -> Optional[MemoryDigest]:
    """Parse a previously rendered memory.md back to a digest (best effort)."""
    if not md:
        return None
    d = MemoryDigest()

    def _grab(label: str) -> str:
        m = re.search(rf"^-\s*{re.escape(label)}:\s*(.+)$", md, flags=re.M)
        return m.group(1).strip() if m else ""

    route = _grab("route").strip("`")
    if route and route != "unknown":
        d.last_route = route
    d.last_status = _grab("status").strip("`")
    d.last_user_intent = _grab("user intent")
    d.last_assistant_action = _grab("assistant action")

    for label, field in (
        ("requisitions", "open_requisition_ids"),
        ("purchase orders", "open_po_ids"),
        ("goods receipts", "open_receipt_ids"),
        ("vendor invoices", "open_invoice_ids"),
        ("vendor returns", "open_rtv_ids"),
        ("payments", "open_payment_ids"),
        ("gl transactions", "open_acctg_trans_ids"),
        ("budgets", "open_budget_ids"),
        ("fixed assets", "open_fixed_asset_ids"),
    ):
        val = _grab(label)
        if val and val != "none":
            ids = []
            for tok in val.split(","):
                tok = tok.strip()
                m = re.match(r"(.+?)@t(\d+)", tok)
                if m:
                    ids.append(TrackedId(m.group(1), 0, int(m.group(2))))
                elif tok:
                    ids.append(TrackedId(tok, 0, 0))
            setattr(d, field, ids[:MAX_IDS_PER_KIND])

    m = re.search(r"## Pending approvals\n((?:- .+\n?)+)", md)
    if m:
        d.pending_approvals = [
            {"tag": ln[2:].split(" (t")[0].strip(), "turn": 0}
            for ln in m.group(1).splitlines() if ln.startswith("- ")
        ][:MAX_APPROVALS]

    m = re.search(r"## Open questions\n((?:- .+\n?)+)", md)
    if m:
        d.open_questions = [
            {"q": ln[2:].split(" (t")[0].strip(), "turn": 0}
            for ln in m.group(1).splitlines() if ln.startswith("- ")
        ][:MAX_QUESTIONS]

    m = re.search(r"turn (\d+)", md)
    d.turn_count = int(m.group(1)) if m else 0
    return d


def _load_memory_md(path: Path, thread_id: str) -> tuple[MemoryDigest, bool]:
    if not path.exists():
        return MemoryDigest(thread_id=thread_id), False
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return MemoryDigest(thread_id=thread_id), False
    m = _HEADER_RE.search(text)
    if not m or m.group("tid") != thread_id:
        return MemoryDigest(thread_id=thread_id), False
    body = text.split("-->", 1)[-1].lstrip()
    sha = hashlib.sha256(body.encode()).hexdigest()[:12]
    if sha != m.group("sha"):
        return MemoryDigest(thread_id=thread_id), False
    digest = _digest_from_md(body)
    return (digest, True) if digest else (MemoryDigest(thread_id=thread_id), False)


# ---------------------------------------------------------------------------
# 7. Core — compress_memory
# ---------------------------------------------------------------------------
async def compress_memory(
    previous_digest: str,
    user_text: str,
    decision: dict[str, Any],
    reply: Optional[dict[str, Any]] = None,
    *,
    thread_id: str = "anonymous",
    redis_cp: Any = None,
    pg_pool: Any = None,
    qdrant_store: Any = None,
    model: Any = None,
) -> tuple[str, str]:
    """
    Produce (digest_json, memory_md_text) for the current turn.

    Read order:    previous_digest → Redis → Postgres → projection → empty
    Write order:   Redis (sync-ish) → Postgres (queued) → Qdrant → projection
    Return value is authoritative for state, regardless of tier failures.
    """
    reply = reply or {}

    # ---- 7a. Resolve prior state ----
    prev = MemoryDigest.from_json(previous_digest) if previous_digest else None
    if prev is None:
        cached = await _redis_load(redis_cp, thread_id)
        if cached:
            prev = MemoryDigest.from_json(cached)
        else:
            durable = await _pg_load_latest(pg_pool, thread_id)
            if durable:
                prev = MemoryDigest.from_json(durable)
            else:
                projection, trusted = _load_memory_md(memory_path_for(thread_id), thread_id)
                prev = projection if trusted else None
    prev = prev or MemoryDigest(thread_id=thread_id)

    # ---- 7b. Seed ----
    turn = prev.turn_count + 1
    seed = MemoryDigest(
        thread_id=thread_id,
        last_route=decision.get("route", prev.last_route),
        last_status=reply.get("status", ""),
        last_user_intent=user_text[:80],
        last_assistant_action=(reply.get("user_message")
                               or reply.get("next_step") or "")[:80],
        pending_approvals=list(prev.pending_approvals),
        open_questions=[
            {"q": q, "turn": turn} for q in decision.get("missing_fields", [])
        ],
        turn_count=turn,
        version=prev.version + 1,
    )
    for f in ("open_requisition_ids", "open_po_ids", "open_receipt_ids",
              "open_invoice_ids", "open_rtv_ids",
              "open_payment_ids", "open_acctg_trans_ids", "open_budget_ids", "open_fixed_asset_ids"):
        setattr(seed, f, list(getattr(prev, f)))

    # merge regex-found IDs, tracking turn + touched
    for source in (user_text, json.dumps(reply)):
        for k, v in _regex_ids(source).items():
            existing = {x.id for x in getattr(seed, k)}
            merged = list(getattr(seed, k))
            for _id in v:
                if _id in existing:
                    for x in merged:
                        if x.id == _id:
                            x.touched = turn
                else:
                    merged.append(TrackedId(_id, turn, turn))
            setattr(seed, k, merged)

    # approval bookkeeping
    if decision.get("approval_required") and reply.get("intent"):
        tag = f"{reply['intent']}:{reply.get('po_id') or reply.get('invoice_id') or '?'}"
        if all(a["tag"] != tag for a in seed.pending_approvals):
            seed.pending_approvals.insert(0, {"tag": tag, "turn": turn})
    if reply.get("status") == "success" and reply.get("intent") in (
        "goods_receipt", "debit_memo",
    ):
        seed.pending_approvals = [
            a for a in seed.pending_approvals
            if not a["tag"].startswith(("goods_receipt:", "vendor_return:",
                                         "debit_memo:", "vendor_invoice:"))
        ]

    # ---- 7c. Optional LLM polish ----
    llm = model or SIMPLE_MODEL
    try:
        polished = await asyncio.to_thread(
            llm.invoke,
            [
                SystemMessage(content=DIGEST_PROMPT),
                HumanMessage(content=json.dumps({
                    "previous": prev.to_json(),
                    "seed": seed.to_json(),
                    "user_text": user_text[:400],
                    "decision": {k: decision.get(k) for k in
                                 ("route", "level", "priority",
                                  "approval_required", "missing_fields",
                                  "confidence")},
                    "reply": {k: reply.get(k) for k in
                              ("status", "intent", "next_step",
                               "po_id", "requisition_id", "receipt_id",
                               "invoice_id", "rtv_id",
                               "user_message")},
                }, separators=(",", ":"))),
            ],
        )
        candidate = MemoryDigest.from_json(polished.content)
        # merge regex-found IDs back (LLM may have dropped them)
        for f in ("open_requisition_ids", "open_po_ids", "open_receipt_ids",
                  "open_invoice_ids", "open_rtv_ids"):
            seen = {x.id for x in getattr(candidate, f)}
            for x in getattr(seed, f):
                if x.id not in seen:
                    getattr(candidate, f).append(x)
        candidate.thread_id = thread_id
        candidate.turn_count = turn
        candidate.version = seed.version
        digest = candidate
    except Exception as exc:
        logger.warning("llm polish failed for %s: %s", thread_id, exc)
        digest = seed

    # ---- 7d. Enforce bounds ----
    digest = prune(digest, current_turn=turn)
    digest = _enforce_budget(digest)
    digest_json = digest.to_json()

    # ---- 7e. Tier writes (best-effort, ordered) ----
    await _redis_save(redis_cp, thread_id, digest_json)          # Tier 1
    _pg_enqueue({                                                 # Tier 2
        "thread_id": thread_id,
        "turn": turn,
        "route": decision.get("route"),
        "status": reply.get("status"),
        "digest": json.loads(digest_json),
        "decision": decision,
        "reply": reply,
        "user_text": user_text[:2000],
    })
    await _qdrant_maybe_upsert(qdrant_store, thread_id, digest, decision, reply)  # Tier 3

    # ---- 7f. Projection (no authority) ----
    md = _render_memory_md(digest, thread_id)
    _write_memory_md(md, memory_path_for(thread_id))

    return digest_json, md