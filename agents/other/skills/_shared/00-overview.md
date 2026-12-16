---
name: ofbiz-other-shared-overview
skill_id: ofbiz-other.shared.overview
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [1]
role: shared
status: normative
description: Overview of the OFBiz Other (misc / reference data) agent - scope, runtime shape, persistence and per-turn flow.
---

# Clause 1 — Overview

## 1.1 Purpose

The Other agent turns a user request about reference data, notes / documents,
service configuration or a cross-domain search into exactly one operation
against OFBiz, with every structural guard-rail enforced in the tool layer and
in `verify()`, and with every write approval-gated (R-OTH-000).

## 1.2 Scope

In scope:

- **Reference** — `uom`, `uom_conversion_dated`, `uom_type`, `geo`,
  `enumeration`, `enumeration_type`, `status_item`, `status_type`,
  `custom_time_period`, `period_type`, `temporal_expression`.
- **Documents** — `note_data`, `document`, `document_attribute`, `deliverable`.
- **Configuration** — `job_sandbox` (service / job configuration),
  `entity_sync` and `entity_sync_include`.
- **Lookup** — read-only `performFind` across any table.
- **Closure** — archive one explicit reference record (8.1); the row is never
  deleted.

Out of scope (route to `router` or escalate):

- Writes to any table owned by another domain agent (order, party, accounting,
  shipment, facility, product, marketing, content, human resources, security,
  work effort).
- Business arithmetic over reference data; the catalogue states none.

## 1.3 Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8100) → agentworkflow.py (LangGraph + 4-worker pool)
        │                         │ Redis checkpointer + Qdrant store
        ▼                         ▼
agent.py (orchestrator) ──► systemonedecition.decide → RouteDecision
        │                         └─ verify() → R-OTH structural checks
        ├── subagents/reference_agent.py  → REFERENCE_TOOLS
        ├── subagents/documents_agent.py  → DOCUMENTS_TOOLS
        ├── subagents/lookup_agent.py     → LOOKUP_TOOLS (read-only)
        └── Clause 8.1 archive_record (orchestrator-owned)
```

## 1.4 Persistence

- **Short-term:** Redis checkpointer under the thread key
  `user:<user_id>:other`.
- **Long-term:** Qdrant collection `ofbiz_other_memories`; the digest is
  projected to `./memory/<thread_id>.md` with no authority.
- Subagents are compiled with the same `checkpointer` / `store` and receive a
  compact packet `{goal, entities, skill_file, approval_required}`.

## 1.5 Per-turn flow

1. `decide()` asks Jev one System One request and returns a `RouteDecision`.
2. `clarify` / `escalate` short-circuit without touching a subagent.
3. Clause 8.1 is handled deterministically by the orchestrator, after an
   explicit human confirmation.
4. Otherwise exactly one subagent receives the packet.
5. `verify()` checks the reply shape and the R-OTH rules; a failure is surfaced
   as an error, never as success.
6. `compress_memory()` updates the three memory tiers with opaque IDs only.
