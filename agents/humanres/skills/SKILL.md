---
name: ofbiz-humanres-domain
skill_id: ofbiz-humanres.router
description: >
  OFBiz human-resources domain skill set: employment relationships and
  positions, pay grades / salary steps / pay history, performance reviews and
  their items, training assignment and approval, leave requests and their
  approval, termination (type + reason), plus orchestrator-owned payroll-period
  close / HR record archive. Includes the R-HR guard-rails (TODO-REVIEW) derived
  from OFBiz entity semantics.
---

# Human Resources Domain Skills

## Overview

The Human Resources domain manages the employee lifecycle in the ERP: employment
relationships and the positions they fill; pay grades, salary steps and pay
history; performance reviews and their items; training assignment and approval;
leave requests and their approval; and termination. The source document
(`docdev/humanres_domain.md` / `humanres.md`) is a **table catalogue only**: it
states no business rules, state machine or formulas, so every guard-rail below is
derived from OFBiz entity semantics and marked `TODO-REVIEW`.

HR data is sensitive personal data (PII). No tool logs or echoes full PII: read
replies return opaque party / employment IDs and non-identifying HR columns only.

### Ports

- **Port 8097** - Human Resources agent (default)
- **Port 8000** - OFBiz MCP server, mounts `/mcp/humanres` and `/mcp/common`

### Routes

| Route | Owns |
|-------|------|
| `employment` | employment relationships, positions, pay grades, salary steps, pay history |
| `performance` | performance reviews and items, training assignment and approval |
| `leave` | leave requests and approval, termination (type + reason), catalogues |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

`approval_required=true` for the eight listed operations, and for every write via
R-HR-000:

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_employment | `create_employment` |
| 2 | create_pay_history | `create_pay_history` |
| 3 | create_perf_review | `create_perf_review` |
| 4 | create_person_training | `create_person_training` |
| 5 | create_empl_leave | `create_empl_leave` |
| 6 | terminate_employment | `terminate_employment` |
| 7 | close_payroll_period | `close_payroll_period` |
| 8 | archive_hr_record | `archive_hr_record` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `create_pay_history` | writes a salary row (irreversible, sensitive) |
| 2 | `terminate_employment` | terminal HR action (ends employment) |
| 3 | `close_payroll_period` | closes a payroll period (terminal) |

