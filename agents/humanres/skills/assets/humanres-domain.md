# Human Resources Domain — Source Notes

Source documents:

- `docdev/humanres_domain.md` — authoritative generation spec (clauses, routes,
  rules, services, ports). **Table catalogue only.**
- `ofbiz-knowledge/domains/humanres.md` — domain overview.
- `ofbiz-knowledge/tables/*.md` — column catalogue (employment, pay_history,
  empl_leave, perf_review_item, person_training, …).
- `ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/humanres.py` — generated service
  signatures for `/mcp/humanres` (126 services).

## Tables the domain document names

| Area | Tables |
|------|--------|
| Employment | `employment`, `empl_position`, `empl_position_fulfillment`, `empl_position_type`, `empl_position_reporting_struct`, `empl_position_responsibility`, `empl_position_class_type` |
| Pay | `pay_grade`, `salary_step_new`, `pay_history` |
| Performance | `perf_review`, `perf_review_item`, `perf_review_item_type`, `perf_rating_type`, `perf_review_note` |
| Training | `person_training`, `training_request`, `training_class_type` |
| Leave | `empl_leave`, `empl_leave_type`, `empl_leave_reason_type` |
| Termination | `termination_type`, `termination_reason` (catalogues only) |

## Documented gaps that forced substitutions

| # | Document assumes | Reality in OFBiz | Substitution |
|---|------------------|------------------|--------------|
| H-1 | `createSalaryStepNew` | generated service is `createSalaryStep` | `createSalaryStep` (writes `salary_step_new`) |
| H-2 | `createPersonTraining` | services are `assignTraining` / `applyTraining` | `assignTraining` (request), `applyTraining` (request flow) |
| H-3 | a termination table + `terminate_employment` service | no termination table; `employment` carries `termination_type_id` / `termination_reason_id` / `thru_date` | `updateEmployment(terminationTypeId, terminationReasonId, thruDate)` |
| H-4 | `payroll_period` table + `close_payroll_period` service | no payroll-period table | `expirePayHistory` on every open `pay_history` row in the window, totals summed per employee |
| H-5 | `archive_hr_record` service | no archive service | set `thru_date` via the record's own service (`expirePayHistory` / `updateEmplLeave` / `updateTrainingStatus`); employment → termination |
| H-6 | performance item "score in range" | `perf_review_item` has **no** score column | catalogue-only validation: rating in `perf_rating_type`, item type in `perf_review_item_type` |
| H-7 | leave balance from `empl_leave` hours | `empl_leave` has **no** hours column | `getPartyLeaveHoursForDate(partyId, leaveTypeId, fromDate)`; compare only when the caller supplies hours |
| H-8 | employment `status = TERMINATED` | `employment` has **no** status column | terminated ⇔ `through_date` set **or** `termination_type_id` set |
| H-9 | only `createTerminationReason` is listed | R-HR-005 needs a termination *type* | add `createTerminationType` |
| H-10 | leave approval via `updateEmplLeave` | generated server exposes a status service | `updateEmplLeaveStatus` kept alongside `updateEmplLeave` |

## Ports and mounts

| Component | Value |
|-----------|-------|
| Agent | `8097` |
| MCP server | `8000`, mounts `/mcp/humanres` + `/mcp/common` |
| Frontend dev | `5173` |
| Redis thread key | `user:<user_id>:humanres` |
| Qdrant collection | `ofbiz_humanres_memories` |

## Derived rules (TODO-REVIEW)

`humanres_domain.md` states **no** business rules, state machine or formulas.
Every `R-HR-001` … `R-HR-005` rule is derived from OFBiz entity semantics and is
marked `TODO-REVIEW` in `skills/_shared/02-guard-rails.md`. `R-HR-IMM` and
`R-HR-000` are `common` rows, identical in intent to the other domain agents.

## Compliance notes

- **PII / HR-data sensitivity** — HR data is personal data. No tool logs or
  echoes full PII; `_redact()` / `_PII_KEYS` strip names, contact details,
  salary, SSN/bank fields from every returned row, and the memory digest keeps
  only opaque IDs.
- **Termination / payroll confirmation** — both are terminal and require
  explicit human confirmation (`interrupt_on`).
- **Segregation of duties** — review (performance) vs approval (leave,
  termination, payroll close) should be different parties; `create_perf_review`
  surfaces `sod_review_required` when employee and manager are the same party.
