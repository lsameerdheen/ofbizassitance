---
name: ofbiz-workeffort-shared-overview
skill_id: ofbiz-workeffort.shared.overview
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [1]
role: shared
status: normative
description: Overview of the OFBiz Work Effort agent - scope, runtime shape, persistence and per-turn flow.
---

# Clause 1 — Overview

## 1.1 Purpose

The Work Effort agent turns a user request about work efforts (tasks / projects),
assignments, scheduling, time, timesheets or work-effort status into exactly one
work-effort operation against OFBiz, with every structural guard-rail enforced in
the tool layer and in `verify()`, and with every write approval-gated (R-WE-000).

## 1.2 Scope

In scope:

- **Work** — `work_effort`, `work_effort_assoc`, `work_effort_party_assignment`,
  `work_effort_attribute`.
- **Time** — `time_entry`, `timesheet`.
- **Progress** — `work_effort_status` and read-only reporting.
- **Closure** — close (8.1) and archive (8.2); the row is never deleted.

Out of scope (route to `router` or escalate):

- Party master data (names, addresses, contact mechanisms) — owned by the party
  agent; this agent only reads a `party_id` to validate an assignment.
- Order, purchase-order, invoice and payment documents — owned by their agents;
  this agent reads `time_entry.invoice_id` only to report, never to post.
- Product, facility and inventory records — owned by their agents.
- Any work-effort type the user has not identified: ask, never guess the type.

## 1.3 Runtime shape

```
ofbiz-agent-frontend :5173
        │ /auth /chat /refresh /healthz
        ▼
server.py (FastAPI :8101) → agentworkflow.py (LangGraph + 4-worker pool)
        ▼
agent.py (orchestrator + Clause 8 closure tools)
        ▼
subagents/{work,time,progress}_agent.py
        ▼
tools/ofbiz_tools.py → /mcp/workeffort (writes) · /mcp/common (performFind reads)
```

## 1.4 Persistence

- Short-term memory: Redis checkpointer, thread key `user:<user_id>:workeffort`.
- Long-term memory: Qdrant collection `ofbiz_workeffort_memories`, digest
  projected to `./memory/<thread_id>.md`.
- The digest carries **opaque IDs and structural flags only** — never a
  work-effort name, description, comment, party name or contact detail
  (`work_effort` is flagged PII-bearing).

## 1.5 Per-turn flow

1. `decide()` (Jev / System One) returns a `RouteDecision` with a route, domain,
   action, level, priority, `skill_file` and `approval_required`.
2. `clarify` and `escalate` short-circuit before any tool call.
3. `close_work_effort` / `archive_work_effort` are orchestrator-owned: the Python
   layer extracts the `workEffortId`, asks for confirmation, and only then runs
   the tool (Clause 8).
4. Otherwise the orchestrator dispatches a compact packet
   `{goal, entities, skill_file, approval_required}` to exactly one subagent.
5. The subagent returns compact JSON; `verify()` runs the R-WE structural checks;
   `compress_memory()` writes the next digest.
