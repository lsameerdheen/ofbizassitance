---
skill_id: ofbiz-purchase-order-p2p.shared.compliance
parent_spec: OFBiz-P2P-CS-1.0
clauses: [11]
role: shared
status: normative
---

# Clause 11 — Compliance, Audit and Segregation of Duties

## 11.1 — Evidence retention

**11.1.1** Every state-changing skill SHALL leave retrievable evidence:
- the returned identifier (`requisition_id`, `po_id`, `receipt_id`,
  `invoice_id`, `debit_memo_id`);
- the supplier (`party_id`) and the quantities/amounts acted on;
- the applied rule identifiers (e.g. `R-P2P-005`).

**11.1.2** Evidence SHALL be JSON-serialisable and reproducible from OFBiz
tables without relying on chat history.

## 11.2 — Segregation of duties

**11.2.1** Requisition approval (Clause 5.2) and purchase order creation
(Clause 6.2) SHOULD be performed by different user logins.

**11.2.2** Goods receipt (Clause 7.1) SHALL be recorded independently of the
vendor invoice entry (Clause 8.1); a single operator MAY do both only where the
organisation explicitly permits it.

**11.2.3** The agent SHALL NOT self-approve a requisition, an out-of-tolerance
invoice, or a debit memo. Those actions require human confirmation
(`interrupt_on` / `approval_required`).

## 11.3 — Payment release

**11.3.1** No skill in this specification SHALL release a payment. The maximum
reachable state is `INVOICE_READY`; moving to `INVOICE_APPROVED` /
`INVOICE_PAID` is a human financial-control action.

## 11.4 — Data protection

**11.4.1** Supplier bank details, tax identifiers and personal data SHALL NOT
be echoed into agent memory digests.

**11.4.2** Memory projections (`./memory/<thread_id>.md`) SHALL contain
identifiers, statuses and quantities only — never credentials or full
addresses.
