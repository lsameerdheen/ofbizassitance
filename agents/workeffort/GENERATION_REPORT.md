# OFBiz Work Effort Generation Report

## 1. Scope

Generated `agents/workeffort/` from `docdev/workeffort_domain.md`, mirroring the
completed `agents/security/` and `agents/humanres/` domains. No file under
`agents/orders/` or `agents/purchaseorder/` was modified.

Delivered:

- runtime: `config.py`, `server.py`, `agent.py`, `agentworkflow.py`,
  `systemonedecition.py`, `memorycompress.py`, `workeffortskills.py`
- subagents: `_common.py`, `_factory.py`, `work_agent.py`, `time_agent.py`,
  `progress_agent.py`
- tools: `tools/ofbiz_tools.py` with `WORK_TOOLS` (6), `TIME_TOOLS` (5),
  `PROGRESS_TOOLS` (2), `CLOSURE_TOOLS` (2)
- skills: `SKILL.md`, `MANIFEST.yaml`, `README.md`, `_shared/00..05`,
  `05-work/`, `06-time/`, `07-progress/`, `08-closure/`,
  `assets/workeffort-domain.md`
- packaging: `.env.example`, `Dockerfile_workeffort`, this report and `README.md`
- frontend: `workeffort` domain entry + 4 quick prompts
- tests: `skills/testing/ofbiz-workeffort/`

## 2. Reconciliation and substitutions

`docdev/workeffort_domain.md` attaches **no domain rule file** and lists services
loosely. The WE-1 … WE-8 substitutions were confirmed against
`ofbiz-knowledge/domains/workeffort.md` and the generated tools in
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/workeffort.py`:

| # | Document assumption | Delivered behaviour |
|---|---------------------|---------------------|
| WE-1 | Work-effort writes on `/mcp/workeffort`, reads on `/mcp/common` | as written |
| WE-2 | `createTimeEntry` listed twice in the Time row | one `create_time_entry` tool; duplicate dropped |
| WE-3 | An archive / delete service | `archive_work_effort` writes `work_effort_attribute(WE_ARCHIVED=Y)`; the row is never deleted |
| WE-4 | `updateWorkEffortStatus` | `createWorkEffortStatus` + `updateWorkEffort(currentStatusId, lastStatusUpdate)` |
| WE-5 | `work_effort.from_date` / `thru_date` | `estimated_start_date` < `estimated_completion_date`, `actual_start_date` < `actual_completion_date`, and the assoc / assignment windows |
| WE-6 | `createWorkEffort` with an auto id | explicit `workEffortId` is required |
| WE-7 | assignment delete | `expireWorkEffortPartyAssignment` closes the row with `thru_date` |
| WE-8 | `time_entry` delete | not emitted; correct with `updateTimeEntry` under an unapproved timesheet |

`R-WE-001` … `R-WE-005` are **derived** from OFBiz `workeffort` entity semantics
and marked `TODO-REVIEW`. `R-WE-IMM` and `R-WE-000` are `common`.

## 3. Routing and approval policy

- Routes: `work`, `time`, `progress`, `router`.
- `_SKILL_FOR`: work → `05.1-work-effort-create.md`, time →
  `06.1-time-entry.md`, progress → `07.1-work-effort-status.md`, router →
  `SKILL.md`.
- `_CLOSURE_SKILL`: `close_work_effort` → `08.1-work-effort-close.md`,
  `archive_work_effort` → `08.2-work-effort-archive.md`.
- `_APPROVAL_ACTIONS` (7): `create_work_effort`, `assign_work_effort`,
  `create_time_entry`, `approve_timesheet`, `update_work_effort_status`,
  `close_work_effort`, `archive_work_effort`, plus every write via R-WE-000.
- `interrupt_on` (3): `approve_timesheet`, `close_work_effort`,
  `archive_work_effort`.
- `_CLOSURE_ACTIONS`: `close_work_effort`, `archive_work_effort`; handled
  deterministically by the orchestrator via `closure_plan()` (needs work effort /
  needs confirmation / execute).

## 4. Compliance controls

- **PII** — `_redact()` + `_PII_KEYS` drop names, descriptions, `special_terms`,
  comments, party names and contact details from every returned row; the memory
  digest carries opaque work-effort / party / timesheet / time-entry / status IDs
  only. `work_effort` is flagged PII-bearing in the knowledge base.
- **Time integrity** — R-WE-002 caps a time entry at 0 < hours ≤ 24 per day per
  party (`_daily_hours` + `_check_hours`); R-WE-003 locks the entries of an
  approved timesheet.
- **Status integrity** — R-WE-004 refuses a return to a terminal status; every
  transition writes `work_effort_status` and syncs `current_status_id` /
  `last_status_update`.
- **Association integrity** — R-WE-005 refuses a self-link or a cycle
  (`_assoc_would_cycle`).
- **Terminal-action confirmation** — `approve_timesheet`, `close_work_effort`
  and `archive_work_effort` are `interrupt_on` actions. Archiving is a marker and
  never deletes a row.
- **Segregation of duties** — the login that approves a timesheet SHOULD differ
  from the login that logged the time; the orchestrator surfaces a conflict.

## 5. Validation performed

- `py -3 -m py_compile` on every runtime, subagent, tool and test `.py` file
  (see §6 of the build log; exit 0).
- No live stack was started and no test suite was executed for this pass; per
  instruction the only validation is syntax checking plus the offline suite that
  ships with the domain (`skills/testing/ofbiz-workeffort/`).

## 6. Known gaps / follow-ups

- All `R-WE-001` … `R-WE-005` semantics are `TODO-REVIEW` and need domain-expert
  sign-off; the open questions are listed in
  `skills/assets/workeffort-domain.md` §7.
- Default enumerations (`WE_DEFAULT_TYPE=TASK`,
  `WE_DEFAULT_ASSIGNMENT_STATUS=PRTYASGN_ASSIGNED`,
  `WE_DEFAULT_ASSOC_TYPE=WORK_EFFORT_DEPENDENCY`, `WE_MAX_HOURS_PER_DAY=24`) are
  configurable placeholders, not signed-off policy.
- `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` is a thin registry stub; the
  existing `src/__tests__/config.test.js` imports helpers the stub does not
  export (pre-existing gap for every domain). The workeffort assertions were
  added consistently with the other domains.
- Set `MCP_BASE_URL` explicitly for end-to-end runs (the frontend talks to
  `:8101`, the MCP server mounts `/mcp/workeffort` on `:8000`).
- `agents/workeffort/tools/ofbiz_tools.py` opens a fresh FastMCP `Client` per
  call, matching the other domain tools; there is no connection pool.
