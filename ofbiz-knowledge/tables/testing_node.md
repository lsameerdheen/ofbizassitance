---
type: PostgreSQL Table
title: public.testing_node
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/testing_node
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.testing_node

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `testing_node_id` | character varying(20) | no |  | PK |  |
| `primary_parent_node_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `primary_parent_node_id` references [testing_node](/tables/testing_node.md) (`testing_node_id`)

# Referenced by

* [testing_node](/tables/testing_node.md) via `primary_parent_node_id`
* [testing_node_member](/tables/testing_node_member.md) via `testing_node_id`

# Examples

```sql
SELECT * FROM "public"."testing_node" LIMIT 10;
```
