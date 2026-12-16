# Other Domain Skills

This directory contains all skills required for the Other (misc / reference
data) domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-OTHER-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-reference/` - reference clause (5.1 reference lookup, 5.2 time period / temporal expression)
- `06-documents/` - documents clause (6.1 note / document / deliverable, 6.2 service config)
- `07-lookup/` - lookup clause (7.1 read-only performFind)
- `08-closure/` - closure clause (8.1 archive)
- `assets/other-domain.md` - source notes, mount map and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`name`,
`description`, `skill_id`, `clause`, `domain: other`, `operation_group`,
`operation_type`, `primary_tables`, `applies_rules`, `formulas`, `requires`,
`provides`, `signals`, `tags`) and a body with Purpose / Preconditions /
Procedure / Postconditions / Constraints / Evidence.

`docdev/other_domain.md` attaches only a table catalogue. Every R-OTH rule is
derived and marked `TODO-REVIEW`; R-OTH-IMM and R-OTH-000 are `common`.
