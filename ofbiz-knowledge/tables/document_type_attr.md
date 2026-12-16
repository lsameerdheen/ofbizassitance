---
type: PostgreSQL Table
title: public.document_type_attr
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/document_type_attr
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.document_type_attr

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `document_type_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `document_type_id` references [document_type](/tables/document_type.md) (`document_type_id`)

# Examples

```sql
SELECT * FROM "public"."document_type_attr" LIMIT 10;
```
