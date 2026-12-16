---
skill_id: ofbiz-humanres.shared.terms
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [2, 3]
role: shared
status: normative
---

# Clause 2 — Terms & Clause 3 — Identifiers

## 2.1 Terms

| Term | Meaning |
|------|---------|
| **Party** | The person or organisation an HR record references (`party_id`). This agent uses the opaque ID; it does not own party master data. |
| **Employment** | The `employment` relationship between an employer (`party_id_from`, `role_type_id_from`) and an employee (`party_id_to`, `role_type_id_to`). |
| **Position** | An `empl_position` an employee can fill (`empl_position_fulfillment`). |
| **Pay grade** | A `pay_grade` with `salary_step_new` steps; `pay_history` records an employee's pay over time. |
| **Performance review** | A `perf_review` with `perf_review_item` rows scored against catalogued item types and ratings. |
| **Training** | A `person_training` row (`training_request`) with an approval status. |
| **Leave** | An `empl_leave` request for a `leave_type` over a `from_date` / `thru_date` window. |
| **Termination** | Ending an employment: `thru_date` + `termination_type_id` + `termination_reason_id` on the `employment` row. |
| **Terminated** | An employment with `thru_date` set **or** `termination_type_id` set (H-8; there is no status column). |
| **Closure** | Clause 8.1 payroll close (expire open `pay_history`) / Clause 8.2 HR archive (set `thru_date`). |

## 3.1 Identifiers

| ID | Source entity | Notes |
|----|---------------|-------|
| `party_id` | `party` | employee (`party_id_to`) or employer (`party_id_from`) |
| `empl_position_id` | `empl_position` | position |
| `pay_grade_id` | `pay_grade` | required by R-HR-002 |
| `salary_step_seq_id` | `salary_step_new` | step within a pay grade |
| `perf_review_id` | `perf_review` | performance review |
| `perf_review_item_type_id` | `perf_review_item_type` | catalogue (R-HR-004) |
| `perf_rating_type_id` | `perf_rating_type` | catalogue (R-HR-004) |
| `training_request_id` | `person_training` | training record |
| `training_class_type_id` | `training_class_type` | catalogue |
| `leave_type_id` | `empl_leave_type` | leave type |
| `empl_leave_reason_type_id` | `empl_leave_reason_type` | leave reason |
| `termination_type_id` | `termination_type` | required by R-HR-005 (H-9) |
| `termination_reason_id` | `termination_reason` | required by R-HR-005 |

Composite keys (never invent them):

- employment: `(party_id_from, role_type_id_from, party_id_to, role_type_id_to, from_date)`
- pay history: `(party_id_from, role_type_id_from, party_id_to, role_type_id_to, empl_from_date, from_date)`
- leave: `(party_id, leave_type_id, from_date)`
