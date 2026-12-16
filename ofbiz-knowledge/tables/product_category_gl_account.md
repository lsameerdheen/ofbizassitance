---
type: PostgreSQL Table
title: public.product_category_gl_account
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_category_gl_account
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_category_gl_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `gl_account_type_id` | character varying(20) | no |  | PK |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_category_gl_account" LIMIT 10;
```
