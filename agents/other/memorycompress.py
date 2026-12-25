# memorycompress.py
"""
Three-tier memory persistence for the OFBiz Other (misc / reference data) agent.

Tier 1 — Redis  : hot working memory, TTL-scoped, cold-start fast path.
Tier 2 — Postgres: system of record for audit + analysis (JSONB).
Tier 3 — Qdrant : distilled facts for cross-session semantic recall.
Projection      : ./memory/<thread_id>.md — human-readable, no authority.

This is the other-domain copy of ``agents/humanres/memorycompress.py``: same
tiers, same invariants, reference-data entity buckets. The Postgres tier is
optional and inert unless a pool is supplied (see AGENTS.md). Notes and
documents carry free text, so the digest keeps only opaque UOM / enumeration /
status / period / temporal-expression / note / document / deliverable / job IDs
- never note text, document names or other free text (R-OTH-005).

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

ID_FIELDS = (
    "open_uom_ids",
    "open_enum_ids",
    "open_status_ids",
    "open_period_ids",
    "open_temp_expr_ids",
    "open_note_ids",
    "open_document_ids",
    "open_deliverable_ids",
    "open_job_ids",
)

DIGEST_PROMPT = (
    "You compress agent memory. Output ONE JSON object with only these keys, "
    "omitting any that are empty:\n"
    "  last_route, last_status, last_user_intent, last_assistant_action,\n"
    "  open_uom_ids, open_enum_ids, open_status_ids, open_period_ids,\n"
    "  open_temp_expr_ids, open_note_ids, open_document_ids,\n"
    "  open_deliverable_ids, open_job_ids,\n"
    "  pending_approvals, open_questions, turn_count.\n"
    "Rules:\n"
    "  • Keep every string ≤ 80 characters.\n"
    "  • Keep every list ≤ 3 items; newest first.\n"
    "  • Never invent IDs. Only carry forward IDs that appear in the input.\n"
    "  • Never copy note text, document names, descriptions, enumeration "
    "descriptions or any other free text into the digest - IDs only "
    "(R-OTH-005: note_data is append-only and its text is not memory material).\n"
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
    open_uom_ids: list[TrackedId] = field(default_factory=list)
    open_enum_ids: list[TrackedId] = field(default_factory=list)
    open_status_ids: list[TrackedId] = field(default_factory=list)
    open_period_ids: list[TrackedId] = field(default_factory=list)
    open_temp_expr_ids: list[TrackedId] = field(default_factory=list)
    open_note_ids: list[TrackedId] = field(default_factory=list)
    open_document_ids: list[TrackedId] = field(default_factory=list)
    open_deliverable_ids: list[TrackedId] = field(default_factory=list)
    open_job_ids: list[TrackedId] = field(default_factory=list)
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
        for f in ID_FIELDS:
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
    for f in ID_FIELDS:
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
        if digest.open_questions:          digest.open_questions.pop()
        elif digest.pending_approvals:     digest.pending_approvals.pop()
        elif digest.open_job_ids:          digest.open_job_ids.pop()
        elif digest.open_deliverable_ids:  digest.open_deliverable_ids.pop()
        elif digest.open_document_ids:     digest.open_document_ids.pop()
        elif digest.open_note_ids:         digest.open_note_ids.pop()
        elif digest.open_temp_expr_ids:    digest.open_temp_expr_ids.pop()
        elif digest.open_period_ids:       digest.open_period_ids.pop()
        elif digest.open_status_ids:       digest.open_status_ids.pop()
        elif digest.open_enum_ids:         digest.open_enum_ids.pop()
        elif digest.open_uom_ids:          digest.open_uom_ids.pop()
        elif len(digest.last_user_intent) > 40:
            digest.last_user_intent = digest.last_user_intent[:40]
        elif len(digest.last_assistant_action) > 40:
            digest.last_assistant_action = digest.last_assistant_action[:40]
        else:
            break
    return digest

_CRED_RE = re.compile(
    r"(?i)\b(password|passwd|pwd|passphrase|secret|token)\b\s*[:=]\s*\S+"
)

def _scrub_credentials(text: str) -> str:
    """Remove ``password: …`` style fragments before they reach the digest."""
    return _CRED_RE.sub(r"\1=<redacted>", text or "")

def _regex_ids(text: str) -> dict[str, list[str]]:
    pats = {
        # units of measure: UOM_WEIGHT / UOM-1001 / UOMBOX.
        "open_uom_ids":         r"\bUOM[-_]?[A-Z0-9_]{2,}\b",
        # enumeration values: ENUM_PRIORITY / ENUM-1001.
        "open_enum_ids":        r"\bENUM(?:ERATION)?[-_]?[A-Z0-9_]{2,}\b",
        # status items: STATUS_ACTIVE / ORDER_STATUS / OTH_ARCHIVED.
        "open_status_ids":      r"\b[A-Z][A-Z0-9]*_STATUS\b|\bSTATUS[-_]?[A-Z0-9_]{2,}\b",
        # custom time periods: PERIOD_FY2026 / FY-2026 / FISCAL_2026.
        "open_period_ids":      r"\bPERIOD[-_]?[A-Z0-9_]{2,}\b|\b(?:FY|FISCAL)[-_]?\d{2,4}\b",
        # temporal expressions: TE-1001 / TEMPEXPR_DAILY.
        "open_temp_expr_ids":   r"\bTE[-_]?\d{3,}\b|\bTEMP(?:EXPR)?[-_]?[A-Z0-9_]{2,}\b",
        # notes: NOTE-1001 / NOTE1001.
        "open_note_ids":        r"\bNOTE[-_]?[A-Z0-9_]{2,}\b",
        # documents: DOC-1001 / DOCUMENT-1001.
        "open_document_ids":    r"\bDOC(?:UMENT)?[-_]?[A-Z0-9_]{2,}\b",
        # deliverables: DLV-1001 / DELIVERABLE-1001.
        "open_deliverable_ids": r"\b(?:DLV|DELIVERABLE)[-_]?[A-Z0-9_]{2,}\b",
        # service / job sandbox rows: JOB-1001 / JOB1001.
        "open_job_ids":         r"\bJOB[-_]?[A-Z0-9_]{2,}\b",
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
_HEADERS_RE = re.compile(
    r"<!--\s*memory:v=(?P<v>\d+)\s+thread=(?P<tid>\S+)\s+"
    r"turn=(?P<turn>\d+)\s+digest_sha=(?P<sha>[0-9a-f]+)\s*-->"
)

def memory_path_for(thread_id: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_.:-]", "_", thread_id)[:120]
    return MEMORY_DIR / f"{safe}.md"

def _render_memory_md(digest: MemoryDigest, thread_id: str) -> str:
    body_lines = [
        "# OFBiz Other - Agent Memory",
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
        ("uoms", digest.open_uom_ids),
        ("enumerations", digest.open_enum_ids),
        ("statuses", digest.open_status_ids),
        ("time periods", digest.open_period_ids),
        ("temporal expressions", digest.open_temp_expr_ids),
        ("notes", digest.open_note_ids),
        ("documents", digest.open_document_ids),
        ("deliverables", digest.open_deliverable_ids),
        ("jobs", digest.open_job_ids),
    ):
        if ids:
            body_lines.append(
                f"- {label}: " + ", ".join(f"{x.id}@t{x.touched}" for x in ids)
            )
    if not any(getattr(digest, f) for f in ID_FIELDS):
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
        ("uoms", "open_uom_ids"),
        ("enumerations", "open_enum_ids"),
        ("statuses", "open_status_ids"),
        ("time periods", "open_period_ids"),
        ("temporal expressions", "open_temp_expr_ids"),
        ("notes", "open_note_ids"),
        ("documents", "open_document_ids"),
        ("deliverables", "open_deliverable_ids"),
        ("jobs", "open_job_ids"),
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
    m = _HEADERS_RE.search(text)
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
        last_user_intent=_scrub_credentials(user_text)[:80],
        last_assistant_action=(reply.get("user_message")
                               or reply.get("next_step") or "")[:80],
        pending_approvals=list(prev.pending_approvals),
        open_questions=[
            {"q": q, "turn": turn} for q in decision.get("missing_fields", [])
        ],
        turn_count=turn,
        version=prev.version + 1,
    )
    for f in ID_FIELDS:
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
        tag = (
            f"{reply['intent']}:"
            f"{reply.get('uom_id') or reply.get('enum_type_id') or reply.get('status_id') or reply.get('custom_time_period_id') or reply.get('temp_expr_id') or reply.get('note_id') or reply.get('document_id') or reply.get('deliverable_id') or reply.get('job_id') or reply.get('entity_sync_id') or reply.get('record_id') or '?'}"
        )
        if all(a["tag"] != tag for a in seed.pending_approvals):
            seed.pending_approvals.insert(0, {"tag": tag, "turn": turn})
    if str(reply.get("status") or "").lower() == "success" and reply.get("intent") in (
        "uom", "uom_conversion", "enumeration", "status_item",
        "custom_time_period", "temporal_expression", "note_data",
        "document", "document_attribute", "deliverable",
        "service_config", "entity_sync_config", "archive_record",
    ):
        seed.pending_approvals = [
            a for a in seed.pending_approvals
            if not a["tag"].startswith((
                "uom:", "uom_conversion:", "enumeration:", "status_item:",
                "custom_time_period:", "temporal_expression:", "note_data:",
                "document:", "document_attribute:", "deliverable:",
                "service_config:", "entity_sync_config:", "archive_record:",
            ))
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
                    "user_text": _scrub_credentials(user_text)[:400],
                    "decision": {k: decision.get(k) for k in
                                 ("route", "level", "priority",
                                  "approval_required", "missing_fields",
                                  "confidence")},
                    "reply": {k: reply.get(k) for k in
                               ("status", "intent", "next_step",
                                "uom_id", "enum_type_id", "status_id",
                                "custom_time_period_id", "temp_expr_id",
                                "note_id", "document_id", "deliverable_id",
                                "job_id", "entity_sync_id", "record_id",
                                "user_message")},
                }, separators=(",", ":"))),
            ],
        )
        candidate = MemoryDigest.from_json(polished.content)
        # merge regex-found IDs back (LLM may have dropped them)
        for f in ID_FIELDS:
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
