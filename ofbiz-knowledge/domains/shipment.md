---
type: OFBiz Domain
title: OFBiz shipment domain
description: shipments, carriers, picklists, packages, delivery
tags: [ofbiz, domain]
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
---

# Tables in the shipment domain

* [carrier_shipment_box_type](/tables/carrier_shipment_box_type.md) - OFBiz shipment table with 8 columns.
* [carrier_shipment_method](/tables/carrier_shipment_method.md) - OFBiz shipment table with 9 columns.
* [delivery](/tables/delivery.md) - OFBiz shipment table with 15 columns.
* [picklist](/tables/picklist.md) - OFBiz shipment table with 14 columns.
* [picklist_bin](/tables/picklist_bin.md) - OFBiz shipment table with 9 columns.
* [picklist_item](/tables/picklist_item.md) - OFBiz shipment table with 11 columns.
* [picklist_role](/tables/picklist_role.md) - OFBiz shipment table with 11 columns.
* [picklist_status](/tables/picklist_status.md) - OFBiz shipment table with 9 columns.
* [picklist_status_history](/tables/picklist_status_history.md) - OFBiz shipment table with 9 columns.
* [shipment](/tables/shipment.md) - OFBiz shipment table with 34 columns.
* [shipment_attribute](/tables/shipment_attribute.md) - OFBiz shipment table with 8 columns.
* [shipment_box_type](/tables/shipment_box_type.md) - OFBiz shipment table with 12 columns.
* [shipment_contact_mech](/tables/shipment_contact_mech.md) - OFBiz shipment table with 7 columns.
* [shipment_contact_mech_type](/tables/shipment_contact_mech_type.md) - OFBiz shipment table with 6 columns.
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) - OFBiz shipment table with 32 columns.
* [shipment_gateway_config](/tables/shipment_gateway_config.md) - OFBiz shipment table with 7 columns.
* [shipment_gateway_config_type](/tables/shipment_gateway_config_type.md) - OFBiz shipment table with 8 columns.
* [shipment_item](/tables/shipment_item.md) - OFBiz shipment table with 9 columns.
* [shipment_item_billing](/tables/shipment_item_billing.md) - OFBiz shipment table with 8 columns.
* [shipment_item_feature](/tables/shipment_item_feature.md) - OFBiz shipment table with 7 columns.
* [shipment_method_type](/tables/shipment_method_type.md) - OFBiz shipment table with 7 columns.
* [shipment_package](/tables/shipment_package.md) - OFBiz shipment table with 15 columns.
* [shipment_package_content](/tables/shipment_package_content.md) - OFBiz shipment table with 10 columns.
* [shipment_package_route_seg](/tables/shipment_package_route_seg.md) - OFBiz shipment table with 20 columns.
* [shipment_receipt](/tables/shipment_receipt.md) - OFBiz shipment table with 20 columns.
* [shipment_receipt_role](/tables/shipment_receipt_role.md) - OFBiz shipment table with 7 columns.
* [shipment_route_segment](/tables/shipment_route_segment.md) - OFBiz shipment table with 40 columns.
* [shipment_status](/tables/shipment_status.md) - OFBiz shipment table with 8 columns.
* [shipment_time_estimate](/tables/shipment_time_estimate.md) - OFBiz shipment table with 14 columns.
* [shipment_type](/tables/shipment_type.md) - OFBiz shipment table with 8 columns.
* [shipment_type_attr](/tables/shipment_type_attr.md) - OFBiz shipment table with 7 columns.



# OFBiz shipment domain — operations, formulas & rules

## 1. Business Operations
| # | Operation | Tables |
|---|-----------|--------|
| 1 | Create shipment from order | `shipment`, `shipment_item` |
| 2 | Generate picklist | `picklist`, `picklist_item`, `picklist_bin` |
| 3 | Pack & create packages | `shipment_package`, `shipment_package_content` |
| 4 | Carrier selection & routing | `carrier_shipment_method`, `shipment_route_segment` |
| 5 | Cost estimation | `shipment_cost_estimate` |
| 6 | Delivery confirmation | `delivery` |
| 7 | Receipt processing (inbound) | `shipment_receipt` |

