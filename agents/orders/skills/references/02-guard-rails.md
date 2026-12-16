---
skill_id: ofbiz-order-o2c.shared.guard-rails
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createOrder`, `changeOrderStatus`, `processCreditReturn`, etc.) so that
inventory, notification, and audit side-effects are triggered.

**4.1.3** Direct SQL updates SHALL be reserved for cases where no service
equivalent exists, and MUST include the guard conditions shown in the
relevant clause.

## 4.2 — Order-header state machine (normative)

ORDER_CREATED ──► ORDER_APPROVED ──► ORDER_PROCESSING ──► ORDER_COMPLETED
│ │
├──► ORDER_REJECTED │
│ └──► ORDER_CANCELLED
└────────────────────────► ORDER_CANCELLED (after all items cancelled)

**4.2.1** A transition not shown in §4.2 SHALL be rejected.

## 4.3 — Order-item state machine (normative)

ITEM_CREATED ──► ITEM_APPROVED ──► ITEM_PROCESSING ──► ITEM_COMPLETED
│
└──► ITEM_CANCELLED


**4.3.1** A transition not shown in §4.3 SHALL be rejected.

## 4.4 — Business rules (normative)

| Clause | Rule |
|--------|------|
| **4.4.1 (R-ORD-001)** | `order_item.quantity` SHALL be > 0 unless `order_item_type = 'RETURN'`. |
| **4.4.2 (R-ORD-002)** | An `order_item_ship_group` row SHALL exist before any `order_item_ship_grp_inv_res` row is inserted. |
| **4.4.3 (R-ORD-003)** | An order header SHALL NOT be cancelled while any child item is non-terminal. |
| **4.4.4 (R-ORD-004)** | `return_item.return_quantity` SHALL NOT exceed the returnable quantity. |
| **4.4.5 (R-ORD-005)** | `order_adjustment` rows on a completed order SHALL be immutable. |
| **4.4.6 (R-ORD-006)** | An `order_role` with `role_type_id = 'BILL_TO_CUSTOMER'` SHALL exist before `ORDER_APPROVED`. |
| **4.4.7 (R-ORD-007)** | A quote SHALL only convert to an order when `quote.status_id = 'QUOTE_FINALIZED'`. |

