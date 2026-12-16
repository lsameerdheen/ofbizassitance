"""System One routing for the OFBiz Facility & Inventory agent.

- Converts facility / stock / stocktake questions into the System One
  ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The policy is intentionally a sibling of ``agents/purchaseorder/systemonedecition.py``:
same shape, different vocabulary (facility, stock, stocktake) and the derived
facility guard-rails (R-FAC-000 … R-FAC-005, R-FAC-IMM). The source document is a
table catalogue only, so every rule is marked ``TODO-REVIEW`` in
``skills/_shared/02-guard-rails.md``.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score


# --------------------------------------------------------------------------
# 1. Guard-rail constants (mirrored in tools/ofbiz_tools.py)
# --------------------------------------------------------------------------
# Standard OFBiz INV_STTS_* catalogue. TODO-REVIEW — the source document does
# not attach a status catalogue.
INVENTORY_STATUSES: frozenset[str] = frozenset(
    {
        "INV_STTS_AVAILABLE",
        "INV_STTS_ON_HOLD",
        "INV_STTS_DEFECTIVE",
        "INV_STTS_QUARANTINE",
        "INV_STTS_RESERVED",
        "INV_STTS_IN_TRANSIT",
        "INV_STTS_RETURNED",
        "INV_STTS_SCRAPPED",
        "INV_STTS_DISCONTINUED",
        "INV_STTS_ARCHIVED",
    }
)

# Terminal statuses cannot be left except by an identical no-op write.
# TODO-REVIEW — configurable through INV_TERMINAL_STATUSES.
INVENTORY_TERMINAL_STATUSES: frozenset[str] = frozenset(
    s.strip().upper()
    for s in os.getenv(
        "INV_TERMINAL_STATUSES",
        "INV_STTS_SCRAPPED,INV_STTS_DISCONTINUED,INV_STTS_ARCHIVED",
    ).split(",")
    if s.strip()
)

INV_STOCK_TOLERANCE = float(os.getenv("INV_STOCK_TOLERANCE", "0.0001"))


# --------------------------------------------------------------------------
# 2. Domain questions (Jev `choice` / `noul` / `score`)
# --------------------------------------------------------------------------
FILE_OPTIONS = {
    "facility": "Facility master data: create a facility/warehouse/location, contacts, calendar.",
    "stock": "Inventory items: record an item (lot/serial/container), post movements, transfer stock.",
    "stocktake": "Physical inventory counts, variances and inventory item status.",
    "router": "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING — which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz Facility & Inventory flow does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "facility": "Facility / warehouse / plant / location, facility contact or calendar.",
            "stock": "Inventory item, lot / serial / container, on-hand detail, inventory transfer.",
            "stocktake": "Physical inventory count, inventory item variance or item status.",
            "router": "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "read": "Look up a facility, inventory item or physical inventory.",
            "create_facility": "Create a new facility / warehouse / plant.",
            "create_location": "Add a location (area / aisle / section / level / position) to a facility.",
            "contact": "Attach a contact mechanism (phone, email, address) to a facility.",
            "create_item": "Record a new inventory item (lot / serial / container).",
            "update": "Modify an existing facility or inventory item.",
            "transfer": "Move inventory from one facility/location to another.",
            "physical": "Start a physical inventory count.",
            "variance": "Post an inventory item variance against a physical inventory.",
            "status": "Change an inventory item's status or create a temporary reservation.",
            "close": "Close a facility audit.",
            "archive": "Archive a closed facility.",
            "escalate": "Hand off to a human or another team.",
            "explain": "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS — does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_facility_id": {
        "type": "noul",
        "instructions": "The request contains an explicit facility ID.",
    },
    "has_target_facility": {
        "type": "noul",
        "instructions": "A transfer names an explicit destination facility.",
    },
    "has_inventory_item_id": {
        "type": "noul",
        "instructions": "The request contains an explicit inventory item ID.",
    },
    "has_product_id": {
        "type": "noul",
        "instructions": "The request contains an explicit product / SKU ID.",
    },
    "has_physical_inventory_id": {
        "type": "noul",
        "instructions": "The request contains an explicit physical inventory ID.",
    },
    "has_quantity": {
        "type": "noul",
        "instructions": "The request states a quantity for the item, transfer or variance.",
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES — approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create, modify, transfer, close or archive "
            "an ERP record (i.e. not a read-only query)."
        ),
    },
    "physical_sensitive": {
        "type": "noul",
        "instructions": (
            "The request touches physical stock, a count, a transfer, a variance or "
            "facility lifecycle, where an irreversible data change is possible."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated facility/inventory policy "
            "(e.g. post a negative quantity, transfer to the same facility, reopen a "
            "scrapped item, archive an uncounted facility)."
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
    # SCORES — gradable quantities used for thresholding, not routing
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
            "immediate action required (line down, stock discrepancy)",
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
# 3. Deterministic policy: compose atomic Jev answers into a route
# --------------------------------------------------------------------------
@dataclass
class RouteDecision:
    route: Literal["facility", "stock", "stocktake", "router",
                   "clarify", "escalate"] = "clarify"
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
    "facility":  "skills/05-facility/05.1-facility-create.md",
    "stock":     "skills/06-stock/06.1-inventory-item-create.md",
    "stocktake": "skills/07-stocktake/07.1-physical-inventory.md",
    "router":    "skills/SKILL.md",
}

# Closure is orchestrator-owned (Clauses 8.1 / 8.2); no subagent route.
_CLOSURE_SKILL = {
    "close":   "skills/08-closure/08.1-facility-audit-close.md",
    "archive": "skills/08-closure/08.2-facility-archive.md",
}

# Actions that must be confirmed by a human regardless of the write flags.
# Exactly the generation-prompt §4 approval set, expressed twice so neither the
# routing verbs nor the tool names can drift:
#   _APPROVAL_TOOLS   — the literal tool names from the domain document
#   _APPROVAL_ACTIONS — the routing verbs that dispatch to those tools
_ACTION_TO_TOOL = {
    "create_facility": "create_facility",
    "create_item":     "create_inventory_item",
    "transfer":        "create_inventory_transfer",
    "physical":        "create_physical_inventory",
    "variance":        "create_inventory_item_variance",
    "close":           "close_facility_audit",
    "archive":         "archive_facility",
}
_APPROVAL_TOOLS = frozenset(_ACTION_TO_TOOL.values())
_APPROVAL_ACTIONS = frozenset(_ACTION_TO_TOOL)

_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("facility",  "read"):            ("has_facility_id",),
    ("facility",  "update"):          ("has_facility_id",),
    ("facility",  "create_location"): ("has_facility_id",),
    ("facility",  "contact"):         ("has_facility_id",),
    ("facility",  "close"):           ("has_facility_id",),
    ("facility",  "archive"):         ("has_facility_id",),
    ("stock",     "read"):            ("has_inventory_item_id",),
    ("stock",     "update"):          ("has_inventory_item_id",),
    ("stock",     "create_item"):     ("has_product_id",),
    ("stock",     "create"):          ("has_product_id",),
    ("stock",     "transfer"):        ("has_inventory_item_id", "has_target_facility"),
    ("stocktake", "read"):            ("has_inventory_item_id",),
    ("stocktake", "physical"):        ("has_facility_id",),
    ("stocktake", "variance"):        ("has_inventory_item_id", "has_physical_inventory_id"),
    ("stocktake", "status"):          ("has_inventory_item_id",),
    ("stocktake", "update"):          ("has_inventory_item_id",),
}


def _normalize_action(domain: str, action: str) -> str:
    """Map the raw Jev verb onto the policy vocabulary.

    The tests and the clause tree use the explicit verbs (``create_facility``,
    ``create_location``, ``create_item``, ``physical`` …). A live model may emit
    the generic ``create`` / ``update``; resolve those by domain.
    """
    a = (action or "").strip().lower()
    if not a:
        return ""
    aliases = {
        "create_facility": "create_facility",
        "create_location": "create_location",
        "contact": "contact",
        "create_item": "create_item",
        "transfer": "transfer",
        "physical": "physical",
        "variance": "variance",
        "status": "status",
        "close": "close",
        "close_audit": "close",
        "archive": "archive",
        "archive_facility": "archive",
    }
    if a in aliases:
        return aliases[a]
    if a == "create":
        return {
            "facility": "create_facility",
            "stock": "create_item",
            "stocktake": "physical",
        }.get(domain, "create")
    if a == "update":
        return "update"
    return a


# -- closure detection ------------------------------------------------------
_CONFIRM_RE = re.compile(
    r"\b(?:confirm|confirmed|yes|proceed|approve|go\s+ahead|do\s+it)\b",
    re.IGNORECASE,
)

_FACILITY_ID_PATTERNS = (
    re.compile(r"\bfacilityId\s*[=:]\s*['\"]?([A-Za-z0-9_\-]+)", re.IGNORECASE),
    re.compile(r"\b(?:FACILITY|FAC)-[A-Za-z0-9]+\b", re.IGNORECASE),
    re.compile(r"\bfacility\s+(?:id\s*)?([A-Za-z]*\d[\w\-]*)\b", re.IGNORECASE),
)


def extract_facility_id(text: str) -> str | None:
    """Return the single explicit facility ID named in ``text``, if any.

    Recognises ``facilityId=10001``, ``FAC-2002`` / ``FACILITY-3003`` and
    ``facility 10000``. A bare "the facility" yields ``None`` so the caller can
    ask for the ID instead of guessing.
    """
    if not text:
        return None
    for pattern in _FACILITY_ID_PATTERNS:
        match = pattern.search(text)
        if match:
            value = match.group(1) if match.groups() else match.group(0)
            value = value.strip().strip("'\"")
            if value:
                return value
    return None


def closure_plan(action: str, text: str) -> dict[str, Any] | None:
    """Plan an orchestrator-owned closure (Clauses 8.1 / 8.2).

    Returns ``None`` for non-closure actions, ``{"needs_facility_id": True}``
    when no facility is named, and otherwise a plan carrying the tool, args and
    either ``execute: True`` (explicit confirmation present) or
    ``needs_confirmation: True``.
    """
    action = (action or "").strip().lower()
    if action not in _CLOSURE_SKILL:
        return None

    facility_id = extract_facility_id(text)
    if not facility_id:
        return {"needs_facility_id": True}

    tool = "close_facility_audit" if action == "close" else "archive_facility"
    plan: dict[str, Any] = {
        "action": action,
        "tool": tool,
        "args": {"facility_id": facility_id},
        "facility_id": facility_id,
        "skill_file": _CLOSURE_SKILL[action],
    }
    if _CONFIRM_RE.search(text or ""):
        plan["execute"] = True
    else:
        plan["needs_confirmation"] = True
    return plan


def decide(user_text: str, memory_digest: str = "") -> RouteDecision:
    state = f"MEMORY:\n{memory_digest}\n\nREQUEST:\n{user_text}".strip()
    result = processRequest(state=state, questions=DOMAIN_QUESTIONS)

    domain, domain_conf = choice(result, "domain")
    action = _normalize_action(domain, choice(result, "action_verb")[0])

    ambiguity = score(result, "ambiguity")
    complexity = score(result, "complexity")
    urgency = score(result, "urgency")
    emotion = score(result, "emotional_intensity")

    is_write = noul(result, "is_write_operation") > 0.5
    physical_sensitive = noul(result, "physical_sensitive") > 0.5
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

    # 2) Closure (Clauses 8.1 / 8.2) is orchestrator-owned -------------------
    if action in _CLOSURE_SKILL:
        facility_id = extract_facility_id(user_text)
        if not facility_id:
            return RouteDecision(
                route="clarify", missing_fields=["has_facility_id"],
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )
        return RouteDecision(
            route="facility",
            level="super",
            priority="urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal",
            approval_required=True,
            skill_file=_CLOSURE_SKILL[action],
            confidence=domain_conf,
            domain=domain,
            action=action,
            raw=result,
        )

    # 3) Missing required IDs for the identified domain/action → clarify -----
    req_ids = _REQUIRED_IDS.get((domain, action), ())
    missing_ids = [q for q in req_ids if noul(result, q) <= 0.5]
    if missing_ids:
        return RouteDecision(
            route="clarify", missing_fields=missing_ids,
            confidence=domain_conf, domain=domain, action=action, raw=result,
        )

    # 4) Ambiguity → clarify -------------------------------------------------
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

    # 5) Low domain confidence → don't guess; route to router skill ----------
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, raw=result,
            domain=domain, action=action,
        )

    # 6) Model tier & priority ----------------------------------------------
    level = "super" if (complexity >= COMPLEXITY_SUPER or physical_sensitive) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 7) Approval gate — writes that touch physical stock or a guarded action
    approval_required = bool(
        is_write and (physical_sensitive or action in _APPROVAL_ACTIONS)
    )
    if is_write and prior_failure and action in _APPROVAL_ACTIONS:
        approval_required = True

    return RouteDecision(
        route=domain,  # type: ignore[arg-type]
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=_SKILL_FOR.get(domain),
        confidence=domain_conf,
        domain=domain,
        action=action,
        raw=result,
    )


# --------------------------------------------------------------------------
# 4. Cheap structural verifier for a facility subagent reply
# --------------------------------------------------------------------------
def _num_or_none(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a facility / inventory subagent reply.

    Heavy guard-rails (R-FAC-*) also live in the tool layer; this verifier is the
    deterministic backstop the orchestrator runs on every reply.
    """
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")

    intent = reply.get("intent")

    # Required identifiers ---------------------------------------------------
    if intent == "facility" and not reply.get("facility_id"):
        violations.append("facility_id is required for a facility reply")
    if intent == "inventory_item" and not reply.get("inventory_item_id"):
        violations.append("inventory_item_id is required for an inventory item reply")
    if intent == "physical_inventory" and not reply.get("physical_inventory_id"):
        violations.append("physical_inventory_id is required for a physical inventory reply")

    # R-FAC-001 — no negative on-hand ---------------------------------------
    total = _num_or_none(reply.get("quantity_on_hand_total"))
    if total is not None and total < 0:
        violations.append("R-FAC-001: quantity_on_hand_total must not be negative")

    before = _num_or_none(reply.get("quantity_on_hand_before"))
    diff = _num_or_none(reply.get("quantity_on_hand_diff"))
    var = _num_or_none(reply.get("quantity_on_hand_var"))
    after = _num_or_none(reply.get("quantity_on_hand_after"))

    if after is not None and after < 0:
        violations.append("R-FAC-001: quantity_on_hand_after must not be negative")

    # R-FAC-003 — a detail/variance delta reconciles with the parent item ---
    if before is not None and after is not None:
        delta = diff if diff is not None else var
        if delta is not None and abs(before + delta - after) > INV_STOCK_TOLERANCE:
            violations.append(
                "R-FAC-003: quantity_on_hand_diff does not reconcile with the parent item"
            )

    # R-FAC-002 — distinct transfer facilities ------------------------------
    if intent == "inventory_transfer":
        frm = reply.get("from_facility_id")
        to = reply.get("to_facility_id")
        if frm not in (None, "") and to not in (None, "") and str(frm) == str(to):
            violations.append(
                "R-FAC-002: transfer source and destination facilities must differ"
            )
        qty = _num_or_none(reply.get("xfer_qty"))
        if qty is not None and total is not None and qty > total:
            violations.append("R-FAC-001: transfer quantity exceeds quantity on hand")

    # R-FAC-004 — status catalogue and terminal statuses --------------------
    if intent == "inventory_item_status":
        status = str(reply.get("status_id") or "").upper()
        previous = str(reply.get("previous_status") or "").upper()
        if status and status not in INVENTORY_STATUSES:
            violations.append(
                f"R-FAC-004: status {status} is not a known INV_STTS_* status"
            )
        if previous in INVENTORY_TERMINAL_STATUSES and status != previous:
            violations.append("R-FAC-004: cannot leave a terminal inventory status")

    # R-FAC-005 — a variance needs a physical inventory ---------------------
    if intent == "inventory_item_variance":
        if not reply.get("physical_inventory_id"):
            violations.append(
                "R-FAC-005: a variance requires a physical_inventory_id"
            )
        if reply.get("physical_inventory_closed") is False:
            violations.append(
                "R-FAC-005: the physical inventory must be closed before the variance"
            )

    # R-FAC-IMM — archived facilities are read-only -------------------------
    if intent in {"facility", "facility_location", "facility_contact", "facility_calendar"}:
        if reply.get("is_archived"):
            violations.append("R-FAC-IMM: an archived facility is read-only")

    # Clause 8.1 — audit close writes AUDIT_CLOSED=Y ------------------------
    if intent == "facility_close":
        if reply.get("is_closed") is not True:
            violations.append(
                "Clause 8.1: the facility audit did not write the AUDIT_CLOSED marker"
            )

    # Clause 8.2 — archive requires a closed audit and ARCHIVED=Y ----------
    if intent == "facility_archive":
        if reply.get("is_closed") is False:
            violations.append(
                "Clause 8.2: the facility audit must be closed before archiving"
            )
        if reply.get("is_archived") is not True:
            violations.append(
                "Clause 8.2: the facility did not write the ARCHIVED marker"
            )

    return (len(violations) == 0), violations
