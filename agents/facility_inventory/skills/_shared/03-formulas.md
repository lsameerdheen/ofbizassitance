---
name: facility_formulas
description: Mathematical formulas for the facility and inventory domain.
---

# Facility & Inventory Formulas

## Inventory Metrics
1. **Quantity Variance**:
   - $difference = actual - expected$
2. **Capacity Utilization**:
   - $usage\_pct = (used\_space / total\_capacity) \times 100$

## Stocktake Logic
1. **Reconciliation Calculation**:
   - `quantity_on_hand_diff` is calculated as the delta between physical counts and expected system records.
2. **Average Cost calculation** (if applicable):
   - $AvgCost = TotalCost / Count$.

Note: Due to this being a table catalog domain, complex calculations are performed by the underlying inventory logic or during stocktake reconciliation.
