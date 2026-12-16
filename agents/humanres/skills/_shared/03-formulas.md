---
skill_id: ofbiz-humanres.shared.formulas
parent_spec: OFBiz-HUMANRES-CS-1.0
clauses: [3]
role: shared
status: todo-review
---

# Clause 3 — Formulas

> **TODO-REVIEW** — `humanres_domain.md` states **no** formulas, scores or
> tolerances. The agent performs **no** arithmetic business computation. Pay
> amounts, leave hours, ratings and progress are stored as supplied; the agent
> never derives or estimates them. The only aggregated value is the payroll
> close total (Clause 8.1), which is a plain sum of stored amounts.

## 3.1 — Structural values computed by the tool layer

These are deterministic shape checks, not business formulas.

### H-1 — Date-window test (R-HR-001)

```
valid_window(from_date, thru_date) =
    from_date is None or thru_date is None or from_date < thru_date
```

### H-2 — Pay validity (R-HR-002)

```
valid_pay(amount, pay_grade_id) =
    amount > 0 and pay_grade_id is not None and pay_grade exists
```

### H-3 — Leave balance (R-HR-003, H-7)

```
available = getPartyLeaveHoursForDate(party_id, leave_type_id, from_date)
balance_ok = available is None or requested_hours is None or requested_hours <= available
```

`empl_leave` has **no** hours column; the balance comes from the OFBiz service.
When the caller does not supply `requested_hours`, no comparison is made.

### H-4 — Catalogue membership (R-HR-004, H-6)

```
valid_review_item(item_type, rating) =
    item_type exists in perf_review_item_type and rating exists in perf_rating_type
```

`perf_review_item` has **no** score column; there is nothing to range-check.

### H-5 — Termination markers (R-HR-005, R-HR-IMM, H-8)

```
is_terminated(employment) =
    employment.thru_date is not None or employment.termination_type_id is not None

valid_termination = termination_type exists and termination_reason exists
```

### H-6 — Payroll-period aggregate (Clause 8.1, H-4)

```
totals[party] = sum(pay_history.amount for open rows with period_start <= from_date <= period_end)
```

This is a reporting sum, not a business formula; no tax, proration or deduction
arithmetic is performed.

## 3.2 — Prohibited computations

- No salary, raise, bonus, tax or proration arithmetic: use the supplied amount
  or the stored `pay_history` / `salary_step_new` value.
- No leave accrual inference: use `getPartyLeaveHoursForDate`.
- No performance scoring: the rating is a catalogue entry, not a computed number.
- No inferred termination date: use the supplied `thru_date`.
