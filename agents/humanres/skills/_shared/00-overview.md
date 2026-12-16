---
skill_id: ofbiz-humanres.shared.overview
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [1]
role: shared
status: normative
---

# Clause 1 — Overview

## 1.1 Purpose

The Human Resources agent turns a user request about employment, pay,
performance, training, leave or termination into exactly one HR operation against
OFBiz, with every structural guard-rail enforced in the tool layer and in
`verify()`, and with every write approval-gated (R-HR-000).

## 1.2 Scope

In scope:

- **Employment** — `employment`, `empl_position`, `empl_position_fulfillment`,
  `empl_position_type`, `empl_position_reporting_struct`,
  `empl_position_responsibility`, `empl_position_class_type`.
- **Pay** — `pay_grade`, `salary_step_new`, `pay_history`, `pay_grade_rate`.
- **Performance** — `perf_review`, `perf_review_item`, `perf_review_item_type`,
  `perf_rating_type`, `perf_review_note`.
- **Training** — `person_training`, `training_request`, `training_class_type`.
- **Leave** — `empl_leave`, `empl_leave_type`, `empl_leave_reason_type`.
- **Termination** — `termination_type`, `termination_reason`.
- **Closure** — payroll-period close (8.1) and HR record archive (8.2).

Out of scope (route to `router` or escalate):

- Party master data (names, addresses, contact mechanisms) — owned by the party
  agent; this agent only reads the party ID.
- Payroll disbursement, GL posting and accounting entries.
- Deleting an HR row. Records are retired with Clause 8.2 (`thru_date`), never
  deleted.

## 1.3 Runtime shape

```
frontend :5173
   │ /auth /chat /refresh /healthz
   ▼
agents/humanres/server.py  (FastAPI, :8097)
   ▼
agentworkflow.py  (LangGraph auth/chat + LoadBalancedAgentPool)
   ▼
agent.py  (orchestrator; decide → dispatch → verify)
   ├── subagents/employment_agent.py   (Clauses 5.1 / 5.2)
   ├── subagents/performance_agent.py  (Clauses 6.1 / 6.2)
   ├── subagents/leave_agent.py        (Clauses 7.1 / 7.2)
   └── close_payroll_period / archive_hr_record (Clauses 8.1 / 8.2)
   ▼
tools/ofbiz_tools.py → /mcp/humanres, /mcp/common → OFBiz
```

## 1.4 Persistence

- Short-term: Redis checkpointer, thread key `user:<user_id>:humanres`.
- Long-term: Qdrant collection `ofbiz_humanres_memories`; the digest is projected
  to `./memory/<thread_id>.md`.
- Memory tracks open party / employment / pay-grade / performance-review /
  training-request / leave IDs and pending approvals. It never stores PII.

## 1.5 Per-turn flow

1. `decide(user_text, memory_digest)` asks Jev one System One request.
2. Clarify / escalate short-circuit without touching a subagent.
3. A closure action is handled deterministically by the orchestrator.
4. Otherwise the orchestrator dispatches exactly one subagent with
   `{goal, entities, skill_file, approval_required}`.
5. The subagent calls the narrow tool group for its clause.
6. `verify()` checks the reply's R-HR structure before it is returned.
7. `compress_memory()` folds the turn into the digest.
