---
name: ofbiz-workeffort-shared-guard-rails
skill_id: ofbiz-workeffort.shared.guard-rails
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: todo-review
description: Normative guard-rails of the OFBiz Work Effort agent - R-WE-001 … R-WE-005, R-WE-IMM, R-WE-000 and PII handling.
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `docdev/workeffort_domain.md` attaches **no domain rule
> file**. Every R-WE-001 … R-WE-005 rule in this file is **derived from OFBiz
> `workeffort` entity semantics** and MUST be signed off by a domain expert
> before it is treated as normative. The rule identifiers are stable; the
> semantics are provisional. R-WE-IMM and R-WE-000 are `common` rows: they
> restate the read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createWorkEffort`, `updateWorkEffort`, `createWorkEffortAssoc`,
`createWorkEffortPartyAssignment`, `expireWorkEffortPartyAssignment`,
`createWorkEffortStatus`, `createTimeEntry`, `updateTimeEntry`,
`createTimesheet`, `updateTimesheet`, `createWorkEffortAttribute`). When a
service is missing, fall back to `performFind` for reads only — never to a raw
update.

**4.1.3** Reads go through `/mcp/common` (`performFind`). Writes go through
`/mcp/workeffort`. There is no cross-domain write in this agent.

## 4.2 — Existence and identity

**4.2.1** `create_work_effort` SHALL reject a `work_effort_id` that already
exists. A work effort is never silently overwritten.

**4.2.2** A `work_effort_parent_id`, a related `work_effort_id` (association), an
assigned `party_id`, a `timesheet_id` and a `time_entry_id` SHALL exist before
the write. The tool layer reads each one and raises on miss.

**4.2.3** A work-effort, party or timesheet identifier is **never invented**. If
the user did not supply it and it cannot be read, the turn is `clarify`.

## 4.3 — Date windows (R-WE-001)

**4.3.1** When both are set, `from_date` MUST be earlier than `thru_date`. The
tool layer raises `R-WE-001` on violation.

**4.3.2** `work_effort` has **no** `from_date` / `thru_date` columns. R-WE-001
applies to `estimated_start_date` < `estimated_completion_date`,
`actual_start_date` < `actual_completion_date`, and the windows on
`work_effort_assoc` (`from_date`, `thru_date`) and `work_effort_party_assignment`
(`from_date`, `thru_date`).

## 4.4 — Time integrity (R-WE-002 / R-WE-003)

**4.4.1** A `time_entry.hours` MUST be greater than `0` and MUST NOT exceed the
per-day maximum (`WE_MAX_HOURS_PER_DAY`, default 24). The party's **same-day
total** across all `time_entry` rows MUST also stay ≤ 24 (R-WE-002).

**4.4.2** An approved `timesheet` (`status_id = TS_APPROVED`) locks its
`time_entry` rows: no insert, update or delete under it (R-WE-003). Reopening a
timesheet requires an approved reversal and is out of scope for the tools.

**4.4.3** Segregation of duties: the login that approves a timesheet SHOULD
differ from the login that logged the time.

## 4.5 — Status integrity (R-WE-004 / R-WE-IMM)

**4.5.1** A work effort MUST NOT return to a terminal status. Once a
`work_effort_status` row exists with `WORK_EFFORT_COMPLETED` or
`WORK_EFFORT_CANCELLED`, a further transition into a terminal status is refused
(R-WE-004).

**4.5.2** A work effort whose `current_status_id` is terminal is **read-only**
(R-WE-IMM): update, assign, unassign and status writes are refused unless the
turn carries an explicit `is_reversal=true` after approval.

**4.5.3** Every status transition writes a `work_effort_status` row **and**
updates `work_effort.current_status_id` / `last_status_update` in the same
operation. A half-written transition is a violation.

## 4.6 — Association integrity (R-WE-005)

**4.6.1** A `work_effort_assoc` MUST NOT link a work effort to itself.

**4.6.2** A new association MUST NOT close a cycle in the work-effort graph for
its `work_effort_assoc_type_id`. The tool walks the existing `from → to` edges
and refuses when the target can already reach the source.

## 4.7 — PII and immutability

**4.7.1** `work_effort` is PII-bearing. No tool may return, log or persist a
work-effort name, description, `special_terms`, comment, party name or contact
detail in the digest; the reply carries opaque IDs and the structural columns
the tools already return.

**4.7.2** No work-effort, assignment, association, status or time-entry row is
ever deleted. Expiry closes a row with `thru_date`; archive writes a marker.

**4.7.3** R-WE-000: every write sets `approval_required=true`. The `interrupt_on`
subset (`approve_timesheet`, `close_work_effort`, `archive_work_effort`) also
requires explicit human confirmation.
