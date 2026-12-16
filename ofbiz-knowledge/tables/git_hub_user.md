---
type: PostgreSQL Table
title: public.git_hub_user
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/git_hub_user
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.git_hub_user

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `git_hub_user_id` | character varying(255) | no |  | PK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `env_prefix` | character varying(60) | yes |  |  |  |
| `token_type` | character varying(60) | yes |  |  |  |
| `access_token` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)

# Examples

```sql
SELECT * FROM "public"."git_hub_user" LIMIT 10;
```
