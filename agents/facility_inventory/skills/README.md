# Facility & Inventory Domain Skills

This directory contains all skills required for the Facility & Inventory domain
in OFBiz.

## Files

- `SKILL.md` — skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` — spec id (`OFBiz-FAC-CS-1.0`), shared files and clause groups
- `_shared/*.md` — shared overview, terms, guard-rails, formulas, table map, compliance
- `05-facility/` — facility clause (05.1 create, 05.2 contact & calendar)
- `06-stock/` — stock clause (06.1 inventory item, 06.2 transfer)
- `07-stocktake/` — stocktake clause (07.1 physical inventory, 07.2 item status)
- `08-closure/` — closure clause (08.1 audit close, 08.2 archive)
- `assets/facility_inventory-domain.md` — source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: facility_inventory`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence structure.

**Every guard-rail (R-FAC-001 … R-FAC-005, R-FAC-IMM) is `TODO-REVIEW`**: the
source document is a table catalogue and states no business rules.

## Tests

The suite lives in `skills/testing/ofbiz-facility_inventory/`:

```powershell
py -3 -m pytest skills/testing/ofbiz-facility_inventory -v
```
