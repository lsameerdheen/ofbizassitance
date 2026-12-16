---
name: facility_compliance
description: Compliance and data privacy requirements for the facility and inventory domain.
---

# Facility & Inventory Compliance

The facility and inventory domain involves physical sites, internal logistics, and high-volume stock tracking. The following rules apply:

1. **Safety & Security**:
   - All warehouse locations must have a valid "Security Clearance" level assigned before being added to the `inventory_detail` table.
   - Access logs are required for any manual override of inventory quantities (e.g., during variance adjustment).

2. **Data Privacy**:
   - Contact information for site managers and vendors is considered sensitive; it must be handled according to standard PII protocols.
   - Internal layout diagrams or floor plans should not be shared externally.

3. **Compliance Logging**:
   - Every stocktake discrepancy over 10% of the total count must trigger an automatic audit flag.
   - All inventory transfers between different legal entities (different company codes) must include a cross-border tax declaration reference.
