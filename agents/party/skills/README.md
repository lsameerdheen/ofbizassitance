# Party Domain Skills

This directory contains all skills required for the Party domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-PARTY-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-party/` - party clause (05.1 create, 05.2 roles & classifications)
- `06-contact/` - contact clause (06.1 contact mechanisms, 06.2 relationships)
- `07-vendors/` - vendor clause (07.1 onboarding, 07.2 supplier rating)
- `08-closure/` - closure clause (08.1 deactivate, 08.2 archive)
- `assets/party-domain.md` - source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: party`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence structure.

**Every guard-rail (R-PARTY-001 ... R-PARTY-005, R-PARTY-IMM) is
`TODO-REVIEW`**: the source document is a table catalogue and states no business
rules.

## Tests

The suite lives in `skills/testing/ofbiz-party/`:

```powershell
py -3 -m pytest skills/testing/ofbiz-party -v
```
