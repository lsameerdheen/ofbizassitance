---
type: PostgreSQL Table
title: public.prod_conf_item_content
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_conf_item_content
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.prod_conf_item_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `config_item_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | no |  | PK |  |
| `conf_item_content_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `config_item_id` references [product_config_item](/tables/product_config_item.md) (`config_item_id`)
* `conf_item_content_type_id` references [prod_conf_item_content_type](/tables/prod_conf_item_content_type.md) (`conf_item_content_type_id`)

# Examples

```sql
SELECT * FROM "public"."prod_conf_item_content" LIMIT 10;
```
