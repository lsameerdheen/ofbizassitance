---
name: ofbiz-workeffort-shared-compliance
skill_id: ofbiz-workeffort.shared.compliance
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [9]
role: shared
status: normative
description: Compliance note for the OFBiz Work Effort agent - PII, time-and-labour records, terminal-action confirmation and segregation of duties.
---

# Clause 9 — Compliance: PII, Time Records, Terminal Actions & Segregation

`docdev/workeffort_domain.md` requires a compliance note for this domain. Work
effort is the record of who did what, when and for how long, so PII handling,
time-record integrity, terminal-action confirmation and segregation of duties
are first-class controls, not advice.

## 9.1 — PII is mandatory to control

`work_effort` is flagged **PII-bearing** in the knowledge base; `timesheet` and
`time_entry` attach a party to hours worked.

| Data class | Examples | Handling |
|-----------|----------|----------|
| Work-effort content | `work_effort_name`, `description`, `special_terms` | never copied into the memory digest; returned only from a read the user asked for |
| Party identity | `party_id`, names, contact mechanisms | `party_id` only; names and contacts are never joined in or echoed |
| Time records | `hours`, `from_date`, `comments` | numeric / date values and opaque IDs only |
| Approval identity | `approved_by_user_login_id`, `set_by_user_login` | an opaque login id; never a credential |

`tools/ofbiz_tools.py` keeps a `_PII_KEYS` denylist and a `_redact()` helper; the
memory digest never carries a name, description or comment.

## 9.2 — Time-record integrity

A `time_entry` is a labour record. R-WE-002 (0 < hours ≤ 24 per day per party) and
R-WE-003 (an approved timesheet locks its entries) exist so that hours cannot be
silently inflated or rewritten after approval. The agent never deletes a
`time_entry`: corrections are updates under an unapproved timesheet.

## 9.3 — Terminal actions require explicit confirmation

`close_work_effort`, `archive_work_effort` and `approve_timesheet` are in
`interrupt_on`. The Python orchestrator asks the human to confirm before running
them; a closure or approval is never inferred from tone. Archiving never deletes
data — it writes a `WE_ARCHIVED=Y` marker so the effort stays auditable.

## 9.4 — Segregation of duties

- The login that approves a timesheet SHOULD differ from the login that logged the
  time. The tool records `approved_by_user_login_id`; the orchestrator surfaces a
  conflict instead of overriding it.
- A turn that moves a work effort to a terminal status SHOULD not also approve a
  timesheet (R-WE-006-style separation; `TODO-REVIEW` — derived).

## 9.5 — Approval flag

R-WE-000: every write sets `approval_required=true`. A reply that reports a write
without the flag fails `verify()`.
