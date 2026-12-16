# Human Resources Agent — Generation Document

## Objective

Create the humanres domain agent under `agents/humanres/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `humanres.md` — **table catalogue only** (employment, pay grades,
  performance reviews, resumes, training). No business-operations/rules section
  attached. Guard-rails must be derived and marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Human Resources operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Manage employment & position | `employment` |
| 5.2 | Manage pay grade & pay history | `employment` |
| 6.1 | Performance review cycle | `performance` |
| 6.2 | Training & person training records | `performance` |
| 7.1 | Leave request & approval | `leave` |
| 7.2 | Termination processing | `leave` |
| 8.1 | Close payroll period | orchestrator |
| 8.2 | Archive HR records | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/humanres/server.py FastAPI, port 8097
│
▼
agents/humanres/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/humanres/agent.py orchestrator (Deep Agent)
│ route ∈ {employment, performance, leave, router}
│ verify() → R-HR structural checks
▼
subagents/{employment,performance,leave}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/humanres ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:humanres`.
- **Long-term:** Qdrant collection `ofbiz_humanres_memories`, digest projected
  to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-HR structural checks listed
under Guard-rails.

## Skills folder structure
agents/humanres/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── humanres-domain.md ← distilled from humanres.md
│ (table catalogue only; guard-rails
│ TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md ← PII / GDPR note
│
├── 05-employment/
│ ├── 05.1-employment-create.md
│ └── 05.2-pay-grade-history.md
│
├── 06-performance/
│ ├── 06.1-perf-review.md
│ └── 06.2-person-training.md
│
├── 07-leave/
│ ├── 07.1-leave-request.md
│ └── 07.2-termination.md
│
└── 08-closure/
├── 08.1-payroll-close.md
└── 08.2-hr-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
humanres`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

## Routing policy

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` |
| domain confidence < 0.55 | `router` |
| otherwise | the identified subagent |

`_SKILL_FOR`:

| Route | Skill file |
|-------|-----------|
| `employment` | `skills/05-employment/05.1-employment-create.md` |
| `performance` | `skills/06-performance/06.1-perf-review.md` |
| `leave` | `skills/07-leave/07.1-leave-request.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_employment`, `create_pay_history`,
`create_perf_review`, `create_person_training`, `create_empl_leave`,
`terminate_employment`, `close_payroll_period`, `archive_hr_record`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `humanres.md`. Derive only
the following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-HR-001 | `employment.from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-HR-002 | `pay_history.salary` / `amount` must be > 0 and require a `pay_grade` reference. | `TODO-REVIEW` |
| R-HR-003 | `empl_leave` request cannot exceed remaining leave balance for the leave type. | `TODO-REVIEW` |
| R-HR-004 | `perf_review_item` must reference a `perf_review_item_type` and score within the type's range. | `TODO-REVIEW` |
| R-HR-005 | `termination` requires `termination_type` and `termination_reason`. | `TODO-REVIEW` |
| R-HR-IMM | `employment` in `TERMINATED` is read-only except via reversal. | common |
| R-HR-000 | All writes require `approval_required=true`. | common |

Additional controls:

- **PII/HR data**: `_shared/05-compliance.md` must state that `person`, `party`
  PII and salary data are sensitive; no skill may log or echo full PII in
  message content. Enforced in tools.
- Human confirmation (`interrupt_on` in `agent.py`) for `create_pay_history`,
  `terminate_employment`, `close_payroll_period`.
- Segregation of duties: performance-review entry and approval SHOULD use
  different logins.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Employment | `createEmployment`, `createEmplPosition`, `createEmplPositionFulfillment`, `updateEmployment` | humanres |
| Pay | `createPayHistory`, `createPayGrade`, `createSalaryStepNew` | humanres |
| Performance | `createPerfReview`, `createPerfReviewItem`, `createPersonTraining` | humanres |
| Leave | `createEmplLeave`, `updateEmplLeave`, `createTerminationReason` | humanres |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Human Resources agent | **8097** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/humanres` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/humanres/Dockerfile_humanres -t ofbiz-humanres-agent .
docker run -p 8097:8097 --env-file agents/humanres/.env ofbiz-humanres-agent
Container runs python server.py, exposes :8097, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/humanres-domain.md from humanres.md + OFBiz service
definitions, and mark every invented rule TODO-REVIEW.

PII handling must be reviewed before shipping; add a redaction layer in
tools/ofbiz_tools.py for party PII fields.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-HR tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8097.