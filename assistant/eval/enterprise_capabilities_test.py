"""Live validation of the 7 approved enterprise capabilities through the
assistant's /auth and /chat endpoints only (no other browser-facing services).

Usage:
    py -3 assistant/eval/enterprise_capabilities_test.py
"""
from __future__ import annotations

import base64
import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx

os.environ.setdefault("OFBIZ_USER", "admin")
os.environ.setdefault("OFBIZ_PASSWORD", "ofbiz")
os.environ.setdefault("ASSISTANT_URL", "http://localhost:8087")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ASSISTANT_URL = os.getenv("ASSISTANT_URL", "http://localhost:8087").rstrip("/")
OFBIZ_USER = os.getenv("OFBIZ_USER", "admin")
OFBIZ_PASSWORD = os.getenv("OFBIZ_PASSWORD", "ofbiz")
OUT = Path(__file__).resolve().parent / "enterprise_capabilities_result.json"


def chat(client: httpx.Client, token: str, body: dict[str, Any], role: str = "admin") -> dict[str, Any]:
    resp = client.post(
        f"{ASSISTANT_URL}/chat",
        headers={"Content-Type": "application/json", "ofbiztoken": token, "ofbizrole": role, "authendicated": "true"},
        json={"user_id": OFBIZ_USER, "session_id": "ent_eval_session", "role": role, **body},
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()


def main() -> int:
    checks: list[dict[str, Any]] = []
    with httpx.Client() as client:
        auth = client.post(
            f"{ASSISTANT_URL}/auth",
            headers={"Authorization": "Basic " + base64.b64encode(f"{OFBIZ_USER}:{OFBIZ_PASSWORD}".encode()).decode()},
            timeout=60,
        )
        auth.raise_for_status()
        token = (auth.json().get("response") or {}).get("accesstoken")
        assert token, "No OFBiz access token returned by assistant /auth"

        # 1. Action confirmation gate (destructive preview; must not execute)
        preview = chat(client, token, {"message": "Cancel order DEMO10090"})
        spec = preview.get("confirmation") or {}
        checks.append({
            "capability": "1_action_confirmation_gate_preview",
            "passed": preview.get("result", {}).get("status") == "confirmation_required"
            and bool(spec.get("confirmation_id")) and spec.get("risk") == "high",
            "detail": {"confirmation_id": spec.get("confirmation_id"), "risk": spec.get("risk")},
        })
        if spec.get("confirmation_id"):
            discarded = chat(client, token, {
                "action_id": spec["confirmation_id"], "user_decision": "discard", "message": "",
            })
            checks.append({
                "capability": "1_action_confirmation_gate_discard",
                "passed": discarded.get("result", {}).get("status") == "confirmation_discarded",
                "detail": {"reply": discarded.get("reply")},
            })

        # 2. Audit trail & citations
        audit = chat(client, token, {"message": "list demo parties"}).get("audit") or {}
        checks.append({
            "capability": "2_audit_trail_citations",
            "passed": bool(audit.get("request_id")) and bool(audit.get("timestamp"))
            and audit.get("role") == "admin" and "latency_ms" in audit,
            "detail": {"request_id": audit.get("request_id"), "domain": audit.get("domain"), "services": audit.get("services")},
        })

        # 3. Role-based scoping & redaction
        guest = chat(client, token, {"message": "Show pending accounts receivable invoices"}, role="guest")
        redacted = chat(client, token, {"message": "list sales invoices"}, role="viewer")
        checks.append({
            "capability": "3_role_based_scoping",
            "passed": guest.get("result", {}).get("status") == "access_denied"
            and guest.get("role") == "guest",
            "detail": {"reply": guest.get("reply")},
        })
        checks.append({
            "capability": "3_role_based_redaction",
            "passed": "***" in json.dumps(redacted, ensure_ascii=False),
            "detail": {"reply_prefix": str(redacted.get("reply"))[:180]},
        })

        # 4. Proactive alerts & digests (live OFBiz reads)
        alerts_resp = chat(client, token, {"command": "alerts"})
        checks.append({
            "capability": "4_proactive_alerts_digest",
            "passed": alerts_resp.get("result", {}).get("command") == "alerts"
            and isinstance(alerts_resp.get("alerts"), list),
            "detail": {"alert_count": len(alerts_resp.get("alerts") or []), "reply": str(alerts_resp.get("reply"))[:180]},
        })

        # 5. Document understanding (client-extracted text -> attributes)
        doc_resp = chat(client, token, {
            "message": "Check this purchase order document",
            "attachments": [{"name": "po.txt", "type": "text/plain", "size": 84,
                             "text": "Order ID: WSCO10005, Product ID: GZ-1000, quantity 3, price USD 15.99"}],
        })
        fields = doc_resp.get("document_fields") or {}
        checks.append({
            "capability": "5_document_field_extraction",
            "passed": fields.get("orderId") == "WSCO10005" and fields.get("productId") == "GZ-1000"
            and bool(doc_resp.get("audit")),
            "detail": {"fields": fields},
        })

        # 6. Human handoff ticketing
        tickets_resp = chat(client, token, {"command": "tickets"})
        checks.append({
            "capability": "6_human_handoff_ticket_queue",
            "passed": tickets_resp.get("result", {}).get("command") == "tickets"
            and isinstance(tickets_resp.get("tickets"), list),
            "detail": {"ticket_count": len(tickets_resp.get("tickets") or [])},
        })

        # 7. Feedback & usage analytics
        feedback_resp = chat(client, token, {"command": "feedback", "user_decision": "up", "message": "up"})
        analytics_resp = chat(client, token, {"command": "analytics"})
        summary = (analytics_resp.get("analytics") or {})
        feedback = summary.get("feedback", {})
        if isinstance(feedback, dict):
            positive = feedback.get("positive")
        elif isinstance(feedback, list):
            positive = len([f for f in feedback if isinstance(f, dict) and str(f.get("rating", "")).lower() in ("up", "positive", "yes", "good", "1")])
        else:
            positive = summary.get("feedback_positive")
        requests = summary.get("requests", summary.get("total_actions"))
        feedback_ok = (
            feedback_resp.get("result", {}).get("command") == "feedback"
            or (feedback_resp.get("result", {}).get("status") == "success" and feedback_resp.get("result", {}).get("feedback"))
        )
        checks.append({
            "capability": "7_feedback_analytics",
            "passed": feedback_ok
            and (requests or 0) > 0
            and ("openobserve_query" in summary or "openobserve_query" in (analytics_resp.get("result") or {})),
            "detail": {"requests": requests, "positive": positive},
        })

    passed = sum(1 for c in checks if c["passed"])
    report = {"assistant_url": ASSISTANT_URL, "passed": passed, "total": len(checks), "checks": checks}
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for c in checks:
        print(f"[{'PASS' if c['passed'] else 'FAIL'}] {c['capability']} :: {c['detail']}")
    print(f"Enterprise capabilities: {passed}/{len(checks)} passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
