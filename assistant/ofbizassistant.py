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
import httpx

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


class Turn(BaseModel):
    message: str = ""
    user_id: str = "anonymous"
    session_id: Optional[str] = None
    action_id: Optional[str] = None
    user_decision: Optional[str] = None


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
    ("orders", (r"\bsales\s+orders?\b", r"\borders?\b", r"\bquotes?\b")),
    ("facility_inventory", (r"\binventory\b", r"\bstock\b", r"\bback\s*orders?\b", r"\breservations?\b", r"\bwarehouse\b", r"\batp\b", r"\bqoh\b")),
    ("accounting", (r"\binvoices?\b", r"\baccounts?\s+receivable\b", r"\baccounts?\s+payable\b", r"\bar\b", r"\bap\b", r"\bpayments?\b", r"\brefunds?\b", r"\bcredit\s+memo\b", r"\breturn\b", r"\brma\b")),
    ("humanres", (r"\bemployees?\b", r"\bleave\b", r"\bpayroll\b", r"\bhr\b", r"\bhuman\s+resources?\b")),
    ("workeffort", (r"\bwork\s*efforts?\b", r"\bprojects?\b", r"\btasks?\b", r"\btimesheets?\b")),
    ("marketing", (r"\bmarketing\b", r"\bcampaigns?\b", r"\bpromotions?\b", r"\bleads?\b")),
    ("product", (r"\bproducts?\b", r"\bskus?\b", r"\bcatalog\b", r"\bitems?\b")),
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

    # Else prefer an explicit domain-specific business hint.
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


@app.post("/chat")
async def chat(headers: Annotated[CommonHeaders, Header()], turn: Turn):
    """Receive chat query, call System One decision, route, return response."""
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
        return {
            "reply": f"Received your input for action {turn.action_id}. A human/support workflow can continue with: {decision_text}",
            "result": {"status": "awaiting_human_or_user", "action_id": turn.action_id, "user_decision": decision_text, "next": "human_review_or_resume"},
        }

    user_text = (turn.message or "").strip()
    if not user_text:
        raise HTTPException(status_code=400, detail="message is required")

    knowledge = await asyncio.to_thread(_load_local_knowledge, user_text)
    decision = await asyncio.to_thread(_safe_decide, user_text, "", knowledge)
    result = await controller(user_text=user_text, decision=decision, token=token, refresh_token=headers.refreshtoken, user_id=turn.user_id, session_id=turn.session_id)

    return {
        "reply": result.get("user_message") or result.get("message") or json.dumps(result, ensure_ascii=False),
        "result": result,
        "decision": asdict_safe(decision),
    }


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
