---
type: PostgreSQL Table
title: public.example_feature_appl
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/example_feature_appl
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.example_feature_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `example_id` | character varying(20) | no |  | PK |  |
| `example_feature_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `example_feature_appl_type_id` | character varying(20) | yes |  | FK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `example_feature_id` references [example_feature](/tables/example_feature.md) (`example_feature_id`)
* `example_id` references [example](/tables/example.md) (`example_id`)
* `example_feature_appl_type_id` references [example_feature_appl_type](/tables/example_feature_appl_type.md) (`example_feature_appl_type_id`)

# Examples

```sql
SELECT * FROM "public"."example_feature_appl" LIMIT 10;
```
