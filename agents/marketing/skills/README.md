# Marketing Domain Skills

This directory contains all skills required for the Marketing domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-MARKETING-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-campaigns/` - campaign clause (05.1 campaign create, 05.2 roles / prices / promos)
- `06-segments/` - segment clause (06.1 contact lists & segment groups, 06.2 subscriptions)
- `07-opportunities/` - opportunity clause (07.1 sales opportunity, 07.2 tracking codes)
- `08-closure/` - closure clause (08.1 close, 08.2 archive)
- `assets/marketing-domain.md` - source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: marketing`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body as the other domain agents.

## Source caveat

`docdev/marketing_domain.md` is a **table catalogue only**. Every `R-MKTG-*` rule
is derived from OFBiz entity semantics and marked `TODO-REVIEW` in
`_shared/02-guard-rails.md`. The privacy control was decided during generation
and is recorded there and in `agents/marketing/GENERATION_REPORT.md`:

- **R-MKTG-005** - any write touching `subscription` or `contact_list_party` must
  record consent (`subscription_comm_event` or an opt-in
  `contact_list_party_status`), enforced in the tool layer, never trusted to the
  LLM.
