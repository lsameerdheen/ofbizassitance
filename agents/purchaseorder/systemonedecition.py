"""System One routing for the OFBiz Procure-to-Pay (P2P) agent.

- Converts P2P domain questions into the System One ``questions`` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.

The policy is intentionally a sibling of ``agents/orders/systemonedecition.py``:
same shape, different domain vocabulary (requisition, purchasing, receiving,
payables) and P2P guard-rails (R-P2P-001..011).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, score


# --------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul` / `score`)
# --------------------------------------------------------------------------
FILE_OPTIONS = {
    "requisition": "Purchase requisition: create, approve, check internal demand.",
    "purchasing":  "Purchase orders: create, convert from requisition, amend, cancel.",
    "receiving":   "Goods receipt (GR) and return-to-vendor (RTV).",
    "payables":    "Vendor invoice (bill), 3-way match, debit memo.",
    "router":      "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {
    # ------------------------------------------------------------------
    # ROUTING — which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz Procure-to-Pay flow/action does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "requisition": "Purchase requisition: create / approve / check internal demand.",
            "purchasing":  "Purchase order: create / convert from requisition / amend / cancel.",
            "receiving":   "Goods receipt (GR), inspection, return to vendor (RTV).",
            "payables":    "Vendor invoice / bill, 3-way match, debit memo.",
            "router":      "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action the requester wants performed?",
        "criteria": {
            "create":   "Create a new record (requisition, PO, receipt, vendor invoice, debit memo).",
            "read":     "Look up status, balance, match result, or a record.",
            "update":   "Modify an existing record (quantity, date, price, delivery schedule).",
            "convert":  "Convert one artifact into another (requisition → purchase order).",
            "approve":  "Approve a requisition or release a PO for ordering.",
            "receive":  "Record physical goods received against a purchase order.",
            "return":   "Return goods to a vendor (RTV).",
            "cancel":   "Cancel or void an existing requisition, PO, or vendor bill.",
            "escalate": "Hand off to a human or another team.",
            "explain":  "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS — does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_requisition_id": {
        "type": "noul",
        "instructions": "The request contains an explicit purchase requisition ID.",
    },
    "has_po_id": {
        "type": "noul",
        "instructions": "The request contains an explicit purchase order ID.",
    },
    "has_receipt_id": {
        "type": "noul",
        "instructions": "The request contains an explicit goods-receipt / GRN ID.",
    },
    "has_invoice_id": {
        "type": "noul",
        "instructions": "The request contains an explicit vendor invoice / bill ID.",
    },
    "has_vendor_id": {
        "type": "noul",
        "instructions": "The request contains an explicit supplier / vendor party ID.",
    },
    "has_line_item": {
        "type": "noul",
        "instructions": (
            "The request references a specific line item (order_item_seq_id, "
            "requisition item, SKU, or product_id) rather than only the header."
        ),
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES — approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create, modify, cancel, receive or "
            "convert an ERP record (i.e. not a read-only query)."
        ),
    },
    "amount_sensitive": {
        "type": "noul",
        "instructions": (
            "The request involves a monetary amount, vendor commitment, debit memo, "
            "or invoice value whose amount matters for approval."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated P2P policy (e.g. receive "
            "beyond ordered quantity, pay an unmatched invoice, cancel a PO already "
            "received, return beyond received quantity)."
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
            "immediate action required (production line down, payment run)",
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
    route: Literal["requisition", "purchasing", "receiving", "payables",
                   "router", "clarify", "escalate"] = "clarify"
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
    "requisition": "skills/05-requisition/05.1-requisition-create.md",
    "purchasing":  "skills/06-purchase-order/06.2-po-create.md",
    "receiving":   "skills/07-receiving/07.1-goods-receipt.md",
    "payables":    "skills/08-payables/08.1-vendor-invoice.md",
    "router":      "skills/SKILL.md",
}

_REQUIRED_IDS: dict[tuple[str, str], tuple[str, ...]] = {
    ("requisition", "read"):    ("has_requisition_id",),
    ("requisition", "update"):  ("has_requisition_id",),
    ("requisition", "approve"): ("has_requisition_id",),
    ("requisition", "cancel"):  ("has_requisition_id",),
    ("purchasing",  "read"):    ("has_po_id",),
    ("purchasing",  "update"):  ("has_po_id",),
    ("purchasing",  "cancel"):  ("has_po_id",),
    ("purchasing",  "convert"): ("has_requisition_id",),
    ("purchasing",  "create"):  ("has_vendor_id",),
    ("receiving",   "read"):    ("has_po_id",),
    ("receiving",   "receive"): ("has_po_id",),
    ("receiving",   "create"):  ("has_po_id",),
    # An RTV can be identified by either the PO or the receipt it returns.
    ("receiving",   "return"):  ("has_po_id", "has_receipt_id"),
    ("payables",    "read"):    ("has_invoice_id",),
    ("payables",    "update"):  ("has_invoice_id",),
    ("payables",    "cancel"):  ("has_invoice_id",),
    # A vendor bill references a PO; a debit memo references the invoice.
    ("payables",    "create"):  ("has_po_id", "has_invoice_id"),
}

# Actions that must be confirmed by a human regardless of amount.
_ALWAYS_APPROVAL_ACTIONS = {"approve", "receive", "return", "cancel"}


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
    amount_sensitive = noul(result, "amount_sensitive") > 0.5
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

    # 2) Missing required ID for the identified domain/action → clarify -----
    req_ids = _REQUIRED_IDS.get((domain, action), ())
    if req_ids:
        satisfied = [q for q in req_ids if noul(result, q) > 0.5]
        if not satisfied:
            return RouteDecision(
                route="clarify", missing_fields=[req_ids[0]],
                confidence=domain_conf, domain=domain, action=action, raw=result,
            )

    # 3) Ambiguity → clarify -------------------------------------------------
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

    # 4) Low domain confidence → don't guess; route to router skill ---------
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, raw=result,
            domain=domain, action=action,
        )

    # 5) Model tier & priority ----------------------------------------------
    level = "super" if (complexity >= COMPLEXITY_SUPER or amount_sensitive) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"

    # 6) Approval gate — writes touching money, retries, or a guarded action
    approval_required = is_write and (
        amount_sensitive or prior_failure or action in _ALWAYS_APPROVAL_ACTIONS
    )

    return RouteDecision(
        route=domain,
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=_SKILL_FOR.get(domain),
        confidence=domain_conf,
        domain=domain,
        action=action,
        raw=result,
    )


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural verifier for a P2P subagent reply.

    Heavy guard-rails (R-P2P-*) are checked here, not in the LLM.
    """
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")

    intent = reply.get("intent")

    if intent == "goods_receipt":
        received = reply.get("received_quantity")
        ordered = reply.get("ordered_quantity")
        if received is not None and ordered is not None:
            tolerance = float(reply.get("over_receipt_tolerance", 0.0) or 0.0)
            if received > ordered * (1 + tolerance):
                violations.append("R-P2P-005: received_quantity exceeds ordered quantity + tolerance")

    if intent == "vendor_return":
        qty = reply.get("return_quantity")
        received = reply.get("received_quantity")
        if qty is not None and received is not None and qty > received:
            violations.append("R-P2P-006: return_quantity exceeds received quantity")

    if intent == "vendor_invoice":
        amount = reply.get("invoice_amount")
        if isinstance(amount, (int, float)) and amount < 0:
            violations.append("R-P2P-007: negative vendor invoice amount")
        matched = reply.get("matched_quantity")
        received = reply.get("received_quantity")
        if matched is not None and received is not None and matched > received:
            violations.append("R-P2P-008: matched_quantity exceeds received quantity")

    if intent == "debit_memo":
        debit = reply.get("debit_amount")
        invoice = reply.get("invoice_amount")
        if isinstance(debit, (int, float)) and debit < 0:
            violations.append("R-P2P-010: negative debit memo amount")
        if (isinstance(debit, (int, float)) and isinstance(invoice, (int, float))
                and debit > invoice):
            violations.append("R-P2P-010: debit memo exceeds invoice value")

    if intent == "cancel_po":
        received = reply.get("received_quantity")
        if isinstance(received, (int, float)) and received > 0:
            violations.append("R-P2P-004: cannot cancel a PO with received goods")

    return (len(violations) == 0), violations
