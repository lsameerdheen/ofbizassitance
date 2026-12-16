---
name: shipment_domain
description: Core documentation for the shipment domain including rules, formulas, and state machines.
---

# Shipment Domain Data

## Rules (R-SHP)
1. **R-SHP-001**: `shipment_item.quantity` must exactly match reserved inventory quantities (or produce partial-shipment flag).
2. **R-SHP-002**: Cannot mark `shipment.status_id = 'SHIPMENT_SHIPPED'` until every package has a tracking number.
3. **R-SHP-003**: `picklist_item.quantity_picked` <= `picklist_item.quantity`.
4. **R-SHP-004**: All `shipment_package_content` items must have same `shipment_id` as their parent package.
5. **R-SHP-005**: Inbound `shipment_receipt` must reconcile against `order_item.quantity` at header level.

## Formulas
1. **Shipment Metrics**:
   - `shipment_weight_total`: $\sum(\text{package weight})$
   - `shipment_volume_total`: $\sum(\text{package volume})$
2. **Logistics Calculations**:
   - `shipping_cost`: Calculated based on distance, weight, and carrier rates.
   - `expected_delivery_date`: Derived from current date + transit time of the assigned carrier.
3. **Operational Metrics**:
   - `picklist_completion_pct`: $(\text{picked\_qty} / \text{total\_pick\_qty}) \times 100$
   - `package_utilization`: $\text{actual\_volume} / \text{max\_container\_volume}$

## State Machines
**Shipment Status:**
`SHIPMENT_INPUT` $\rightarrow$ `SHIPMENT_PICKED` $\rightarrow$ `SHIPMENT_PACKED` $\rightarrow$ `SHIPMENT_SHIPPED` $\rightarrow$ `SHIPMENT_DELIVERED`
- **Cancellation**: Any stage can transition to `SHIPMENT_CANCELLED`.

## Guard Rails & Constraints
- **No financial settlement**: The delivery process ends at `SHIPMENT_DELIVERED`. Financial updates occur in the accounting domain.
- **Human Confirmation**: Required for `mark_shipped`, `confirm_delivery`, and `cancel_shipment`.
- **Separation of Duties**: Packing staff should not have authority to confirm final shipping status or delivery.
