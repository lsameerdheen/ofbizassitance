# systemonedecition.py
"""System One routing for the OFBiz Shipment agent.

Converts shipment domain questions into System One payloads, performs one
System One call per turn, and applies deterministic routing/guard policy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal
import re

from systemoneconnect import processRequest, choice, noul, score


DOMAIN_QUESTIONS: dict[str, Any] = {
    "domain": {
        "type": "choice",
        "instructions": "Which OFBiz Shipment flow/action does the request belong to? Choose exactly one primary domain.",
        "criteria": {
            "outbound": "Outbound shipment creation, picklist generation, picking, shipment inspection.",
            "packing": "Packaging, package content, carrier/routing, packing/shipping actions.",
            "delivery": "Delivery confirmation, inbound receipt, shipping cost/ETA estimation.",
            "router": "Cross-cutting shipment policy / guard-rail reference.",
        },
    },
    "action_verb": {
        "type": "choice",
        "instructions": "What is the primary action requested?",
        "criteria": {
            "create": "Create a new shipment/package/record.",
            "read": "Look up shipment/package/delivery status or records.",
            "pick": "Generate/progress picklist or mark picked.",
            "pack": "Pack items into packages or mark packed.",
            "ship": "Assign carrier/tracking and mark shipped.",
            "deliver": "Confirm delivery.",
            "estimate": "Estimate shipping cost / ETA.",
            "receive": "Record inbound receipt.",
            "close": "Close a shipment after delivery.",
            "archive": "Archive a closed shipment.",
            "explain": "Explain shipment policy/rules.",
            "escalate": "Hand off to a human.",
        },
    },
    "has_shipment_id": {"type": "noul", "instructions": "The request contains an explicit shipment ID."},
    "has_order_id": {"type": "noul", "instructions": "The request contains an explicit sales/order ID."},
    "has_picklist_id": {"type": "noul", "instructions": "The request contains an explicit picklist ID."},
    "has_package_id": {"type": "noul", "instructions": "The request contains an explicit package ID."},
    "has_carrier": {"type": "noul", "instructions": "The request contains an explicit carrier party/method."},
    "has_tracking": {"type": "noul", "instructions": "The request contains an explicit tracking number."},
    "is_write_operation": {"type": "noul", "instructions": "Executing this request would create/modify/cancel/ship/close/archive ERP records."},
    "policy_exception": {"type": "noul", "instructions": "The request asks for an exception to shipment policy/guard rails."},
    "physical_sensitive": {"type": "noul", "instructions": "The request involves physical warehouse/shipping actions or sensitive physical movement."},
    "prior_failure": {"type": "noul", "instructions": "The requester indicates a prior failed attempt."},
    "wants_human": {"type": "noul", "instructions": "The requester explicitly asks for a human."},
    "complexity": {"type": "score", "instructions": "How much analysis or multi-step reasoning is needed?", "criteria": ["single lookup", "few steps", "multi-step", "deep reasoning"]},
    "urgency": {"type": "score", "instructions": "How time-sensitive is the request?", "criteria": ["no deadline", "this week", "today", "immediate"]},
    "ambiguity": {"type": "score", "instructions": "How ambiguous is the request?", "criteria": ["fully specified", "minor gap", "key id/intent unclear", "critical missing"]},
    "emotional_intensity": {"type": "score", "instructions": "How emotionally charged is the language?", "criteria": ["neutral", "concerned", "frustrated", "hostile/threatening"]},
}


@dataclass
class RouteDecision:
    route: Literal["outbound", "packing", "delivery", "router", "clarify", "escalate"] = "clarify"
    level: Literal["simple", "super"] = "simple"
    priority: Literal["normal", "urgent"] = "normal"
    approval_required: bool = False
    missing_fields: list[str] = field(default_factory=list)
    skill_file: str | None = None
    confidence: float = 0.0
    domain: str | None = None
    action: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


AMBIGUITY_CLARIFY = 0.65
CONFIDENCE_MIN = 0.55
HUMAN_ESCALATE = 0.80
POLICY_EXCEPTION = 0.70
COMPLEXITY_SUPER = 0.55
URGENCY_URGENT = 0.70
EMOTION_URGENT = 0.60

_SKILL_FOR = {
    "outbound": "skills/05-outbound/05.1-shipment-create.md",
    "packing": "skills/06-packing/06.1-package-create.md",
    "delivery": "skills/07-delivery/07.1-delivery-confirm.md",
    "router": "skills/SKILL.md",
}

_CLOSURE_SKILL = {
    "close": "skills/09-closure/09.1-shipment-close.md",
    "archive": "skills/09-closure/09.2-shipment-archive.md",
}

_SHIPMENT_ID_RE = re.compile(r"\b(?:SHP-\d+|SHIP-\d+|\d{4,})\b", re.IGNORECASE)
_SHIPMENT_KEY_RE = re.compile(r"\bshipment(?:_?id)?\s*[:=#]?\s*([A-Z0-9-]+)\b", re.IGNORECASE)
_CONFIRM_RE = re.compile(r"\b(confirm|confirmed|yes|proceed|go ahead)\b", re.IGNORECASE)


def extract_shipment_id(text: str) -> str | None:
    if not text:
        return None
    # Prefer explicit key/value forms.
    m = _SHIPMENT_KEY_RE.search(text)
    if m:
        val = m.group(1).strip()
        # Avoid capturing generic words like "the"
        if val and val.lower() not in {"the", "a", "an"} and not val.lower().startswith("ship"):
            # if it's a number or SHP/SHIP token
            if val.isdigit() or val.upper().startswith(("SHP-", "SHIP-")):
                return val
    # Explicit tokens
    m2 = re.search(r"\b(SHP-\d+|SHIP-\d+)\b", text, re.IGNORECASE)
    if m2:
        return m2.group(1)
    # Generic "close/archive shipment 10000"
    m3 = re.search(r"\b(?:close|archive|confirm|deliver|pack|pick|ship)\s+shipment\s+([A-Z0-9-]+)\b", text, re.IGNORECASE)
    if m3:
        val = m3.group(1)
        if val.lower() not in {"the", "a", "an"}:
            return val
    # "shipment 10000 was..." / generic id mention
    m4 = re.search(r"\bshipment\s+(\d{4,})\b", text, re.IGNORECASE)
    if m4:
        return m4.group(1)
    return None


def closure_plan(action: str, user_text: str) -> dict[str, Any]:
    shipment_id = extract_shipment_id(user_text)
    if not shipment_id:
        return {"needs_shipment_id": True}
    tool = "close_shipment" if action == "close" else "archive_shipment"
    confirmed = bool(_CONFIRM_RE.search(user_text or ""))
    plan = {"tool": tool, "args": {"shipment_id": shipment_id}, "needs_confirmation": not confirmed}
    if confirmed:
        plan["execute"] = True
    return plan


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
    physical_sensitive = noul(result, "physical_sensitive") > 0.5
    policy_exc = noul(result, "policy_exception") > POLICY_EXCEPTION
    wants_human = noul(result, "wants_human") > HUMAN_ESCALATE
    prior_failure = noul(result, "prior_failure") > 0.75

    # 1) Hard escalations
    if wants_human or policy_exc:
        return RouteDecision(route="escalate", level="super", priority="urgent",
                             confidence=max(noul(result, "wants_human"), float(policy_exc)),
                             domain=domain, action=action, raw=result)

    # 2) Required IDs
    if domain == "outbound" and action == "create" and noul(result, "has_order_id") <= 0.5:
        return RouteDecision(route="clarify", missing_fields=["has_order_id"], confidence=domain_conf,
                             domain=domain, action=action, raw=result)

    shipment_scoped = {
        ("outbound", "pick"),
        ("packing", "pack"),
        ("packing", "ship"),
        ("delivery", "deliver"),
        ("delivery", "estimate"),
    }
    if (domain, action) in shipment_scoped and noul(result, "has_shipment_id") <= 0.5:
        return RouteDecision(route="clarify", missing_fields=["has_shipment_id"], confidence=domain_conf,
                             domain=domain, action=action, raw=result)

    if action in {"close", "archive"}:
        has_id = bool(extract_shipment_id(user_text))
        if not has_id:
            return RouteDecision(route="clarify", missing_fields=["has_shipment_id"], confidence=domain_conf,
                                 domain=domain, action=action, raw=result)
        skill = _CLOSURE_SKILL[action]
        return RouteDecision(route=domain if domain in _SKILL_FOR else "packing", level="simple",
                             priority="urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal",
                             approval_required=True, skill_file=skill, confidence=domain_conf,
                             domain=domain, action=action, raw=result)

    # 3) Ambiguity
    if ambiguity >= AMBIGUITY_CLARIFY:
        missing: list[str] = []
        if domain_conf < CONFIDENCE_MIN:
            missing.append("domain")
        if not action:
            missing.append("action_verb")
        if not missing:
            missing = ["action_verb"]
        return RouteDecision(route="clarify", missing_fields=missing, confidence=1.0 - ambiguity,
                             domain=domain, action=action, raw=result)

    # 4) Low confidence
    if domain_conf < CONFIDENCE_MIN:
        return RouteDecision(route="router", level="super", skill_file=_SKILL_FOR["router"],
                             confidence=domain_conf, domain=domain, action=action, raw=result)

    level = "super" if (complexity >= COMPLEXITY_SUPER or physical_sensitive) else "simple"
    priority = "urgent" if (urgency >= URGENCY_URGENT or emotion >= EMOTION_URGENT) else "normal"
    approval_required = is_write and (
        action in {"pick", "pack", "ship", "deliver", "receive", "close", "archive", "create", "update"}
        or prior_failure
        or physical_sensitive
    )

    return RouteDecision(route=domain if domain in _SKILL_FOR else "router", level=level, priority=priority,
                         approval_required=approval_required, skill_file=_SKILL_FOR.get(domain, _SKILL_FOR["router"]),
                         confidence=domain_conf, domain=domain, action=action, raw=result)


def _as_bool(v: Any) -> bool:
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in {"true", "1", "yes", "y"}
    return bool(v)


def verify(reply: dict[str, Any]) -> tuple[bool, list[str]]:
    """Deterministic guard-rail checks for shipment replies."""
    violations: list[str] = []
    if not isinstance(reply, dict):
        return False, ["reply is not an object"]
    intent = reply.get("intent")
    if not intent:
        violations.append("missing intent")

    status = reply.get("status")
    known_statuses = {
        "SHIPMENT_INPUT", "SHIPMENT_PICKED", "SHIPMENT_PACKED", "SHIPMENT_SHIPPED",
        "SHIPMENT_DELIVERED", "SHIPMENT_CANCELLED",
        "success", "clarification_needed", "approval_required", "error",
    }
    if status and isinstance(status, str) and status.upper().startswith("SHIPMENT_") and status not in {
        "SHIPMENT_INPUT", "SHIPMENT_PICKED", "SHIPMENT_PACKED", "SHIPMENT_SHIPPED", "SHIPMENT_DELIVERED", "SHIPMENT_CANCELLED"
    }:
        violations.append(f"unknown shipment status: {status}")

    # R-SHP-001 partial flag mandatory when items present
    items = reply.get("items")
    if isinstance(items, list) and items and "partial_shipment" not in reply:
        violations.append("R-SHP-001: partial_shipment flag is required when items are present")
    if "partial_shipment" in reply and not isinstance(reply.get("partial_shipment"), bool):
        # allow bool-like but normalize
        pass

    # R-SHP-002 shipped without tracking rejected
    tracking = reply.get("tracking_numbers")
    if status == "SHIPMENT_SHIPPED":
        has_tracking = False
        if isinstance(tracking, dict):
            has_tracking = any(str(v).strip() for v in tracking.values())
        elif isinstance(tracking, list):
            has_tracking = any(str(v).strip() for v in tracking)
        elif isinstance(tracking, str):
            has_tracking = bool(tracking.strip())
        if not has_tracking:
            violations.append("R-SHP-002: shipped shipment requires tracking number(s)")
        # F-4 expected delivery date required when ship date is provided/reported
        if reply.get("ship_date") and not reply.get("expected_delivery_date"):
            violations.append("F-4: shipped shipment requires expected_delivery_date")

    # R-SHP-003 pick quantity must reconcile
    qty = reply.get("quantity")
    qty_picked = reply.get("quantity_picked")
    if qty is not None and qty_picked is not None:
        try:
            if float(qty_picked) != float(qty):
                violations.append("R-SHP-003: quantity_picked must match quantity")
        except (TypeError, ValueError):
            pass

    # F-5 completion pct range
    pct = reply.get("picklist_completion_pct")
    if pct is not None:
        try:
            p = float(pct)
            if p < 0 or p > 100:
                violations.append("F-5: picklist_completion_pct must be between 0 and 100")
        except (TypeError, ValueError):
            violations.append("F-5: picklist_completion_pct must be numeric")

    # R-SHP-004 package content needs ids and packed <= item quantity
    if intent == "shipment_package_content":
        if not reply.get("shipment_id") or not reply.get("shipment_package_seq_id"):
            violations.append("R-SHP-004: package content requires shipment_id and shipment_package_seq_id")
        packed = reply.get("packed_quantity")
        item_qty = reply.get("item_quantity")
        if packed is not None and item_qty is not None:
            try:
                if float(packed) > float(item_qty):
                    violations.append("R-SHP-004: packed quantity exceeds item quantity")
            except (TypeError, ValueError):
                pass

    # R-SHP-005 receipt must reconcile
    if intent == "shipment_receipt":
        recon = reply.get("reconciliation")
        if isinstance(recon, dict) and recon.get("reconciled") is False:
            violations.append("R-SHP-005: receipt reconciliation failed")

    # Delivery never settles financially
    if reply.get("financial_settlement") is True or str(reply.get("financial_settlement")).lower() == "true":
        violations.append("delivery/shipment must not perform financial settlement")

    # Closure rules
    if intent == "shipment_close":
        if status != "SHIPMENT_DELIVERED" or not _as_bool(reply.get("is_closed")):
            violations.append("Clause 9.1: close requires delivered status and is_closed marker")
    if intent == "shipment_archive":
        if not _as_bool(reply.get("is_archived")):
            violations.append("Clause 9.2: archive requires is_archived marker")

    return (len(violations) == 0), violations



