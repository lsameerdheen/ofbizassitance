---
skill_id: ofbiz-humanres.shared.guard-rails
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `humanres_domain.md` is a table catalogue and states no
> business rules. Every R-HR-001 … R-HR-005 rule in this file is **derived from
> OFBiz entity semantics** and MUST be signed off by a domain expert before it is
> treated as normative. The rule identifiers are stable; the semantics are
> provisional. R-HR-IMM and R-HR-000 are `common` rows: they restate the
> read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createEmployment`, `updateEmployment`, `createEmplPosition`,
`createEmplPositionFulfillment`, `createPayGrade`, `createSalaryStep`,
`createPayHistory`, `createPerfReview`, `createPerfReviewItem`,
`createPerfRatingType`, `createPerfReviewItemType`, `assignTraining`,
`applyTraining`, `updateTrainingStatus`, `createTrainingTypes`,
`createEmplLeave`, `updateEmplLeave`, `updateEmplLeaveStatus`,
`createEmplLeaveType`, `createEmplLeaveReasonType`, `createTerminationReason`,
`createTerminationType`) so that HR and audit side-effects are triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists (payroll close and archive through `expirePayHistory` / `updateEmplLeave` /
`updateTrainingStatus`) and MUST use the documented fields (`thruDate`,
`leaveStatus`).

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `party_id`,
`empl_position_id`, `pay_grade_id`, `salary_step_seq_id`, `perf_review_id`,
`perf_review_item_type_id`, `perf_rating_type_id`, `training_request_id`,
`leave_type_id`, `termination_type_id`, `termination_reason_id` used in a
state-changing call MUST come from the user, from memory, or from a prior read in
the same turn.

**4.1.5** All structural checks (date windows, party existence, pay-grade
existence, pay amount, leave balance, catalogue membership, termination markers)
SHALL be computed by the tool layer, never by the language model.

**4.1.6** There is no HR delete in this agent: a record is retired with Clause 8.2
(`thru_date`), and an employment is ended with Clause 7.2 (termination), never
deleted.

**4.1.7** Every humanres write goes to `/mcp/humanres`; lookups go through
`/mcp/common` `performFind` and the read-only `getPartyLeaveHoursForDate` /
`getCurrentPartyEmploymentData` services on `/mcp/humanres`.

## 4.2 — Employment / leave status (TODO-REVIEW)

The domain document defines **no** status machine and **no** employment `status`
column. The derived markers are:

```
employment:  active (no thru_date, no termination_type_id)
                    │
                    └──► terminate_employment ──► terminated (thru_date + type + reason)  [read-only]

leave:       LEAVE_REQUESTED ──► approve_empl_leave ──► LEAVE_APPROVED
                    │
                    └──► reject_empl_leave ──► LEAVE_REJECTED
