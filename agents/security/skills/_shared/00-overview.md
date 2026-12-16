---
name: ofbiz-security-shared-overview
skill_id: ofbiz-security.shared.overview
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [1]
role: shared
status: normative
description: Overview of the OFBiz Security agent - scope, runtime shape, persistence and per-turn flow.
---

# Clause 1 — Overview

## 1.1 Purpose

The Security agent turns a user request about logins, groups, permissions,
access assignments or the login audit trail into exactly one security operation
against OFBiz, with every structural guard-rail enforced in the tool layer and in
`verify()`, and with every write approval-gated (R-SEC-000).

## 1.2 Scope

In scope:

- **Identity** — `user_login`, `security_group`, `security_permission`,
  `security_group_permission`.
- **Access** — `user_login_security_group`, `user_login_history`,
  `user_login_session` (read-only).
- **Closure** — login deactivation (7.1) and read-only audit snapshot (7.2).

Out of scope (route to `router` or escalate):

- Party master data (names, addresses, contact mechanisms) — owned by the party
  agent; this agent only reads the `party_id` behind a login.
- OFBiz entity-model permissions (`SecurityPermissionCheck` beyond the catalogue)
  and framework-level authorisation changes.
- Deleting a `user_login` row or rewriting `user_login_history`. Deactivation is
  Clause 7.1; the audit trail is append-only (R-SEC-005).

## 1.3 Runtime shape

```
frontend :5173
   │ /auth /chat /refresh /healthz
   ▼
agents/security/server.py  (FastAPI, :8099)
   ▼
agentworkflow.py  (LangGraph auth/chat + LoadBalancedAgentPool)
   ▼
agent.py  (orchestrator; decide → dispatch → verify)
   ├── subagents/identity_agent.py   (Clauses 5.1 / 5.2)
   ├── subagents/access_agent.py     (Clauses 6.1 / 6.2)
   └── deactivate_login / archive_audit_log (Clauses 7.1 / 7.2)
   ▼
tools/ofbiz_tools.py → /mcp/party, /mcp/shipment, /mcp/common → OFBiz
```

## 1.4 Persistence

- Short-term: Redis checkpointer, thread key `user:<user_id>:security`.
- Long-term: Qdrant collection `ofbiz_security_memories`; the digest is projected
  to `./memory/<thread_id>.md`.
- Memory tracks open user-login / party / security-group / permission / audit IDs
  and pending approvals. It never stores credentials or full names.

## 1.5 Per-turn flow

1. `decide(user_text, memory_digest)` asks Jev one System One request.
2. Clarify / escalate short-circuit without touching a subagent.
3. A closure action is handled deterministically by the orchestrator.
4. Otherwise the orchestrator dispatches exactly one subagent with
   `{goal, entities, skill_file, approval_required}`.
5. The subagent calls the narrow tool group for its clause.
6. `verify()` checks the reply's R-SEC structure before it is returned.
7. `compress_memory()` folds the turn into the digest.
