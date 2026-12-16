---
type: PostgreSQL Table
title: public.quote_term_attribute
description: OFBiz order table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_term_attribute
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_term_attribute

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `term_type_id` | character varying(20) | no |  | PK |  |
| `quote_id` | character varying(20) | no |  | PK |  |
| `quote_item_seq_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `attr_description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `term_type_id, quote_id, quote_item_seq_id` references [quote_term](/tables/quote_term.md) (`term_type_id, quote_id, quote_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."quote_term_attribute" LIMIT 10;
```
