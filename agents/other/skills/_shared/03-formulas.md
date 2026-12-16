---
name: ofbiz-other-shared-formulas
skill_id: ofbiz-other.shared.formulas
parent_spec: OFBiz-OTHER-CS-1.0
clauses: [3]
role: shared
status: todo-review
description: Derived structural tests of the OFBiz Other agent. The domain document states no formulas.
---

# Clause 3 — Formulas (TODO-REVIEW)

`docdev/other_domain.md` states **no formulas**. This file records the only
derived values the agent computes. They are structural tests, not business
arithmetic, and are implemented in `tools/ofbiz_tools.py` /
`systemonedecition.py`, never by the language model.

## 3.1 — Date window

```
valid_window(from_date, thru_date) := thru_date is empty
                                   OR from_date < thru_date
```

Applies to `custom_time_period` and `uom_conversion_dated`. Violation raises
`R-OTH-003`.

## 3.2 — Temporal resolution

```
resolves_to_date(date1, date2, string1) := date1 is set
                                        OR date2 is set
                                        OR string1 is a date expression
dates_resolved := count(date1, date2) > 0 ? count(date1, date2) : 1
```

Violation raises `R-OTH-004`. When both dates are set they must also satisfy
3.1.

## 3.3 — Conversion factor

```
valid_factor(f) := f is a number AND f > 0
```

A non-positive or non-numeric factor is rejected before the service is called.

## 3.4 — Archived test

```
is_archived(entity, record_id) := entity = custom_time_period
                                    AND record.is_closed = "Y"
                                OR exists(note_data
                                          where note_name =
                                          "OTH_ARCHIVED::" + entity + "::" + record_id)
```

`is_archived = true` makes the record read-only (R-OTH-IMM) unless the caller
passes an explicit reversal, which this agent refuses.

## 3.5 — Append-only note

```
note_writable := false        # R-OTH-005: create only, never update or delete
```

The reply therefore always reports `note_updated = false` and
`note_deleted = false` for `note_data`.

## 3.6 — Read-only lookup

```
mutated := false              # Clause 7.1: the lookup route has no write tool
```

`verify()` rejects any `perform_find` reply that claims `mutated = true`.
