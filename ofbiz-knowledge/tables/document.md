---
type: PostgreSQL Table
title: public.document
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/document
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.document

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `document_id` | character varying(20) | no |  | PK |  |
| `document_type_id` | character varying(20) | yes |  | FK |  |
| `date_created` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `document_location` | character varying(255) | yes |  |  |  |
| `document_text` | character varying(255) | yes |  |  |  |
| `image_data` | bytea | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `document_type_id` references [document_type](/tables/document_type.md) (`document_type_id`)

# Referenced by

* [document_attribute](/tables/document_attribute.md) via `document_id`
* [shipping_document](/tables/shipping_document.md) via `document_id`

# Examples

```sql
SELECT * FROM "public"."document" LIMIT 10;
```
