"""Enterprise capabilities for the self-contained OFBiz assistant module.

Covers action confirmation gates, audit/citations, role-based scoping and
redaction, proactive alerts, document field extraction, human-handoff tickets,
and feedback/usage analytics. All browser traffic still goes exclusively to
the assistant's /auth, /refresh and /chat endpoints.
"""
from __future__ import annotations

import asyncio
import json
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# 3. Role-based scoping and redaction
# ---------------------------------------------------------------------------

ROLE_POLICIES: dict[str, dict[str, Any]] = {
    "admin": {"domains": None, "writes": True, "redact": "none"},
    "manager": {"domains": None, "writes": True, "redact": "none"},
    "operator": {
        "domains": {
            "orders", "purchaseorder", "accounting", "finance", "shipment",
            "fulfilment", "facility_inventory", "inventory", "product",
            "party", "marketing", "humanres", "content", "workeffort", "other",
        },
        "writes": True,
        "redact": "pii",
    },
    "viewer": {
        "domains": {
            "orders", "purchaseorder", "accounting", "finance", "shipment",
            "fulfilment", "facility_inventory", "inventory", "product",
            "party", "marketing", "humanres", "content", "workeffort", "other",
        },
        "writes": False,
        "redact": "sensitive",
    },
    "guest": {"domains": {"product", "content", "other"}, "writes": False, "redact": "sensitive"},
}

SENSITIVE_KEYS = (
    "grandTotal", "total", "amount", "unitPrice", "price", "cost", "estimatedShipCost",
    "invoiceTotal", "balance", "salary", "rate", "paidAmount",
)
PII_KEYS = (
    "email", "emailAddress", "phone", "mobile", "telephone", "ssn", "creditCard",
    "firstName", "lastName", "birthDate", "partyIdFrom", "partyIdTo",
)


def normalize_role(role: str | None, user_id: str | None = None) -> str:
    raw = str(role or "").strip().lower()
    aliases = {"administrator": "admin", "supervisor": "manager", "read_only": "viewer", "readonly": "viewer", "public": "guest"}
    raw = aliases.get(raw, raw)
    if raw in ROLE_POLICIES:
        return raw
    uid = str(user_id or "").strip().lower()
    if uid in ("admin", "ofbiz", "system"):
        return "admin"
    return "viewer"


def role_allows_domain(role: str, domain: str) -> bool:
    allowed = ROLE_POLICIES.get(normalize_role(role), ROLE_POLICIES["viewer"])["domains"]
    return allowed is None or str(domain or "").lower() in allowed


def role_allows_write(role: str) -> bool:
    return bool(ROLE_POLICIES.get(normalize_role(role), ROLE_POLICIES["viewer"])["writes"])


