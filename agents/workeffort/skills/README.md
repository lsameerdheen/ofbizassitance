# Work Effort Domain Skills

This directory contains all skills required for the Work Effort domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-WORKEFFORT-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-work/` - work clause (05.1 work effort create/update, 05.2 assign / link)
- `06-time/` - time clause (06.1 time entry & timesheet, 06.2 timesheet approval)
- `07-progress/` - progress clause (07.1 status transitions, 07.2 reporting)
- `08-closure/` - closure clause (08.1 close, 08.2 archive)
- `assets/workeffort-domain.md` - source notes, mount map and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`name`,
`description`, `skill_id`, `clause`, `domain: workeffort`, `operation_group`,
`operation_type`, `primary_tables`, `applies_rules`, `formulas`, `requires`,
`provides`, `signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body used by the other domain agents.

## Guard-rails

`docdev/workeffort_domain.md` attaches **no domain rule file**, so
R-WE-001 … R-WE-005 are derived from OFBiz `workeffort` entity semantics and
marked `TODO-REVIEW` in `_shared/02-guard-rails.md`. R-WE-IMM and R-WE-000 are
`common` rows (read-only terminal state and the approval flag) that every domain
agent restates.

## Testing

The offline suite lives at `skills/testing/ofbiz-workeffort/`:

```powershell
py -3 skills/testing/ofbiz-workeffort/tests/run.py
```
