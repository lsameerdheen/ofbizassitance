# Predefined Frequent-Operation Buttons Spec

## Location
- Left “Quick Operations” panel and chat quick actions (role-filtered).

## Button Model
```js
{ label, prompt, operation, icon }
```
- `prompt` is the exact default query sent to assistant `/chat` as a normal user message.
- `operation` is used for role-aware visibility.

## Default Buttons
| Label | Operation | Default Query |
|---|---|---|
| Shipment Delay | read | What is the shipment delay status for order #10024? If delayed, should we cancel? |
| Order & Shipment Analysis | read | Analyze DEMO10090 order and associated shipment; report delay/cancel recommendation. |
| Expedite Shipment Complaint | read | Escalation-style delay complaint for DEMO10090 with expedite/cancel advice. |
| Product Catalog | read | list the product catalog for create order |
| Create Order | create | create a sales order and list back the orders |
| Sales Invoices | read | list sales invoices |
| Pending AR | read | Show pending accounts receivable invoices |
| Inventory Check | read | Check inventory reservations and possible backorders |
| Demo Parties | read | list demo parties |
| Purchase Order | create | Create a purchase order for supplier DemoSupplier |
| Create Purchase Request | create | Create a purchase order for supplier DemoSupplier |
| Approve Invoice | approve | Approve sales invoice demo10001 |
| KPI Digest | read | Give me an executive KPI digest of open orders, shipments, invoices and low stock |

## Role-Aware Rules
- `guest`: read/catalog only.
- `viewer`: read/export/escalate.
- `operator`: read/create/update/approve/export/escalate (no bulk/delete/admin).
- `manager/admin`: includes approve and sensitive operations; destructive actions still require confirmation preview.

## UX
- Tooltip/title shows default query.
- Button click posts message immediately (or opens confirmation/form when assistant requires it).
- Suggestions/completions exclude actions outside role permissions.