def _redact_text(text: str, level: str) -> str:
    if level == "none" or not isinstance(text, str):
        return text
    out = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "***@***", text)
    out = re.sub(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b", "***-***-****", out)
    if level == "sensitive":
        out = re.sub(r"((?:USD|EUR|GBP|\$)\s*)\d+(?:\.\d+)?", r"\1***", out, flags=re.I)
        out = re.sub(r"\b((?:grandTotal|unitPrice|price|amount|cost)=)\d+(?:\.\d+)?", r"\1***", out, flags=re.I)
    return out


def redact_payload(obj: Any, level: str = "none") -> Any:
    """Mask PII and (for viewers/guests) commercial amounts recursively."""
    if level == "none":
        return obj
    if isinstance(obj, list):
        return [redact_payload(i, level) for i in obj]
    if isinstance(obj, dict):
        redacted: dict[str, Any] = {}
        for key, value in obj.items():
            k = str(key)
            if k in PII_KEYS or any(p in k.lower() for p in ("email", "phone", "ssn", "card")):
                redacted[k] = "***"
            elif level == "sensitive" and (k in SENSITIVE_KEYS or any(
                p in k.lower() for p in ("price", "total", "amount", "cost", "salary")
            )):
                redacted[k] = "***"
            else:
                redacted[k] = redact_payload(value, level)
        return redacted
    if isinstance(obj, str):
        return _redact_text(obj, level)
    return obj


# ---------------------------------------------------------------------------
# 1. Action confirmation gate (preview before execution)
# ---------------------------------------------------------------------------

DESTRUCTIVE_INTENT = re.compile(
    r"\b(cancel|delete|remove|refund|void|revoke|reject|suspend|close)\b"
    r"(?:\s+\w+){0,3}\s+"
    r"\b(orders?|shipments?|invoices?|purchase\s+orders?|contracts?|parties|products?|records?|campaigns?|reservations?|returns?)\b",
    re.I,
)
# Conditional/advice phrasing ("should be cancelled", "might have to cancel")
# is advice, not an instruction to execute a destructive write.
CONDITIONAL_CONTEXT = re.compile(
    r"\b(?:should|whether|might|would|could|recommend|not|if|to)\s+(?:\w+\s+){0,3}$",
    re.I,
)
WRITE_INTENT = re.compile(
    r"\b(create|add|new|update|modify|set|approve|confirm|place|submit|register)\b(?:\s+\w+){0,3}\s+"
    r"\b(orders?|invoices?|shipments?|purchase\s+orders?|parties|products?|records?|campaigns?|uom|reference)\b",
    re.I,
)
ENTITY_ID_RE = re.compile(
    r"\b(?:DEMO\d{3,}|WSCO\d{3,}|GZ-[A-Z0-9-]+|CATALOG\d+|[A-Z]{2,4}-\d{3,})\b"
)


class ConfirmationStore:
    """Short-lived in-memory pending actions (never persists tokens)."""

    def __init__(self, ttl_seconds: int = 900) -> None:
        self._items: dict[str, dict[str, Any]] = {}
        self._ttl = ttl_seconds
        self._lock = threading.Lock()

    def create(self, *, query: str, domain: str, decision: dict[str, Any], risk: str, fields: list[str]) -> dict[str, Any]:
        cid = "confirm_" + uuid.uuid4().hex[:12]
        now = time.time()
        title = "Confirm Destructive Action" if risk == "high" else "Confirm Write Action"
        spec = {
            "confirmation_id": cid,
            "title": title,
            "risk": risk,
            "domain": domain,
            "action": decision.get("action") or ("delete/cancel" if risk == "high" else "create/update"),
            "summary": f"Review and confirm this {domain} operation before anything is executed in OFBiz.",
            "original_query": query,
            "fields": fields,
            "confirmLabel": "Confirm & execute",
            "cancelLabel": "Discard",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        with self._lock:
            self._prune(now)
            self._items[cid] = {"spec": spec, "query": query, "domain": domain, "created": now}
        return spec

    def get(self, cid: str) -> dict[str, Any] | None:
        with self._lock:
            self._prune(time.time())
            return self._items.get(str(cid or ""))

    def pop(self, cid: str) -> dict[str, Any] | None:
        with self._lock:
            self._prune(time.time())
            return self._items.pop(str(cid or ""), None)

    def _prune(self, now: float) -> None:
        stale = [k for k, v in self._items.items() if now - v["created"] > self._ttl]
        for k in stale:
            self._items.pop(k, None)


def needs_confirmation(text: str, *, role: str, require_write_confirmation: bool) -> str | None:
    """Return 'high' for destructive intents, 'normal' for writes when opted in."""
    if not role_allows_write(role):
        return None
    match = DESTRUCTIVE_INTENT.search(text or "")
    if match and not CONDITIONAL_CONTEXT.search((text or "")[:match.start()]):
        return "high"
    if require_write_confirmation and WRITE_INTENT.search(text or ""):
        return "normal"
    return None


# ---------------------------------------------------------------------------
# 2. Audit trail & citations
# ---------------------------------------------------------------------------

def build_audit(
    *,
    request_id: str,
    user_id: str,
    role: str,
    domain: str,
    routed_to: str,
    decision: dict[str, Any],
    result: Any,
    reply_text: str,
    latency_ms: int,
    attachments: list[dict[str, Any]] | None = None,
    confirmation_id: str | None = None,
) -> dict[str, Any]:
    services: list[str] = []
    entities: list[str] = []
    evidence: list[str] = []
    if isinstance(result, dict):
        for op in result.get("ofbiz_operations") or []:
            if isinstance(op, dict) and op.get("service"):
                services.append(str(op["service"]))
        if result.get("entity"):
            entities.append(str(result["entity"]))
        for key, value in result.items():
            if key in ("salesOrders", "orderItems", "products", "categories", "invoices", "shipments",
                       "reservations", "parties", "rows", "list", "inventoryItems", "purchaseOrders"):
                if isinstance(value, list):
                    entities.append(key)
        def collect_ids(obj: Any) -> None:
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if str(k).lower().endswith("id") and isinstance(v, str) and v:
                        evidence.append(f"{k}={v}")
                    collect_ids(v)
            elif isinstance(obj, list):
                for i in obj:
                    collect_ids(i)
        collect_ids(result)
    evidence.extend(ENTITY_ID_RE.findall(reply_text or ""))
    dedup = lambda items: list(dict.fromkeys(items))
    return {
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "role": role,
        "domain": domain,
        "routed_to": routed_to,
        "priority": decision.get("priority"),
        "confidence": decision.get("confidence"),
        "policy": "assistant_only_routing",
        "services": dedup(services),
        "entities": dedup(entities),
        "evidence": dedup(evidence)[:20],
        "attachments": [{"name": a.get("name"), "type": a.get("type"), "size": a.get("size")} for a in (attachments or [])],
        "confirmation_id": confirmation_id,
        "latency_ms": latency_ms,
    }


# ---------------------------------------------------------------------------
# 5. Document understanding (client-extracted text -> structured attributes)
# ---------------------------------------------------------------------------

DOCUMENT_PATTERNS: dict[str, re.Pattern[str]] = {
    "orderId": re.compile(r"\b(?:order(?:\s*id|\s*number|\s*#)?|sales\s*order)\s*[:=#-]?\s*(DEMO\d{3,}|WSCO\d{3,}|\d{5,})\b", re.I),
    "invoiceId": re.compile(r"\b(?:invoice(?:\s*id|\s*number|\s*#)?)\s*[:=#-]?\s*([A-Za-z0-9_-]{3,})\b", re.I),
    "shipmentId": re.compile(r"\b(?:shipment(?:\s*id|\s*number|\s*#)?)\s*[:=#-]?\s*([A-Za-z0-9_-]{2,})\b", re.I),
    "productId": re.compile(r"\b(?:product(?:\s*id|\s*sku|\s*#)?)\s*[:=#-]?\s*([A-Z]{2,4}-\d{3,}[A-Z0-9-]*)\b", re.I),
    "partyId": re.compile(r"\b(?:party(?:\s*id)?|customer(?:\s*id)?)\s*[:=#-]?\s*([A-Za-z][A-Za-z0-9_-]{2,})\b", re.I),
    "quantity": re.compile(r"\b(?:qty|quantity)\s*[:=#]?\s*(\d+(?:\.\d+)?)\b", re.I),
    "unitPrice": re.compile(r"\b(?:unit\s*price|price)\s*[:=#]?\s*(?:USD\s*|\$)?(\d+(?:\.\d+)?)\b", re.I),
    "dueDate": re.compile(r"\b(?:due\s*date|delivery\s*date)\s*[:=#]?\s*(\d{4}-\d{2}-\d{2})\b", re.I),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}


def extract_document_fields(attachments: Any) -> dict[str, Any]:
    """Extract OFBiz attributes from client-uploaded document text."""
    fields: dict[str, Any] = {}
    if not isinstance(attachments, list):
        return fields
    text = "\n".join(
        str(a.get("text") or "") for a in attachments if isinstance(a, dict)
    )
    if not text.strip():
        return fields
    for key, pattern in DOCUMENT_PATTERNS.items():
        match = pattern.search(text)
        if match:
            fields[key] = match.group(1) if match.groups() else match.group(0)
    return fields


def enrich_message_with_document(message: str, fields: dict[str, Any]) -> str:
    if not fields:
        return message
    pairs = ", ".join(f"{k}={v}" for k, v in fields.items())
    return f"{message}\n[Document attributes: {pairs}]"


# ---------------------------------------------------------------------------
# 4. Proactive alerts & digests (composed from live OFBiz reads)
# ---------------------------------------------------------------------------

def build_alerts(
    *,
    shipments: list[dict[str, Any]] | None = None,
    invoices: list[dict[str, Any]] | None = None,
    inventory: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Convert OFBiz entity rows into grounded, severity-ranked alerts."""
    alerts: list[dict[str, Any]] = []
    pending = [s for s in (shipments or []) if isinstance(s, dict) and s.get("shipmentId")]
    for s in pending[:5]:
        alerts.append({
            "id": f"shipment:{s.get('shipmentId')}",
            "category": "shipment",
            "severity": "warning",
            "title": f"Shipment {s.get('shipmentId')} is {s.get('statusId') or 'pending'}",
            "detail": f"Order {s.get('primaryOrderId') or 'unknown'} | carrier {s.get('carrierPartyId') or 'unassigned'}",
            "recordId": str(s.get("shipmentId")),
            "recommended_action": "Check shipment status and estimated delivery date.",
        })
    overdue = [i for i in (invoices or []) if isinstance(i, dict) and i.get("invoiceId")]
    for inv in overdue[:5]:
        alerts.append({
            "id": f"invoice:{inv.get('invoiceId')}",
            "category": "accounts_receivable",
            "severity": "warning",
            "title": f"AR invoice {inv.get('invoiceId')} is {inv.get('statusId') or 'open'}",
            "detail": f"Due {inv.get('dueDate') or 'unspecified'} | amount {inv.get('invoiceTotal') or inv.get('amount') or 'n/a'}",
            "recordId": str(inv.get("invoiceId")),
            "recommended_action": "Review overdue accounts receivable and send a reminder.",
        })
    low = [x for x in (inventory or []) if isinstance(x, dict)
           and x.get("inventoryItemId")
           and _as_float(x.get("availableToPromiseTotal")) < 10]
    for item in low[:5]:
        alerts.append({
            "id": f"inventory:{item.get('inventoryItemId')}",
            "category": "inventory",
            "severity": "critical" if _as_float(item.get("availableToPromiseTotal")) <= 0 else "warning",
            "title": f"Low ATP stock on {item.get('productId') or item.get('inventoryItemId')}",
            "detail": f"ATP {item.get('availableToPromiseTotal')} | QOH {item.get('quantityOnHandTotal') or 'n/a'}",
            "recordId": str(item.get("inventoryItemId")),
            "recommended_action": "Review reservations and replenish stock.",
        })
    return alerts


def _as_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


async def load_live_alerts(ofbiz_client: Any, token: str | None) -> list[dict[str, Any]]:
    """Query OFBiz directly from the assistant (no browser calls to other services)."""
    async def find(entity: str, fields: dict[str, Any], size: int = 8) -> list[dict[str, Any]]:
        if not token:
            return []
        try:
            resp = await ofbiz_client.execute_service(
                "performFindList",
                {"entityName": entity, "inputFields": fields,
                 "noConditionFind": "Y" if not fields else "N", "viewSize": str(size)},
                token=token,
            )
            data = resp.get("data") or resp
            if isinstance(data, dict):
                res = data.get("result") or data
                rows = res.get("list") or res.get("rows") or []
                if isinstance(rows, list):
                    return [r for r in rows if isinstance(r, dict)]
                # OFBiz REST execute sometimes nests payload under response.data
                inner = data.get("response") or {}
                if isinstance(inner, dict):
                    rows = inner.get("list") or inner.get("rows") or []
                    if isinstance(rows, list):
                        return [r for r in rows if isinstance(r, dict)]
        except Exception:
            return []
        return []

    shipments, invoices, inventory = await asyncio.gather(
        find("Shipment", {"statusId": "SHIPMENT_INPUT"}),
        find("Invoice", {"statusId": "READY", "invoiceTypeId": "SALES_INVOICE"}),
        find("InventoryItem", {}),
    )
    return build_alerts(shipments=shipments, invoices=invoices, inventory=inventory)


def format_alerts_reply(alerts: list[dict[str, Any]]) -> str:
    if not alerts:
        return "Proactive check complete: no shipment, AR, or low-stock alerts found in current OFBiz data."
    lines = [f"Proactive OFBiz alert digest ({len(alerts)} items):"]
    for alert in alerts[:10]:
        lines.append(f"- [{alert['severity'].upper()}] {alert['title']} — {alert['detail']}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 6. Human handoff ticketing (persisted alongside existing outbox)
# ---------------------------------------------------------------------------

class TicketStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()

    def _load(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save(self, tickets: list[dict[str, Any]]) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(tickets[-200:], indent=2), encoding="utf-8")
        except Exception:
            pass

    def create(self, *, user_id: str, domain: str, priority: str, summary: str, action_id: str, outbox_path: str | None) -> dict[str, Any]:
        ticket = {
            "ticket_id": "OFC-" + uuid.uuid4().hex[:8].upper(),
            "status": "open",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "domain": domain,
            "priority": priority,
            "summary": summary,
            "action_id": action_id,
            "outbox_path": outbox_path,
            "assigned_to": None,
            "history": [{"at": datetime.now(timezone.utc).isoformat(), "event": "created", "note": "Escalated to human support"}],
        }
        with self._lock:
            tickets = self._load()
            tickets.append(ticket)
            self._save(tickets)
        return ticket

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(reversed(self._load()))

    def update(self, ticket_id: str, status: str, note: str = "") -> dict[str, Any] | None:
        if status not in ("open", "in_progress", "resolved", "closed"):
            return None
        with self._lock:
            tickets = self._load()
            for ticket in reversed(tickets):
                if ticket.get("ticket_id") == ticket_id:
                    ticket["status"] = status
                    ticket["updated_at"] = datetime.now(timezone.utc).isoformat()
                    ticket.setdefault("history", []).append(
                        {"at": ticket["updated_at"], "event": status, "note": note}
                    )
                    self._save(tickets)
                    return ticket
        return None


# ---------------------------------------------------------------------------
# 7. Feedback & usage analytics
# ---------------------------------------------------------------------------

class MetricsStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()
        self.data: dict[str, Any] = {
            "requests": 0,
            "by_domain": {},
            "by_role": {},
            "errors": 0,
            "confirmations": {"previewed": 0, "executed": 0, "discarded": 0},
            "feedback": {"positive": 0, "negative": 0, "comments": []},
            "usage": {},
            "attachments": 0,
            "last_request_at": None,
        }
        self._load()

    def _load(self) -> None:
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                for key in ("requests", "by_domain", "by_role", "errors", "confirmations", "feedback", "usage", "attachments"):
                    if key in saved:
                        self.data[key] = saved[key]
        except Exception:
            pass

    def _save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        except Exception:
            pass

    def record_request(self, *, domain: str, role: str, error: bool = False, attachments: int = 0) -> None:
        with self._lock:
            self.data["requests"] += 1
            self.data["by_domain"][domain] = self.data["by_domain"].get(domain, 0) + 1
            self.data["by_role"][role] = self.data["by_role"].get(role, 0) + 1
            if error:
                self.data["errors"] += 1
            if attachments:
                self.data["attachments"] += attachments
            self.data["last_request_at"] = datetime.now(timezone.utc).isoformat()
            self._save()

    def record_confirmation(self, outcome: str) -> None:
        with self._lock:
            if outcome in self.data["confirmations"]:
                self.data["confirmations"][outcome] += 1
                self._save()

    def record_feedback(self, rating: str, comment: str = "") -> None:
        with self._lock:
            key = "positive" if str(rating).lower() in ("up", "positive", "yes", "good", "1") else "negative"
            self.data["feedback"][key] += 1
            if comment:
                self.data["feedback"]["comments"].append({"at": datetime.now(timezone.utc).isoformat(), "rating": key, "comment": comment[:500]})
                self.data["feedback"]["comments"] = self.data["feedback"]["comments"][-50:]
            self._save()

    def record_usage(self, event: str) -> None:
        with self._lock:
            self.data["usage"][event] = self.data["usage"].get(event, 0) + 1
            self._save()

    def summary(self) -> dict[str, Any]:
        with self._lock:
            return json.loads(json.dumps(self.data))
