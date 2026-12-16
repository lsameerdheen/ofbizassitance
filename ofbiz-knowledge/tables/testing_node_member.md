---
type: PostgreSQL Table
title: public.testing_node_member
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/testing_node_member
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.testing_node_member

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `testing_node_id` | character varying(20) | no |  | PK |  |
| `testing_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `extend_from_date` | timestamp with time zone | yes |  |  |  |
| `extend_thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `testing_node_id` references [testing_node](/tables/testing_node.md) (`testing_node_id`)
* `testing_id` references [testing](/tables/testing.md) (`testing_id`)

# Examples

```sql
SELECT * FROM "public"."testing_node_member" LIMIT 10;
```
