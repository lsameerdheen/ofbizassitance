---
name: ofbiz-security-shared-formulas
skill_id: ofbiz-security.shared.formulas
parent_spec: OFBiz-SECURITY-CS-1.0
clauses: [3]
role: shared
status: todo-review
description: Derived structural tests of the OFBiz Security agent. The domain document states no formulas.
---

# Clause 3 — Formulas (TODO-REVIEW)

`security_domain.md` states **no formulas**. This file records the only derived
values the agent computes. They are structural tests, not business arithmetic, and
are implemented in `tools/ofbiz_tools.py` / `systemonedecition.py`, never by the
language model.

## 3.1 — Date window

```
valid_window(from_date, thru_date) := thru_date is empty
                                   OR from_date < thru_date
```

Applies to membership grants (`user_login_security_group`), permission grants
(`security_group_permission`) and the audit window (`user_login_history`).
Violation raises `R-SEC-WINDOW` / `R-SEC-AUDIT`.

## 3.2 — Active membership / grant

```
active(row, now) := row.thru_date is empty OR row.thru_date > now

enabled_allowed(user_login_id) := count(active user_login_security_group rows) >= 1
```

`enabled_allowed` is R-SEC-002. `create_user_login` with `enabled=true` requires at
least one `group_ids` entry; `remove_user_security_group` refuses to drop the last
active group of an enabled login.

## 3.3 — Catalogue existence

```
permission_exists(permission_id) := exists security_permission row with that id
```

`permission_exists` is R-SEC-003. A group grant is rejected before the service call
when the catalogue row is missing.

## 3.4 — Audit window aggregation (Clause 7.2)

```
in_window(row, from_date, thru_date) := from_date <= row.from_date <= thru_date

row_count           := count(in_window)
successful_logins   := count(in_window where successful_login = 'Y')
failed_logins       := row_count - successful_logins
distinct_user_logins:= distinct(row.user_login_id for row in in_window)
audit_id            := "AUDIT-" + <utc yyyymmdd> + "-" + sha256(window|count)[:8]
```

`audit_id` is a deterministic handle for the snapshot. It identifies the manifest,
not a stored row: nothing is written (R-SEC-005).

## 3.5 — Enable flag normalisation

```
flag(value) := 'Y' if value in {Y, YES, TRUE, 1} else 'N'
```

`user_login.enabled`, `successful_login` and `require_password_change` are
`character(1)` flags, not booleans.

## 3.6 — Default audit window

```
default_window(days) := (today - days, today)      # SEC_AUDIT_WINDOW_DAYS, default 90
```

Used by Clause 7.2 when the caller names a login but no explicit window.
