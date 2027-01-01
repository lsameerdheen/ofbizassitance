"""OFBiz Assistant - self-contained module.

Responsibilities:
- Auth: GenerateToken, ValidateToken, RefreshToken via /auth/ APIs; forwards to/from frontend.
- Chat: receives chat query, calls System One decision model (via systemoneclient) to determine
  domain and sentiment (choice, score, noul), uses OFBiz knowledge to improve findings,
  routes via controller, escalates to human-in-loop deepagent (email handoff) when needed.
- Manages await/next action based on user input.
"""
from __future__ import annotations

import asyncio
import json
import os
import smtplib
import time
import uuid
from datetime import datetime, timezone
from email.message import EmailMessage
import re
from pathlib import Path
from typing import Annotated, Any, Optional

from fastapi import Body, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import CONFIG
from .ofbiz_client import OFBizClient, OFBizAuthError
from .systemonedecision import decide, RouteDecision, verify_reply
from .enterprise import (
    ConfirmationStore,
    MetricsStore,
    TicketStore,
    build_audit,
    enrich_message_with_document,
    extract_document_fields,
    format_alerts_reply,
    load_live_alerts,
    needs_confirmation,
    normalize_role,
    redact_payload,
    role_allows_domain,
    role_allows_write,
)
from .enterprise_ops import EnterpriseOps, now_iso
import httpx

CONFIRMATIONS = ConfirmationStore()
TICKETS = TicketStore(Path(CONFIG.handoff_outbox) / "tickets.json")
METRICS = MetricsStore(Path(CONFIG.handoff_outbox) / "metrics.json")
OPS = EnterpriseOps(Path(CONFIG.handoff_outbox))
_ALERT_CACHE: dict[str, Any] = {}

app = FastAPI(title="OFBiz Assistant", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ofbiz_client = OFBizClient()
PENDING_ACTIONS: dict[str, dict[str, Any]] = {}


class CommonHeaders(BaseModel):
    ofbiztoken: Optional[str] = None
    refreshtoken: Optional[str] = None
    Authorization: Optional[str] = None
    authendicated: Optional[str] = None
    ofbizrole: Optional[str] = None


class Turn(BaseModel):
    message: str = ""
    user_id: str = "anonymous"
    session_id: Optional[str] = None
    action_id: Optional[str] = None
    user_decision: Optional[str] = None
    role: Optional[str] = None
    command: Optional[str] = None
    require_confirmation: bool = False
    attachments: Optional[list[dict[str, Any]]] = None
    language: Optional[str] = None
    offline: bool = False


class AuthRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None


async def GenerateToken(*, authorization: str | None = None, username: str | None = None, password: str | None = None) -> dict[str, Any]:
    """GenerateToken using OFBiz /auth/ (token) API."""
    return await ofbiz_client.generate_token(authorization=authorization, username=username, password=password)


async def ValidateToken(token: str) -> dict[str, Any]:
    """ValidateToken using OFBiz API probe."""
    return await ofbiz_client.validate_token(token)


async def RefreshToken(refresh_token: str) -> dict[str, Any]:
    """RefreshToken using OFBiz /auth/ token endpoint."""
    return await ofbiz_client.refresh_token(refresh_token)


@app.post("/auth")
async def auth(headers: Annotated[CommonHeaders, Header()]):
    """Receive /auth request from frontend, forward to OFBiz, return response to frontend."""
    if not headers.Authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        result = await GenerateToken(authorization=headers.Authorization)
        return {"response": result}
    except OFBizAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Auth forwarding failed: {e}")


@app.post("/auth/validate")
async def auth_validate(headers: Annotated[CommonHeaders, Header()]):
    token = headers.ofbiztoken or (headers.Authorization.removeprefix("Bearer ").strip() if headers.Authorization else "")
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        result = await ValidateToken(token)
        if not result.get("valid"):
            raise HTTPException(status_code=401, detail=result.get("reason", "Invalid token"))
        return {"response": result}
    except OFBizAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))


@app.post("/refresh")
async def refresh(headers: Annotated[CommonHeaders, Header()], turn: Turn | None = Body(default=None)):
    rt = headers.refreshtoken
    if not rt:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    try:
        result = await RefreshToken(rt)
        return {"response": result}
    except OFBizAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Refresh failed: {e}")


def _load_local_knowledge(user_text: str) -> str:
    """Use OFBiz knowledge to improve findings (local skill/docs context)."""
    knowledge_parts: list[str] = []
    candidates = [
        Path(CONFIG.handoff_outbox).parent.parent / "ofbiz-knowledge",
        Path(__file__).resolve().parents[1] / "ofbiz-knowledge",
        Path(__file__).resolve().parents[1] / "agents" / "orders" / "skills",
    ]
    text_l = user_text.lower()
    keywords = ["order", "shipment", "invoice", "return", "inventory", "ar", "ap", "payment", "delay", "quote", "cancel", "dispatch"]
    matched = [k for k in keywords if k in text_l]
    for base in candidates:
        if not base.exists():
            continue
        for p in list(base.rglob("*.md"))[:40]:
            try:
                name = p.name.lower()
                if any(k in name for k in matched) or p.name in ("SKILL.md", "00-overview.md"):
                    content = p.read_text(encoding="utf-8", errors="ignore")
                    if content.strip():
                        knowledge_parts.append(f"[{p.name}]\n{content[:1200]}")
            except Exception:
                continue
        if knowledge_parts:
            break
    return "\n\n".join(knowledge_parts[:3])


def _create_handoff_email(*, user_text: str, decision: RouteDecision, user_id: str, session_id: str | None) -> dict[str, Any]:
    """Create an email and forward it (human-in-the-loop escalation)."""
    action_id = f"hitl_{uuid.uuid4().hex[:10]}"
    subject = f"[OFBiz Assistant Handoff] {decision.domain or 'general'} / {decision.action or 'assist'} / priority={decision.priority}"
    body = f"""OFBiz Assistant Human-in-the-Loop Handoff

Action ID: {action_id}
Timestamp: {datetime.now(timezone.utc).isoformat()}
User: {user_id}
Session: {session_id or ''}
Route: {decision.route}
Domain: {decision.domain}
Action: {decision.action}
Priority: {decision.priority}
Confidence: {decision.confidence:.2f}
Sentiment/Scores: {json.dumps({"sentiment": decision.sentiment, "scores": decision.scores}, ensure_ascii=False)}

User query:
{user_text}

Requested next step:
- Human review required. Reply with guidance or decision.
- To continue in assistant, provide user_decision and action_id={action_id} to /chat.
"""
    msg = EmailMessage()
    msg["From"] = CONFIG.handoff_email_from
    msg["To"] = CONFIG.handoff_email_to
    msg["Subject"] = subject
    msg.set_content(body)

    outbox = Path(CONFIG.handoff_outbox)
    outbox.mkdir(parents=True, exist_ok=True)
    eml_path = outbox / f"{action_id}.eml"
    eml_path.write_text(msg.as_string(), encoding="utf-8")

    delivery: dict[str, Any] = {"method": "outbox_file", "path": str(eml_path), "to": CONFIG.handoff_email_to}
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    if smtp_host:
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER", "")
        smtp_pass = os.getenv("SMTP_PASSWORD", "")
        use_tls = os.getenv("SMTP_TLS", "true").lower() not in ("false", "0", "no")
        with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as s:
            if use_tls:
                s.starttls()
            if smtp_user:
                s.login(smtp_user, smtp_pass)
            s.send_message(msg)
        delivery = {"method": "smtp", "host": smtp_host, "to": CONFIG.handoff_email_to}

    record = {
        "action_id": action_id,
        "status": "awaiting_human_or_user",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "session_id": session_id,
        "query": user_text,
        "decision": asdict_safe(decision),
        "email": {"subject": subject, "to": CONFIG.handoff_email_to, "from": CONFIG.handoff_email_from},
        "delivery": delivery,
    }
    PENDING_ACTIONS[action_id] = record
    return record


def asdict_safe(decision: RouteDecision) -> dict[str, Any]:
    return {
        "route": decision.route,
        "domain": decision.domain,
        "action": decision.action,
        "priority": decision.priority,
        "needs_human": decision.needs_human,
        "confidence": decision.confidence,
        "sentiment": decision.sentiment,
        "scores": decision.scores,
        "missing_fields": decision.missing_fields,
    }


