"""System One routing for the OFBiz Human Resources domain agent.

- Converts employment / performance / leave questions into the System One
  ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/humanres_domain.md``) carries a table catalogue
only and states no business rules, so ``verify()`` only enforces the R-HR
structural invariants that are derived from OFBiz entity constraints. Every
R-HR-001..005 rule is ``TODO-REVIEW`` until a domain expert signs off (see
``skills/_shared/02-guard-rails.md``). ``R-HR-IMM`` and ``R-HR-000`` are
``common``.
"""

from __future__ import annotations

import calendar
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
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
            "Which OFBiz human-resources flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "employment":  "Create or manage employment, positions, pay grades and pay history.",
            "performance": "Run a performance review or manage training records.",
            "leave":       "Request/approve leave or process a termination.",
            "router":      "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_employment":              "Create an employment relationship.",
            "update_employment":              "Modify an employment relationship.",
            "create_empl_position":           "Create a position.",
            "create_empl_position_fulfillment": "Fill a position with an employee.",
            "create_pay_grade":               "Create a pay grade.",
            "create_pay_history":             "Add a pay-history record.",
            "create_salary_step":             "Add a salary step to a pay grade.",
            "create_perf_review":             "Create a performance review.",
            "create_perf_review_item":        "Add an item to a performance review.",
            "create_person_training":         "Assign or request training for a person.",
            "update_training_status":         "Approve or reject a training request.",
            "create_empl_leave":              "Create an employee leave request.",
            "update_empl_leave":              "Modify an employee leave request.",
            "approve_empl_leave":             "Approve or reject an employee leave request.",
            "create_termination_reason":      "Create a termination reason catalogue entry.",
            "terminate_employment":           "Terminate an employment relationship.",
            "read":                           "Look up employment, pay, review, training or leave.",
            "close_payroll_period":           "Close a payroll period.",
            "archive_hr_record":              "Archive HR records.",
            "escalate":                       "Hand off to a human or another team.",
            "explain":                        "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_party_id": {
        "type": "noul",
        "instructions": "The request names the employee / party (partyId or an E10000-style id).",
    },
    "has_empl_position_id": {
        "type": "noul",
        "instructions": "The request names the position ID.",
    },
    "has_pay_grade_id": {
        "type": "noul",
        "instructions": "The request names the pay grade ID.",
    },
    "has_perf_review_id": {
        "type": "noul",
        "instructions": "The request names the performance review ID.",
    },
    "has_training_request_id": {
        "type": "noul",
        "instructions": "The request names the training request ID.",
    },
    "has_leave_type_id": {
        "type": "noul",
        "instructions": "The request names the leave type ID.",
    },
    "has_period": {
        "type": "noul",
        "instructions": "The request names an explicit payroll period (month or from/to dates).",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP human-resources "
            "record (i.e. not a read-only query)."
        ),
    },
    "pii_sensitive": {
        "type": "noul",
        "instructions": (
            "The request exposes or changes personal / HR data (salary, leave, "
            "performance or termination), so a wrong result is a privacy incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated HR policy (e.g. write to "
            "a terminated employment, create payroll below zero, request more leave "
            "than the remaining balance, terminate without a type/reason, or "
            "archive employment without termination)."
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
            "immediate action required (payroll, termination or leave incident)",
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
        "employment", "performance", "leave", "router", "clarify", "escalate"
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

# Defaults. TODO-REVIEW: no catalogue values are stated by the domain document.
DEFAULT_ROLE_TYPE_FROM = os.getenv("HR_DEFAULT_ROLE_TYPE_FROM", "INTERNAL_ORGANIZATIO")
DEFAULT_ROLE_TYPE_TO = os.getenv("HR_DEFAULT_ROLE_TYPE_TO", "EMPLOYEE")
DEFAULT_PERIOD_TYPE = os.getenv("HR_DEFAULT_PERIOD_TYPE", "MONTHLY")
DEFAULT_LEAVE_STATUS = os.getenv("HR_DEFAULT_LEAVE_STATUS", "LEAVE_REQUESTED")
LEAVE_APPROVED_STATUS = os.getenv("HR_LEAVE_APPROVED_STATUS", "LEAVE_APPROVED")
LEAVE_REJECTED_STATUS = os.getenv("HR_LEAVE_REJECTED_STATUS", "LEAVE_REJECTED")
DEFAULT_TRAINING_APPROVAL_STATUS = os.getenv(
    "HR_DEFAULT_TRAINING_APPROVAL_STATUS", "TRAINING_REQUESTED"
)
ARCHIVE_SCOPE = {
    s.strip().lower()
    for s in os.getenv(
        "HR_ARCHIVE_SCOPE", "pay_history,empl_leave,person_training,employment"
    ).split(",")
    if s.strip()
}

_SKILL_FOR = {
    "employment":  "skills/05-employment/05.1-employment-create.md",
    "performance": "skills/06-performance/06.1-perf-review.md",
    "leave":       "skills/07-leave/07.1-leave-request.md",
    "router":      "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit
# period / record set, so they get their own skill file.
_CLOSURE_SKILL = {
    "close_payroll_period": "skills/08-closure/08.1-payroll-close.md",
    "archive_hr_record":    "skills/08-closure/08.2-hr-archive.md",
}
_CLOSURE_TOOL = {
    "close_payroll_period": "close_payroll_period",
    "archive_hr_record":    "archive_hr_record",
}

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

_ISO_DATE = r"(20\d{2}-\d{2}-\d{2})"
_PERIOD_RANGE_RE = re.compile(
    _ISO_DATE + r"\s*(?:to|through|until|and|-|–)\s*" + _ISO_DATE + r"\b",
    re.IGNORECASE,
)
_PERIOD_MONTH_RE = re.compile(r"\b(20\d{2})[-/](0[1-9]|1[0-2])\b")
_PARTY_TOKEN_RE = re.compile(
    r"\b(?:party(?:Id)?|employee(?:PartyId|Id)?|empl(?:oyee)?)\s*[:=#]?\s*"
    r"([A-Za-z][A-Za-z0-9_\-]{2,30})\b",
    re.IGNORECASE,
)
_PARTY_BARE_RE = re.compile(r"\b([EP]\d{5,})\b", re.IGNORECASE)

_ARCHIVE_TYPE_KEYWORDS = (
    ("pay history", "pay_history"),
    ("pay_history", "pay_history"),
    ("salary history", "pay_history"),
    ("leave", "empl_leave"),
    ("training", "person_training"),
    ("employment", "employment"),
)

_PARTY_STOPWORDS = {
    "the", "a", "an", "this", "that", "for", "of", "to", "with", "and",
    "employee", "party", "employment", "records", "record", "payroll",
    "period", "leave", "training", "performance", "review", "salary",
    "history", "pay", "archive", "close", "id",
}


def extract_period(user_text: str) -> tuple[str | None, str | None]:
    """Return (period_start, period_end) from an explicit period in the text."""
    if not user_text:
        return None, None
    m = _PERIOD_RANGE_RE.search(user_text)
    if m:
        return m.group(1), m.group(2)
    m = _PERIOD_MONTH_RE.search(user_text)
    if m:
        year, month = int(m.group(1)), int(m.group(2))
        last = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last:02d}"
    return None, None


def extract_party_id(user_text: str) -> str | None:
    """Return the explicit party / employee ID in ``user_text``, if any."""
    if not user_text:
        return None
    m = _PARTY_TOKEN_RE.search(user_text)
    if m:
        candidate = m.group(1).rstrip(".,;:")
        if candidate.lower() not in _PARTY_STOPWORDS:
            return candidate
    m = _PARTY_BARE_RE.search(user_text)
    return m.group(1) if m else None


def extract_archive_type(user_text: str) -> str | None:
    lowered = (user_text or "").lower()
    for keyword, record_type in _ARCHIVE_TYPE_KEYWORDS:
        if keyword in lowered:
            return record_type
    return None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_period": True} / {"needs_record": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}

    if action == "close_payroll_period":
        period_start, period_end = extract_period(user_text)
        if not period_start or not period_end:
            return {"needs_period": True}
        args: dict[str, Any] = {
            "period_start": period_start,
            "period_end": period_end,
        }
        party_id = extract_party_id(user_text)
        if party_id:
            args["party_id"] = party_id
    else:  # archive_hr_record
        record_type = extract_archive_type(user_text)
        party_id = extract_party_id(user_text)
        if not record_type or not party_id:
            return {"needs_record": True}
        args = {"record_type": record_type, "party_id": party_id}
        _, period_end = extract_period(user_text)
        if period_end:
            args["thru_date"] = period_end

    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("employment", "read"):                         ("has_party_id",),
    ("employment", "update_employment"):            ("has_party_id",),
    ("employment", "create_pay_history"):           ("has_party_id",),
    ("employment", "create_salary_step"):           ("has_pay_grade_id",),
    ("employment", "create_empl_position_fulfillment"):
        ("has_empl_position_id", "has_party_id"),
    ("performance", "read"):                        ("has_perf_review_id",),
    ("performance", "create_perf_review_item"):     ("has_perf_review_id",),
    ("performance", "update_training_status"):      ("has_training_request_id",),
    ("leave", "read"):                              ("has_party_id",),
    ("leave", "update_empl_leave"):                 ("has_party_id",),
    ("leave", "approve_empl_leave"):
        ("has_party_id", "has_leave_type_id"),
    ("leave", "terminate_employment"):              ("has_party_id",),
}

# Actions that must be confirmed by a human regardless of anything else
# (humanres_domain.md "Routing policy" + R-HR-000).
_APPROVAL_ACTIONS = {
    "create_employment",
    "create_pay_history",
    "create_perf_review",
    "create_person_training",
    "create_empl_leave",
    "terminate_employment",
    "close_payroll_period",
    "archive_hr_record",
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
    pii = noul(result, "pii_sensitive") > 0.5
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit period / record set
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_period"):
            return RouteDecision(
                route="clarify", missing_fields=["has_period"],
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )
        if plan.get("needs_record"):
            return RouteDecision(
                route="clarify",
                missing_fields=["has_party_id", "record_type"],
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
    level = "super" if (complexity >= COMPLEXITY_SUPER or pii) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 6) Approval gate - R-HR-000: every write needs approval_required=true.
    approval_required = is_write or (action in _APPROVAL_ACTIONS) or (
        is_write and (pii or prior_failure)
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


# Intents that mutate an HR record and must therefore respect R-HR-IMM.
_MUTATING_INTENTS = {
    "employment",
    "empl_position",
    "empl_position_fulfillment",
    "pay_history",
    "pay_grade",
    "salary_step",
    "perf_review",
    "perf_review_item",
    "perf_rating_type",
    "perf_review_item_type",
    "person_training",
    "training_status",
    "empl_leave",
    "leave_status",
    "termination",
    "termination_type",
    "termination_reason",
}

_WRITE_INTENTS = _MUTATING_INTENTS | {"payroll_close", "hr_archive"}

_ID_REQUIRED_INTENTS = {
    "employment":                    "party_id",
    "empl_position":                 "empl_position_id",
    "empl_position_fulfillment":     "empl_position_id",
    "pay_history":                   "party_id",
    "pay_grade":                     "pay_grade_id",
    "salary_step":                   "pay_grade_id",
    "perf_review":                   "perf_review_id",
    "perf_review_item":              "perf_review_id",
    "person_training":               "party_id",
    "training_status":               "training_request_id",
    "empl_leave":                    "leave_id",
    "leave_status":                  "leave_id",
    "termination":                   "party_id",
    "termination_type":              "termination_type_id",
    "termination_reason":            "termination_reason_id",
    "payroll_close":                 "period_start",
    "hr_archive":                    "party_id",
}


def _to_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a humanres subagent reply.

    The hard guard-rails (R-HR-*) live in the tool layer, which owns the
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

    # Required identifier for the reported intent.
    id_key = _ID_REQUIRED_INTENTS.get(intent or "")
    if id_key and not reply.get(id_key):
        violations.append(f"{intent}: {id_key} is required")

    # R-HR-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-HR-000: {intent} write did not set approval_required=true"
            )

    # R-HR-001 - employment.from_date must precede thru_date.
    if intent == "employment":
        start = _to_dt(reply.get("from_date"))
        end = _to_dt(reply.get("thru_date"))
        if start is not None and end is not None and start >= end:
            violations.append(
                "R-HR-001: from_date must be earlier than thru_date"
            )

    # R-HR-002 - pay amount must be positive and carry a pay_grade reference.
    if intent in ("pay_history", "salary_step"):
        amount = _to_float(reply.get("amount"))
        if amount is not None and amount <= 0:
            violations.append("R-HR-002: pay amount must be greater than zero")
        if not reply.get("pay_grade_id"):
            violations.append("R-HR-002: a pay_grade reference is required")

    # R-HR-003 - leave request cannot exceed the remaining balance.
    if intent == "empl_leave":
        requested = _to_float(reply.get("requested_hours"))
        available = _to_float(reply.get("available_hours"))
        if requested is not None and available is not None and requested > available:
            violations.append(
                "R-HR-003: requested leave hours exceed the remaining balance"
            )
        if reply.get("leave_balance_ok") is False:
            violations.append(
                "R-HR-003: leave balance was not verified against the leave type"
            )

    # R-HR-004 - perf review item must reference both catalogues.
    if intent == "perf_review_item":
        if not reply.get("perf_review_item_type_id"):
            violations.append(
                "R-HR-004: perf_review_item_type_id is required"
            )
        if not reply.get("perf_rating_type_id"):
            violations.append("R-HR-004: perf_rating_type_id is required")
        if reply.get("item_type_exists") is False:
            violations.append(
                "R-HR-004: perf review item type was not verified against "
                "perf_review_item_type"
            )
        if reply.get("rating_exists") is False:
            violations.append(
                "R-HR-004: rating was not verified against perf_rating_type"
            )

    # R-HR-005 - termination requires a type and a reason.
    if intent == "termination":
        if not reply.get("termination_type_id"):
            violations.append("R-HR-005: termination_type_id is required")
        if not reply.get("termination_reason_id"):
            violations.append("R-HR-005: termination_reason_id is required")
        if reply.get("termination_type_exists") is False:
            violations.append(
                "R-HR-005: termination type was not verified against "
                "termination_type"
            )
        if reply.get("termination_reason_exists") is False:
            violations.append(
                "R-HR-005: termination reason was not verified against "
                "termination_reason"
            )
        if reply.get("is_terminated") is False:
            violations.append("R-HR-005: termination did not set a termination marker")

    # R-HR-IMM - a terminated employment is read-only except via reversal.
    if (
        reply.get("is_terminated") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
        and intent != "termination"
        and reply.get("is_reversal") is not True
    ):
        violations.append(
            "R-HR-IMM: a write was reported against a terminated employment"
        )

    # Clause 8.1 / 8.2 - closure evidence.
    if intent == "payroll_close" and reply.get("is_closed") is False:
        violations.append("Clause 8.1: close_payroll_period did not close the period")
    if intent == "hr_archive" and reply.get("is_archived") is False:
        violations.append("Clause 8.2: archive_hr_record did not set an archive marker")

    return (len(violations) == 0), violations
