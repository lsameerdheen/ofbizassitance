---
type: PostgreSQL Table
title: public.o_auth2_linked_in
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/o_auth2_linked_in
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.o_auth2_linked_in

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `api_key` | character varying(60) | yes |  |  |  |
| `secret_key` | character varying(60) | yes |  |  |  |
| `live_return_url` | character varying(255) | yes |  |  |  |
| `test_return_url` | character varying(255) | yes |  |  |  |
| `local_redirect_uri` | character varying(60) | yes |  |  |  |
| `icon_url` | character varying(2000) | yes |  |  |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)

# Examples

```sql
SELECT * FROM "public"."o_auth2_linked_in" LIMIT 10;
```