DOMAIN_AGENT_URLS: dict[str, str] = {
    "orders": CONFIG.agent_orders_url,
    "purchaseorder": CONFIG.agent_purchaseorder_url,
    "accounting": CONFIG.agent_accounting_url,
    "finance": CONFIG.agent_accounting_url,
    "shipment": CONFIG.agent_shipment_url,
    "fulfilment": CONFIG.agent_shipment_url,
    "facility_inventory": CONFIG.agent_facility_inventory_url,
    "inventory": CONFIG.agent_facility_inventory_url,
    "party": CONFIG.agent_party_url,
    "product": CONFIG.agent_product_url,
    "marketing": CONFIG.agent_marketing_url,
    "humanres": CONFIG.agent_humanres_url,
    "content": CONFIG.agent_content_url,
    "security": CONFIG.agent_security_url,
    "other": CONFIG.agent_other_url,
    "workeffort": CONFIG.agent_workeffort_url,
    "quote": CONFIG.agent_orders_url,
    "router": CONFIG.agent_orders_url,
}

# Explicit domain-service patterns. The assistant is the only browser-facing
# entrypoint; it resolves the target domain service from the System One
# decision plus these business-intent hints, then forwards /chat with the token.
_DOMAIN_PATTERNS: list[tuple[str, tuple[str, ...]]] = [
    # Specific domain intents first; generic entity words (party, customer, catalog)
    # are only used after stronger domain phrases have been checked.
    ("shipment", (r"\bshipments?\b", r"\bshipping\b", r"\bdispatch\b", r"\bdelivery\b", r"\bdelayed\b", r"\bdelay\b", r"\bexpedit\w*\b")),
    ("purchaseorder", (r"\bpurchase\s*orders?\b", r"\bvendor\b", r"\bsupplier\b", r"\bpo\b")),
    ("security", (r"\buser\s+logins?\b", r"\buser\s+login\b", r"\bsecurity\b", r"\bpermissions?\b", r"\broles?\b", r"\bpasswords?\b")),
    ("content", (r"\bweb\s*pages?\b", r"\bwebpage\b", r"\bcontent\b", r"\bdocuments?\b", r"\bblogs?\b", r"\bcms\b")),
    ("product", (r"\bproducts?\b", r"\bskus?\b", r"\bcatalog\b", r"\bitems?\b")),
    ("orders", (r"\bsales\s+orders?\b", r"\borders?\b", r"\bquotes?\b")),
    ("facility_inventory", (r"\binventory\b", r"\bstock\b", r"\bback\s*orders?\b", r"\breservations?\b", r"\bwarehouse\b", r"\batp\b", r"\bqoh\b")),
    ("accounting", (r"\binvoices?\b", r"\baccounts?\s+receivable\b", r"\baccounts?\s+payable\b", r"\bar\b", r"\bap\b", r"\bpayments?\b", r"\brefunds?\b", r"\bcredit\s+memo\b", r"\breturn\b", r"\brma\b")),
    ("humanres", (r"\bemployees?\b", r"\bleave\b", r"\bpayroll\b", r"\bhr\b", r"\bhuman\s+resources?\b")),
    ("workeffort", (r"\bwork\s*efforts?\b", r"\bprojects?\b", r"\btasks?\b", r"\btimesheets?\b")),
    ("marketing", (r"\bmarketing\b", r"\bcampaigns?\b", r"\bpromotions?\b", r"\bleads?\b")),
    ("party", (r"\bparties\b", r"\bparty\b", r"\bcustomers?\b", r"\bcontacts?\b")),
    ("other", (r"\bunit\s+of\s+measure\b", r"\buom\b", r"\bcurrencies?\b", r"\bgeo\b", r"\bperiods?\b")),
]


def resolve_domain_agent(user_text: str, decision: RouteDecision) -> str:
    """Resolve which domain agent service should handle this turn."""
    text = (user_text or "").lower()
    domain = (decision.domain or decision.route or "").lower()
    action = (decision.action or "").lower()

    # Shipment/delay/expedite requests with an order ID always go to shipment.
    if re.search(r"\b(shipment|shipments|shipping|dispatch|delivery|delay|delayed|expedit\w*)\b", text):
        return "shipment"

    # Else prefer an explicit domain-specific business hint (specific domains
    # like purchaseorder/product are listed before generic orders).
    for key, patterns in _DOMAIN_PATTERNS:
        if any(re.search(p, text) for p in patterns):
            return key

    mapping = {
        "fulfilment": "shipment",
        "finance": "accounting",
        "quote": "orders",
        "router": "orders",
    }
    return mapping.get(domain, domain if domain in DOMAIN_AGENT_URLS else "orders")


def _explicit_human_request(user_text: str) -> bool:
    return bool(re.search(r"\b(speak\s+to|talk\s+to|human|representative|support\s+agent|real\s+person|live\s+agent)\b", (user_text or "").lower()))


async def _route_to_domain_agent(*, domain: str, user_text: str, user_id: str, session_id: str | None, token: str | None, refresh_token: str | None) -> dict[str, Any] | None:
    """Forward chat to the mapped domain agent service. Returns None if unavailable."""
    base = DOMAIN_AGENT_URLS.get((domain or "").lower())
    if not base:
        return None
    url = base.rstrip('/') + '/chat'
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['ofbiztoken'] = token
        headers['authendicated'] = 'true'
    if refresh_token:
        headers['refreshtoken'] = refresh_token
    payload = {'user_id': user_id, 'message': user_text, 'session_id': session_id}
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code >= 400:
                return {'status': 'error', 'domain': domain, 'routed_to': url, 'http_status': resp.status_code, 'user_message': f'Domain agent ({domain}) returned HTTP {resp.status_code}: {resp.text[:500]}'}
            data = resp.json()
            if isinstance(data, dict):
                data.setdefault('domain', domain)
                data.setdefault('routed_to', url)
                data.setdefault('route', 'domain_agent')
                return data
            return {'status': 'success', 'domain': domain, 'routed_to': url, 'user_message': str(data)}
    except Exception as e:
        return {'status': 'error', 'domain': domain, 'routed_to': url, 'user_message': f'Failed to reach domain agent ({domain}): {e}'}


def _slim(obj: Any, depth: int = 0) -> Any:
    if depth > 3:
        return str(obj)[:500]
    if isinstance(obj, dict):
        keep = {
            "list", "result", "data", "statusId", "orderId", "shipmentId", "estimatedDeliveryDate",
            "estimatedShipDate", "estimatedArrivalDate", "orderDate", "invoiceId", "invoiceTypeId",
            "amount", "statusCode", "statusDescription", "errorMessage", "responseMessage",
            "productId", "quantity", "availableToPromiseTotal", "quantityOnHandTotal", "orderItemSeqId",
        }
        out: dict[str, Any] = {}
        for k, v in list(obj.items())[:25]:
            if k in keep:
                out[k] = _slim(v, depth + 1)
        if "list" in obj and isinstance(obj["list"], list):
            out["list"] = [_slim(x, depth + 1) for x in obj["list"][:5]]
        return out or {k: _slim(v, depth + 1) for k, v in list(obj.items())[:10]}
    if isinstance(obj, list):
        return [_slim(x, depth + 1) for x in obj[:5]]
    return obj


