---
name: ofbiz-assistant
description: Self-contained OFBiz O2C assistant module. Handles /auth token forwarding (GenerateToken/ValidateToken/RefreshToken), chat routing via System One decision model (choice/score/noul), sentiment-based human escalation with email handoff, and OFBiz order/shipment/invoice/inventory/AR-AP queries.
---

# OFBiz Assistant Skill

## Scope
Use this module for the new `assistant` package (`assistant/ofbizassistant.py`).

## Capabilities
- Auth forwarding: receives frontend `/auth` Basic credentials, calls OFBiz `/rest/auth/token`, returns token response.
- Token APIs: `GenerateToken`, `ValidateToken`, `RefreshToken`.
- Chat: accepts user query, enriches with local OFBiz knowledge, calls System One (`systemoneclient`) for domain/action/sentiment/ambiguity decisions.
- Controller: routes by decision (choice/score/noul). Escalates negative/urgent/human-request cases to human-in-loop by creating+forwarding an email (`assistant/outbox/*.eml`) and returns `action_id` for awaited user input.
- OFBiz lookups: OrderHeader/OrderShipment/Shipment/Invoice/OrderItemShipGrpInvRes via OFBiz service dispatcher.

## Run
```powershell
set path=D:\workspace\softwares\Python3135;%path%;
D:\workspace\softwares\Python3135\ofbiz\Scripts\activate
uvicorn assistant.ofbizassistant:app --host 0.0.0.0 --port 8087
```

## Config (reuse existing env names)
- `OFBIZ_BASE_URL` (default https://localhost:8443)
- `OFBIZ_USER`/`OFBIZ_USERNAME`, `OFBIZ_PASSWORD` (default admin/ofbiz)
- `OFBIZ_TOKEN_PATH`, `OFBIZ_EXECUTE_PATH`, `OFBIZ_VERIFY_SSL`
- `SYSTEMONE_API_URL`, `SYSTEMONE_API_KEY`, `SYSTEMONE_MODEL`
- `HANDOFF_EMAIL_TO`, `HANDOFF_EMAIL_FROM`, `HANDOFF_OUTBOX`
- Optional SMTP: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_TLS`

## Human-in-loop
Escalated chats return `action_id`. Continue by POST `/chat` with same `action_id` and `user_decision`/`message`.
