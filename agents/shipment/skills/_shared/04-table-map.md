---
skill_id: SHP-SHARED-TABLEMAP
name: shipment_table_map
description: Mapping of data tables for the shipment domain.
---

# Shipment Table Map

| Concept | Tables / Entities | Description |
| :--- | :--- |102543968700 |
| Shipment | `shipment`, `shipment_item` | Header and line items for a physical movement of goods. |
| Picklist | `picklist`, `picklist_item` | Internal documents to facilitate warehouse picking. |
| Package | `shipment_package`, `shipment_package_content` | Physical containers (boxes, pallets) used to pack shipment items. |
| Carrier | `carrier_service` | Information regarding transport providers and their rates. |
| Delivery | `delivery_update` | Log of events during the transit of a package. |
| Receipt | `shipment_receipt` | Document confirming receipt of goods (Inbound). |
| Inventory | `inventory`, `location` | Warehouse stock levels and location data. |
