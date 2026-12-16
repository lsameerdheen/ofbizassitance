---
type: PostgreSQL Table
title: public.tracking_code_order
description: OFBiz marketing table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tracking_code_order
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.tracking_code_order

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `tracking_code_type_id` | character varying(20) | no |  | PK |  |
| `tracking_code_id` | character varying(20) | yes |  | FK |  |
| `is_billable` | character(1) | yes |  |  |  |
| `site_id` | character varying(255) | yes |  |  |  |
| `has_exported` | character(1) | yes |  |  |  |
| `affiliate_referred_time_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `tracking_code_id` references [tracking_code](/tables/tracking_code.md) (`tracking_code_id`)
* `tracking_code_type_id` references [tracking_code_type](/tables/tracking_code_type.md) (`tracking_code_type_id`)

# Examples

```sql
SELECT * FROM "public"."tracking_code_order" LIMIT 10;
```
