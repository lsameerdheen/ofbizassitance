# Product Domain Skills

This directory contains all skills required for the Product domain in OFBiz.

## Files

- `SKILL.md` - skill specification, routes, approval gates, service substitutions
- `MANIFEST.yaml` - spec id (`OFBiz-PRODUCT-CS-1.0`), shared files and clause groups
- `_shared/*.md` - shared overview, terms, guard-rails, formulas, table map, compliance
- `05-catalogue/` - catalogue clause (05.1 product create, 05.2 categories & catalogues)
- `06-pricing/` - pricing clause (06.1 prices & rules, 06.2 promotions)
- `07-sourcing/` - sourcing clause (07.1 supplier / vendor mapping, 07.2 average cost & GL)
- `08-closure/` - closure clause (08.1 discontinue, 08.2 archive)
- `assets/product-domain.md` - source notes and service substitutions

## Quick start

Read `SKILL.md` first; it lists the approval gates, the `interrupt_on` set and
the service substitutions. Clause files carry YAML frontmatter (`skill_id`,
`clause`, `domain: product`, `operation_group`, `operation_type`,
`primary_tables`, `applies_rules`, `formulas`, `requires`, `provides`,
`signals`, `tags`) and the same Purpose / Preconditions / Procedure /
Postconditions / Constraints / Evidence body as the other domain agents.

## Source caveat

`docdev/product_domain.md` is a **table catalogue only**. Every `R-PROD-*` rule is
derived from OFBiz entity semantics and marked `TODO-REVIEW` in
`_shared/02-guard-rails.md`. Two controls were decided during generation and are
recorded there and in `agents/product/GENERATION_REPORT.md`:

- **A-2** - `createProductGlAccount` is rejected; the accounting agent owns the
  product GL mapping (R-PROD-005).
- **A-3** - a re-price / average-cost change above `PROD_PRICE_TOLERANCE` needs an
  explicit confirmation.
