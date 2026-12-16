"""System One routing for the OFBiz Marketing domain agent.

- Converts marketing / campaign / segment / opportunity questions into the
  System One ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/marketing_domain.md``) carries table catalogue
only and states no business rules, so ``verify()`` only enforces the R-MKTG
structural invariants that are derived from OFBiz entity constraints. Every
R-MKTG-001..005 rule is ``TODO-REVIEW`` until a domain expert signs off (see
``skills/_shared/02-guard-rails.md``). ``R-MKTG-IMM`` and ``R-MKTG-000`` are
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
            "Which OFBiz marketing flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "campaigns":     "Create or manage a marketing campaign and its roles, prices or promotions.",
            "segments":      "Create or manage contact lists, segment groups and subscriptions.",
            "opportunities": "Track a sales opportunity or manage tracking codes and visits.",
            "router":        "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_campaign":                   "Create a marketing campaign.",
            "update_campaign":                   "Modify a marketing campaign.",
            "add_campaign_role":                 "Attach a party role to a campaign.",
            "add_campaign_price":                "Attach a price rule to a campaign.",
            "add_campaign_promo":                "Attach a promotion to a campaign.",
            "create_contact_list":               "Create a contact list.",
            "add_contact_list_party":            "Add a party to a contact list.",
            "sign_up_contact_list":              "Opt a party or email into a contact list.",
            "create_segment_group":              "Create a segment group.",
            "add_segment_group_classification":  "Attach a classification to a segment group.",
            "create_subscription":               "Create a subscription.",
            "create_subscription_activity":      "Record a subscription activity.",
            "record_subscription_comm_event":    "Record subscription consent evidence.",
            "create_sales_opportunity":          "Create a sales opportunity.",
            "update_sales_opportunity_stage":    "Move a sales opportunity to a new stage.",
            "create_sales_opportunity_stage":    "Create a sales opportunity stage.",
            "create_tracking_code":              "Create a tracking code.",
            "create_tracking_code_order":        "Attribute an order to a tracking code.",
            "record_tracking_code_visit":        "Record a tracking-code visit.",
            "read":                              "Look up a campaign, list, segment, subscription or opportunity.",
            "close_campaign":                    "Close / complete a marketing campaign.",
            "archive_campaign":                  "Archive a marketing campaign.",
            "escalate":                          "Hand off to a human or another team.",
            "explain":                           "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_campaign_id": {
        "type": "noul",
        "instructions": "The request contains an explicit marketing campaign ID.",
    },
    "has_party_id": {
        "type": "noul",
        "instructions": "The request names the party (person, account or lead).",
    },
    "has_contact_list_id": {
        "type": "noul",
        "instructions": "The request names the contact list ID.",
    },
    "has_segment_group_id": {
        "type": "noul",
        "instructions": "The request names the segment group ID.",
    },
    "has_subscription_id": {
        "type": "noul",
        "instructions": "The request names the subscription ID.",
    },
    "has_sales_opportunity_id": {
        "type": "noul",
        "instructions": "The request names the sales opportunity ID.",
    },
    "has_opportunity_stage_id": {
        "type": "noul",
        "instructions": "The request names the sales opportunity stage ID.",
    },
    "has_tracking_code_id": {
        "type": "noul",
        "instructions": "The request names the tracking code ID.",
    },
    "has_order_id": {
        "type": "noul",
        "instructions": "The request names the order ID attributed to a tracking code.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP marketing "
            "record (i.e. not a read-only query)."
        ),
    },
    "pii_sensitive": {
        "type": "noul",
        "instructions": (
            "The request exposes or changes personal data (a contact-list member, "
            "an opt-in subscription or a party-linked opportunity), so a wrong "
            "result is a privacy incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated marketing policy (e.g. "
            "write to a completed / cancelled campaign, add a party to a contact "
            "list without recorded consent, use an unknown opportunity stage, or "
            "create a tracking code whose from_date is after its thru_date)."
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
            "immediate action required (campaign or consent incident)",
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
        "campaigns", "segments", "opportunities", "router", "clarify", "escalate"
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

# Campaign statuses this agent understands (R-MKTG-IMM). TODO-REVIEW: no status
# catalogue is attached to the domain document.
CAMPAIGN_STATUSES = {
    "MKTG_PLANNED",
    "MKTG_ACTIVE",
    "MKTG_COMPLETED",
    "MKTG_CANCELLED",
}

# Terminal statuses are read-only (R-MKTG-IMM). TODO-REVIEW.
CAMPAIGN_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "MKTG_TERMINAL_STATUSES",
        "MKTG_COMPLETED,MKTG_CANCELLED",
    ).split(",")
    if s.strip()
}

DEFAULT_CAMPAIGN_STATUS = os.getenv("MKTG_DEFAULT_CAMPAIGN_STATUS", "MKTG_PLANNED")

_SKILL_FOR = {
    "campaigns":     "skills/05-campaigns/05.1-campaign-create.md",
    "segments":      "skills/06-segments/06.1-contact-list-segment.md",
    "opportunities": "skills/07-opportunities/07.1-sales-opportunity.md",
    "router":        "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit
# campaign, so they get their own skill file.
_CLOSURE_SKILL = {
    "close_campaign":   "skills/08-closure/08.1-campaign-close.md",
    "archive_campaign": "skills/08-closure/08.2-campaign-archive.md",
}
_CLOSURE_TOOL = {
    "close_campaign":   "close_campaign",
    "archive_campaign": "archive_campaign",
}

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

# An explicit campaign: "campaign 10001", "campaignId=10001", "CAMP-10001",
# "MKTG-10001", or a bare 5+ digit token after the word campaign.
_CAMPAIGN_HINT_RE = re.compile(
    r"\b(?:campaign)"
    r"(?:[ _]?id)?\s*[:=#]?\s*[\"']?([A-Za-z0-9][A-Za-z0-9_.\-]{2,30})",
    re.IGNORECASE,
)
_CAMPAIGN_TOKEN_RE = re.compile(
    r"\b(?:CAMP|CAMPAIGN|MKTG)-?\d{3,}\b|\b\d{5,}\b",
    re.IGNORECASE,
)

_CAMPAIGN_STOPWORDS = {
    "the", "a", "an", "this", "that", "from", "for", "of", "to", "with",
    "and", "or", "records", "record", "status", "summary", "budget", "budgeted",
    "cost", "costs", "revenue", "roles", "role", "prices", "price", "promo",
    "promotion", "promotions", "close", "archive", "id",
}


def extract_campaign_id(user_text: str) -> str | None:
    """Return the explicit campaign ID in ``user_text``, if any."""
    if not user_text:
        return None
    m = _CAMPAIGN_HINT_RE.search(user_text)
    if m:
        candidate = m.group(1).rstrip(".,;:")
        if candidate.lower() not in _CAMPAIGN_STOPWORDS:
            return candidate
    m = _CAMPAIGN_TOKEN_RE.search(user_text)
    return m.group(0) if m else None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_campaign_id": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    campaign_id = extract_campaign_id(user_text)
    if not campaign_id:
        return {"needs_campaign_id": True}
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}
    args = {"campaign_id": campaign_id}
    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("campaigns", "read"):                      ("has_campaign_id",),
    ("campaigns", "update"):                    ("has_campaign_id",),
    ("campaigns", "update_campaign"):           ("has_campaign_id",),
    ("campaigns", "add_campaign_role"):         ("has_campaign_id", "has_party_id"),
    ("campaigns", "add_campaign_price"):        ("has_campaign_id",),
    ("campaigns", "add_campaign_promo"):        ("has_campaign_id",),
    ("segments", "add_contact_list_party"):     ("has_contact_list_id", "has_party_id"),
    ("segments", "sign_up_contact_list"):       ("has_contact_list_id",),
    ("segments", "create_subscription"):        ("has_party_id",),
    ("segments", "create_subscription_activity"): ("has_subscription_id",),
    ("segments", "record_subscription_comm_event"): ("has_subscription_id",),
    ("opportunities", "read"):                  ("has_sales_opportunity_id",),
    ("opportunities", "update_sales_opportunity_stage"):
        ("has_sales_opportunity_id", "has_opportunity_stage_id"),
    ("opportunities", "create_tracking_code_order"):
        ("has_tracking_code_id", "has_order_id"),
    ("opportunities", "record_tracking_code_visit"):
        ("has_tracking_code_id", "has_order_id"),
}

# Actions that must be confirmed by a human regardless of anything else
# (marketing_domain.md "Routing policy" + R-MKTG-000).
_APPROVAL_ACTIONS = {
    "create_campaign",
    "create_contact_list",
    "create_segment_group",
    "create_sales_opportunity",
    "create_tracking_code",
    "close_campaign",
    "archive_campaign",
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit campaign
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_campaign_id"):
            return RouteDecision(
                route="clarify", missing_fields=["has_campaign_id"],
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

    # 6) Approval gate - R-MKTG-000: every write needs approval_required=true.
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


# Intents that mutate a campaign and must therefore respect R-MKTG-IMM.
_MUTATING_INTENTS = {
    "campaign",
    "campaign_role",
    "campaign_price",
    "campaign_promo",
    "contact_list",
    "contact_list_party",
    "segment_group",
    "segment_group_classification",
    "subscription",
    "subscription_activity",
    "subscription_comm_event",
    "sales_opportunity",
    "sales_opportunity_stage",
    "tracking_code",
    "tracking_code_order",
    "tracking_code_visit",
}

_WRITE_INTENTS = _MUTATING_INTENTS | {"campaign_close", "campaign_archive"}

_ID_REQUIRED_INTENTS = {
    "campaign":                    "campaign_id",
    "campaign_role":               "campaign_id",
    "campaign_price":              "campaign_id",
    "campaign_promo":              "campaign_id",
    "campaign_close":              "campaign_id",
    "campaign_archive":            "campaign_id",
    "contact_list":                "contact_list_id",
    "contact_list_party":          "contact_list_id",
    "segment_group":               "segment_group_id",
    "segment_group_classification": "segment_group_id",
    "subscription":                "subscription_id",
    "subscription_activity":       "subscription_id",
    "subscription_comm_event":     "subscription_id",
    "sales_opportunity":           "sales_opportunity_id",
    "sales_opportunity_stage":     "opportunity_stage_id",
    "tracking_code":               "tracking_code_id",
    "tracking_code_order":         "tracking_code_id",
    "tracking_code_visit":         "tracking_code_id",
}

# Intents whose reply must prove recorded consent (R-MKTG-005).
_CONSENT_INTENTS = {
    "subscription",
    "subscription_activity",
    "subscription_comm_event",
    "contact_list_party",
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
    """Cheap structural verifier for a marketing subagent reply.

    The hard guard-rails (R-MKTG-*) live in the tool layer, which owns the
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

    # R-MKTG-000 - all writes require approval_required=true.
    if status == "SUCCESS" and intent in _WRITE_INTENTS:
        if reply.get("approval_required") is not True:
            violations.append(
                f"R-MKTG-000: {intent} write did not set approval_required=true"
            )

    # R-MKTG-001 - campaign.from_date must precede thru_date.
    if intent == "campaign":
        start = _to_dt(reply.get("from_date"))
        end = _to_dt(reply.get("thru_date"))
        if start is not None and end is not None and start >= end:
            violations.append(
                "R-MKTG-001: from_date must be earlier than thru_date"
            )

    # R-MKTG-002 - contact_list_party must reference an existing party.
    if intent == "contact_list_party" and reply.get("party_exists") is False:
        violations.append(
            "R-MKTG-002: contact_list_party did not verify the party exists"
        )

    # R-MKTG-003 - sales opportunity stage must come from the stage catalogue.
    if intent in ("sales_opportunity", "sales_opportunity_stage"):
        if reply.get("stage_exists") is False:
            violations.append(
                "R-MKTG-003: sales_opportunity stage was not verified against "
                "sales_opportunity_stage"
            )

    # R-MKTG-004 - tracking code window + uniqueness.
    if intent == "tracking_code":
        start = _to_dt(reply.get("from_date"))
        end = _to_dt(reply.get("thru_date"))
        if start is not None and end is not None and start >= end:
            violations.append(
                "R-MKTG-004: tracking_code from_date must be earlier than thru_date"
            )
        if reply.get("tracking_code_unique") is False:
            violations.append(
                "R-MKTG-004: tracking_code is not unique for its campaign"
            )

    # R-MKTG-005 - privacy: consent must be recorded for these writes.
    if status == "SUCCESS" and intent in _CONSENT_INTENTS:
        if reply.get("consent_recorded") is not True:
            violations.append(
                f"R-MKTG-005: {intent} write reported success without recorded "
                "opt-in consent"
            )

    # R-MKTG-IMM - a completed / cancelled campaign is read-only except closure.
    campaign_status = str(reply.get("status_id") or "").upper()
    if (
        reply.get("is_archived") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
    ):
        violations.append(
            "R-MKTG-IMM: a write was reported against an archived campaign"
        )
    if (
        campaign_status in CAMPAIGN_TERMINAL_STATUSES
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
        and intent not in ("campaign_close", "campaign_archive")
        and reply.get("is_closed") is not True
    ):
        violations.append(
            f"R-MKTG-IMM: campaign is in terminal status {campaign_status} "
            "and should be read-only"
        )

    # Clause 8.1 / 8.2 - closure evidence.
    if intent == "campaign_close" and reply.get("is_closed") is False:
        violations.append("Clause 8.1: close_campaign did not set a closed marker")
    if intent == "campaign_archive" and reply.get("is_archived") is False:
        violations.append("Clause 8.2: archive_campaign did not set an archived marker")

    return (len(violations) == 0), violations
