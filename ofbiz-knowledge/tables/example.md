---
type: PostgreSQL Table
title: public.example
description: OFBiz other table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/example
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.example

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `example_id` | character varying(20) | no |  | PK |  |
| `example_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `example_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `long_description` | text | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `example_size` | numeric(20,0) | yes |  |  |  |
| `example_date` | timestamp with time zone | yes |  |  |  |
| `another_date` | timestamp with time zone | yes |  |  |  |
| `another_text` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `example_type_id` references [example_type](/tables/example_type.md) (`example_type_id`)

# Referenced by

* [example_feature_appl](/tables/example_feature_appl.md) via `example_id`
* [example_item](/tables/example_item.md) via `example_id`
* [example_status](/tables/example_status.md) via `example_id`

# Examples

```sql
SELECT * FROM "public"."example" LIMIT 10;
```
