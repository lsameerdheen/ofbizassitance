"""System One routing for the OFBiz Product domain agent.

- Converts product / pricing / sourcing questions into the System One
  ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The domain document (``docdev/product_domain.md``) carries no business rules, so
``verify()`` only enforces the R-PROD structural invariants that are derived
from OFBiz entity constraints. Every R-PROD rule is ``TODO-REVIEW`` until a
domain expert signs off (see ``skills/_shared/02-guard-rails.md``).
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

FILE_OPTIONS = {
    "catalogue": "Catalogue: create a product, its attributes, categories and catalogues.",
    "pricing":   "Pricing: product prices, price rules, promotions and promo codes.",
    "sourcing":  "Sourcing: supplier / vendor product mapping, average cost and GL mapping.",
    "router":    "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING - which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz product flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "catalogue": "Create or update a product and its attributes, or manage product categories and catalogues.",
            "pricing":   "Manage product prices, price rules, promotions or promo codes.",
            "sourcing":  "Map a supplier / vendor to a product, record average cost or a product GL account.",
            "router":    "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create_product":               "Create a product and its attributes.",
            "update_product":               "Modify a product record.",
            "create_product_category":      "Create a product category.",
            "add_product_category_member":  "Add a product to a category.",
            "create_prod_catalog":          "Create a product catalogue.",
            "add_prod_catalog_category":    "Add a category to a catalogue.",
            "create_product_price":         "Create or re-price a product price.",
            "create_product_price_rule":    "Create a product price rule.",
            "create_product_promo":         "Create a product promotion.",
            "create_product_promo_code":    "Create a promotion code.",
            "create_supplier_product":      "Link a supplier to a product.",
            "create_vendor_product":        "Link a vendor to a product.",
            "update_product_average_cost":  "Record a product average cost.",
            "create_product_gl_account":    "Map a product to a GL account.",
            "read":                         "Look up a product, its prices or sourcing.",
            "update":                       "Modify a product record.",
            "discontinue_product":          "Close / discontinue a product.",
            "archive_product":              "Archive a product's records.",
            "escalate":                     "Hand off to a human or another team.",
            "explain":                      "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS - does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_product_id": {
        "type": "noul",
        "instructions": "The request contains an explicit product ID.",
    },
    "has_product_type_id": {
        "type": "noul",
        "instructions": "The request names the product type to create.",
    },
    "has_product_category_id": {
        "type": "noul",
        "instructions": "The request names the product category.",
    },
    "has_product_price_type_id": {
        "type": "noul",
        "instructions": "The request names the product price type.",
    },
    "has_product_promo_id": {
        "type": "noul",
        "instructions": "The request names the product promotion.",
    },
    "has_party_id": {
        "type": "noul",
        "instructions": "The request names the supplier / vendor party.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES - approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create or modify an ERP product record "
            "(i.e. not a read-only query)."
        ),
    },
    "pii_sensitive": {
        "type": "noul",
        "instructions": (
            "The request exposes or changes personal data (a promo code tied to "
            "an email or party), so a wrong result is a privacy incident."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated product policy (e.g. "
            "create a product with an unknown type, a negative purchase price, a "
            "promotion whose from_date is after its thru_date, a supplier product "
            "for a party without the SUPPLIER role, or a product GL mapping "
            "written outside accounting)."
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
            "immediate action required (pricing or availability incident)",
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
        "catalogue", "pricing", "sourcing", "router", "clarify", "escalate"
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

# Product statuses this agent understands. TODO-REVIEW: no status catalogue is
# attached to the domain document.
PRODUCT_STATUSES = {
    "PROD_ENABLED",
    "PROD_DISCONTINUED",
    "PROD_ARCHIVED",
}

# Terminal statuses are read-only (R-PROD-IMM). TODO-REVIEW.
PRODUCT_TERMINAL_STATUSES = {
    s.strip().upper()
    for s in os.getenv(
        "PRODUCT_TERMINAL_STATUSES",
        "PROD_DISCONTINUED,PROD_ARCHIVED",
    ).split(",")
    if s.strip()
}

# R-PROD-002: these price types must never be negative. TODO-REVIEW.
NON_NEGATIVE_PRICE_TYPES = {"PURCHASE", "AVERAGE_COST"}

_SKILL_FOR = {
    "catalogue": "skills/05-catalogue/05.1-product-create.md",
    "pricing":   "skills/06-pricing/06.1-product-price.md",
    "sourcing":  "skills/07-sourcing/07.1-supplier-product.md",
    "router":    "skills/SKILL.md",
}

# Clauses 8.1 / 8.2 are orchestrator-owned and always act on one explicit
# product, so they get their own skill file.
_CLOSURE_SKILL = {
    "discontinue_product": "skills/08-closure/08.1-product-discontinue.md",
    "archive_product":     "skills/08-closure/08.2-product-archive.md",
}
_CLOSURE_TOOL = {
    "discontinue_product": "discontinue_product",
    "archive_product":     "archive_product",
}

# Explicit confirmation for a pending closure.
_CONFIRM_RE = re.compile(
    r"\b(?:yes|yeah|yep|confirm(?:ed)?|approve[d]?|proceed|"
    r"go\s+ahead|do\s+it|ok(?:ay)?)\b",
    re.IGNORECASE,
)

# An explicit product: "product 10001", "productId=10001", "PROD-10001",
# "PRODUCT-10001", or a bare 5+ digit token after the word product.
_PRODUCT_HINT_RE = re.compile(
    r"\b(?:product)"
    r"(?:[_ ]?id)?\s*[:=#]?\s*[\"']?([A-Za-z0-9][A-Za-z0-9_.\-]{2,30})",
    re.IGNORECASE,
)
_PRODUCT_TOKEN_RE = re.compile(
    r"\b(?:PROD|PRODUCT)-?\d{3,}\b|\b\d{5,}\b",
    re.IGNORECASE,
)

_PRODUCT_STOPWORDS = {
    "the", "a", "an", "this", "that", "from", "for", "of", "to", "with",
    "and", "or", "records", "record", "price", "prices", "pricing", "promo",
    "promotion", "promotions", "category", "categories", "catalogue", "catalog",
    "supplier", "suppliers", "vendor", "vendors", "cost", "average", "status",
    "profile", "id",
}


def extract_product_id(user_text: str) -> str | None:
    """Return the explicit product ID in ``user_text``, if any."""
    if not user_text:
        return None
    m = _PRODUCT_HINT_RE.search(user_text)
    if m:
        candidate = m.group(1).rstrip(".,;:")
        if candidate.lower() not in _PRODUCT_STOPWORDS:
            return candidate
    m = _PRODUCT_TOKEN_RE.search(user_text)
    return m.group(0) if m else None


def is_confirmation(user_text: str) -> bool:
    """True when the message explicitly confirms a pending action."""
    return bool(_CONFIRM_RE.search(user_text or ""))


def closure_plan(action: str, user_text: str, *, approved: bool | None = None) -> dict:
    """Deterministic plan for Clause 8.1 / 8.2.

    Returns one of::

        {"needs_product_id": True}
        {"needs_confirmation": True, "tool": ..., "args": {...}}
        {"execute": True, "tool": ..., "args": {...}}
    """
    product_id = extract_product_id(user_text)
    if not product_id:
        return {"needs_product_id": True}
    tool = _CLOSURE_TOOL.get(action)
    if tool is None:
        return {}
    args = {"product_id": product_id}
    if approved is None:
        approved = is_confirmation(user_text)
    if not approved:
        return {"needs_confirmation": True, "tool": tool, "args": args}
    return {"execute": True, "tool": tool, "args": args}


_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("catalogue", "read"):                        ("has_product_id",),
    ("catalogue", "update"):                      ("has_product_id",),
    ("catalogue", "update_product"):              ("has_product_id",),
    ("catalogue", "add_product_category_member"): ("has_product_id", "has_product_category_id"),
    ("pricing", "read"):                          ("has_product_id",),
    ("pricing", "create_product_price"):          ("has_product_id", "has_product_price_type_id"),
    ("pricing", "create_product_promo_code"):     ("has_product_promo_id",),
    ("sourcing", "read"):                         ("has_product_id",),
    ("sourcing", "create_supplier_product"):      ("has_product_id", "has_party_id"),
    ("sourcing", "create_vendor_product"):        ("has_product_id", "has_party_id"),
    ("sourcing", "update_product_average_cost"):  ("has_product_id",),
    ("sourcing", "create_product_gl_account"):    ("has_product_id",),
}

# Actions that must be confirmed by a human regardless of anything else
# (product_domain.md "Routing policy").
_APPROVAL_ACTIONS = {
    "create_product",
    "create_product_price",
    "create_product_promo",
    "create_supplier_product",
    "update_product_average_cost",
    "discontinue_product",
    "archive_product",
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

    # 2b) Clause 8.1 / 8.2 - target exactly one explicit product
    if action in _CLOSURE_TOOL:
        plan = closure_plan(action, user_text)
        if plan.get("needs_product_id"):
            return RouteDecision(
                route="clarify", missing_fields=["has_product_id"],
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

    # 6) Approval gate - the seven listed actions always need approval.
    approval_required = (action in _APPROVAL_ACTIONS) or (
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


# Intents that mutate a product and must therefore respect R-PROD-IMM.
_MUTATING_INTENTS = {
    "product",
    "product_category_member",
    "product_price",
    "product_price_rule",
    "product_promo",
    "product_promo_code",
    "supplier_product",
    "vendor_product",
    "product_average_cost",
    "product_gl_account",
}

_PRODUCT_ID_REQUIRED_INTENTS = {
    "product",
    "product_price",
    "product_price_rule",
    "product_promo",
    "product_promo_code",
    "supplier_product",
    "vendor_product",
    "product_average_cost",
    "product_gl_account",
    "product_discontinue",
    "product_archive",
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
    """Cheap structural verifier for a product subagent reply.

    The hard guard-rails (R-PROD-*) live in the tool layer, which owns the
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

    if intent in _PRODUCT_ID_REQUIRED_INTENTS and not reply.get("product_id"):
        violations.append(f"{intent}: product_id is required")

    # R-PROD-001 - the product type must reference a valid product_type.
    if intent == "product" and status == "SUCCESS":
        if not reply.get("product_type_id"):
            violations.append("R-PROD-001: product_type_id is required")

    # R-PROD-002 - PURCHASE / AVERAGE_COST prices must be >= 0.
    if intent == "product_price":
        price_type = str(reply.get("product_price_type_id") or "").upper()
        price = _to_float(reply.get("price"))
        if price_type in NON_NEGATIVE_PRICE_TYPES and price is not None and price < 0:
            violations.append(
                f"R-PROD-002: {price_type} price must be >= 0 (got {price})"
            )

    # R-PROD-003 - price rule / promotion from_date must precede thru_date.
    if intent in ("product_price_rule", "product_promo"):
        start = _to_dt(reply.get("from_date"))
        end = _to_dt(reply.get("thru_date"))
        if start is not None and end is not None and start >= end:
            violations.append(
                "R-PROD-003: from_date must be earlier than thru_date"
            )

    # R-PROD-004 - a supplier product needs a SUPPLIER party role.
    if intent in ("supplier_product", "vendor_product"):
        if reply.get("has_supplier_role") is False:
            violations.append(
                f"R-PROD-004: {intent} did not verify the SUPPLIER party role"
            )

    # R-PROD-005 - GL mapping is owned by accounting (A-2 rejection).
    if intent == "product_gl_account":
        violations.append(
            "R-PROD-005: product GL mapping must be written by the accounting "
            "agent (cross-domain write rejected)"
        )

    # A-3 - re-pricing / average-cost change beyond PROD_PRICE_TOLERANCE needs
    # an explicit confirmation.
    if intent in ("product_price", "product_average_cost"):
        if (
            reply.get("price_tolerance_exceeded") is True
            and reply.get("price_change_confirmed") is not True
        ):
            violations.append(
                "A-3: price change exceeds PROD_PRICE_TOLERANCE without "
                "explicit confirmation"
            )

    # R-PROD-IMM - a discontinued / archived product is read-only except closure.
    if (
        reply.get("is_archived") is True
        and status == "SUCCESS"
        and intent in _MUTATING_INTENTS
    ):
        violations.append(
            "R-PROD-IMM: a write was reported against an archived product"
        )
    if intent == "product" and status == "SUCCESS":
        product_status = str(reply.get("status_id") or "").upper()
        if (
            product_status in PRODUCT_TERMINAL_STATUSES
            and reply.get("is_archived") is not True
        ):
            violations.append(
                f"R-PROD-IMM: product is in terminal status {product_status}"
            )

    # Clause 8.1 / 8.2 - discontinue / archive evidence.
    if intent == "product_discontinue" and reply.get("is_discontinued") is False:
        violations.append("Clause 8.1: discontinue_product did not set a discontinued marker")
    if intent == "product_archive" and reply.get("is_archived") is False:
        violations.append("Clause 8.2: archive_product did not set ARCHIVED")

    return (len(violations) == 0), violations
