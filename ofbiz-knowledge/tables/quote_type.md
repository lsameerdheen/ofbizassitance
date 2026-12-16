---
type: PostgreSQL Table
title: public.quote_type
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_type
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [quote_type](/tables/quote_type.md) (`quote_type_id`)

# Referenced by

* [party_pref_doc_type_tpl](/tables/party_pref_doc_type_tpl.md) via `quote_type_id`
* [quote](/tables/quote.md) via `quote_type_id`
* [quote_type](/tables/quote_type.md) via `parent_type_id`
* [quote_type_attr](/tables/quote_type_attr.md) via `quote_type_id`

# Examples

```sql
SELECT * FROM "public"."quote_type" LIMIT 10;
```
