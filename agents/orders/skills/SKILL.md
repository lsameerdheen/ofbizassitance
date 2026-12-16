---
name: ofbiz-order-o2c
skill_id: ofbiz-order-o2c
domain: order
version: 1.0
document-type: clause-specification
description: >
  Normative clause specification for the OFBiz Order-to-Cash (O2C)
  lifecycle. Each skill is expressed as a numbered clause with
  Purpose, Preconditions, Procedure, Postconditions, Constraints and
  Evidence. Normative verbs (SHALL, MUST, SHOULD, MAY) are used
  per ISO/IEC drafting conventions.
primary_tables:  [all order-domain tables]
applies_rules:   []
formulas:        []
tags: [ofbiz, order, o2c, sales, fulfilment, returns, clause-spec]
---
## Reference files
Load order skills files as needed based on the operation:

- Quote operations → `references/05.1-quote-create.md`, `references/05.2-quote-convert.md`
- Order lifecycle → `references/06.*.md`
- Fulfilment → `references/07.*.md`
- Invoicing & returns → `references/08.*.md`
- Closure → `references/09.*.md`

Always load shared guard-rails first:
- `references/00-overview.md` … `references/05-compliance.md`