"""System One routing for the OFBiz Content domain agent.

- Converts content / authoring / web / survey questions into the System One
  ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/content_domain.md``) carries table catalogue only
and states no business rules, so ``verify()`` only enforces the R-CNT structural
invariants that are derived from OFBiz entity constraints. Every
R-CNT-001..005 rule is ``TODO-REVIEW`` until a domain expert signs off (see
``skills/_shared/02-guard-rails.md``). ``R-CNT-IMM`` and ``R-CNT-000`` are
``common``.
"""

from __future__ import annotations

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
            "Which OFBiz content flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "authoring": "Create content or a data resource, associate content, or run the content approval workflow.",
            "web":       "Create a web site, page, publish point or path alias.",
            "survey":    "Define a survey, its questions or options, or record a survey response.",
            "router":    "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_content":             "Create a content record.",
            "create_data_resource":       "Create a data resource backing content.",
            "associate_content":          "Associate two content records.",
            "approve_content":            "Record a content approval.",
            "publish_content":            "Publish approved content.",
            "create_web_site":            "Create a web site.",
            "create_web_page":            "Create a web page for a web site.",
            "add_publish_point":          "Link a publish point to a web site.",
            "add_path_alias":             "Add a path alias to a web site.",
            "create_survey":              "Create a survey.",
            "add_survey_question":        "Add a question to a survey.",
            "add_survey_question_option": "Add an option to a survey question.",
            "create_survey_response":     "Record a survey response with answers.",
            "read":                       "Look up content, a web site, a survey or a response.",
            "unpublish_content":          "Unpublish / retract published content.",
            "archive_content":            "Archive content.",
            "escalate":                   "Hand off to a human or another team.",
            "explain":                    "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_content_id": {
        "type": "noul",
        "instructions": "The request contains an explicit content ID.",
    },
    "has_data_resource_id": {
        "type": "noul",
        "instructions": "The request names the data resource ID.",
    },
    "has_content_approval_id": {
        "type": "noul",
        "instructions": "The request names the content approval ID.",
    },
    "has_web_site_id": {
        "type": "noul",
        "instructions": "The request names the web site ID.",
    },
    "has_web_page_id": {
        "type": "noul",
        "instructions": "The request names the web page ID.",
    },
    "has_path_alias": {
        "type": "noul",
        "instructions": "The request names the path alias.",
    },
    "has_publish_point_id": {
        "type": "noul",
        "instructions": "The request names the publish point ID.",
    },
    "has_survey_id": {
        "type": "noul",
        "instructions": "The request names the survey ID.",
    },
    "has_survey_question_id": {
        "type": "noul",
        "instructions": "The request names the survey question ID.",
    },
    "has_survey_response_id": {
        "type": "noul",
        "instructions": "The request names the survey response ID.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP content "
            "record (i.e. not a read-only query)."
        ),
    },
    "pii_sensitive": {
        "type": "noul",
        "instructions": (
            "The request exposes or changes personal data (a survey response "
            "linked to a party), so a wrong result is a privacy incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated content policy (e.g. "
            "publish without a content_approval record, reuse a path alias that "
            "already exists on a web site, write to archived content, or create "
            "content whose from_date is after its thru_date)."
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
            "immediate action required (published content incident)",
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
        "authoring", "web", "survey", "router", "clarify", "escalate"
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

# Content statuses this agent understands (R-CNT-IMM). TODO-REVIEW: no status
# catalogue is attached to the domain document.
CONTENT_STATUSES = {
    "CONTENT_DRAFT",
    "CONTENT_PENDING",
    "CONTENT_APPROVED",
    "CONTENT_PUBLISHED",
    "CTNT_PUBLISHED",
    "CONTENT_UNPUBLISHED",
    "CONTENT_ARCHIVED",
}

# Terminal statuses are read-only (R-CNT-IMM). TODO-REVIEW. ``publishContent``
# writes CTNT_PUBLISHED while the document names CONTENT_PUBLISHED, so both are
# recognised until a domain expert confirms the catalogue.
CONTENT_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "CNT_TERMINAL_STATUSES",
        "CONTENT_ARCHIVED,CONTENT_PUBLISHED,CTNT_PUBLISHED",
    ).split(",")
    if s.strip()
}

