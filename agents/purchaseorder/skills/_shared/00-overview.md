---
skill_id: ofbiz-purchase-order-p2p.shared.overview
parent_spec: OFBiz-P2P-CS-1.0
clauses: [1, 2]
role: shared
status: normative
---

# Clause 1 — Scope

**1.1** This specification defines the executable skills required to operate
the OFBiz Procure-to-Pay (P2P) lifecycle: purchase requisition, conversion to
purchase order, purchase order creation/amendment/cancellation, goods receipt,
return to vendor (RTV), vendor invoice entry, 3-way match, debit memo, and
purchase order closure/archival.

**1.2** Each skill is specified as a numbered clause (5–9) and SHALL be read
together with the guard-rails in Clause 4.

**1.3** This specification applies to any agent, service, or operator acting
on the OFBiz purchasing domain described in `../assets/p2p-domain.md`.

**1.4** Out of scope: sales quotes, customer returns, sales invoicing and
cash application. Those belong to the O2C specification
(`agents/orders/skills/`).

# Clause 2 — Normative References

**2.1** The following are indispensable for application of this document:

- **2.1.1** `../assets/p2p-domain.md` — OFBiz purchasing entities,
  formulas and state machines.
- **2.1.2** Business Rules **R-P2P-001** to **R-P2P-011** (see
  `02-guard-rails.md` Clause 4.6).
- **2.1.3** Requisition state machine (`02-guard-rails.md` Clause 4.2).
- **2.1.4** Purchase-order header and item state machines
  (`02-guard-rails.md` Clauses 4.3 and 4.4).
- **2.1.5** Vendor invoice state machine (`02-guard-rails.md` Clause 4.5).

**2.2** OFBiz service names quoted (e.g. `createRequirement`,
`createOrderHeader`, `appendOrderItem`, `createShipmentReceipt`,
`createInvoice`) are informative examples; the functional behaviour is
normative.

**2.3** OFBiz status identifiers (`REQ_APPROVED`, `ORDER_CREATED`,
`ITEM_PROCESSING`, `INVOICE_READY`, …) are informative; the transitions in
Clause 4 are normative.
