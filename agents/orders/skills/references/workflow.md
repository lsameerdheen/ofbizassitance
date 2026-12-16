---
name: ofbiz-order-o2c-readme
skill: ofbiz-order-o2c
parent_spec: OFBiz-ORD-O2C-CS-1.0
domain: order
version: 1.0
---

# OFBiz Order-to-Cash Skills — Index

## Loading order

1. `00-overview.md` → `05-compliance.md` (always).
2. Resolve intent via `MANIFEST.yaml`.
3. Load the operation-group folder matching the signal:
   - Quote intent        → `05-quote/`
   - Order reference     → `06-order-lifecycle/`
   - Fulfilment signal   → `07-fulfilment/`
   - Invoice/Return      → `08-invoicing-returns/`
   - Closure             → `09-closure/`

Each skill file is **independently executable** once `_shared/` is loaded.