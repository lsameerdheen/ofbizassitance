---
name: facility_inventory_domain
description: OFBiz facility and inventory skills covering facility, stock, stocktake, and closure operations.
skill_id: SKILL
domain: facility_inventory
clause: All
operation_group: All
operation_type: All
primary_tables: []
applies_rules: true
formulas: []
requires: []
provides: []
signals: []
tags: []
---

# Facility & Inventory Skills Overview

This document defines the skill set for the **facility_inventory** domain. Each skill corresponds to a clause in the facility specification and is implemented as a compiled subagent.

## Skill Map

| Clause | Operation | Subagent | Skill File |
|--------|-----------|----------|------------|
| 5.1 | Create facility / warehouse / location | `facility` | `05-facility/05.1-facility-create.md` |
| 5.2 | Manage facility contact & calendar | `facility` | `05-facility/05.2-facility-contact.md` |
| 6.1 | Record inventory item (lot / serial / container) | `stock` | `06-stock/06.1-inventory-item-create.md` |
| 6.2 | Inventory transfer | `stock` | `06-stock/06.2-inventory-transfer.md` |
| 7.1 | Physical inventory / variance | `stocktake` | `07-stocktake/07.1-physical-inventory.md` |
| 7.2 | Inventory item status / temp reservation | `stocktake` | `07-stocktake/07.2-inventory-status.md` |
| 8.1 | Close facility audit | orchestrator | `08.1-facility-audit-close.md` |
| 8.2 | Archive facility records | orchestrator | `08.2-facility-archive.md` |

## Skill Files

- **05-facility/05.1-facility-create.md** – Facility creation.
- **05-facility/05.2-facility-contact.md** – Facility contact management.
- **06-stock/06.1-inventory-item-create.md** – Inventory item creation.
- **06-stock/06.2-inventory-transfer.md** – Inventory transfer.
- **07-stocktake/07.1-physical-inventory.md** – Physical inventory count.
- **07-stocktake/07.2-inventory-status.md** – Inventory item status update.
- **08.1-facility-audit-close.md** – Facility audit closure (orchestrator).
- **08.2-facility-archive.md** – Facility archive (orchestrator).

## Skill Middleware

The **FacilityInventorySkillMiddleware** loads the above skill files and restricts each subagent to its defined scope.

## Guard‑Rails

All operations enforce the guard‑rails defined in `_shared/02-guard-rails.md`, including:

- `R-FAC-001` – `inventory_item.quantity_on_hand` ≥ 0 after detail post.
- `R-FAC-002` – `inventory_transfer` distinct `facility_id` (from/to).
- `R-FAC-003` – `quantity_on_hand_diff` reconciles with parent item.
- `R-FAC-004` – `inventory_item_status` cannot return to terminal status.
- `R-FAC-005` – `physical_inventory` must close before variance.
- `R-FAC-IMM` – Archived records are read‑only except via reversal.
- `R-FAC-000` – All writes require `approval_required=true`.

## Human Confirmation (`interrupt_on`)

The following operations require human confirmation before proceeding:

- `create_inventory_transfer`
- `create_physical_inventory`
- `create_inventory_item_variance`
- `archive_facility`

## Separation of Duties

Stocktake entry and variance adjustment must be performed by different users to satisfy segregation of duties.

---