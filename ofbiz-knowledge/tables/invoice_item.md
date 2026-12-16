---
type: PostgreSQL Table
title: public.invoice_item
description: OFBiz accounting table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_id` | character varying(20) | no |  | PK |  |
| `invoice_item_seq_id` | character varying(20) | no |  | PK |  |
| `invoice_item_type_id` | character varying(20) | yes |  | FK |  |
| `override_gl_account_id` | character varying(20) | yes |  | FK |  |
| `override_org_party_id` | character varying(20) | yes |  | FK |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_feature_id` | character varying(20) | yes |  | FK |  |
| `parent_invoice_id` | character varying(20) | yes |  | FK |  |
| `parent_invoice_item_seq_id` | character varying(20) | yes |  | FK |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `taxable_flag` | character(1) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `amount` | numeric(18,3) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `tax_auth_party_id` | character varying(20) | yes |  | FK |  |
| `tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `tax_authority_rate_seq_id` | character varying(20) | yes |  | FK |  |
| `sales_opportunity_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_id` references [invoice](/tables/invoice.md) (`invoice_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `override_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `override_org_party_id` references [party](/tables/party.md) (`party_id`)
* `parent_invoice_id, parent_invoice_item_seq_id` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `sales_opportunity_id` references [sales_opportunity](/tables/sales_opportunity.md) (`sales_opportunity_id`)
* `tax_auth_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `tax_auth_party_id` references [party](/tables/party.md) (`party_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `tax_authority_rate_seq_id` references [tax_authority_rate_product](/tables/tax_authority_rate_product.md) (`tax_authority_rate_seq_id`)
* `invoice_item_type_id` references [invoice_item_type](/tables/invoice_item_type.md) (`invoice_item_type_id`)

# Referenced by

* [invoice_item](/tables/invoice_item.md) via `parent_invoice_id, parent_invoice_item_seq_id`
* [invoice_item_assoc](/tables/invoice_item_assoc.md) via `invoice_id_from, invoice_item_seq_id_from`
* [invoice_item_assoc](/tables/invoice_item_assoc.md) via `invoice_id_to, invoice_item_seq_id_to`
* [invoice_item_attribute](/tables/invoice_item_attribute.md) via `invoice_id, invoice_item_seq_id`
* [order_adjustment_billing](/tables/order_adjustment_billing.md) via `invoice_id, invoice_item_seq_id`
* [order_item_billing](/tables/order_item_billing.md) via `invoice_id, invoice_item_seq_id`
* [return_item_billing](/tables/return_item_billing.md) via `invoice_id, invoice_item_seq_id`
* [shipment_item_billing](/tables/shipment_item_billing.md) via `invoice_id, invoice_item_seq_id`
* [time_entry](/tables/time_entry.md) via `invoice_id, invoice_item_seq_id`
* [work_effort_billing](/tables/work_effort_billing.md) via `invoice_id, invoice_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."invoice_item" LIMIT 10;
```
