"""System One routing for the OFBiz Work Effort domain agent.

- Converts work / time / progress questions into the System One ``questions``
  payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

``docdev/workeffort_domain.md`` attaches no domain rule file; it lists the
structural invariants R-WE-001..R-WE-005 and marks each ``TODO-REVIEW`` until a
domain expert signs off (see ``skills/_shared/02-guard-rails.md``). ``R-WE-IMM``
and ``R-WE-000`` are ``common``.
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
            "Which OFBiz work-effort flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "work":     "Create / update a work effort (task / project), assign a party, link work efforts.",
            "time":     "Log a time entry, create or approve a timesheet.",
            "progress": "Move a work effort through its statuses or report on it.",
            "router":   "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_work_effort":         "Create a work effort / task / project.",
            "update_work_effort":         "Change a work effort's planning fields.",
            "assign_work_effort":         "Assign a party to a work effort.",
            "unassign_work_effort":       "Expire a party assignment on a work effort.",
            "link_work_efforts":          "Create a work_effort_assoc between two work efforts.",
            "create_time_entry":          "Log hours against a work effort.",
            "update_time_entry":          "Change an existing time entry.",
            "create_timesheet":           "Create a timesheet for a party.",
            "approve_timesheet":          "Approve a timesheet and lock its entries.",
            "update_work_effort_status":  "Add a work-effort status transition.",
            "report_work_effort":         "Report on a work effort and its time.",
            "close_work_effort":          "Close / complete a work effort.",
            "archive_work_effort":        "Archive a work effort.",
            "read":                       "Look up a work effort, assignment, status or timesheet.",
            "escalate":                   "Hand off to a human or another team.",
            "explain":                    "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_work_effort_id": {
        "type": "noul",
        "instructions": "The request names the work effort / task / project ID.",
    },
    "has_related_work_effort_id": {
        "type": "noul",
        "instructions": "The request names the second work effort for an association.",
    },
    "has_party_id": {
        "type": "noul",
        "instructions": "The request names the party / person assigned to the work effort.",
    },
    "has_timesheet_id": {
        "type": "noul",
        "instructions": "The request names the timesheet ID.",
    },
    "has_date_window": {
        "type": "noul",
        "instructions": "The request names an explicit date window (from/to dates or a month).",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP work-effort record "
            "(i.e. not a read-only query)."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated work-effort policy (e.g. "
            "delete a time entry after approval, reopen a completed work effort "
            "without a reversal, create an assoc cycle, or log more than 24 hours "
            "in a day)."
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
        "work", "time", "progress", "router", "clarify", "escalate"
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
    "work":     "skills/05-work/05.1-work-effort-create.md",
    "time":     "skills/06-time/06.1-time-entry.md",
    "progress": "skills/07-progress/07.1-work-effort-status.md",
    "router":   "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit work
# effort, so they get their own skill file.
_CLOSURE_SKILL = {
    "close_work_effort":   "skills/08-closure/08.1-work-effort-close.md",
    "archive_work_effort": "skills/08-closure/08.2-work-effort-archive.md",
}
_CLOSURE_TOOL = {
    "close_work_effort":   "close_work_effort",
    "archive_work_effort": "archive_work_effort",
}
_CLOSURE_ACTIONS = ("close_work_effort", "archive_work_effort")

# Explicit confirmation for a pending closure.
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

_WORK_EFFORT_TOKEN_RE = re.compile(
    r"\b(?:work\s*effort(?:\s*id)?|task(?:\s*id)?|project(?:\s*id)?)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_WORK_EFFORT_BARE_RE = re.compile(
    r"\b(?:WE|WT|TASK|PROJ|PROJECT)-?\d{3,}\b", re.IGNORECASE
)
_PARTY_TOKEN_RE = re.compile(
    r"\b(?:party|person|employee|assignee)\s*(?:id)?\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_PARTY_BARE_RE = re.compile(r"\b(?:E|P)\d{5,}\b|\bPARTY-?\d{3,}\b", re.IGNORECASE)
_TIMESHEET_TOKEN_RE = re.compile(
    r"\b(?:timesheet|time\s*sheet)(?:\s*id)?\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_.\-]{2,40})\b",
    re.IGNORECASE,
)
_TIMESHEET_BARE_RE = re.compile(r"\b(?:TS|TIMESHEET)-?\d{3,}\b", re.IGNORECASE)
_STATUS_BARE_RE = re.compile(r"\bWORK_EFFORT_[A-Z_]+\b")

_WORK_EFFORT_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "work", "effort", "task", "project", "id", "create", "update", "assign",
    "close", "archive", "new", "link", "report", "status",
}
_PARTY_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "party", "person", "employee", "assignee", "id", "create", "assign",
    "work", "effort", "task", "project", "new",
}
_TIMESHEET_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "timesheet", "time", "sheet", "id", "create", "approve", "new",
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


def extract_work_effort_id(user_text: str) -> str | None:
    """Return the explicit workEffortId in ``user_text``, if any."""
    return _first_id(
        user_text,
        _WORK_EFFORT_TOKEN_RE,
        _WORK_EFFORT_BARE_RE,
        _WORK_EFFORT_STOPWORDS,
    )


def extract_party_id(user_text: str) -> str | None:
    """Return the explicit partyId in ``user_text``, if any."""
    return _first_id(user_text, _PARTY_TOKEN_RE, _PARTY_BARE_RE, _PARTY_STOPWORDS)


def extract_timesheet_id(user_text: str) -> str | None:
    """Return the explicit timesheetId in ``user_text``, if any."""
    return _first_id(
        user_text, _TIMESHEET_TOKEN_RE, _TIMESHEET_BARE_RE, _TIMESHEET_STOPWORDS
    )


def extract_status_id(user_text: str) -> str | None:
    """Return the explicit WORK_EFFORT_* status in ``user_text``, if any."""
    m = _STATUS_BARE_RE.search(user_text or "")
    return m.group(0) if m else None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_work_effort": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}

    work_effort_id = extract_work_effort_id(user_text)
    if not work_effort_id:
        return {"needs_work_effort": True}
    args: dict[str, Any] = {"work_effort_id": work_effort_id}

    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("work", "read"):                       ("has_work_effort_id",),
    ("work", "update_work_effort"):         ("has_work_effort_id",),
    ("work", "assign_work_effort"):         ("has_work_effort_id", "has_party_id"),
    ("work", "unassign_work_effort"):       ("has_work_effort_id", "has_party_id"),
    ("work", "link_work_efforts"):
        ("has_work_effort_id", "has_related_work_effort_id"),
    ("time", "read"):                       ("has_timesheet_id",),
    ("time", "create_time_entry"):          ("has_work_effort_id", "has_party_id"),
    ("time", "update_time_entry"):          ("has_timesheet_id",),
    ("time", "approve_timesheet"):          ("has_timesheet_id",),
    ("progress", "read"):                   ("has_work_effort_id",),
    ("progress", "update_work_effort_status"): ("has_work_effort_id",),
    ("progress", "report_work_effort"):     ("has_work_effort_id",),
}

# Actions that must be confirmed by a human regardless of anything else
# (workeffort_domain.md "Routing policy" + R-WE-000).
_APPROVAL_ACTIONS = {
    "create_work_effort",
    "assign_work_effort",
    "create_time_entry",
    "approve_timesheet",
    "update_work_effort_status",
    "close_work_effort",
    "archive_work_effort",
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit work effort
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_work_effort"):
            return RouteDecision(
                route="clarify", missing_fields=["has_work_effort_id"],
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

    # 6) Approval gate - R-WE-000: every write needs approval_required=true.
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


# Intents that mutate a work-effort record and must therefore respect R-WE-IMM.
_MUTATING_INTENTS = {
    "work_effort",
    "work_effort_assignment",
    "work_effort_assoc",
    "work_effort_status",
    "close_work_effort",
    "archive_work_effort",
}

_WRITE_INTENTS = _MUTATING_INTENTS | {"time_entry", "timesheet"}

# Reply fields the verifier requires for each reported intent.
_REQUIRED_REPLY_FIELDS: dict[str, tuple[str, ...]] = {
    "work_effort":            ("work_effort_id",),
    "work_effort_assignment": ("work_effort_id", "party_id"),
    "work_effort_assoc":      ("work_effort_id", "related_work_effort_id"),
    "work_effort_status":     ("work_effort_id", "status_id"),
    "work_effort_report":     ("work_effort_id",),
    "time_entry":             ("time_entry_id",),
    "timesheet":              ("timesheet_id",),
    "close_work_effort":      ("work_effort_id",),
    "archive_work_effort":    ("work_effort_id",),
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
    """Cheap structural verifier for a work-effort subagent reply.

    The hard guard-rails (R-WE-*) live in the tool layer, which owns the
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

    # R-WE-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-WE-000: {intent} write did not set approval_required=true"
            )

    # R-WE-001 - from_date < thru_date when both are set.
    start = _to_dt(reply.get("from_date"))
    end = _to_dt(reply.get("thru_date"))
    if reply.get("valid_window") is False or (
        start is not None and end is not None and start >= end
    ):
        violations.append(
            "R-WE-001: from_date must be earlier than thru_date"
        )

    # R-WE-002 - time_entry.hours > 0 and <= 24 per day per party.
    hours = _as_float(reply.get("hours"))
    if hours is not None and (hours <= 0 or hours > 24):
        violations.append(
            "R-WE-002: a time entry must log more than 0 and at most 24 hours"
        )
    daily_total = _as_float(reply.get("daily_total_hours"))
    if hours is not None and daily_total is not None and daily_total > 24:
        violations.append(
            "R-WE-002: a party cannot log more than 24 hours in one day"
        )

    # R-WE-003 - approved timesheet locks its time entries.
    if reply.get("timesheet_approved") is True and reply.get("time_entries_locked") is False:
        violations.append(
            "R-WE-003: an approved timesheet must lock its time entries"
        )
    if (
        intent == "time_entry"
        and reply.get("timesheet_approved") is True
        and reply.get("locked") is not True
    ):
        violations.append(
            "R-WE-003: a time entry cannot change under an approved timesheet"
        )

    # R-WE-004 - status cannot return to a terminal status.
    if reply.get("returned_to_terminal") is True or reply.get("terminal_regressed") is True:
        violations.append(
            "R-WE-004: a work effort status cannot return to a terminal status"
        )

    # R-WE-005 - work_effort_assoc must not create a cycle.
    if intent == "work_effort_assoc" and reply.get("assoc_cycle") is True:
        violations.append("R-WE-005: a work_effort_assoc must not create a cycle")

    # R-WE-IMM - a terminal work effort is read-only except via reversal.
    if (
        reply.get("is_terminal") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
        and reply.get("is_reversal") is not True
    ):
        violations.append(
            "R-WE-IMM: a write was reported against a completed/cancelled work effort"
        )

    # Clause 8.1 / 8.2 - closure evidence.
    if intent == "close_work_effort" and reply.get("is_closed") is False:
        violations.append("Clause 8.1: close_work_effort did not close the work effort")
    if intent == "archive_work_effort":
        if reply.get("is_archived") is False:
            violations.append(
                "Clause 8.2: archive_work_effort did not produce an archive marker"
            )
        if reply.get("row_deleted") is True:
            violations.append(
                "Clause 8.2: archive_work_effort must not delete the work_effort row"
            )

    return (len(violations) == 0), violations