def _extract_id(text: str) -> str | None:
    import re
    for p in [r"\b(DEMO\d+)\b", r"\b([A-Z]{2,}-\d+)\b", r"order\s*#?\s*(\d+)", r"#(\d+)", r"\b(\d{4,})\b"]:
        m = re.search(p, text, flags=re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def _recommend_cancel_for_delay(order_id: str | None, lookup: dict[str, Any]) -> dict[str, Any]:
    order_rows = (((lookup.get("order_lookup") or {}).get("result") or {}).get("list") or ((lookup.get("order_lookup") or {}).get("data") or {}).get("list") or [])
    shipment_rows: list[dict[str, Any]] = []
    for s in (lookup.get("shipment_details") or []):
        rows = (((s or {}).get("result") or {}).get("list") or ((s or {}).get("data") or {}).get("list") or [])
        if isinstance(rows, list):
            shipment_rows.extend([r for r in rows if isinstance(r, dict)])
    order_status = order_rows[0].get("statusId") if isinstance(order_rows, list) and order_rows and isinstance(order_rows[0], dict) else None
    est_delivery = est_arrival = ship_status = None
    for r in shipment_rows:
        est_delivery = est_delivery or r.get("estimatedDeliveryDate") or r.get("estimatedArrivalDate")
        est_arrival = est_arrival or r.get("estimatedArrivalDate")
        ship_status = ship_status or r.get("statusId")
    if not order_rows and not shipment_rows:
        msg = (
            f"Order {order_id or '(not provided)'}: could not retrieve live order/shipment records from OFBiz with available access. "
            "To determine cancellation: compare Shipment.estimatedArrivalDate/estimatedDeliveryDate against the confirmed delivery date. "
            "If ETA is after confirmed delivery date, cancellation is recommended (subject to fulfillment status/policy)."
        )
        return {"recommend_cancel": None, "reason": "insufficient_live_data", "order_status": order_status, "shipment_status": ship_status,
                "estimated_delivery": est_delivery, "estimated_arrival": est_arrival, "recommendation_text": msg}
    if not (est_delivery or est_arrival):
        msg = (
            f"Order {order_id}: found records (orderStatus={order_status}, shipmentStatus={ship_status}) but no estimated delivery/arrival date was returned. "
            "Cannot confirm ETA is after confirmed delivery date; cancellation not recommended without that evidence. Please confirm promised delivery date and shipment ETA."
        )
        return {"recommend_cancel": False, "reason": "missing_eta", "order_status": order_status, "shipment_status": ship_status,
                "recommendation_text": msg}
    msg = (
        f"Order {order_id}: orderStatus={order_status or 'unknown'}, shipmentStatus={ship_status or 'unknown'}, estimatedArrival/Delivery={est_arrival or est_delivery}. "
        "If this ETA is after the confirmed delivery date, recommend cancellation or customer-approved late delivery. Confirm the promised delivery date to finalize the decision."
    )
    return {"recommend_cancel": None, "reason": "promised_date_not_found", "order_status": order_status, "shipment_status": ship_status,
            "estimated_delivery": est_delivery, "estimated_arrival": est_arrival, "recommendation_text": msg}


async def _handle_fulfilment(user_text: str, decision: RouteDecision, token: str | None) -> dict[str, Any]:
    order_id = _extract_id(user_text)
    result: dict[str, Any] = {"intent": "fulfilment", "domain": "fulfilment", "orderId": order_id}
    if order_id and token:
        try:
            order_resp = await ofbiz_client.execute_service("performFind", {"entityName": "OrderHeader", "inputFields": {"orderId": order_id}, "viewSize": 1}, token=token)
            result["order_lookup"] = _slim(order_resp)
        except Exception as e:
            result["order_lookup_error"] = str(e)
        try:
            ship_resp = await ofbiz_client.execute_service("performFind", {"entityName": "OrderShipment", "inputFields": {"orderId": order_id}, "viewSize": 10}, token=token)
            result["order_shipments"] = _slim(ship_resp)
            rows = (((ship_resp.get("data") or {}).get("result") or ship_resp.get("result") or {}).get("list")) or []
            if isinstance(rows, list) and rows:
                shipment_ids = [r.get("shipmentId") for r in rows if isinstance(r, dict) and r.get("shipmentId")]
                shipments = []
                for sid in shipment_ids[:5]:
                    try:
                        s = await ofbiz_client.execute_service("performFind", {"entityName": "Shipment", "inputFields": {"shipmentId": sid}, "viewSize": 1}, token=token)
                        shipments.append(_slim(s))
                    except Exception as se:
                        shipments.append({"shipmentId": sid, "error": str(se)})
                result["shipment_details"] = shipments
        except Exception as e:
            result["shipment_lookup_error"] = str(e)
    result.update(_recommend_cancel_for_delay(order_id=order_id, lookup=result))
    result["status"] = "success"
    result["user_message"] = result["recommendation_text"]
    return result


async def _handle_finance(user_text: str, decision: RouteDecision, token: str | None) -> dict[str, Any]:
    text = user_text.lower()
    result: dict[str, Any] = {"intent": "finance", "domain": "finance"}
    if not token:
        return {**result, "status": "success", "user_message": "Finance query received. Authentication token is required to query live AR/AP/invoice data from OFBiz."}
    try:
        if "pending ar" in text or "accounts receivable" in text:
            resp = await ofbiz_client.execute_service("performFind", {"entityName": "Invoice", "inputFields": {"invoiceTypeId": "SALES_INVOICE", "statusId": "INVOICE_READY"}, "viewSize": 20}, token=token)
            return {**result, "status": "success", "ar_pending": _slim(resp), "user_message": "Pending AR (sales invoices READY) retrieved."}
        if "pending ap" in text or "accounts payable" in text:
            resp = await ofbiz_client.execute_service("performFind", {"entityName": "Invoice", "inputFields": {"invoiceTypeId": "PURCHASE_INVOICE", "statusId": "INVOICE_READY"}, "viewSize": 20}, token=token)
            return {**result, "status": "success", "ap_pending": _slim(resp), "user_message": "Pending AP (purchase invoices READY) retrieved."}
        inv_id = _extract_id(user_text)
        if "invoice" in text and inv_id:
            resp = await ofbiz_client.execute_service("performFind", {"entityName": "Invoice", "inputFields": {"invoiceId": inv_id}, "viewSize": 5}, token=token)
            return {**result, "status": "success", "invoice": _slim(resp), "user_message": f"Invoice {inv_id} lookup completed."}
    except Exception as e:
        return {**result, "status": "error", "user_message": f"Finance lookup failed: {e}"}
    return {**result, "status": "success", "user_message": "Finance request understood. Please specify invoice ID, or ask for pending AR/AP."}


async def _handle_inventory(user_text: str, decision: RouteDecision, token: str | None) -> dict[str, Any]:
    result = {"intent": "inventory", "domain": "fulfilment"}
    if not token:
        return {**result, "status": "success", "user_message": "Inventory check requires an authenticated OFBiz token."}
    try:
        resp = await ofbiz_client.execute_service("performFind", {"entityName": "OrderItemShipGrpInvRes", "inputFields": {}, "viewSize": 20}, token=token)
        return {**result, "status": "success", "reservations": _slim(resp),
                "user_message": "Inventory reservations/backorder candidates retrieved (OrderItemShipGrpInvRes). Review items with insufficient ATP/QOH to raise backorders."}
    except Exception as e:
        return {**result, "status": "error", "user_message": f"Inventory check failed: {e}"}


async def _handle_shipment_delays_today(user_text: str, decision: RouteDecision, token: str | None) -> dict[str, Any]:
    result = {"intent": "shipment_delays", "domain": "fulfilment"}
    if not token:
        return {**result, "status": "success", "user_message": "Shipment delay check requires an authenticated OFBiz token."}
    try:
        resp = await ofbiz_client.execute_service("performFind", {"entityName": "Shipment", "inputFields": {}, "viewSize": 50}, token=token)
        return {**result, "status": "success", "shipments": _slim(resp),
                "user_message": "Shipments retrieved. Filter by today's estimatedShipDate/estimatedArrivalDate and delayed status to identify dispatch delays."}
    except Exception as e:
        return {**result, "status": "error", "user_message": f"Shipment delay lookup failed: {e}"}


async def controller(*, user_text: str, decision: RouteDecision, token: str | None, refresh_token: str | None = None, user_id: str, session_id: str | None) -> dict[str, Any]:
    """Route through the assistant to the target domain agent service.

    Emotional/urgent business requests (e.g. an angry shipment-delay complaint
    mentioning refund/cancellation) are still forwarded to the relevant domain
    agent with urgent priority; explicit human requests create a handoff.
    """
    # Explicit human-in-the-loop request: create an email handoff.
    if (decision.route == "escalate" or decision.needs_human) and _explicit_human_request(user_text):
        handoff = _create_handoff_email(user_text=user_text, decision=decision, user_id=user_id, session_id=session_id)
        return {
            "status": "escalated",
            "route": "human_handoff",
            "domain": decision.domain,
            "action": decision.action,
            "priority": decision.priority,
            "action_id": handoff["action_id"],
            "awaiting": "human_or_user",
            "user_message": (
                "I detected an explicit request for human handling. "
                f"An email handoff was created and forwarded to {handoff['delivery'].get('to')}. "
                f"Action ID: {handoff['action_id']}. Reply with more info or a decision and include action_id to continue."
            ),
            "handoff": {"action_id": handoff["action_id"], "delivery": handoff["delivery"], "subject": handoff["email"]["subject"]},
            "decision": asdict_safe(decision),
        }

    # Forward every business request to the resolved domain service; the domain
    # agent owns its own clarification and business validation.
    domain = resolve_domain_agent(user_text, decision)
    agent_reply = await _route_to_domain_agent(domain=domain, user_text=user_text, user_id=user_id, session_id=session_id, token=token, refresh_token=refresh_token)
    emotional = float((decision.sentiment or {}).get("emotional_intensity") or 0.0)
    urgent = (
        decision.priority == "urgent"
        or decision.route == "escalate"
        or decision.needs_human
        or emotional >= 0.6
        or bool(re.search(r"\b(disappointed|angry|unacceptable|urgent|immediately|asap)\b", (user_text or "").lower()))
    )
    if agent_reply is not None:
        err = str(agent_reply.get("user_message") or agent_reply.get("reply") or "")
        if agent_reply.get("status") == "error" and ("Failed to reach domain agent" in err or "returned HTTP 5" in err):
            pass
        else:
            ok, violations = verify_reply(agent_reply)
            if not ok:
                agent_reply = {"status": "error", "violations": violations, "user_message": "Reply failed guard-rail check.", "raw_reply": agent_reply}
            agent_reply.setdefault("route", "domain_agent")
            agent_reply["domain"] = domain
            agent_reply["routed_domain"] = domain
            agent_reply["routed_to"] = DOMAIN_AGENT_URLS.get(domain) + "/chat"
            agent_reply["priority"] = "urgent" if urgent else decision.priority
            agent_reply.setdefault("action", decision.action)
            agent_reply["decision"] = asdict_safe(decision)
            if urgent and decision.route == "escalate":
                agent_reply["sentiment_escalation"] = "urgent_business_request_routed_to_domain_agent"
            return agent_reply

    # Fallback local handling (used only when the domain agent is unreachable)
    text = user_text.lower()
    if "back order" in text or "backorder" in text or ("inventory" in text and "check" in text):
        reply = await _handle_inventory(user_text, decision, token)
    elif "pending ar" in text or "pending ap" in text or "accounts receivable" in text or "accounts payable" in text:
        reply = await _handle_finance(user_text, decision, token)
    elif "shipment delay" in text or ("dispatch" in text and "today" in text) or "today's dispatch" in text or ("delay" in text and "today" in text):
        reply = await _handle_shipment_delays_today(user_text, decision, token)
    elif decision.domain == "finance" or "invoice" in text or "return" in text or "refund" in text:
        reply = await _handle_finance(user_text, decision, token)
    elif decision.domain in ("fulfilment", "quote") or "order" in text or "shipment" in text:
        reply = await _handle_fulfilment(user_text, decision, token)
    else:
        reply = {"status": "success", "route": decision.route, "domain": decision.domain, "action": decision.action,
                 "user_message": "I can assist with OFBiz tasks. Please provide the relevant ID and what you need."}
    ok, violations = verify_reply(reply)
    if not ok:
        reply = {"status": "error", "violations": violations, "user_message": "Reply failed guard-rail check.", "raw_reply": reply}
    reply.setdefault("route", "local_fallback")
    reply.setdefault("domain", decision.domain)
    reply["routed_domain"] = domain
    reply["routed_to"] = DOMAIN_AGENT_URLS.get(domain) + "/chat"
    reply["priority"] = "urgent" if urgent else decision.priority
    reply.setdefault("action", decision.action)
    reply.setdefault("decision", asdict_safe(decision))
    if agent_reply is not None:
        reply["domain_agent_error"] = agent_reply.get("user_message")
    return reply


def _safe_decide(user_text: str, memory_digest: str = "", ofbiz_knowledge: str = "") -> RouteDecision:
    """Call decision model; fall back to deterministic heuristic if System One unavailable."""
    try:
        return decide(user_text, memory_digest=memory_digest, ofbiz_knowledge=ofbiz_knowledge)
    except Exception as e:
        text = user_text.lower()

        def _has(*patterns: str) -> bool:
            return any(re.search(p, text) for p in patterns)

        # Match whole words so short tokens like "ar"/"ap" don't match "parts"/"disappointed".
        finance_hit = _has(r"\binvoices?\b", r"\bpayments?\b", r"\bars?\b", r"\baps?\b", r"\brefunds?\b", r"\breturns?\b", r"\bcredit\b", r"\breceivables?\b", r"\bpayables?\b")
        fulfilment_hit = _has(r"\borders?\b", r"\bshipments?\b", r"\bshipping\b", r"\bdelivery\b", r"\bdispatch\b", r"\binventory\b", r"\bback\s*orders?\b", r"\bstock\b", r"\bwarehouse\b", r"\bexpedite\w*\b", r"\breplacement\b")
        quote_hit = _has(r"\bquotes?\b")
        if fulfilment_hit and not _has(r"\bars?\b", r"\baps?\b", r"\binvoices?\b", r"\bpayments?\b", r"\breceivables?\b", r"\bpayables?\b"):
            domain = "fulfilment"
        elif finance_hit:
            domain = "finance"
        elif quote_hit:
            domain = "quote"
        else:
            domain = "fulfilment"
        action = "cancel" if _has(r"\bcancel\w*\b") else "read"
        wants_human = _has(r"\bhuman\b", r"\bspeak to\b", r"\brepresentative\b", r"\blive agent\b")
        angry = _has(r"\bdisappointed\b", r"\bangry\b", r"\bunacceptable\b", r"\bimmediately\b", r"\bcomplaint\b")
        needs_human = wants_human
        d = RouteDecision(route="escalate" if needs_human else domain, priority="urgent" if angry else "normal",
                          needs_human=needs_human, confidence=0.4, domain=domain, action=action,
                          sentiment={"emotional_intensity": 0.8 if angry else 0.2, "wants_human": wants_human, "fallback": True, "error": str(e)},
                          scores={"complexity": 0.4, "urgency": 0.8 if angry else 0.2, "ambiguity": 0.2}, raw={"fallback": True, "error": str(e)})
        if needs_human:
            d.user_message = "This request needs human handling."
        return d


# ---------------------------------------------------------------------------
# Structured conversation UI metadata (assistant module only).
# Domain agents remain untouched: the assistant normalizes their existing
# business-operation payloads into a table spec and a structured attribute form
# spec consumed by the front end (popup table with filters/pagination, and
# "fill attributes -> submit and say done" form).
# ---------------------------------------------------------------------------

_STRUCTURED_KEYS: tuple[str, ...] = (
    "salesOrders", "orderList", "products", "categories", "orderItems",
    "invoices", "shipments", "reservations", "parties", "rows", "list",
    "inventoryItems", "purchaseOrders", "workEfforts",
)
_STRUCTURED_TITLES: dict[str, str] = {
    "salesOrders": "Sales Orders",
    "orderList": "Sales Orders",
    "products": "Product Catalog - Products",
    "categories": "Product Categories",
    "orderItems": "Order Items",
    "invoices": "Invoices",
    "shipments": "Shipments",
    "reservations": "Inventory Reservations",
    "parties": "Parties / Customers",
    "inventoryItems": "Inventory Stock",
    "purchaseOrders": "Purchase Orders",
    "workEfforts": "Work Efforts",
}
_ENTITY_TITLES: dict[str, str] = {
    "invoice": "Invoices", "sales_invoice": "Sales Invoices",
    "shipment": "Shipments", "order": "Orders", "product": "Products",
    "inventoryitem": "Inventory Stock", "party": "Parties / Customers",
    "orderitem": "Order Items", "workeffort": "Work Efforts",
}
_FORM_FIELD_LABELS: dict[str, str] = {
    "uomId": "Unit of Measure ID (uomId)",
    "orderId": "Order ID (orderId)",
    "invoiceId": "Invoice ID (invoiceId)",
    "productId": "Product ID (productId)",
    "partyId": "Party ID (partyId)",
    "shipmentId": "Shipment ID (shipmentId)",
    "quantity": "Quantity",
    "shipment_area": "Shipment Area",
    "request_details": "Additional Details",
}
_DOMAIN_ID_FIELD: dict[str, str] = {
    "orders": "orderId", "shipment": "orderId", "fulfilment": "orderId",
    "purchaseorder": "orderId", "accounting": "invoiceId", "finance": "invoiceId",
    "product": "productId", "party": "partyId", "facility_inventory": "productId",
    "other": "uomId",
}
_CLARIFICATION_FORMS: tuple[tuple[str, str, list[dict[str, Any]]], ...] = (
    (
        r"which\s+shipment\s+area",
        "Clarify Shipment Area",
        [{"name": "shipment_area", "label": "Shipment Area", "options": ["outbound/picking", "packing/carrier", "delivery/receipt"]},
         {"name": "orderId", "label": "Order ID (orderId)"}],
    ),
    (
        r"unit[- ]of[- ]measure\s+id|\(uomid\)",
        "Create Reference Data - Unit of Measure",
        [{"name": "uomId", "label": "Unit of Measure ID (uomId)"},
         {"name": "description", "label": "Description", "required": False}],
    ),
    (
        r"please\s+provide\s+the\s+relevant\s+id",
        "Provide Requested Identifier",
        [{"name": "recordId", "label": "Record ID"},
         {"name": "request_details", "label": "What would you like to do?"}],
    ),
)


def _scalar_cell(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except Exception:
        return str(value)


def _table_row(row: Any) -> dict[str, Any] | None:
    if not isinstance(row, dict):
        return None
    out = {str(k): _scalar_cell(v) for k, v in row.items()
           if k not in ("createdStamp", "createdTxStamp", "lastUpdatedStamp", "lastUpdatedTxStamp")}
    return out or None


def extract_structured_data(result: Any) -> dict[str, Any] | None:
    """Find the primary structured dataset in an assistant/domain result payload."""
    if not isinstance(result, dict):
        return None

    containers = [result]
    nested = result.get("result")
    if isinstance(nested, dict):
        containers.append(nested)
        deeper = nested.get("result")
        if isinstance(deeper, dict):
            containers.append(deeper)

    for container in containers:
        if isinstance(container.get("structured_data"), dict) and container["structured_data"].get("rows"):
            return container["structured_data"]

    best: tuple[int, str, list[dict[str, Any]], str] | None = None
    for container in containers:
        for key in _STRUCTURED_KEYS:
            raw = container.get(key)
            if not isinstance(raw, list):
                continue
            rows = [r for r in (_table_row(item) for item in raw) if r]
            if not rows:
                continue
            context = str(container.get("entity") or container.get("intent") or result.get("domain") or "")
            if best is None or len(rows) > best[0]:
                best = (len(rows), key, rows, context)
    if best is None:
        return None

    _, key, rows, context = best
    columns: list[str] = []
    for row in rows[:20]:
        for col in row:
            if col not in columns:
                columns.append(col)
    title = _STRUCTURED_TITLES.get(key)
    if not title:
        title = _ENTITY_TITLES.get(context.lower()) or (key.replace("_", " ").title() if key != "rows" else "OFBiz Records")
    return {
        "title": title,
        "subject": key,
        "sourceKey": key,
        "columns": columns,
        "rows": rows[:100],
        "count": len(rows),
    }


_STRUCTURED_REPLY_PATTERNS = (
    re.compile(r"\brecords?\s*\(\d+\s+shown\)", re.I),
    re.compile(r"\b\d+\s+(?:OFBiz\s+\w+\s+)?records?\s+shown\b", re.I),
    re.compile(r"^\s*[-*]\s+(?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id)\s*[:=]", re.M),
    re.compile(r"(?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id)\s*=\s*[^\s,;]+(?:\s*[,;]\s*[A-Za-z][A-Za-z0-9_]*\s*=)+"),
    re.compile(r"[A-Za-z0-9_-]+\s*=\s*[^;\n]+(?:\s*;\s*[A-Za-z0-9_-]+\s*=\s*[^;\n]+)+"),
    re.compile(r"^\s*[\{\[]\s*[\"']", re.M),
)
_CAMEL_FIELD = re.compile(r"(?:^|[\s\-•])((?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id))\s*[=:]")
_LISTED_RECORDS = re.compile(r"^\s*\*\s+[A-Za-z0-9_-]+\s+[-–]\s+", re.M)


def is_structured_reply(text: Any) -> bool:
    """Detect raw record dumps / field=value payloads, keeping narrative prose in chat."""
    value = str(text or "").strip()
    if not value:
        return False
    camel_fields = {m.group(1) for m in _CAMEL_FIELD.finditer(value)}
    if len(camel_fields) >= 2 or len(_LISTED_RECORDS.findall(value)) >= 2:
        return True
    return any(pattern.search(value) for pattern in _STRUCTURED_REPLY_PATTERNS)


def plain_chat_reply(reply_text: Any, dataset: dict[str, Any] | None) -> str:
    """Keep chat plain English; structured records belong only in the Data Explorer popup."""
    text = str(reply_text or "").strip()
    if not is_structured_reply(text):
        return text
    if dataset:
        title = str(dataset.get("title") or "Records")
        count = int(dataset.get("count") or len(dataset.get("rows") or []))
        noun = "record" if count == 1 else "records"
        return f"I found {count} {noun} for {title}. The complete records are available in the Structured Results explorer."
    return "Structured records are shown in the Data Explorer; ask a question for a plain-English summary."


def _humanize_field(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name).replace("_", " ").strip().title()


def _form_field(name: str, **extra: Any) -> dict[str, Any]:
    clean = str(name or "").strip()
    label = extra.pop("label", None) or _FORM_FIELD_LABELS.get(clean) or _humanize_field(clean)
    field = {
        "name": clean,
        "label": label,
        "required": extra.pop("required", True),
        "type": extra.pop("type", "number" if re.search(r"qty|quantity|amount|price|count", clean, re.I) else "text"),
        "placeholder": extra.pop("placeholder", f"Enter {label}"),
    }
    field.update(extra)
    return field


def extract_form_spec(result: Any, decision: RouteDecision, reply_text: str) -> dict[str, Any] | None:
    """Build a structured attribute form specification when the assistant needs values."""
    for container in (result, result.get("result") if isinstance(result, dict) else None):
        if isinstance(container, dict) and isinstance(container.get("form_spec"), dict) and container["form_spec"].get("fields"):
            return container["form_spec"]

    text = (reply_text or "").strip()
    lower = text.lower()
    fields: list[dict[str, Any]] = []
    seen: set[str] = set()
    title = "Provide Requested Details"

    def add(field: dict[str, Any]) -> None:
        key = field["name"].lower()
        if key not in seen:
            seen.add(key)
            fields.append(field)

    for pattern, form_title, template in _CLARIFICATION_FORMS:
        if re.search(pattern, lower):
            title = form_title
            for item in template:
                add(_form_field(**item))
            break

    for missing in (getattr(decision, "missing_fields", None) or []):
        if isinstance(missing, dict):
            add(_form_field(**missing))
            continue
        phrase = str(missing).strip()
        if not phrase:
            continue
        id_match = re.search(r"\b([A-Za-z][A-Za-z0-9_]*id)\b", phrase, re.IGNORECASE) or re.search(
            r"\b([A-Za-z]+)\s+id\b", phrase, re.IGNORECASE
        )
        if id_match:
            base = re.sub(r"_?id$", "", id_match.group(1), flags=re.IGNORECASE)
            if base:
                add(_form_field(base + "Id"))
        elif phrase.lower() in ("domain", "action_verb"):
            add(_form_field("request_details", label="What would you like to do?"))
        else:
            add(_form_field("request_details", label=phrase if "?" in phrase else _humanize_field(phrase)))

    # Explicit camelCase attribute names in parentheses, e.g. "need the uomId".
    if not fields and re.search(r"\b(need|provide|specify|required|missing)\b", lower):
        for token in re.findall(r"\(([A-Za-z][A-Za-z0-9_]{2,})\)", text):
            if token.lower().endswith(("id", "name", "code", "date", "qty", "quantity", "type")):
                add(_form_field(token))
        if not fields:
            default_key = _DOMAIN_ID_FIELD.get((decision.domain or "").lower(), "recordId")
            if re.search(r"\b(id|identifier)\b", lower):
                add(_form_field(default_key))
            elif re.search(r"\b(detail|information|clarif|specify|which)\b", lower):
                add(_form_field("request_details", label="Requested Details"))

    if not fields:
        return None
    return {
        "title": title,
        "fields": fields[:8],
        "submitLabel": "Submit and say done",
        "messagePrefix": "Done. Here are the requested values:",
    }


def _command_audit(request_id: str, user_id: str, role: str, command: str, started: float) -> dict[str, Any]:
    return build_audit(
        request_id=request_id, user_id=user_id, role=role, domain="assistant",
        routed_to="assistant:" + command,
        decision={"priority": "normal", "confidence": 1.0},
        result={"status": "success", "command": command},
        reply_text=command, latency_ms=int((time.perf_counter() - started) * 1000),
    )


def _decorate_response(
    payload: dict[str, Any], *, role: str, user_id: str, query: str,
    decision: Any, result: Any, reply_text: str, request_id: str,
    routed_to: str = "", started: float = 0.0, language: str | None = None,
) -> dict[str, Any]:
    """Attach assistant-only enterprise metadata without exposing raw payloads in chat."""
    dataset = payload.get("structured_data") or extract_structured_data(result)
    if dataset:
        payload["structured_data"] = dataset
        payload["reply"] = plain_chat_reply(payload.get("reply"), dataset)
    reply_str = str(payload.get("reply") or reply_text or "")
    d_dict = decision if isinstance(decision, dict) else asdict_safe(decision)
    payload.setdefault("role", role)
    payload.setdefault("guardrails", OPS.guardrails(reply_str, role, result))
    payload.setdefault("suggestions", OPS.suggestions(role, ""))
    payload.setdefault("permissions", {
        "operations": OPS.permissions(role)["operations"],
        "max_bulk": OPS.permissions(role)["max_bulk"],
    })
    payload.setdefault("data_freshness", {"at": now_iso(), "state": "live", "source": "OFBiz Assistant"})
    lang = str(language or OPS.state.snapshot().get("languages", {}).get(user_id, "en")).lower()
    if lang in ("es", "fr", "de") and payload.get("reply"):
        translated, used = OPS.translate_reply(payload["reply"], lang)
        payload["reply"] = translated
        payload["language"] = used
    try:
        payload.setdefault("lineage", OPS.build_lineage(
            request_id=request_id, query=query, role=role,
            domain=str(d_dict.get("domain") or "assistant"), routed_to=routed_to,
            decision=d_dict, result=result, reply_text=reply_str,
        ))
    except Exception:
        pass
    OPS.log_action(action="chat:" + str(d_dict.get("route") or "reply"), role=role,
                   user_id=user_id, status=str((result or {}).get("status") or "success") if isinstance(result, dict) else "success",
                   detail=reply_str[:160], request_id=request_id)
    return payload


async def _scheduled_controller(*, user_text: str, decision: RouteDecision, token: str | None,
                                refresh_token: str | None, user_id: str, session_id: str | None) -> dict[str, Any]:
    """Run a scheduled query through the existing assistant router (no extra HTTP endpoint)."""
    knowledge = await asyncio.to_thread(_load_local_knowledge, user_text)
    resolved = await asyncio.to_thread(_safe_decide, user_text, "", knowledge)
    result = await controller(user_text=user_text, decision=resolved, token=token,
                              refresh_token=refresh_token, user_id=user_id, session_id=session_id)
    return {"status": result.get("status", "success"),
            "user_message": result.get("user_message") or result.get("reply") or "Scheduled query completed."}


def _special_intent(user_text: str, role: str) -> str | None:
    text = (user_text or "").lower().strip()
    if re.search(r"\b(what can you do|help me|show (me )?help|contextual help|your capabilities|list commands)\b", text) and len(text) < 90:
        return "help"
    if re.search(r"\b(simplify|make (it |this )?simpler|plain(er)? english|rephrase|shorten (this|my) query)\b", text):
        return "simplify"
    if re.search(r"\b(kpi digest|executive (kpi )?digest|daily digest|summary report|kpi report)\b", text):
        return "kpi"
    if re.search(r"\b(join|correlate|cross[- ]domain)\b", text) or (" compare " in f" {text} " and re.search(r"\b(vs\.?|versus|against)\b", text)):
        return "cross_domain"
    if re.search(r"\b(schedule|recurring|every (morning|day|hour|week))\b", text) and re.search(r"\b(notify|send|deliver|report|check|run|digest)\b", text):
        return "schedule_hint"
    return None


def _simplify_query(user_text: str) -> str:
    cleaned = re.sub(r"\b(please|simplify|make (it |this )?simpler|plain(er)? english|rephrase|shorten (this|my) query|for me)\b", "", user_text, flags=re.I)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.;:?!")
    return cleaned or "What would you like to check in OFBiz?"


async def _cross_domain_join(user_text: str, *, role: str, token: str | None, user_id: str,
                             session_id: str | None) -> dict[str, Any]:
    """Run a cross-domain join/compare query by orchestrating domain agents."""
    segments = re.split(r"\b(?:join(?:ed)? with|correlate with|cross[- ]domain|compared? (?:to|with)|versus|vs\.?|and also)\b", user_text, flags=re.I)
    segments = [s.strip() for s in segments if s.strip()][:3]
    if len(segments) < 2:
        first = resolve_domain_agent(user_text, _safe_decide(user_text))
        second = "shipment" if first != "shipment" else "orders"
        segments = [user_text, f"status of {second} records"]
    decisions = [await asyncio.to_thread(_safe_decide, s) for s in segments]
    domains = [resolve_domain_agent(s, d) for s, d in zip(segments, decisions)]
    if not OPS.can(role, "read") or any(not role_allows_domain(role, dom) for dom in domains):
        blocked = next((dom for dom in domains if not role_allows_domain(role, dom)), domains[0])
        return {"status": "access_denied", "user_message": f"Your role ({role}) is not permitted to access the {blocked} domain for this cross-domain query.",
                "domains": domains}
    replies = await asyncio.gather(*[
        _route_to_domain_agent(domain=dom, user_text=seg, user_id=user_id, session_id=session_id, token=token, refresh_token=None)
        for dom, seg in zip(domains, segments)
    ])
    tables: list[dict[str, Any]] = []
    lines: list[str] = []
    for dom, rep in zip(domains, replies):
        dataset = extract_structured_data(rep or {})
        count = len(dataset.get("rows") or []) if dataset else 0
        lines.append(
            f"- {dom.replace('_', ' ').title()}: {count} "
            f"{'record' if count == 1 else 'records'} available in the Structured Results explorer."
        )
        if dataset and dataset.get("rows"):
            for row in dataset["rows"][:25]:
                tables.append({"domain": dom, **row})
    columns = ["domain"]
    for t in tables[:15]:
        for k in t:
            if k not in columns:
                columns.append(k)
    joined = {"title": "Cross-Domain Joined Results", "subject": "cross_domain_join",
              "columns": columns[:20], "rows": tables[:100], "count": len(tables)}
    return {
        "status": "success", "route": "cross_domain_join", "domain": "assistant",
        "domains": domains, "routed_to": "assistant:multi-domain-orchestration",
        "structured_data": joined,
        "user_message": "Cross-domain comparison completed in plain English; exact fields are available in the Structured Results popup.\n" + "\n".join(lines),
    }


@app.post("/chat")
async def chat(headers: Annotated[CommonHeaders, Header()], turn: Turn):
    """Receive chat query, call System One decision, route, return response."""
    started = time.perf_counter()
    request_id = uuid.uuid4().hex[:12]
    role = normalize_role(turn.role or headers.ofbizrole, turn.user_id)
    token = headers.ofbiztoken or (headers.Authorization.removeprefix("Bearer ").strip() if headers.Authorization and headers.Authorization.startswith("Bearer ") else None)
    if headers.ofbiztoken:
        try:
            v = await ValidateToken(headers.ofbiztoken)
            if not v.get("valid"):
                raise HTTPException(status_code=401, detail="Invalid OFBiz token")
        except HTTPException:
            raise
        except Exception:
            pass

    # Enterprise commands remain on the single assistant /chat endpoint so the
    # browser never talks to domain agents or additional service URLs.
    command = (turn.command or "").strip().lower()
    if command:
        METRICS.record_usage("command:" + command)
        ops_response = await OPS.handle_command(
            command=command, turn=turn, role=role, token=token,
            ofbiz_client=ofbiz_client, controller=_scheduled_controller,
            started=started, request_id=request_id, audit_fn=_command_audit,
        )
        if ops_response is not None:
            return _decorate_response(
                ops_response, role=role, user_id=turn.user_id,
                query=command, decision=ops_response.get("decision") or {"route": "command", "domain": "assistant"},
                result=ops_response.get("result") or {}, reply_text=str(ops_response.get("reply") or ""),
                request_id=request_id, routed_to=f"assistant:{command}", started=started,
                language=turn.language,
            )
        if command == "alerts":
            alerts = await load_live_alerts(ofbiz_client, token)
            _ALERT_CACHE["alerts"] = alerts
            OPS.evaluate_alert_rules(alerts, role=role, user_id=turn.user_id)
            try:
                await OPS.tick_schedules(ofbiz_client=ofbiz_client, token=token, controller=_scheduled_controller)
            except Exception:
                pass
            _ALERT_CACHE["updated_at"] = datetime.now(timezone.utc).isoformat()
            return {
                "reply": format_alerts_reply(alerts),
                "result": {"status": "success", "command": "alerts", "alert_count": len(alerts)},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "alerts": alerts,
                "audit": _command_audit(request_id, turn.user_id, role, "alerts", started),
                "role": role,
            }
        if command == "tickets":
            tickets = TICKETS.list()
            lines = [f"{len(tickets)} support ticket(s) in the handoff queue."] + [
                f"- {t['ticket_id']} [{t['status']}] {t['domain']} ({t['priority']}): {t['summary'][:120]}" for t in tickets[:10]
            ]
            return {
                "reply": "\n".join(lines),
                "result": {"status": "success", "command": "tickets", "ticket_count": len(tickets)},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "tickets": tickets,
                "audit": _command_audit(request_id, turn.user_id, role, "tickets", started),
                "role": role,
            }
        if command == "ticket_update":
            ticket = TICKETS.update(str(turn.action_id or ""), str(turn.user_decision or "in_progress").lower(), turn.message or "")
            return {
                "reply": f"Ticket {ticket['ticket_id']} is now {ticket['status']}." if ticket else "Ticket not found or invalid status.",
                "result": {"status": "success" if ticket else "error", "command": "ticket_update", "ticket": ticket},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "audit": _command_audit(request_id, turn.user_id, role, "ticket_update", started),
                "role": role,
            }
        if command == "feedback":
            rating = str(turn.user_decision or turn.message or "").strip()
            comment = turn.message if rating.lower() in ("up", "down", "positive", "negative") else ""
            METRICS.record_feedback(rating, comment)
            OPS.state.update(lambda d: d["feedback"].append({
                "id": "fb_" + uuid.uuid4().hex[:8], "at": now_iso(), "user_id": turn.user_id,
                "role": role, "rating": rating[:40], "comment": comment[:400], "request_id": request_id,
            }))
            return {
                "reply": "Thank you — your feedback was recorded for quality review.",
                "result": {"status": "success", "command": "feedback", "rating": rating[:40]},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "audit": _command_audit(request_id, turn.user_id, role, "feedback", started),
                "role": role,
            }
        if command == "analytics":
            summary = METRICS.summary()
            return {
                "reply": f"Assistant usage: {summary['requests']} requests, {summary['errors']} errors, "
                         f"{summary['feedback']['positive']} positive / {summary['feedback']['negative']} negative feedback, "
                         f"{sum(summary['confirmations'].values())} confirmation actions.",
                "result": {"status": "success", "command": "analytics", "metrics": summary},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "analytics": {
                    **summary,
                    "enterprise_actions": len(OPS.state.snapshot()["action_log"]),
                    "openobserve_query": 'SELECT service_namespace, service_name, count(*) as c FROM "ofbiz_local" GROUP BY service_namespace, service_name',
                },
                "audit": _command_audit(request_id, turn.user_id, role, "analytics", started),
                "role": role,
            }
        if command == "usage":
            event = (turn.message or turn.user_decision or "ui_event").strip()[:80]
            METRICS.record_usage(event)
            return {
                "reply": "Usage event recorded.",
                "result": {"status": "success", "command": "usage", "event": event},
                "decision": {"route": "command", "domain": "assistant", "priority": "normal", "confidence": 1.0},
                "audit": _command_audit(request_id, turn.user_id, role, "usage", started),
                "role": role,
            }

    # Confirmation gate resume: only now is the approved query forwarded to OFBiz.
    if turn.action_id and str(turn.action_id).startswith("confirm_"):
        rec = CONFIRMATIONS.pop(turn.action_id)
        choice = str(turn.user_decision or turn.message or "").strip().lower()
        approved = choice in ("confirm", "yes", "approve", "proceed", "true", "confirm & execute") or choice.startswith("confirm")
        if rec and approved:
            if not role_allows_write(role):
                return {
                    "reply": f"Your role ({role}) does not allow write operations in OFBiz.",
                    "result": {"status": "access_denied", "role": role},
                    "confirmation": {"status": "denied", "confirmation_id": turn.action_id},
                    "decision": {"route": "denied", "domain": rec["domain"], "priority": "normal"},
                    "audit": _command_audit(request_id, turn.user_id, role, "confirmation_denied", started),
                    "role": role,
                }
            METRICS.record_confirmation("executed")
            knowledge = await asyncio.to_thread(_load_local_knowledge, rec["query"])
            decision = await asyncio.to_thread(_safe_decide, rec["query"], "", knowledge)
            result = await controller(user_text=rec["query"], decision=decision, token=token,
                                      refresh_token=headers.refreshtoken, user_id=turn.user_id, session_id=turn.session_id)
            result = redact_payload(result, "none" if role in ("admin", "manager") else "pii" if role == "operator" else "sensitive")
            reply_text = redact_payload(result.get("user_message") or result.get("message") or json.dumps(result, ensure_ascii=False),
                                        "none" if role in ("admin", "manager") else "pii" if role == "operator" else "sensitive")
            dataset = extract_structured_data(result)
            reply_text = plain_chat_reply(reply_text, dataset)
            d_dict = asdict_safe(decision)
            return {
                "reply": reply_text,
                "result": result,
                "decision": d_dict,
                "structured_data": dataset,
                "form_spec": extract_form_spec(result, decision, reply_text if isinstance(reply_text, str) else ""),
                "confirmation": {"status": "executed", "confirmation_id": turn.action_id, "query": rec["query"]},
                "audit": build_audit(request_id=request_id, user_id=turn.user_id, role=role,
                                     domain=rec["domain"], routed_to=result.get("routed_to") or DOMAIN_AGENT_URLS.get(rec["domain"]),
                                     decision=d_dict, result=result, reply_text=str(reply_text),
                                     latency_ms=int((time.perf_counter() - started) * 1000), confirmation_id=turn.action_id),
                "role": role,
            }
        METRICS.record_confirmation("discarded")
        return {
            "reply": f"Action discarded. Nothing was executed in OFBiz for confirmation {turn.action_id}.",
            "result": {"status": "confirmation_discarded", "confirmation_id": turn.action_id},
            "confirmation": {"status": "discarded", "confirmation_id": turn.action_id},
            "decision": {"route": "discarded", "domain": rec["domain"] if rec else "assistant", "priority": "normal"},
            "audit": _command_audit(request_id, turn.user_id, role, "confirmation_discarded", started),
            "role": role,
        }

    # Await next action based on user input for pending human-in-loop actions
    if turn.action_id and turn.action_id in PENDING_ACTIONS:
        rec = PENDING_ACTIONS[turn.action_id]
        decision_text = turn.user_decision or turn.message or ""
        rec["status"] = "user_responded"
        rec["user_decision"] = decision_text
        rec["updated_at"] = datetime.now(timezone.utc).isoformat()
        outbox = Path(CONFIG.handoff_outbox)
        outbox.mkdir(parents=True, exist_ok=True)
        (outbox / f"{turn.action_id}_user_response.txt").write_text(f"{datetime.now(timezone.utc).isoformat()}\n{decision_text}\n", encoding="utf-8")
        for ticket in TICKETS.list():
            if ticket.get("action_id") == turn.action_id and ticket.get("status") == "open":
                TICKETS.update(ticket["ticket_id"], "in_progress", "User responded to handoff request")
        return {
            "reply": f"Received your input for action {turn.action_id}. A human/support workflow can continue with: {decision_text}",
            "result": {"status": "awaiting_human_or_user", "action_id": turn.action_id, "user_decision": decision_text, "next": "human_review_or_resume"},
            "audit": _command_audit(request_id, turn.user_id, role, "pending_action_resume", started),
            "role": role,
        }

    user_text = (turn.message or "").strip()
    if not user_text:
        raise HTTPException(status_code=400, detail="message is required")

    # Assistant-native plain-English intents (no raw payloads shown in chat).
    intent = _special_intent(user_text, role)
    if intent == "help":
        buttons = OPS.predefined_buttons(role)
        reply_text = (
            f"I am your role-aware OFBiz assistant (effective role: {role}). I can answer in plain English across "
            "orders, shipments, inventory, accounting, product catalog, parties, purchasing, HR and more. "
            f"Your role has {len(buttons)} quick operations available, and structured results open in a separate "
            "popup rather than cluttering chat. Try: " + ", ".join(b["label"] for b in buttons[:4]) +
            ". Ask for 'KPI digest', 'compare ... vs ...', 'simplify ...', or use the Enterprise Hub for alerts, "
            "schedules, templates, approvals, anomalies, lineage and analytics."
        )
        return _decorate_response(
            {"reply": reply_text, "result": {"status": "success", "intent": "help", "role": role},
             "decision": {"route": "help", "domain": "assistant", "priority": "normal", "confidence": 1.0},
             "structured_data": None, "form_spec": None},
            role=role, user_id=turn.user_id, query=user_text, decision={"route": "help", "domain": "assistant"},
            result={}, reply_text=reply_text, request_id=request_id,
            routed_to="assistant:help", started=started, language=turn.language,
        )
    if intent == "simplify":
        simplified = _simplify_query(user_text)
        reply_text = f"Simplified query: {simplified}"
        return _decorate_response(
            {"reply": reply_text, "result": {"status": "success", "intent": "simplify", "simplified_query": simplified},
             "decision": {"route": "simplify", "domain": "assistant", "priority": "normal", "confidence": 1.0},
             "structured_data": None, "form_spec": None},
            role=role, user_id=turn.user_id, query=user_text, decision={"route": "simplify", "domain": "assistant"},
            result={}, reply_text=reply_text, request_id=request_id,
            routed_to="assistant:simplify", started=started, language=turn.language,
        )
    if intent == "kpi":
        alerts = await load_live_alerts(ofbiz_client, token)
        report = OPS.kpi_digest(alerts, token, ofbiz_client)
        reply_text = report["reply"]
        dataset = {"title": "KPI Digest", "subject": "kpis", "columns": ["category", "count"],
                   "rows": [{"category": k, "count": v} for k, v in report["kpis"].items()],
                   "count": len(report["kpis"])}
        return _decorate_response(
            {"reply": reply_text, "result": {"status": "success", "intent": "kpi", "kpis": report["kpis"]},
             "decision": {"route": "kpi_digest", "domain": "assistant", "priority": "normal", "confidence": 1.0},
             "structured_data": dataset, "form_spec": None, "alerts": alerts},
            role=role, user_id=turn.user_id, query=user_text, decision={"route": "kpi_digest", "domain": "assistant"},
            result=report, reply_text=reply_text, request_id=request_id,
            routed_to="assistant:kpi_digest", started=started, language=turn.language,
        )
    if intent == "cross_domain":
        joined = await _cross_domain_join(user_text, role=role, token=token,
                                          user_id=turn.user_id, session_id=turn.session_id)
        reply_text = joined["user_message"]
        return _decorate_response(
            {"reply": reply_text, "result": joined,
             "decision": {"route": joined.get("route", "cross_domain_join"), "domain": "assistant",
                          "priority": "normal", "confidence": 1.0},
             "structured_data": joined.get("structured_data"), "form_spec": None},
            role=role, user_id=turn.user_id, query=user_text,
            decision={"route": "cross_domain_join", "domain": "assistant"},
            result=joined, reply_text=reply_text, request_id=request_id,
            routed_to=joined.get("routed_to", "assistant:multi-domain"), started=started, language=turn.language,
        )
    if intent == "schedule_hint":
        parts = re.split(r"\b(?:every|each)\b", user_text, flags=re.I)
        interval = 60
        m = re.search(r"\b(\d+)\s*(minute|minutes|hour|hours|day|days)\b", user_text, re.I)
        if m:
            n = int(m.group(1))
            interval = n * (1 if "minute" in m.group(2).lower() else 60 if "hour" in m.group(2).lower() else 1440)
        query = parts[0].strip() if len(parts) > 1 else user_text
        delivery = "email" if "email" in user_text.lower() else "outbox" if "file" in user_text.lower() else "in_app"
        sched = OPS.add_schedule(query=query, interval_minutes=interval, delivery=delivery,
                                 role=role, user_id=turn.user_id)
        reply_text = f"Scheduled '{sched['query'][:70]}' every {sched['interval_minutes']} minute(s), delivered via {sched['delivery']}."
        return _decorate_response(
            {"reply": reply_text, "result": {"status": "success", "schedule": sched},
             "decision": {"route": "schedule_create", "domain": "assistant", "priority": "normal", "confidence": 1.0},
             "structured_data": None, "form_spec": None},
            role=role, user_id=turn.user_id, query=user_text, decision={"route": "schedule_create", "domain": "assistant"},
            result=sched, reply_text=reply_text, request_id=request_id,
            routed_to="assistant:schedule_create", started=started, language=turn.language,
        )

    doc_fields = extract_document_fields(turn.attachments)
    routed_text = enrich_message_with_document(user_text, doc_fields)
    redaction = "none" if role in ("admin", "manager") else "pii" if role == "operator" else "sensitive"

    knowledge = await asyncio.to_thread(_load_local_knowledge, routed_text)
    decision = await asyncio.to_thread(_safe_decide, routed_text, "", knowledge)
    d_dict = asdict_safe(decision)
    domain = resolve_domain_agent(routed_text, decision)
    METRICS.record_request(domain=domain, role=role,
                           attachments=len(turn.attachments or []))

    # Role-based domain scoping happens before any domain agent is contacted.
    if not role_allows_domain(role, domain):
        denial = f"Your role ({role}) is not permitted to access the {domain} domain."
        return _decorate_response(
            {
                "reply": denial, "result": {"status": "access_denied", "domain": domain, "role": role},
                "decision": d_dict, "structured_data": None, "form_spec": None, "role": role,
                "audit": build_audit(request_id=request_id, user_id=turn.user_id, role=role, domain=domain,
                                     routed_to="denied", decision=d_dict, result={"status": "access_denied"},
                                     reply_text=denial, latency_ms=int((time.perf_counter() - started) * 1000),
                                     attachments=turn.attachments),
            },
            role=role, user_id=turn.user_id, query=user_text, decision=d_dict,
            result={"status": "access_denied"}, reply_text=denial, request_id=request_id,
            routed_to="denied", started=started, language=turn.language,
        )

    # Action confirmation gate: preview the operation before executing in OFBiz.
    risk = needs_confirmation(user_text, role=role, require_write_confirmation=bool(turn.require_confirmation))
    if risk:
        fields = list(dict.fromkeys(re.findall(r"\b(?:DEMO\d{3,}|WSCO\d{3,}|GZ-[A-Z0-9-]+|\d{5,})\b", user_text)))
        spec = CONFIRMATIONS.create(query=user_text, domain=domain, decision=d_dict, risk=risk, fields=fields)
        METRICS.record_confirmation("previewed")
        reply_text = f"Before executing this in OFBiz, please review and confirm the {domain} operation ({spec['confirmation_id']})."
        return {
            "reply": reply_text,
            "result": {"status": "confirmation_required", "domain": domain, "confirmation_id": spec["confirmation_id"], "risk": risk},
            "decision": d_dict,
            "confirmation": spec,
            "structured_data": None,
            "form_spec": None,
            "document_fields": doc_fields,
            "role": role,
            "audit": build_audit(request_id=request_id, user_id=turn.user_id, role=role, domain=domain,
                                 routed_to="pending_confirmation", decision=d_dict, result={},
                                 reply_text=reply_text, latency_ms=int((time.perf_counter() - started) * 1000),
                                 attachments=turn.attachments, confirmation_id=spec["confirmation_id"]),
        }

    result = await controller(user_text=routed_text, decision=decision, token=token, refresh_token=headers.refreshtoken, user_id=turn.user_id, session_id=turn.session_id)
    result = redact_payload(result, redaction)
    reply_text = redact_payload(result.get("user_message") or result.get("message") or json.dumps(result, ensure_ascii=False), redaction)

    ticket = None
    if isinstance(result, dict) and result.get("status") == "escalated" and result.get("action_id"):
        if not any(t.get("action_id") == result["action_id"] for t in TICKETS.list()):
            ticket = TICKETS.create(
                user_id=turn.user_id, domain=domain, priority=str(result.get("priority") or d_dict.get("priority") or "normal"),
                summary=str(reply_text)[:240], action_id=str(result["action_id"]),
                outbox_path=(result.get("handoff") or {}).get("delivery", {}).get("path"),
            )
            result["ticket_id"] = ticket["ticket_id"]

    audit = build_audit(
        request_id=request_id, user_id=turn.user_id, role=role, domain=domain,
        routed_to=result.get("routed_to") or DOMAIN_AGENT_URLS.get(domain, ""),
        decision=d_dict, result=result, reply_text=str(reply_text),
        latency_ms=int((time.perf_counter() - started) * 1000),
        attachments=turn.attachments,
    )
    return _decorate_response(
        {
            "reply": reply_text,
            "result": result,
            "decision": d_dict,
            "structured_data": extract_structured_data(result),
            "form_spec": extract_form_spec(result, decision, reply_text if isinstance(reply_text, str) else ""),
            "audit": audit,
            "role": role,
            "document_fields": doc_fields,
            "ticket": ticket,
            "confirmation": None,
        },
        role=role, user_id=turn.user_id, query=user_text, decision=d_dict, result=result,
        reply_text=str(reply_text), request_id=request_id,
        routed_to=result.get("routed_to") or DOMAIN_AGENT_URLS.get(domain, ""),
        started=started, language=turn.language,
    )


@app.get("/healthz")
@app.post("/healthz")
async def healthz():
    return {"ok": True, "service": "ofbiz-assistant", "port": CONFIG.port}


# Convenience endpoints
@app.post("/generateToken")
async def generate_token_endpoint(payload: AuthRequest):
    try:
        return await GenerateToken(username=payload.username, password=payload.password)
    except OFBizAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))


@app.post("/validateToken")
async def validate_token_endpoint(headers: Annotated[CommonHeaders, Header()]):
    token = headers.ofbiztoken or (headers.Authorization.removeprefix("Bearer ").strip() if headers.Authorization else "")
    result = await ValidateToken(token)
    if not result.get("valid"):
        raise HTTPException(status_code=401, detail=result)
    return result


@app.post("/refreshToken")
async def refresh_token_endpoint(headers: Annotated[CommonHeaders, Header()]):
    if not headers.refreshtoken:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    return await RefreshToken(headers.refreshtoken)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=CONFIG.host, port=CONFIG.port)
