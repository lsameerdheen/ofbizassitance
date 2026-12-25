---
name: ofbiz-workeffort-domain
skill_id: ofbiz-workeffort.router
description: >
  OFBiz work-effort domain skill set: work efforts (tasks / projects), party
  assignment and scheduling, work-effort associations, time entries and
  timesheets, timesheet approval, work-effort status transitions, reporting,
  closure and archival. Includes the R-WE guard-rails (TODO-REVIEW) derived from
  OFBiz entity semantics.
---

# Work Effort Domain Skills

## Overview

The Work Effort domain plans and tracks work: it creates and maintains **work
efforts** (tasks, projects, activities), assigns and schedules the parties that
perform them, links work efforts with **associations**, logs **time entries**
against a work effort, groups time into **timesheets**, approves a timesheet so
its entries lock, moves a work effort through its **statuses**, reports on the
effort and its time, and finally closes and archives it.

`docdev/workeffort_domain.md` attaches **no domain rule file**. It lists only the
structural invariants R-WE-001 … R-WE-005 and marks each `TODO-REVIEW` until a
domain expert signs off. R-WE-IMM and R-WE-000 are `common` rows. Every rule in
this tree is therefore derived from OFBiz `workeffort` entity semantics (see
`_shared/02-guard-rails.md` and `assets/workeffort-domain.md`).

`work_effort` is flagged as **PII-bearing** in the knowledge base. The agent
returns and remembers opaque work-effort / party / timesheet / time-entry /
status IDs and the planning columns the tools expose; it never copies work-effort
names, descriptions, comments, party names or contact details into the memory
digest.

### Ports

- **Port 8101** - Work Effort agent (default)
- **Port 8000** - OFBiz MCP server; writes go to `/mcp/workeffort`, reads to
  `/mcp/common` (`performFind`).

### Routes

| Route | Owns |
|-------|------|
| `work` | work efforts, assignments / scheduling, work-effort associations |
| `time` | time entries, timesheets, timesheet approval |
| `progress` | work-effort status transitions and reporting |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

`approval_required=true` for the listed operations, and for every write via
R-WE-000:

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_work_effort | `create_work_effort` |
| 2 | assign_work_effort | `assign_work_effort` |
| 3 | create_time_entry | `create_time_entry` |
| 4 | approve_timesheet | `approve_timesheet` |
| 5 | update_work_effort_status | `update_work_effort_status` |
| 6 | close_work_effort | `close_work_effort` |
| 7 | archive_work_effort | `archive_work_effort` |

`update_work_effort`, `unassign_work_effort`, `link_work_efforts`,
`update_time_entry` and `create_timesheet` are writes too, so R-WE-000 applies
even though they are not in the source document's short list.

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `approve_timesheet` | Clause 6.2 - locks every time entry in the timesheet (R-WE-003) |
| 2 | `close_work_effort` | Clause 8.1 - terminal for the work effort (R-WE-IMM) |
| 3 | `archive_work_effort` | Clause 8.2 - archival marker, and the effort must already be terminal |

