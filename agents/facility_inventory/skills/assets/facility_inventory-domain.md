---
name: facility_inventory_domain
description: Core documentation for the facility and inventory domain including rules, formulas, and state machines.
---

# Facility & Inventory Domain

## Rules (R-FAC)
1. **R-FAC-001**: `inventory_item.quantity_on_hand` must be ≥ 0 after any `inventory_item_detail` post.
2. **R-FAC-002**: `inventory_transfer` must have distinct `facility_id` (from/to).
3. **R-FAC-003**: `inventory_item_detail` `quantity_on_hand_diff` must reconcile with the parent item.
4. **R-FAC-004**: `inventory_item_status` cannot return to a terminal status (`INV_STTS_*` term).
5. **R-FAC-005**: `physical_inventory` must close before `inventory_item_variance` is applied.
6. **R-FAC-IMM**: Records in `*_ARCHIVED` states are read-only except via reversal.
7. **R-FAC-000**: All writes require `approval_required=true`.

## Formulas
*Note: This domain is a table catalog; specific formulas are limited to standard quantity and status calculations.*
1. **Inventory Metrics**:
   - `quantity_on_hand_diff`: Difference between expected and actual count during stocktake.
2. **Location Stats**:
   - `capacity_utilization`: $(occupied\_space / total\_capacity)$

## State Machines
**Item Status:**
`NEW` $\rightarrow$ `ACTIVE` $\rightarrow$ `RESERVED` $\rightarrow$ `IN_TRANSIT` $\rightarrow$ `AVAILABLE`
- **Termination**: Any state can move to `OUT_OF_SERVICE`.
- **Quarantine**: Item moved to a hold status during variance detection.

## Service Substitutions & Closure Markers
- `createFacilityCalendar` writes the facility calendar row; calendar metadata is stored as `FACILITY_CALENDAR_*` attributes, never as a separate calendar delete.
- `setInventoryItemStatus` writes an inventory item status row; terminal `INV_STTS_*` statuses are closed as rows and are not reopened in place.
- `AUDIT_CLOSED` and `ARCHIVED` are attribute markers used by `close_facility_audit` and `archive_facility`; the underlying rows are not physically deleted.

## Guard Rails & Constraints
- **TODO-REVIEW**: Rule R-FAC-001, 002, 003, 004, 005 are currently marked as TODO-REVIEW until further specification.
- **No financial settlement**: This domain is for physical inventory and does not handle monetary transactions.
- **Human confirmation** (`interrupt_on` in `agent.py`) for:
  - `create_inventory_transfer`
  - `create_physical_inventory`
  - `create_inventory_item_variance`
  - `archive_facility`
- **Separation of duties**: Stocktake entry and variance adjustment must be performed by different users.
