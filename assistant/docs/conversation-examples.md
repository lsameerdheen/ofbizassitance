# Conversation Examples (Plain English, Assistant-Only Routing)

All examples go through `POST http://localhost:8087/chat` (or UI). Structured records appear in popup; chat remains plain English.

## 1. Search order
**User:** `Find sales order DEMO10090.`  
**Assistant:** `I found sales order DEMO10090. It is a sales order in Approved status for USD 50.85. You can open the full record table in the Structured Results popup.`  
**UI:** button “View Sales Orders (1 records)”; popup columns include orderId/statusId/grandTotal.

## 2. Check inventory
**User:** `Check inventory reservations and possible backorders for GZ-2644.`  
**Assistant:** `Inventory check complete. GZ-2644 (Round Gizmo) has available quantity and current reservations are within available ATP. No backorder is required right now.`  
**UI:** Inventory table popup; suggestion chips “Create purchase request”, “Show low-stock alerts”.

## 3. Create purchase request
**User:** `Create a purchase order for supplier DemoSupplier.`  
**Assistant (confirmation preview):** `Confirmation required before taking action. I can create a purchase order for supplier DemoSupplier. Preview: domain purchasing, operation create, risk medium. This action may change business data. Reply with Confirm or Cancel.`  
**User clicks Confirm:** `Confirmed. The purchase request/order draft was submitted through the assistant. I can show the created record details in plain English.`

## 4. Approve invoice
**User:** `Approve sales invoice demo10001.`  
**Assistant (preview):** `Confirmation required before taking action. I can approve sales invoice demo10001. Preview: domain accounting, operation approve, risk high. Approving affects financial records. Confirm or Cancel.`  
**User:** `Confirm`  
**Assistant:** `Confirmed. Sales invoice demo10001 was approved. The audit trail and data lineage are available for this action.`

## 5. Escalate issue
**User:** `Escalate this delayed shipment issue to a human.`  
**Assistant:** `I created human-handoff ticket OFC-1001 (open, urgent, shipment). A support analyst can take it from the Tickets queue. I’ve kept the summary in plain English and logged the action.`  
**UI:** Enterprise Hub > Tickets shows ticket with Take over / Resolve.

## 6. Proactive alert
**Assistant (proactive digest):** `Proactive OFBiz digest: 3 alerts across shipments, AR invoices, and inventory. The most urgent item is a delayed/input shipment that needs review.`  
**User opens Alerts:** sees “Shipment 9998 is SHIPMENT_INPUT” (warning), recommended action “Check shipment status and estimated delivery date.”  
**User:** `Show shipment 9998 details.`  
**Assistant:** `Shipment 9998 is in Input status for DemoCustomer, carrier UPS Next Day, from WebStoreWarehouse. No confirmed delivery date is recorded.`

## 7. Scheduled query
**User:** `Every morning check delayed shipments and notify me in app.`  
**Assistant:** `Scheduled 'check delayed shipments and notify me in app' every 1440 minute(s), delivered via in_app.`  
**Later notification:** `Scheduled query result: Shipment 9998 is still in input status; no delayed ETA is confirmed.`

## 8. Bulk approve
**User:** `Bulk approve sales invoices DEMO10001, DEMO10002.`  
**Assistant (preview):** `Bulk approve preview for 2 records (DEMO10001, DEMO10002). Max allowed for your role is 50. No records executed yet. Confirm to execute or Cancel.`  
**User:** `Confirm`  
**Assistant:** `Bulk approve completed: 2 succeeded, 0 failed. Rollback summary: no automatic rollback was needed; review the action log for record-level status.`

## 9. Anomaly review
**User:** `Scan for anomalies in orders, inventory, and invoices.`  
**Assistant:** `I found 2 anomalies. The highest priority is low inventory/reservation risk for GZ-1000. You can acknowledge or escalate each item in the review queue.`  
**User:** `Acknowledge anomaly ANO-abc123.`  
**Assistant:** `Anomaly ANO-abc123 marked as acknowledged. The decision is recorded in the action log.`

## 10. Comparison
**User:** `Compare order DEMO10090 vs shipment 9998.`  
**Assistant:** `Comparison completed. Order DEMO10090 is Approved (USD 50.85). Shipment 9998 is Input, linked to DEMO10090, UPS Next Day, no confirmed delivery date. The records align by order/shipment reference; delivery timing still needs confirmation.`  
**UI:** structured comparison rows in popup.

## 11. Lineage explanation
**User:** `Explain how you got that shipment answer.`  
**Assistant:** `Data lineage for request req-123: received request; role/permission check (admin); routed to orders/shipment domain; executed OFBiz service/query; applied guardrails/redaction (standard); composed plain-English answer. Sources: OFBiz domain bizop services. Record IDs: DEMO10090, 9998.`