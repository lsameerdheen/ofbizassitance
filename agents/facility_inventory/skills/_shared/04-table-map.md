---
name: facility_table_map
description: Mapping of data tables for the facility and inventory domain.
---

# Facility & Inventory Table Map

| Concept | Tables / Entities | Description |
| :--- | :--- |102543968700 |
| Facility | `facility`, `location` | Physical sites, buildings, and specific storage zones within a site. |
| Stock Item | `inventory_item`, `inventory_detail` | The master data for products including dimensions, weight, and attributes. |
| Lot/Batch | `inventory_lot` | Tracking of items by production batch or manufacturing date. |
- **Stock Action** | `inventory_transfer`, `inventory_action` | Records of movement between locations or status changes. |
| Stocktake | `physical_inventory` | Audit records for discrepancy resolution. |
| Variance | `inventory_variance` | Adjustment entries used to correct stock counts during audit. |
| Container | `container`, `packing_list` | Storage units (pallets, crates) used in shipping and storage. |
| Contact | `contact_method` | Communication info for facilities or vendors. |
