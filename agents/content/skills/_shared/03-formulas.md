---
skill_id: ofbiz-content.shared.formulas
parent_spec: OFBiz-CONTENT-CS-1.0
clauses: [4]
role: shared
status: normative
---

# Clause 4 - Formulas

> **TODO-REVIEW** - the content domain document states **no** formulas. This
> file is intentionally free of derived computations. Any formula added later
> MUST cite the source that defines it and MUST be marked `TODO-REVIEW` until
> signed off.

## 4.F.1 Stated formulas

None. The content catalogue carries no pricing, scoring, coverage or duration
formula. The agent SHALL use the values the OFBiz services return and SHALL NOT
invent a computation.

## 4.F.2 Derived quantities used only for checks (not business values)

| Quantity | Definition | Use |
|----------|------------|-----|
| `window_valid` | `from_date < thru_date` when both are non-null | R-CNT-001 check only |
| `is_terminal` | `status_id ∈ CNT_TERMINAL_STATUSES` | R-CNT-IMM read-only gate |
| `alias_unique` | no other `web_site_path_alias` row for the same `web_site_id` and `path_alias` | R-CNT-003 check only |
| `approval_exists` | at least one `content_approval` row for `content_id` | R-CNT-002 gate |

These are guard-rail predicates, not business calculations, and are never
returned as a business metric.
