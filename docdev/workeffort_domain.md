# Work Effort Agent — Generation Document

## Objective

Create the workeffort domain agent under `agents/workeffort/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- **No attached `workeffort.md`.** The generation tool must read
  `ofbiz-knowledge/workeffort.md` (or the OFBiz `workeffort` entity model) before
  generating skill bodies, and mark every invented rule `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Work Effort operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create work effort / task / project | `work` |
| 5.2 | Assign & schedule work effort | `work` |
| 6.1 | Log time entry / timesheet | `time` |
| 6.2 | Approve timesheet | `time` |
| 7.1 | Work effort status transitions | `progress` |
| 7.2 | Work effort reporting | `progress` |
| 8.1 | Close work effort | orchestrator |
| 8.2 | Archive work effort | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/workeffort/server.py FastAPI, port 8101
│
▼
agents/workeffort/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/workeffort/agent.py orchestrator (Deep Agent)
│ route ∈ {work, time, progress, router}
│ verify() → R-WE structural checks
▼
subagents/{work,time,progress}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/workeffort ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:workeffort`.
- **Long-term:** Qdrant collection `ofbiz_workeffort_memories`, digest projected
  to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-WE structural checks listed
under Guard-rails.

## Skills folder structure
agents/workeffort/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── workeffort-domain.md ← authored from
│ ofbiz-knowledge/workeffort.md
│ (guard-rails TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-work/
│ ├── 05.1-work-effort-create.md
│ └── 05.2-work-effort-assign.md
│
├── 06-time/
│ ├── 06.1-time-entry.md
│ └── 06.2-timesheet-approve.md
│
├── 07-progress/
│ ├── 07.1-work-effort-status.md
│ └── 07.2-work-effort-report.md
│
└── 08-closure/
├── 08.1-work-effort-close.md
└── 08.2-work-effort-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
workeffort`, `operation_group`, `operation_type`, `primary_tables`,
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
| `work` | `skills/05-work/05.1-work-effort-create.md` |
| `time` | `skills/06-time/06.1-time-entry.md` |
| `progress` | `skills/07-progress/07.1-work-effort-status.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_work_effort`, `assign_work_effort`,
`create_time_entry`, `approve_timesheet`, `update_work_effort_status`,
`close_work_effort`, `archive_work_effort`.

## Guard-rails (business rules)

**TODO-REVIEW** — no workeffort domain file is attached. Derive only the
following structural invariants from OFBiz `workeffort` entity semantics and
mark each `TODO-REVIEW` until a domain expert signs off:

| Rule | Meaning | Source |
|------|---------|--------|
| R-WE-001 | `work_effort.from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-WE-002 | `time_entry.hours` must be > 0 and ≤ 24 per day per party. | `TODO-REVIEW` |
| R-WE-003 | `timesheet` must be approved before its `time_entry` rows are locked. | `TODO-REVIEW` |
| R-WE-004 | `work_effort_status` cannot return to a terminal status. | `TODO-REVIEW` |
| R-WE-005 | `work_effort_assoc` must not create a cycle. | `TODO-REVIEW` |
| R-WE-IMM | `work_effort` in `WORK_EFFORT_COMPLETED` / `WORK_EFFORT_CANCELLED` is read-only except via reversal. | common |
| R-WE-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for `approve_timesheet`,
  `close_work_effort`, `archive_work_effort`.
- Segregation of duties: timesheet entry and timesheet approval SHOULD use
  different logins.

## OFBiz services used

The generation tool must **confirm each name against
`ofbiz-knowledge/workeffort.md`** before emitting it, and fall back to
`performFind` if the service does not exist:

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Work | `createWorkEffort`, `updateWorkEffort`, `createWorkEffortAssoc`, `createWorkEffortPartyAssignment` | workeffort |
| Time | `createTimeEntry`, `createTimesheet`, `updateTimesheet`, `createTimeEntry` | workeffort |
| Progress | `createWorkEffortStatus`, `updateWorkEffort` | workeffort |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Work Effort agent | **8101** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/workeffort` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`.

## Deployment

```bash
docker build -f agents/workeffort/Dockerfile_workeffort -t ofbiz-workeffort-agent .
docker run -p 8101:8101 --env-file agents/workeffort/.env ofbiz-workeffort-agent
Container runs python server.py, exposes :8101, health-checks /healthz.

Status / follow-ups
No domain file is attached. Before generating skill bodies, author
assets/workeffort-domain.md from ofbiz-knowledge/workeffort.md and mark
every invented rule TODO-REVIEW.

Service names in §"OFBiz services used" must be verified against
ofbiz-knowledge/workeffort.md; record substitutions in the asset file under
a "Service substitutions" section.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-WE tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8101.