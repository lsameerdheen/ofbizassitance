# OFBiz Assistant

Self-contained FastAPI module in `assistant/` for OFBiz O2C assistance.

## Endpoints
- `POST /auth` - frontend auth forwarding (Basic -> OFBiz token)
- `POST /refresh` - refresh token forwarding
- `POST /chat` - decision-routed chat (System One + controller + human handoff)
- `POST /generateToken`, `POST /validateToken`, `POST /refreshToken`
- `GET/POST /healthz`

## Notes
- Uses existing OFBiz env/config names; no invented endpoints.
- System One unavailable -> deterministic fallback routing (still returns decision metadata).
- Human escalation writes `.eml` to `assistant/outbox/` and accepts follow-up via `action_id`.
