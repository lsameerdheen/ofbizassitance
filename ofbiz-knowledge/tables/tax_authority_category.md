---
type: PostgreSQL Table
title: public.tax_authority_category
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tax_authority_category
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.tax_authority_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tax_auth_geo_id` | character varying(20) | no |  | PK |  |
| `tax_auth_party_id` | character varying(20) | no |  | PK |  |
| `product_category_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `tax_auth_geo_id, tax_auth_party_id` references [tax_authority](/tables/tax_authority.md) (`tax_auth_geo_id, tax_auth_party_id`)

# Examples

```sql
SELECT * FROM "public"."tax_authority_category" LIMIT 10;
```
