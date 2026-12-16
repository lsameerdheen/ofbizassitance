---
type: PostgreSQL Table
title: public.product_store_email_setting
description: OFBiz product table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_email_setting
tags: [ofbiz, product, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: true
classified_by: rules
---

# public.product_store_email_setting

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `email_type` | character varying(20) | no |  | PK |  |
| `body_screen_location` | character varying(255) | yes |  |  |  |
| `xslfo_attach_screen_location` | character varying(255) | yes |  |  |  |
| `from_address` | character varying(320) | yes |  |  |  |
| `cc_address` | character varying(320) | yes |  |  |  |
| `bcc_address` | character varying(320) | yes |  |  |  |
| `subject` | character varying(255) | yes |  |  |  |
| `content_type` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `email_type` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_email_setting" LIMIT 10;
```
