---
type: PostgreSQL Table
title: public.testing_item
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/testing_item
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.testing_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `testing_id` | character varying(20) | no |  | PK |  |
| `testing_seq_id` | character varying(20) | no |  | PK |  |
| `testing_history` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `testing_id` references [testing](/tables/testing.md) (`testing_id`)

# Examples

```sql
SELECT * FROM "public"."testing_item" LIMIT 10;
```
