---
skill_id: ofbiz-humanres.shared.table-map
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [5, 6, 7, 8]
role: shared
status: normative
---

# Clause 5–8 — Table Map

## 5 — Employment & pay

| Table | Key | Used by |
|-------|-----|---------|
| `employment` | (`role_type_id_from`, `role_type_id_to`, `party_id_from`, `party_id_to`, `from_date`) | 05.1 create / update / read, 07.2 terminate |
| `empl_position` | `empl_position_id` | 05.1 create / read |
| `empl_position_fulfillment` | (`empl_position_id`, `party_id`, `from_date`) | 05.1 fill |
| `empl_position_type` | `empl_position_type_id` | 05.1 typing |
| `empl_position_reporting_struct` | (`empl_position_id`, …) | optional reporting |
| `empl_position_responsibility` | (`empl_position_id`, …) | optional responsibilities |
| `pay_grade` | `pay_grade_id` | 05.2 create / read (R-HR-002) |
| `salary_step_new` | (`salary_step_seq_id`, `pay_grade_id`, `from_date`) | 05.2 salary steps (H-1) |
| `pay_history` | (`role_type_id_from`, `role_type_id_to`, `party_id_from`, `party_id_to`, `empl_from_date`, `from_date`) | 05.2 pay history, 08.1 payroll close (H-4) |

## 6 — Performance & training

| Table | Key | Used by |
|-------|-----|---------|
| `perf_review` | (`employee_party_id`, `employee_role_type_id`, `perf_review_id`) | 06.1 create / read |
| `perf_review_item` | (`employee_party_id`, `employee_role_type_id`, `perf_review_id`, `perf_review_item_seq_id`) | 06.1 items (R-HR-004) |
| `perf_review_item_type` | `perf_review_item_type_id` | 06.1 catalogue (R-HR-004) |
| `perf_rating_type` | `perf_rating_type_id` | 06.1 catalogue (R-HR-004) |
| `person_training` | (`party_id`, `training_request_id`, …) | 06.2 assign / approve (H-2) |
| `training_request` | `training_request_id` | 06.2 request key |
| `training_class_type` | `training_class_type_id` | 06.2 typing |

## 7 — Leave & termination

| Table | Key | Used by |
|-------|-----|---------|
| `empl_leave` | (`party_id`, `leave_type_id`, `from_date`) | 07.1 create / update / approve / read, 08.2 archive (H-5) |
| `empl_leave_type` | `leave_type_id` | 07.1 typing |
| `empl_leave_reason_type` | `empl_leave_reason_type_id` | 07.1 reason |
| `termination_type` | `termination_type_id` | 07.2 catalogue (R-HR-005, H-9) |
| `termination_reason` | `termination_reason_id` | 07.2 catalogue (R-HR-005) |

## 8 — Closure

| Table | Key | Used by |
|-------|-----|---------|
| `pay_history` | (see above) | 08.1 close: `expirePayHistory` over the period window (H-4) |
| `empl_leave` | (see above) | 08.2 archive: set `thru_date` (H-5) |
| `person_training` | (see above) | 08.2 archive: set `thru_date` (H-5) |
| `employment` | (see above) | 08.2 archive: refused; use 07.2 termination (H-5) |

## Cross-domain reads

`party` is read only, through `/mcp/common` `performFind`, to prove a party
exists. The humanres agent never writes party master data, product, order or
accounting records.
