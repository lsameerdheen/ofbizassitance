---
type: PostgreSQL Table
title: public.product_category_role
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_category_role
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_category_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_category_role" LIMIT 10;
```
