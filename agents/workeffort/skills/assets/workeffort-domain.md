---
name: ofbiz-workeffort-assets-domain
skill_id: ofbiz-workeffort.assets.domain
parent_spec: OFBiz-WORKEFFORT-CS-1.0
role: asset
status: todo-review
description: Authored work-effort domain notes - table catalogue, mount map, service substitutions and TODO-REVIEW guard-rails.
---

# Work Effort Domain — Source Notes

**No `workeffort.md` domain file is attached to `docdev/workeffort_domain.md`.**
This asset is authored from `ofbiz-knowledge/domains/workeffort.md`, the per-table
docs under `ofbiz-knowledge/tables/`, and the generated MCP tools in
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/workeffort.py`. Every rule and every
substitution below is `TODO-REVIEW` until a domain expert signs off.

## 1 — Table catalogue (in scope)

| Table | Columns | Primary key | Used for |
|-------|---------|-------------|----------|
| `work_effort` | 56 | `work_effort_id` | task / project record, planning dates, current status, percent complete |
| `work_effort_party_assignment` | 18 | (`work_effort_id`, `party_id`, `role_type_id`, `from_date`) | who is assigned, in which role, for which window |
| `work_effort_assoc` | 10 | (`work_effort_id_from`, `work_effort_id_to`, `work_effort_assoc_type_id`, `from_date`) | typed link between two work efforts |
| `work_effort_status` | 9 | (`work_effort_id`, `status_id`, `status_datetime`) | append-only status-transition history |
| `work_effort_attribute` | 8 | (`work_effort_id`, `attr_name`) | archive marker (`WE_ARCHIVED=Y`) |
| `time_entry` | 16 | `time_entry_id` | hours a party logs against a work effort |
| `timesheet` | 12 | `timesheet_id` | party's date-ranged time bundle and approval status |

Out of scope: `timesheet_role`, the `work_effort_*_type` / `*_attr` catalogues,
`work_effort_billing`, `work_effort_content`, `work_effort_note`,
`work_effort_event_reminder`, `work_effort_review`, `work_effort_skill_standard`,
inventory and fixed-asset assignments, `work_effort_search_*`.

## 2 — Mount map

| Operation | Mount | Service |
|-----------|-------|---------|
| Create / update work effort | `/mcp/workeffort` | `createWorkEffort`, `updateWorkEffort` |
| Assign / re-date a party | `/mcp/workeffort` | `createWorkEffortPartyAssignment`, `updateWorkEffortPartyAssignment` |
| Unassign | `/mcp/workeffort` | `expireWorkEffortPartyAssignment` |
| Link work efforts | `/mcp/workeffort` | `createWorkEffortAssoc` |
| Status transition | `/mcp/workeffort` | `createWorkEffortStatus` + `updateWorkEffort` |
| Log / update time | `/mcp/workeffort` | `createTimeEntry`, `updateTimeEntry` |
| Create / approve a timesheet | `/mcp/workeffort` | `createTimesheet`, `updateTimesheet` |
| Archive marker | `/mcp/workeffort` | `createWorkEffortAttribute` |
| Any read | `/mcp/common` | `performFind` |
| Party existence | `/mcp/common` | `performFind` on `Party` |

## 3 — Service substitutions

The generation document lists services loosely and repeats one. Each entry below
is mirrored in the relevant clause and in `skills/SKILL.md`.

| # | Original assumption | Substitution | Reason |
|---|---------------------|--------------|--------|
| WE-1 | Work-effort operations on `/mcp/workeffort`, lookups on `/mcp/common` | as written | both mounts exist in `server.py` |
| WE-2 | `createTimeEntry` appears twice in the Time row | one `create_time_entry` tool | duplicate dropped |
| WE-3 | An archive / delete work-effort service | `archive_work_effort` writes `work_effort_attribute(WE_ARCHIVED=Y)`; the row is never deleted | no archive or delete service exists (Clause 8.2) |
| WE-4 | `updateWorkEffortStatus` | `createWorkEffortStatus` then `updateWorkEffort(currentStatusId, lastStatusUpdate)` | no such service exists |
| WE-5 | `work_effort.from_date` / `thru_date` | `estimated_start_date` / `estimated_completion_date`, `actual_start_date` / `actual_completion_date`, and the assoc / assignment windows | `work_effort` has no `from_date` / `thru_date` columns |
| WE-6 | `createWorkEffort` with an auto id | explicit `workEffortId` is required | the service accepts one; the caller must never get an unknown identifier |
| WE-7 | A `work_effort_party_assignment` delete | `expireWorkEffortPartyAssignment` closes the row with `thru_date` | assignments are never deleted |
| WE-8 | A `time_entry` delete | unsupported; correct via `updateTimeEntry` under an unapproved timesheet | no delete tool is emitted, R-WE-003 |

## 4 — Guard-rails (TODO-REVIEW)

| Rule | Meaning | Status |
|------|---------|--------|
| R-WE-001 | `from_date < thru_date` on every window (`estimated_*`, `actual_*`, assoc, assignment) | TODO-REVIEW |
| R-WE-002 | `time_entry.hours` > 0 and ≤ 24 per day per party | TODO-REVIEW |
| R-WE-003 | An approved timesheet locks its `time_entry` rows | TODO-REVIEW |
| R-WE-004 | A work effort cannot return to a terminal status | TODO-REVIEW |
| R-WE-005 | A `work_effort_assoc` must not create a cycle (including a self-link) | TODO-REVIEW |
| R-WE-IMM | `WORK_EFFORT_COMPLETED` / `WORK_EFFORT_CANCELLED` is read-only except an approved reversal | common |
| R-WE-000 | Every write sets `approval_required=true` | common |

## 5 — State machine (derived, TODO-REVIEW)

```
work_effort:  WORK_EFFORT_CREATED → WORK_EFFORT_PLANNED → WORK_EFFORT_IN_PROGRESS
                                            │                    │
                                            │                    ├─► WORK_EFFORT_COMPLETED [terminal]
                                            │                    └─► WORK_EFFORT_CANCELLED [terminal]
                                            └─► close_work_effort (8.1) ─► WORK_EFFORT_COMPLETED
                                                                              └─► archive_work_effort (8.2) ─► WE_ARCHIVED=Y (row kept)

