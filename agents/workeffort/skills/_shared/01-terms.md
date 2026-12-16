---
name: ofbiz-workeffort-shared-terms
skill_id: ofbiz-workeffort.shared.terms
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [2]
role: shared
status: normative
description: Glossary of work-effort terms used by the OFBiz Work Effort agent.
---

# Clause 2 — Terms

| Term | Meaning |
|------|---------|
| **work effort** | A `work_effort` row: any unit of work — task, project, activity, production run. `work_effort_id` is its primary key. |
| **task / project** | A work effort distinguished only by `work_effort_type_id`; the agent never invents a type. |
| **parent work effort** | The `work_effort_parent_id` of a work effort: its place in the task / project hierarchy. |
| **assignment** | A `work_effort_party_assignment` row: a date-ranged assignment of one party in one role to one work effort. |
| **active** (assignment / assoc) | A row with no `thru_date`, or a `thru_date` in the future. |
| **association** | A `work_effort_assoc` row: a typed, date-ranged link `work_effort_id_from → work_effort_id_to`. |
| **status transition** | A `work_effort_status` row: the status a work effort moved into, when, by which login, and why. |
| **current status** | `work_effort.current_status_id`, kept in sync with the latest transition. |
| **terminal status** | `WORK_EFFORT_COMPLETED` or `WORK_EFFORT_CANCELLED` (configurable via `WE_TERMINAL_STATUSES`). |
| **time entry** | A `time_entry` row: hours one party logged against one work effort on one date. |
| **timesheet** | A `timesheet` row: a date-ranged bundle of time entries for one party. |
| **approved timesheet** | A timesheet whose `status_id` is `TS_APPROVED`; its time entries are locked (R-WE-003). |
| **locked** | A record that may no longer be inserted, updated or deleted outside an approved reversal. |
| **archive** | A marker (`work_effort_attribute` `WE_ARCHIVED=Y`); it never deletes the row. |
| **closure** | Clause 8: close a work effort (8.1) then optionally archive it (8.2). |
| **PII-bearing** | `work_effort` is flagged PII-bearing; the agent returns and remembers IDs, never names / descriptions / comments. |
