---
skill_id: ofbiz-accounting.shared.overview
name: accounting_overview
description: Overview of the accounting system and its core components.
---

# Accounting System Overview

The accounting module handles all financial records, including invoices, payments, general ledger entries, budget management, and fixed asset tracking.

## Core Modules
- **Invoicing**: Manages AP (Accounts Payable) and AR (Accounts Receivable).
- **Payments**: Handles the intake and application of funds.
- **Ledger**: The source of truth for all financial balances.
- **Budgeting**: Tracks spend vs. target.
- **Assets**: Tracks physical assets and their depreciation.

## Safety Measures
All transactions are validated against core rules (R-ACCT series). Actions like "Post GL Transaction" or "Close Period" are flagged for manual approval to ensure accuracy.
