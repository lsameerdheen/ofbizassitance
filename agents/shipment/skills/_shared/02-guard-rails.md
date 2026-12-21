---
skill_id: SHP-SHARED-GUARD
name: Shipment guard rails
description: Shipment guard rails
---

## R-SHP-001: Shipment Creation

- **Condition**: All shipment details must be fully specified before creation.
- **Action**: Reject if missing `product_id`, `quantity`, or `destination`.

## R-SHP-002: Picklist Generation

- **Condition**: Picklists are generated only for confirmed shipments.
- **Action**: Reject if shipment status is not `confirmed`.

## R-SHP-003: Carrier Routing

- **Condition**: Carrier must be assigned before route planning.
- **Action**: Reject if no carrier is specified.

## R-SHP-004: Delivery Confirmation

- **Condition**: Delivery requires tracking number and recipient signature.
- **Action**: Reject if missing tracking number or signature.

## R-SHP-005: Shipment Closure

- **Condition**: Closure is only allowed for completed shipments.
- **Action**: Reject if shipment status is not `completed`.