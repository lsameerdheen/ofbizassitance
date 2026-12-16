"""
System One routing for the OFBiz O2C agent.

- Converts domain_questions into the System One `questions` payload.
- Performs ONE System One call per user turn.
- Encodes the routing/approval policy in deterministic Python.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from systemoneconnect import processRequest, choice, noul, probabilities,score


# --------------------------------------------------------------------------
# 1. Domain questions (Jev `choice` / `noul`)
# --------------------------------------------------------------------------
FILE_OPTIONS = {
    "quote":      "Quote lifecycle: create / check / convert to sales order.",
    "fulfilment": "Order fulfilment: allocation, pick, pack, ship, delays.",
    "finance":    "Invoice, return (RMA), credit memo, refund.",
    "router":     "Cross-cutting policy / guard-rail reference docs.",
}

DOMAIN_QUESTIONS: dict[str, Any] = {

    # ------------------------------------------------------------------
    # ROUTING — which subagent owns this request?
    # ------------------------------------------------------------------
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz Order domain flow/actions does the request belong to? "
            "Choose exactly one primary domain, even if several are mentioned."
        ),
        "criteria": {
            "quote":      "Quote lifecycle: create / check / convert to sales order.",
            "fulfilment": "Order fulfilment: allocation, pick, pack, ship, delays.",
            "finance":    "Invoice, return (RMA), credit memo, refund.",
            "router":     "Cross-cutting policy / guard-rail reference docs.",
        },
    },

    "action_verb": {
        "type": "choice",
        "instructions": (
            "What is the primary action the requester wants performed?"
        ),
        "criteria": {
            "create":   "Create a new record (quote, order, return, invoice, credit memo).",
            "read":     "Look up status, tracking, balance, or a record.",
            "update":   "Modify an existing record (quantity, address, carrier).",
            "convert":  "Convert one artifact into another (quote → order).",
            "cancel":   "Cancel, void, or reverse an existing record.",
            "escalate": "Hand off to a human or another team.",
            "explain":  "Explain a policy, rule, or how the system works.",
        },
    },

    # ------------------------------------------------------------------
    # IDENTIFIERS — does the request carry the IDs needed to act?
    # ------------------------------------------------------------------
    "has_order_id": {
        "type": "noul",
        "instructions": "The request contains an explicit sales order ID.",
    },
    "has_quote_id": {
        "type": "noul",
        "instructions": "The request contains an explicit quote ID.",
    },
    "has_invoice_id": {
        "type": "noul",
        "instructions": "The request contains an explicit invoice ID.",
    },
    "has_return_id": {
        "type": "noul",
        "instructions": "The request contains an explicit return / RMA ID.",
    },
    "has_line_item": {
        "type": "noul",
        "instructions": (
            "The request references a specific line item (order_item_seq_id, "
            "SKU, or product_id) rather than only the header."
        ),
    },

    # ------------------------------------------------------------------
    # WRITE-PATH GATES — approval and guard-rail preconditions
    # ------------------------------------------------------------------
    "is_write_operation": {
        "type": "noul",
        "instructions": (
            "Executing this request would create, modify, cancel, or convert "
            "an ERP record (i.e. not a read-only query)."
        ),
    },
    "amount_sensitive": {
        "type": "noul",
        "instructions": (
            "The request involves a monetary amount, credit, refund, or "
            "financial commitment whose value matters for approval."
        ),
    },
    "policy_exception": {
        "type": "noul",
        "instructions": (
            "The request asks for an exception to a stated OFBiz policy "
            "(e.g. ship before picking, return beyond returnable quantity, "
            "credit above invoice value)."
        ),
    },
    "prior_failure": {
        "type": "noul",
        "instructions": (
            "The requester indicates they have already tried to resolve this "
            "and failed, or that this is a repeat issue."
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
    # ------------------------------------------------------------------
    # SCORES — must include criteria: array of 2 to 10 level descriptions
    # ------------------------------------------------------------------
    "complexity": {
        "type": "score",
        "instructions": (
            "How much analysis, planning, or multi-step reasoning does this "
            "request need?"
        ),
        "criteria": [
            "single lookup or definition",
            "needs comparison or a few steps",
            "multi-step analysis or planning",
            "needs code, design, or deep reasoning",
        ],
    },
    "urgency": {
        "type": "score",
        "instructions": (
            "How time-sensitive is the request?"
        ),
        "criteria": [
            "no deadline",
            "can wait until this week",
            "needs attention today",
            "immediate action required (financial close, payroll, outage)",
        ],
    },
    "ambiguity": {
        "type": "score",
        "instructions": (
            "How ambiguous is the request?"
        ),
        "criteria": [
            "fully specified",
            "minor detail missing but inferable",
            "key identifier or intent unclear",
            "critical identifier or intent missing",
        ],
    },
    "emotional_intensity": {
        "type": "score",
        "instructions": (
            "How emotionally charged is the language?"
        ),
        "criteria": [
            "neutral and factual",
            "slightly concerned",
            "frustrated or anxious",
            "hostile, accusatory, or threatening escalation",
        ],
    },
}

#from dataclasses import dataclass, field
#from typing import Any, Literal

#from layaclient import processRequest, choice, noul, score, probabilities

# --------------------------------------------------------------------------
# 3. Deterministic policy: compose atomic Jev answers into a route
# ---------------------------------------------------------------------
@dataclass
class RouteDecision:
    route: Literal["quote", "fulfilment", "finance", "router",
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
AMBIGUITY_CLARIFY   = 0.65     # above → ask for missing IDs
CONFIDENCE_MIN      = 0.55     # below → treat domain as unknown
HUMAN_ESCALATE      = 0.80
POLICY_EXCEPTION    = 0.70
COMPLEXITY_SUPER    = 0.55
URGENCY_URGENT      = 0.70
EMOTION_URGENT      = 0.60

_SKILL_FOR = {
    "quote":      "skills/references/05.2-quote-convert.md",
    "fulfilment": "skills/references/07-fulfilment.md",
    "finance":    "skills/references/08-invoice.md",
    "router":     "skills/SKILL.md",
}

_REQUIRED_IDS = {
    ("quote",      "read"):     "has_quote_id",
    ("quote",      "convert"):  "has_quote_id",
    ("quote",      "create"):   None,
    ("fulfilment", "read"):     "has_order_id",
    ("fulfilment", "update"):   "has_order_id",
    ("fulfilment", "create"):   "has_order_id",
    ("finance",    "read"):     "has_invoice_id",   # or has_order_id
    ("finance",    "create"):   "has_order_id",
    ("finance",    "update"):   "has_return_id",
    ("finance",    "cancel"):   "has_invoice_id",
}


def decide(user_text: str, memory_digest: str = "") -> RouteDecision:
    state = f"MEMORY:\n{memory_digest}\n\nREQUEST:\n{user_text}".strip()
    result = processRequest(state=state, questions=DOMAIN_QUESTIONS)

    domain, domain_conf = choice(result, "domain")
    action, _           = choice(result, "action_verb")

    ambiguity   = score(result, "ambiguity")
    complexity  = score(result, "complexity")
    urgency     = score(result, "urgency")
    emotion     = score(result, "emotional_intensity")

    is_write        = noul(result, "is_write_operation") > 0.5
    amount_sensitive= noul(result, "amount_sensitive")   > 0.5
    policy_exc      = noul(result, "policy_exception")   > POLICY_EXCEPTION
    prior_failure   = noul(result, "prior_failure")      > 0.75
    wants_human     = noul(result, "wants_human")        > HUMAN_ESCALATE

    # 1) Hard escalations ----------------------------------------------------
    if wants_human or policy_exc:
        return RouteDecision(
            route="escalate", level="super", priority="urgent",
            confidence=max(noul(result, "wants_human"), policy_exc),
            domain=domain,
            action=action,
            raw=result,
        )

    # 2) Ambiguity / missing required ID → clarify ----------------------------
    req_key = (domain, action)
    print(f"DEBUG: req_key={req_key}")
    req_id_q = _REQUIRED_IDS.get(req_key)
    print(f"DEBUG: req_id_q={req_id_q}")
    has_req_id = noul(result, req_id_q) > 0.5 if req_id_q else True
    print(noul(result, req_id_q))
    print(f"DEBUG: has_req_id={has_req_id}")
    print(f"DEBUG: ambiguity={ambiguity}")

    if req_id_q and not has_req_id:
        # Required ID for the identified domain/action is missing: ask for it.
        missing = [req_id_q]
        print(f"DEBUG: Clarification needed (missing id): req_id_q={req_id_q}")
        print(f"DEBUG: missing_fields={missing}")
        return RouteDecision(
            route="clarify", missing_fields=missing,
            confidence=domain_conf, domain=domain, action=action, raw=result,
        )

    if ambiguity >= AMBIGUITY_CLARIFY:
        print(f"DEBUG: Clarification needed (ambiguous): ambiguity={ambiguity}")
        # Only ask for domain/action when the model did not resolve them confidently.
        missing: list[str] = []
        if domain_conf < CONFIDENCE_MIN:
            missing.append("domain")
        if not action:
            missing.append("action_verb")
        # Domain/action already identified but request is still ambiguous:
        # ask for clarification generically (no internal domain/action keys).
        print(f"DEBUG: missing_fields={missing}")
        return RouteDecision(
            route="clarify", missing_fields=missing,
            confidence=1.0 - ambiguity, domain=domain, action=action, raw=result,
        )

    # 3) Low domain confidence → don't guess; route to router skill ---------
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(
            route="router", level="super",
            skill_file=_SKILL_FOR["router"],
            confidence=domain_conf, raw=result,
        )

    # 4) Model tier & priority ----------------------------------------------
    level = "super" if (complexity >= COMPLEXITY_SUPER or amount_sensitive) else "simple"
    priority = (
        "urgent"
        if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT)
        else "normal"
    )

    # 5) Approval gate — only writes, and only when money or retries involved
    approval_required = is_write and (amount_sensitive or prior_failure)

    return RouteDecision(
        route=domain,
        level=level,
        priority=priority,
        approval_required=approval_required,
        skill_file=_SKILL_FOR.get(domain),
        confidence=domain_conf,
        raw=result,
    )


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Cheap structural verifier for a subagent reply.
    Heavy guard-rails (R-ORD-*) are checked here, not in the LLM.
    """
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    if "intent" not in reply:
        violations.append("missing intent")
    if reply.get("intent") == "return":
        qty = reply.get("return_quantity")
        ret_qty = reply.get("returnable_quantity")
        if qty is not None and ret_qty is not None and qty > ret_qty:
            violations.append("R-ORD-004: return_quantity exceeds returnable")
    if reply.get("intent") == "invoice":
        amt = reply.get("amount")
        if isinstance(amt, (int, float)) and amt < 0:
            violations.append("R-ORD-005: negative invoice amount")
    return (len(violations) == 0), violations