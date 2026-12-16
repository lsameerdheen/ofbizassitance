---
skill_id: ofbiz-order-o2c.shared.overview
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [1, 2]
role: shared
status: normative
---

# Clause 1 — Scope

**1.1** This specification defines the executable skills required to operate
the OFBiz Order-to-Cash (O2C) lifecycle across the sales quote, sales order,
fulfilment, invoicing, returns, and closure phases.

**1.2** Each skill is specified as a numbered clause (§5–§9) and SHALL be
read together with the guard-rails in §4.

**1.3** This specification applies to any agent, service, or operator acting
on the OFBiz order domain described in `../assets/order.md`.

# Clause 2 — Normative References

**2.1** The following are indispensable for application of this document:

- **2.1.1** `../assets/order.md` — OFBiz Order Domain entity, formula, and
  state-machine definitions.
- **2.1.2** Business Rules **R-ORD-001** to **R-ORD-007** (see
  `02-guard-rails.md` §4.4).
- **2.1.3** Order-header state machine (`02-guard-rails.md` §4.2).
- **2.1.4** Order-item state machine (`02-guard-rails.md` §4.3).

**2.2** OFBiz service names quoted (e.g. `createOrder`, `changeOrderStatus`,
`processCreditReturn`) are informative examples; the functional behaviour is
normative.