"""System One decision + routing policy for OFBiz Assistant.
Uses choice/score/noul answers to determine domain, sentiment/handling, and route.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from .systemoneclient import process_request, choice, noul, score


DOMAIN_QUESTIONS: dict[str, Any] = {
    "domain": {
        "type": "choice",
        "instructions": (
            "Which OFBiz O2C domain does the request belong to? Choose exactly one primary domain."
        ),
        "criteria": {
            "quote": "Quote lifecycle: create/check/convert quote.",
            "fulfilment": "Order fulfilment: inventory, pick/pack/ship, delivery delays, order status.",
            "finance": "Invoice, AR/AP, return (RMA), credit memo, refund, payment.",
            "router": "Cross-cutting/policy/general question.",
        },
    },
    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action requested?",
        "criteria": {
            "create": "Create a new record.",
            "read": "Look up status, tracking, balance, list, or records.",
            "update": "Modify an existing record.",
            "convert": "Convert one artifact into another.",
            "cancel": "Cancel/void/reverse.",
            "escalate": "Hand off to a human.",
            "explain": "Explain a policy or situation.",
        },
    },
    "has_order_id": {"type": "noul", "instructions": "The request contains an explicit sales order ID."},
    "has_quote_id": {"type": "noul", "instructions": "The request contains an explicit quote ID."},
    "has_invoice_id": {"type": "noul", "instructions": "The request contains an explicit invoice ID."},
    "has_return_id": {"type": "noul", "instructions": "The request contains an explicit return/RMA ID."},
    "is_write_operation": {
        "type": "noul",
        "instructions": "Executing this would create/modify/cancel/convert an ERP record (not read-only).",
    },
    "amount_sensitive": {
        "type": "noul",
        "instructions": "Request involves monetary amount/credit/refund/financial commitment needing care.",
    },
    "policy_exception": {
        "type": "noul",
        "instructions": "Request asks for an exception to stated policy.",
    },
    "prior_failure": {
        "type": "noul",
        "instructions": "Requester indicates prior failed attempts or repeat issue.",
    },
    "wants_human": {
        "type": "noul",
        "instructions": "Requester explicitly asks for a human or expresses distrust of automation.",
    },
    "complexity": {
        "type": "score",
        "instructions": "How much analysis or multi-step reasoning is needed?",
        "criteria": [
            "single lookup or definition",
            "needs comparison or a few steps",
            "multi-step analysis or planning",
            "needs deep reasoning or coordination",
        ],
    },
    "urgency": {
        "type": "score",
        "instructions": "How time-sensitive is the request?",
        "criteria": [
            "no deadline",
            "can wait until this week",
            "needs attention today",
            "immediate action required",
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


AMBIGUITY_CLARIFY = 0.65
CONFIDENCE_MIN = 0.55
HUMAN_ESCALATE = 0.80
POLICY_EXCEPTION = 0.70
URGENCY_URGENT = 0.70
EMOTION_HUMAN = 0.75


@dataclass
class RouteDecision:
    route: Literal["quote", "fulfilment", "finance", "router", "clarify", "escalate"] = "clarify"
    priority: Literal["normal", "urgent"] = "normal"
    needs_human: bool = False
    missing_fields: list[str] = field(default_factory=list)
    confidence: float = 0.0
    domain: str = ""
    action: str = ""
    sentiment: dict[str, Any] = field(default_factory=dict)
    scores: dict[str, float] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)
    user_message: str = ""


_REQUIRED_IDS = {
    ("quote", "read"): "has_quote_id",
    ("quote", "convert"): "has_quote_id",
    ("fulfilment", "read"): "has_order_id",
    ("fulfilment", "update"): "has_order_id",
    ("fulfilment", "cancel"): "has_order_id",
    ("finance", "read"): None,  # may be invoice/order/list query
    ("finance", "cancel"): "has_invoice_id",
}

_MISSING_FIELD_LABELS = {
    "has_order_id": "the sales order ID (e.g. orderId)",
    "has_quote_id": "the quote ID",
    "has_invoice_id": "the invoice ID",
    "has_return_id": "the return/RMA ID",
    "domain": "which area this is about (quote, fulfilment, or finance)",
    "action_verb": "what you want to do",
}


def _clarify_message(decision: RouteDecision) -> str:
    labels = []
    for f in decision.missing_fields:
        label = _MISSING_FIELD_LABELS.get(f)
        if label:
            labels.append(label)
    if labels:
        return f"To proceed I need {', '.join(labels)}. Please provide it."
    if decision.domain and decision.action:
        return f"I understand this is a {decision.domain} request to {decision.action}, but I need more detail to proceed safely."
    return "Could you clarify what you need help with? Please include any relevant IDs (order, quote, invoice, return)."


def decide(user_text: str, memory_digest: str = "", *, ofbiz_knowledge: str = "") -> RouteDecision:
    state_parts = []
    if memory_digest:
        state_parts.append(f"MEMORY:\n{memory_digest}")
    if ofbiz_knowledge:
        state_parts.append(f"OFBIZ KNOWLEDGE:\n{ofbiz_knowledge[:4000]}")
    state_parts.append(f"REQUEST:\n{user_text}")
    state = "\n\n".join(state_parts).strip()

    result = process_request(state=state, questions=DOMAIN_QUESTIONS)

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

    sentiment = {
        "emotional_intensity": emotion,
        "wants_human": wants_human,
        "prior_failure": prior_failure,
        "policy_exception": policy_exc,
    }
    scores = {"complexity": complexity, "urgency": urgency, "ambiguity": ambiguity}

    # Controller: sentiment/human escalation path
    if wants_human or policy_exc or (emotion >= EMOTION_HUMAN and (prior_failure or amount_sensitive or is_write)):
        d = RouteDecision(
            route="escalate",
            priority="urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_HUMAN) else "normal",
            needs_human=True,
            confidence=max(domain_conf, emotion),
            domain=domain,
            action=action,
            sentiment=sentiment,
            scores=scores,
            raw=result,
        )
        d.user_message = "This request needs human handling. I am forwarding it to a support specialist."
        return d

    # Clarify when required ID missing or highly ambiguous
    req_id_q = _REQUIRED_IDS.get((domain, action))
    has_req_id = noul(result, req_id_q) > 0.5 if req_id_q else True
    if req_id_q and not has_req_id:
        d = RouteDecision(route="clarify", missing_fields=[req_id_q], confidence=domain_conf,
                          domain=domain, action=action, sentiment=sentiment, scores=scores, raw=result)
        d.user_message = _clarify_message(d)
        return d

    if ambiguity >= AMBIGUITY_CLARIFY:
        missing: list[str] = []
        if domain_conf < CONFIDENCE_MIN:
            missing.append("domain")
        if not action:
            missing.append("action_verb")
        d = RouteDecision(route="clarify", missing_fields=missing, confidence=1.0 - ambiguity,
                          domain=domain, action=action, sentiment=sentiment, scores=scores, raw=result)
        d.user_message = _clarify_message(d)
        return d

    if domain_conf < CONFIDENCE_MIN:
        domain = "router"

    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_HUMAN) else "normal"
    return RouteDecision(
        route=domain if domain in {"quote", "fulfilment", "finance", "router"} else "router",
        priority=priority,
        needs_human=False,
        confidence=domain_conf,
        domain=domain,
        action=action,
        sentiment=sentiment,
        scores=scores,
        raw=result,
    )


def verify_reply(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Cheap structural guard-rails for agent replies."""
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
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
