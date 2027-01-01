"""Enterprise ERP assistant operations (Assistant module only).

All state is persisted inside the assistant's HANDOFF_OUTBOX volume. No other
OFBiz agent or module is modified; cross-domain work is orchestrated through
the assistant's existing /chat router and the OFBiz REST client.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from .enterprise import (
    ENTITY_ID_RE,
    build_alerts,
    build_audit,
    extract_document_fields,
    load_live_alerts,
    normalize_role,
    redact_payload,
    role_allows_domain,
    role_allows_write,
)

UTC = timezone.utc
ID_TOKEN_RE = re.compile(r"\b(?:DEMO\d{3,}|WSCO\d{3,}|GZ-[A-Z0-9-]+|CATALOG\d+|[A-Z]{2,4}-\d{3,}|\d{4}-\d{2}-\d{2})\b")
FINANCIAL_RE = re.compile(r"(?:USD|EUR|GBP|\$)\s*\d+(?:\.\d+)?|\b(?:grandTotal|invoiceTotal|amount|unitPrice|salary)\b", re.I)
PII_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b")

ALL_DOMAINS = [
    "orders", "purchaseorder", "accounting", "finance", "shipment", "fulfilment",
    "facility_inventory", "inventory", "product", "party", "marketing", "humanres",
    "content", "security", "other", "workeffort",
]

ROLE_PERMISSIONS: dict[str, dict[str, Any]] = {
    "admin": {
        "label": "Administrator", "domains": None,
        "operations": ["read", "create", "update", "approve", "delete", "bulk", "delegate", "export", "admin", "escalate"],
        "max_bulk": 100,
    },
    "manager": {
        "label": "Manager", "domains": None,
        "operations": ["read", "create", "update", "approve", "delete", "bulk", "delegate", "export", "escalate"],
        "max_bulk": 50,
    },
    "operator": {
        "label": "Operator", "domains": [d for d in ALL_DOMAINS if d != "security"],
        "operations": ["read", "create", "update", "approve", "export", "escalate"],
        "max_bulk": 25,
    },
    "viewer": {
        "label": "Viewer", "domains": [d for d in ALL_DOMAINS if d != "security"],
        "operations": ["read", "export", "escalate"], "max_bulk": 0,
    },
    "guest": {
        "label": "Guest", "domains": ["product", "content", "other"],
        "operations": ["read", "escalate"], "max_bulk": 0,
    },
}

# Role-aware predefined frequent operations (label, default query, required op, domain)
PREDEFINED_OPERATIONS: list[dict[str, Any]] = [
    {"id": "shipment_delay", "label": "Shipment Delay", "operation": "read", "domain": "shipment",
     "query": "What is the shipment delay status for order #10024? If delayed, should we cancel?"},
    {"id": "order_shipment", "label": "Order & Shipment Analysis", "operation": "read", "domain": "orders",
     "query": "Analyze demo sales order DEMO10090 and its associated shipment status and estimated delivery date."},
    {"id": "expedite", "label": "Expedite Shipment Complaint", "operation": "read", "domain": "shipment",
     "query": "I am deeply disappointed with the shipment delay for order DEMO10090. I just want to know if my replacement parts can be expedited, although if that is impossible, I might have to cancel the entire contract entirely. Please advise immediately."},
    {"id": "catalog", "label": "Product Catalog", "operation": "read", "domain": "product",
     "query": "list the product catalog for create order"},
    {"id": "create_order", "label": "Create Order", "operation": "create", "domain": "orders",
     "query": "create a sales order and list back the orders"},
    {"id": "sales_invoices", "label": "Sales Invoices", "operation": "read", "domain": "accounting",
     "query": "list sales invoices"},
    {"id": "pending_ar", "label": "Pending AR", "operation": "read", "domain": "accounting",
     "query": "Show pending accounts receivable invoices"},
    {"id": "inventory", "label": "Inventory Check", "operation": "read", "domain": "facility_inventory",
     "query": "Check inventory reservations and possible backorders"},
    {"id": "demo_parties", "label": "Demo Parties", "operation": "read", "domain": "party",
     "query": "list demo parties"},
    {"id": "purchase_request", "label": "Create Purchase Request", "operation": "create", "domain": "purchaseorder",
     "query": "Create a purchase order for supplier DemoSupplier"},
    {"id": "approve_invoice", "label": "Approve Invoice", "operation": "approve", "domain": "accounting",
     "query": "Approve sales invoice demo10001"},
    {"id": "kpi_digest", "label": "KPI Digest", "operation": "read", "domain": "assistant",
     "query": "Give me an executive KPI digest of open orders, shipments, invoices and low stock"},
]

PROMPT_LIBRARY: list[dict[str, Any]] = [
    {"id": "p_catalog", "role": "guest", "category": "Catalog", "title": "Browse product categories",
     "query": "list the product catalog for create order"},
    {"id": "p_stock", "role": "viewer", "category": "Inventory", "title": "Low-stock overview",
     "query": "Check inventory reservations and possible backorders"},
    {"id": "p_ar", "role": "operator", "category": "Finance", "title": "Pending receivables",
     "query": "Show pending accounts receivable invoices"},
    {"id": "p_order", "role": "operator", "category": "Orders", "title": "Create a sales order",
     "query": "create a sales order and list back the orders"},
    {"id": "p_approve", "role": "manager", "category": "Finance", "title": "Approve an invoice",
     "query": "Approve sales invoice demo10001"},
    {"id": "p_bulk", "role": "admin", "category": "Administration", "title": "Bulk approve invoices",
     "query": "Bulk approve sales invoices DEMO10001, DEMO10002"},
    {"id": "p_lineage", "role": "viewer", "category": "Governance", "title": "Explain data lineage",
     "query": "Explain the lineage of the sales orders you just returned"},
]

CONNECTOR_CATALOG: list[dict[str, Any]] = [
    {"id": "ofbiz_rest", "name": "Apache OFBiz REST", "category": "ERP Core", "status": "connected", "scopes": ["orders", "accounting", "product"]},
    {"id": "ofbiz_mcp", "name": "OFBiz MCP Gateway", "category": "ERP Tools", "status": "connected", "scopes": ["13 domain agents"]},
    {"id": "openobserve", "name": "OpenObserve Logs", "category": "Observability", "status": "connected", "scopes": ["ofbiz_local stream"]},
    {"id": "smtp_outbox", "name": "Handoff Email Outbox", "category": "Notifications", "status": "connected", "scopes": ["human handoff"]},
    {"id": "redis_checkpoint", "name": "Redis Session Store", "category": "Memory", "status": "connected", "scopes": ["conversation state"]},
    {"id": "qdrant_memory", "name": "Qdrant Long-Term Memory", "category": "Memory", "status": "connected", "scopes": ["semantic recall"]},
    {"id": "slack_webhook", "name": "Chat Webhook (optional)", "category": "Collaboration", "status": "available", "scopes": ["alerts"]},
]

ACCESSIBILITY_PRESETS: dict[str, dict[str, Any]] = {
    "default": {"theme": "dark", "fontScale": 1.0, "highContrast": False, "reduceMotion": False, "captions": True},
    "low_vision": {"theme": "light", "fontScale": 1.3, "highContrast": True, "reduceMotion": True, "captions": True},
    "high_contrast": {"theme": "dark", "fontScale": 1.1, "highContrast": True, "reduceMotion": True, "captions": True},
    "calm": {"theme": "dark", "fontScale": 1.0, "highContrast": False, "reduceMotion": True, "captions": True},
}

TRANSLATION_GLOSSARY: dict[str, dict[str, str]] = {
    "es": {"Hello": "Hola", "Sales Orders": "Pedidos de venta", "Shipment": "Envío", "Invoice": "Factura",
           "Inventory": "Inventario", "Status": "Estado", "Approved": "Aprobado", "Pending": "Pendiente",
           "I can help with that": "Puedo ayudar con eso", "Proactive OFBiz alert digest": "Resumen proactivo de alertas OFBiz"},
    "fr": {"Hello": "Bonjour", "Sales Orders": "Commandes de vente", "Shipment": "Expédition", "Invoice": "Facture",
           "Inventory": "Inventaire", "Status": "Statut", "Approved": "Approuvé", "Pending": "En attente",
           "I can help with that": "Je peux vous aider avec cela", "Proactive OFBiz alert digest": "Résumé proactif des alertes OFBiz"},
    "de": {"Hello": "Hallo", "Sales Orders": "Verkaufsaufträge", "Shipment": "Sendung", "Invoice": "Rechnung",
           "Inventory": "Bestand", "Status": "Status", "Approved": "Genehmigt", "Pending": "Ausstehend",
           "I can help with that": "Ich kann dabei helfen", "Proactive OFBiz alert digest": "Proaktive OFBiz-Warnübersicht"},
}


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


class JsonState:
    """Thread-safe JSON document persisted in the assistant outbox volume."""

    def __init__(self, path: Path, default: dict[str, Any]) -> None:
        self.path = Path(path)
        self.default = default
        self._lock = threading.RLock()
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                merged = dict(self.default)
                merged.update(loaded)
                return merged
        except Exception:
            pass
        return json.loads(json.dumps(self.default))

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def update(self, fn: Callable[[dict[str, Any]], Any]) -> Any:
        with self._lock:
            result = fn(self.data)
            self.save()
            return result

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return json.loads(json.dumps(self.data))


class EnterpriseOps:
    """Coordinator for all assistant-side enterprise capabilities."""

    def __init__(self, outbox: str | Path) -> None:
        self.root = Path(outbox)
        self.root.mkdir(parents=True, exist_ok=True)
        self.state = JsonState(self.root / "enterprise_state.json", {
            "alert_rules": [], "notifications": [], "schedules": [], "templates": [],
            "bulk_jobs": [], "delegations": [], "sla_cases": [], "anomalies": [],
            "connectors": CONNECTOR_CATALOG, "action_log": [], "languages": {},
            "accessibility_profiles": {}, "comparisons": [], "exports": [],
            "feedback": [], "lineage": [],
        })

    # ------------------------------------------------------------------
    # Role permissions, suggestions & guardrails
    # ------------------------------------------------------------------
    def permissions(self, role: str) -> dict[str, Any]:
        return ROLE_PERMISSIONS.get(normalize_role(role), ROLE_PERMISSIONS["viewer"])

    def can(self, role: str, operation: str, domain: str = "") -> bool:
        perm = self.permissions(role)
        if operation not in perm["operations"]:
            return False
        if domain and perm["domains"] is not None and domain not in perm["domains"]:
            return False
        return True

    def predefined_buttons(self, role: str) -> list[dict[str, Any]]:
        return [op for op in PREDEFINED_OPERATIONS
                if self.can(role, op["operation"], op["domain"])]

    def prompt_library(self, role: str) -> list[dict[str, Any]]:
        rank = {"guest": 0, "viewer": 1, "operator": 2, "manager": 3, "admin": 4}
        level = rank.get(normalize_role(role), 1)
        return [p for p in PROMPT_LIBRARY if rank.get(p["role"], 1) <= level]

    def suggestions(self, role: str, partial: str = "") -> list[str]:
        base = [op["query"] for op in self.predefined_buttons(role)]
        base += [p["query"] for p in self.prompt_library(role)]
        base += [t["query"] for t in self.state.snapshot().get("templates", [])
                 if t.get("role") in (None, "all", normalize_role(role))]
        term = (partial or "").strip().lower()
        if not term:
            return list(dict.fromkeys(base))[:8]
        return list(dict.fromkeys(q for q in base if term in q.lower()))[:8]

    def guardrails(self, reply_text: str, role: str, result: Any = None) -> list[dict[str, str]]:
        flags: list[dict[str, str]] = []
        text = str(reply_text or "")
        if FINANCIAL_RE.search(text):
            flags.append({"type": "financial", "severity": "info",
                          "message": "Financial figures are shown according to your role's data policy."})
        if PII_RE.search(text) or "***" in text:
            flags.append({"type": "pii", "severity": "warning",
                          "message": "Personal or sensitive fields are masked for this role."})
        if re.search(r"\b(cancel|delete|approve|create|update|refund)\b", text, re.I) and role_allows_write(role):
            flags.append({"type": "irreversible", "severity": "warning",
                          "message": "Write or irreversible actions require explicit confirmation before execution."})
        if not role_allows_write(role):
            flags.append({"type": "read_only", "severity": "info",
                          "message": f"Role '{role}' is read-only; write operations are blocked."})
        return flags

    def log_action(self, *, action: str, role: str, user_id: str, status: str = "success",
                   detail: str = "", request_id: str = "") -> dict[str, Any]:
        entry = {
            "id": "act_" + uuid.uuid4().hex[:10], "at": now_iso(), "action": action,
            "role": role, "user_id": user_id, "status": status, "detail": detail[:400],
            "request_id": request_id,
        }
        self.state.update(lambda d: d["action_log"].insert(0, entry) or d.__setitem__("action_log", d["action_log"][-500:]))
        return entry

    def action_log(self, role: str, limit: int = 50) -> list[dict[str, Any]]:
        if not self.can(role, "admin", "assistant") and not self.can(role, "read", "assistant"):
            return []
        return self.state.snapshot()["action_log"][:limit]

    def translate_reply(self, text: str, language: str) -> tuple[str, str]:
        """Translate common UI/business phrases while preserving OFBiz IDs verbatim."""
        lang = str(language or "en").lower().strip()
        if lang not in TRANSLATION_GLOSSARY:
            return str(text), "en"
        glossary = TRANSLATION_GLOSSARY[lang]
        tokens: dict[str, str] = {}

        def stash(m: re.Match[str]) -> str:
            key = f"@@ID{len(tokens)}@@"
            tokens[key] = m.group(0)
            return key

        safe = ID_TOKEN_RE.sub(stash, str(text))
        for src, dst in glossary.items():
            safe = re.sub(re.escape(src), dst, safe, flags=re.I)
        for key, original in tokens.items():
            safe = safe.replace(key, original)
        return safe, lang

    # ------------------------------------------------------------------
    # 4. Proactive notifications with alert rules
    # ------------------------------------------------------------------
    def add_alert_rule(self, *, name: str, category: str, severity: str, threshold: int,
                       role: str, user_id: str) -> dict[str, Any]:
        rule = {
            "id": "rule_" + uuid.uuid4().hex[:8], "name": name.strip()[:120],
            "category": category, "severity": severity if severity in ("warning", "critical", "info") else "warning",
            "threshold": max(1, int(threshold)), "enabled": True, "created_at": now_iso(),
            "owner_role": role, "owner": user_id,
        }
        self.state.update(lambda d: d["alert_rules"].insert(0, rule))
        self.log_action(action="alert_rule_create", role=role, user_id=user_id, detail=rule["name"])
        return rule

    def evaluate_alert_rules(self, alerts: list[dict[str, Any]], role: str = "system",
                             user_id: str = "assistant") -> list[dict[str, Any]]:
        rules = self.state.snapshot()["alert_rules"]
        emitted: list[dict[str, Any]] = []
        for rule in rules:
            if not rule.get("enabled"):
                continue
            matched = [a for a in alerts if a.get("category") == rule.get("category")
                       or rule.get("category") == "all"]
            if len(matched) >= rule.get("threshold", 1):
                note = {
                    "id": "notif_" + uuid.uuid4().hex[:8], "type": "alert_rule",
                    "rule_id": rule["id"], "title": f"Alert rule '{rule['name']}' matched",
                    "severity": rule["severity"], "message": f"{len(matched)} matching OFBiz record(s) detected.",
                    "records": [m.get("recordId") for m in matched[:10]],
                    "created_at": now_iso(), "read": False,
                }
                self.state.update(lambda d: d["notifications"].insert(0, note))
                emitted.append(note)
                self.log_action(action="alert_rule_fire", role=role, user_id=user_id, detail=rule["name"])
        return emitted

    def notify(self, *, title: str, message: str, kind: str = "info",
               severity: str = "info", delivery: str = "in_app", metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        note = {
            "id": "notif_" + uuid.uuid4().hex[:8], "type": kind, "title": title,
            "message": message, "severity": severity, "delivery": delivery,
            "metadata": metadata or {}, "created_at": now_iso(), "read": False,
        }
        self.state.update(lambda d: d["notifications"].insert(0, note))
        return note

    # ------------------------------------------------------------------
    # 4b. Scheduled and recurring queries with delivery options
    # ------------------------------------------------------------------
    def add_schedule(self, *, query: str, interval_minutes: int, delivery: str,
                     role: str, user_id: str) -> dict[str, Any]:
        interval = max(5, min(int(interval_minutes), 60 * 24 * 30))
        delivery = delivery if delivery in ("chat", "in_app", "outbox", "email") else "in_app"
        sched = {
            "id": "sched_" + uuid.uuid4().hex[:8], "query": query.strip()[:500],
            "interval_minutes": interval, "delivery": delivery,
            "role": normalize_role(role), "user_id": user_id,
            "active": True, "created_at": now_iso(),
            "next_run_at": (datetime.now(UTC) + timedelta(minutes=interval)).isoformat(),
            "last_run_at": None, "run_count": 0,
        }
        self.state.update(lambda d: d["schedules"].insert(0, sched))
        self.log_action(action="schedule_create", role=role, user_id=user_id, detail=f"{delivery} every {interval}m")
        return sched

    async def tick_schedules(self, *, ofbiz_client: Any, token: str | None,
                             controller: Callable[..., Awaitable[dict[str, Any]]]) -> list[dict[str, Any]]:
        now = datetime.now(UTC)
        due = [s for s in self.state.snapshot()["schedules"]
               if s.get("active") and datetime.fromisoformat(s["next_run_at"]) <= now]
        ran: list[dict[str, Any]] = []
        for s in due:
            try:
                decision = {"route": "scheduled", "domain": "assistant", "priority": "normal",
                            "action": "scheduled_query", "confidence": 1.0, "scores": {}, "missing_fields": [],
                            "needs_human": False, "sentiment": "neutral"}
                result = await controller(user_text=s["query"], decision=decision, token=token,
                                          refresh_token=None, user_id=s.get("user_id", "system"),
                                          session_id="scheduled_" + s["id"])
                reply = str(result.get("user_message") or result.get("message") or "Scheduled query completed.")[:600]
                note = self.notify(
                    title=f"Scheduled report: {s['query'][:60]}",
                    message=reply, kind="scheduled_query", delivery=s.get("delivery", "in_app"),
                    metadata={"schedule_id": s["id"], "result": result},
                )
                if s.get("delivery") == "outbox":
                    (self.root / f"schedule_{s['id']}.txt").write_text(
                        f"{now_iso()}\nQuery: {s['query']}\n{reply}\n", encoding="utf-8")
                def bump(d: dict[str, Any]) -> None:
                    for item in d["schedules"]:
                        if item["id"] == s["id"]:
                            item["last_run_at"] = now_iso()
                            item["run_count"] = item.get("run_count", 0) + 1
                            item["next_run_at"] = (datetime.now(UTC) + timedelta(minutes=item["interval_minutes"])).isoformat()
                self.state.update(bump)
                ran.append({"schedule_id": s["id"], "notification_id": note["id"], "delivery": s["delivery"]})
                self.log_action(action="schedule_run", role=s.get("role", "system"),
                                user_id=s.get("user_id", "system"), detail=s["query"][:120])
            except Exception as exc:
                self.log_action(action="schedule_error", role="system", user_id="assistant",
                                status="error", detail=str(exc)[:200])
        return ran

    # ------------------------------------------------------------------
    # 5. Conversation templates (role-aware, server-persisted)
    # ------------------------------------------------------------------
    def add_template(self, *, name: str, query: str, role: str, user_id: str,
                     description: str = "") -> dict[str, Any]:
        tpl = {
            "id": "tpl_" + uuid.uuid4().hex[:8], "name": name.strip()[:120],
            "query": query.strip()[:1000], "description": description.strip()[:240],
            "role": normalize_role(role), "owner": user_id, "created_at": now_iso(),
            "parameters": sorted(set(re.findall(r"\{\{\s*([A-Za-z][A-Za-z0-9_]*)\s*\}\}", query))),
        }
        self.state.update(lambda d: d["templates"].insert(0, tpl))
        self.log_action(action="template_create", role=role, user_id=user_id, detail=tpl["name"])
        return tpl

    def list_templates(self, role: str) -> list[dict[str, Any]]:
        rank = {"guest": 0, "viewer": 1, "operator": 2, "manager": 3, "admin": 4}
        level = rank.get(normalize_role(role), 1)
        return [t for t in self.state.snapshot()["templates"]
                if rank.get(t.get("role", "viewer"), 1) <= level]

    # ------------------------------------------------------------------
    # 6. Data lineage & explainability
    # ------------------------------------------------------------------
    def build_lineage(self, *, request_id: str, query: str, role: str,
                      domain: str, routed_to: str, decision: dict[str, Any],
                      result: Any, reply_text: str) -> dict[str, Any]:
        record_ids = list(dict.fromkeys(ID_TOKEN_RE.findall(f"{query} {reply_text}")))
        services = []
        entities = []
        if isinstance(result, dict):
            for op in result.get("ofbiz_operations") or []:
                if isinstance(op, dict) and op.get("service"):
                    services.append(str(op["service"]))
            for key in ("salesOrders", "invoices", "shipments", "products", "categories",
                        "inventoryItems", "parties", "reservations", "purchaseOrders", "rows", "list"):
                if isinstance(result.get(key), list):
                    entities.append(key)
            def walk(obj: Any) -> None:
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        if str(k).lower().endswith("id") and isinstance(v, (str, int)):
                            token = str(v)
                            if token and token not in record_ids and len(token) < 60:
                                record_ids.append(token)
                        walk(v)
                elif isinstance(obj, list):
                    for i in obj[:20]:
                        walk(i)
            walk(result)
        lineage = {
            "request_id": request_id, "at": now_iso(), "role": normalize_role(role),
            "policy": "assistant_only_routing",
            "steps": [
                {"stage": "input", "detail": "Browser → assistant /chat (authenticated OFBiz token)"},
                {"stage": "classification", "detail": f"Jev policy routed domain={domain}, priority={decision.get('priority')}, confidence={decision.get('confidence')}"},
                {"stage": "authorization", "detail": f"Role '{role}' checked against domain and operation policy"},
                {"stage": "execution", "detail": f"Assistant → {routed_to or 'local OFBiz read'}"},
                {"stage": "sources", "detail": f"OFBiz services: {', '.join(services) or 'domain bizop'} | entity sets: {', '.join(entities) or 'summary'}"},
                {"stage": "response", "detail": "Guardrails applied; structured data detached to popup; plain-English reply returned"},
            ],
            "services": list(dict.fromkeys(services)),
            "entities": list(dict.fromkeys(entities)),
            "record_ids": list(dict.fromkeys(record_ids))[:25],
            "redaction_level": "none" if role in ("admin", "manager") else "pii" if role == "operator" else "sensitive",
        }
        self.state.update(lambda d: d["lineage"].insert(0, lineage) or d.__setitem__("lineage", d["lineage"][-200:]))
        return lineage

    # ------------------------------------------------------------------
    # 7. Bulk operations with preview, limits & rollback summary
    # ------------------------------------------------------------------
    def bulk_preview(self, *, operation: str, ids: list[str], role: str, user_id: str,
                     domain: str = "orders") -> dict[str, Any]:
        perm = self.permissions(role)
        max_rows = perm["max_bulk"]
        if max_rows <= 0 or operation not in perm["operations"]:
            return {"status": "access_denied", "reason": f"Role '{role}' cannot perform bulk {operation}."}
        clean = [i.strip() for i in ids if isinstance(i, str) and i.strip()]
        if not clean:
            return {"status": "invalid", "reason": "No record IDs found for bulk preview."}
        if len(clean) > max_rows:
            return {"status": "limit_exceeded", "limit": max_rows, "requested": len(clean),
                    "reason": f"Bulk limit for role '{role}' is {max_rows} records per operation."}
        job = {
            "id": "bulk_" + uuid.uuid4().hex[:8], "operation": operation, "domain": domain,
            "record_ids": clean, "count": len(clean), "role": role, "user_id": user_id,
            "status": "preview", "created_at": now_iso(), "applied": [], "rollback_summary": None,
        }
        self.state.update(lambda d: d["bulk_jobs"].insert(0, job))
        self.log_action(action="bulk_preview", role=role, user_id=user_id,
                        detail=f"{operation} {len(clean)} {domain} records")
        return {"status": "preview", "job": job,
                "reply": f"Bulk preview: {len(clean)} {domain} record(s) would be {operation}d. "
                         f"Limit for your role: {max_rows}. Nothing has been executed yet."}

    def bulk_execute(self, *, job_id: str, controller: Callable[..., Awaitable[dict[str, Any]]],
                     role: str, user_id: str, token: str | None) -> dict[str, Any]:
        job = next((j for j in self.state.snapshot()["bulk_jobs"] if j["id"] == job_id), None)
        if not job:
            return {"status": "not_found", "reply": "Bulk job not found or expired."}
        if job["role"] != normalize_role(role) or job["status"] != "preview":
            return {"status": "access_denied", "reply": "Bulk job cannot be executed by this role or is no longer in preview."}
        applied: list[dict[str, Any]] = []
        async def run() -> None:
            decision = {"route": "bulk", "domain": job["domain"], "priority": "normal",
                        "action": job["operation"], "confidence": 1.0, "scores": {},
                        "missing_fields": [], "needs_human": False, "sentiment": "neutral"}
            for rid in job["record_ids"]:
                # Each item goes through normal assistant routing + confirmation guardrails.
                query = f"{job['operation']} {job['domain']} record {rid}"
                try:
                    res = await controller(user_text=query, decision=decision, token=token,
                                          refresh_token=None, user_id=user_id, session_id="bulk_" + job_id)
                    applied.append({"record": rid, "status": res.get("status", "submitted"),
                                    "reply": str(res.get("user_message") or res.get("message") or "")[:240]})
                except Exception as exc:
                    applied.append({"record": rid, "status": "error", "reply": str(exc)[:200]})
        asyncio.create_task(run())
        self.state.update(lambda d: [j.update({"status": "executing", "applied": applied}) for j in d["bulk_jobs"] if j["id"] == job_id])
        summary = {
            "job_id": job_id, "operation": job["operation"], "planned": len(job["record_ids"]),
            "rollback_summary": f"Each of the {len(job['record_ids'])} item(s) was routed individually; "
                                "no blanket rollback API is available. Review the assistant action log "
                                "and execute inverse operations for any applied items.",
            "applied": applied,
        }
        self.log_action(action="bulk_execute", role=role, user_id=user_id, detail=f"{job_id} ({len(job['record_ids'])} items)")
        return {"status": "executing", "summary": summary,
                "reply": f"Bulk {job['operation']} started for {len(job['record_ids'])} records under job {job_id}. "
                         f"Rollback summary: {summary['rollback_summary']}"}

    # ------------------------------------------------------------------
    # 8. Approval delegation & SLA tracking
    # ------------------------------------------------------------------
    def delegate(self, *, ticket_id: str, to_user: str, due_hours: int,
                 role: str, user_id: str) -> dict[str, Any]:
        if not self.can(role, "delegate", "assistant"):
            return {"status": "access_denied", "reply": f"Role '{role}' cannot delegate approvals."}
        record = {
            "id": "del_" + uuid.uuid4().hex[:8], "ticket_id": ticket_id,
            "delegated_to": to_user.strip()[:80], "delegated_by": user_id,
            "due_at": (datetime.now(UTC) + timedelta(hours=max(1, min(int(due_hours), 24 * 30)))).isoformat(),
            "status": "open", "created_at": now_iso(), "sla_breached": False,
        }
        self.state.update(lambda d: d["delegations"].insert(0, record))
        self.notify(title=f"Approval delegated: {ticket_id}",
                    message=f"Assigned to {record['delegated_to']}; SLA due {record['due_at'][:16].replace('T', ' ')} UTC.",
                    kind="delegation", severity="info")
        self.log_action(action="approval_delegate", role=role, user_id=user_id, detail=f"{ticket_id} -> {to_user}")
        return {"status": "success", "delegation": record,
                "reply": f"Delegated {ticket_id} to {record['delegated_to']} with an SLA of {due_hours} hour(s)."}

    def sla_status(self) -> dict[str, Any]:
        now = datetime.now(UTC)
        rows = self.state.snapshot()["delegations"]
        overdue = [r for r in rows if r["status"] != "resolved" and datetime.fromisoformat(r["due_at"]) < now]
        return {"total": len(rows), "open": sum(1 for r in rows if r["status"] != "resolved"),
                "overdue": len(overdue), "items": rows[:20]}

    # ------------------------------------------------------------------
    # 9. KPI digests, anomaly detection, comparison & lineage reports
    # ------------------------------------------------------------------
    def kpi_digest(self, alerts: list[dict[str, Any]], token: str, ofbiz_client: Any) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for a in alerts:
            counts[a["category"]] = counts.get(a["category"], 0) + 1
        lines = [
            "OFBiz operational KPI digest (grounded in live demo data):",
            f"- Shipment alerts: {counts.get('shipment', 0)}",
            f"- Accounts receivable alerts: {counts.get('accounts_receivable', 0)}",
            f"- Low-stock / ATP alerts: {counts.get('inventory', 0)}",
            "- Action: review open alerts in Enterprise Hub, then drill into individual records via chat.",
        ]
        return {"reply": "\n".join(lines), "kpis": counts, "alerts": alerts}

    def detect_anomalies(self, alerts: list[dict[str, Any]], role: str, user_id: str) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for a in alerts:
            if a.get("severity") in ("critical", "warning"):
                items.append({
                    "id": "anom_" + hashlib.sha1(a["id"].encode()).hexdigest()[:10],
                    "category": a["category"], "severity": a["severity"],
                    "title": a["title"], "detail": a["detail"], "recordId": a.get("recordId"),
                    "status": "pending_review", "created_at": now_iso(),
                    "reason": "Rule-based deviation from expected OFBiz operational state.",
                })
        def merge(d: dict[str, Any]) -> None:
            existing = {x["id"] for x in d["anomalies"]}
            for item in items:
                if item["id"] not in existing:
                    d["anomalies"].insert(0, item)
        self.state.update(merge)
        self.log_action(action="anomaly_scan", role=role, user_id=user_id, detail=f"{len(items)} candidate(s)")
        return self.state.snapshot()["anomalies"][:50]

    def review_anomaly(self, anomaly_id: str, decision: str, role: str, user_id: str) -> dict[str, Any] | None:
        if decision not in ("acknowledged", "dismissed", "escalated"):
            return None
        found: dict[str, Any] | None = None
        def upd(d: dict[str, Any]) -> None:
            nonlocal found
            for a in d["anomalies"]:
                if a["id"] == anomaly_id:
                    a["status"] = decision
                    a["reviewed_by"] = user_id
                    a["reviewed_at"] = now_iso()
                    found = a
        self.state.update(upd)
        if found:
            self.log_action(action="anomaly_review", role=role, user_id=user_id,
                            detail=f"{anomaly_id} -> {decision}")
        return found

    def comparison(self, *, left: str, right: str, role: str, user_id: str) -> dict[str, Any]:
        """Cross-entity / cross-period comparison with grounded IDs preserved."""
        left_ids = ID_TOKEN_RE.findall(left)
        right_ids = ID_TOKEN_RE.findall(right)
        item = {
            "id": "cmp_" + uuid.uuid4().hex[:8], "left": left.strip()[:300],
            "right": right.strip()[:300], "left_ids": list(dict.fromkeys(left_ids)),
            "right_ids": list(dict.fromkeys(right_ids)), "created_at": now_iso(),
            "role": normalize_role(role), "user_id": user_id,
            "summary": f"Comparison requested between '{left[:80]}' and '{right[:80]}'. "
                       "OFBiz IDs are preserved verbatim; use structured results to inspect exact fields.",
        }
        self.state.update(lambda d: d["comparisons"].insert(0, item))
        self.log_action(action="comparison", role=role, user_id=user_id, detail=item["summary"][:160])
        return item

    # ------------------------------------------------------------------
    # 10. Admin connector marketplace & export governance
    # ------------------------------------------------------------------
    def connectors(self, role: str, toggle_id: str | None = None) -> dict[str, Any]:
        if not self.can(role, "admin", "assistant"):
            return {"status": "access_denied", "reply": "Connector marketplace is available to administrators only."}
        if toggle_id:
            def upd(d: dict[str, Any]) -> None:
                for c in d["connectors"]:
                    if c["id"] == toggle_id:
                        c["status"] = "connected" if c["status"] == "available" else "available"
            self.state.update(upd)
            self.log_action(action="connector_toggle", role=role, user_id="admin", detail=toggle_id)
        return {"status": "success", "connectors": self.state.snapshot()["connectors"]}

    def governed_export(self, *, content: str, filename: str, role: str,
                        user_id: str, request_id: str, format: str = "csv") -> dict[str, Any]:
        stamp = now_iso()
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
        banner = (f"# OFBiz Assistant Governed Export | user={user_id} | role={role} | "
                  f"at={stamp} | request={request_id} | sha256={digest} | INTERNAL USE ONLY\n")
        footer = f"\n# END OF GOVERNED EXPORT — watermark {user_id}/{role}/{stamp} ({digest})\n"
        body = banner + content + footer
        record = {
            "id": "exp_" + uuid.uuid4().hex[:8], "filename": filename, "format": format,
            "user_id": user_id, "role": role, "request_id": request_id, "at": stamp,
            "sha256": digest, "watermarked": True, "bytes": len(body.encode("utf-8")),
        }
        self.state.update(lambda d: d["exports"].insert(0, record))
        self.log_action(action="governed_export", role=role, user_id=user_id,
                        detail=f"{filename} sha256={digest}")
        return {"export_record": record, "content": body}

    # ------------------------------------------------------------------
    # Command dispatcher (assistant /chat commands)
    # ------------------------------------------------------------------
    async def handle_command(
        self, *, command: str, turn: Any, role: str, token: str | None,
        ofbiz_client: Any, controller: Callable[..., Awaitable[dict[str, Any]]],
        started: float, request_id: str, audit_fn: Callable[..., dict[str, Any]],
    ) -> dict[str, Any] | None:
        user_id = turn.user_id
        msg = (turn.message or "").strip()
        base = {"decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "role": role, "audit": audit_fn(request_id, user_id, role, command, started)}

        def done(reply: str, result: dict[str, Any], **extra: Any) -> dict[str, Any]:
            self.log_action(action="command:" + command, role=role, user_id=user_id, detail=reply[:160], request_id=request_id)
            return {"reply": reply, "result": result, **base, **extra}

        if command == "capabilities":
            data = {
                "role": role, "permissions": self.permissions(role),
                "buttons": self.predefined_buttons(role),
                "prompts": self.prompt_library(role),
                "suggestions": self.suggestions(role, msg),
                "accessibility_presets": ACCESSIBILITY_PRESETS,
                "alert_rules": self.state.snapshot()["alert_rules"][:20],
                "notifications": self.state.snapshot()["notifications"][:30],
                "schedules": self.state.snapshot()["schedules"][:20],
                "templates": self.list_templates(role),
                "anomalies": self.state.snapshot()["anomalies"][:30],
                "sla": self.sla_status(),
                "exports": self.state.snapshot()["exports"][:20] if self.can(role, "admin", "assistant") else [],
                "lineage": self.state.snapshot()["lineage"][:20],
                "comparisons": self.state.snapshot()["comparisons"][:20],
                "bulk_jobs": self.state.snapshot()["bulk_jobs"][:20],
                "feedback": self.state.snapshot()["feedback"][-50:],
            }
            return done(f"Enterprise capabilities loaded for role '{role}'.",
                        {"status": "success", "command": command}, capabilities=data)

        if command == "suggestions":
            items = self.suggestions(role, msg)
            return done("Permission-aware suggestions refreshed.", {"status": "success", "items": items}, suggestions=items)

        if command == "alert_rule_create":
            parts = [p.strip() for p in msg.split("|")]
            if len(parts) < 2:
                return done("To create a rule, provide: name | category | threshold (e.g. 'Low stock | inventory | 1').",
                            {"status": "invalid"})
            rule = self.add_alert_rule(name=parts[0], category=parts[1] if len(parts) > 1 else "all",
                                       severity=parts[3] if len(parts) > 3 else "warning",
                                       threshold=int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1,
                                       role=role, user_id=user_id)
            return done(f"Alert rule '{rule['name']}' created and active.", {"status": "success", "rule": rule})

        if command == "notifications":
            notes = self.state.snapshot()["notifications"][:50]
            return done(f"You have {len([n for n in notes if not n.get('read')])} unread notification(s).",
                        {"status": "success", "count": len(notes)}, notifications=notes)

        if command == "notification_read":
            def upd(d: dict[str, Any]) -> None:
                for n in d["notifications"]:
                    if n["id"] == str(turn.action_id or ""):
                        n["read"] = True
            self.state.update(upd)
            return done("Notification marked as read.", {"status": "success"})

        if command == "schedule_create":
            parts = [p.strip() for p in msg.split("|")]
            if len(parts) < 2:
                return done("To schedule a query, provide: query | interval_minutes | delivery (chat/in_app/outbox/email).",
                            {"status": "invalid"})
            interval = int(parts[1]) if parts[1].isdigit() else 60
            sched = self.add_schedule(query=parts[0], interval_minutes=interval,
                                      delivery=parts[2] if len(parts) > 2 else "in_app",
                                      role=role, user_id=user_id)
            return done(f"Scheduled '{sched['query'][:60]}' every {sched['interval_minutes']} minute(s), delivered via {sched['delivery']}.",
                        {"status": "success", "schedule": sched})

        if command == "schedule_toggle":
            def upd(d: dict[str, Any]) -> None:
                for s in d["schedules"]:
                    if s["id"] == str(turn.action_id or ""):
                        s["active"] = not s["active"]
            self.state.update(upd)
            return done("Schedule updated.", {"status": "success"})

        if command == "template_create":
            parts = [p.strip() for p in msg.split("|")]
            if len(parts) < 2:
                return done("To save a template, provide: name | query with {{parameter}} placeholders.",
                            {"status": "invalid"})
            tpl = self.add_template(name=parts[0], query=parts[1], role=role, user_id=user_id)
            return done(f"Template '{tpl['name']}' saved for role '{tpl['role']}'.",
                        {"status": "success", "template": tpl})

        if command == "kpi_report":
            alerts = await load_live_alerts(ofbiz_client, token)
            report = self.kpi_digest(alerts, token, ofbiz_client)
            return done(report["reply"], {"status": "success", "kpis": report["kpis"]},
                        structured_data={"title": "KPI Digest", "subject": "kpis",
                                         "columns": ["category", "count"],
                                         "rows": [{"category": k, "count": v} for k, v in report["kpis"].items()],
                                         "count": len(report["kpis"])})

        if command == "anomaly_scan":
            alerts = await load_live_alerts(ofbiz_client, token)
            items = self.detect_anomalies(alerts, role, user_id)
            return done(f"Anomaly review queue: {len(items)} candidate(s) from live OFBiz data.",
                        {"status": "success", "count": len(items)},
                        structured_data={"title": "Anomaly Review Queue", "subject": "anomalies",
                                         "columns": ["id", "category", "severity", "title", "status"],
                                         "rows": [{k: a.get(k, "") for k in ("id", "category", "severity", "title", "status")} for a in items[:50]],
                                         "count": len(items[:50])})

        if command == "anomaly_review":
            item = self.review_anomaly(str(turn.action_id or ""), str(turn.user_decision or "acknowledged"), role, user_id)
            return done(f"Anomaly {turn.action_id} marked {item['status']}." if item else "Anomaly not found.",
                        {"status": "success" if item else "not_found", "anomaly": item})

        if command == "comparison":
            parts = [p.strip() for p in msg.split(" vs ")] if " vs " in msg.lower() else [msg, ""]
            item = self.comparison(left=parts[0], right=parts[1], role=role, user_id=user_id)
            return done(item["summary"], {"status": "success", "comparison": item})

        if command == "bulk_preview":
            ids = ID_TOKEN_RE.findall(msg) or [x.strip() for x in msg.split(",") if x.strip()]
            operation = "approve" if "approve" in msg.lower() else "delete" if "delete" in msg.lower() else "update"
            domain = "accounting" if "invoice" in msg.lower() else "orders"
            res = self.bulk_preview(operation=operation, ids=ids, role=role, user_id=user_id, domain=domain)
            return done(res.get("reply", "Bulk preview processed."), res, bulk=res)

        if command == "bulk_execute":
            res = self.bulk_execute(job_id=str(turn.action_id or ""), controller=controller,
                                    role=role, user_id=user_id, token=token)
            return done(res.get("reply", "Bulk operation processed."), res)

        if command == "delegate":
            parts = [p.strip() for p in msg.split("|")]
            if len(parts) < 2:
                return done("To delegate, provide: ticket_id | approver | due_hours.", {"status": "invalid"})
            res = self.delegate(ticket_id=parts[0], to_user=parts[1],
                                due_hours=int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 24,
                                role=role, user_id=user_id)
            return done(res["reply"], res)

        if command == "sla":
            status = self.sla_status()
            return done(f"SLA tracking: {status['open']} open, {status['overdue']} overdue out of {status['total']} delegation(s).",
                        {"status": "success", **status})

        if command == "connectors":
            res = self.connectors(role, toggle_id=str(turn.action_id or "") or None)
            if res.get("status") == "access_denied":
                return done(res["reply"], res)
            return done(f"{len(res['connectors'])} connector(s) available in marketplace.",
                        {"status": "success"}, connectors=res["connectors"])

        if command == "export_governed":
            record = self.governed_export(content=msg or "No content", filename=str(turn.action_id or "ofbiz-export.csv"),
                                          role=role, user_id=user_id, request_id=request_id)
            return done(f"Governed export {record['export_record']['id']} watermarked and logged (sha256={record['export_record']['sha256']}).",
                        {"status": "success", "export": record["export_record"]},
                        export_content=record["content"])

        if command == "action_log":
            entries = self.action_log(role, limit=100)
            return done(f"Assistant action log: {len(entries)} recent entries.", {"status": "success", "count": len(entries)},
                        action_log=entries,
                        structured_data={"title": "Assistant Action Log", "subject": "action_log",
                                         "columns": ["id", "at", "action", "role", "status", "detail"],
                                         "rows": [{k: e.get(k, "") for k in ("id", "at", "action", "role", "status", "detail")} for e in entries[:50]],
                                         "count": len(entries[:50])})

        if command == "accessibility_profile":
            name = (msg or "default").strip().lower()
            preset = ACCESSIBILITY_PRESETS.get(name)
            if not preset:
                return done("Available accessibility profiles: default, low_vision, high_contrast, calm.",
                            {"status": "invalid", "profiles": ACCESSIBILITY_PRESETS})
            self.state.update(lambda d: d["accessibility_profiles"].__setitem__(user_id, preset))
            return done(f"Accessibility profile '{name}' saved.", {"status": "success", "profile": preset},
                        accessibility_profile=preset)

        if command == "language":
            lang = (msg or turn.user_decision or "en").strip().lower()
            self.state.update(lambda d: d["languages"].__setitem__(user_id, lang))
            return done(f"Response language set to '{lang}'. OFBiz IDs will always be preserved verbatim.",
                        {"status": "success", "language": lang})

        if command == "lineage_explain":
            rows = self.state.snapshot()["lineage"]
            target = next((r for r in rows if r.get("request_id") == str(turn.action_id or "")), rows[0] if rows else None)
            if not target:
                return done("No lineage record is available yet. Ask a question first.", {"status": "not_found"})
            steps = "; ".join(f"{s['stage']}: {s['detail']}" for s in target["steps"])
            return done(
                f"Data lineage for request {target['request_id']}: {steps}. "
                f"Sources: {', '.join(target['services']) or 'OFBiz domain bizop'}. "
                f"Redaction level: {target['redaction_level']}.",
                {"status": "success", "lineage": target},
                lineage=target,
            )

        if command == "feedback":
            rating = str(turn.user_decision or msg or "").strip()
            comment = msg if rating.lower() in ("up", "down", "positive", "negative", "yes", "no") else ""
            record = {"id": "fb_" + uuid.uuid4().hex[:8], "at": now_iso(), "user_id": user_id,
                      "role": role, "rating": rating[:40], "comment": comment[:400], "request_id": request_id}
            self.state.update(lambda d: d["feedback"].append(record))
            self.log_action(action="feedback", role=role, user_id=user_id, detail=rating[:80], request_id=request_id)
            return done("Thank you — your feedback was recorded for quality review.", {"status": "success", "feedback": record})

        if command == "escalate":
            reason = msg or "User requested human assistance"
            ticket = {
                "ticket_id": "OFC-" + uuid.uuid4().hex[:8].upper(), "status": "open",
                "created_at": now_iso(), "user_id": user_id, "domain": "assistant",
                "priority": "high" if "urgent" in reason.lower() else "normal",
                "summary": reason[:240], "assigned_to": None,
            }
            self.state.update(lambda d: d["sla_cases"].insert(0, ticket))
            self.notify(title=f"Human handoff {ticket['ticket_id']}", message=reason[:240],
                        kind="escalation", severity=ticket["priority"])
            self.log_action(action="escalate", role=role, user_id=user_id, detail=ticket["ticket_id"])
            return done(f"Escalated to a human support agent. Ticket {ticket['ticket_id']} is open in the handoff queue.",
                        {"status": "escalated", **ticket}, ticket=ticket)

        if command == "analytics":
            entries = self.state.snapshot()["action_log"]
            by_action: dict[str, int] = {}
            for e in entries:
                by_action[e["action"]] = by_action.get(e["action"], 0) + 1
            summary = {
                "total_actions": len(entries), "by_action": by_action,
                "feedback": self.state.snapshot()["feedback"][-50:],
                "exports": self.state.snapshot()["exports"][:50],
                "openobserve_query": 'SELECT service_namespace, service_name, count(*) as c FROM "ofbiz_local" GROUP BY service_namespace, service_name',
            }
            if not self.can(role, "admin", "assistant"):
                summary.pop("exports", None)
            return done(f"Conversation analytics: {len(entries)} logged assistant actions.",
                        {"status": "success", "analytics": summary}, analytics=summary)

        return None
