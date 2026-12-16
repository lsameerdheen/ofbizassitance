---
type: PostgreSQL Table
title: public.cost_component_type_attr
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cost_component_type_attr
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cost_component_type_attr

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cost_component_type_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cost_component_type_id` references [cost_component_type](/tables/cost_component_type.md) (`cost_component_type_id`)

# Examples

```sql
SELECT * FROM "public"."cost_component_type_attr" LIMIT 10;
```
