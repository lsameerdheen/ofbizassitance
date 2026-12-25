"""System One routing for the OFBiz Other (misc / reference data) domain agent.

- Converts reference / documents / lookup questions into the System One
  ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

``docdev/other_domain.md`` attaches no domain rule file (``other.md`` is a table
catalogue only). It lists the structural invariants R-OTH-001..R-OTH-005 and
marks each ``TODO-REVIEW`` until a domain expert signs off (see
``skills/_shared/02-guard-rails.md``). ``R-OTH-IMM`` and ``R-OTH-000`` are
``common``.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score

# --------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul` / `score`)
# --------------------------------------------------------------------------

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING - which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz 'other' flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "reference": "UOM, geo, enumeration, status types, custom time periods or temporal expressions.",
            "documents": "Notes, documents, deliverables, service/job config or entity-sync config.",
            "lookup":    "Read-only cross-domain performFind search.",
            "router":    "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "read":                       "Look up reference data, a note, a document or a record.",
            "create_uom":                 "Create a unit of measure.",
            "create_uom_conversion":      "Create a dated UOM conversion.",
            "create_enumeration":         "Create an enumeration value.",
            "create_status_item":         "Create a status item.",
            "create_custom_time_period":  "Create a custom time period.",
            "create_temporal_expression": "Create a temporal expression.",
            "create_note_data":           "Append a note.",
            "create_document":            "Create a document.",
            "update_document":            "Change a document or its attributes.",
            "create_document_attribute":  "Add an attribute to a document.",
            "create_deliverable":         "Create a deliverable.",
            "create_service_config":      "Create a service / job configuration.",
            "create_entity_sync_config":  "Create an entity-sync configuration.",
            "perform_find":               "Run a read-only cross-domain performFind search.",
            "archive_record":             "Archive a historical / other-domain record.",
            "escalate":                   "Hand off to a human or another team.",
            "explain":                    "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_reference_id": {
        "type": "noul",
        "instructions": "The request names the reference identifier (uomId, enumId, statusId, tempExprId or customTimePeriodId).",
    },
    "has_uom_id": {
        "type": "noul",
        "instructions": "The request names the unit-of-measure ID.",
    },
    "has_enum_type_id": {
        "type": "noul",
        "instructions": "The request names the enumeration type the new value belongs to.",
    },
    "has_status_id": {
        "type": "noul",
        "instructions": "The request names the status item ID.",
    },
    "has_period_type_id": {
        "type": "noul",
        "instructions": "The request names the custom time period type (or its name / number).",
    },
    "has_temp_expr_id": {
        "type": "noul",
        "instructions": "The request names the temporal expression ID.",
    },
    "has_document_id": {
        "type": "noul",
        "instructions": "The request names the document ID.",
    },
    "has_deliverable_id": {
        "type": "noul",
        "instructions": "The request names the deliverable ID.",
    },
    "has_job_id": {
        "type": "noul",
        "instructions": "The request names the service / job configuration ID.",
    },
    "has_entity_sync_id": {
        "type": "noul",
        "instructions": "The request names the entity-sync configuration ID.",
    },
    "has_entity_name": {
        "type": "noul",
        "instructions": "The request names the entity (table) to search or archive.",
    },
    "has_record_id": {
        "type": "noul",
        "instructions": "The request names the primary key of the record to archive.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP record "
            "(i.e. not a read-only query)."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated policy (e.g. update or "
            "delete a note, create an enumeration under a missing type, archive and "
            "delete a row, or write to a specific domain's table from this agent)."
        ),
    },
    "prior_failure": {
        "type": "noul",
        "instructions": (
            "The requester indicates they have already tried to resolve this and "
            "failed, or that this is a repeat issue."
        ),
    },
    "wants_human": {
        "type": "noul",
        "instructions": (
            "The requester explicitly asks to speak with a human, or expresses "
            "distrust of automated responses."
        ),
    },

    # ------------------------------------------------------------------
    # SCORES - gradable quantities used for thresholding, not routing
    # ------------------------------------------------------------------
    "complexity": {
        "type": "score",
        "instructions": "How much analysis, planning, or multi-step reasoning does this request need?",
        "criteria": [
            "single lookup or definition",
            "needs comparison or a few steps",
            "multi-step analysis or planning",
            "needs code, design, or deep reasoning",
        ],
    },
    "urgency": {
        "type": "score",
        "instructions": "How time-sensitive is the request?",
        "criteria": [
            "no deadline",
            "can wait until this week",
            "needs attention today",
            "immediate action required (blocked delivery or missed approval)",
        ],
    },
    "ambiguity": {
        "type": "score",
        "instructions": "How ambiguous is the request?",
        "criteria": [
            "fully specified",
            "minor detail missing but inferable",
            "key identifier or intent unclear",
            "critical identifier or intent missing",
        ],
    },
    "emotional_intensity": {
        "type": "score",
        "instructions": "How emotionally charged is the language?",
        "criteria": [
            "neutral and factual",
            "slightly concerned",
            "frustrated or anxious",
            "hostile, accusatory, or threatening escalation",
        ],
    },
}


# --------------------------------------------------------------------------
# 2. Deterministic policy: compose atomic Jev answers into a route
# --------------------------------------------------------------------------

@dataclass
class RouteDecision:
    route: Literal[
        "reference", "documents", "lookup", "router", "clarify", "escalate"
    ] = "clarify"
    level: Literal["simple", "super"] = "simple"
    priority: Literal["normal", "urgent"] = "normal"
    approval_required: bool = False
    missing_fields: list[str] = field(default_factory=list)
    skill_file: str | None = None
    confidence: float = 0.0
    domain: str | None = None
    action: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


# --- thresholds (tune with real data) --------------------------------------
AMBIGUITY_CLARIFY   = 0.65
CONFIDENCE_MIN      = 0.55
HUMAN_ESCALATE      = 0.80
POLICY_EXCEPTION    = 0.70
COMPLEXITY_SUPER    = 0.55
URGENCY_URGENT      = 0.70
EMOTION_URGENT      = 0.60

_SKILL_FOR = {
    "reference": "skills/05-reference/05.1-reference-lookup.md",
    "documents": "skills/06-documents/06.1-note-document.md",
    "lookup":    "skills/07-lookup/07.1-perform-find.md",
    "router":    "skills/SKILL.md",
}

# Clause 8.1 is orchestrator-owned and always acts on one explicit record.
_CLOSURE_SKILL = {
    "archive_record": "skills/08-closure/08.1-archive.md",
}
_CLOSURE_TOOL = {
    "archive_record": "archive_record",
}
_CLOSURE_ACTIONS = ("archive_record",)

# Explicit confirmation for a pending archive.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

_ISO_DATE = r"(20\d{2}-\d{2}-\d{2})"
_DATE_RANGE_RE = re.compile(
    _ISO_DATE + r"\s*(?:to|through|until|and|-|–)\s*" + _ISO_DATE + r"\b",
    re.IGNORECASE,
)
_MONTH_RE = re.compile(r"\b(20\d{2})[-/](0[1-9]|1[0-2])\b")
_DAYS_RE = re.compile(r"\blast\s+(\d{1,3})\s+days?\b", re.IGNORECASE)

_ENTITY_TOKEN_RE = re.compile(
    r"\b(?:entity|table|entityName)\s*[:=#]?\s*([A-Za-z][A-Za-z0-9_]{2,40})\b",
    re.IGNORECASE,
)
_ENTITY_ARCHIVE_RE = re.compile(
    r"\barchive\s+(?:the\s+)?([A-Za-z][A-Za-z0-9_]{2,40}?)\s+"
    r"(?:record|row|entry)\b",
    re.IGNORECASE,
)
_RECORD_TOKEN_RE = re.compile(
    r"\b(?:record|row)\s*(?:id|key)?\s*[:=#]?\s*([A-Za-z0-9][A-Za-z0-9_.\-]{1,40})\b",
    re.IGNORECASE,
)
_RECORD_BARE_RE = re.compile(
    r"\b(?:[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d{3,}|[A-Z]{1,4}\d{4,})\b"
)
_DOCUMENT_TOKEN_RE = re.compile(
    r"\b(?:document|doc)(?:\s*id)?\s*[:=#]?\s*([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_DOCUMENT_BARE_RE = re.compile(r"\bDOC(?:UMENT)?-?\d{3,}\b", re.IGNORECASE)
_UOM_TOKEN_RE = re.compile(
    r"\b(?:uom|unit\s*of\s*measure)(?:\s*id)?\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{1,40})\b",
    re.IGNORECASE,
)
_UOM_BARE_RE = re.compile(r"\bUOM[-_]?[A-Z0-9_]{2,}\b")
_ENUM_TYPE_RE = re.compile(
    r"\b(?:enum(?:eration)?\s*type|enumTypeId)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_STATUS_TOKEN_RE = re.compile(
    r"\bstatus(?:\s*id)?\s*[:=#]?\s*([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_PERIOD_TYPE_RE = re.compile(
    r"\b(?:period\s*type|periodTypeId)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_TEMP_EXPR_RE = re.compile(
    r"\b(?:temporal\s*expression|tempExpr(?:Id)?)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_DELIVERABLE_RE = re.compile(
    r"\bdeliverable(?:\s*id)?\s*[:=#]?\s*([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_JOB_RE = re.compile(
    r"\b(?:job|service\s*config)(?:\s*id)?\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_ENTITY_SYNC_RE = re.compile(
    r"\b(?:entity\s*sync|entitySyncId)(?:\s*id)?\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)

_ENTITY_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "record", "row", "entry", "id", "archive", "create", "update", "read",
}
_RECORD_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "record", "row", "id", "key", "archive",
}
_TOKEN_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "id", "create", "update", "read", "new", "type",
}


def extract_period(user_text: str) -> tuple[str | None, str | None]:
    """Return (from_date, thru_date) from an explicit window in the text."""
    if not user_text:
        return None, None
    m = _DATE_RANGE_RE.search(user_text)
    if m:
        return m.group(1), m.group(2)
    m = _MONTH_RE.search(user_text)
    if m:
        year, month = int(m.group(1)), int(m.group(2))
        last = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last:02d}"
    return None, None


def default_report_window(days: int = 90) -> tuple[str, str]:
    """Return a default (from_date, thru_date) window ending today."""
    today = datetime.utcnow().date()
    start = today - timedelta(days=max(1, int(days)))
    return start.isoformat(), today.isoformat()


def _first_id(text: str, token_re: re.Pattern[str], bare_re: re.Pattern[str],
              stopwords: set[str]) -> str | None:
    if not text:
        return None
    for m in token_re.finditer(text):
        candidate = m.group(1).rstrip(".,;:)")
        if candidate.lower() not in stopwords:
            return candidate
    m = bare_re.search(text)
    return m.group(0) if m else None


def extract_entity_name(user_text: str) -> str | None:
    """Return the OFBiz entity (table) named in ``user_text``, if any."""
    if not user_text:
        return None
    for m in _ENTITY_TOKEN_RE.finditer(user_text):
        candidate = m.group(1).rstrip(".,;:)")
        if candidate.lower() not in _ENTITY_STOPWORDS:
            return candidate
    for m in _ENTITY_ARCHIVE_RE.finditer(user_text):
        candidate = m.group(1).rstrip(".,;:)")
        if candidate.lower() not in _ENTITY_STOPWORDS:
            return candidate
    return None


def extract_record_id(user_text: str) -> str | None:
    """Return the primary key of the record named in ``user_text``, if any."""
    return _first_id(
        user_text, _RECORD_TOKEN_RE, _RECORD_BARE_RE, _RECORD_STOPWORDS
    )


def extract_document_id(user_text: str) -> str | None:
    """Return the explicit documentId in ``user_text``, if any."""
    return _first_id(
        user_text, _DOCUMENT_TOKEN_RE, _DOCUMENT_BARE_RE, _TOKEN_STOPWORDS
    )


def extract_uom_id(user_text: str) -> str | None:
    """Return the explicit uomId in ``user_text``, if any."""
    return _first_id(user_text, _UOM_TOKEN_RE, _UOM_BARE_RE, _TOKEN_STOPWORDS)


def extract_enum_type_id(user_text: str) -> str | None:
    """Return the explicit enumTypeId in ``user_text``, if any."""
    m = _ENUM_TYPE_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_status_id(user_text: str) -> str | None:
    """Return the explicit statusId in ``user_text``, if any."""
    m = _STATUS_TOKEN_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_period_type_id(user_text: str) -> str | None:
    """Return the explicit periodTypeId in ``user_text``, if any."""
    m = _PERIOD_TYPE_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_temporal_expression_id(user_text: str) -> str | None:
    """Return the explicit tempExprId in ``user_text``, if any."""
    m = _TEMP_EXPR_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_deliverable_id(user_text: str) -> str | None:
    """Return the explicit deliverableId in ``user_text``, if any."""
    m = _DELIVERABLE_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_job_id(user_text: str) -> str | None:
    """Return the explicit jobId in ``user_text``, if any."""
    m = _JOB_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def extract_entity_sync_id(user_text: str) -> str | None:
    """Return the explicit entitySyncId in ``user_text``, if any."""
    m = _ENTITY_SYNC_RE.search(user_text or "")
    if not m:
        return None
    candidate = m.group(1).rstrip(".,;:)")
    return None if candidate.lower() in _TOKEN_STOPWORDS else candidate


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 (archive).

    Returns one of::

        {"needs_target": True, "missing": ["entity_name", "record_id"]}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}

    entity_name = extract_entity_name(user_text)
    record_id = extract_record_id(user_text)
    missing = []
    if not entity_name:
        missing.append("entity_name")
    if not record_id:
        missing.append("record_id")
    if missing:
        return {"needs_target": True, "missing": missing}

    args: dict[str, Any] = {"entity_name": entity_name, "record_id": record_id}

    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("reference", "read"):                       ("has_reference_id",),
    ("reference", "create_uom"):                 ("has_uom_id",),
    ("reference", "create_uom_conversion"):      ("has_uom_id",),
    ("reference", "create_enumeration"):         ("has_enum_type_id",),
    ("reference", "create_status_item"):         ("has_status_id",),
    ("reference", "create_custom_time_period"):  ("has_period_type_id",),
    ("reference", "create_temporal_expression"): ("has_temp_expr_id",),
    ("documents", "read"):                       ("has_document_id",),
    ("documents", "create_document"):            ("has_document_id",),
    ("documents", "update_document"):            ("has_document_id",),
    ("documents", "create_document_attribute"):  ("has_document_id",),
    ("documents", "create_deliverable"):         ("has_deliverable_id",),
    ("documents", "create_service_config"):      ("has_job_id",),
    ("documents", "create_entity_sync_config"):  ("has_entity_sync_id",),
    ("lookup", "read"):                          ("has_entity_name",),
    ("lookup", "perform_find"):                  ("has_entity_name",),
    ("closure", "archive_record"):               ("has_entity_name", "has_record_id"),
}

# Actions that must be confirmed by a human regardless of anything else
# (other_domain.md "Routing policy" + R-OTH-000).
_APPROVAL_ACTIONS = {
    "create_note_data",
    "create_document",
    "create_custom_time_period",
    "create_temporal_expression",
    "create_uom",
    "create_enumeration",
    "archive_record",
}


def decide(user_text: str, memory_digest: str = "") -> RouteDecision:
    state = f"MEMORY:\n{memory_digest}\n\nREQUEST:\n{user_text}".strip()
    result = processRequest(state=state, questions=DOMAIN_QUESTIONS)

    domain, domain_conf = choice(result, "domain")
    action, _ = choice(result, "action_verb")

    ambiguity = score(result, "ambiguity")
    complexity = score(result, "complexity")
    urgency = score(result, "urgency")
    emotion = score(result, "emotional_intensity")

    is_write = noul(result, "is_write_operation") > 0.5
    policy_exc = noul(result, "policy_exception") > POLICY_EXCEPTION
    prior_failure = noul(result, "prior_failure") > 0.75
    wants_human = noul(result, "wants_human") > HUMAN_ESCALATE

    # 1) Hard escalations ----------------------------------------------------
    if wants_human or policy_exc:
        return RouteDecision(
            route="escalate", level="super", priority="urgent",
            confidence=max(noul(result, "wants_human"), policy_exc),
            domain=domain, action=action, raw=result,
        )

    # 2) Missing required IDs for the identified domain/action -> clarify -----
    req_ids = _REQUIRED_IDS.get((domain, action), ())
    if req_ids:
        missing_ids = [q for q in req_ids if noul(result, q) <= 0.5]
        if missing_ids:
            return RouteDecision(
                route="clarify", missing_fields=missing_ids,
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 2b) Clause 8.1 - target exactly one explicit record
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_target"):
            missing_fields = [
                "has_entity_name" if name == "entity_name" else "has_record_id"
                for name in plan["missing"]
            ]
            return RouteDecision(
                route="clarify", missing_fields=missing_fields,
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 3) Ambiguity -> clarify -------------------------------------------------
    if ambiguity >= AMBIGUITY_CLARIFY:
        missing: list[str] = []
        if domain_conf < CONFIDENCE_MIN:
            missing.append("domain")
        if not action:
            missing.append("action_verb")
        return RouteDecision(
            route="clarify", missing_fields=missing,
            confidence=1.0 - ambiguity, domain=domain, action=action, raw=result,
        )

    # 4) Low domain confidence -> don't guess; route to router skill ---------
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, raw=result,
            domain=domain, action=action,
        )

    # 5) Model tier & priority ----------------------------------------------
    level = "super" if complexity >= COMPLEXITY_SUPER else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 6) Approval gate - R-OTH-000: every write needs approval_required=true.
    approval_required = is_write or (action in _APPROVAL_ACTIONS) or (
        is_write and prior_failure
    )

    return RouteDecision(
        route=domain,
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=_CLOSURE_SKILL.get(action) or _SKILL_FOR.get(domain),
        confidence=domain_conf,
        domain=domain,
        action=action,
        raw=result,
    )


# Intents that mutate a record and must therefore respect R-OTH-IMM.
_MUTATING_INTENTS = {
    "uom",
    "uom_conversion",
    "enumeration",
    "status_item",
    "custom_time_period",
    "temporal_expression",
    "note_data",
    "document",
    "document_attribute",
    "deliverable",
    "service_config",
    "entity_sync_config",
    "archive_record",
}

_WRITE_INTENTS = set(_MUTATING_INTENTS)

_READ_INTENTS = {"reference_lookup", "perform_find", "work_effort_report"}

# Reply fields the verifier requires for each reported intent.
_REQUIRED_REPLY_FIELDS: dict[str, tuple[str, ...]] = {
    "uom":                ("uom_id",),
    "uom_conversion":     ("uom_id", "uom_id_to"),
    "enumeration":        ("enum_type_id",),
    "status_item":        ("status_id",),
    "custom_time_period": ("custom_time_period_id",),
    "temporal_expression": ("temp_expr_id",),
    "note_data":          ("note_id",),
    "document":           ("document_id",),
    "document_attribute": ("document_id",),
    "deliverable":        ("deliverable_id",),
    "service_config":     ("job_id",),
    "entity_sync_config": ("entity_sync_id",),
    "reference_lookup":   ("reference_type",),
    "perform_find":       ("entity_name",),
    "archive_record":     ("entity_name", "record_id"),
}


def _to_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _as_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for an 'other' subagent reply.

    The hard guard-rails (R-OTH-*) live in the tool layer, which owns the
    database row. This verifier checks the shape of the reply so a malformed or
    over-claiming subagent cannot pass silently.
    """
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")

    intent = reply.get("intent")
    status = str(reply.get("status", "") or "").upper()

    # Required identifiers for the reported intent.
    for key in _REQUIRED_REPLY_FIELDS.get(intent or "", ()):
        if not reply.get(key):
            violations.append(f"{intent}: {key} is required")

    # R-OTH-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-OTH-000: {intent} write did not set approval_required=true"
            )

    # The lookup route is strictly read-only.
    if intent in _READ_INTENTS and reply.get("mutated") is True:
        violations.append(
            f"{intent}: the lookup route must not mutate a record"
        )

    # R-OTH-001 - uom.uom_type_id must reference a valid uom_type.
    if reply.get("uom_type_valid") is False or reply.get("invalid_uom_type") is True:
        violations.append(
            "R-OTH-001: uom_type_id must reference an existing uom_type"
        )

    # R-OTH-002 - enumeration.enum_type_id must reference a valid enumeration_type.
    if reply.get("enum_type_valid") is False or reply.get("invalid_enum_type") is True:
        violations.append(
            "R-OTH-002: enum_type_id must reference an existing enumeration_type"
        )

    # R-OTH-003 - custom_time_period.from_date < thru_date when both are set.
    start = _to_dt(reply.get("from_date"))
    end = _to_dt(reply.get("thru_date"))
    if reply.get("valid_window") is False or (
        start is not None and end is not None and start >= end
    ):
        violations.append(
            "R-OTH-003: from_date must be earlier than thru_date"
        )

    # R-OTH-004 - a temporal expression must resolve to at least one date.
    resolved = _as_float(reply.get("dates_resolved"))
    if reply.get("resolves_to_date") is False or (
        resolved is not None and resolved <= 0
    ):
        violations.append(
            "R-OTH-004: a temporal expression must resolve to at least one date"
        )

    # R-OTH-005 - note_data is append-only.
    if reply.get("note_updated") is True or reply.get("note_deleted") is True:
        violations.append("R-OTH-005: note_data is append-only")

    # R-OTH-IMM - an archived record is read-only except via reversal.
    if (
        reply.get("is_archived") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
        and intent != "archive_record"
        and reply.get("is_reversal") is not True
    ):
        violations.append(
            "R-OTH-IMM: a write was reported against an archived record"
        )

    # Clause 8.1 - archive evidence.
    if intent == "archive_record":
        if reply.get("is_archived") is False:
            violations.append("Clause 8.1: archive_record did not archive the record")
        if reply.get("row_deleted") is True:
            violations.append(
                "Clause 8.1: archive_record must not delete the record row"
            )

    return (len(violations) == 0), violations