## 2. Formulas
shipment_weight_total = Σ shipment_package.total_weight
shipment_volume_total = Σ (length * width * height) / 1000
shipping_cost = Σ shipment_cost_estimate.cost_estimate
expected_delivery_date= ship_date + carrier_shipment_method.transit_time_days
picklist_completion_pct = (items_picked / items_total) * 100
package_utilization = package_volume_used / package_max_volume

text

## 3. Business Rules
- **R-SHP-001** — `shipment_item.quantity` must exactly match reserved inventory quantities (or produce partial-shipment flag).
- **R-SHP-002** — Cannot mark `shipment.status_id='SHIPMENT_SHIPPED'` until every package has a tracking number.
- **R-SHP-003** — `picklist_item.quantity_picked <= picklist_item.quantity`.
- **R-SHP-004** — All `shipment_package_content` items must have same `shipment_id` as their parent package.
- **R-SHP-005** — Inbound `shipment_receipt` must reconcile against `order_item.quantity` at header level.

## 4. Materialized Views

**mv_shipment_tracking**
```sql
CREATE MATERIALIZED VIEW ofbiz.mv_shipment_tracking AS
SELECT
  s.shipment_id, s.shipment_type_id, s.status_id,
  s.origin_facility_id, s.destination_facility_id,
  s.estimated_ship_date, s.estimated_arrival_date,
  COUNT(sp.shipment_package_seq_id) AS package_count,
  STRING_AGG(sp.tracking_code, ',')  AS tracking_codes
FROM ofbiz.shipment s
LEFT JOIN ofbiz.shipment_package sp ON sp.shipment_id = s.shipment_id
GROUP BY s.shipment_id, s.shipment_type_id, s.status_id, s.origin_facility_id,
         s.destination_facility_id, s.estimated_ship_date, s.estimated_arrival_date;
mv_carrier_performance

sql
CREATE MATERIALIZED VIEW ofbiz.mv_carrier_performance AS
SELECT
  scm.carrier_party_id,
  COUNT(s.shipment_id)                                   AS shipments,
  AVG(EXTRACT(EPOCH FROM (s.estimated_arrival_date - s.estimated_ship_date))/86400)::numeric(10,2) AS avg_transit_days,
  SUM(sce.cost_estimate)                                 AS total_cost
FROM ofbiz.shipment s
JOIN ofbiz.shipment_cost_estimate sce ON sce.shipment_id = s.shipment_id
JOIN ofbiz.carrier_shipment_method scm ON scm.carrier_party_id = s.carrier_party_id
GROUP BY scm.carrier_party_id;
5. CRUD Patterns
Create shipment from order

sql
BEGIN;
INSERT INTO ofbiz.shipment (shipment_id, shipment_type_id, status_id, primary_order_id,
                            origin_facility_id, destination_facility_id,
                            estimated_ship_date, estimated_arrival_date)
VALUES ($1,'SALES_SHIPMENT','SHIPMENT_INPUT',$2,$3,$4,NOW(),NOW()+INTERVAL '5 days');

INSERT INTO ofbiz.shipment_item (shipment_id, shipment_item_seq_id, product_id, quantity)
SELECT $1, oi.order_item_seq_id, oi.product_id, oi.quantity
FROM ofbiz.order_item oi WHERE oi.order_id = $2;
COMMIT;
Read shipment status

sql
SELECT * FROM ofbiz.mv_shipment_tracking WHERE shipment_id = $1;
6. Cross-Domain Links
shipment.primary_order_id → order_header.order_id

shipment_item.product_id → product.product_id

shipment_route_segment.carrier_party_id → party

shipment_cost_estimate → invoice_item via billing (accounting)
