# Human Resources Domain Skills

This directory contains all skills required for the Human Resources domain in
OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-HUMANRES-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-employment/` - employment clause (05.1 employment & positions, 05.2 pay)
- `06-performance/` - performance clause (06.1 performance review, 06.2 training)
- `07-leave/` - leave clause (07.1 leave request, 07.2 termination)
- `08-closure/` - closure clause (08.1 payroll close, 08.2 HR archive)
- `assets/humanres-domain.md` - source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: humanres`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body as the other domain agents.

## Source caveat

`docdev/humanres_domain.md` is a **table catalogue only**. Every `R-HR-*` rule is
derived from OFBiz entity semantics and marked `TODO-REVIEW` in
`_shared/02-guard-rails.md`. The privacy control and the service substitutions
were decided during generation and are recorded there, in
`assets/humanres-domain.md` and in `agents/humanres/GENERATION_REPORT.md`:

- **PII / HR-data sensitivity** - HR data is personal data. No tool logs or
  echoes full PII (names, salaries, contact details, SSN, bank details); reads
  return opaque party / employment IDs and non-identifying columns, enforced in
  the tool layer (`_redact` / `_PII_KEYS`), never trusted to the LLM.
- **Termination / payroll confirmation** - termination and payroll close are
  terminal actions and require explicit human confirmation (`interrupt_on`).
- **Segregation of duties** - review (performance) and approval (leave,
  termination, payroll close) should be performed by a different party than the
  record owner; the tool surfaces `sod_review_required` when employee and manager
  are the same party.
