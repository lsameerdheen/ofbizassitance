---
name: ofbiz-workeffort-shared-formulas
skill_id: ofbiz-workeffort.shared.formulas
parent_spec: OFBiz-WORKEFFORT-CS-1.0
clauses: [3]
role: shared
status: todo-review
description: Derived structural tests of the OFBiz Work Effort agent. The domain document states no formulas.
---

# Clause 3 — Formulas (TODO-REVIEW)

`docdev/workeffort_domain.md` states **no formulas**. This file records the only
derived values the agent computes. They are structural tests, not business
arithmetic, and are implemented in `tools/ofbiz_tools.py` /
`systemonedecition.py`, never by the language model.

## 3.1 — Date window

```
valid_window(from_date, thru_date) := thru_date is empty
                                   OR from_date < thru_date
```

Applies to `estimated_start_date` ↔ `estimated_completion_date`,
`actual_start_date` ↔ `actual_completion_date`, the assignment window and the
association window. Violation raises `R-WE-001`.

## 3.2 — Active row

```
active(row, now) := row.thru_date is empty OR row.thru_date > now
```

Applies to `work_effort_party_assignment` and `work_effort_assoc`.

## 3.3 — Daily hours

```
daily_total(party_id, day) := SUM(time_entry.hours
                                  WHERE time_entry.party_id = party_id
                                    AND date(time_entry.from_date) = day)

valid_time_entry(hours, daily_total) := 0 < hours
                                        AND hours        <= MAX_HOURS_PER_DAY
                                        AND daily_total + hours <= MAX_HOURS_PER_DAY
```

`MAX_HOURS_PER_DAY` defaults to 24 (`WE_MAX_HOURS_PER_DAY`). Violation raises
`R-WE-002`.

## 3.4 — Approved-timesheet lock

```
locked(timesheet) := timesheet.status_id = TS_APPROVED
writable(time_entry) := NOT locked(timesheet_of(time_entry))
```

Violation raises `R-WE-003`.

## 3.5 — Terminal test

```
terminal(status) := status IN { WORK_EFFORT_COMPLETED, WORK_EFFORT_CANCELLED }

return_to_terminal(history, next_status) :=
       terminal(next_status)
   AND ( EXISTS h IN history : terminal(h.status_id)
         OR terminal(current_status) )

read_only(work_effort) := terminal(work_effort.current_status_id)
```

Violation raises `R-WE-004` / `R-WE-IMM`.

## 3.6 — Association cycle test

```
cycle(from_id, to_id, edges) := from_id = to_id
                              OR reachable(to_id, from_id, edges)

reachable(a, b, edges) := b is reachable from a by following from → to edges
```

Violation raises `R-WE-005`.

## 3.7 — Report aggregation (Clause 7.2)

```
report_total_hours(work_effort_id, window) :=
      SUM(time_entry.hours
          WHERE time_entry.work_effort_id = work_effort_id
            AND window.from_date <= time_entry.from_date <= window.thru_date)

entry_count := COUNT(time_entry rows in the window)
```

Read-only; the agent never forecasts hours or estimates.
