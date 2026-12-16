---
name: ofbiz-workeffort-shared-table-map
skill_id: ofbiz-workeffort.shared.table-map
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [4.8]
role: shared
status: normative
description: Table map of the OFBiz Work Effort agent - entities, keys, mounts and the tool that touches each table.
---

# Clause 4.8 — Table Map

Source: `ofbiz-knowledge/domains/workeffort.md` and the per-table docs under
`ofbiz-knowledge/tables/`.

| Table | Primary key | Mount | Read by | Written by |
|-------|-------------|-------|---------|-----------|
| `work_effort` | `work_effort_id` | `/mcp/workeffort` (write) · `/mcp/common` (read) | `get_work_effort`, `_require_work_effort`, `report_work_effort` | `createWorkEffort`, `updateWorkEffort` |
| `work_effort_party_assignment` | (`work_effort_id`, `party_id`, `role_type_id`, `from_date`) | `/mcp/workeffort` · `/mcp/common` | `_work_effort_assignments`, `get_work_effort` | `createWorkEffortPartyAssignment`, `updateWorkEffortPartyAssignment`, `expireWorkEffortPartyAssignment` |
| `work_effort_assoc` | (`work_effort_id_from`, `work_effort_id_to`, `work_effort_assoc_type_id`, `from_date`) | `/mcp/workeffort` · `/mcp/common` | `_assoc_would_cycle` | `createWorkEffortAssoc` |
| `work_effort_status` | (`work_effort_id`, `status_id`, `status_datetime`) | `/mcp/workeffort` · `/mcp/common` | `_work_effort_statuses`, `report_work_effort` | `createWorkEffortStatus` |
| `work_effort_attribute` | (`work_effort_id`, `attr_name`) | `/mcp/workeffort` · `/mcp/common` | `_archived` | `createWorkEffortAttribute` |
| `time_entry` | `time_entry_id` | `/mcp/workeffort` · `/mcp/common` | `_daily_hours`, `_read_time_entry`, `get_timesheet`, `report_work_effort` | `createTimeEntry`, `updateTimeEntry` |
| `timesheet` | `timesheet_id` | `/mcp/workeffort` · `/mcp/common` | `_require_timesheet`, `get_timesheet` | `createTimesheet`, `updateTimesheet` |
| `party` | `party_id` | `/mcp/common` (read) | `_require_party` | — (owned by the party agent) |

## Read-only columns the agent relies on

- `work_effort`: `current_status_id`, `last_status_update`, `percent_complete`,
  `estimated_start_date`, `estimated_completion_date`, `actual_start_date`,
  `actual_completion_date`, `work_effort_parent_id`, `work_effort_type_id`.
- `time_entry`: `hours`, `from_date`, `party_id`, `work_effort_id`,
  `timesheet_id`.
- `timesheet`: `status_id`, `approved_by_user_login_id`.
- `work_effort_status`: `status_id`, `status_datetime`, `reason`,
  `set_by_user_login`.

## Out-of-scope tables

`timesheet_role`, the `work_effort_*_type` / `*_attr` catalogues,
`work_effort_billing`, `work_effort_content`, `work_effort_note`,
`work_effort_event_reminder`, `work_effort_review`, inventory and fixed-asset
assignments are **not** touched by this agent. Routing them is out of scope; the
orchestrator escalates.