`create_employment`, `create_perf_review`, `create_person_training`,
`create_empl_leave` and `archive_hr_record` are approval-gated but not
interrupt-gated: they create or retire a record rather than ending an employment
or closing a pay period.

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`. R-HR-001 …
R-HR-005 are **TODO-REVIEW** because the domain document states none; they are
derived only from OFBiz entity constraints. R-HR-IMM and R-HR-000 are `common`
rows.

| Rule | Meaning |
|------|---------|
| **R-HR-001** | Every `from_date` must be earlier than `thru_date` when both are set (employment, position, pay history, salary step, leave, training). |
| **R-HR-002** | A pay amount must be greater than zero and carry a `pay_grade` reference; the pay grade must exist. |
| **R-HR-003** | A leave request must not exceed the remaining balance for its leave type (via `getPartyLeaveHoursForDate`). |
| **R-HR-004** | A performance-review item must reference a catalogue `perf_review_item_type` and a catalogue `perf_rating_type`. |
| **R-HR-005** | A termination requires a `termination_type_id` and a `termination_reason_id`, both present in their catalogues. |
| **R-HR-IMM** | A terminated employment (thru_date or termination_type_id set) is read-only except via an approved reversal. |
| **R-HR-000** | Every write requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

---

## Subskills Structure

### Employment Clause: 05-employment/

- `05.1-employment-create.md` - create / update an employment, manage positions,
  fill a position (R-HR-001, R-HR-IMM, R-HR-000).
- `05.2-pay-grade-history.md` - pay grades, salary steps and pay history
  (R-HR-002, R-HR-IMM).

### Performance Clause: 06-performance/

- `06.1-perf-review.md` - create a performance review and add review items
  (R-HR-004).
- `06.2-person-training.md` - assign / request training and approve or reject a
  training request (R-HR-001).

### Leave & Termination Clause: 07-leave/

- `07.1-leave-request.md` - create / update / approve / reject a leave request
  (R-HR-003).
- `07.2-termination.md` - terminate an employment with a catalogued type and
  reason (R-HR-005, R-HR-IMM).

### Closure Clause: 08-closure/ (orchestrator-owned)

- `08.1-payroll-close.md` - close a payroll period over a date window.
- `08.2-hr-archive.md` - archive HR records by setting `thru_date`.

---

## Service Substitutions

The domain document maps every service to the `humanres` MCP domain. The
generated server confirms the mount but several service names differ from the
document (or are absent). Each substitution is repeated in the relevant clause
and in `assets/humanres-domain.md`.

| Original assumption | Workaround | Notes |
|---------------------|------------|-------|
| `createSalaryStepNew` | `createSalaryStep` | H-1: the generated service writes `salary_step_new` |
| `createPersonTraining` | `assignTraining` (request: `applyTraining`) | H-2: both write `person_training` |
| `terminate_employment` service | `updateEmployment(terminationTypeId, terminationReasonId, thruDate)` | H-3: there is no termination record table |
| `close_payroll_period` service | `expirePayHistory` on every open `pay_history` row in the window | H-4: there is no payroll-period table |
| `archive_hr_record` service | set `thru_date` via the record's own service (`expirePayHistory` / `updateEmplLeave` / `updateTrainingStatus`) | H-5: nothing is deleted; employment uses termination |
| R-HR-004 "score in range" | catalogue-only validation: rating in `perf_rating_type`, item type in `perf_review_item_type` | H-6: `perf_review_item` has no score column |
| R-HR-003 leave balance | `getPartyLeaveHoursForDate(partyId, leaveTypeId, fromDate)`; compare only when hours are supplied | H-7: `empl_leave` has no hours column |
| R-HR-IMM "employment in TERMINATED" | terminated = `through_date` set or `termination_type_id` set | H-8: `employment` has no status column |
| `createTerminationType` | kept alongside `createTerminationReason` | H-9: R-HR-005 needs a type; the doc lists only the reason service |
| leave approval via `updateEmplLeave` | `updateEmplLeaveStatus` (kept alongside `updateEmplLeave`) | H-10 |

---

## State Machine

The domain document defines **no** state machine. A leave request moves through
the `empl_leave.leave_status` catalogue (requested → approved / rejected); an
employment is terminated when `thru_date` or `termination_type_id` is set. The
derived markers are `TODO-REVIEW` in `_shared/02-guard-rails.md`.

```
employment:  active (no thru_date, no termination_type_id)
                    │
                    └──► terminate_employment ──► terminated (thru_date + type + reason)  [read-only]

leave:       LEAVE_REQUESTED ──► approve_empl_leave ──► LEAVE_APPROVED
                    │
                    └──► reject_empl_leave ──► LEAVE_REJECTED
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no scoring or forecasting computation.
The only derived values are structural: the date-window test (R-HR-001), the
leave-balance comparison (R-HR-003), the catalogue-existence checks (R-HR-004 /
R-HR-005), and the payroll-period aggregate (Clause 8.1).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (employment / performance / leave / closure
  groups)
- **Memory**: `memorycompress.py` for ID compression (party, employment, pay
  grade, performance review, training request, leave)

---

## Testing

The offline suite lives at `skills/testing/ofbiz-humanres/`; run:

```powershell
py -3 skills/testing/ofbiz-humanres/tests/run.py
```

Only syntax validation is performed for this generation pass beyond that suite
(`py -3 -m py_compile`); see `agents/humanres/GENERATION_REPORT.md` §6.