`create_work_effort`, `assign_work_effort`, `create_time_entry` and
`update_work_effort_status` are approval-gated but not interrupt-gated: they are
ordinary writes that the approval flag covers.

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`.
R-WE-001 … R-WE-005 are **TODO-REVIEW** because the domain document attaches no
rule file; they are derived only from OFBiz entity constraints. R-WE-IMM and
R-WE-000 are `common` rows.

| Rule | Meaning |
|------|---------|
| **R-WE-001** | `from_date < thru_date` when both are set. `work_effort` has no `from_date` / `thru_date`; the test applies to `estimated_start_date` < `estimated_completion_date`, `actual_start_date` < `actual_completion_date`, and the windows on `work_effort_assoc` / `work_effort_party_assignment`. |
| **R-WE-002** | `time_entry.hours` must be > 0 and ≤ 24 per day per party. |
| **R-WE-003** | An approved `timesheet` locks its `time_entry` rows; no insert, update or delete under an approved sheet. |
| **R-WE-004** | `work_effort_status` cannot return a work effort to a terminal status. |
| **R-WE-005** | `work_effort_assoc` must not create a cycle (including a self-link). |
| **R-WE-IMM** | A work effort in `WORK_EFFORT_COMPLETED` / `WORK_EFFORT_CANCELLED` is read-only except via an approved reversal. |
| **R-WE-000** | Every write requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

---

## Subskills Structure

### Work Clause: 05-work/

- `05.1-work-effort-create.md` - create / update a work effort (R-WE-001,
  R-WE-IMM).
- `05.2-work-effort-assign.md` - assign / schedule / unassign a party and link
  work efforts (R-WE-001, R-WE-005, R-WE-IMM).

### Time Clause: 06-time/

- `06.1-time-entry.md` - log or update a time entry, create a timesheet
  (R-WE-002, R-WE-003).
- `06.2-timesheet-approve.md` - approve a timesheet and lock its entries
  (R-WE-003, segregation of duties).

### Progress Clause: 07-progress/

- `07.1-work-effort-status.md` - add a work-effort status transition
  (R-WE-004, R-WE-IMM).
- `07.2-work-effort-report.md` - report on a work effort, its assignments, status
  history and time.

### Closure Clause: 08-closure/ (orchestrator-owned)

- `08.1-work-effort-close.md` - close / complete a work effort (R-WE-IMM).
- `08.2-work-effort-archive.md` - archive with a `work_effort_attribute` marker;
  the row is never deleted.

---

## Service Substitutions

`workeffort_domain.md` lists services loosely. Each substitution is repeated in
the relevant clause and in `assets/workeffort-domain.md`.

| Original assumption | Workaround | Notes |
|---------------------|------------|-------|
| Work-effort writes on `/mcp/workeffort`, reads on `/mcp/common` | as written | WE-1: both mounts exist |
| `createTimeEntry` listed twice in the Time row | one `create_time_entry` tool | WE-2: duplicate dropped |
| An archive / delete work-effort service | `archive_work_effort` writes `work_effort_attribute(WE_ARCHIVED=Y)`; the row is never deleted | WE-3: Clause 8.2 |
| `updateWorkEffortStatus` | `createWorkEffortStatus` + `updateWorkEffort(currentStatusId, lastStatusUpdate)` | WE-4: no such service |
| `work_effort.from_date` / `thru_date` | `estimated_*` / `actual_*` date pairs and the assoc / assignment windows | WE-5: those columns do not exist on `work_effort` |
| `createWorkEffort` with no id | explicit `workEffortId` is required | WE-6 |
| `work_effort_party_assignment` delete | `expireWorkEffortPartyAssignment` closes the row | the assignment is never deleted |
| `createWorkEffortAssoc` service | `create_work_effort_assoc` writes the association row with from/thru dates | WE-7: association links are rows, not deletes |
| `createWorkEffortAttribute` service | `createWorkEffortAttribute` to set `WE_ARCHIVED=Y` marker for archival | WE-8: archival marker service |

---

## State Machine

The domain document defines **no** state machine; this is a derived marker set,
`TODO-REVIEW` in `_shared/02-guard-rails.md`.

```
work_effort:  WORK_EFFORT_CREATED
                    │
                    ├──► WORK_EFFORT_PLANNED ──► WORK_EFFORT_IN_PROGRESS
                    │                                  │
                    │                                  ├──► WORK_EFFORT_COMPLETED  [terminal, R-WE-IMM]
                    │                                  └──► WORK_EFFORT_CANCELLED  [terminal, R-WE-IMM]
                    │
                    └──► close_work_effort (8.1) ──► WORK_EFFORT_COMPLETED
                                                              │
                                                              └──► archive_work_effort (8.2) ──► WE_ARCHIVED=Y (row kept)

timesheet:    TS_CREATED ──► TS_APPROVED  [locks time_entry, R-WE-003]

assignment:   active (no thru_date) ──► expireWorkEffortPartyAssignment ──► expired (thru_date set)

association:  from ──► to   [acyclic, R-WE-005]
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no scoring or forecasting computation.
The only derived values are structural: the date-window test (R-WE-001), the
per-day hours total (R-WE-002), the approved-timesheet lock (R-WE-003), the
terminal-status test (R-WE-004), the association cycle test (R-WE-005) and the
reporting aggregation (Clause 7.2).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (work / time / progress / closure groups)
- **Memory**: `memorycompress.py` for ID compression (work effort, party,
  timesheet, time entry, status)

---

## Testing

The offline suite lives at `skills/testing/ofbiz-workeffort/`; run:

```powershell
py -3 skills/testing/ofbiz-workeffort/tests/run.py
```

Only syntax validation is performed for this generation pass beyond that suite
(`py -3 -m py_compile`); see `agents/workeffort/GENERATION_REPORT.md` §6.
