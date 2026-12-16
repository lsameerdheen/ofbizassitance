---
type: PostgreSQL Table
title: public.testing
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/testing
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.testing

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `testing_id` | character varying(20) | no |  | PK |  |
| `testing_type_id` | character varying(20) | yes |  | FK |  |
| `testing_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `testing_size` | numeric(20,0) | yes |  |  |  |
| `testing_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `testing_type_id` references [testing_type](/tables/testing_type.md) (`testing_type_id`)

# Referenced by

* [testing_item](/tables/testing_item.md) via `testing_id`
* [testing_node_member](/tables/testing_node_member.md) via `testing_id`

# Examples

```sql
SELECT * FROM "public"."testing" LIMIT 10;
```
