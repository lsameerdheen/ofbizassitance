---
name: facility_guard_rails
description: Core business rules and safety constraints for the facility and inventory domain.
---

# Facility & Inventory Guard Rails (R-FAC)

## Rule Definitions
- **R-FAC-001**: `inventory_item.quantity_on_hand` must be $\ge 0$ after any `inventory_item_detail` post. (TODO-REVIEW)
- **R-FAC-002**: `inventory_transfer` must have distinct `facility_id` (from/to). (TODO-REVIEW)
- **R-FAC-003**: `inventory_item_detail` `quantity_on_hand_diff` must reconcile with the parent item. (TODO-REVIEW)
- **R-FAC-004**: `inventory_item_status` cannot return to a terminal status (`INV_STTS_*`). (TODO-REVIEW)
- **R-FAC-005**: `physical_inventory` must close before `inventory_item_variance` is applied. (TODO-REVIEW)
- **R-FAC-IMM**: Records in `*_ARCHIVED` states are read-only except via reversal.
- **R-FAC-000**: All writes require `approval_required=true`.

## State Machine Constraints
- **Inventory Status Flow**: 
  - `NEW` $\rightarrow$ `ACTIVE` $\rightarrow$ `RESERVED` $\rightarrow$ `IN_TRANSIT` $\rightarrow$ `AVAILABLE`
- **Quarantine Logic**: Items failing validation during stocktake are moved to a "quarantine" state.

## Operational Constraints
- **No financial settlement** - This domain does not handle payments or costs directly.
- **Human confirmation** (`interrupt_on` in `agent.py`) is required for: 
  - `create_inventory_transfer`,
  - `create_physical_inventory`,
  - `create_inventory_item_variance`,
  - `archive_facility`.
- **Separation of Duties**: Stocktake entry and variance adjustment must be performed by different users.