```

**4.2.1** An employment is **terminated** when `thru_date` is set **or**
`termination_type_id` is set (H-8). There is no `TERMINATED` status column.

**4.2.2** Leave status is read from `empl_leave.leave_status`. The default on
create is `HR_DEFAULT_LEAVE_STATUS` (`LEAVE_REQUESTED`); approval sets
`HR_LEAVE_APPROVED_STATUS`, rejection sets `HR_LEAVE_REJECTED_STATUS`. The
catalogue is `TODO-REVIEW`.

**4.2.3** A terminated employment is read-only: a write to it SHALL be rejected
except an approved reversal (R-HR-IMM).

**4.2.4** Training approval status defaults to `HR_DEFAULT_TRAINING_APPROVAL_STATUS`
(`TRAINING_REQUESTED`). The catalogue is `TODO-REVIEW`.

**4.2.5** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 — Closure markers (TODO-REVIEW)

**4.3.1** `close_payroll_period` SHALL expire every open `pay_history` row whose
`from_date` falls inside the period window, using `expirePayHistory`, and SHALL
aggregate totals per employee. There is no payroll-period table (H-4).

**4.3.2** `archive_hr_record` SHALL set `thru_date` through the record's own
service (`expirePayHistory` / `updateEmplLeave` / `updateTrainingStatus`) and
SHALL NOT delete the row (H-5).

**4.3.3** Employment SHALL NOT be archived directly: it is ended with Clause 7.2
termination so R-HR-005 / R-HR-IMM keep applying.

**4.3.4** A closed period / archived record is read-only: further writes SHALL be
rejected except a new record starting after the archived `thru_date`.

## 4.4 — Business rules

| Clause | Rule | Source |
|--------|------|--------|
| **4.4.1 (R-HR-001)** | `from_date` MUST be earlier than `thru_date` when both are set. | `TODO-REVIEW` |
| **4.4.2 (R-HR-002)** | A pay amount MUST be > 0 and carry a `pay_grade` reference; the pay grade MUST exist. | `TODO-REVIEW` |
| **4.4.3 (R-HR-003)** | A leave request MUST NOT exceed the remaining balance for its leave type. | `TODO-REVIEW` |
| **4.4.4 (R-HR-004)** | A performance-review item MUST reference a catalogue `perf_review_item_type` and a catalogue `perf_rating_type`. | `TODO-REVIEW` |
| **4.4.5 (R-HR-005)** | A termination MUST carry a `termination_type_id` and a `termination_reason_id`, both catalogued. | `TODO-REVIEW` |
| **4.4.6 (R-HR-IMM)** | A terminated employment (thru_date / termination_type_id set) is read-only except an approved reversal. | `common` |
| **4.4.7 (R-HR-000)** | All writes require `approval_required=true`; the `interrupt_on` subset (`create_pay_history`, `terminate_employment`, `close_payroll_period`) also requires explicit human confirmation. | `common` |

### Where each rule is enforced

| Rule | Tool enforcement | `verify()` enforcement |
|------|------------------|------------------------|
| R-HR-001 | `_validate_window()` in every tool that takes a date window | `intent == "employment"` date-window test |
| R-HR-002 | `_require_pay_grade()` + amount check in `create_employment`, `create_pay_history`, `create_salary_step` | `pay_history` / `salary_step` with `amount <= 0` or missing `pay_grade_id` → violation |
| R-HR-003 | `_leave_balance()` + comparison in `create_empl_leave` (only when `requested_hours` given) | `empl_leave` with `requested_hours > available_hours` or `leave_balance_ok is False` → violation |
| R-HR-004 | `_require_item_type()` + `_require_rating_type()` in `create_perf_review_item` | `perf_review_item` with `item_type_exists is False` / `rating_exists is False` → violation |
| R-HR-005 | `_require_termination_type()` + `_require_termination_reason()` in `terminate_employment` | `termination` with missing type/reason, `*_exists is False`, or `is_terminated is False` → violation |
| R-HR-IMM | `_require_mutable_employment()` in every employment-write tool; `create_pay_history` and `terminate_employment` refuse a terminated employment | `is_terminated is True` on a mutating intent (not `termination`, no `is_reversal`) → violation |
| R-HR-000 | every write tool returns `approval_required: true`; `decide()` sets it for every write | successful write intent with `approval_required is not True` → violation |

## 4.5 — Segregation of duties and approval (normative)

**4.5.1** Performance review (Clause 6.1) and its approval (Clause 8.1 payroll
close, Clause 7.2 termination) SHOULD use different user logins. When the
employee and manager are the same party, `create_perf_review` surfaces
`sod_review_required=true`.

**4.5.2** Leave request (Clause 7.1) and leave approval (also Clause 7.1) SHOULD
be performed by different parties; the approver is recorded in
`approver_party_id`.

**4.5.3** Termination (Clause 7.2) and payroll close (Clause 8.1) SHALL each
require explicit human confirmation (`interrupt_on`).

## 4.6 — Cross-domain and privacy controls

**4.6.1 (PII / HR-data sensitivity)** HR data is personal data (names, salaries,
contact details, SSN, bank details). No tool SHALL log or echo full PII: reads
return opaque party / employment IDs and non-identifying columns only. `_redact`
drops the `_PII_KEYS` set from every returned row; the memory digest carries IDs,
not personal data. The LLM cannot override redaction.

**4.6.2 (Termination / payroll confirmation)** Termination and payroll close are
terminal actions: they require explicit human confirmation via `interrupt_on` and
are never executed from a single ambiguous turn.

**4.6.3** No cross-domain write. The humanres agent writes only humanres records
and never a party, product, order or accounting record.
