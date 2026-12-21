---
skill_id: SHP-SHARED-FORMULAS
name: shipment_formulas
description: Mathematical formulas for the shipment domain.
---

# Shipment Formulas

These formulas are calculated in tools and during validation to ensure logistics accuracy.

1. **Shipment Metrics**:
   - `shipment_weight_total`: $\sum(package\_weight)$
   - `shipment_volume_total`: $\sum(package\_volume)$

2. **Logistics Calculations**:
   - `shipping_cost`: Calculated based on distance, weight, and carrier rates.
   - `expected_delivery_date`: Derived from current date + transit time of the assigned carrier.

3. **Operational Metrics**:
   - `picklist_completion_pct`: $(picked\_qty / total\_pick\_qty) \times 100$
   - `package_utilization`: $actual\_volume / max\_container\_volume$
