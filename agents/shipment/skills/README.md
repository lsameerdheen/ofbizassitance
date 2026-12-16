# Shipment Domain Skills

This directory contains all skills required for the Shipment domain in OFBiz.

## Files

- `SKILL.md` - Skill specification and documentation
- `MANIFEST.yaml` - Spec id (`OFBiz-SHP-CS-1.0`), shared files and clause groups
- `_shared/*.md` - Shared overview, terms, guard-rails, formulas, table map, compliance
- `05-outbound/` - Outbound clause subskills (05.1 shipment create, 05.2 picklist)
- `06-packing/` - Packing clause subskills (06.1 packages, 06.2 carrier route)
- `07-delivery/` - Delivery clause subskills (07.1 delivery, 07.2 receipt, 07.3 cost)
- `09-closure/` - Closure clause subskills (09.1 close, 09.2 archive)
- `assets/shipment-domain.md` - Source domain notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates and the shipment state
machine. Clause files carry YAML frontmatter (`skill_id`, `parent_spec`,
`state_in`/`state_out`, `applies_rules`) and the same Purpose / Preconditions /
Procedure / Postconditions / Constraints / Evidence structure.

## Tests

The suite lives in `skills/testing/ofbiz-shipment/`:

```powershell
py -3 -m pytest skills/testing/ofbiz-shipment -v
```
