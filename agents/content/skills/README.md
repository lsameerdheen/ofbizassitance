# Content Domain Skills

This directory contains all skills required for the Content domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-CONTENT-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-authoring/` - authoring clause (05.1 content create, 05.2 content approval)
- `06-web/` - web clause (06.1 web site & page, 06.2 publish point & path alias)
- `07-survey/` - survey clause (07.1 survey definition, 07.2 survey responses)
- `08-closure/` - closure clause (08.1 unpublish, 08.2 archive)
- `assets/content-domain.md` - source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: content`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body as the other domain agents.

## Source caveat

`docdev/content_domain.md` is a **table catalogue only**. Every `R-CNT-*` rule is
derived from OFBiz entity semantics and marked `TODO-REVIEW` in
`_shared/02-guard-rails.md`. The substitutions decided during generation are
recorded there and in `agents/content/GENERATION_REPORT.md`:

- **createWebPage / createWebSitePublishPoint / createSurveyResponseAnswer** are
  not generated MCP tools; the tool layer writes the underlying rows.
- **unpublish / archive** have no dedicated service; Clause 8.1 / 8.2 write
  `setContentStatus` with configured statuses and never delete.