DEFAULT_CONTENT_STATUS = os.getenv("CNT_DEFAULT_CONTENT_STATUS", "CONTENT_DRAFT")

_SKILL_FOR = {
    "authoring": "skills/05-authoring/05.1-content-create.md",
    "web":       "skills/06-web/06.1-web-site-page.md",
    "survey":    "skills/07-survey/07.1-survey-define.md",
    "router":    "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit
# content record, so they get their own skill file.
_CLOSURE_SKILL = {
    "unpublish_content": "skills/08-closure/08.1-content-unpublish.md",
    "archive_content":   "skills/08-closure/08.2-content-archive.md",
}
_CLOSURE_TOOL = {
    "unpublish_content": "unpublish_content",
    "archive_content":   "archive_content",
}

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

# An explicit content: "content 10001", "contentId=10001", "CNT-10001",
# "CTNT-10001", or a bare 5+ digit token after the word content.
_CONTENT_HINT_RE = re.compile(
    r"\b(?:content)"
    r"(?:[ _]?id)?\s*[:=#]?\s*[\"']?([A-Za-z0-9][A-Za-z0-9_.\-]{2,30})",
    re.IGNORECASE,
)
_CONTENT_TOKEN_RE = re.compile(
    r"\b(?:CNT|CONTENT|CTNT)-?\d{3,}\b|\b\d{5,}\b",
    re.IGNORECASE,
)

_CONTENT_STOPWORDS = {
    "the", "a", "an", "this", "that", "from", "for", "of", "to", "with",
    "and", "or", "records", "record", "status", "summary", "type", "types",
    "page", "pages", "site", "sites", "web", "survey", "surveys", "id",
    "approval", "approve", "published", "publish", "archive", "unpublish",
}


def extract_content_id(user_text: str) -> str | None:
    """Return the explicit content ID in ``user_text``, if any."""
    if not user_text:
        return None
    m = _CONTENT_HINT_RE.search(user_text)
    if m:
        candidate = m.group(1).rstrip(".,;:")
        if candidate.lower() not in _CONTENT_STOPWORDS:
            return candidate
    m = _CONTENT_TOKEN_RE.search(user_text)
    return m.group(0) if m else None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_content_id": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    content_id = extract_content_id(user_text)
    if not content_id:
        return {"needs_content_id": True}
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}
    args = {"content_id": content_id}
    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("authoring", "read"):                    ("has_content_id",),
    ("authoring", "associate_content"):       ("has_content_id",),
    ("authoring", "approve_content"):         ("has_content_id",),
    ("authoring", "publish_content"):         ("has_content_id",),
    ("web", "read"):                          ("has_web_site_id",),
    ("web", "create_web_page"):               ("has_web_site_id",),
    ("web", "add_publish_point"):             ("has_content_id", "has_web_site_id"),
    ("web", "add_path_alias"):                ("has_web_site_id", "has_path_alias"),
    ("survey", "read"):                       ("has_survey_id",),
    ("survey", "add_survey_question"):        ("has_survey_id",),
    ("survey", "add_survey_question_option"): ("has_survey_question_id",),
    ("survey", "create_survey_response"):     ("has_survey_id",),
    ("survey", "survey_question_option"):     ("has_survey_question_id",),
}

