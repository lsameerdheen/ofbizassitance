"""System One routing for the OFBiz Party domain agent.

- Converts party / contact / vendor questions into the System One ``questions``
  payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/party_domain.md``) carries no business rules, so
``verify()`` only enforces the R-PARTY structural invariants that are derived
from OFBiz entity constraints. Every R-PARTY rule is ``TODO-REVIEW`` until a
domain expert signs off (see ``skills/_shared/02-guard-rails.md``).
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score

# --------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul` / `score`)
# --------------------------------------------------------------------------

FILE_OPTIONS = {
    "party":   "Party: create a person/organisation, roles, classifications, identifications.",
    "contact": "Contact: contact mechanisms (email/phone/address) and party relationships.",
    "vendors": "Vendors: vendor/supplier onboarding, supplier rating and preference.",
    "router":  "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING - which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz party flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "party":   "Create or update a person / organisation / group, or manage its roles, classifications and identifications.",
            "contact": "Add or change contact mechanisms (email / phone / postal address) or create a party relationship.",
            "vendors": "Onboard a vendor / supplier, rate a supplier or set supplier preference.",
            "router":  "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_party":              "Create a person, organisation or group.",
            "create_party_role":         "Add a role (SUPPLIER, CUSTOMER, ...) to a party.",
            "create_party_classification": "Assign a party classification.",
            "create_party_identification": "Record a party identification (tax id, ...).",
            "create_contact_mech":       "Create and attach an email, phone or postal address.",
            "create_party_relationship": "Create a relationship between two parties.",
            "onboard_vendor":            "Onboard a party as a vendor / supplier.",
            "rate_supplier":             "Rate a supplier or set its preference.",
            "read":                      "Look up a party, its contacts or its supplier profile.",
            "update":                    "Modify a party record.",
            "deactivate_party":          "Close / deactivate a party.",
            "archive_party":             "Archive a party's records.",
            "escalate":                  "Hand off to a human or another team.",
            "explain":                   "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_party_id": {
        "type": "noul",
        "instructions": "The request contains an explicit party ID.",
    },
    "has_target_party_id": {
        "type": "noul",
        "instructions": "The request names the second party of a relationship.",
    },
    "has_role_type_id": {
        "type": "noul",
        "instructions": "The request names the party role type to assign.",
    },
    "has_contact_mech_type_id": {
        "type": "noul",
        "instructions": "The request names the kind of contact mechanism to create.",
    },
    "has_product_id": {
        "type": "noul",
        "instructions": "The request contains an explicit product ID.",
    },
    "has_group_name": {
        "type": "noul",
        "instructions": "A new party carries either a person name or a group name.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP party record "
            "(i.e. not a read-only query)."
        ),
    },
    "pii_sensitive": {
        "type": "noul",
        "instructions": (
            "The request exposes or changes personal data (name, address, phone, "
            "email, tax id), so a wrong result is a privacy incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated party policy (e.g. "
            "create a party without a person or group identity, relate a party "
            "to itself, edit an archived party, or onboard a vendor without the "
            "SUPPLIER role)."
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
            "immediate action required (blocked order or vendor)",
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
        "party", "contact", "vendors", "router", "clarify", "escalate"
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

# Party statuses this agent understands. TODO-REVIEW: no status catalogue is
# attached to the domain document.
PARTY_STATUSES = {
    "PARTY_ENABLED",
    "PARTY_DISABLED",
    "PARTY_ARCHIVED",
}

# Terminal statuses are read-only (R-PARTY-IMM). TODO-REVIEW.
PARTY_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "PARTY_TERMINAL_STATUSES",
        "PARTY_DISABLED,PARTY_ARCHIVED",
    ).split(",")
    if s.strip()
}

PERSON_PARTY_TYPES = {"PERSON", "CONTACT", "EMPLOYEE"}
GROUP_PARTY_TYPES = {
    "PARTY_GROUP",
    "LEGAL_ORGANIZATION",
    "ORGANIZATION",
    "COMPANY",
    "DIVISION",
    "DEPARTMENT",
    "FAMILY",
}

_SKILL_FOR = {
    "party":   "skills/05-party/05.1-party-create.md",
    "contact": "skills/06-contact/06.1-contact-mech.md",
    "vendors": "skills/07-vendors/07.1-vendor-onboard.md",
    "router":  "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit
# party, so they get their own skill file.
_CLOSURE_SKILL = {
    "deactivate_party": "skills/08-closure/08.1-party-deactivate.md",
    "archive_party":    "skills/08-closure/08.2-party-archive.md",
}
_CLOSURE_TOOL = {
    "deactivate_party": "deactivate_party",
    "archive_party":    "archive_party",
}

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

# An explicit party: "party 10001", "partyId=10001", "PARTY-10001",
# "PTY-10001", or a bare 5+ digit token after the word party.
_PARTY_HINT_RE = re.compile(
    r"\b(?:party)"
    r"(?:[_ ]?id)?\s*[:=#]?\s*[\"']?([A-Za-z0-9][A-Za-z0-9_.\-]{2,30})",
    re.IGNORECASE,
)
_PARTY_TOKEN_RE = re.compile(
    r"\b(?:PARTY|PTY)-?\d{3,}\b|\b\d{5,}\b",
    re.IGNORECASE,
)

_PARTY_STOPWORDS = {
    "the", "a", "an", "this", "that", "from", "for", "of", "to", "with",
    "and", "or", "records", "record", "role", "roles", "contact", "contacts",
    "relationship", "relationships", "status", "vendor", "vendors", "supplier",
    "profile", "id",
}


def extract_party_id(user_text: str) -> str | None:
    """Return the explicit party ID in ``user_text``, if any."""
    if not user_text:
        return None
    m = _PARTY_HINT_RE.search(user_text)
    if m:
        candidate = m.group(1).rstrip(".,;:")
        if candidate.lower() not in _PARTY_STOPWORDS:
            return candidate
    m = _PARTY_TOKEN_RE.search(user_text)
    return m.group(0) if m else None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_party_id": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    party_id = extract_party_id(user_text)
    if not party_id:
        return {"needs_party_id": True}
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}
    args = {"party_id": party_id}
    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("party", "read"):                         ("has_party_id",),
    ("party", "update"):                       ("has_party_id",),
    ("party", "create_party_role"):            ("has_party_id", "has_role_type_id"),
    ("party", "create_party_classification"):  ("has_party_id",),
    ("party", "create_party_identification"):  ("has_party_id",),
    ("contact", "read"):                       ("has_party_id",),
    ("contact", "create_contact_mech"):        ("has_party_id", "has_contact_mech_type_id"),
    ("contact", "create_party_relationship"):  ("has_party_id", "has_target_party_id"),
    ("vendors", "read"):                       ("has_party_id",),
    ("vendors", "onboard_vendor"):             ("has_party_id",),
    ("vendors", "rate_supplier"):              ("has_party_id", "has_product_id"),
}

# Actions that must be confirmed by a human regardless of anything else
# (party_domain.md "Routing policy").
_APPROVAL_ACTIONS = {
    "create_party",
    "create_party_role",
    "create_contact_mech",
    "create_party_relationship",
    "onboard_vendor",
    "deactivate_party",
    "archive_party",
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit party
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_party_id"):
            return RouteDecision(
                route="clarify", missing_fields=["has_party_id"],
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

    # 6) Approval gate - guarded writes, personal data or a retry
    approval_required = is_write and (
        pii or prior_failure or action in _APPROVAL_ACTIONS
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


# Intents that mutate a party and must therefore respect R-PARTY-IMM.
_MUTATING_INTENTS = {
    "party",
    "party_role",
    "party_classification",
    "party_identification",
    "contact_mech",
    "party_relationship",
    "vendor",
    "supplier_rating",
}


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a party subagent reply.

    The hard guard-rails (R-PARTY-*) live in the tool layer, which owns the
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

    # Every operation acts on one party (a relationship acts on two).
    if intent in (
        "party", "party_role", "party_classification", "party_identification",
        "contact_mech", "party_contacts", "vendor", "supplier_rating",
        "supplier_profile", "party_deactivate", "party_archive",
    ) and not reply.get("party_id"):
        violations.append(f"{intent}: party_id is required")

    if intent == "party_relationship":
        src = reply.get("party_id_from")
        dst = reply.get("party_id_to")
        if not src or not dst:
            violations.append(
                "R-PARTY-003: relationship reply must carry party_id_from and party_id_to"
            )
        elif str(src) == str(dst):
            violations.append(
                f"R-PARTY-003: relationship source and target are both {src}"
            )

    if intent == "supplier_rating" and not reply.get("product_id"):
        violations.append("supplier_rating: product_id is required")

    if intent == "supplier_rating_type" and not reply.get("supplier_rating_type_id"):
        violations.append("supplier_rating_type: supplier_rating_type_id is required")

    if intent == "party_identification" and not reply.get(
        "party_identification_type_id"
    ):
        violations.append("R-PARTY-005: party_identification_type_id is required")

    if intent == "contact_mech" and not reply.get("contact_mech_id"):
        violations.append("contact_mech: contact_mech_id is required")

    # R-PARTY-001 - exactly one of person or group.
    if intent == "party":
        party_type = str(reply.get("party_type_id") or "").upper()
        if party_type and party_type not in (PERSON_PARTY_TYPES | GROUP_PARTY_TYPES):
            violations.append(f"R-PARTY-001: unknown party type {party_type!r}")
        has_person_name = bool(reply.get("first_name") or reply.get("last_name"))
        has_group_name = bool(reply.get("group_name"))
        if has_person_name and has_group_name:
            violations.append(
                "R-PARTY-001: a party cannot be both a person and a group"
            )

    # R-PARTY-002 - a vendor must carry the SUPPLIER role.
    if intent == "vendor" and reply.get("has_supplier_role") is False:
        violations.append("R-PARTY-002: vendor onboarding did not add the SUPPLIER role")

    # R-PARTY-004 - a postal address needs country and city.
    if intent == "contact_mech":
        mech_type = str(reply.get("contact_mech_type_id") or "").upper()
        if mech_type == "POSTAL_ADDRESS":
            if not reply.get("country_geo_id") or not reply.get("city"):
                violations.append(
                    "R-PARTY-004: a postal address needs country_geo_id and city"
                )

    # R-PARTY-IMM - an archived / disabled party is read-only except closure.
    if (
        reply.get("is_archived") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
    ):
        violations.append(
            "R-PARTY-IMM: a write was reported against an archived party"
        )
    if intent in ("party", "party_deactivate") and status == "SUCCESS":
        party_status = str(reply.get("status_id") or "").upper()
        if (
            intent == "party"
            and party_status in PARTY_TERMINAL_STATUSES
            and reply.get("is_archived") is not True
        ):
            violations.append(
                f"R-PARTY-IMM: party is in terminal status {party_status}"
            )

    # Clause 8.1 / 8.2 - deactivate / archive evidence.
    if intent == "party_deactivate" and reply.get("is_deactivated") is False:
        violations.append("Clause 8.1: deactivate_party did not set a disabled status")
    if intent == "party_archive" and reply.get("is_archived") is False:
        violations.append("Clause 8.2: archive_party did not set ARCHIVED")

    return (len(violations) == 0), violations
