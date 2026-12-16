---
name: ofbiz-purchase-order-p2p
skill_id: ofbiz-purchase-order-p2p
domain: purchaseorder
version: 1.0
document-type: clause-specification
description: >
  Normative clause specification for the OFBiz Procure-to-Pay (P2P)
  lifecycle: purchase requisition, requisition-to-PO conversion, purchase
  order creation/amendment/cancellation, goods receipt, return to vendor,
  vendor invoice entry, 3-way match, debit memo, and PO closure/archival.
  Each skill is a numbered clause with Purpose, Preconditions, Procedure,
  Postconditions, Constraints and Evidence. Normative verbs (SHALL, MUST,
  SHOULD, MAY) follow ISO/IEC drafting conventions.
primary_tables:  [order_header, order_item, order_role, requirement,
                  requirement_status, supplier_product, shipment,
                  shipment_item, shipment_receipt, invoice, invoice_item,
                  acctg_trans]
applies_rules:   [R-P2P-001, R-P2P-002, R-P2P-003, R-P2P-004, R-P2P-005,
                  R-P2P-006, R-P2P-007, R-P2P-008, R-P2P-009, R-P2P-010,
                  R-P2P-011]
formulas:        [F-1, F-2, F-3, F-4, F-5, F-6, F-7]
tags: [ofbiz, purchaseorder, p2p, procurement, receiving, payables, clause-spec]
---
## Reference files

Load only the operation group that matches the request:

- Purchase requisition → `05-requisition/05.1-requisition-create.md`,
  `05-requisition/05.2-requisition-approve.md`
- Purchase order lifecycle → `06-purchase-order/06.*.md`
- Receiving & RTV → `07-receiving/07.*.md`
- Vendor payables → `08-payables/08.*.md`
- Closure → `09-closure/09.*.md`
- Cross-cutting policy → `_shared/00-overview.md` … `_shared/05-compliance.md`

Always load the shared guard-rails first:

- `_shared/00-overview.md` … `_shared/05-compliance.md`