timesheet:    TS_CREATED ─► TS_APPROVED     [locks time_entry, R-WE-003]
assignment:   active ─► expireWorkEffortPartyAssignment ─► expired (thru_date set)
association:  from ─► to                    [acyclic, R-WE-005]
```

The domain document defines **no** state machine; the status names above are the
standard OFBiz `WorkEffortStatus` enumerations and are configurable via
`WE_TERMINAL_STATUSES`.

## 6 — PII

`work_effort` is flagged **PII-bearing**. The agent returns opaque IDs plus the
structured columns the tools expose (status, dates, percent complete, hours,
counts). It never returns or persists a work-effort name, description,
`special_terms`, comment, party name or contact detail in the memory digest.

## 7 — Open items for domain review

1. Confirm the terminal-status set used by R-WE-004 / R-WE-IMM
   (`WORK_EFFORT_COMPLETED`, `WORK_EFFORT_CANCELLED`).
2. Confirm the default assignment role (`ASSIGNEE`), assignment status
   (`PRTYASGN_ASSIGNED`), work-effort type (`TASK`) and association type
   (`WORK_EFFORT_DEPENDENCY`).
3. Confirm the per-day hours cap of 24 (`WE_MAX_HOURS_PER_DAY`).
4. Confirm that archiving is a marker, not a deletion, and that a cancelled
   work effort may be archived.
5. Confirm the segregation-of-duties requirement between time logging and
   timesheet approval.
