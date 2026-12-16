---
skill_id: ofbiz-accounting.shared.compliance
name: accounting_compliance
description: Compliance and data privacy requirements for the accounting domain.
---

# Accounting Compliance

The accounting module handles sensitive financial information. The following rules apply:

1. **Internal Controls**: 
   - Separation of Duties (SoD): Users who enter invoices should not be permitted to approve payments.
   - Audit Logging: All modifications to GL accounts or budget adjustments must be logged with the user ID and timestamp.

2. **Data Privacy**:
   - Personal Identifiable Information (PII) related to customers/vendors must be handled in accordance with standard privacy protocols.
   - Masking of bank account numbers in logs.

3. **Reporting Requirements**:
   - Quarterly reconciliation reports are required for all main GL accounts.
   - Annual tax filing data extraction from the `tax_authority_rate_product` tables.
