---
skill_id: ofbiz-purchase-order-p2p.shared.guard-rails
parent_spec: OFBiz-P2P-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createRequirement`, `approveRequirement`, `createOrderHeader`,
`appendOrderItem`, `createShipmentReceipt`, `createInvoice`, …) so that
inventory, accounting and audit side-effects are triggered.

**4.1.3** Direct SQL updates SHALL be reserved for cases where no service
equivalent exists, and MUST include the guard conditions shown in the relevant
clause.

**4.1.4** The agent SHALL NOT fabricate an identifier. Every
`requisition_id`, `po_id`, `order_item_seq_id`, `receipt_id`, `invoice_id` and
`party_id` used in a state-changing call MUST come from the user, from memory,
or from a prior read in the same turn.

## 4.2 — Requisition state machine (normative)

REQ_CREATED ──► REQ_APPROVED ──► REQ_ORDERED ──► REQ_CLOSED
    │
    └──────────► REQ_REJECTED

**4.2.1** A requisition MAY only be converted to a purchase order from
`REQ_APPROVED` (§4.6 R-P2P-002).

**4.2.2** A transition not shown in §4.2 SHALL be rejected.

## 4.3 — Purchase-order header state machine (normative)

ORDER_CREATED ──► ORDER_APPROVED ──► ORDER_PROCESSING ──► ORDER_COMPLETED
    │                                        │
    ├──► ORDER_REJECTED                      └──► ORDER_CANCELLED
    └────────────────────────────────────────────► ORDER_CANCELLED

**4.3.1** `ORDER_COMPLETED` and `ORDER_CANCELLED` are terminal; no amendment,
receipt or cancellation SHALL be accepted afterwards.

**4.3.2** A transition not shown in §4.3 SHALL be rejected.

## 4.4 — Purchase-order item state machine (normative)

ITEM_CREATED ──► ITEM_APPROVED ──► ITEM_PROCESSING ──► ITEM_COMPLETED
    │
    └──► ITEM_CANCELLED

**4.4.1** A transition not shown in §4.4 SHALL be rejected.

## 4.5 — Vendor invoice state machine (normative)

INVOICE_IN_PROCESS ──► INVOICE_READY ──► INVOICE_APPROVED ──► INVOICE_PAID
        │
        └──► INVOICE_CANCELLED

**4.5.1** An invoice SHALL only reach `INVOICE_READY` once it has passed the
3-way match in Clause 8.2.

**4.5.2** A transition not shown in §4.5 SHALL be rejected.

## 4.6 — Business rules (normative)

| Clause | Rule |
|--------|------|
| **4.6.1 (R-P2P-001)** | `requirement.quantity` and every `order_item.quantity` on a `PURCHASE_ORDER` SHALL be > 0. |
| **4.6.2 (R-P2P-002)** | A requisition SHALL only convert to a purchase order when `status_id = 'REQ_APPROVED'`. |
| **4.6.3 (R-P2P-003)** | An `order_item_change` SHALL NOT be written for a PO whose header is `ORDER_COMPLETED` or `ORDER_CANCELLED`. |
| **4.6.4 (R-P2P-004)** | A PO or line SHALL NOT be cancelled while `received quantity > 0` for that line. |
| **4.6.5 (R-P2P-005)** | `Σ shipment_receipt.quantity_accepted` for a line SHALL NOT exceed `ordered_quantity × (1 + over_receipt_tolerance)`. |
| **4.6.6 (R-P2P-006)** | `return_quantity` for an RTV SHALL NOT exceed the received quantity of that PO line. |
| **4.6.7 (R-P2P-007)** | A vendor invoice amount SHALL be > 0 and its unit price SHALL be within the PO price tolerance; an out-of-tolerance line MUST be routed for approval and SHALL NOT reach `INVOICE_READY`. |
| **4.6.8 (R-P2P-008)** | An invoiced quantity SHALL NOT exceed the received quantity for the same product/line. |
| **4.6.9 (R-P2P-009)** | A purchase order SHALL carry `SUPPLIER` and `BILL_FROM_VENDOR` `order_role` rows before `ORDER_APPROVED`. |
| **4.6.10 (R-P2P-010)** | A debit memo SHALL be > 0, SHALL NOT exceed the original invoice value, and SHALL carry a reason. |
| **4.6.11 (R-P2P-011)** | Only an `ORDER_COMPLETED` purchase order SHALL be archived. |