# Actions that must be confirmed by a human regardless of anything else
# (content_domain.md "Routing policy" + R-CNT-000).
_APPROVAL_ACTIONS = {
    "create_content",
    "create_data_resource",
    "approve_content",
    "publish_content",
    "create_web_site",
    "create_web_page",
    "create_survey",
    "unpublish_content",
    "archive_content",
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit content record
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_content_id"):
            return RouteDecision(
                route="clarify", missing_fields=["has_content_id"],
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

    # 6) Approval gate - R-CNT-000: every write needs approval_required=true.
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


# Intents that mutate a content record and must therefore respect R-CNT-IMM.
_MUTATING_INTENTS = {
    "content",
    "content_assoc",
    "data_resource",
    "web_site",
    "web_page",
    "publish_point",
    "path_alias",
    "survey",
    "survey_question",
    "survey_question_option",
    "survey_response",
}

_WRITE_INTENTS = _MUTATING_INTENTS | {"content_unpublish", "content_archive"}

_ID_REQUIRED_INTENTS = {
    "content":                  "content_id",
    "content_assoc":            "content_id",
    "content_approval":         "content_id",
    "publish_content":          "content_id",
    "content_unpublish":        "content_id",
    "content_archive":          "content_id",
    "data_resource":            "data_resource_id",
    "web_site":                 "web_site_id",
    "web_page":                 "web_page_id",
    "publish_point":            "publish_point_id",
    "path_alias":               "path_alias",
    "survey":                   "survey_id",
    "survey_question":          "survey_question_id",
    "survey_question_option":   "survey_option_seq_id",
    "survey_response":          "survey_response_id",
}

# Intents whose reply must prove the referenced row exists (R-CNT-002..005).
_APPROVAL_INTENTS = {"content_approval", "publish_content"}
_SURVEY_OPTION_INTENTS = {"survey_response"}
_RESPONSE_INTENTS = {"survey_response"}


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
    """Cheap structural verifier for a content subagent reply.

    The hard guard-rails (R-CNT-*) live in the tool layer, which owns the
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

    # R-CNT-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-CNT-000: {intent} write did not set approval_required=true"
            )

    # R-CNT-001 - from_date must precede thru_date when both are set.
    start = _to_dt(reply.get("from_date"))
    end = _to_dt(reply.get("thru_date"))
    if start is not None and end is not None and start >= end:
        violations.append(
            "R-CNT-001: from_date must be earlier than thru_date"
        )

    # R-CNT-002 - publish requires a content_approval record.
    if intent == "publish_content" and reply.get("approval_exists") is False:
        violations.append(
            "R-CNT-002: publish_content ran without a content_approval record"
        )

    # R-CNT-003 - the path alias must be unique per web site.
    if intent in ("path_alias", "web_page") and reply.get("alias_unique") is False:
        violations.append(
            "R-CNT-003: path alias is not unique for its web site"
        )

    # R-CNT-004 - survey options must come from survey_question_option.
    if intent in _SURVEY_OPTION_INTENTS and reply.get("option_exists") is False:
        violations.append(
            "R-CNT-004: survey answer option was not verified against "
            "survey_question_option"
        )

    # R-CNT-005 - every answer must reference a survey_response.
    if intent in _RESPONSE_INTENTS and reply.get("response_exists") is False:
        violations.append(
            "R-CNT-005: survey response answer did not reference a "
            "survey_response"
        )

    # R-CNT-IMM - published / archived content is read-only except closure.
    content_status = str(reply.get("status_id") or "").upper()
    if (
        reply.get("is_archived") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
    ):
        violations.append(
            "R-CNT-IMM: a write was reported against archived content"
        )
    if (
        content_status in CONTENT_TERMINAL_STATUSES
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
    ):
        violations.append(
            f"R-CNT-IMM: content is in terminal status {content_status} and "
            "should be read-only except via the Clause 8.1 / 8.2 reversal path"
        )

    # Clause 8.1 / 8.2 - closure evidence.
    if intent == "content_unpublish" and reply.get("is_unpublished") is False:
        violations.append(
            "Clause 8.1: unpublish_content did not set an unpublished marker"
        )
    if intent == "content_archive" and reply.get("is_archived") is False:
        violations.append(
            "Clause 8.2: archive_content did not set an archived marker"
        )

    return (len(violations) == 0), violations
